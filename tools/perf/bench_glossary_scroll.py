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
PORT = 8771


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        return


srv = HTTPServer(("127.0.0.1", PORT), lambda *a, **k: Quiet(*a, directory=str(ROOT), **k))
threading.Thread(target=srv.serve_forever, daemon=True).start()

JS = r"""
(docPath) => {
  const out = {};
  showDoc(docPath);
  const m = document.getElementById('rdMain');
  m.scrollTop = 0;
  void m.offsetHeight;
  out.content_nodes = document.getElementById('rdContent').querySelectorAll('*').length;
  out.tables = document.getElementById('rdContent').querySelectorAll('table').length;
  out.table_rows = document.getElementById('rdContent').querySelectorAll('table tr').length;
  out.wraps = document.getElementById('rdContent').querySelectorAll('.table-wrap').length;
  // 1) 模拟滚动：设置 scrollTop 后强制布局
  const times = [];
  for (let i = 1; i <= 5; i++) {
    const t0 = performance.now();
    m.scrollTop = i * 15000;
    const t1 = performance.now();
    void m.offsetHeight;
    const t2 = performance.now();
    updateScrollUi();
    const t3 = performance.now();
    times.push({set: +(t1 - t0).toFixed(1), layout: +(t2 - t1).toFixed(1), updateScrollUi: +(t3 - t2).toFixed(1)});
  }
  out.manual_steps = times;
  // 2) 只跑 updateScrollUi 多次（文档已稳定）
  m.scrollTop = 30000; void m.offsetHeight;
  const t0 = performance.now();
  for (let i = 0; i < 10; i++) updateScrollUi();
  out.updateScrollUi_x10_ms = +(performance.now() - t0).toFixed(1);
  return out;
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
    page.wait_for_timeout(500)
    out = {}
    for d in ["docs/concept-glossary.md", "docs/agent-concepts-deep-dive.md", "stations/04_loop_harness/讲义.md"]:
        out[d] = page.evaluate(JS, d)
        page.wait_for_timeout(200)
    ctx.close()
    browser.close()

srv.shutdown()
(OUT / "glossary_scroll_detail.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
