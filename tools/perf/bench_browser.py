import os
import tempfile
import http.server
import json
import socketserver
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(os.environ.get("PERF_OUT") or (Path(tempfile.gettempdir()) / "llmabs_perf"))
OUT.mkdir(parents=True, exist_ok=True)
PORT = 8765

handler = lambda *a, **k: http.server.SimpleHTTPRequestHandler(*a, directory=str(ROOT), **k)  # noqa: E731


class Quiet(http.server.SimpleHTTPRequestHandler):
    def log_message(self, *a):
        return


handler = lambda *a, **k: Quiet(*a, directory=str(ROOT), **k)  # noqa: E731
srv = http.server.ThreadingHTTPServer(("127.0.0.1", PORT), handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()

INIT = r"""
window.__lt = [];
try {
  new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push({s: e.startTime, d: e.duration}); })
    .observe({entryTypes: ["longtask"]});
} catch (e) {}
window.__startMeasure = () => { window.__lt = []; window.__t0 = performance.now(); };
window.__endMeasure = (cond) => new Promise((resolve) => {
  const check = () => {
    if (cond()) { requestAnimationFrame(() => requestAnimationFrame(() => {
      const t1 = performance.now();
      const lt = window.__lt.filter(x => x.s >= window.__t0);
      resolve({elapsed_ms: +(t1 - window.__t0).toFixed(1), longtasks: lt.length,
               longtask_total_ms: +lt.reduce((a, b) => a + b.d, 0).toFixed(1),
               longtask_max_ms: lt.length ? +Math.max(...lt.map(x => x.d)).toFixed(1) : 0});
    })); } else { setTimeout(check, 10); }
  };
  check();
});
"""


def page_metrics(page):
    cdp = page.context.new_cdp_session(page)
    cdp.send("Performance.enable")
    m = {x["name"]: x["value"] for x in cdp.send("Performance.getMetrics")["metrics"]}
    cdp.detach()
    return m


with sync_playwright() as p:
    browser = p.chromium.launch()

    def fresh(viewport=None):
        ctx = browser.new_context(viewport=viewport or {"width": 1440, "height": 900}, bypass_csp=True)
        ctx.add_init_script(INIT)
        return ctx

    report = {}

    # ---------- index.html ----------
    idx_rows = []
    for i in range(3):
        ctx = fresh()
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
        page.wait_for_timeout(800)
        nav = page.evaluate("""() => { const n = performance.getEntriesByType('navigation')[0]; return {
            dns: n.domainLookupEnd - n.domainLookupStart, connect: n.connectEnd - n.connectStart,
            ttfb: n.responseStart - n.requestStart, download: n.responseEnd - n.responseStart,
            domInteractive: n.domInteractive, dcl: n.domContentLoadedEventStart - n.startTime,
            load: n.loadEventEnd - n.startTime, transferSize: n.transferSize, encodedBodySize: n.encodedBodySize,
            decodedBodySize: n.decodedBodySize }; }""")
        m = page_metrics(page)
        lt = page.evaluate("() => window.__lt")
        mem = page.evaluate("() => performance.memory ? {used: performance.memory.usedJSHeapSize, total: performance.memory.totalJSHeapSize} : null")
        dom = page.evaluate("() => ({nodes: document.querySelectorAll('*').length, prompts: (typeof PROMPTS!=='undefined'?PROMPTS.length:0), docs: (typeof DOC_ORDER!=='undefined'?DOC_ORDER.length:0), cards: document.querySelectorAll('.pl-card').length, cnode: document.querySelectorAll('.cnode').length, docSizes: (typeof DOCS!=='undefined'?Object.fromEntries(Object.entries(DOCS).map(([k,v])=>[k, typeof v==='string'?v.length:JSON.stringify(v).length])):{})})")
        doc_sizes = dom.pop("docSizes")
        row = {"nav": {k: round(v, 1) for k, v in nav.items()}, "cdp": {k: round(m.get(k, 0), 3) for k in
               ["ScriptDuration", "TaskDuration", "LayoutDuration", "RecalcStyleDuration", "LayoutCount", "RecalcStyleCount", "JSHeapUsedSize", "Nodes", "Documents"]},
               "longtasks": {"count": len(lt), "total_ms": round(sum(x["d"] for x in lt), 1), "max_ms": round(max([x["d"] for x in lt] or [0]), 1)},
               "heap": mem, "dom": dom}
        idx_rows.append(row)
        if i == 0:
            report["index_doc_sizes_top10"] = sorted(doc_sizes.items(), key=lambda kv: -kv[1])[:10]
            report["index_doc_count"] = len(doc_sizes)
            report["index_doc_total_chars"] = sum(doc_sizes.values())
        ctx.close()
    report["index_load_runs"] = idx_rows

    # interactions on index.html
    ctx = fresh()
    page = ctx.new_page()
    page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
    page.wait_for_timeout(500)
    inter = {}

    # open the largest doc through hash routing
    big = report["index_doc_sizes_top10"][0][0]
    page.evaluate("() => { window.__startMeasure(); location.hash = '#/doc/' + encodeURIComponent(%s); }" % json.dumps(big))
    res = page.evaluate("() => window.__endMeasure(() => document.getElementById('rdContent') && document.getElementById('rdContent').innerHTML.length > 200 && !document.getElementById('reader').hidden)")
    inter["open_largest_doc"] = {"doc": big, **res}

    # open a typical 讲义 via clicking sidebar item
    page.evaluate("() => { window.__startMeasure(); const b = document.querySelector('.rd-item'); if (b) b.click(); }")
    res = page.evaluate("() => window.__endMeasure(() => true)")
    inter["click_first_doc_item"] = res

    # search inside reader
    page.evaluate("() => { const s = document.getElementById('rdSearch'); s.value = '评测'; s.dispatchEvent(new Event('input', {bubbles:true})); window.__startMeasure(); }")
    page.wait_for_timeout(50)
    res = page.evaluate("() => window.__endMeasure(() => document.querySelectorAll('.rd-hit').length > 0 || document.querySelector('.rd-hits-sum'))")
    inter["reader_search"] = res

    # prompt filter on home: switch to home first
    page.evaluate("() => { location.hash = ''; }")
    page.wait_for_timeout(400)
    has_chips = page.evaluate("() => document.querySelectorAll('.pl-tools .chip').length")
    inter["prompt_chips"] = has_chips
    if has_chips:
        page.evaluate("() => { window.__startMeasure(); const c = document.querySelectorAll('.pl-tools .chip'); c[Math.min(3, c.length-1)].click(); }")
        page.wait_for_timeout(100)
        res = page.evaluate("() => window.__endMeasure(() => true)")
        inter["prompt_filter_click"] = res
        page.evaluate("() => { const s = document.getElementById('plSearch'); s.value='token'; s.dispatchEvent(new Event('input', {bubbles:true})); window.__startMeasure(); }")
        res = page.evaluate("() => window.__endMeasure(() => true)")
        inter["prompt_search_input"] = res

    # global palette
    page.evaluate("() => { location.hash = ''; }")
    page.wait_for_timeout(300)
    inter["palette_exists"] = page.evaluate("() => !!document.querySelector('.pal-item, .palette, [class*=pal]')")
    report["index_interactions"] = inter
    ctx.close()

    # ---------- workbench.html ----------
    wb_rows = []
    for i in range(3):
        ctx = fresh()
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{PORT}/workbench.html", wait_until="load", timeout=120000)
        page.wait_for_timeout(600)
        nav = page.evaluate("""() => { const n = performance.getEntriesByType('navigation')[0]; return {
            ttfb: n.responseStart - n.requestStart, download: n.responseEnd - n.responseStart,
            domInteractive: n.domInteractive, dcl: n.domContentLoadedEventStart - n.startTime,
            load: n.loadEventEnd - n.startTime, transferSize: n.transferSize, decodedBodySize: n.decodedBodySize }; }""")
        m = page_metrics(page)
        lt = page.evaluate("() => window.__lt")
        dom = page.evaluate("() => ({nodes: document.querySelectorAll('*').length, edges: document.querySelectorAll('#edges path').length, archBtns: document.querySelectorAll('.arch-btn, [data-arch]').length, hash: location.hash})")
        wb_rows.append({"nav": {k: round(v, 1) for k, v in nav.items()},
                        "cdp": {k: round(m.get(k, 0), 3) for k in ["ScriptDuration", "TaskDuration", "LayoutDuration", "RecalcStyleDuration", "LayoutCount", "RecalcStyleCount", "JSHeapUsedSize", "Nodes"]},
                        "longtasks": {"count": len(lt), "total_ms": round(sum(x["d"] for x in lt), 1), "max_ms": round(max([x["d"] for x in lt] or [0]), 1)},
                        "dom": dom})
        ctx.close()
    report["workbench_load_runs"] = wb_rows

    # workbench interactions: switch arch by hash
    ctx = fresh()
    page = ctx.new_page()
    page.goto(f"http://127.0.0.1:{PORT}/workbench.html", wait_until="load", timeout=120000)
    page.wait_for_timeout(500)
    wb_inter = {}
    for aid in ["agent_harness", "transformer", "unet", "rag"]:
        page.evaluate("(a) => { window.__prev = document.body.innerHTML.length; window.__startMeasure(); location.hash = '#/a/' + a; }", aid)
        res = page.evaluate("() => window.__endMeasure(() => location.hash.indexOf(%s) >= 0 && document.querySelectorAll('#edges path').length > 0)" % json.dumps(aid))
        wb_inter["switch_" + aid] = res
    report["workbench_interactions"] = wb_inter
    ctx.close()

    browser.close()

srv.shutdown()
(OUT / "browser_baseline.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=1)[:8000])
