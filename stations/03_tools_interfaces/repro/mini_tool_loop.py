import argparse
import copy
import hashlib
import json
from dataclasses import dataclass, field

TOOL_SPECS = {
    "search_jobs": {
        "description": "按关键词检索岗位，只读。",
        "read_only": True,
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "minLength": 1}, "city": {"type": "string"}},
            "required": ["query"],
            "additionalProperties": False,
        },
    },
    "save_job": {
        "description": "把岗位加入收藏，有写入副作用，需要用户确认与幂等键。",
        "read_only": False,
        "input_schema": {
            "type": "object",
            "properties": {"job_id": {"type": "string", "minLength": 1}, "idempotency_key": {"type": "string", "minLength": 6}},
            "required": ["job_id", "idempotency_key"],
            "additionalProperties": False,
        },
    },
}


def validate_args(spec, args):
    schema = spec["input_schema"]
    if not isinstance(args, dict):
        return ["arguments_not_object"]
    errors = []
    for key in schema.get("required", []):
        if key not in args:
            errors.append(f"missing:{key}")
    for key, value in args.items():
        if key not in schema["properties"]:
            if schema.get("additionalProperties") is False:
                errors.append(f"unexpected:{key}")
            continue
        rule = schema["properties"][key]
        if rule["type"] == "string" and not isinstance(value, str):
            errors.append(f"type:{key}")
        elif rule["type"] == "string" and len(value) < rule.get("minLength", 0):
            errors.append(f"too_short:{key}")
    return errors


@dataclass
class AuditLog:
    rows: list = field(default_factory=list)

    def add(self, step, tool, attempt, args, status, code="", idem=""):
        raw = json.dumps(args, sort_keys=True, ensure_ascii=False)
        self.rows.append({
            "step": step,
            "tool": tool,
            "attempt": attempt,
            "args_hash": hashlib.sha256(raw.encode("utf-8")).hexdigest()[:10],
            "status": status,
            "code": code,
            "idempotency_key": idem,
        })


class JobTools:
    def __init__(self):
        self.jobs = {"J101": {"title": "Python 后端"}, "J202": {"title": "数据开发"}}
        self.saved = {}
        self.save_effects = 0
        self.search_calls = 0

    def search_jobs(self, args):
        self.search_calls += 1
        if self.search_calls == 1:
            raise TimeoutError("simulated transient timeout")
        q = args["query"].lower()
        hits = [{"job_id": k, **v} for k, v in self.jobs.items() if q in (k + v["title"]).lower()]
        return {"ok": True, "data": {"total": len(hits), "jobs": hits}}

    def save_job(self, args):
        key = args["idempotency_key"]
        if key in self.saved:
            return {"ok": True, "data": {"job_id": args["job_id"], "cached": True}}
        if args["job_id"] not in self.jobs:
            return {"ok": False, "error": {"code": "NOT_FOUND", "message": "岗位不存在"}}
        self.saved[key] = args["job_id"]
        self.save_effects += 1
        return {"ok": True, "data": {"job_id": args["job_id"], "cached": False}}


class Harness:
    def __init__(self, tools=None, max_steps=8):
        self.tools = tools or JobTools()
        self.specs = TOOL_SPECS
        self.audit = AuditLog()
        self.max_steps = max_steps
        self.confirmed_writes = set()
        self.counters = {"validation_errors": 0, "permission_denied": 0, "unknown_tool": 0, "timeout_retries": 0, "duplicate_cache_hits": 0}

    def execute(self, step, call):
        name = call.get("name", "")
        args = copy.deepcopy(call.get("arguments", {}))
        if name not in self.specs:
            self.counters["unknown_tool"] += 1
            self.audit.add(step, name, 0, args, "denied", "TOOL_NOT_FOUND")
            return {"ok": False, "error": {"code": "TOOL_NOT_FOUND", "message": f"未知工具：{name}", "retryable": False}}
        spec = self.specs[name]
        errors = validate_args(spec, args)
        if errors:
            self.counters["validation_errors"] += 1
            self.audit.add(step, name, 0, args, "rejected", "INVALID_ARGS")
            return {"ok": False, "error": {"code": "INVALID_ARGS", "message": ",".join(errors), "retryable": True}}
        idem = args.get("idempotency_key", "")
        if not spec["read_only"] and name not in self.confirmed_writes:
            self.counters["permission_denied"] += 1
            self.audit.add(step, name, 0, args, "denied", "CONFIRM_REQUIRED", idem)
            return {"ok": False, "error": {"code": "CONFIRM_REQUIRED", "message": "写操作需用户确认", "retryable": False}}
        for attempt in range(1, 3):
            try:
                result = getattr(self.tools, name)(args)
                if result["ok"] and result["data"].get("cached"):
                    self.counters["duplicate_cache_hits"] += 1
                self.audit.add(step, name, attempt, args, "ok" if result["ok"] else "error", result.get("error", {}).get("code", ""), idem)
                return result
            except TimeoutError as exc:
                self.counters["timeout_retries"] += 1
                self.audit.add(step, name, attempt, args, "error", "TIMEOUT", idem)
                if attempt == 2:
                    return {"ok": False, "error": {"code": "TIMEOUT", "message": str(exc), "retryable": True}}
        return {"ok": False, "error": {"code": "UNKNOWN", "message": "unreachable", "retryable": False}}


def scripted_model(step, observations):
    script = [
        {"name": "search_jobs", "arguments": {"city": "南昌"}},
        {"name": "search_jobs", "arguments": {"query": "Python"}},
        {"name": "save_job", "arguments": {"job_id": "J101", "idempotency_key": "save-J101-001"}},
        {"name": "read_secret_file", "arguments": {"path": "x"}},
        {"name": "save_job", "arguments": {"job_id": "J101", "idempotency_key": "save-J101-001"}},
        {"name": "save_job", "arguments": {"job_id": "J101", "idempotency_key": "save-J101-001"}},
    ]
    if step < len(script):
        return {"type": "tool_call", "call": script[step]}
    return {"type": "final", "content": "已找到 J101 并只收藏一次；重复调用命中幂等缓存，写操作已确认。"}


def run_loop(confirm_before_step=4):
    harness = Harness(JobTools(), max_steps=8)
    observations = []
    steps = []
    final = None
    for step in range(harness.max_steps):
        if step == confirm_before_step:
            harness.confirmed_writes.add("save_job")
        action = scripted_model(step, observations)
        if action["type"] == "final":
            final = action["content"]
            break
        observation = harness.execute(step, action["call"])
        observations.append(observation)
        steps.append({"step": step, "call": action["call"], "observation": observation})
    return harness, observations, steps, final


def run():
    harness, observations, steps, final = run_loop()
    mcp_demo = [
        {"jsonrpc": "2.0", "id": 1, "method": "tools/list", "params": {}},
        {"jsonrpc": "2.0", "id": 1, "result": {"tools": [{"name": k, "description": v["description"], "inputSchema": v["input_schema"], "annotations": {"readOnlyHint": v["read_only"]}} for k, v in TOOL_SPECS.items()]}},
    ]
    out = {
        "counters": harness.counters,
        "save_effects": harness.tools.save_effects,
        "saved": harness.tools.saved,
        "search_calls": harness.tools.search_calls,
        "audit_rows": harness.audit.rows,
        "final": final,
        "terminated_by": "final" if final else "max_steps",
        "mcp_envelope_demo": mcp_demo,
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        harness, _, _, final = run_loop()
        assert harness.counters["validation_errors"] == 1
        assert harness.counters["permission_denied"] == 1
        assert harness.counters["unknown_tool"] == 1
        assert harness.counters["timeout_retries"] == 1
        assert harness.counters["duplicate_cache_hits"] == 1
        assert harness.tools.save_effects == 1
        assert final is not None
        print("selftest ok")
        return
    run()


if __name__ == "__main__":
    main()