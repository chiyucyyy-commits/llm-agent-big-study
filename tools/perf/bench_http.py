import http.client
import json
import os
import tempfile
import statistics
import subprocess
import sys
import threading
import time
from pathlib import Path

import psutil

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(os.environ.get("PERF_OUT") or (Path(tempfile.gettempdir()) / "llmabs_perf"))
OUT.mkdir(parents=True, exist_ok=True)
STUDIO = ROOT / "studio"
PY = sys.executable
PORT = 5099

sys.path.insert(0, str(STUDIO))
import app as studio_app  # noqa: E402

arch_sizes = {}
for aid, arch in studio_app.ARCHS.items():
    g = len(json.dumps({"nodes": arch["nodes"], "edges": arch["edges"]}, ensure_ascii=False).encode())
    f = len(json.dumps(arch["flow"], ensure_ascii=False).encode())
    p = len(json.dumps(arch["paper"], ensure_ascii=False).encode())
    mods = arch["modules"]
    ms = {k: len(json.dumps(v, ensure_ascii=False).encode()) for k, v in mods.items()}
    top = sorted(ms.items(), key=lambda kv: -kv[1])[:3]
    arch_sizes[aid] = {"graph_bytes": g, "flow_bytes": f, "paper_bytes": p,
                       "modules": len(ms), "module_total_bytes": sum(ms.values()), "top_modules": top}

print("== payload sizes by arch ==")
for aid, v in sorted(arch_sizes.items(), key=lambda kv: -kv[1]["graph_bytes"]):
    print(aid, v)


def req(path, timeout=10):
    t0 = time.perf_counter()
    conn = http.client.HTTPConnection("127.0.0.1", PORT, timeout=timeout)
    conn.request("GET", path)
    r = conn.getresponse()
    ttfb = time.perf_counter() - t0
    body = r.read()
    total = time.perf_counter() - t0
    headers = dict(r.getheaders())
    conn.close()
    return r.status, len(body), ttfb, total, headers


proc = subprocess.Popen([PY, "-X", "utf8", str(STUDIO / "app.py"), "--port", str(PORT)],
                        cwd=str(STUDIO), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
ps = psutil.Process(proc.pid)
ready = False
for _ in range(100):
    try:
        st, n, a, b, h = req("/")
        ready = True
        break
    except Exception:
        time.sleep(0.1)
if not ready:
    print("server failed to start", proc.stderr.read().decode("utf-8", "ignore"))
    sys.exit(1)

print("\n== headers ==")
for path in ["/", "/a/llm_agent", "/api/llm_agent/graph", "/static/style.css"]:
    st, n, a, b, h = req(path)
    print(path, st, n, {k: v for k, v in h.items() if k.lower() not in ("server", "date")})

ROUTES = ["/", "/a/llm_agent", "/a/agent_harness", "/a/transformer",
          "/api/llm_agent/graph", "/api/llm_agent/flow", "/api/llm_agent/paper",
          "/static/style.css", "/static/station.js", "/static/graph_core.js"]

heavy_module = arch_sizes["llm_agent"]["top_modules"][0][0]
ROUTES.append("/api/llm_agent/module/" + heavy_module)

print("\n== sequential latency (30 runs after warmup) ==")
summary = {}
for path in ROUTES:
    for _ in range(3):
        req(path)
    c0 = ps.cpu_times().user + ps.cpu_times().system
    times, ttfbs, sizes = [], [], []
    for _ in range(30):
        st, n, a, b, h = req(path)
        times.append(b * 1000)
        ttfbs.append(a * 1000)
        sizes.append(n)
    c1 = ps.cpu_times().user + ps.cpu_times().system
    summary[path] = {
        "status": st, "bytes": sizes[0],
        "median_ms": round(statistics.median(times), 3),
        "p95_ms": round(sorted(times)[int(len(times) * 0.95) - 1], 3),
        "min_ms": round(min(times), 3), "max_ms": round(max(times), 3),
        "ttfb_median_ms": round(statistics.median(ttfbs), 3),
        "server_cpu_ms_per_req": round((c1 - c0) * 1000 / 30, 3),
    }
    print(path, summary[path])

print("\n== concurrency: 16 threads x 10 req ==")
for path in ["/", "/a/llm_agent", "/api/llm_agent/graph"]:
    res_times = []
    errs = []

    def worker():
        for _ in range(10):
            try:
                st, n, a, b, h = req(path)
                res_times.append(b * 1000)
                if st != 200:
                    errs.append(st)
            except Exception as e:
                errs.append(str(e))

    ths = [threading.Thread(target=worker) for _ in range(16)]
    t0 = time.perf_counter()
    for t in ths:
        t.start()
    for t in ths:
        t.join()
    wall = time.perf_counter() - t0
    print(path, "n", len(res_times), "wall_s", round(wall, 3), "rps", round(len(res_times) / wall, 1),
          "median_ms", round(statistics.median(res_times), 2), "p95_ms", round(sorted(res_times)[int(len(res_times) * 0.95) - 1], 2),
          "max_ms", round(max(res_times), 1), "errs", len(errs))

print("\n== all arches: graph endpoint latency (median of 10) ==")
graph_rows = []
for aid in studio_app.ARCHS:
    p = "/api/%s/graph" % aid
    ts = []
    for _ in range(10):
        st, n, a, b, h = req(p)
        ts.append(b * 1000)
    graph_rows.append((aid, n, round(statistics.median(ts), 2)))
for row in sorted(graph_rows, key=lambda r: -r[2]):
    print(row)

proc.terminate()
try:
    proc.wait(timeout=3)
except Exception:
    proc.kill()

out = OUT / "http_baseline.json"
out.write_text(json.dumps({"sizes": arch_sizes, "endpoints": summary, "graphs": graph_rows}, ensure_ascii=False, indent=2), encoding="utf-8")
print("written", out)
