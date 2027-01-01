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
PORT = 8767


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        return


srv = HTTPServer(("127.0.0.1", PORT), lambda *a, **k: Quiet(*a, directory=str(ROOT), **k))
threading.Thread(target=srv.serve_forever, daemon=True).start()

STAGE_JS = r"""
(path) => {
  const raw = DOCS[path];
  const at = DOC_AT[path];
  let title = at.l, body = raw;
  const tm = raw.match(/^#\s+(.+?)\s*#*\s*$/m);
  if (tm) { title = tm[1].trim(); body = raw.slice(0, tm.index) + raw.slice(tm.index + tm[0].length); }
  const ctx = { docPath: path, hCount: 0, toc: [] };
  ctx.inline = makeInline(ctx);
  const t0 = performance.now();
  const html = renderBlocks(body.replace(/\r\n?/g, "\n").split("\n"), ctx);
  const t1 = performance.now();
  const holder = document.createElement("div");
  holder.innerHTML = html;
  const t2 = performance.now();
  decorateEvidence(holder);
  const t3 = performance.now();
  void holder.offsetHeight;
  const t4 = performance.now();
  return {raw_chars: raw.length, html_chars: html.length, dom_nodes_est: holder.querySelectorAll("*").length,
          renderBlocks_ms: +(t1 - t0).toFixed(1), innerHTML_parse_ms: +(t2 - t1).toFixed(1),
          decorate_ms: +(t3 - t2).toFixed(1), layout_ms: +(t4 - t3).toFixed(1)};
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
    page.wait_for_timeout(500)

    docs = ["stations/04_loop_harness/讲义.md", "docs/concept-glossary.md", "docs/agent-concepts-deep-dive.md", "prompt_lab/library.md"]
    stages = {}
    for d in docs:
        stages[d] = page.evaluate(STAGE_JS, d)

    def top_functions(profile, limit=14):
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

    # profile a real doc-open interaction for 讲义 and deep-dive
    prof_results = {}
    for d in ["stations/04_loop_harness/讲义.md", "docs/agent-concepts-deep-dive.md"]:
        cdp = ctx.new_cdp_session(page)
        page.evaluate("() => { location.hash = ''; }")
        page.wait_for_timeout(400)
        cdp.send("Profiler.enable")
        cdp.send("Profiler.setSamplingInterval", {"interval": 200})
        cdp.send("Profiler.start")
        page.evaluate("(p) => { location.hash = '#/doc/' + encodeURIComponent(p); }", d)
        page.wait_for_timeout(300)
        prof = cdp.send("Profiler.stop")["profile"]
        cdp.detach()
        prof_results[d] = top_functions(prof)

    res = {"stages": stages, "open_profile_top": prof_results}
    ctx.close()
    browser.close()

srv.shutdown()
(OUT / "doc_render_stages.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
