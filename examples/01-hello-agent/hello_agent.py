import argparse
import json

MAX_ROUNDS = 4

NOTES_TEXT = "- [ ] 寄出三方协议\n- [x] 备份论文初稿\n- [ ] 预约体检\n- [ ] 读完第 4 站\n"

TOOL_SPECS = {
    "read_notes": {
        "description": "读取待办清单，只读。",
        "input_schema": {"type": "object", "properties": {}, "required": [], "additionalProperties": False},
    },
    "count_open": {
        "description": "统计未完成待办并返回第一条，只读。",
        "input_schema": {
            "type": "object",
            "properties": {"text": {"type": "string", "minLength": 1}},
            "required": ["text"],
            "additionalProperties": False,
        },
    },
}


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


def execute_tool(name, arguments):
    spec = TOOL_SPECS.get(name)
    if spec is None:
        return {"ok": False, "error": "unknown_tool", "available": sorted(TOOL_SPECS)}
    errors = validate_arguments(spec["input_schema"], arguments)
    if errors:
        return {"ok": False, "error": "invalid_arguments", "details": errors}
    if name == "read_notes":
        return {"ok": True, "result": {"text": NOTES_TEXT}}
    lines = [line.strip()[6:] for line in arguments["text"].splitlines() if line.strip().startswith("- [ ] ")]
    return {"ok": True, "result": {"open_count": len(lines), "first_open": lines[0] if lines else None}}


def scripted_model(messages):
    tool_results = [m for m in messages if m["role"] == "tool"]
    if not tool_results:
        return {"type": "tool_call", "id": "call_1", "name": "read_notes", "arguments": {}}
    if len(tool_results) == 1:
        notes = json.loads(tool_results[0]["content"])["result"]["text"]
        return {"type": "tool_call", "id": "call_2", "name": "count_open", "arguments": {"text": notes}}
    result = json.loads(tool_results[-1]["content"])["result"]
    first = result["first_open"] or "无"
    return {"type": "final", "content": f"还有 {result['open_count']} 条待办没完成，第一条是：{first}。"}


def run_loop(model, task, max_rounds=MAX_ROUNDS):
    messages = [{"role": "user", "content": task}]
    events = []
    for step in range(1, max_rounds + 1):
        decision = model(messages)
        if decision["type"] == "final":
            events.append({"step": step, "type": "final", "content": decision["content"]})
            return {"status": "done", "answer": decision["content"], "rounds": step, "messages": messages, "events": events}
        call = {"id": decision["id"], "name": decision["name"], "arguments": decision["arguments"]}
        messages.append({"role": "assistant", "tool_calls": [call]})
        result = execute_tool(call["name"], call["arguments"])
        messages.append({"role": "tool", "tool_call_id": call["id"], "name": call["name"], "content": json.dumps(result, ensure_ascii=False)})
        events.append({"step": step, "type": "tool_call", "tool": call["name"], "tool_call_id": call["id"], "result": result})
    events.append({"step": max_rounds, "type": "stop", "reason": "max_rounds"})
    return {"status": "max_rounds", "answer": None, "rounds": max_rounds, "messages": messages, "events": events}


def is_paired(messages):
    call_ids = [c["id"] for m in messages if m["role"] == "assistant" for c in m.get("tool_calls", [])]
    result_ids = [m["tool_call_id"] for m in messages if m["role"] == "tool"]
    return call_ids == result_ids


def selftest():
    task = "统计待办清单里还有几条没完成，并说出第一条。"
    run = run_loop(scripted_model, task)
    assert run["status"] == "done", run
    assert run["answer"] == "还有 3 条待办没完成，第一条是：寄出三方协议。", run["answer"]
    assert run["rounds"] == 3, run["rounds"]
    assert is_paired(run["messages"]), run["messages"]
    unknown = execute_tool("delete_everything", {})
    assert unknown["error"] == "unknown_tool" and "read_notes" in unknown["available"], unknown
    invalid = execute_tool("count_open", {"text": ""})
    assert invalid["error"] == "invalid_arguments" and invalid["details"] == ["too_short:text"], invalid
    stuck = run_loop(lambda messages: {"type": "tool_call", "id": "loop_1", "name": "read_notes", "arguments": {}}, task, max_rounds=2)
    assert stuck["status"] == "max_rounds" and len(stuck["events"]) == 3, stuck
    print(json.dumps({"selftest": "ok", "checks": 7, "answer": run["answer"]}, ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description="最小可用 Agent：messages 数组 + while 循环 + 工具清单")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        selftest()
        return
    task = "统计待办清单里还有几条没完成，并说出第一条。"
    run = run_loop(scripted_model, task)
    print(f"状态：{run['status']}｜步数：{run['rounds']}")
    for event in run["events"]:
        if event["type"] == "tool_call":
            print(f"步骤 {event['step']} · 工具 {event['tool']} · {json.dumps(event['result']['result'], ensure_ascii=False)}")
        elif event["type"] == "final":
            print(f"步骤 {event['step']} · 回答：{event['content']}")
    print(f"配对检查：{'通过' if is_paired(run['messages']) else '失败'}")


if __name__ == "__main__":
    main()