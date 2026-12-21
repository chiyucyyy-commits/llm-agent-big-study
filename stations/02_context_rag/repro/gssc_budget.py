import argparse
import json


def count_tokens(text):
    cjk = sum(1 for ch in text if "\u4e00" <= ch <= "\u9fff")
    buffer = []
    for ch in text:
        if ch.isascii() and (ch.isalnum() or ch in "_-"):
            buffer.append(ch)
        else:
            buffer.append(" ")
    ascii_words = len([w for w in "".join(buffer).split() if w])
    return cjk + ascii_words


SYSTEM = "系统规则：只依据证据回答，缺证据写未提供。"
QUERY = "如何给重试配置加幂等键并修完未决问题？"
PACKETS = [
    {"id": "mem-1", "type": "memory", "text": "上次决定：重试上限 2 次，超时 5 秒。", "relevance": 0.6, "age_days": 3},
    {"id": "rag-1", "type": "rag_result", "text": "幂等键 = 请求 ID + 用户 ID。", "relevance": 0.95, "age_days": 1},
    {"id": "note-1", "type": "note", "text": "阻塞：timeout=0 触发重试风暴，待修。", "relevance": 0.8, "age_days": 0},
    {"id": "noise-1", "type": "general", "text": "食堂周五供应清蒸鱼。", "relevance": 0.05, "age_days": 30},
    {"id": "note-2", "type": "note", "text": "未决问题：验证器要求 idempotent=true。", "relevance": 0.7, "age_days": 2},
]


def score(packet):
    recency = 1.0 / (1.0 + packet["age_days"])
    return round(0.7 * packet["relevance"] + 0.3 * recency, 4)


def gather():
    return [dict(p, tokens=count_tokens(p["text"]), score=score(p)) for p in PACKETS]


def select(packets, budget):
    system_tokens = count_tokens(SYSTEM)
    remaining = budget - system_tokens
    ordered = sorted(enumerate(packets), key=lambda x: (-x[1]["score"], x[0]))
    kept, dropped = [], []
    for index, packet in ordered:
        if packet["tokens"] <= remaining:
            kept.append((index, packet))
            remaining -= packet["tokens"]
        else:
            dropped.append(packet)
    kept.sort(key=lambda x: x[0])
    return kept, dropped, system_tokens


def structure(kept):
    sections = [("[Role & Policies]", SYSTEM)]
    evidence = [p["text"] for _, p in kept if p["type"] in ("rag_result", "knowledge")]
    context = [p["text"] for _, p in kept if p["type"] not in ("rag_result", "knowledge")]
    if evidence:
        sections.append(("[Evidence]", "\n".join(evidence)))
    if context:
        sections.append(("[Context]", "\n".join(context)))
    sections.append(("[User Query]", QUERY))
    return "\n\n".join(f"{head}\n{body}" for head, body in sections)


def truncate_to_tokens(text, max_tokens):
    limit = len(text)
    while limit > 0 and count_tokens(text[:limit]) > max_tokens:
        limit -= 1
    return text[:limit]


def compress(context, max_tokens):
    sections = context.split("\n\n")
    if count_tokens(context) <= max_tokens:
        return context, sections
    if len(sections) == 1:
        return context, sections
    first, last, middle = sections[0], sections[-1], sections[1:-1]
    first_tokens = count_tokens(first)
    last_tokens = count_tokens(last)
    if first_tokens + last_tokens > max_tokens:
        return first, [first]
    kept = [first]
    current = first_tokens
    for section in middle:
        tokens = count_tokens(section)
        if current + last_tokens + tokens <= max_tokens:
            kept.append(section)
            current += tokens
            continue
        remaining = max_tokens - current - last_tokens
        if remaining >= 8:
            kept.append(truncate_to_tokens(section, remaining) + "[...]")
        break
    kept.append(last)
    return "\n\n".join(kept), kept


def build(budget):
    packets = gather()
    kept, dropped, system_tokens = select(packets, budget)
    raw_context = structure(kept)
    before = count_tokens(raw_context)
    final, kept_sections = compress(raw_context, budget)
    return {
        "budget_tokens": budget,
        "system_tokens": system_tokens,
        "candidate_scores": {p["id"]: p["score"] for p in packets},
        "selected": [p["id"] for _, p in kept],
        "dropped": [p["id"] for p in dropped],
        "structured_tokens_before_compress": before,
        "compressed": before > budget,
        "kept_section_count": len(kept_sections),
        "final_tokens": count_tokens(final),
        "system_retained": SYSTEM in final,
        "context": final,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        result = build(72)
        assert result["system_retained"] is True
        assert "noise-1" in result["dropped"]
        assert result["compressed"] is True
        assert result["final_tokens"] <= 96
        assert build(72) == result
        tiny = build(12)
        assert tiny["system_retained"] is True
        assert tiny["selected"] == []
        print("selftest ok")
        return
    print(json.dumps(build(72), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()