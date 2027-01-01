import os
import tempfile
import http.client
import json
import statistics
import sys
import threading
import time
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = Path(os.environ.get("PERF_OUT") or (Path(tempfile.gettempdir()) / "llmabs_perf"))
OUT.mkdir(parents=True, exist_ok=True)
STUDIO = ROOT / "studio"
sys.path.insert(0, str(STUDIO))
import app as studio_app  # noqa: E402

Base = studio_app.StudioHandler


class NodelayHandler(Base):
    disable_nagle_algorithm = True


class NodelayKeepAlive(NodelayHandler):
    protocol_version = "HTTP/1.1"


class ServerTimingMixin:
    """记录服务端从进入 do_GET 到写完响应的耗时"""

    def _send(self, code, body, ctype):
        t0 = time.perf_counter()
        self.send_response(code)
        self.send_header("Content-Type", ctype)
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        t1 = time.perf_counter()
        self.wfile.write(body)
        t2 = time.perf_counter()
        st = getattr(self.server, "timings", None)
        if st is not None:
            st.append((t1 - t0, t2 - t0))


class TimedOriginal(ServerTimingMixin, Base):
    pass


class TimedNodelay(ServerTimingMixin, NodelayHandler):
    pass


def run_variant(name, handler_cls, paths, n=60, keepalive=False):
    srv = ThreadingHTTPServer(("127.0.0.1", 0), handler_cls)
    srv.timings = []
    port = srv.server_address[1]
    th = threading.Thread(target=srv.serve_forever, daemon=True)
    th.start()
    out = {"variant": name, "routes": {}}
    for path in paths:
        # warmup
        for _ in range(3):
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
            c.request("GET", path)
            r = c.getresponse()
            r.read()
            c.close()
        srv.timings.clear()
        times = []
        conn = None
        for _ in range(n):
            t0 = time.perf_counter()
            if keepalive:
                if conn is None:
                    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
                conn.request("GET", path)
                r = conn.getresponse()
                body = r.read()
            else:
                c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
                c.request("GET", path)
                r = c.getresponse()
                body = r.read()
                c.close()
            times.append((time.perf_counter() - t0) * 1000)
        if conn:
            conn.close()
        srv_t = [t[1] * 1000 for t in srv.timings]
        srv_hdr = [t[0] * 1000 for t in srv.timings]
        s = sorted(times)
        out["routes"][path] = {
            "median": round(statistics.median(s), 2),
            "p90": round(s[int(n * 0.9) - 1], 2),
            "p95": round(s[int(n * 0.95) - 1], 2),
            "max": round(s[-1], 2),
            "gt100ms": sum(1 for x in s if x > 100),
            "server_median": round(statistics.median(srv_t), 2) if srv_t else None,
            "server_header_write_median": round(statistics.median(srv_hdr), 2) if srv_hdr else None,
            "body_bytes": len(body),
        }
    srv.shutdown()
    srv.server_close()
    return out


paths = ["/", "/api/llm_agent/graph", "/static/style.css"]
results = []
results.append(run_variant("A_original", TimedOriginal, paths))
results.append(run_variant("B_nodelay", TimedNodelay, paths))
results.append(run_variant("C_nodelay_http11_keepalive", NodelayKeepAlive, paths, keepalive=True))
for r in results:
    print(json.dumps(r, ensure_ascii=False))

# 检查原始版本在纯 socket 下是否出现 ~200ms 延迟块
srv = ThreadingHTTPServer(("127.0.0.1", 0), Base)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()
lat = []
for _ in range(80):
    t0 = time.perf_counter()
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=10)
    c.request("GET", "/")
    r = c.getresponse()
    r.read()
    c.close()
    lat.append(round((time.perf_counter() - t0) * 1000, 1))
srv.shutdown()
print("original raw latencies(ms):", lat)

(OUT / "nagle_ab.json").write_text(
    json.dumps({"variants": results, "raw_original_ms": lat}, ensure_ascii=False, indent=2), encoding="utf-8")
