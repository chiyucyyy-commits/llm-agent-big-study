import json
import threading
import time
from http.server import HTTPServer, SimpleHTTPRequestHandler
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
PORT = 8798
OUT = ROOT / "evidence" / "l18_scroll_trace.json"
TRACE = ROOT / ".ctx" / "perf_next" / "scroll_trace.json"
DOC = "docs/concept-glossary.md"
JS_NAMES = {
    "FunctionCall", "EvaluateScript", "RunMicrotasks", "v8.compile",
    "v8.compileModule", "v8.run", "v8.callFunction", "v8.evaluateModule",
}


class Quiet(SimpleHTTPRequestHandler):
    def log_message(self, *a):
        return


def union_ms(intervals):
    if not intervals:
        return 0.0
    intervals = sorted(intervals)
    total = 0.0
    cs, ce = intervals[0]
    for s, e in intervals[1:]:
        if s > ce:
            total += ce - cs
            cs, ce = s, e
        elif e > ce:
            ce = e
    return total + (ce - cs)


def main():
    srv = HTTPServer(("127.0.0.1", PORT), lambda *a, **k: Quiet(*a, directory=str(ROOT), **k))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    with sync_playwright() as p:
        b = p.chromium.launch(headless=False)
        page = b.new_page(viewport={"width": 1440, "height": 900})
        page.goto(f"http://127.0.0.1:{PORT}/index.html", wait_until="load", timeout=120000)
        page.wait_for_timeout(600)
        page.evaluate("(d) => showDoc(d)", DOC)
        page.wait_for_timeout(800)
        cdp = page.context.new_cdp_session(page)
        events = []
        cdp.on("Tracing.dataCollected", lambda e: events.extend(e.get("value", [])))
        done = []
        cdp.on("Tracing.tracingComplete", lambda e: done.append(e))
        cdp.send("Tracing.start", {"categories": "devtools.timeline,disabled-by-default-devtools.timeline,blink.user_timing,v8.execute", "transferMode": "ReportEvents"})
        box = page.locator("#rdMain").bounding_box()
        page.mouse.move(box["x"] + box["width"] / 2, box["y"] + box["height"] / 2)
        t0 = time.perf_counter()
        for _ in range(60):
            page.mouse.wheel(0, 500)
            page.wait_for_timeout(50)
        wall = (time.perf_counter() - t0) * 1000
        cdp.send("Tracing.end")
        for _ in range(100):
            if done:
                break
            page.wait_for_timeout(100)
        b.close()
    srv.shutdown()
    TRACE.write_text(json.dumps({"traceEvents": events}, ensure_ascii=False), encoding="utf-8")
    names = {}
    tids = {}
    for e in events:
        if e.get("ph") == "M" and e.get("name") == "thread_name":
            tids[(e.get("pid"), e.get("tid"))] = e.get("args", {}).get("name")
        if e.get("name") in ("thread_name", "process_name"):
            names.setdefault(e.get("name"), 0)
    main_keys = [k for k, v in tids.items() if v == "CrRendererMain"]
    main_key = main_keys[0] if main_keys else None
    xs = [e for e in events if e.get("ph") == "X" and main_key and (e.get("pid"), e.get("tid")) == main_key and e.get("dur", 0) > 0]
    ts_all = [e.get("ts", 0) for e in xs]
    win_s = min(ts_all) if ts_all else 0
    win_e = max((e.get("ts", 0) + e.get("dur", 0)) for e in xs) if xs else 1
    js_iv = []
    busy_iv = []
    cat_ms = {}
    for e in xs:
        s, en = e["ts"], e["ts"] + e["dur"]
        busy_iv.append((s, en))
        nm = e.get("name", "")
        cat = e.get("cat", "")
        cat_ms[nm] = cat_ms.get(nm, 0) + e["dur"]
        if nm in JS_NAMES or cat == "v8.execute" or "v8" in cat:
            js_iv.append((s, en))
    busy = union_ms(busy_iv) / 1000.0
    js = union_ms(js_iv) / 1000.0
    win = (win_e - win_s) / 1000.0
    top = sorted(cat_ms.items(), key=lambda kv: -kv[1])[:12]
    report = {
        "doc": DOC,
        "browser": "Chromium headed (Playwright)",
        "input": "60 wheel steps x 500px, 50ms apart",
        "wall_ms": round(wall, 1),
        "main_thread": {"pid": main_key[0], "tid": main_key[1]} if main_key else None,
        "trace_window_ms": round(win, 1),
        "main_thread_busy_ms": round(busy, 1),
        "js_ms": round(js, 1),
        "js_share_of_busy_pct": round(js / busy * 100, 2) if busy else None,
        "js_share_of_window_pct": round(js / win * 100, 2) if win else None,
        "top_events_ms": {k: round(v / 1000.0, 1) for k, v in top},
        "trace_events": len(events),
        "trace_file": ".ctx/perf_next/scroll_trace.json",
        "verdict": "downgrade_updateScrollUi_to_hygiene" if busy and js / busy * 100 < 20 else "keep_as_perf_item",
        "criterion": "js_share_of_busy_pct < 20 -> downgrade to hygiene",
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(report, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
