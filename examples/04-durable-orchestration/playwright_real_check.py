import importlib.metadata
import json
import socket
import sys
import tempfile
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

from durable_orchestrator import AmbiguousDelivery, DurableOrchestrator, LOCATOR, StaleReference

PAGE_HTML = """<!doctype html>
<html lang="zh"><head><meta charset="utf-8"><title>投递 J101</title></head>
<body>
<h1>Python 后端实习生 J101</h1>
<form id="apply-form">
<input type="hidden" id="idem" name="idem">
<button id="submit-btn" type="submit">提交申请</button>
</form>
<div id="status"></div>
<script>
const key = new URLSearchParams(location.search).get('op');
const endpoint = '__ENDPOINT__';
document.getElementById('idem').value = key;
document.getElementById('apply-form').addEventListener('submit', async (event) => {
  event.preventDefault();
  try {
    const response = await fetch(endpoint, {
      method: 'POST',
      headers: {'Content-Type': 'application/json', 'Idempotency-Key': key},
      body: JSON.stringify({job_id: 'J101', candidate: 'c-001'})
    });
    const data = await response.json();
    document.getElementById('status').textContent = '已提交 ' + data.record_id;
    window.__lastReceipt = data;
  } catch (err) {
    document.getElementById('status').textContent = '网络异常';
  }
});
</script>
</body></html>
"""

RERENDER_JS = """
() => {
  const old = document.getElementById('submit-btn');
  const fresh = document.createElement('button');
  fresh.id = 'submit-btn';
  fresh.type = 'submit';
  fresh.textContent = '提交申请';
  old.replaceWith(fresh);
}
"""


class RemoteAppStore:
    def __init__(self):
        self.lock = threading.Lock()
        self.records = {}
        self.commit_count = 0
        self.post_log = []

    def submit(self, idempotency_key, payload):
        with self.lock:
            self.post_log.append(idempotency_key)
            if idempotency_key in self.records:
                return {**self.records[idempotency_key], "deduplicated": True}
            self.commit_count += 1
            receipt = {"record_id": "APP-%04d" % self.commit_count, "idempotency_key": idempotency_key, "payload": payload}
            self.records[idempotency_key] = receipt
            return {**receipt, "deduplicated": False}

    def query(self, idempotency_key):
        with self.lock:
            record = self.records.get(idempotency_key)
            return {"found": record is not None, "authoritative": True, "receipt": record}


class ApplicationHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        return

    def _send_json(self, payload, status=200):
        body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path in ("/apply", "/apply-drop"):
            endpoint = "/api/applications" if path == "/apply" else "/api/applications-drop"
            body = PAGE_HTML.replace("__ENDPOINT__", endpoint).encode("utf-8")
            self.send_response(200)
            self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)
            return
        if path.startswith("/api/applications/"):
            key = path[len("/api/applications/"):]
            self._send_json(self.server.store.query(key))
            return
        self._send_json({"error": "not_found"}, status=404)

    def do_POST(self):
        path = self.path.split("?", 1)[0]
        if path not in ("/api/applications", "/api/applications-drop"):
            self._send_json({"error": "not_found"}, status=404)
            return
        length = int(self.headers.get("Content-Length", "0"))
        raw = self.rfile.read(length) if length else b"{}"
        key = self.headers.get("Idempotency-Key", "")
        result = self.server.store.submit(key, json.loads(raw.decode("utf-8")))
        if path == "/api/applications-drop":
            try:
                self.connection.shutdown(socket.SHUT_RDWR)
            except OSError:
                pass
            self.connection.close()
            self.close_connection = True
            return
        self._send_json(result)


class PlaywrightBrowserAdapter:
    def __init__(self, page):
        self.page = page
        self.snapshot_id = 0
        self.handles = {}
        self.stale_after_observe = 0
        self.last_stale = None
        self.observe_calls = 0

    def observe(self):
        self.observe_calls += 1
        self.snapshot_id += 1
        self.handles = {}
        objects = []
        for index, handle in enumerate(self.page.query_selector_all("button")):
            name = (handle.inner_text() or "").strip()
            if not name:
                continue
            ref = "snap-%d:%d" % (self.snapshot_id, index)
            self.handles[ref] = handle
            objects.append({"role": "button", "name": name, "text": name, "ref": ref})
        snapshot = {
            "observation_status": "ok",
            "session": "pw",
            "target": self.page.url,
            "doc_generation": self.snapshot_id,
            "snapshot_generation": self.snapshot_id,
            "objects": objects,
        }
        if self.stale_after_observe > 0:
            self.stale_after_observe -= 1
            self.page.evaluate(RERENDER_JS)
        return snapshot

    def click(self, ref, submission):
        from playwright.sync_api import Error as PlaywrightError

        handle = self.handles.get(ref)
        if handle is None:
            raise StaleReference("unknown_ref")
        try:
            with self.page.expect_response(lambda r: r.request.method == "POST" and "/api/applications" in r.url, timeout=3000) as info:
                handle.click(timeout=2000)
        except PlaywrightError as exc:
            message = str(exc)
            first = message.splitlines()[0] if message else type(exc).__name__
            if "not attached" in message or "detached" in message:
                self.last_stale = {"type": type(exc).__module__ + "." + type(exc).__name__, "message": first}
                raise StaleReference("playwright:" + first)
            raise AmbiguousDelivery("playwright:" + type(exc).__name__ + ":" + first)
        response = info.value
        try:
            receipt = response.json()
        except Exception as exc:
            raise AmbiguousDelivery("bad_response_body:" + type(exc).__name__)
        if response.status != 200 or not isinstance(receipt, dict) or "record_id" not in receipt:
            raise AmbiguousDelivery("bad_response_status:" + str(response.status))
        return {"outcome": "committed", "receipt": receipt}


def run_check():
    try:
        from playwright.sync_api import sync_playwright
    except Exception as exc:
        print(json.dumps({"real_playwright": "unavailable", "reason": type(exc).__name__}, ensure_ascii=False))
        return 2
    store = RemoteAppStore()
    server = ThreadingHTTPServer(("127.0.0.1", 0), ApplicationHandler)
    server.store = store
    thread = threading.Thread(target=server.serve_forever, daemon=True)
    thread.start()
    port = server.server_address[1]
    try:
        with tempfile.TemporaryDirectory() as td, sync_playwright() as pw:
            journal = Path(td) / "journal.jsonl"
            browser = pw.chromium.launch()
            version = browser.version
            page = browser.new_page()
            op = "apply:J101:round-1"
            page.goto("http://127.0.0.1:%d/apply?op=%s" % (port, op))
            adapter = PlaywrightBrowserAdapter(page)
            orch = DurableOrchestrator(journal, adapter, store)
            orch.create_operation(op, "submit_application", {"job_id": "J101", "candidate": "c-001"}, round_no=1)
            orch.record_approval("apr-1", op, "approved", orch.payload_digest(op), 1, expires_at=100)
            adapter.stale_after_observe = 1
            result = orch.run_operation(op, LOCATOR)
            stale = adapter.last_stale or {}
            second = page.evaluate(
                """async (key) => {
                  const r = await fetch('/api/applications', {method: 'POST', headers: {'Content-Type': 'application/json', 'Idempotency-Key': key}, body: JSON.stringify({job_id: 'J101', candidate: 'c-001'})});
                  return await r.json();
                }""",
                op,
            )
            op2 = "apply:J202:round-1"
            page2 = browser.new_page()
            page2.goto("http://127.0.0.1:%d/apply-drop?op=%s" % (port, op2))
            adapter2 = PlaywrightBrowserAdapter(page2)
            orch.browser = adapter2
            orch.create_operation(op2, "submit_application", {"job_id": "J202", "candidate": "c-001"}, round_no=1)
            orch.record_approval("apr-2", op2, "approved", orch.payload_digest(op2), 1, expires_at=100)
            result2 = orch.run_operation(op2, LOCATOR)
            restarted = DurableOrchestrator(journal, adapter2, store)
            actions = restarted.recover(LOCATOR)
            try:
                playwright_version = importlib.metadata.version("playwright")
            except Exception:
                playwright_version = "unknown"
            out = {
                "real_playwright": "ok",
                "playwright_version": playwright_version,
                "chromium_version": version,
                "stale_case": {
                    "status": result["status"],
                    "attempts": result["attempts"],
                    "dispatches": result["dispatches"],
                    "observe_calls": adapter.observe_calls,
                    "stale_error_type": stale.get("type"),
                    "stale_error_message": stale.get("message"),
                    "relocations": sum(1 for row in orch.events(op) if row["event"] == "relocated"),
                    "lifecycle": orch.lifecycle(op),
                    "duplicate_http_post": {"deduplicated": second.get("deduplicated"), "record_id": second.get("record_id")},
                },
                "drop_case": {
                    "first_run_status": result2["status"],
                    "first_run_evidence": result2["evidence"],
                    "lifecycle_after_recovery": restarted.lifecycle(op2),
                    "recovery_actions": actions,
                },
                "http_posts": store.post_log,
                "business_commits": store.commit_count,
                "final_records": len(store.records),
            }
            ok = (
                result["status"] == "verified"
                and result["attempts"] == 2
                and result["dispatches"] == 2
                and result2["status"] == "ambiguous"
                and str(result2["evidence"]).startswith("ambiguous_delivery:playwright:TimeoutError")
                and actions == [{"op": op2, "action": "reconcile", "status": "verified", "state": "verified"}]
                and restarted.lifecycle(op2) == ["created", "planned", "dispatched", "observed", "ambiguous", "observed", "verified"]
                and store.commit_count == 2
                and len(store.records) == 2
                and store.post_log == [op, op, op2]
                and second.get("deduplicated") is True
                and second.get("record_id") == result["receipt"]["record_id"]
                and stale.get("type") == "playwright._impl._errors.Error"
                and "not attached" in stale.get("message", "")
            )
            out["ok"] = bool(ok)
            browser.close()
            print(json.dumps(out, ensure_ascii=False))
            return 0 if ok else 1
    finally:
        server.shutdown()
        server.server_close()


if __name__ == "__main__":
    sys.exit(run_check())
