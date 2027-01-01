#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""可复现性能基准：index/workbench 页面加载（交替 A/B）与 studio/app.py 本地服务。

依赖：playwright（Chromium）；psutil 可选（仅记录服务端进程 CPU）。
读数只写相对文件名、sha1 与指标，不写本机绝对路径。

用法：
  python -X utf8 tools/perf_bench.py page --kind index --cand index.html --out evidence/perf/index_after.json
  python -X utf8 tools/perf_bench.py page --kind index --base before.html --cand index.html --pairs 5 --out evidence/perf/index_ab.json
  python -X utf8 tools/perf_bench.py page --kind index --base before.html --cand index.html --pairs 4 --throttle 4 --out evidence/perf/index_ab_t4.json
  python -X utf8 tools/perf_bench.py studio --app-dir studio --out evidence/perf/studio_after.json
  python -X utf8 tools/perf_bench.py counts --files a.html b.html --out evidence/perf/api_counts.json
"""
import argparse
import hashlib
import http.client
import json
import socket
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

KEYS = ("TaskDuration", "ScriptDuration", "LayoutDuration", "RecalcStyleDuration", "LayoutCount", "RecalcStyleCount", "Nodes")
INIT_LT = """window.__lt=[];try{new PerformanceObserver(l=>{for(const e of l.getEntries())window.__lt.push(Math.round(e.duration))}).observe({entryTypes:['longtask']})}catch(e){}"""
INIT_COUNT = r"""
(() => {
  const st = { rect: { n: 0, ms: 0 }, gcs: { n: 0, ms: 0 }, mt: { n: 0, ms: 0 }, font: { n: 0 }, oh: { n: 0, ms: 0 } };
  window.__counts = st;
  const wrapFn = (proto, name, bucket) => {
    const d = Object.getOwnPropertyDescriptor(proto, name);
    if (!d || typeof d.value !== "function") return;
    const orig = d.value;
    proto[name] = function () {
      const t0 = performance.now();
      const r = orig.apply(this, arguments);
      st[bucket].n++; st[bucket].ms += performance.now() - t0;
      return r;
    };
  };
  const wrapGet = (proto, name, bucket) => {
    const d = Object.getOwnPropertyDescriptor(proto, name);
    if (!d || !d.get) return;
    const g = d.get;
    Object.defineProperty(proto, name, { configurable: true, get() {
      const t0 = performance.now();
      const r = g.call(this);
      st[bucket].n++; st[bucket].ms += performance.now() - t0;
      return r;
    } });
  };
  wrapFn(Element.prototype, "getBoundingClientRect", "rect");
  wrapFn(window, "getComputedStyle", "gcs");
  wrapGet(HTMLElement.prototype, "offsetHeight", "oh");
  if (window.CanvasRenderingContext2D) {
    wrapFn(CanvasRenderingContext2D.prototype, "measureText", "mt");
    const fd = Object.getOwnPropertyDescriptor(CanvasRenderingContext2D.prototype, "font");
    if (fd && fd.set) Object.defineProperty(CanvasRenderingContext2D.prototype, "font", { configurable: true, get: fd.get, set(v) { st.font.n++; fd.set.call(this, v); } });
  }
})();
"""
ROUTES = ["/", "/a/llm_agent", "/a/agent_harness", "/api/llm_agent/graph", "/api/llm_agent/flow",
          "/api/llm_agent/paper", "/static/style.css", "/static/station.js", "/static/graph_core.js"]
COUNT_JS = {
    "index": """() => ({
      stations: document.querySelectorAll('#stationGrid .station').length,
      dagNodes: document.querySelectorAll('#dagLanes .dag-node').length,
      dagLanes: document.querySelectorAll('#dagLanes .dag-lane').length,
      plCount: (document.getElementById('plCount') || {}).textContent || '',
      sidebarDocs: document.querySelectorAll('#rdLib .rd-item').length,
      theme: document.documentElement.dataset.theme || ''
    })""",
    "workbench": """() => ({
      tabs: document.querySelectorAll('#arch-tabs .arch-tab').length,
      nodes: document.querySelectorAll('#nodes .node').length,
      edges: document.querySelectorAll('#edges path').length,
      legend: document.querySelectorAll('#legend .lg').length,
      brand: (document.getElementById('brand-name') || {}).textContent || '',
      activeTab: (document.querySelector('#arch-tabs .arch-tab.active') || {}).textContent || '',
      pill: (document.getElementById('mode-pill') || {}).style ? document.getElementById('mode-pill').style.width : ''
    })""",
}
INTERACT_JS = {
    "index": """async () => {
      const t0 = performance.now();
      location.hash = '#/doc/docs/concept-glossary.md';
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      const openDoc_ms = performance.now() - t0;
      const title = document.getElementById('rdTitle').textContent;
      const toc = document.querySelectorAll('#rdToc a').length;
      location.hash = '';
      await new Promise(r => setTimeout(r, 250));
      const chips = document.querySelectorAll('.pl-tools .chip');
      const t1 = performance.now();
      if (chips.length) chips[Math.min(3, chips.length - 1)].click();
      const chipClick_ms = performance.now() - t1;
      document.getElementById('plClear') && document.getElementById('plClear').click();
      return {openDoc_ms: Math.round(openDoc_ms * 10) / 10, docTitle: title, docToc: toc,
              chipClick_ms: Math.round(chipClick_ms * 10) / 10};
    }""",
    "workbench": """async () => {
      const t0 = performance.now();
      location.hash = '#/a/rag';
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      const toRag_ms = performance.now() - t0;
      const rag = {nodes: document.querySelectorAll('#nodes .node').length,
                   brand: document.getElementById('brand-name').textContent};
      const t1 = performance.now();
      location.hash = '#/a/llm_agent';
      await new Promise(r => requestAnimationFrame(() => requestAnimationFrame(r)));
      const back_ms = performance.now() - t1;
      return {switchRag_ms: Math.round(toRag_ms * 10) / 10, switchBack_ms: Math.round(back_ms * 10) / 10, rag,
              brand: document.getElementById('brand-name').textContent};
    }""",
}


def sha1_file(path: Path) -> str:
    return hashlib.sha1(path.read_bytes()).hexdigest()[:12]


def stat_row(vals):
    vals = sorted(vals)
    return {
        "n": len(vals),
        "median": round(statistics.median(vals), 2) if vals else None,
        "min": round(min(vals), 2) if vals else None,
        "max": round(max(vals), 2) if vals else None,
        "p95": round(vals[int(len(vals) * 0.95) - 1], 2) if vals else None,
    }


def page_once(browser, path: Path, hash_part: str = "", throttle: int = 0):
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    page.add_init_script(INIT_LT)
    cdp = ctx.new_cdp_session(page)
    cdp.send("Performance.enable")
    if throttle > 1:
        cdp.send("Emulation.setCPUThrottlingRate", {"rate": throttle})
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    t0 = time.perf_counter()
    page.goto(path.resolve().as_uri() + hash_part, wait_until="load", timeout=180000)
    wall = (time.perf_counter() - t0) * 1000
    page.wait_for_timeout(500)
    metrics = {m["name"]: m["value"] for m in cdp.send("Performance.getMetrics")["metrics"]}
    extra = page.evaluate("""() => {
      const n = performance.getEntriesByType('navigation')[0];
      const paints = performance.getEntriesByType('paint');
      const fcp = paints.find(p => p.name === 'first-contentful-paint');
      const c = document.body.cloneNode(true);
      c.querySelectorAll('script').forEach(x => x.remove());
      return { dcl: n.domContentLoadedEventEnd, fcp: fcp ? fcp.startTime : null, lt: window.__lt,
               body: c.innerHTML };
    }""")
    row = {
        "wall_ms": round(wall, 1),
        "dcl_ms": round(extra["dcl"] or 0, 1),
        "fcp_ms": round(extra["fcp"] or 0, 1),
        "longtask_sum_ms": sum(extra["lt"] or []),
        "longtask_count": len(extra["lt"] or []),
        "longtask_max_ms": max(extra["lt"] or [0]),
        "dom_fp": hashlib.sha1(extra["body"].encode("utf-8")).hexdigest()[:16],
        "errors": len(errs),
    }
    for k in KEYS:
        row[k] = round(metrics.get(k, 0), 3)
    ctx.close()
    return row


def summarize(rows):
    keys = [k for k in rows[0] if k not in ("dom_fp", "errors")]
    out = {k: stat_row([r[k] for r in rows]) for k in keys}
    out["errors"] = sum(r["errors"] for r in rows)
    out["dom_fp"] = sorted(set(r["dom_fp"] for r in rows))
    return out


def page_checks(browser, kind: str, path: Path):
    ctx = browser.new_context(viewport={"width": 1440, "height": 900})
    page = ctx.new_page()
    errs = []
    page.on("pageerror", lambda e: errs.append(str(e)))
    page.goto(path.resolve().as_uri(), wait_until="load", timeout=180000)
    page.wait_for_timeout(500)
    counts = page.evaluate(COUNT_JS[kind])
    inter = page.evaluate(INTERACT_JS[kind])
    ctx.close()
    return {"counts": counts, "interactions": inter, "errors": len(errs)}


def cmd_page(args):
    from playwright.sync_api import sync_playwright

    cand = Path(args.cand).resolve()
    base = Path(args.base).resolve() if args.base else None
    res = {"kind": args.kind, "throttle": args.throttle, "cand": {"file": cand.name, "sha1": sha1_file(cand)}}
    if base:
        res["base"] = {"file": base.name, "sha1": sha1_file(base)}
    res["pairs"] = args.pairs

    with sync_playwright() as p:
        browser = p.chromium.launch()
        page_once(browser, cand, throttle=args.throttle)
        if base:
            page_once(browser, base, throttle=args.throttle)
        rows = {"cand": [], "base": []} if base else {"cand": []}
        for i in range(args.pairs):
            order = ("base", "cand") if (base and i % 2 == 0) else ("cand", "base") if base else ("cand",)
            for side in order:
                path = cand if side == "cand" else base
                rows[side].append(page_once(browser, path, throttle=args.throttle))
        res["runs"] = rows
        res["summary"] = {side: summarize(v) for side, v in rows.items()}
        res["cand_checks"] = page_checks(browser, args.kind, cand)
        if base:
            res["base_checks"] = page_checks(browser, args.kind, base)
        browser.close()

    s = res["summary"]
    head = f"kind={args.kind} cand={res['cand']['file']} sha1={res['cand']['sha1']}"
    if base:
        head += f" base={res['base']['file']} sha1={res['base']['sha1']}"
    print(head)
    keys = ("wall_ms", "dcl_ms", "fcp_ms", "longtask_sum_ms", "TaskDuration", "ScriptDuration",
            "LayoutDuration", "RecalcStyleDuration", "LayoutCount", "Nodes")
    for k in keys:
        c = s["cand"][k]
        line = f"  {k:22s} cand med={c['median']:>8} [{c['min']},{c['max']}]"
        if base:
            b = s["base"][k]
            line += f" | base med={b['median']:>8} [{b['min']},{b['max']}] | delta={c['median'] - b['median']:+.1f}"
        print(line)
    for side in ("cand", "base"):
        if side in s:
            print(f"  {side} dom_fp={s[side]['dom_fp']} errors={s[side]['errors']} checks={res[side + '_checks']['counts']} inter={res[side + '_checks']['interactions']}")
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("written", args.out)


def free_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return port


def _req(conn, path, headers=None):
    conn.request("GET", path, headers=headers or {})
    r = conn.getresponse()
    body = r.read()
    return r.status, len(body), dict(r.getheaders()), r.version


def cmd_studio(args):
    app_dir = Path(args.app_dir).resolve()
    port = free_port()
    proc = subprocess.Popen([sys.executable, "-X", "utf8", str(app_dir / "app.py"), "--port", str(port)],
                            cwd=str(app_dir), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    res = {"kind": "studio", "files": {n: sha1_file(app_dir / n) for n in ("app.py", "static/station.js", "static/graph_core.js")}}
    try:
        conn = None
        for _ in range(200):
            try:
                conn = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
                st, n, h, v = _req(conn, "/")
                conn.close()
                break
            except Exception:
                time.sleep(0.1)
        else:
            raise SystemExit("studio server did not start: " + proc.stderr.read().decode("utf-8", "ignore")[:500])

        headers = {}
        for path in ["/", "/a/llm_agent", "/api/llm_agent/graph", "/static/style.css"]:
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
            st, n, h, v = _req(c, path)
            c.close()
            headers[path] = {"status": st, "bytes": n, "cache_control": h.get("Cache-Control"), "etag": h.get("ETag"), "http_version": "1.1" if v == 11 else "1.0"}
        res["headers"] = headers

        cache = {}
        c = http.client.HTTPConnection("127.0.0.1", port, timeout=5)
        st, n, h, _ = _req(c, "/static/style.css")
        st2, n2, h2, _ = _req(c, "/static/style.css", {"If-None-Match": h.get("ETag", "")})
        st3, n3, h3, _ = _req(c, "/a/llm_agent")
        st4, n4, h4, _ = _req(c, "/a/llm_agent", {"If-None-Match": h3.get("ETag", "")})
        st5, n5, h5, _ = _req(c, "/api/llm_agent/graph")
        st6, n6, h6, _ = _req(c, "/api/llm_agent/graph", {"If-None-Match": h5.get("ETag", "x")})
        c.close()
        cache = {"static_first": [st, n], "static_revalidate": [st2, n2], "page_first": [st3, n3], "page_revalidate": [st4, n4],
                 "api_first": [st5, n5], "api_revalidate": [st6, n6]}
        res["cache"] = cache

        fresh = {}
        for path in ROUTES:
            for _ in range(3):
                c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
                _req(c, path)
                c.close()
            ts = []
            size = 0
            for _ in range(15):
                t0 = time.perf_counter()
                c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
                st, size, h, v = _req(c, path)
                c.close()
                ts.append((time.perf_counter() - t0) * 1000)
            fresh[path] = dict(stat_row(ts), bytes=size, status=st)
        res["fresh_connection_ms"] = fresh

        keep = {}
        for path in ROUTES:
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            for _ in range(3):
                _req(c, path)
            ts = []
            for _ in range(30):
                t0 = time.perf_counter()
                st, size, h, v = _req(c, path)
                ts.append((time.perf_counter() - t0) * 1000)
            c.close()
            keep[path] = dict(stat_row(ts), bytes=size, status=st)
        res["keepalive_ms"] = keep

        conc = {}
        for path, threads, per in (("/", 24, 8), ("/api/llm_agent/graph", 24, 8), ("/", 16, 10)):
            times, errs = [], []

            def worker():
                for _ in range(per):
                    try:
                        c = http.client.HTTPConnection("127.0.0.1", port, timeout=15)
                        t0 = time.perf_counter()
                        st, n, h, v = _req(c, path)
                        times.append((time.perf_counter() - t0) * 1000)
                        c.close()
                        if st != 200:
                            errs.append(f"status {st}")
                    except Exception as e:
                        errs.append(type(e).__name__)

            ths = [threading.Thread(target=worker) for _ in range(threads)]
            t0 = time.perf_counter()
            for t in ths:
                t.start()
            for t in ths:
                t.join()
            wall = time.perf_counter() - t0
            conc[f"{path} x{threads}x{per}"] = dict(stat_row(times), errors=len(errs), error_kinds=sorted(set(errs))[:5],
                                                     wall_s=round(wall, 3), requests=threads * per)
        res["concurrency"] = conc

        try:
            from playwright.sync_api import sync_playwright
            with sync_playwright() as p:
                browser = p.chromium.launch()
                brows = {}
                for label, route in (("station", "/a/llm_agent"), ("hub", "/")):
                    rows = []
                    for _ in range(3):
                        ctx = browser.new_context(viewport={"width": 1440, "height": 900})
                        page = ctx.new_page()
                        page.add_init_script(INIT_LT)
                        errs = []
                        page.on("pageerror", lambda e: errs.append(str(e)))
                        t0 = time.perf_counter()
                        page.goto(f"http://127.0.0.1:{port}{route}", wait_until="load", timeout=120000)
                        wall = (time.perf_counter() - t0) * 1000
                        page.wait_for_timeout(300)
                        extra = page.evaluate("""() => {
                          const n = performance.getEntriesByType('navigation')[0];
                          const paints = performance.getEntriesByType('paint');
                          const fcp = paints.find(p => p.name === 'first-contentful-paint');
                          return { ttfb: n.responseStart - n.requestStart, dcl: n.domContentLoadedEventEnd,
                                   load: n.loadEventEnd, fcp: fcp ? fcp.startTime : null, lt: window.__lt,
                                   nodes: document.querySelectorAll('#nodes .node').length,
                                   paths: document.querySelectorAll('#edges path').length };
                        }""")
                        rows.append({"wall_ms": round(wall, 1), "ttfb_ms": round(extra["ttfb"], 1), "dcl_ms": round(extra["dcl"], 1),
                                     "load_ms": round(extra["load"], 1), "fcp_ms": round(extra["fcp"] or 0, 1),
                                     "longtask_sum_ms": sum(extra["lt"] or []), "longtask_count": len(extra["lt"] or []),
                                     "nodes": extra["nodes"], "paths": extra["paths"], "errors": len(errs)})
                        ctx.close()
                    med = {}
                    for k in rows[0]:
                        if k in ("nodes", "paths"):
                            med[k] = rows[0][k]
                        else:
                            med[k] = stat_row([r[k] for r in rows])["median"]
                    brows[label] = {"median": med, "runs": rows}
                browser.close()
            res["browser"] = brows
        except ImportError:
            res["browser"] = "playwright not installed"
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=5)
        except Exception:
            proc.kill()

    print("studio files", res["files"])
    print("headers", json.dumps(res["headers"], ensure_ascii=False))
    print("cache", res["cache"])
    for path in ROUTES:
        print(f"  fresh {path:28s} med={fresh[path]['median']:>7} p95={fresh[path]['p95']:>7} | keepalive med={keep[path]['median']:>6} p95={keep[path]['p95']:>6}")
    for k, v in conc.items():
        print(f"  conc {k:32s} median={v['median']} p95={v['p95']} max={v['max']} errs={v['errors']} {v['error_kinds']}")
    if isinstance(res.get("browser"), dict):
        for k, v in res["browser"].items():
            print(f"  browser {k}: {v['median']}")
    if args.out:
        out = Path(args.out)
        if not out.is_absolute():
            out = ROOT / out
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(json.dumps(res, ensure_ascii=False, indent=1), encoding="utf-8")
        print("written", out)


def cmd_counts(args):
    from playwright.sync_api import sync_playwright

    out = {}
    for f in args.files:
        path = Path(f).resolve()
        with sync_playwright() as p:
            browser = p.chromium.launch()
            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            page.add_init_script(INIT_COUNT)
            page.goto(path.as_uri(), wait_until="load", timeout=180000)
            page.wait_for_timeout(500)
            res = page.evaluate("() => window.__counts")
            ctx.close()
            browser.close()
        row = {"file": path.name, "sha1": sha1_file(path)}
        for k, v in res.items():
            row[k + "_calls"] = v["n"]
            if "ms" in v:
                row[k + "_ms"] = round(v["ms"], 1)
        out[path.name] = row
        print(json.dumps(row, ensure_ascii=False))
    if args.out:
        o = Path(args.out)
        if not o.is_absolute():
            o = ROOT / o
        o.parent.mkdir(parents=True, exist_ok=True)
        o.write_text(json.dumps(out, ensure_ascii=False, indent=1), encoding="utf-8")
        print("written", args.out)


def main():
    ap = argparse.ArgumentParser()
    sub = ap.add_subparsers(dest="cmd", required=True)
    p1 = sub.add_parser("page")
    p1.add_argument("--kind", choices=["index", "workbench"], required=True)
    p1.add_argument("--cand", required=True)
    p1.add_argument("--base", default="")
    p1.add_argument("--pairs", type=int, default=5)
    p1.add_argument("--throttle", type=int, default=0)
    p1.add_argument("--out", default="")
    p1.set_defaults(func=cmd_page)
    p2 = sub.add_parser("studio")
    p2.add_argument("--app-dir", default="studio")
    p2.add_argument("--out", default="")
    p2.set_defaults(func=cmd_studio)
    p3 = sub.add_parser("counts")
    p3.add_argument("--files", nargs="+", required=True)
    p3.add_argument("--out", default="")
    p3.set_defaults(func=cmd_counts)
    args = ap.parse_args()
    args.func(args)


if __name__ == "__main__":
    main()
