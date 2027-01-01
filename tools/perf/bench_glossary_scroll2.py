import os
import tempfile
import json
import threading
from collections import defaultdict
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(os.environ.get("PERF_OUT") or (Path(tempfile.gettempdir()) / "llmabs_perf"))
OUT.mkdir(parents=True, exist_ok=True)
PORT = 8772


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        return


srv = HTTPServer(("127.0.0.1", PORT), lambda *a, **k: Quiet(*a, directory=str(ROOT), **k))
threading.Thread(target=srv.serve_forever, daemon=True).start()

INIT = r"""
window.__lt = [];
new PerformanceObserver((l) => { for (const e of l.getEntries()) window.__lt.push({s: e.startTime, d: e.duration}); })
  .observe({entryTypes: ["longtask"]});
"""

SCROLL = r"""
async (arg) => {
  const [sel, steps, delta] = arg;
  const el = document.querySelector(sel);
  const frames = [];
  window.__lt = [];
  let prev = performance.now();
  for (let i = 0; i < steps; i++) {
    el.scrollTop += delta;
    await new Promise(r => requestAnimationFrame(r));
    const now = performance.now();
    frames.push(+(now - prev).toFixed(1)); prev = now;
  }
  return {frames, longtasks: window.__lt.slice()};
}
"""


def top_functions(profile, limit=12):
    nodes = {n["id"]: n for n in profile["nodes"]}
    self_us = defaultdict(int)
    for sid, dt in zip(profile.get("samples", []), profile.get("timeDeltas", [])):
        self_us[sid] += dt
    agg = defaultdict(int)
    for nid, us in self_us.items():
        cf = nodes[nid]["callFrame"]
        key = "%s@%s:%s" % (cf.get("functionName") or "(anon)", (cf.get("url") or "").split("/")[-1], cf.get("lineNumber"))
        agg[key] += us
    return [[k, round(v / 1000, 1)] for k, v in sorted(agg.items(), key=lambda kv: -kv[1])[:limit]]


with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    ctx.add_init_script(INIT)
    page = ctx.new_page()
    page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
    page.wait_for_timeout(500)
    out = {}
    for d in ["docs/concept-glossary.md", "docs/agent-concepts-deep-dive.md"]:
        page.evaluate("(p) => { showDoc(p); document.getElementById('rdMain').scrollTop = 0; }", d)
        page.wait_for_timeout(300)
        cdp = ctx.new_cdp_session(page)
        cdp.send("Profiler.enable")
        cdp.send("Profiler.setSamplingInterval", {"interval": 500})
        cdp.send("Profiler.start")
        r = page.evaluate(SCROLL, ["#rdMain", 12, 1200])
        prof = cdp.send("Profiler.stop")["profile"]
        cdp.detach()
        out[d] = {"frames": r["frames"], "longtask_total": round(sum(x["d"] for x in r["longtasks"]), 1), "top": top_functions(prof, 10)}
        # 第二次滚动（热身后）
        r2 = page.evaluate(SCROLL, ["#rdMain", 12, 1200])
        out[d]["second_run_frames"] = r2["frames"]
        out[d]["second_run_longtask_total"] = round(sum(x["d"] for x in r2["longtasks"]), 1)
    ctx.close()
    browser.close()

srv.shutdown()
(OUT / "glossary_scroll_profile.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
