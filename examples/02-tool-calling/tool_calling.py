import argparse
import json

TOOL_SPECS = {
    "search_jobs": {
        "description": "按关键词检索岗位，只读。",
        "input_schema": {
            "type": "object",
            "properties": {"query": {"type": "string", "minLength": 1}},
            "required": ["query"],
            "additionalProperties": False,
        },
        "read_only": True,
    },
    "save_job": {
        "description": "把岗位加入收藏，有写入副作用，需要用户确认与幂等键。",
        "input_schema": {
            "type": "object",
            "properties": {
                "job_id": {"type": "string", "minLength": 1},
                "idempotency_key": {"type": "string", "minLength": 6},
            },
            "required": ["job_id", "idempotency_key"],
            "additionalProperties": False,
        },
        "read_only": False,
    },
}

JOBS = {"j1": "Python 后端实习生", "j2": "数据分析实习生"}

SCRIPTED_MODEL = [
    {"type": "tool_call", "id": "call_1", "name": "search", "arguments": {}},
    {"type": "tool_call", "id": "call_2", "name": "search_jobs", "arguments": {}},
    {"type": "tool_call", "id": "call_3", "name": "search_jobs", "arguments": {"query": "Python"}},
    {"type": "tool_call", "id": "call_4", "name": "save_job", "arguments": {"job_id": "j1"}},
    {"type": "tool_call", "id": "call_5", "name": "save_job", "arguments": {"job_id": "j1", "idempotency_key": "save-j1-01"}},
    {"type": "tool_call", "id": "call_6", "name": "save_job", "arguments": {"job_id": "j1", "idempotency_key": "save-j1-01"}},
    {"type": "final", "content": "已收藏岗位 j1，写入只发生一次。"},
]


def validate_arguments(schema, arguments):
    if not isinstance(arguments, dict):
        return ["arguments_not_object"]
    errors = []
    for key in schema.get("required", []):
        if key not in arguments:
            errors.append(f"missing:{key}")
    for key, value in arguments.items():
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


class Sandbox:
    def __init__(self):
        self.search_calls = 0
        self.save_effects = 0
        self.save_results = {}
        self.approved = True

    def execute(self, name, arguments):
        spec = TOOL_SPECS.get(name)
        if spec is None:
            return {"ok": False, "error": "unknown_tool", "available": sorted(TOOL_SPECS), "retryable": False}
        errors = validate_arguments(spec["input_schema"], arguments)
        if errors:
            return {"ok": False, "error": "invalid_arguments", "details": errors, "retryable": False}
        if spec["read_only"]:
            self.search_calls += 1
            if self.search_calls == 1:
                return {"ok": False, "error": "timeout", "retryable": True}
            query = arguments["query"].lower()
            hits = [job_id for job_id, title in JOBS.items() if query in title.lower()]
            return {"ok": True, "result": {"hits": hits}}
        if not self.approved:
            return {"ok": False, "error": "needs_confirmation", "retryable": False}
        key = arguments["idempotency_key"]
        if key in self.save_results:
            cached = dict(self.save_results[key])
            cached["cached"] = True
            return {"ok": True, "result": cached}
        self.save_effects += 1
        saved = {"job_id": arguments["job_id"], "effects": self.save_effects}
        self.save_results[key] = saved
        return {"ok": True, "result": saved}


def describe(result):
    if result.get("ok"):
        return json.dumps(result["result"], ensure_ascii=False)
    if result["error"] == "unknown_tool":
        return "available=" + str(result["available"])
    if result["error"] == "invalid_arguments":
        return "details=" + str(result["details"])
    return result["error"]


def run(script=SCRIPTED_MODEL, max_attempts=2):
    sandbox = Sandbox()
    messages = []
    steps = []
    errors_returned = 0
    stop_reason = "max_rounds"
    for index, decision in enumerate(script, start=1):
        if decision["type"] == "final":
            messages.append({"role": "assistant", "content": decision["content"]})
            steps.append({"step": index, "type": "final", "content": decision["content"]})
            stop_reason = "final"
            break
        call = {"id": decision["id"], "name": decision["name"], "arguments": decision["arguments"]}
        messages.append({"role": "assistant", "tool_calls": [call]})
        result = sandbox.execute(call["name"], call["arguments"])
        attempt = 1
        if not result["ok"] and result.get("retryable") and attempt < max_attempts:
            attempt = 2
            result = sandbox.execute(call["name"], call["arguments"])
        messages.append({"role": "tool", "tool_call_id": call["id"], "name": call["name"], "content": json.dumps(result, ensure_ascii=False)})
        if not result["ok"]:
            errors_returned += 1
        status = "ok" if result["ok"] else result["error"]
        steps.append({"step": index, "type": "tool_call", "tool": call["name"], "attempt": attempt, "status": status, "detail": describe(result)})
    return {
        "stop_reason": stop_reason,
        "messages": messages,
        "steps": steps,
        "search_calls": sandbox.search_calls,
        "save_effects": sandbox.save_effects,
        "errors_returned": errors_returned,
        "audit_records": len(steps),
    }


def is_paired(messages):
    call_ids = [c["id"] for m in messages if m["role"] == "assistant" for c in m.get("tool_calls", [])]
    result_ids = [m["tool_call_id"] for m in messages if m["role"] == "tool"]
    return call_ids == result_ids


def selftest():
    run_result = run()
    assert run_result["stop_reason"] == "final", run_result["stop_reason"]
    assert run_result["search_calls"] == 2, run_result["search_calls"]
    assert run_result["save_effects"] == 1, run_result["save_effects"]
    assert run_result["errors_returned"] == 3, run_result["errors_returned"]
    assert run_result["audit_records"] == 7, run_result["audit_records"]
    assert is_paired(run_result["messages"]), run_result["messages"]
    statuses = [s["status"] for s in run_result["steps"] if s["type"] == "tool_call"]
    assert statuses == ["unknown_tool", "invalid_arguments", "ok", "invalid_arguments", "ok", "ok"], statuses
    attempts = [s["attempt"] for s in run_result["steps"] if s["type"] == "tool_call"]
    assert attempts == [1, 1, 2, 1, 1, 1], attempts
    cached = [s for s in run_result["steps"] if s["type"] == "tool_call"][-1]["detail"]
    assert '"cached": true' in cached, cached
    guarded = Sandbox()
    guarded.approved = False
    refused = guarded.execute("save_job", {"job_id": "j1", "idempotency_key": "save-j1-01"})
    assert refused["error"] == "needs_confirmation" and guarded.save_effects == 0, refused
    print(json.dumps({"selftest": "ok", "checks": 10, "save_effects": run_result["save_effects"], "search_calls": run_result["search_calls"]}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="工具调用与错误处理：schema 校验、重试、确认闸、幂等")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        selftest()
        return
    run_result = run()
    for step in run_result["steps"]:
        if step["type"] == "final":
            print(f"步骤 {step['step']} · 回答：{step['content']}")
            continue
        suffix = f"（第 {step['attempt']} 次尝试）" if step["attempt"] > 1 else ""
        print(f"步骤 {step['step']} · {step['tool']} · {step['status']}{suffix} · {step['detail']}")
    print(
        f"汇总：stop_reason={run_result['stop_reason']}, search_calls={run_result['search_calls']}, "
        f"save_effects={run_result['save_effects']}, errors_returned={run_result['errors_returned']}, "
        f"audit_records={run_result['audit_records']}"
    )


if __name__ == "__main__":
    main()