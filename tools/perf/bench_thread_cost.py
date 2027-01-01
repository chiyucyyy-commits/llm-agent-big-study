import statistics
import threading
import time
from concurrent.futures import ThreadPoolExecutor

starts = []
for _ in range(60):
    ev = threading.Event()
    t0 = time.perf_counter()

    def run():
        starts.append((time.perf_counter() - t0) * 1000)
        ev.set()

    th = threading.Thread(target=run)
    th.start()
    ev.wait()
    th.join()

s = sorted(starts)
print("new Thread().start() -> target run (ms): median %.2f p90 %.2f max %.2f min %.2f" % (
    statistics.median(s), s[int(len(s) * .9)], max(s), min(s)))
print("samples:", [round(x, 1) for x in starts])

pool = ThreadPoolExecutor(max_workers=4)
lat = []
for _ in range(40):
    t0 = time.perf_counter()
    pool.submit(lambda: None).result()
    lat.append((time.perf_counter() - t0) * 1000)
pool.shutdown()
print("prestarted pool submit->run (ms): median %.2f max %.2f" % (statistics.median(lat), max(lat)))
