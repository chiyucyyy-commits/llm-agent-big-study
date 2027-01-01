import json
import sys
import time
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "evidence" / "l17_workbench_cold.json"
BASE = ROOT / ".ctx" / "perf_next" / "wb_baseline.json"
TARGET = (ROOT / "workbench.html").as_uri()
INIT = """
window.__lt = [];
new PerformanceObserver((list) => {
  for (const e of list.getEntries()) window.__lt.push({start: e.startTime, dur: e.duration});
}).observe({type: 'longtask', buffered: true});
"""


def main():
    rows = []
    with sync_playwright() as p:
        b = p.chromium.launch()
        for i in range(3):
            ctx = b.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            page.add_init_script(INIT)
            errs = []
            page.on("pageerror", lambda e: errs.append(str(e)))
            t0 = time.perf_counter()
            page.goto(TARGET, wait_until="load", timeout=60000)
            wall = (time.perf_counter() - t0) * 1000
            page.wait_for_timeout(1200)
            data = page.evaluate("""() => {
              const lt = window.__lt || [];
              const nav = performance.getEntriesByType('navigation')[0] || {};
              return {
                longtask_count: lt.length,
                max_longtask_ms: lt.length ? Math.max(...lt.map(x => x.dur)) : 0,
                total_longtask_ms: lt.reduce((s, x) => s + x.dur, 0),
                dcl_ms: nav.domContentLoadedEventEnd || 0,
                load_ms: nav.loadEventEnd || 0,
                nodes: document.querySelectorAll('svg *').length,
                arch_tabs: document.querySelectorAll('.arch-tab').length,
                json_tag: !!document.getElementById('archData'),
                json_tag_type: document.getElementById('archData') ? document.getElementById('archData').type : null,
                title: document.title,
              };
            }""")
            data.update({"wall_load_ms": round(wall, 1), "errors": errs, "run": i + 1})
            rows.append(data)
            ctx.close()
        b.close()
    max_lt = max(r["max_longtask_ms"] for r in rows)
    ok = max_lt < 250 and all(not r["errors"] for r in rows) and all(r["arch_tabs"] == 21 and r["json_tag"] for r in rows)
    report = {
        "target": "workbench.html (file://)",
        "criterion": "max longtask < 250 ms, file:// 可打开且 21 站渲染",
        "pass": ok,
        "runs": rows,
        "summary": {
            "max_longtask_ms": [round(r["max_longtask_ms"], 1) for r in rows],
            "dcl_ms": [round(r["dcl_ms"], 1) for r in rows],
            "max_longtask_worst": round(max_lt, 1),
            "arch_tabs": rows[0]["arch_tabs"],
            "json_tag": rows[0]["json_tag"],
        },
    }
    if BASE.exists():
        base = json.loads(BASE.read_text(encoding="utf-8"))
        report["baseline"] = {
            "runs": base.get("rows", []),
            "max_longtask_ms": [r["max_longtask_ms"] for r in base.get("rows", [])],
        }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps({"pass": ok, "summary": report["summary"]}, ensure_ascii=False))
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
