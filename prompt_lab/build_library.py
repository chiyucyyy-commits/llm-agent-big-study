import json
import re
from collections import Counter
from pathlib import Path

from entries_reference import ENTRIES as REF_ENTRIES
from entries_external import ENTRIES as EXT_ENTRIES
from entries_notes import ENTRIES as NOTE_ENTRIES
from entries_notes_extra import ENTRIES as NOTE_EXTRA_ENTRIES
from entries_notes_batch3 import ENTRIES as NOTE_BATCH3_ENTRIES
from entries_notes_batch4 import ENTRIES as NOTE_BATCH4_ENTRIES
from entries_platform import ENTRIES as PLAT_ENTRIES
from slot_labels import SLOT_LABELS, slot_labels_payload

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent
ENTRIES = REF_ENTRIES + EXT_ENTRIES + NOTE_ENTRIES + NOTE_EXTRA_ENTRIES + NOTE_BATCH3_ENTRIES + NOTE_BATCH4_ENTRIES + PLAT_ENTRIES

CATEGORY_ORDER = ["系统契约", "风格约束", "学术写作", "研究调研", "工程编码", "数据分析", "仓库审计", "视觉设计", "技术方案", "元提示词"]
CATEGORY_DEF = {
    "系统契约": "长期运行的系统提示：边界、输出结构与安全条款",
    "风格约束": "跨任务复用的语言风格与禁用写法",
    "学术写作": "论文写作、润色、审稿与可读性改写",
    "研究调研": "文献检索、综述、创新点论证与跨领域调研",
    "工程编码": "代码审查、故障诊断、测试设计与性能优化",
    "数据分析": "数据质量、指标口径与结论核验",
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
PLACEHOLDER_RE = re.compile(r"\{\{([a-zA-Z0-9_]+)\}\}")
VERSION_PREFIX_RE = re.compile(r"^版本[：:]\s*v\d+(?:\.\d+)?\n+")


def public_source(entry):
    if entry["source_type"] == "reference_project":
        return SOURCE_LABEL["reference_project"]
    if entry["id"] in PUBLIC_SOURCE:
        return PUBLIC_SOURCE[entry["id"]]
    return entry["source"]


def readable(text, lang):
    body = VERSION_PREFIX_RE.sub("", text)

    def sub(match):
        key = match.group(1)
        if key not in SLOT_LABELS:
            raise SystemExit(f"missing slot label for {key}")
        label = SLOT_LABELS[key][0] if lang == "zh" else SLOT_LABELS[key][1]
        return f"【{label}】" if lang == "zh" else f"[{label}]"

    body = PLACEHOLDER_RE.sub(sub, body)
    if "{{" in body or "}}" in body:
        raise SystemExit("unreplaced placeholder in readable text")
    return body


def load_translations():
    path = OUT / "translations_en.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    return data["translations"]


def validate(entries, translations):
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
        readable(e["optimized_text"], "zh")
    missing_en = sorted(set(ids) - set(translations))
    extra_en = sorted(set(translations) - set(ids))
    if missing_en or extra_en:
        raise SystemExit(f"translations_en mismatch missing={missing_en} extra={extra_en}")
    for e in entries:
        zh = e["optimized_text"]
        en = translations[e["id"]]
        zh_slots = set(PLACEHOLDER_RE.findall(zh))
        en_slots = set(PLACEHOLDER_RE.findall(en))
        if zh_slots != en_slots:
            raise SystemExit(f"{e['id']} placeholder mismatch zh-only={sorted(zh_slots - en_slots)} en-only={sorted(en_slots - zh_slots)}")
        unknown = sorted(slot for slot in zh_slots | en_slots if slot not in SLOT_LABELS)
        if unknown:
            raise SystemExit(f"{e['id']} missing slot labels {unknown}")
        if "版本：" in en or "版本:" in en:
            raise SystemExit(f"{e['id']} english text contains version prefix")
        words = re.findall(r"[A-Za-z][A-Za-z'-]*", en)
        cjk = re.findall(r"[\u4e00-\u9fff]", en)
        if len(words) < 40:
            raise SystemExit(f"{e['id']} english text too short ({len(words)} words)")
        if len(cjk) > 20:
            raise SystemExit(f"{e['id']} english text contains too many CJK chars ({len(cjk)})")
        readable(en, "en")
    return ids


def main():
    translations = load_translations()
    validate(ENTRIES, translations)
    bilingual = [dict(e, optimized_text_en=translations[e["id"]]) for e in ENTRIES]
    prev_path = OUT / "prompts.json"
    prev = json.loads(prev_path.read_text(encoding="utf-8")) if prev_path.exists() else {}
    payload = {
        "schema": "prompt_library/v1",
        "author": "池鱼cy",
        "languages": ["zh", "en"],
        "taxonomy": {"categories": CATEGORY_DEF, "kinds": KIND_DEF},
        "slot_labels": slot_labels_payload(),
        "stats": {
            "total": len(bilingual),
            "bilingual_entries": sum(1 for e in bilingual if e.get("optimized_text_en")),
            "by_source_type": dict(Counter(e["source_type"] for e in bilingual)),
            "by_category": dict(Counter(e["category"] for e in bilingual)),
            "by_action": dict(Counter(e["action"] for e in bilingual)),
        },
        "entries": bilingual,
    }
    if "quality_gates" in prev:
        payload["quality_gates"] = prev["quality_gates"]
    (OUT / "prompts.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    lines = []
    lines.append("# 提示词库")
    lines.append("")
    by_source = Counter(e["source_type"] for e in ENTRIES)
    source_summary = "、".join(f"{SOURCE_LABEL[k]} {by_source[k]}" for k in SOURCE_ORDER if by_source.get(k))
    lines.append(f"条目：{len(ENTRIES)} 条（{source_summary}）｜每条含中文与 English 两版，【】与 [] 内为待填字段")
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
            lines.append(f"- 处置：{e['action']} · 风险：{e['risk']}")
            lines.append(f"- 发现的问题：{readable('；'.join(e['issues']), 'zh')}")
            lines.append(f"- 改动：{readable('；'.join(e['changes']), 'zh')}")
            lines.append("")
            lines.append("**中文版**")
            lines.append("")
            lines.append("```text")
            lines.append(readable(e["optimized_text"], "zh"))
            lines.append("```")
            lines.append("")
            lines.append("**English**")
            lines.append("")
            lines.append("```text")
            lines.append(readable(translations[e["id"]], "en"))
            lines.append("```")
            lines.append("")
    lines += ["---", "", "作者：池鱼cy · 让AI更会用AI", ""]
    (OUT / "library.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(json.dumps(payload["stats"], ensure_ascii=False))


if __name__ == "__main__":
    main()