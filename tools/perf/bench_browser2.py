import os
import tempfile
import json
import statistics
import threading
import time
from collections import defaultdict
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(os.environ.get("PERF_OUT") or (Path(tempfile.gettempdir()) / "llmabs_perf"))
OUT.mkdir(parents=True, exist_ok=True)
PORT = 8766


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        return


def make_handler(*a, **k):
    return Quiet(*a, directory=str(ROOT), **k)


srv = HTTPServer(("127.0.0.1", PORT), make_handler)
threading.Thread(target=srv.serve_forever, daemon=True).start()

INIT = r"""
window.__lt = [];
try {
  new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push({s: e.startTime, d: e.duration}); })
    .observe({entryTypes: ["longtask"]});
} catch (e) {}
"""


def top_functions(profile, limit=12):
    nodes = {n["id"]: n for n in profile["nodes"]}
    self_us = defaultdict(int)
    samples = profile.get("samples", [])
    deltas = profile.get("timeDeltas", [])
    for sid, dt in zip(samples, deltas):
        self_us[sid] += dt
    agg = defaultdict(int)
    for nid, us in self_us.items():
        cf = nodes[nid]["callFrame"]
        key = "%s@%s:%s" % (cf.get("functionName") or "(anon)", (cf.get("url") or "").split("/")[-1], cf.get("lineNumber"))
        agg[key] += us
    rows = sorted(agg.items(), key=lambda kv: -kv[1])[:limit]
    return [[k, round(v / 1000, 1)] for k, v in rows]


with sync_playwright() as p:
    browser = p.chromium.launch()

    def fresh():
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        ctx.add_init_script(INIT)
        return ctx

    report = {}

    def profile_load(url, wait_ms=900):
        ctx = fresh()
        page = ctx.new_page()
        cdp = ctx.new_cdp_session(page)
        cdp.send("Performance.enable")
        cdp.send("Profiler.enable")
        cdp.send("Profiler.setSamplingInterval", {"interval": 200})
        cdp.send("Profiler.start")
        page.goto(url, wait_until="load", timeout=120000)
        page.wait_for_timeout(wait_ms)
        prof = cdp.send("Profiler.stop")["profile"]
        m = {x["name"]: x["value"] for x in cdp.send("Performance.getMetrics")["metrics"]}
        nav = page.evaluate("""() => { const n = performance.getEntriesByType('navigation')[0]; return {
            ttfb: n.responseStart - n.requestStart, download: n.responseEnd - n.responseStart,
            domInteractive: n.domInteractive, dcl: n.domContentLoadedEventStart - n.startTime,
            load: n.loadEventEnd - n.startTime }; }""")
        lt = page.evaluate("() => window.__lt")
        heap = page.evaluate("() => performance.memory ? performance.memory.usedJSHeapSize : null")
        res = {
            "nav": {k: round(v, 1) for k, v in nav.items()},
            "perf": {k: round(m.get(k, 0), 4) for k in ["TaskDuration", "ScriptDuration", "LayoutDuration", "RecalcStyleDuration", "LayoutCount", "RecalcStyleCount", "JSHeapUsedSize", "Nodes"]},
            "longtasks": {"count": len(lt), "total_ms": round(sum(x["d"] for x in lt), 1), "max_ms": round(max([x["d"] for x in lt] or [0]), 1)},
            "heap_bytes": heap,
            "profile_duration_ms": round(prof.get("endTime", 0) / 1000 - prof.get("startTime", 0) / 1000, 1),
            "top_self_time_ms": top_functions(prof),
        }
        ctx.close()
        return res

    report["index_load"] = [profile_load(f"http://127.0.0.1:{PORT}/index.html") for _ in range(2)]
    report["workbench_load"] = [profile_load(f"http://127.0.0.1:{PORT}/workbench.html") for _ in range(2)]

    # -------- index interactions: sync handler durations --------
    ctx = fresh()
    page = ctx.new_page()
    page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
    page.wait_for_timeout(400)
    inter = {}

    def open_doc(path):
        r = page.evaluate("""async (p) => {
            const t0 = performance.now();
            location.hash = '#/doc/' + encodeURIComponent(p);
            const t1 = performance.now();
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            const t2 = performance.now();
            return {hashDispatch_ms: +(t1 - t0).toFixed(1), toPaint_ms: +(t2 - t0).toFixed(1), contentLen: document.getElementById('rdContent').innerHTML.length, nodes: document.querySelectorAll('#rdContent *').length};
        }""", path)
        return r

    for path in ["stations/04_loop_harness/讲义.md", "docs/concept-glossary.md", "docs/agent-concepts-deep-dive.md", "prompt_lab/library.md"]:
        inter["open:" + path] = open_doc(path)

    # reader search sync cost
    for q in ["评测", "评测与证据", "上下文"]:
        r = page.evaluate("""(q) => {
            const s = document.getElementById('rdSearch');
            const t0 = performance.now();
            s.value = q; s.dispatchEvent(new Event('input', {bubbles: true}));
            const t1 = performance.now();
            return {sync_ms: +(t1 - t0).toFixed(1), hits: document.querySelectorAll('.rd-hit').length};
        }""", q)
        inter["rd_search:" + q] = r
        page.evaluate("() => { const s = document.getElementById('rdSearch'); s.value=''; s.dispatchEvent(new Event('input',{bubbles:true})); }")

    # back to home, prompt filter sync cost
    page.evaluate("() => { location.hash = ''; }")
    page.wait_for_timeout(300)
    r = page.evaluate("""() => {
        const chips = document.querySelectorAll('.pl-tools .chip');
        const t0 = performance.now();
        chips[Math.min(3, chips.length - 1)].click();
        const t1 = performance.now();
        return {sync_ms: +(t1 - t0).toFixed(1), chips: chips.length};
    }""")
    inter["pl_chip_click"] = r
    r = page.evaluate("""() => {
        const s = document.getElementById('plSearch');
        const t0 = performance.now();
        s.value = 'token'; s.dispatchEvent(new Event('input', {bubbles: true}));
        const t1 = performance.now();
        return {sync_ms: +(t1 - t0).toFixed(1)};
    }""")
    inter["pl_search_input"] = r

    # graph node click (concept graph)
    r = page.evaluate("""() => {
        const btn = document.querySelector('.dag-node') || document.querySelector('.cnode');
        if (!btn) return {error: 'no node'};
        const t0 = performance.now();
        btn.click();
        const t1 = performance.now();
        return {sync_ms: +(t1 - t0).toFixed(1)};
    }""")
    inter["graph_node_click"] = r
    report["index_interactions"] = inter
    ctx.close()

    # -------- workbench interactions --------
    ctx = fresh()
    page = ctx.new_page()
    page.goto(f"http://127.0.0.1:{PORT}/workbench.html", wait_until="load", timeout=120000)
    page.wait_for_timeout(400)
    wb = {}
    for aid in ["agent_harness", "transformer", "unet", "rag"]:
        r = page.evaluate("""async (a) => {
            const t0 = performance.now();
            location.hash = '#/a/' + a;
            const t1 = performance.now();
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            const t2 = performance.now();
            return {hashDispatch_ms: +(t1 - t0).toFixed(1), toPaint_ms: +(t2 - t0).toFixed(1), edges: document.querySelectorAll('#edges path').length, nodes: document.querySelectorAll('.node').length};
        }""", aid)
        wb["switch:" + aid] = r
    # click a node
    r = page.evaluate("""() => {
        const n = document.querySelector('.node');
        if (!n) return {error: 'no node'};
        const t0 = performance.now();
        n.dispatchEvent(new MouseEvent('click', {bubbles: true}));
        const t1 = performance.now();
        return {sync_ms: +(t1 - t0).toFixed(1)};
    }""")
    wb["node_click"] = r
    report["workbench_interactions"] = wb
    ctx.close()
    browser.close()

srv.shutdown()
(OUT / "browser_profile.json").write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(report, ensure_ascii=False, indent=1))
