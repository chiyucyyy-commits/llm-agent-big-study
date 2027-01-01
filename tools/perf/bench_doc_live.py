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
PORT = 8768


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        return


srv = HTTPServer(("127.0.0.1", PORT), lambda *a, **k: Quiet(*a, directory=str(ROOT), **k))
threading.Thread(target=srv.serve_forever, daemon=True).start()

LIVE_JS = r"""
(path) => {
  // 打开 reader 后，在真实 DOM 中逐阶段计时：先切到另一篇小文档，再测目标文档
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
  rdContent.innerHTML = html;
  const t2 = performance.now();
  decorateEvidence(rdContent);
  const t3 = performance.now();
  const h = rdContent.offsetHeight;
  const t4 = performance.now();
  // TOC 构建 + 逐个 getBoundingClientRect（模拟 updateScrollUi 的 TOC 扫描）
  rdToc.innerHTML = '<p class="rd-toc-title">目录</p>' + ctx.toc.map(t => `<a href="#${t.id}" data-h="${t.id}" class="${t.level === 3 ? 'lv3' : 'lv2'}">${escHtml(t.text)}</a>`).join("");
  const links = Array.from(rdToc.querySelectorAll("a[data-h]"));
  const t5 = performance.now();
  const line = rdMain.getBoundingClientRect().top + 110;
  links.forEach(a => { const el = document.getElementById(a.dataset.h); if (el) el.getBoundingClientRect(); });
  const t6 = performance.now();
  return {raw_chars: raw.length, toc_entries: links.length, dom_nodes: rdContent.querySelectorAll("*").length,
          renderBlocks_ms: +(t1 - t0).toFixed(1), innerHTML_ms: +(t2 - t1).toFixed(1),
          decorateEvidence_ms: +(t3 - t2).toFixed(1), layout_ms: +(t4 - t3).toFixed(1),
          toc_html_ms: +(t5 - t4).toFixed(1), toc_rects_ms: +(t6 - t5).toFixed(1), height: h};
}
"""

with sync_playwright() as p:
    browser = p.chromium.launch()
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
    page.wait_for_timeout(400)
    page.evaluate("() => { location.hash = '#/doc/' + encodeURIComponent('README.md'); }")
    page.wait_for_timeout(500)
    out = {}
    for d in ["stations/04_loop_harness/讲义.md", "docs/concept-glossary.md", "docs/agent-concepts-deep-dive.md", "prompt_lab/library.md"]:
        out[d] = page.evaluate(LIVE_JS, d)
    # 完整重开该文档的端到端（走 showDoc 路径）
    e2e = {}
    for d in ["stations/04_loop_harness/讲义.md", "docs/agent-concepts-deep-dive.md"]:
        r = page.evaluate("""async (p) => {
            const t0 = performance.now();
            showDoc(p);
            const t1 = performance.now();
            await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
            const t2 = performance.now();
            return {showDoc_sync_ms: +(t1 - t0).toFixed(1), toPaint_ms: +(t2 - t0).toFixed(1)};
        }""", d)
        e2e[d] = r
    out["showDoc_e2e"] = e2e
    ctx.close()
    browser.close()

srv.shutdown()
(OUT / "doc_live_stages.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
