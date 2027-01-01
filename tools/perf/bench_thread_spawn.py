import socket
import statistics
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

EVENTS = []


class T(BaseHTTPRequestHandler):
    def log_message(self, *a):
        return

    def setup(self):
        EVENTS.append(("setup", time.perf_counter()))
        super().setup()

    def handle_one_request(self):
        EVENTS.append(("handle_enter", time.perf_counter()))
        super().handle_one_request()
        EVENTS.append(("handle_exit", time.perf_counter()))

    def do_GET(self):
        EVENTS.append(("do_get", time.perf_counter()))
        body = b"x" * 2000
        self.send_response(200)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        EVENTS.append(("headers_sent", time.perf_counter()))
        self.wfile.write(body)
        self.wfile.flush()
        EVENTS.append(("body_sent", time.perf_counter()))


class S(ThreadingHTTPServer):
    def process_request(self, request, client_address):
        EVENTS.append(("accepted", time.perf_counter()))
        super().process_request(request, client_address)


srv = S(("127.0.0.1", 0), T)
port = srv.server_address[1]
threading.Thread(target=srv.serve_forever, daemon=True).start()

for i in range(15):
    EVENTS.clear()
    s = socket.create_connection(("127.0.0.1", port), timeout=10)
    t_send = time.perf_counter()
    s.sendall(b"GET / HTTP/1.1\r\nHost: 127.0.0.1\r\nConnection: close\r\n\r\n")
    data = s.recv(65536)
    t_recv = time.perf_counter()
    s.close()
    ev = dict(EVENTS)
    if "accepted" in ev and "body_sent" in ev:
        print("accept->setup %.1f | setup->handle %.1f | handle->do_get %.1f | do_get->hdr %.1f | hdr->body %.1f | total from send %.1f" % (
            (ev["setup"] - ev["accepted"]) * 1000,
            (ev["handle_enter"] - ev["setup"]) * 1000,
            (ev["do_get"] - ev["handle_enter"]) * 1000,
            (ev["headers_sent"] - ev["do_get"]) * 1000,
            (ev["body_sent"] - ev["headers_sent"]) * 1000,
            (t_recv - t_send) * 1000,
        ))
    else:
        print("missing events", list(ev))
srv.shutdown()
