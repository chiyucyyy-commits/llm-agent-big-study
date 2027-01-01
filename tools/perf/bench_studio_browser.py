import os
import tempfile
import json
import queue
import statistics
import sys
import threading
import time
from collections import deque
from http.server import HTTPServer, ThreadingHTTPServer
from pathlib import Path
from socketserver import TCPServer

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "studio"
OUT = Path(os.environ.get("PERF_OUT") or (Path(tempfile.gettempdir()) / "llmabs_perf"))
OUT.mkdir(parents=True, exist_ok=True)
sys.path.insert(0, str(STUDIO))
import app as studio_app  # noqa: E402

Base = studio_app.StudioHandler


class KeepAlive(Base):
    protocol_version = "HTTP/1.1"


class PoolServer(TCPServer):
    allow_reuse_address = True
    daemon_threads = True

    def __init__(self, addr, handler, workers=8):
        super().__init__(addr, handler)
        self.q = queue.Queue()
        for _ in range(workers):
            threading.Thread(target=self._worker, daemon=True).start()

    def _worker(self):
        while True:
            item = self.q.get()
            if item is None:
                return
            request, client_address = item
            try:
                self.finish_request(request, client_address)
            except Exception:
                self.handle_error(request, client_address)
            finally:
                self.shutdown_request(request)

    def process_request(self, request, client_address):
        self.q.put((request, client_address))


class PoolKeepAlive(KeepAlive):
    disable_nagle_algorithm = True
    timeout = 8


def start(kind):
    if kind == "A_original":
        srv = ThreadingHTTPServer(("127.0.0.1", 0), Base)
    elif kind == "B_threading_keepalive":
        srv = ThreadingHTTPServer(("127.0.0.1", 0), KeepAlive)
    elif kind == "C_single_thread":
        srv = HTTPServer(("127.0.0.1", 0), Base)
    elif kind == "D_pool8_keepalive":
        srv = PoolServer(("127.0.0.1", 0), PoolKeepAlive, workers=8)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


with sync_playwright() as p:
    browser = p.chromium.launch()
    out = {}
    for kind in ["A_original", "B_threading_keepalive", "C_single_thread", "D_pool8_keepalive"]:
        srv = start(kind)
        port = srv.server_address[1]
        rows = {"hub": [], "station": []}
        for run in range(2):
            ctx = browser.new_context(viewport={"width": 1440, "height": 900})
            page = ctx.new_page()
            t0 = time.perf_counter()
            page.goto(f"http://127.0.0.1:{port}/", wait_until="load", timeout=60000)
            hub_ms = (time.perf_counter() - t0) * 1000
            hub_nav = page.evaluate("() => { const n = performance.getEntriesByType('navigation')[0]; return {dcl: n.domContentLoadedEventEnd - n.startTime, load: n.loadEventEnd - n.startTime}; }")
            rows["hub"].append({"wall_ms": round(hub_ms, 1), **{k: round(v, 1) for k, v in hub_nav.items()}})

            t0 = time.perf_counter()
            page.goto(f"http://127.0.0.1:{port}/a/llm_agent", wait_until="commit", timeout=60000)
            # 轮询直到节点渲染出来（graph + flow 都已拉取并绘制）
            ready_ms = None
            while time.perf_counter() - t0 < 30:
                try:
                    n = page.evaluate("() => { const c = document.getElementById('nodes'); return c ? c.children.length : 0; }")
                except Exception:
                    n = 0
                if n and n > 0:
                    ready_ms = (time.perf_counter() - t0) * 1000
                    break
                time.sleep(0.02)
            res = page.evaluate("""() => { const es = performance.getEntriesByType('resource'); const n = performance.getEntriesByType('navigation')[0];
                return { nav_dcl: n.domContentLoadedEventEnd - n.startTime, nav_load: n.loadEventEnd - n.startTime,
                         res: es.map(e => ({n: e.name.split('/').slice(-2).join('/'), d: Math.round(e.duration), ttfb: Math.round(e.responseStart - e.startTime)})) }; }""")
            rows["station"].append({"wall_ready_ms": round(ready_ms or -1, 1), "nav_dcl": round(res["nav_dcl"], 1), "nav_load": round(res["nav_load"], 1), "resources": res["res"]})
            ctx.close()
        srv.shutdown()
        srv.server_close()
        out[kind] = rows
        print("==", kind)
        for k, v in rows.items():
            print(" ", k, json.dumps(v, ensure_ascii=False))
    browser.close()

(OUT / "studio_browser_variants.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
