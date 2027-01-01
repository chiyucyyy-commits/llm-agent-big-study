import socket
import statistics
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer, HTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "studio"
sys.path.insert(0, str(STUDIO))
import app as studio_app  # noqa: E402

REQ = b"GET / HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n"


def breakdown(port, n=40, req=REQ):
    rows = []
    for _ in range(n):
        t0 = time.perf_counter()
        s = socket.create_connection(("127.0.0.1", port), timeout=10)
        t1 = time.perf_counter()
        s.sendall(req)
        t2 = time.perf_counter()
        first = s.recv(65536)
        t3 = time.perf_counter()
        rest = b""
        while True:
            chunk = s.recv(65536)
            if not chunk:
                break
            rest += chunk
        t4 = time.perf_counter()
        s.close()
        t5 = time.perf_counter()
        rows.append([(t1 - t0) * 1000, (t2 - t1) * 1000, (t3 - t2) * 1000, (t4 - t3) * 1000, (t5 - t4) * 1000, (t4 - t0) * 1000])
    cols = list(zip(*rows))
    names = ["connect", "send", "wait_first_byte", "read_rest", "close", "total_to_last_byte"]
    return {nm: {"median": round(statistics.median(c), 2), "p95": round(sorted(c)[int(n * .95) - 1], 2), "max": round(max(c), 1)} for nm, c in zip(names, cols)}


class Trivial(BaseHTTPRequestHandler):
    def log_message(self, *a):
        return

    def do_GET(self):
        body = b"x" * 2000
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)


def serve(cls):
    srv = cls(("127.0.0.1", 0), Trivial if cls is not None else None)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv


print("1) studio ThreadingHTTPServer (original handler):")
srv1 = ThreadingHTTPServer(("127.0.0.1", 0), studio_app.StudioHandler)
threading.Thread(target=srv1.serve_forever, daemon=True).start()
print(breakdown(srv1.server_address[1]))
srv1.shutdown()

print("2) plain ThreadingHTTPServer trivial handler:")
srv2 = ThreadingHTTPServer(("127.0.0.1", 0), Trivial)
threading.Thread(target=srv2.serve_forever, daemon=True).start()
print(breakdown(srv2.server_address[1]))
srv2.shutdown()

print("3) single-thread HTTPServer trivial handler:")
srv3 = HTTPServer(("127.0.0.1", 0), Trivial)
threading.Thread(target=srv3.serve_forever, daemon=True).start()
print(breakdown(srv3.server_address[1]))
srv3.shutdown()

print("4) studio handler, client sends HTTP/1.0 request:")
srv4 = ThreadingHTTPServer(("127.0.0.1", 0), studio_app.StudioHandler)
threading.Thread(target=srv4.serve_forever, daemon=True).start()
print(breakdown(srv4.server_address[1], req=b"GET / HTTP/1.0\r\nHost: 127.0.0.1\r\n\r\n"))
srv4.shutdown()
