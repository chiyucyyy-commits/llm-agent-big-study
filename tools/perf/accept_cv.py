import json
import sys
import threading
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "evidence" / "cv_acceptance.json"
PORT = 8799
DOCS = [
    "docs/concept-glossary.md",
    "prompt_lab/library.md",
    "docs/agent-concepts-deep-dive.md",
    "stations/04_loop_harness/讲义.md",
]


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        return


MEASURE = r"""
async (arg) => {
  const paths = arg.paths;
  const mode = arg.mode;
  const out = {};
  for (const path of paths) {
    const t0 = performance.now();
    showDoc(path);
    const syncMs = performance.now() - t0;
    await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
    const c = document.getElementById('rdContent');
    const main = document.getElementById('rdMain');
    const rc = getComputedStyle(c);
    const res = {
      offsetHeight: c.offsetHeight,
      scrollHeight: c.scrollHeight,
      lineHeight: parseFloat(rc.lineHeight) || 30.72,
      syncMs: +syncMs.toFixed(1),
      search: {},
      anchors: [],
    };
    if (mode === 'cv') {
      const kw = (document.getElementById('rdTitle').textContent || '').slice(0, 2) || '评测';
      res.search = { kw, windowFind: window.find(kw), inDom: (c.textContent || '').includes(kw) };
      main.scrollTop = 0;
      await new Promise(r => requestAnimationFrame(r));
    }
    const heads = Array.from(c.querySelectorAll('h2[id],h3[id]'));
    const picks = [heads[Math.floor(heads.length * 0.15)], heads[Math.floor(heads.length * 0.5)], heads[Math.floor(heads.length * 0.85)]].filter(Boolean);
    for (const h of picks) {
      main.scrollTop = 0;
      await new Promise(r => requestAnimationFrame(r));
      scrollToHeading(h.id);
      let last = -1;
      let stable = 0;
      for (let i = 0; i < 40; i++) {
        await new Promise(r => setTimeout(r, 100));
        const st = main.scrollTop;
        if (Math.abs(st - last) < 0.5) stable++;
        else stable = 0;
        last = st;
        if (stable >= 4) break;
      }
      res.anchors.push({ id: h.id, top: +(h.getBoundingClientRect().top - main.getBoundingClientRect().top).toFixed(1) });
    }
    out[path] = res;
  }
  return out;
}
"""


def main():
    srv = HTTPServer(("127.0.0.1", PORT), lambda *a, **k: Quiet(*a, directory=str(ROOT), **k))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch()
        page = b.new_page(viewport={"width": 1440, "height": 900})
        page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
        page.wait_for_timeout(500)
        page.add_style_tag(content="#rdContent > *{content-visibility:visible !important}")
        base = page.evaluate(MEASURE, {"paths": DOCS, "mode": "base"})
        page.close()
        page = b.new_page(viewport={"width": 1440, "height": 900})
        page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
        page.wait_for_timeout(500)
        cand = page.evaluate(MEASURE, {"paths": DOCS, "mode": "cv"})
        page.close()
        b.close()
    srv.shutdown()
    report = {"checks": {}, "docs": {}, "pass": True}
    for d in DOCS:
        bd, cd = base[d], cand[d]
        err_pct = abs(cd["offsetHeight"] - bd["offsetHeight"]) / bd["offsetHeight"] * 100
        anchor_deltas = [abs(c["top"] - b["top"]) for c, b in zip(cd["anchors"], bd["anchors"])]
        anchor_abs = [abs(c["top"] - 26.0) for c in cd["anchors"]]
        line = cd["lineHeight"]
        ok_h = err_pct < 5.0
        ok_a = all(x <= line for x in anchor_abs)
        ok_s = bool(cd["search"].get("windowFind")) and bool(cd["search"].get("inDom"))
        if not (ok_h and ok_a and ok_s):
            report["pass"] = False
        report["docs"][d] = {
            "base_offsetHeight": bd["offsetHeight"],
            "cv_offsetHeight": cd["offsetHeight"],
            "height_err_pct": round(err_pct, 2),
            "lineHeight": line,
            "anchor_abs": anchor_abs,
            "anchor_delta": [round(x, 1) for x in anchor_deltas],
            "search": cd["search"],
            "sync_ms": {"base": bd["syncMs"], "cv": cd["syncMs"]},
            "ok": {"height_lt_5pct": ok_h, "anchor_le_1line": ok_a, "search": ok_s},
        }
    report["checks"] = {
        "offsetHeight_lt_5pct": all(v["ok"]["height_lt_5pct"] for v in report["docs"].values()),
        "anchor_le_1line": all(v["ok"]["anchor_le_1line"] for v in report["docs"].values()),
        "search_available": all(v["ok"]["search"] for v in report["docs"].values()),
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for d, v in report["docs"].items():
        print(d, "h", v["base_offsetHeight"], "->", v["cv_offsetHeight"], f"err {v['height_err_pct']}%", "anchor", v["anchor_abs"], "search", v["search"], "sync", v["sync_ms"])
    print("checks", report["checks"], "PASS" if report["pass"] else "FAIL")
    return 0 if report["pass"] else 1


if __name__ == "__main__":
    sys.exit(main())
