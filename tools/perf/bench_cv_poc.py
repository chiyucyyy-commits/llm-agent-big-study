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
PORT = 8773


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        return


srv = HTTPServer(("127.0.0.1", PORT), lambda *a, **k: Quiet(*a, directory=str(ROOT), **k))
threading.Thread(target=srv.serve_forever, daemon=True).start()

CSS = """
#rdContent > * { content-visibility: auto; contain-intrinsic-size: auto 48px; }
#rdContent > table, #rdContent > .table-wrap { content-visibility: auto; contain-intrinsic-size: auto 120px; }
"""

DOCS = ["stations/04_loop_harness/讲义.md", "docs/concept-glossary.md", "docs/agent-concepts-deep-dive.md", "prompt_lab/library.md"]


def run(page, css):
    res = {}
    for d in DOCS:
        page.evaluate("() => { location.hash = ''; }")
        page.wait_for_timeout(350)
        page.evaluate("""(d) => {
            const p = DOCS[d]; const at = DOC_AT[d];
            let body = p; const tm = p.match(/^#\\s+(.+?)\\s*#*\\s*$/m); if (tm) body = p.slice(0, tm.index) + p.slice(tm.index + tm[0].length);
            const ctx = { docPath: d, hCount: 0, toc: [] }; ctx.inline = makeInline(ctx);
            window.__html = renderBlocks(body.replace(/\\r\\n?/g, '\\n').split('\\n'), ctx);
            window.__toc = ctx.toc;
        }""", d)
        r = page.evaluate("""async (d) => {
            document.body.classList.add('reading');
            document.getElementById('reader').classList.add('open');
            const el = document.getElementById('rdContent');
            const t0 = performance.now();
            el.innerHTML = window.__html;
            const t1 = performance.now();
            decorateEvidence(el);
            const t2 = performance.now();
            const h = el.offsetHeight;
            const t3 = performance.now();
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            const t4 = performance.now();
            return {innerHTML_ms: +(t1 - t0).toFixed(1), decorate_ms: +(t2 - t1).toFixed(1), layout_ms: +(t3 - t2).toFixed(1), toPaint_ms: +(t4 - t0).toFixed(1), height: h};
        }""", d)
        res[d] = r
    return res


with sync_playwright() as p:
    browser = p.chromium.launch()
    out = {}
    for label, css in [("baseline_no_cv", None), ("cv_auto", CSS)]:
        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
        page = ctx.new_page()
        page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
        page.wait_for_timeout(500)
        if css:
            page.add_style_tag(content=css)
        # 预热字体/样式：先开一次小文档
        page.evaluate("() => { showDoc('README.md'); }")
        page.wait_for_timeout(300)
        out[label] = run(page, css)
        ctx.close()
        print("==", label)
        print(json.dumps(out[label], ensure_ascii=False, indent=1))
    browser.close()

srv.shutdown()
(OUT / "content_visibility_poc.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
