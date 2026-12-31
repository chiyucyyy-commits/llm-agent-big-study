#!/usr/bin/env python3
"""术语与概念词典门禁。

检查：
1. 机器可读词典存在、条目 >= 200、id/zh/en 不重复、按 L0..L8 分层且每层 >= 10 条；
2. 每条字段齐全：定义、阐述、易混、关联（2–4 个真实 id）、来源（1–4 个合法标记）、对应站点与层一致；
3. 来源标记可回溯：S 编号存在于来源清单、调研包目录存在、代称/岗位语料在允许集合内；
4. 岗位提及数与 evidence/jd_term_stats.json 逐条一致；
5. 展示文档与机器可读词典同步（重渲染结果与磁盘一致）；
6. 不含内部项目专名与盘符路径。

用法：
  python -X utf8 tools/concept_lexicon_check.py --check
"""
import argparse
import json
import re
import sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_glossary  # noqa: E402

GLOSSARY_JSON = ROOT / "data" / "concept_glossary.json"
GLOSSARY_MD = ROOT / "docs" / "concept-glossary.md"
JD_STATS = ROOT / "evidence" / "jd_term_stats.json"
SOURCES_MD = ROOT / "docs" / "sources.md"
RESEARCH_DIR = ROOT / "research"
MIN_ENTRIES = 200
LAYER_IDS = ["L0", "L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8"]
RESEARCH_PACKS = {
    "agent_ecosystem_2026", "agent_frameworks_top10_1224", "agent_harness_minimal_1224", "agent_practices_1223",
    "agent_surface_and_rea", "dots_lifearena_lifeworld_1224", "five_articles_1230", "foundation_spatial_1223", "hello_agents", "qoder_video_agent_1224",
}
PROJECT_TAGS = {"工程实践·主工程", "工程实践·场景工程", "工程实践·共享知识中枢", "工程实践·技能资产库", "工程实践·环境运维工程", "平台复现"}
BRANDS = ["Job" + "Compass", "职" + "航", "Spark" + "Trail"]
FORBIDDEN = re.compile("|".join(BRANDS + [b.lower() for b in BRANDS] + [r"[A-Za-z]:[\\/]"]))
CJK = re.compile(r"[\u4e00-\u9fff]")


def cn_len(text):
    return len(CJK.findall(text or ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    errors = []

    if not GLOSSARY_JSON.exists():
        print(json.dumps({"ok": False, "errors": ["缺少 data/concept_glossary.json"]}, ensure_ascii=False))
        raise SystemExit(1)
    data = json.loads(GLOSSARY_JSON.read_text(encoding="utf-8"))
    entries = data.get("entries", [])
    by_id = {e.get("id"): e for e in entries}
    layer_map = {l["id"]: l for l in data.get("layers", [])}

    if len(entries) < MIN_ENTRIES:
        errors.append(f"条目数 {len(entries)} < {MIN_ENTRIES}")
    if len(by_id) != len(entries):
        errors.append("entry id 重复")
    for key in ("zh", "en"):
        dup = [k for k, v in Counter(e.get(key) for e in entries).items() if v > 1]
        if dup:
            errors.append(f"{key} 重复: {dup[:10]}")
    if [l.get("id") for l in data.get("layers", [])] != LAYER_IDS:
        errors.append("layers 顺序或集合不是 L0..L8")
    counts = Counter(e.get("layer") for e in entries)
    for lid in LAYER_IDS:
        if counts.get(lid, 0) < 10:
            errors.append(f"{lid} 条目数不足 10: {counts.get(lid, 0)}")
    if set(counts) - set(LAYER_IDS):
        errors.append(f"未知层: {sorted(set(counts) - set(LAYER_IDS))}")

    source_ids = set(re.findall(r"^\|\s*(S\d{2,3})\s*\|", SOURCES_MD.read_text(encoding="utf-8"), re.M))
    jd_rows = {r["id"]: r for r in json.loads(JD_STATS.read_text(encoding="utf-8"))["terms"]}
    if set(jd_rows) != set(by_id):
        errors.append(f"词典与岗位词表 id 集合不一致: +{len(set(by_id) - set(jd_rows))} -{len(set(jd_rows) - set(by_id))}")

    for e in entries:
        eid = e.get("id", "?")
        layer = layer_map.get(e.get("layer"))
        if not layer:
            errors.append(f"{eid}: 未知层 {e.get('layer')}")
        elif e.get("station") != layer.get("station"):
            errors.append(f"{eid}: 站点 {e.get('station')} 与层 {layer.get('station')} 不一致")
        for k in ("zh", "en", "group", "definition", "elaboration", "confusable"):
            if not isinstance(e.get(k), str) or not e[k].strip():
                errors.append(f"{eid}: 缺少 {k}")
        if cn_len(e.get("definition", "")) < 15:
            errors.append(f"{eid}: definition 过短")
        if cn_len(e.get("elaboration", "")) < 60:
            errors.append(f"{eid}: elaboration 过短")
        if cn_len(e.get("confusable", "")) < 10:
            errors.append(f"{eid}: confusable 过短")
        rel = e.get("related") or []
        if not (2 <= len(rel) <= 4):
            errors.append(f"{eid}: related 数量 {len(rel)} 不在 2..4")
        for r in rel:
            if r not in by_id or r == eid:
                errors.append(f"{eid}: 非法关联 {r}")
        src = e.get("source") or []
        if not (1 <= len(src) <= 4):
            errors.append(f"{eid}: source 数量 {len(src)} 不在 1..4")
        for s in src:
            ok = (
                s in source_ids
                or s == "岗位语料 2026-12-24"
                or (s.startswith("调研包 ") and s[4:] in RESEARCH_PACKS and (RESEARCH_DIR / s[4:]).is_dir())
                or s in PROJECT_TAGS
            )
            if not ok:
                errors.append(f"{eid}: 来源标记不可回溯 {s!r}")
        jd = e.get("jd") or {}
        row = jd_rows.get(eid)
        if row and any(jd.get(k) != row[k] for k in ("all", "ai", "agent", "ai_share")):
            errors.append(f"{eid}: 岗位提及数与证据不一致")
        blob = " ".join([e.get("zh", ""), e.get("en", ""), e.get("definition", ""), e.get("elaboration", ""), e.get("confusable", "")])
        if FORBIDDEN.search(blob):
            errors.append(f"{eid}: 禁用专名或路径 {FORBIDDEN.search(blob).group(0)!r}")
        if re.search(r"[`*#\n]", blob):
            errors.append(f"{eid}: 字段含 Markdown 记号或换行")

    md = GLOSSARY_MD.read_text(encoding="utf-8") if GLOSSARY_MD.exists() else ""
    if not md:
        errors.append("缺少 docs/concept-glossary.md")
    else:
        fresh = build_glossary.render(data)
        if fresh != md:
            errors.append("docs/concept-glossary.md 与机器可读词典不同步（需重跑构建脚本）")
        for lid in LAYER_IDS:
            layer = layer_map.get(lid, {})
            head = f"## {lid} {layer.get('name')}（{layer.get('station')} · {counts.get(lid, 0)} 条）"
            if head not in md:
                errors.append(f"文档缺少层标题: {head}")
        for e in entries:
            if f"### {e['id']} {e['zh']}（{e['en']}）" not in md:
                errors.append(f"文档缺少条目: {e['id']}")
        if FORBIDDEN.search(md):
            errors.append(f"文档含禁用专名或路径 {FORBIDDEN.search(md).group(0)!r}")

    report = {
        "ok": not errors,
        "entries": len(entries),
        "by_layer": {lid: counts.get(lid, 0) for lid in LAYER_IDS},
        "terms_with_jd_mentions": sum(1 for e in entries if (e.get("jd") or {}).get("ai", 0) > 0),
        "md_bytes": len(md.encode("utf-8")),
        "errors": errors[:40],
        "error_count": len(errors),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.check and errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()