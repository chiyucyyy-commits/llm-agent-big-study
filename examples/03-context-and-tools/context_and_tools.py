import copy
import hashlib
import json

POINTER_THRESHOLD = 120


def offload_result(content):
    raw = content.encode("utf-8")
    digest = hashlib.sha256(raw).hexdigest()
    return {
        "offloaded": True,
        "path": f"refs/tool_results/{digest[:16]}.txt",
        "sha256": digest,
        "preview": content[:24],
    }, content


def read_offloaded(pointer, blob_store):
    raw = blob_store[pointer["path"]]
    if hashlib.sha256(raw.encode("utf-8")).hexdigest() != pointer["sha256"]:
        raise ValueError("sha256_mismatch")
    return raw


def tool_call_ids(message):
    if message.get("role") == "assistant":
        return [c["id"] for c in message.get("tool_calls", [])]
    return []


def compact_messages_atomic(messages, keep_last_pairs):
    pairs = []
    i = 0
    while i < len(messages):
        msg = messages[i]
        ids = tool_call_ids(msg)
        if ids:
            block = [msg]
            j = i + 1
            found = []
            while j < len(messages) and messages[j].get("role") == "tool":
                block.append(messages[j])
                found.append(messages[j]["tool_call_id"])
                j += 1
            if set(found) != set(ids) or len(found) != len(ids):
                raise ValueError(f"orphan_tool_pair_at:{i}")
            pairs.append(block)
            i = j
        elif msg.get("role") == "tool":
            raise ValueError(f"orphan_tool_result_at:{i}")
        else:
            pairs.append([msg])
            i += 1
    kept = [pair for pair in pairs if tool_call_ids(pair[0])][-keep_last_pairs:]
    kept_ids = {id(m) for pair in kept for m in pair}
    out = []
    for pair in pairs:
        for msg in pair:
            if id(msg) in kept_ids or tool_call_ids(msg) or msg.get("role") != "tool":
                out.append(copy.deepcopy(msg))
            else:
                slim = dict(msg)
                slim["content"] = "[cleared: call record kept, result offloaded]"
                out.append(slim)
    return out


def build_turn(static_instruction, dynamic_context, events):
    system_text = static_instruction
    return [
        {"role": "system", "content": system_text},
        {"role": "user", "content": dynamic_context},
        *copy.deepcopy(events),
    ]


def longest_common_prefix_messages(a, b):
    for i, (x, y) in enumerate(zip(a, b)):
        if x != y:
            return i
    return min(len(a), len(b))


def demo():
    big = "tool-output-line:" * 40
    pointer, raw = offload_result(big)
    store = {pointer["path"]: raw}
    messages = [
        {"role": "user", "content": "查一下配置"},
        {"role": "assistant", "content": "", "tool_calls": [{"id": "c1", "type": "function", "function": {"name": "read", "arguments": "{}"}}]},
        {"role": "tool", "tool_call_id": "c1", "content": big},
        {"role": "assistant", "content": "第一轮结论"},
        {"role": "assistant", "content": "", "tool_calls": [{"id": "c2", "type": "function", "function": {"name": "grep", "arguments": "{}"}}]},
        {"role": "tool", "tool_call_id": "c2", "content": "short result"},
    ]
    compacted = compact_messages_atomic(messages, 1)
    prefix_v1 = build_turn("You are a reviewer. Output JSON.", "cwd=/repo", [])
    prefix_v2 = build_turn("You are a reviewer. Output JSON.", "cwd=/repo", [{"role": "user", "content": "permission=read-only"}])
    naive_v2 = build_turn("You are a reviewer. Output JSON.", "cwd=/other", [{"role": "user", "content": "permission=read-only"}])
    return {
        "offload_pointer": pointer,
        "offload_roundtrip_ok": read_offloaded(pointer, store) == big,
        "compacted_messages": compacted,
        "static_instruction_keeps_braces_literal": build_turn("Keep {cwd} literal", "x", [])[0]["content"] == "Keep {cwd} literal",
        "append_only_common_prefix_messages": longest_common_prefix_messages(prefix_v1, prefix_v2),
        "in_place_edit_common_prefix_messages": longest_common_prefix_messages(prefix_v1, naive_v2),
    }


def selftest():
    big = "x" * (POINTER_THRESHOLD * 4)
    ptr, raw = offload_result(big)
    store = {ptr["path"]: raw}
    assert read_offloaded(ptr, store) == raw
    corrupt = dict(store)
    corrupt[ptr["path"]] = "tampered"
    try:
        read_offloaded(ptr, corrupt)
        raise AssertionError("tamper_not_detected")
    except ValueError:
        pass
    msgs = [
        {"role": "assistant", "content": "", "tool_calls": [{"id": "a"}, {"id": "b"}]},
        {"role": "tool", "tool_call_id": "a", "content": "r1"},
        {"role": "tool", "tool_call_id": "b", "content": "r2"},
    ]
    compacted = compact_messages_atomic(msgs, 0)
    assert [m.get("tool_call_id") for m in compacted if m["role"] == "tool"] == ["a", "b"]
    try:
        compact_messages_atomic([msgs[0], msgs[1]], 0)
        raise AssertionError("missing_b_not_caught")
    except ValueError:
        pass
    try:
        compact_messages_atomic([msgs[1]], 0)
        raise AssertionError("orphan_not_caught")
    except ValueError:
        pass
    p1 = build_turn("S", "D", [])
    assert longest_common_prefix_messages(p1, build_turn("S", "D2", [])) == 1
    assert longest_common_prefix_messages(p1, build_turn("S", "D", [{"role": "user", "content": "tail"}])) == 2
    assert build_turn("Keep {cwd}", "x", [])[0]["content"] == "Keep {cwd}"
    print(json.dumps({"selftest": "ok", "checks": 9}))


if __name__ == "__main__":
    import sys
    if "--selftest" in sys.argv[1:]:
        selftest()
    else:
        print(json.dumps(demo(), ensure_ascii=False, indent=2))
