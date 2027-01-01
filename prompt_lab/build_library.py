import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent
PROMPTS = ROOT / "prompts.json"
PUBLIC_SOURCE = {
    "CHAT-01": "独立调研 · 写作规范与对话记录",
    "CHAT-02": "独立调研 · 知网 AI 文献调研提示词",
    "CHAT-03": "独立调研 · 知网 AI 文献调研提示词",
    "CHAT-04": "独立调研 · 知网 AI 文献调研提示词",
    "RESEARCH-01": "独立调研 · LLM 检索提示词",
}
PLACEHOLDER_RE = re.compile(r"\{\{([a-zA-Z0-9_]+)\}\}")
VERSION_PREFIX_RE = re.compile(r"^版本[：:]\s*v\d+(?:\.\d+)?\n+")
REQUIRED = {
    "id", "title", "source_type", "source", "category", "kind", "task", "scope",
    "variables", "risk", "action", "original_text", "issues", "optimized_version",
    "optimized_text", "changes", "tags", "optimized_text_en",
}


def readable(text, labels, lang):
    body = VERSION_PREFIX_RE.sub("", text)

    def sub(match):
        key = match.group(1)
        if key not in labels:
            raise SystemExit(f"missing slot label for {key}")
        label = labels[key][lang]
        return f"【{label}】" if lang == "zh" else f"[{label}]"

    body = PLACEHOLDER_RE.sub(sub, body)
    if "{{" in body or "}}" in body:
        raise SystemExit("unreplaced placeholder in readable text")
    return body


def public_source(entry, source_labels):
    if entry["source_type"] == "reference_project":
        return source_labels["reference_project"]
    if entry["id"] in PUBLIC_SOURCE:
        return PUBLIC_SOURCE[entry["id"]]
    return entry["source"]


def validate(data):
    entries = data["entries"]
    tax = data["taxonomy"]
    labels = data["slot_labels"]
    categories, kinds = tax["categories"], tax["kinds"]
    source_labels, action_labels = tax["source_labels"], tax["action_labels"]
    ids = [e["id"] for e in entries]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate ids")
    for e in entries:
        missing = REQUIRED - set(e)
        if missing:
            raise SystemExit(f"{e.get('id')} missing {sorted(missing)}")
        if e["category"] not in categories:
            raise SystemExit(f"{e['id']} bad category {e['category']}")
        if e["kind"] not in kinds:
            raise SystemExit(f"{e['id']} bad kind {e['kind']}")
        if e["source_type"] not in source_labels:
            raise SystemExit(f"{e['id']} bad source_type {e['source_type']}")
        if e["action"] not in action_labels:
            raise SystemExit(f"{e['id']} bad action {e['action']}")
        for v in e["variables"]:
            if "{{" + v + "}}" not in e["optimized_text"]:
                raise SystemExit(f"{e['id']} variable {v} absent in optimized_text")
        zh, en = e["optimized_text"], e["optimized_text_en"]
        zh_slots = set(PLACEHOLDER_RE.findall(zh))
        en_slots = set(PLACEHOLDER_RE.findall(en))
        if zh_slots != en_slots:
            raise SystemExit(f"{e['id']} placeholder mismatch zh-only={sorted(zh_slots - en_slots)} en-only={sorted(en_slots - zh_slots)}")
        unknown = sorted(slot for slot in zh_slots | en_slots if slot not in labels)
        if unknown:
            raise SystemExit(f"{e['id']} missing slot labels {unknown}")
        if not str(en).strip():
            raise SystemExit(f"{e['id']} missing optimized_text_en")
        if "版本：" in en or "版本:" in en:
            raise SystemExit(f"{e['id']} english text contains version prefix")
        words = re.findall(r"[A-Za-z][A-Za-z'-]*", en)
        cjk = re.findall(r"[\u4e00-\u9fff]", en)
        if len(words) < 40:
            raise SystemExit(f"{e['id']} english text too short ({len(words)} words)")
        if len(cjk) > 20:
            raise SystemExit(f"{e['id']} english text contains too many CJK chars ({len(cjk)})")
        readable(zh, labels, "zh")
        readable(en, labels, "en")
    return entries


def write_library(entries, data):
    tax = data["taxonomy"]
    labels = data["slot_labels"]
    categories, source_labels = tax["categories"], tax["source_labels"]
    lines = ["# 提示词库", ""]
    by_source = Counter(e["source_type"] for e in entries)
    source_summary = "、".join(f"{source_labels[k]} {by_source[k]}" for k in source_labels if by_source.get(k))
    lines.append(f"条目：{len(entries)} 条（{source_summary}）｜每条含中文与 English 两版，【】与 [] 内为待填字段")
    lines += ["", "## 分类", "", "| 分类 | 定义 | 条目数 |", "|---|---|---|"]
    for c, definition in categories.items():
        n = sum(1 for e in entries if e["category"] == c)
        lines.append(f"| {c} | {definition} | {n} |")
    lines += ["", "## 全表", "", "| ID | 标题 | 分类 | 形态 | 来源 | 处置 |", "|---|---|---|---|---|---|"]
    for e in entries:
        lines.append(f"| {e['id']} | {e['title']} | {e['category']} | {e['kind']} | {source_labels[e['source_type']]} | {e['action']} |")
    lines.append("")
    for c in categories:
        group = [e for e in entries if e["category"] == c]
        if not group:
            continue
        lines += [f"## {c}", ""]
        for e in group:
            lines += [
                f"### {e['id']} · {e['title']}", "",
                f"- 来源：{public_source(e, source_labels)}",
                f"- 用途：{e['task']}",
                f"- 适用：{e['scope']}",
                f"- 处置：{e['action']} · 风险：{e['risk']}",
                f"- 发现的问题：{readable('；'.join(e['issues']), labels, 'zh')}",
                f"- 改动：{readable('；'.join(e['changes']), labels, 'zh')}",
                "", "**中文版**", "", "```text", readable(e["optimized_text"], labels, "zh"), "```", "",
                "**English**", "", "```text", readable(e["optimized_text_en"], labels, "en"), "```", "",
            ]
    lines += ["---", "", "作者：池鱼cy · 让AI更会用AI", ""]
    (ROOT / "library.md").write_text("\n".join(lines) + "\n", encoding="utf-8", newline="\n")


def main():
    data = json.loads(PROMPTS.read_text(encoding="utf-8"))
    entries = validate(data)
    data["stats"] = {
        "total": len(entries),
        "bilingual_entries": sum(1 for e in entries if e.get("optimized_text_en")),
        "by_source_type": dict(Counter(e["source_type"] for e in entries)),
        "by_category": dict(Counter(e["category"] for e in entries)),
        "by_action": dict(Counter(e["action"] for e in entries)),
    }
    PROMPTS.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    write_library(entries, data)
    print(json.dumps(data["stats"], ensure_ascii=False))


if __name__ == "__main__":
    main()