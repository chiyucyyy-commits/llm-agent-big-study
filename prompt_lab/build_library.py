import json
from collections import Counter
from pathlib import Path

from entries_reference import ENTRIES as REF_ENTRIES
from entries_external import ENTRIES as EXT_ENTRIES
from entries_notes import ENTRIES as NOTE_ENTRIES
from entries_notes_extra import ENTRIES as NOTE_EXTRA_ENTRIES
from entries_notes_batch3 import ENTRIES as NOTE_BATCH3_ENTRIES
from entries_notes_batch4 import ENTRIES as NOTE_BATCH4_ENTRIES

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
ENTRIES = REF_ENTRIES + EXT_ENTRIES + NOTE_ENTRIES + NOTE_EXTRA_ENTRIES + NOTE_BATCH3_ENTRIES + NOTE_BATCH4_ENTRIES

CATEGORY_ORDER = ["系统人格", "风格约束", "学术写作", "研究调研", "仓库审计", "视觉设计", "技术方案", "元提示词"]
CATEGORY_DEF = {
    "系统人格": "长期运行的角色系统提示：视角、边界、输出结构与安全条款",
    "风格约束": "跨任务复用的语言风格与禁用写法",
    "学术写作": "论文写作、润色、审稿与可读性改写",
    "研究调研": "文献检索、综述、创新点论证与跨领域调研",
    "仓库审计": "规则、技能、提示词与仓库文本的分类治理",
    "视觉设计": "UI 审计、改版与可访问性检查",
    "技术方案": "三维/GIS 等技术方案评审与结构化交付",
    "元提示词": "提示词重写、独立审查与通用契约模板",
}
SOURCE_LABEL = {
    "reference_project": "参考项目",
    "research": "独立调研",
    "chat_log": "对话记录",
    "platform": "平台原创",
    "notes": "随手记",
}
SOURCE_ORDER = ["reference_project", "research", "chat_log", "platform", "notes"]
KIND_DEF = {
    "system": "长期系统提示",
    "style": "可拼接风格块",
    "task": "单次任务提示",
    "meta": "改写或审查提示词的元提示",
    "judge": "评审/质疑型提示",
    "workflow": "多阶段流程契约",
}
PUBLIC_SOURCE = {
    "CHAT-01": "独立调研 · 写作规范与对话记录",
    "CHAT-02": "独立调研 · 知网 AI 文献调研提示词",
    "CHAT-03": "独立调研 · 知网 AI 文献调研提示词",
    "CHAT-04": "独立调研 · 知网 AI 文献调研提示词",
    "RESEARCH-01": "独立调研 · LLM 检索提示词",
}


def public_source(entry):
    if entry["source_type"] == "reference_project":
        return SOURCE_LABEL["reference_project"]
    if entry["id"] in PUBLIC_SOURCE:
        return PUBLIC_SOURCE[entry["id"]]
    return entry["source"]


def validate(entries):
    ids = [e["id"] for e in entries]
    if len(ids) != len(set(ids)):
        raise SystemExit("duplicate ids")
    required = {"id", "title", "source_type", "source", "category", "kind", "task", "scope", "variables", "risk", "action", "original_text", "issues", "optimized_version", "optimized_text", "changes", "tags"}
    for e in entries:
        missing = required - set(e)
        if missing:
            raise SystemExit(f"{e.get('id')} missing {sorted(missing)}")
        if e["category"] not in CATEGORY_DEF:
            raise SystemExit(f"{e['id']} bad category {e['category']}")
        if e["kind"] not in KIND_DEF:
            raise SystemExit(f"{e['id']} bad kind {e['kind']}")
        for v in e["variables"]:
            if "{{" + v + "}}" not in e["optimized_text"]:
                raise SystemExit(f"{e['id']} variable {v} absent in optimized_text")
    return ids


def main():
    validate(ENTRIES)
    prev_path = OUT / "prompts.json"
    prev = json.loads(prev_path.read_text(encoding="utf-8")) if prev_path.exists() else {}
    payload = {
        "schema": "prompt_library/v1",
        "author": "池鱼cy",
        "taxonomy": {"categories": CATEGORY_DEF, "kinds": KIND_DEF},
        "stats": {
            "total": len(ENTRIES),
            "by_source_type": dict(Counter(e["source_type"] for e in ENTRIES)),
            "by_category": dict(Counter(e["category"] for e in ENTRIES)),
            "by_action": dict(Counter(e["action"] for e in ENTRIES)),
        },
        "entries": ENTRIES,
    }
    if "quality_gates" in prev:
        payload["quality_gates"] = prev["quality_gates"]
    (OUT / "prompts.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = []
    lines.append("# 提示词库")
    lines.append("")
    by_source = Counter(e["source_type"] for e in ENTRIES)
    source_summary = "、".join(f"{SOURCE_LABEL[k]} {by_source[k]}" for k in SOURCE_ORDER if by_source.get(k))
    lines.append(f"版本：v1｜条目：{len(ENTRIES)} 条（{source_summary}）")
    lines.append("")
    lines.append("## 分类")
    lines.append("")
    lines.append("| 分类 | 定义 | 条目数 |")
    lines.append("|---|---|---|")
    for c in CATEGORY_ORDER:
        n = sum(1 for e in ENTRIES if e["category"] == c)
        lines.append(f"| {c} | {CATEGORY_DEF[c]} | {n} |")
    lines.append("")
    lines.append("## 全表")
    lines.append("")
    lines.append("| ID | 标题 | 分类 | 形态 | 来源 | 处置 |")
    lines.append("|---|---|---|---|---|---|")
    for e in ENTRIES:
        lines.append(f"| {e['id']} | {e['title']} | {e['category']} | {e['kind']} | {SOURCE_LABEL[e['source_type']]} | {e['action']} |")
    lines.append("")
    for c in CATEGORY_ORDER:
        group = [e for e in ENTRIES if e["category"] == c]
        if not group:
            continue
        lines.append(f"## {c}")
        lines.append("")
        for e in group:
            lines.append(f"### {e['id']} · {e['title']}")
            lines.append("")
            lines.append(f"- 来源：{public_source(e)}")
            lines.append(f"- 用途：{e['task']}")
            lines.append(f"- 适用：{e['scope']}")
            lines.append(f"- 处置：{e['action']} · 风险：{e['risk']} · 版本：{e['optimized_version']}")
            lines.append(f"- 发现的问题：{'；'.join(e['issues'])}")
            lines.append(f"- 改动：{'；'.join(e['changes'])}")
            lines.append("")
            lines.append("```text")
            lines.append(e["optimized_text"])
            lines.append("```")
            lines.append("")
    lines += ["---", "", "作者：池鱼cy · 让AI更会用AI", ""]
    (OUT / "library.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(payload["stats"], ensure_ascii=False))


if __name__ == "__main__":
    main()