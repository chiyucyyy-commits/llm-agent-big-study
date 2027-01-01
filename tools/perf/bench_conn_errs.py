import http.client
import sys
import threading
import time
from collections import Counter
from http.server import ThreadingHTTPServer
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
STUDIO = ROOT / "studio"
sys.path.insert(0, str(STUDIO))
import app as studio_app  # noqa: E402

print("ThreadingHTTPServer.request_queue_size =", ThreadingHTTPServer.request_queue_size)
srv = ThreadingHTTPServer(("127.0.0.1", 0), studio_app.StudioHandler)
srv_port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

errs = Counter()
lat = []


def worker():
    for _ in range(8):
        try:
            t0 = time.perf_counter()
            c = http.client.HTTPConnection("127.0.0.1", srv_port, timeout=5)
            c.request("GET", "/")
            r = c.getresponse()
            r.read()
            c.close()
            lat.append((time.perf_counter() - t0) * 1000)
        except Exception as e:
            errs[type(e).__name__ + ": " + str(e)[:60]] += 1


ths = [threading.Thread(target=worker) for _ in range(24)]
t0 = time.perf_counter()
for t in ths:
    t.start()
for t in ths:
    t.join()
wall = time.perf_counter() - t0
lat.sort()
print("24 threads x 8 req: ok", len(lat), "errs", dict(errs))
if lat:
    print("wall %.2fs rps %.1f median %.1fms p95 %.1fms max %.1fms" % (wall, len(lat) / wall, lat[len(lat) // 2], lat[int(len(lat) * .95)], lat[-1]))
srv.shutdown()
