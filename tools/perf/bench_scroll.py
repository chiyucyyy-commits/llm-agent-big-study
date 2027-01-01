import os
import tempfile
import json
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(os.environ.get("PERF_OUT") or (Path(tempfile.gettempdir()) / "llmabs_perf"))
OUT.mkdir(parents=True, exist_ok=True)
PORT = 8770


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        return


srv = HTTPServer(("127.0.0.1", PORT), lambda *a, **k: Quiet(*a, directory=str(ROOT), **k))
threading.Thread(target=srv.serve_forever, daemon=True).start()

INIT = r"""
window.__lt = [];
new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push({s: e.startTime, d: e.duration}); })
  .observe({entryTypes: ["longtask"]});
window.__scrollBench = async (sel, steps, delta) => {
  const el = sel === "window" ? null : document.querySelector(sel);
  const frames = [];
  window.__lt = [];
  let prev = performance.now();
  for (let i = 0; i < steps; i++) {
    if (el) el.scrollTop += delta; else window.scrollBy(0, delta);
    await new Promise(r => requestAnimationFrame(r));
    const now = performance.now();
    frames.push(now - prev); prev = now;
  }
  const lt = window.__lt.slice();
  frames.sort((a, b) => a - b);
  return {frames_median_ms: +frames[Math.floor(frames.length / 2)].toFixed(1), frames_p95_ms: +frames[Math.floor(frames.length * 0.95)].toFixed(1),
          frames_max_ms: +frames[frames.length - 1].toFixed(1), longtasks: lt.length, longtask_total_ms: +lt.reduce((a, b) => a + b.d, 0).toFixed(1),
          longtask_max_ms: lt.length ? +Math.max(...lt.map(x => x.d)).toFixed(1) : 0};
};
"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    ctx.add_init_script(INIT)
    page = ctx.new_page()
    page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
    page.wait_for_timeout(600)
    out = {}
    out["home_scroll_30x600"] = page.evaluate("() => window.__scrollBench('window', 30, 600)")

    for d in ["stations/04_loop_harness/讲义.md", "docs/concept-glossary.md", "docs/agent-concepts-deep-dive.md"]:
        page.evaluate("(p) => { showDoc(p); document.getElementById('rdMain').scrollTop = 0; }", d)
        page.wait_for_timeout(300)
        toc = page.evaluate("() => document.querySelectorAll('#rdToc a[data-h]').length")
        r = page.evaluate("() => window.__scrollBench('#rdMain', 30, 1200)")
        r["toc_links"] = toc
        out["reader_scroll:" + d] = r

    ctx.close()

    # workbench: count canvas measureText & rect during arch switch
    SWITCH_COUNT = r"""
    () => {
      window.__c = {mt: 0, mt_ms: 0, rect: 0, rect_ms: 0};
      const proto = CanvasRenderingContext2D.prototype;
      const origMt = proto.measureText;
      proto.measureText = function(){ const t = performance.now(); const r = origMt.apply(this, arguments); window.__c.mt++; window.__c.mt_ms += performance.now() - t; return r; };
      const origRect = Element.prototype.getBoundingClientRect;
      Element.prototype.getBoundingClientRect = function(){ const t = performance.now(); const r = origRect.call(this); window.__c.rect++; window.__c.rect_ms += performance.now() - t; return r; };
    }
    """
    ctx2 = browser.new_context(viewport={"width": 1440, "height": 900})
    page2 = ctx2.new_page()
    page2.goto(f"http://127.0.0.1:{PORT}/workbench.html", wait_until="load", timeout=120000)
    page2.wait_for_timeout(500)
    page2.evaluate(SWITCH_COUNT)
    wb = {}
    for aid in ["agent_harness", "transformer", "rag"]:
        r = page2.evaluate("""async (a) => {
            window.__c = {mt: 0, mt_ms: 0, rect: 0, rect_ms: 0};
            const t0 = performance.now();
            location.hash = '#/a/' + a;
            const t1 = performance.now();
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            const t2 = performance.now();
            return {hashDispatch_ms: +(t1 - t0).toFixed(1), toPaint_ms: +(t2 - t0).toFixed(1), counts: window.__c};
        }""", aid)
        wb["switch:" + aid] = r
    out["workbench_switch_counts"] = wb
    ctx2.close()
    browser.close()

srv.shutdown()
(OUT / "scroll_and_switch.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
