#!/usr/bin/env python3
"""三源概念扩充门禁：字典、岗位语料、项目抽取、调研抽取、对账报告与调研包一致性。

用法：
  python -X utf8 tools/concept_expansion_check.py --check
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY = ROOT / "data" / "concept_glossary.json"
JD_TERMS = ROOT / "data" / "jd_terms.json"
JD_STATS = ROOT / "evidence" / "jd_term_stats.json"
PJ_JSON = ROOT / "evidence" / "concept_extraction_projects.json"
RS_JSON = ROOT / "evidence" / "concept_extraction_research.json"
GLOSSARY_MD = ROOT / "docs" / "concept-glossary.md"
JOB_MD = ROOT / "docs" / "job-market-terms.md"
RECON_MD = ROOT / "docs" / "concept-reconciliation.md"
SOURCES_MD = ROOT / "docs" / "sources.md"
PACK_DIR = ROOT / "research" / "concept_expansion_1224"
PACK_README = PACK_DIR / "README.md"
PACK_EVIDENCE = PACK_DIR / "evidence.json"
BRANDS = ["Job" + "Compass", "职" + "航", "Spark" + "Trail"]
FORBIDDEN = re.compile("|".join(BRANDS + [b.lower() for b in BRANDS] + [r"[A-Za-z]:[\\/]"]))
FORBIDDEN_KEYS = tuple('"' + w + '_at"' for w in ('generated', 'captured', 'reviewed'))
PROJECT_ALIASES = {"主工程", "场景工程", "共享知识中枢", "技能资产库", "环境运维工程"}
RS_STATUS = {"primary", "secondary", "local-measure", "boundary"}
CONFIDENCE = {"observed", "derived", "inferred"}
AUTHORITY = {"primary", "secondary", "local-measure", "user-provided"}
LAYERS = ["L0", "L1", "L2", "L3", "L4", "L5", "L6", "L7", "L8"]


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    errors = []

    for p in (GLOSSARY, JD_TERMS, JD_STATS, PJ_JSON, RS_JSON, GLOSSARY_MD, JOB_MD, RECON_MD, PACK_README, PACK_EVIDENCE):
        if not p.exists():
            errors.append(f"缺少文件 {p.relative_to(ROOT).as_posix()}")
    if errors:
        print(json.dumps({"ok": False, "errors": errors}, ensure_ascii=False))
        raise SystemExit(1)

    glossary = load(GLOSSARY)
    gl_ids = {e["id"] for e in glossary["entries"]}
    jd_terms = load(JD_TERMS)
    jd_stats = load(JD_STATS)
    pj = load(PJ_JSON)
    rs = load(RS_JSON)
    pack_ev = load(PACK_EVIDENCE)
    source_ids = set(re.findall(r"^\|\s*(S\d{2,3})\s*\|", SOURCES_MD.read_text(encoding="utf-8"), re.M))
    research_dirs = {p.name for p in (ROOT / "research").iterdir() if p.is_dir()}

    # 1. JD
    jd_ids = {t["id"] for t in jd_terms["terms"]}
    if jd_ids != gl_ids:
        errors.append(f"岗位词表与词典 id 集合不一致：+{len(jd_ids - gl_ids)} -{len(gl_ids - jd_ids)}")
    rows = jd_stats.get("terms", [])
    if {r["id"] for r in rows} != gl_ids:
        errors.append("岗位统计与词典 id 集合不一致")
    corpus = jd_stats.get("corpus", {})
    cohorts = corpus.get("cohorts", {})
    if corpus.get("total_docs", 0) < 1000:
        errors.append(f"岗位语料文档数异常：{corpus.get('total_docs')}")
    for key in ("all", "ai", "agent"):
        if cohorts.get(key, {}).get("docs", 0) <= 0:
            errors.append(f"岗位语料队列 {key} 为空")
    ai_docs = cohorts.get("ai", {}).get("docs", 0)
    agent_docs = cohorts.get("agent", {}).get("docs", 0)
    total_docs = corpus.get("total_docs", 0)
    summary = jd_stats.get("summary", {})
    if summary.get("terms_total") != len(rows):
        errors.append("岗位统计 summary.terms_total 与条目数不一致")
    nonzero = sum(1 for r in rows if r.get("ai", 0) > 0)
    if summary.get("terms_with_ai_mentions") != nonzero:
        errors.append("summary.terms_with_ai_mentions 与逐条计数不一致")
    if sum(v.get("terms", 0) for v in summary.get("by_layer", {}).values()) != len(rows):
        errors.append("summary.by_layer 条目数之和与总条目数不一致")
    for r in rows:
        if r.get("all", 0) < r.get("ai", 0) or r.get("ai", 0) < r.get("agent", 0):
            errors.append(f"{r['id']} 队列计数嵌套关系不成立")
            break
    job_md = JOB_MD.read_text(encoding="utf-8")
    for num in (f"{total_docs:,}", f"{ai_docs:,}", f"{agent_docs:,}"):
        if num not in job_md:
            errors.append(f"岗位报告缺少语料数字 {num}")
    top = summary.get("top20_ai", [])
    if top and f"{top[0]['ai']:,}" not in job_md:
        errors.append("岗位报告缺少头名词提及数")
    if str(len(rows)) not in job_md:
        errors.append(f"岗位报告缺少词表规模 {len(rows)}")

    # 2. Projects
    pj_items = pj.get("items", [])
    if not (30 <= len(pj_items) <= 40):
        errors.append(f"项目抽取条数 {len(pj_items)} 不在 30–40")
    if pj.get("schema") != "concept_extraction_projects/v1":
        errors.append("项目抽取 schema 不符")
    seen = set()
    pj_layers = Counter()
    for it in pj_items:
        iid = it.get("id", "?")
        if not re.fullmatch(r"PJ-\d{2}", str(iid)) or iid in seen:
            errors.append(f"项目抽取 id 非法或重复: {iid}")
        seen.add(iid)
        if it.get("project") not in PROJECT_ALIASES:
            errors.append(f"{iid} project 代称非法: {it.get('project')}")
        for k in ("term", "practice_summary", "evidence"):
            if not isinstance(it.get(k), str) or not it[k].strip():
                errors.append(f"{iid} 缺少 {k}")
        gids = it.get("glossary_ids") or []
        if not (1 <= len(gids) <= 3):
            errors.append(f"{iid} glossary_ids 数量 {len(gids)} 不在 1–3")
        for g in gids:
            if g not in gl_ids:
                errors.append(f"{iid} glossary_id 不存在: {g}")
            else:
                pj_layers[g.split("-")[0]] += 1

    # 3. Research
    rs_items = rs.get("items", [])
    if not (40 <= len(rs_items) <= 60):
        errors.append(f"调研抽取条数 {len(rs_items)} 不在 40–60")
    if rs.get("schema") != "concept_extraction_research/v1":
        errors.append("调研抽取 schema 不符")
    seen = set()
    rs_layers = Counter()
    for it in rs_items:
        iid = it.get("id", "?")
        if not re.fullmatch(r"RS-\d{2}", str(iid)) or iid in seen:
            errors.append(f"调研抽取 id 非法或重复: {iid}")
        seen.add(iid)
        if it.get("status") not in RS_STATUS:
            errors.append(f"{iid} status 非法: {it.get('status')}")
        if not isinstance(it.get("claim"), str) or not it["claim"].strip():
            errors.append(f"{iid} 缺少 claim")
        refs = it.get("source_refs") or []
        if not refs and not it.get("research_packs"):
            errors.append(f"{iid} 既无 source_refs 也无 research_packs")
        for s in refs:
            if s not in source_ids:
                errors.append(f"{iid} source_ref 不存在: {s}")
        for pack in it.get("research_packs") or []:
            if pack not in research_dirs:
                errors.append(f"{iid} research_pack 不存在: {pack}")
        gids = it.get("glossary_ids") or []
        if not (1 <= len(gids) <= 3):
            errors.append(f"{iid} glossary_ids 数量 {len(gids)} 不在 1–3")
        for g in gids:
            if g not in gl_ids:
                errors.append(f"{iid} glossary_id 不存在: {g}")
            else:
                rs_layers[g.split("-")[0]] += 1

    # 4. Reconciliation report
    recon = RECON_MD.read_text(encoding="utf-8")
    for iid in sorted(seen):
        if iid not in recon:
            errors.append(f"对账报告缺少条目 {iid}")
    for iid in sorted(x.get("id", "?") for x in pj_items):
        if iid not in recon:
            errors.append(f"对账报告缺少条目 {iid}")
    if f"{len(pj_items)} 条" not in recon:
        errors.append(f"对账报告缺少项目抽取条数 {len(pj_items)} 条")
    if f"{len(rs_items)} 条" not in recon:
        errors.append(f"对账报告缺少调研抽取条数 {len(rs_items)} 条")
    for lid in LAYERS:
        if lid not in recon:
            errors.append(f"对账报告未出现层 {lid}")
    for num in (f"{total_docs:,}", f"{ai_docs:,}"):
        if num not in recon:
            errors.append(f"对账报告缺少岗位语料数字 {num}")
    pj_terms = {g for it in pj_items for g in (it.get("glossary_ids") or [])}
    rs_terms = {g for it in rs_items for g in (it.get("glossary_ids") or [])}
    for label, n in (("项目", len(pj_terms)), ("调研", len(rs_terms))):
        if f"**{n}** 个词典条目" not in recon:
            errors.append(f"对账报告缺少{label}源独立指涉条数 {n}")
    ev_by_id = {it.get("id"): it for it in pack_ev.get("items", [])}
    ev12 = (ev_by_id.get("EV-CX-12") or {}).get("claim", "")
    if f"指涉 {len(rs_terms)} 个词典条目" not in ev12:
        errors.append(f"调研包证据 EV-CX-12 的调研指涉条数与重算值 {len(rs_terms)} 不一致")

    # 5. Pack evidence contract
    ev_items = pack_ev.get("items", [])
    if len(ev_items) < 10:
        errors.append(f"调研包证据条数 {len(ev_items)} < 10")
    ids = set()
    for it in ev_items:
        for k in ("id", "claim", "confidence", "authority", "source", "status"):
            if not it.get(k):
                errors.append(f"调研包证据缺少 {k}: {it.get('id')}")
        if it.get("confidence") not in CONFIDENCE:
            errors.append(f"调研包证据 confidence 越界: {it.get('confidence')}")
        if it.get("authority") not in AUTHORITY:
            errors.append(f"调研包证据 authority 越界: {it.get('authority')}")
        if it.get("id") in ids:
            errors.append(f"调研包证据 id 重复: {it.get('id')}")
        ids.add(it.get("id"))
        for g in it.get("glossary_ids") or []:
            if g not in gl_ids:
                errors.append(f"调研包证据 {it.get('id')} glossary_id 不存在: {g}")

    # 6. Public safety scan
    targets = [GLOSSARY, JD_TERMS, JD_STATS, PJ_JSON, RS_JSON, GLOSSARY_MD, JOB_MD, RECON_MD, PACK_README, PACK_EVIDENCE]
    for p in targets:
        text = p.read_text(encoding="utf-8")
        m = FORBIDDEN.search(text)
        if m:
            errors.append(f"{p.relative_to(ROOT).as_posix()} 含禁用专名或盘符路径: {m.group(0)!r}")
        for fk in FORBIDDEN_KEYS:
            if fk in text:
                errors.append(f"{p.relative_to(ROOT).as_posix()} 含易变时间字段 {fk}")
        REAL_NAME = "池" + "鱼"
        if REAL_NAME in text and (REAL_NAME + "cy") not in text:
            errors.append(f"{p.relative_to(ROOT).as_posix()} 含非署名个人名")

    # 7. Coverage sanity
    pj_cover = len(pj_layers)
    rs_cover = len(rs_layers)
    if pj_cover < 6:
        errors.append(f"项目抽取只覆盖 {pj_cover} 层（<6）")
    if rs_cover < 9:
        errors.append(f"调研抽取只覆盖 {rs_cover} 层（<9）")
    union = pj_layers.keys() | rs_layers.keys()
    if len(union) < 9:
        errors.append(f"两源合并只覆盖 {len(union)} 层（<9）")
    distinct_terms = len({g for it in pj_items for g in it.get("glossary_ids", [])} | {g for it in rs_items for g in it.get("glossary_ids", [])})
    if distinct_terms < 80:
        errors.append(f"两源共指涉 {distinct_terms} 个词典条目（<80）")

    report = {
        "ok": not errors,
        "glossary_entries": len(gl_ids),
        "jd": {"docs": total_docs, "ai": ai_docs, "agent": agent_docs, "terms": len(rows), "terms_with_ai_mentions": nonzero},
        "projects": {"items": len(pj_items), "layers": pj_cover, "by_project": dict(Counter(i.get("project") for i in pj_items))},
        "research": {"items": len(rs_items), "layers": rs_cover, "by_status": dict(Counter(i.get("status") for i in rs_items))},
        "distinct_glossary_ids_referenced": distinct_terms,
        "errors": errors[:40],
        "error_count": len(errors),
    }
    print(json.dumps(report, ensure_ascii=False, indent=2))
    if args.check and errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()