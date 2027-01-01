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
PORT = 8769


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        return


srv = HTTPServer(("127.0.0.1", PORT), lambda *a, **k: Quiet(*a, directory=str(ROOT), **k))
threading.Thread(target=srv.serve_forever, daemon=True).start()

COUNT_INIT = r"""
window.__c = {rect: 0, rect_ms: 0, gcs: 0, gcs_ms: 0, mt: 0, mt_ms: 0, qsa: 0, qsa_ms: 0};
(function(){
  const origRect = Element.prototype.getBoundingClientRect;
  Element.prototype.getBoundingClientRect = function(){
    const t = performance.now();
    const r = origRect.call(this);
    window.__c.rect++; window.__c.rect_ms += performance.now() - t;
    return r;
  };
  const origGcs = window.getComputedStyle;
  window.getComputedStyle = function(){
    const t = performance.now();
    const r = origGcs.apply(this, arguments);
    window.__c.gcs++; window.__c.gcs_ms += performance.now() - t;
    return r;
  };
  if (window.CanvasRenderingContext2D) {
    const origMt = CanvasRenderingContext2D.prototype.measureText;
    CanvasRenderingContext2D.prototype.measureText = function(){
      const t = performance.now();
      const r = origMt.apply(this, arguments);
      window.__c.mt++; window.__c.mt_ms += performance.now() - t;
      return r;
    };
  }
  const origQsa = Document.prototype.querySelectorAll;
  Document.prototype.querySelectorAll = function(){
    const t = performance.now();
    const r = origQsa.apply(this, arguments);
    window.__c.qsa++; window.__c.qsa_ms += performance.now() - t;
    return r;
  };
})();
"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    res = {}
    for name in ["index.html", "workbench.html"]:
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        ctx.add_init_script(COUNT_INIT)
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{PORT}/{name}", wait_until="load", timeout=120000)
        page.wait_for_timeout(700)
        res[name] = page.evaluate("() => window.__c")
        ctx.close()
    # workbench: count textWidth calls via wrapping after load not possible; instead evaluate raw measureText repeat cost
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto(f"http://127.0.0.1:{PORT}/workbench.html", wait_until="load", timeout=120000)
    page.wait_for_timeout(400)
    res["workbench_measureText_1000"] = page.evaluate("""() => {
        const c = document.createElement('canvas').getContext('2d');
        c.font = '400 14px "Segoe UI", "Microsoft YaHei", sans-serif';
        const t0 = performance.now();
        for (let i = 0; i < 1000; i++) c.measureText('Transformer 多头注意力层 ' + i);
        return +(performance.now() - t0).toFixed(1);
    }""")
    ctx.close()
    browser.close()

srv.shutdown()
(OUT / "api_counts.json").write_text(json.dumps(res, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(res, ensure_ascii=False, indent=1))
