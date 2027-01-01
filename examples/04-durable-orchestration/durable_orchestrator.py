import argparse
import hashlib
import json
import os
import tempfile
from collections import deque
from pathlib import Path

LOCATOR = {"role": "button", "name": "提交申请"}
VALID_DECISIONS = {"approved", "rejected"}
TERMINAL_STATES = {"verified", "rejected", "handoff"}
LIFECYCLE = {"created", "planned", "dispatched", "observed", "verified", "retry_ready", "ambiguous", "rejected", "handoff"}
TRANSITIONS = {
    None: {"created"},
    "created": {"planned", "rejected", "handoff"},
    "planned": {"dispatched", "rejected", "handoff"},
    "dispatched": {"observed", "ambiguous"},
    "observed": {"verified", "retry_ready", "ambiguous", "handoff"},
    "retry_ready": {"planned", "rejected", "handoff"},
    "ambiguous": {"observed", "handoff"},
    "verified": set(),
    "rejected": set(),
    "handoff": set(),
}


class DomainError(Exception):
    pass


class TransientBeforeSend(DomainError):
    pass


class AmbiguousDelivery(DomainError):
    pass


class StaleReference(DomainError):
    pass


class ObservationFailed(DomainError):
    pass


class ReconcileUnavailable(DomainError):
    pass


class IllegalTransition(DomainError):
    pass


class ProcessCrash(BaseException):
    pass


def canonical_digest(payload):
    raw = json.dumps(payload, sort_keys=True, ensure_ascii=False, separators=(",", ":"))
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()[:16]


class Journal:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        self.events = []
        if self.path.exists():
            for line in self.path.read_text(encoding="utf-8").splitlines():
                if line.strip():
                    self.events.append(json.loads(line))
        self.seq = self.events[-1]["seq"] if self.events else 0

    def append(self, event):
        self.seq += 1
        row = {"seq": self.seq, **event}
        with open(self.path, "a", encoding="utf-8") as handle:
            handle.write(json.dumps(row, ensure_ascii=False, sort_keys=True) + "\n")
            handle.flush()
            os.fsync(handle.fileno())
        self.events.append(row)
        return row


class SimService:
    def __init__(self, path=None):
        self.path = Path(path) if path else None
        self.records = {}
        self.commit_count = 0
        self.submit_calls = 0
        self.query_calls = 0
        self.reconcile_available = True
        self.authoritative = True
        if self.path and self.path.exists():
            data = json.loads(self.path.read_text(encoding="utf-8"))
            self.records = data.get("records", {})
            self.commit_count = data.get("commit_count", len(self.records))

    def _persist(self):
        if not self.path:
            return
        self.path.parent.mkdir(parents=True, exist_ok=True)
        tmp = self.path.with_name(self.path.name + ".tmp")
        tmp.write_text(json.dumps({"records": self.records, "commit_count": self.commit_count}, ensure_ascii=False, indent=2), encoding="utf-8")
        os.replace(tmp, self.path)

    def submit(self, idempotency_key, payload):
        self.submit_calls += 1
        if idempotency_key in self.records:
            return {**self.records[idempotency_key], "deduplicated": True}
        self.commit_count += 1
        receipt = {"record_id": "APP-%04d" % self.commit_count, "idempotency_key": idempotency_key, "payload": payload}
        self.records[idempotency_key] = receipt
        self._persist()
        return {**receipt, "deduplicated": False}

    def query(self, idempotency_key):
        self.query_calls += 1
        if not self.reconcile_available:
            raise ReconcileUnavailable("query_endpoint_down")
        record = self.records.get(idempotency_key)
        return {"found": record is not None, "authoritative": bool(self.authoritative), "receipt": record}


class SimBrowser:
    def __init__(self, service):
        self.service = service
        self.session = "s1"
        self.tabs = [{"target_id": "t1", "url": "https://jobs.example/apply/J101", "title": "投递 J101"}]
        self.active = "t1"
        self.doc_gen = {"t1": 1}
        self.snap_gen = 0
        self.objects = [
            {"role": "heading", "name": "Python 后端实习生", "text": "J101"},
            {"role": "button", "name": "提交申请", "text": "提交申请"},
        ]
        self.fail_observe = False
        self.stale_after_observe = 0
        self.failure_queue = deque()
        self.observe_calls = 0
        self.click_calls = 0

    def observe(self):
        self.observe_calls += 1
        if self.fail_observe:
            raise ObservationFailed("tabs_unreachable")
        self.snap_gen += 1
        gen = self.doc_gen[self.active]
        objects = []
        for index, obj in enumerate(self.objects):
            objects.append({**obj, "ref": "%s:%s:%s:%s:%s" % (self.session, self.active, gen, self.snap_gen, index)})
        snapshot = {
            "observation_status": "ok",
            "session": self.session,
            "target": self.active,
            "doc_generation": gen,
            "snapshot_generation": self.snap_gen,
            "objects": objects,
        }
        if self.stale_after_observe > 0:
            self.stale_after_observe -= 1
            self.doc_gen[self.active] += 1
        return snapshot

    def rerender(self, target=None):
        target = target or self.active
        self.doc_gen[target] = self.doc_gen.get(target, 0) + 1

    def check_ref(self, ref):
        parts = str(ref).split(":")
        if len(parts) != 5:
            return False, "malformed_ref"
        session, target, gen, snap, index = parts
        if session != self.session:
            return False, "session_changed"
        if target != self.active:
            return False, "active_target_changed"
        if not gen.isdigit() or int(gen) != self.doc_gen.get(target):
            return False, "document_generation_changed"
        if not snap.isdigit() or int(snap) != self.snap_gen:
            return False, "snapshot_generation_changed"
        if not index.isdigit() or int(index) >= len(self.objects):
            return False, "object_index_out_of_range"
        return True, ""

    def click(self, ref, submission):
        self.click_calls += 1
        valid, why = self.check_ref(ref)
        if not valid:
            raise StaleReference(why)
        obj = self.objects[int(ref.split(":")[4])]
        if obj.get("role") != "button" or obj.get("name") != LOCATOR["name"]:
            raise StaleReference("target_not_actionable")
        mode = self.failure_queue.popleft() if self.failure_queue else "ok"
        if mode == "before_send":
            raise TransientBeforeSend("connection_refused_before_send")
        if mode == "drop_response":
            self.service.submit(submission["idempotency_key"], submission["payload"])
            raise AmbiguousDelivery("response_lost_after_send")
        if mode == "crash_after_commit":
            self.service.submit(submission["idempotency_key"], submission["payload"])
            raise ProcessCrash("simulated_process_kill")
        if mode == "unknown_exception":
            raise RuntimeError("driver_internal_error")
        receipt = self.service.submit(submission["idempotency_key"], submission["payload"])
        return {"outcome": "committed", "receipt": receipt}


class DurableOrchestrator:
    def __init__(self, journal_path, browser, service, max_attempts=2, clock=None):
        self.journal = Journal(journal_path)
        self.browser = browser
        self.service = service
        self.max_attempts = max_attempts
        self.clock = clock or (lambda: 0)
        self.ops = {}
        self.receipt_ids = set()
        for row in self.journal.events:
            self._apply(row)

    def _blank_op(self, op):
        return {
            "op": op,
            "state": None,
            "tool": None,
            "payload": None,
            "payload_digest": None,
            "round": None,
            "idempotency_key": None,
            "attempts": 0,
            "dispatches": 0,
            "approvals": {},
            "outcome": None,
            "evidence": None,
            "receipt": None,
            "reason": None,
        }

    def _apply(self, row):
        event = row["event"]
        op = row["op"]
        rec = self.ops.setdefault(op, self._blank_op(op))
        if event == "created":
            rec["state"] = "created"
            rec["tool"] = row["tool"]
            rec["payload"] = row["payload"]
            rec["payload_digest"] = row["payload_digest"]
            rec["round"] = row["round"]
            rec["idempotency_key"] = row["idempotency_key"]
        elif event == "approval_receipt":
            self.receipt_ids.add(row["approval_id"])
            rec["approvals"][row["approval_id"]] = {
                "approval_id": row["approval_id"],
                "decision": row["decision"],
                "payload_digest": row.get("payload_digest"),
                "round": row.get("round"),
                "expires_at": row.get("expires_at"),
                "effective": row.get("effective"),
            }
        elif event == "planned":
            rec["state"] = "planned"
            rec["attempts"] += 1
            rec["approval_id"] = row.get("approval_id")
        elif event == "dispatched":
            rec["state"] = "dispatched"
            rec["dispatches"] += 1
            rec["ref"] = row.get("ref")
        elif event == "observed":
            rec["state"] = "observed"
            rec["outcome"] = row["outcome"]
            rec["evidence"] = row.get("evidence")
            if row.get("receipt") is not None:
                rec["receipt"] = row["receipt"]
        elif event == "verified":
            rec["state"] = "verified"
            if row.get("receipt") is not None:
                rec["receipt"] = row["receipt"]
            rec["verified_via"] = row.get("source")
        elif event == "retry_ready":
            rec["state"] = "retry_ready"
            rec["reason"] = row.get("reason")
        elif event == "ambiguous":
            rec["state"] = "ambiguous"
            rec["reason"] = row.get("reason")
        elif event == "rejected":
            rec["state"] = "rejected"
            rec["reason"] = row.get("reason", "approval_rejected")
        elif event == "handoff":
            rec["state"] = "handoff"
            rec["reason"] = row.get("reason")

    def _append_state(self, op, event, **fields):
        prev = self.ops[op]["state"] if op in self.ops else None
        if event not in TRANSITIONS.get(prev, set()):
            raise IllegalTransition("%s: %s -> %s" % (op, prev, event))
        row = self.journal.append({"event": event, "op": op, **fields})
        self._apply(row)
        return row

    def _audit(self, op, event, **fields):
        row = self.journal.append({"event": event, "op": op, **fields})
        self._apply(row)
        return row

    def state_of(self, op):
        rec = self.ops[op]
        return {k: v for k, v in rec.items() if k != "approvals"}

    def payload_digest(self, op):
        return self.ops[op]["payload_digest"]

    def events(self, op=None):
        if op is None:
            return list(self.journal.events)
        return [row for row in self.journal.events if row.get("op") == op]

    def lifecycle(self, op):
        return [row["event"] for row in self.journal.events if row.get("op") == op and row["event"] in LIFECYCLE]

    def create_operation(self, op, tool, payload, round_no=1, idempotency_key=None):
        digest = canonical_digest(payload)
        if op in self.ops:
            rec = self.ops[op]
            conflict = rec["payload_digest"] != digest or rec["round"] != round_no
            return {"operation_id": op, "created": False, "conflict": conflict, "status": rec["state"], "payload_digest": rec["payload_digest"]}
        self._append_state(op, "created", tool=tool, payload=payload, payload_digest=digest, round=round_no, idempotency_key=idempotency_key or op)
        return {"operation_id": op, "created": True, "conflict": False, "status": "created", "payload_digest": digest}

    def record_approval(self, approval_id, op, decision, payload_digest=None, round_no=None, expires_at=None):
        if approval_id in self.receipt_ids:
            existing = next(row for row in self.journal.events if row.get("event") == "approval_receipt" and row.get("approval_id") == approval_id)
            return {"recorded": False, "duplicate": True, "approval_id": approval_id, "decision": existing.get("decision")}
        if op not in self.ops:
            return {"recorded": False, "error": "unknown_operation", "approval_id": approval_id}
        rec = self.ops[op]
        fields = {"approval_id": approval_id, "decision": decision, "payload_digest": payload_digest, "round": round_no, "expires_at": expires_at}
        if decision not in VALID_DECISIONS:
            self._audit(op, "approval_receipt", effective=False, note="invalid_decision", **fields)
            return {"recorded": True, "effective": False, "approval_id": approval_id, "reason": "invalid_decision"}
        if rec["state"] in TERMINAL_STATES:
            self._audit(op, "approval_receipt", effective=False, note="terminal_state", **fields)
            return {"recorded": True, "effective": False, "approval_id": approval_id, "reason": "terminal_state"}
        if decision == "rejected" and rec["state"] not in ("created", "planned", "retry_ready"):
            self._audit(op, "approval_receipt", effective=False, note="in_flight", **fields)
            return {"recorded": True, "effective": False, "approval_id": approval_id, "reason": "in_flight"}
        self._audit(op, "approval_receipt", effective=True, **fields)
        if decision == "rejected":
            self._append_state(op, "rejected", approval_id=approval_id, reason="user_rejected")
        return {"recorded": True, "effective": True, "approval_id": approval_id, "decision": decision, "state": self.ops[op]["state"]}

    def _valid_approval(self, rec):
        for approval_id in sorted(rec["approvals"]):
            approval = rec["approvals"][approval_id]
            if approval.get("decision") != "approved":
                continue
            if approval.get("payload_digest") != rec["payload_digest"]:
                continue
            if approval.get("round") != rec["round"]:
                continue
            expires_at = approval.get("expires_at")
            if expires_at is not None and self.clock() > expires_at:
                continue
            return approval
        return None

    def _result(self, op, status=None):
        rec = self.ops[op]
        return {
            "operation_id": op,
            "status": status or rec["state"],
            "state": rec["state"],
            "attempts": rec["attempts"],
            "dispatches": rec["dispatches"],
            "receipt": rec["receipt"],
            "reason": rec["reason"],
            "outcome": rec["outcome"],
            "evidence": rec["evidence"],
        }

    def _locate(self, op, locator, rec):
        try:
            snapshot = self.browser.observe()
        except ObservationFailed as exc:
            self._audit(op, "observation_error", attempt=rec["attempts"], error=str(exc))
            return {"status": "observation_error", "observation_status": "error", "error": str(exc)}
        except Exception as exc:
            self._audit(op, "observation_error", attempt=rec["attempts"], error="unexpected:" + type(exc).__name__)
            return {"status": "observation_error", "observation_status": "error", "error": "unexpected:" + type(exc).__name__}
        if not isinstance(snapshot, dict) or snapshot.get("observation_status") != "ok":
            self._audit(op, "observation_error", attempt=rec["attempts"], error="malformed_snapshot")
            return {"status": "observation_error", "observation_status": "error", "error": "malformed_snapshot"}
        candidates = [
            obj for obj in snapshot.get("objects", [])
            if obj.get("role") == locator["role"] and obj.get("name") == locator["name"] and obj.get("ref")
        ]
        if not candidates:
            self._audit(op, "target_not_found", attempt=rec["attempts"], locator=locator)
            return {"status": "target_not_found", "observation_status": "ok", "doc_generation": snapshot.get("doc_generation")}
        if len(candidates) > 1:
            self._audit(op, "ambiguous_target", attempt=rec["attempts"], candidates=len(candidates))
            self._append_state(op, "handoff", reason="ambiguous_target", candidates=len(candidates))
            return {"status": "handoff"}
        if rec.get("reason") == "stale_reference":
            self._audit(
                op,
                "relocated",
                attempt=rec["attempts"],
                ref=candidates[0]["ref"],
                doc_generation=snapshot.get("doc_generation"),
                snapshot_generation=snapshot.get("snapshot_generation"),
            )
        return {"status": "located", "ref": candidates[0]["ref"], "observation_status": "ok", "doc_generation": snapshot.get("doc_generation")}

    def _dispatch_click(self, op, ref):
        rec = self.ops[op]
        submission = {"idempotency_key": rec["idempotency_key"], "payload": rec["payload"]}
        try:
            answer = self.browser.click(ref, submission)
        except StaleReference as exc:
            self._audit(op, "stale_reference", attempt=rec["attempts"], ref=ref, reason=str(exc))
            self._append_state(op, "observed", attempt=rec["attempts"], outcome="not_committed", evidence="stale_reference")
            return
        except TransientBeforeSend as exc:
            self._audit(op, "before_send_failure", attempt=rec["attempts"], error=str(exc))
            self._append_state(op, "observed", attempt=rec["attempts"], outcome="not_committed", evidence="before_send:" + str(exc))
            return
        except AmbiguousDelivery as exc:
            self._append_state(op, "observed", attempt=rec["attempts"], outcome="unknown", evidence="ambiguous_delivery:" + str(exc))
            return
        except Exception as exc:
            self._append_state(op, "observed", attempt=rec["attempts"], outcome="unknown", evidence="unexpected_exception:" + type(exc).__name__)
            return
        if isinstance(answer, dict) and answer.get("outcome") == "committed" and isinstance(answer.get("receipt"), dict):
            self._append_state(op, "observed", attempt=rec["attempts"], outcome="committed", receipt=answer["receipt"], evidence="click_receipt")
            return
        self._append_state(op, "observed", attempt=rec["attempts"], outcome="unknown", evidence="malformed_click_answer")

    def run_operation(self, op, locator):
        rec = self.ops[op]
        state = rec["state"]
        if state == "verified":
            return {**self._result(op), "cached": True}
        if state in TERMINAL_STATES:
            return self._result(op)
        if state in ("dispatched", "observed", "ambiguous"):
            return self.reconcile_and_resume(op, locator)
        while True:
            rec = self.ops[op]
            state = rec["state"]
            if state in TERMINAL_STATES or state == "ambiguous":
                return self._result(op)
            if state in ("created", "retry_ready"):
                if rec["attempts"] >= self.max_attempts:
                    self._append_state(op, "handoff", reason="attempts_exhausted")
                    continue
                approval = self._valid_approval(rec)
                if approval is None:
                    self._audit(op, "approval_blocked", state=state, reason="no_valid_approval")
                    return self._result(op, status="needs_confirmation")
                self._append_state(op, "planned", attempt=rec["attempts"] + 1, approval_id=approval["approval_id"])
                continue
            if state == "planned":
                located = self._locate(op, locator, rec)
                if located["status"] != "located":
                    if located["status"] == "handoff":
                        return self._result(op)
                    return {**self._result(op, status=located["status"]), "observation_status": located.get("observation_status"), "error": located.get("error")}
                if self._valid_approval(self.ops[op]) is None:
                    self._append_state(op, "handoff", reason="approval_invalid_at_dispatch")
                    continue
                self._append_state(op, "dispatched", attempt=rec["attempts"], ref=located["ref"])
                self._dispatch_click(op, located["ref"])
                continue
            if state == "observed":
                if rec["outcome"] == "committed":
                    self._append_state(op, "verified", attempt=rec["attempts"], receipt=rec.get("receipt"), source="click_receipt")
                elif rec["outcome"] == "not_committed":
                    if rec["attempts"] >= self.max_attempts:
                        self._append_state(op, "handoff", reason="attempts_exhausted", last_outcome=rec.get("evidence"))
                    else:
                        self._append_state(op, "retry_ready", attempt=rec["attempts"], reason=rec.get("evidence"))
                else:
                    self._append_state(op, "ambiguous", attempt=rec["attempts"], reason=rec.get("evidence"))
                continue
            raise IllegalTransition("%s: unhandled state %s" % (op, state))

    def reconcile_and_resume(self, op, locator=None):
        rec = self.ops[op]
        state = rec["state"]
        if state in TERMINAL_STATES:
            return self._result(op)
        if state == "observed":
            if rec["outcome"] == "committed" and rec.get("receipt") is not None:
                self._append_state(op, "verified", attempt=rec["attempts"], receipt=rec["receipt"], source="observed_receipt")
                return self._result(op)
            self._append_state(op, "ambiguous", attempt=rec["attempts"], reason="observed_" + str(rec["outcome"]))
            rec = self.ops[op]
        if rec["state"] == "dispatched":
            self._append_state(op, "ambiguous", attempt=rec["attempts"], reason="dispatched_without_observation")
            rec = self.ops[op]
        if rec["state"] != "ambiguous":
            if locator is not None:
                return self.run_operation(op, locator)
            return self._result(op)
        try:
            answer = self.service.query(rec["idempotency_key"])
        except ReconcileUnavailable as exc:
            self._audit(op, "reconcile_unavailable", error=str(exc))
            return {**self._result(op, status="ambiguous"), "reconcile": "unavailable"}
        except Exception as exc:
            self._audit(op, "reconcile_unavailable", error="unexpected:" + type(exc).__name__)
            return {**self._result(op, status="ambiguous"), "reconcile": "unavailable"}
        if not isinstance(answer, dict) or "found" not in answer:
            self._audit(op, "reconcile_unavailable", error="malformed_answer")
            return {**self._result(op, status="ambiguous"), "reconcile": "malformed"}
        self._audit(op, "reconcile_result", found=bool(answer["found"]), authoritative=bool(answer.get("authoritative", False)))
        if answer["found"]:
            receipt = answer.get("receipt")
            self._append_state(op, "observed", attempt=rec["attempts"], outcome="committed", receipt=receipt, evidence="reconcile")
            self._append_state(op, "verified", attempt=rec["attempts"], receipt=receipt, source="reconcile")
            return self._result(op)
        if not answer.get("authoritative"):
            return {**self._result(op, status="ambiguous"), "reconcile": "inconclusive"}
        self._append_state(op, "observed", attempt=rec["attempts"], outcome="not_committed", evidence="reconcile_absent")
        if rec["attempts"] < self.max_attempts:
            self._append_state(op, "retry_ready", attempt=rec["attempts"], reason="reconcile_absent")
            if locator is None:
                return self._result(op)
            return self.run_operation(op, locator)
        self._append_state(op, "handoff", reason="attempts_exhausted", last_outcome="reconcile_absent")
        return self._result(op)

    def recover(self, locator=None):
        actions = []
        for op in sorted(self.ops):
            state = self.ops[op]["state"]
            if state in TERMINAL_STATES:
                continue
            if state in ("created", "retry_ready", "planned"):
                if locator is None:
                    actions.append({"op": op, "action": "awaiting_locator", "state": state})
                    continue
                res = self.run_operation(op, locator)
                actions.append({"op": op, "action": "resume_dispatch", "status": res["status"], "state": res["state"]})
            else:
                res = self.reconcile_and_resume(op, locator)
                item = {"op": op, "action": "reconcile", "status": res["status"], "state": res["state"]}
                if "reconcile" in res:
                    item["reconcile"] = res["reconcile"]
                actions.append(item)
        return actions


def demo():
    with tempfile.TemporaryDirectory() as td:
        journal = Path(td) / "journal.jsonl"
        remote = Path(td) / "remote.json"
        service = SimService(remote)
        browser = SimBrowser(service)
        orch = DurableOrchestrator(journal, browser, service, clock=lambda: 0)
        op1 = "apply:J101:round-1"
        orch.create_operation(op1, "submit_application", {"job_id": "J101", "candidate": "c-001"}, round_no=1)
        first = orch.run_operation(op1, LOCATOR)
        print("1) 未审批直接运行 -> %s，dispatch=%s" % (first["status"], first["dispatches"]))
        orch.record_approval("apr-1", op1, "approved", orch.payload_digest(op1), 1, expires_at=100)
        browser.stale_after_observe = 1
        second = orch.run_operation(op1, LOCATOR)
        print("2) 批准后运行，观察与点击之间页面重渲染 -> %s，attempts=%s，业务提交=%s" % (second["status"], second["attempts"], service.commit_count))
        op2 = "apply:J202:round-1"
        orch.create_operation(op2, "submit_application", {"job_id": "J202", "candidate": "c-001"}, round_no=1)
        orch.record_approval("apr-2", op2, "approved", orch.payload_digest(op2), 1, expires_at=100)
        browser.failure_queue.append("drop_response")
        third = orch.run_operation(op2, LOCATOR)
        print("3) 提交成功但响应丢失 -> %s，attempts=%s" % (third["status"], third["attempts"]))
        service2 = SimService(remote)
        restarted = DurableOrchestrator(journal, SimBrowser(service2), service2)
        actions = restarted.recover(LOCATOR)
        print("4) 新进程恢复 -> %s" % [(a["op"], a["status"]) for a in actions])
        print("汇总：业务提交=%s，远端记录=%s，账本事件=%s" % (service2.commit_count, len(service2.records), len(restarted.journal.events)))
        for row in restarted.journal.events:
            if row["event"] in LIFECYCLE or row["event"] in ("stale_reference", "relocated", "reconcile_result"):
                print("  #%s %s %s" % (row["seq"], row["op"], row["event"]))


class Checker:
    def __init__(self):
        self.count = 0

    def ok(self, cond, label):
        if not cond:
            raise AssertionError(label)
        self.count += 1


def _make(root, clock=None, browser_cls=SimBrowser):
    journal = root / "journal.jsonl"
    remote = root / "remote.json"
    service = SimService(remote)
    browser = browser_cls(service)
    orch = DurableOrchestrator(journal, browser, service, clock=clock)
    return orch, browser, service, journal, remote


def _approved(orch, op, payload, approval_id="apr-1", expires_at=None, round_no=1):
    orch.create_operation(op, "submit_application", payload, round_no=round_no)
    orch.record_approval(approval_id, op, "approved", orch.payload_digest(op), round_no, expires_at=expires_at)


def selftest():
    c = Checker()
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        scenarios = 0

        d = root / "happy"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J101:round-1"
        orch.create_operation(op, "submit_application", {"job_id": "J101"}, round_no=1)
        blocked = orch.run_operation(op, LOCATOR)
        c.ok(blocked["status"] == "needs_confirmation" and blocked["dispatches"] == 0 and service.submit_calls == 0, "happy: unapproved write blocked")
        orch.record_approval("apr-1", op, "approved", orch.payload_digest(op), 1, expires_at=10)
        done = orch.run_operation(op, LOCATOR)
        c.ok(done["status"] == "verified" and done["state"] == "verified", "happy: verified")
        c.ok(done["attempts"] == 1 and done["dispatches"] == 1, "happy: one planned and one dispatched")
        c.ok(service.submit_calls == 1 and service.commit_count == 1 and len(service.records) == 1, "happy: one business commit")
        c.ok(done["receipt"]["record_id"] == "APP-0001" and done["receipt"]["deduplicated"] is False, "happy: receipt persisted")
        c.ok(orch.lifecycle(op) == ["created", "planned", "dispatched", "observed", "verified"], "happy: lifecycle order")
        c.ok(orch.events(op)[-2]["outcome"] == "committed" and orch.events(op)[-2]["evidence"] == "click_receipt", "happy: observed committed with receipt")
        scenarios += 1

        d = root / "gate"
        clock_state = [0]
        orch, browser, service, journal, remote = _make(d, clock=lambda: clock_state[0])
        op = "apply:J102:round-1"
        orch.create_operation(op, "submit_application", {"job_id": "J102"}, round_no=1)
        digest = orch.payload_digest(op)
        orch.record_approval("a-pending", op, "pending", digest, 1)
        orch.record_approval("a-typo", op, "aproved", digest, 1)
        orch.record_approval("a-digest", op, "approved", "0000000000000000", 1)
        orch.record_approval("a-round", op, "approved", digest, 2)
        orch.record_approval("a-expired", op, "approved", digest, 1, expires_at=3)
        clock_state[0] = 4
        res = orch.run_operation(op, LOCATOR)
        c.ok(res["status"] == "needs_confirmation" and res["dispatches"] == 0, "gate: invalid approvals do not dispatch")
        c.ok(service.submit_calls == 0 and service.commit_count == 0, "gate: zero side effects under invalid approvals")
        c.ok(orch.lifecycle(op) == ["created"], "gate: no lifecycle advance without valid approval")
        orch.record_approval("a-ok", op, "approved", digest, 1, expires_at=10)
        res = orch.run_operation(op, LOCATOR)
        c.ok(res["status"] == "verified" and service.commit_count == 1 and res["attempts"] == 1, "gate: valid approval later succeeds")
        scenarios += 1

        d = root / "expire_during_observe"
        clock_state = [0]

        class AdvancingBrowser(SimBrowser):
            def observe(self):
                clock_state[0] = 5
                return super().observe()

        orch, browser, service, journal, remote = _make(d, clock=lambda: clock_state[0], browser_cls=AdvancingBrowser)
        op = "apply:J103:round-1"
        _approved(orch, op, {"job_id": "J103"}, expires_at=4)
        res = orch.run_operation(op, LOCATOR)
        c.ok(res["status"] == "handoff" and res["reason"] == "approval_invalid_at_dispatch", "expiry: revalidated after observe")
        c.ok(res["dispatches"] == 0 and service.submit_calls == 0 and service.commit_count == 0, "expiry: zero dispatch after approval expired")
        c.ok(orch.lifecycle(op) == ["created", "planned", "handoff"], "expiry: planned but never dispatched")
        scenarios += 1

        d = root / "reject"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J104:round-1"
        orch.create_operation(op, "submit_application", {"job_id": "J104"}, round_no=1)
        digest = orch.payload_digest(op)
        r1 = orch.record_approval("rej-1", op, "rejected", digest, 1)
        c.ok(r1["effective"] is True and orch.state_of(op)["state"] == "rejected", "reject: becomes terminal rejected")
        count = len(orch.events())
        r2 = orch.record_approval("rej-1", op, "rejected", digest, 1)
        c.ok(r2.get("duplicate") is True and len(orch.events()) == count, "reject: duplicate reply records nothing")
        r3 = orch.record_approval("rej-2", op, "rejected", digest, 1)
        c.ok(r3["effective"] is False and r3["reason"] == "terminal_state", "reject: second rejection ignored")
        r4 = orch.record_approval("apr-late", op, "approved", digest, 1)
        c.ok(r4["effective"] is False and r4["reason"] == "terminal_state", "reject: late approval cannot revive")
        c.ok(orch.lifecycle(op).count("rejected") == 1 and orch.state_of(op)["state"] == "rejected", "reject: single terminal rejection")
        res = orch.run_operation(op, LOCATOR)
        c.ok(res["status"] == "rejected" and res["dispatches"] == 0 and service.submit_calls == 0, "reject: never dispatches")
        scenarios += 1

        d = root / "stale"
        orch, browser, service, journal, remote = _make(d)
        probe_service = SimService(None)
        probe_browser = SimBrowser(probe_service)
        snap = probe_browser.observe()
        old_ref = snap["objects"][1]["ref"]
        probe_browser.rerender()
        probe_error = ""
        try:
            probe_browser.click(old_ref, {"idempotency_key": "k", "payload": {}})
        except StaleReference as exc:
            probe_error = str(exc)
        c.ok(probe_error == "document_generation_changed" and probe_service.submit_calls == 0, "stale: rerender invalidates old ref before any send")
        op = "apply:J105:round-1"
        _approved(orch, op, {"job_id": "J105"})
        browser.stale_after_observe = 1
        res = orch.run_operation(op, LOCATOR)
        c.ok(res["status"] == "verified" and res["attempts"] == 2 and res["dispatches"] == 2, "stale: relocated and verified on second attempt")
        c.ok(service.submit_calls == 1 and service.commit_count == 1 and len(service.records) == 1, "stale: single business commit")
        c.ok(orch.lifecycle(op) == ["created", "planned", "dispatched", "observed", "retry_ready", "planned", "dispatched", "observed", "verified"], "stale: lifecycle order")
        audits = [row for row in orch.events(op) if row["event"] == "stale_reference"]
        relocs = [row for row in orch.events(op) if row["event"] == "relocated"]
        c.ok(len(audits) == 1 and audits[0]["reason"] == "document_generation_changed", "stale: audited with real cause")
        c.ok(len(relocs) == 1 and relocs[0]["attempt"] == 2 and relocs[0]["doc_generation"] == 2, "stale: re-observe used fresh generation")
        c.ok(relocs[0]["ref"] != old_ref and relocs[0]["ref"] != audits[0]["ref"], "stale: relocated to a new reference")
        for row in orch.journal.events:
            if row["event"] == "dispatched":
                c.ok(row["ref"] not in (None, ""), "stale: dispatch recorded with reference")
        scenarios += 1

        d = root / "ambiguous"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J106:round-1"
        _approved(orch, op, {"job_id": "J106"})
        browser.objects.append({"role": "button", "name": "提交申请", "text": "提交申请"})
        res = orch.run_operation(op, LOCATOR)
        c.ok(res["status"] == "handoff" and res["reason"] == "ambiguous_target", "ambiguous: two candidates hand off")
        c.ok(res["dispatches"] == 0 and service.submit_calls == 0 and service.commit_count == 0, "ambiguous: never guesses a candidate")
        browser.objects.pop()
        op2 = "apply:J107:round-1"
        _approved(orch, op2, {"job_id": "J107"}, approval_id="apr-2")
        missing = orch.run_operation(op2, {"role": "button", "name": "立即投递"})
        c.ok(missing["status"] == "target_not_found" and missing["dispatches"] == 0 and orch.state_of(op2)["state"] == "planned", "missing target: stays planned without dispatch")
        found = orch.run_operation(op2, LOCATOR)
        c.ok(found["status"] == "verified" and found["attempts"] == 1 and found["dispatches"] == 1 and service.commit_count == 1, "missing target: later run succeeds on same attempt")
        scenarios += 1

        d = root / "observe_fail"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J108:round-1"
        _approved(orch, op, {"job_id": "J108"})
        browser.fail_observe = True
        res = orch.run_operation(op, LOCATOR)
        c.ok(res["status"] == "observation_error" and res["observation_status"] == "error", "observe fail: error is not an empty page")
        c.ok(res["dispatches"] == 0 and res["attempts"] == 1 and orch.state_of(op)["state"] == "planned", "observe fail: no dispatch, stays planned")
        c.ok(any(row["event"] == "observation_error" for row in orch.events(op)), "observe fail: audited")
        browser.fail_observe = False
        res = orch.run_operation(op, LOCATOR)
        c.ok(res["status"] == "verified" and res["attempts"] == 1 and res["dispatches"] == 1 and service.commit_count == 1, "observe fail: recovers on same attempt")
        scenarios += 1

        d = root / "before_send"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J109:round-1"
        _approved(orch, op, {"job_id": "J109"})
        browser.failure_queue.append("before_send")
        res = orch.run_operation(op, LOCATOR)
        c.ok(res["status"] == "verified" and res["attempts"] == 2 and res["dispatches"] == 2, "before send: one retry succeeds")
        first_observed = [row for row in orch.events(op) if row["event"] == "observed"][0]
        c.ok(service.submit_calls == 1 and service.commit_count == 1 and first_observed["evidence"].startswith("before_send:"), "before send: first attempt never reached service")
        op2 = "apply:J110:round-1"
        _approved(orch, op2, {"job_id": "J110"}, approval_id="apr-2")
        browser.failure_queue.extend(["before_send", "before_send"])
        res = orch.run_operation(op2, LOCATOR)
        c.ok(res["status"] == "handoff" and res["reason"] == "attempts_exhausted", "before send: attempt cap hands off")
        c.ok(res["attempts"] == 2 and res["dispatches"] == 2 and service.commit_count == 1, "before send: capped at two attempts with no extra commit")
        scenarios += 1

        d = root / "drop_response"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J111:round-1"
        _approved(orch, op, {"job_id": "J111"})
        browser.failure_queue.append("drop_response")
        res = orch.run_operation(op, LOCATOR)
        c.ok(res["status"] == "ambiguous" and res["state"] == "ambiguous", "drop response: ambiguous, not failed")
        c.ok(res["attempts"] == 1 and res["dispatches"] == 1 and service.submit_calls == 1 and service.commit_count == 1, "drop response: committed once server side")
        service2 = SimService(remote)
        browser2 = SimBrowser(service2)
        restarted = DurableOrchestrator(journal, browser2, service2)
        actions = restarted.recover(LOCATOR)
        c.ok(actions == [{"op": op, "action": "reconcile", "status": "verified", "state": "verified"}], "drop response: restart verifies by reconcile")
        c.ok(service2.submit_calls == 0 and service2.commit_count == 1 and len(service2.records) == 1, "drop response: restart did not submit again")
        c.ok(restarted.lifecycle(op) == ["created", "planned", "dispatched", "observed", "ambiguous", "observed", "verified"], "drop response: reconcile lifecycle")
        after = restarted.lifecycle(op)[restarted.lifecycle(op).index("ambiguous") + 1:]
        c.ok("planned" not in after and "dispatched" not in after, "drop response: no new attempt after ambiguous record found")
        c.ok(restarted.state_of(op)["receipt"]["record_id"] == "APP-0001", "drop response: reconciled receipt kept")
        scenarios += 1

        d = root / "inconclusive"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J112:round-1"
        _approved(orch, op, {"job_id": "J112"})
        browser.failure_queue.append("unknown_exception")
        res = orch.run_operation(op, LOCATOR)
        c.ok(res["status"] == "ambiguous" and res["evidence"] == "unexpected_exception:RuntimeError", "unknown exception: fail closed to ambiguous")
        c.ok(res["dispatches"] == 1 and service.submit_calls == 0 and service.commit_count == 0, "unknown exception: no blind retry")
        service2 = SimService(remote)
        service2.authoritative = False
        restarted = DurableOrchestrator(journal, SimBrowser(service2), service2)
        res = restarted.recover(LOCATOR)
        c.ok(res[0]["status"] == "ambiguous" and res[0]["state"] == "ambiguous", "inconclusive: stays ambiguous without authoritative answer")
        c.ok(restarted.lifecycle(op) == ["created", "planned", "dispatched", "observed", "ambiguous"], "inconclusive: no lifecycle advance while unknown")
        c.ok(restarted.state_of(op)["dispatches"] == 1 and service2.submit_calls == 0, "inconclusive: no retry while unknown")
        service2.reconcile_available = False
        res = restarted.recover(LOCATOR)
        c.ok(res[0]["status"] == "ambiguous" and res[0].get("reconcile") == "unavailable", "reconcile down: reported unavailable")
        c.ok(restarted.state_of(op)["dispatches"] == 1 and service2.submit_calls == 0, "reconcile down: no retry")
        service2.reconcile_available = True
        service2.authoritative = True
        res = restarted.recover(LOCATOR)
        final_state = restarted.state_of(op)
        c.ok(res[0]["status"] == "verified" and final_state["attempts"] == 2 and final_state["dispatches"] == 2, "authoritative absence: new attempt succeeds")
        c.ok(service2.submit_calls == 1 and service2.commit_count == 1 and len(service2.records) == 1, "authoritative absence: still one commit")
        c.ok(restarted.lifecycle(op) == ["created", "planned", "dispatched", "observed", "ambiguous", "observed", "retry_ready", "planned", "dispatched", "observed", "verified"], "authoritative absence: full second attempt recorded")
        scenarios += 1

        d = root / "crash"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J113:round-1"
        _approved(orch, op, {"job_id": "J113"})
        browser.failure_queue.append("crash_after_commit")
        crashed = False
        try:
            orch.run_operation(op, LOCATOR)
        except ProcessCrash:
            crashed = True
        c.ok(crashed, "crash: simulated process kill propagated")
        c.ok(orch.state_of(op)["state"] == "dispatched" and orch.state_of(op)["attempts"] == 1, "crash: durable state is dispatched")
        c.ok(service.commit_count == 1 and len(service.records) == 1, "crash: remote already committed")
        service2 = SimService(remote)
        restarted = DurableOrchestrator(journal, SimBrowser(service2), service2)
        actions = restarted.recover(LOCATOR)
        c.ok(actions == [{"op": op, "action": "reconcile", "status": "verified", "state": "verified"}], "crash: new process reconciles to verified")
        c.ok(service2.submit_calls == 0 and service2.commit_count == 1 and len(service2.records) == 1, "crash: new process submitted nothing")
        c.ok(restarted.state_of(op)["attempts"] == 1 and restarted.state_of(op)["dispatches"] == 1, "crash: no extra attempt after reconcile")
        c.ok(restarted.lifecycle(op) == ["created", "planned", "dispatched", "ambiguous", "observed", "verified"], "crash: recovery lifecycle")
        scenarios += 1

        d = root / "dedupe"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J114:round-1"
        _approved(orch, op, {"job_id": "J114"})
        first = orch.run_operation(op, LOCATOR)
        again = orch.run_operation(op, LOCATOR)
        c.ok(first["status"] == "verified" and again["status"] == "verified" and again.get("cached") is True, "dedupe: repeated call returns cached result")
        c.ok(again["attempts"] == 1 and again["dispatches"] == 1 and service.submit_calls == 1 and service.commit_count == 1, "dedupe: repeated call does not dispatch")
        dup = service.submit(op, {"job_id": "J114"})
        c.ok(dup["deduplicated"] is True and dup["record_id"] == first["receipt"]["record_id"], "dedupe: server returns original receipt")
        c.ok(service.commit_count == 1 and len(service.records) == 1, "dedupe: server keeps one record")
        conflict = orch.create_operation(op, "submit_application", {"job_id": "J999"}, round_no=1)
        c.ok(conflict["created"] is False and conflict["conflict"] is True, "dedupe: same operation id with different payload flagged")
        after = orch.run_operation(op, LOCATOR)
        c.ok(after["status"] == "verified" and after["dispatches"] == 1 and service.commit_count == 1, "dedupe: conflict does not re-dispatch")
        recorded = {row["op"] for row in orch.journal.events if row["event"] == "dispatched"}
        c.ok(recorded == {op}, "dedupe: one business operation identity dispatches once")
        scenarios += 1

        d = root / "transitions"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J115:round-1"
        orch.create_operation(op, "submit_application", {"job_id": "J115"}, round_no=1)
        bad = []
        for target in ("dispatched", "verified", "ambiguous"):
            try:
                orch._append_state(op, target, attempt=1)
            except IllegalTransition:
                bad.append(target)
        c.ok(bad == ["dispatched", "verified", "ambiguous"], "transitions: created cannot jump to later states")
        _approved(orch, "apply:J116:round-1", {"job_id": "J116"}, approval_id="apr-x")
        orch._append_state("apply:J116:round-1", "planned", attempt=1, approval_id="apr-x")
        try:
            orch._append_state("apply:J116:round-1", "verified", attempt=1, receipt={})
            jumped = True
        except IllegalTransition:
            jumped = False
        c.ok(jumped is False, "transitions: planned cannot jump to verified")
        scenarios += 1

        d = root / "dispatched_without_click"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J117:round-1"
        _approved(orch, op, {"job_id": "J117"})
        orch._append_state(op, "planned", attempt=1, approval_id="apr-1")
        orch._append_state(op, "dispatched", attempt=1, ref="s1:t1:1:1:1")
        service2 = SimService(remote)
        restarted = DurableOrchestrator(journal, SimBrowser(service2), service2)
        actions = restarted.recover(LOCATOR)
        c.ok(actions == [{"op": op, "action": "reconcile", "status": "verified", "state": "verified"}], "dispatched only: reconcile then retry verifies")
        c.ok(service2.submit_calls == 1 and service2.commit_count == 1 and len(service2.records) == 1, "dispatched only: retry commits once")
        c.ok(restarted.lifecycle(op) == ["created", "planned", "dispatched", "ambiguous", "observed", "retry_ready", "planned", "dispatched", "observed", "verified"], "dispatched only: re-attempt goes planned then dispatched")
        c.ok(restarted.state_of(op)["attempts"] == 2 and restarted.state_of(op)["dispatches"] == 2, "dispatched only: attempt counters are explicit")
        scenarios += 1

        d = root / "observed_before_verified"
        orch, browser, service, journal, remote = _make(d)
        op = "apply:J118:round-1"
        _approved(orch, op, {"job_id": "J118"})
        orch._append_state(op, "planned", attempt=1, approval_id="apr-1")
        orch._append_state(op, "dispatched", attempt=1, ref="s1:t1:1:1:1")
        receipt = {"record_id": "APP-0001", "idempotency_key": op, "payload": {"job_id": "J118"}}
        orch._append_state(op, "observed", attempt=1, outcome="committed", receipt=receipt, evidence="click_receipt")
        service2 = SimService(remote)
        restarted = DurableOrchestrator(journal, SimBrowser(service2), service2)
        actions = restarted.recover(LOCATOR)
        c.ok(actions == [{"op": op, "action": "reconcile", "status": "verified", "state": "verified"}], "observed only: verified from durable receipt")
        c.ok(restarted.state_of(op)["receipt"]["record_id"] == "APP-0001" and restarted.lifecycle(op)[-1] == "verified", "observed only: verified without extra submit")
        c.ok(service2.submit_calls == 0 and service2.query_calls == 0 and restarted.state_of(op)["attempts"] == 1, "observed only: local durable receipt is enough")
        scenarios += 1

    print(json.dumps({"selftest": "ok", "checks": c.count, "scenarios": scenarios}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="持久化工具编排：审批绑定、浏览器重定位、对账恢复与幂等去重")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        selftest()
        return
    demo()


if __name__ == "__main__":
    main()
