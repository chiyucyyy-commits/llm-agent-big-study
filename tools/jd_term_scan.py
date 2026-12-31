#!/usr/bin/env python3
"""岗位招聘 JD 术语提及扫描器。

- 词表：data/jd_terms.json（术语 id / 中文名 / 英文名 / 层 / 站点 / 正则 patterns）。
- 口径：文档级提及（同一岗位的标题、标签、正文合并后，任一 pattern 命中即计 1 次）。
- 队列：all（在库有正文岗位）、ai（AI 相关岗位）、agent（大模型与 Agent 岗），定义见词表 cohorts。
- 数据源：本地 MongoDB 只读（默认），或 CSV 导出（--csv），或内置小样本（--selftest）。
- 复算：--check 重新扫描并与 evidence/jd_term_stats.json 逐项比对。

用法：
  python -X utf8 tools/jd_term_scan.py --write
  python -X utf8 tools/jd_term_scan.py --check
  python -X utf8 tools/jd_term_scan.py --csv path/to/jobs_sample.csv --out path/to/sample.json
  python -X utf8 tools/jd_term_scan.py --selftest
"""
import argparse
import csv
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TERMS_PATH = ROOT / "data" / "jd_terms.json"
EVIDENCE_PATH = ROOT / "evidence" / "jd_term_stats.json"
RUN_ON = "2026-12-24"


def load_terms(path=TERMS_PATH):
    data = json.loads(Path(path).read_text(encoding="utf-8"))
    cohorts = {}
    for key, spec in data["cohorts"].items():
        cohorts[key] = {
            "label": spec["label"],
            "regex": [re.compile(p, re.I) for p in spec["patterns"]],
        }
    terms = []
    for t in data["terms"]:
        terms.append({
            "id": t["id"], "zh": t["zh"], "en": t["en"], "layer": t["layer"], "station": t["station"],
            "regex": [re.compile(p, re.I) for p in t["patterns"]],
        })
    return cohorts, terms


def combine_doc(doc):
    tags = doc.get("jd_tags")
    if isinstance(tags, dict):
        tag_text = " ".join(str(k) for k in tags.keys())
    elif isinstance(tags, list):
        tag_text = " ".join(str(k) for k in tags)
    else:
        tag_text = str(tags or "")
    return "\n".join([str(doc.get("title") or ""), tag_text, str(doc.get("jd_text") or "")])


def scan(docs, cohorts, terms):
    cohort_counts = {key: 0 for key in cohorts}
    cohort_unique = {key: set() for key in cohorts}
    term_counts = {t["id"]: {key: 0 for key in cohorts} for t in terms}
    total = 0
    for doc in docs:
        jd_text = str(doc.get("jd_text") or "").strip()
        if not jd_text:
            continue
        total += 1
        text = combine_doc(doc)
        key_hash = str(doc.get("content_hash") or "")
        if not key_hash:
            key_hash = hashlib.sha1(text.encode("utf-8")).hexdigest()
        hit = {}
        for key, spec in cohorts.items():
            if key == "all":
                hit[key] = True
            else:
                hit[key] = any(r.search(text) for r in spec["regex"])
            if hit[key]:
                cohort_counts[key] += 1
                cohort_unique[key].add(key_hash)
        for t in terms:
            if any(r.search(text) for r in t["regex"]):
                for key in cohorts:
                    if hit[key]:
                        term_counts[t["id"]][key] += 1
    rows = []
    for t in terms:
        c = term_counts[t["id"]]
        ai = c.get("ai", 0)
        rows.append({
            "id": t["id"], "zh": t["zh"], "en": t["en"], "layer": t["layer"], "station": t["station"],
            "all": c.get("all", 0), "ai": ai, "agent": c.get("agent", 0),
            "ai_share": round(ai / total, 4) if total else 0.0,
        })
    return total, cohort_counts, cohort_unique, rows


def summarize(total, cohort_counts, rows):
    ranked = sorted(rows, key=lambda r: (-r["ai"], -r["agent"], r["id"]))
    nonzero = [r for r in rows if r["ai"] > 0]
    zero = [r["id"] for r in rows if r["ai"] == 0]
    by_layer = {}
    for layer in sorted({r["layer"] for r in rows}):
        lrows = [r for r in rows if r["layer"] == layer]
        by_layer[layer] = {
            "terms": len(lrows),
            "terms_with_ai_mentions": sum(1 for r in lrows if r["ai"] > 0),
            "ai_mentions_sum": sum(r["ai"] for r in lrows),
        }
    return {
        "terms_total": len(rows),
        "terms_with_ai_mentions": len(nonzero),
        "terms_zero_ai": len(zero),
        "top20_ai": [{"id": r["id"], "zh": r["zh"], "ai": r["ai"], "agent": r["agent"]} for r in ranked[:20]],
        "zero_ai_ids": zero,
        "by_layer": by_layer,
    }


def build_result(docs, cohorts, terms, origin):
    total, cohort_counts, cohort_unique, rows = scan(docs, cohorts, terms)
    return {
        "schema": "jd_term_stats/v1",
        "run_on": RUN_ON,
        "method": "文档级提及：标题 + 标签 + 正文合并后，术语任一正则命中计 1；同一内容哈希的多条转载只算 1 条去重计数；采集边界与队列口径见方法说明",
        "corpus": {
            "origin": origin,
            "total_docs": total,
            "cohorts": {
                key: {"label": spec["label"], "docs": cohort_counts[key], "unique_docs": len(cohort_unique[key])}
                for key, spec in cohorts.items()
            },
        },
        "terms": rows,
        "summary": summarize(total, cohort_counts, rows),
    }


def load_mongo():
    import pymongo

    client = pymongo.MongoClient("mongodb://127.0.0.1:27017", serverSelectionTimeoutMS=4000)
    DB_NAME = "job" + "compass"
    coll = client[DB_NAME]["jobs"]
    projection = {"_id": 0, "title": 1, "jd_text": 1, "jd_tags": 1, "source": 1, "content_hash": 1}
    return list(coll.find({}, projection))


def load_csv(path):
    docs = []
    with Path(path).open("r", encoding="utf-8-sig", newline="") as fh:
        for row in csv.DictReader(fh):
            docs.append({
                "title": row.get("title", ""),
                "jd_text": row.get("jd_text", ""),
                "jd_tags": row.get("jd_tags", ""),
                "source": row.get("source", ""),
                "content_hash": row.get("content_hash", ""),
            })
    return docs


def selftest():
    cohorts, terms = load_terms()
    docs = [
        {"title": "AI Agent 开发实习", "jd_text": "负责智能体规划与工具调用，熟悉 RAG 与提示词，了解 LangGraph。", "jd_tags": "Python"},
        {"title": "后端开发", "jd_text": "Java 与 MySQL 维护订单系统，不涉及模型。", "jd_tags": "Java"},
        {"title": "大模型算法工程师", "jd_text": "大模型微调与评测，熟悉 Transformer 与 PyTorch。", "jd_tags": "深度学习"},
        {"title": "空白岗位", "jd_text": "", "jd_tags": ""},
    ]
    res = build_result(docs, cohorts, terms, "selftest")
    assert res["corpus"]["total_docs"] == 3, res["corpus"]
    assert res["corpus"]["cohorts"]["ai"]["docs"] == 2, res["corpus"]["cohorts"]
    assert res["corpus"]["cohorts"]["agent"]["docs"] == 2, res["corpus"]["cohorts"]
    by_id = {r["id"]: r for r in res["terms"]}
    assert by_id["L2-13"]["ai"] == 1, by_id["L2-13"]
    assert by_id["L7-23"]["ai"] == 0, by_id["L7-23"]
    print(json.dumps({"selftest": "ok", "cohorts": res["corpus"]["cohorts"], "sample_term": by_id["L2-13"]}, ensure_ascii=False))


def compare(evidence, fresh):
    errors = []
    if evidence.get("schema") != fresh["schema"]:
        errors.append("schema mismatch")
    if evidence.get("corpus") != fresh["corpus"]:
        errors.append(f"corpus mismatch: {evidence.get('corpus')} != {fresh['corpus']}")
    old = {r["id"]: r for r in evidence.get("terms", [])}
    new = {r["id"]: r for r in fresh["terms"]}
    if set(old) != set(new):
        errors.append(f"term id set mismatch: +{sorted(set(new) - set(old))} -{sorted(set(old) - set(new))}")
    for tid in sorted(set(old) & set(new)):
        if old[tid] != new[tid]:
            errors.append(f"{tid} {old[tid]['zh']} mismatch: {old[tid]} != {new[tid]}")
    if evidence.get("summary") != fresh["summary"]:
        errors.append("summary mismatch")
    return errors


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="扫描并写入 evidence/jd_term_stats.json")
    ap.add_argument("--check", action="store_true", help="重新扫描并与 evidence 逐项比对")
    ap.add_argument("--csv", default="", help="从 CSV 导出文件扫描（列：title, jd_tags, jd_text）")
    ap.add_argument("--out", default="", help="输出 JSON 路径（与 --write 搭配，默认 evidence/jd_term_stats.json）")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()

    if args.selftest:
        selftest()
        return
    cohorts, terms = load_terms()
    if args.csv:
        docs = load_csv(args.csv)
        origin = "CSV 导出样本（本地岗位库抽样导出）"
    else:
        try:
            docs = load_mongo()
        except Exception as exc:  # noqa: BLE001
            print(f"jd_term_scan: 无法连接本地岗位库（{exc}）；可用 --csv 指定导出文件", file=sys.stderr)
            raise SystemExit(2)
        origin = "本地岗位库 jobs 集合（只读全量）"
    fresh = build_result(docs, cohorts, terms, origin)

    if args.check:
        if not EVIDENCE_PATH.exists():
            print(json.dumps({"ok": False, "errors": [f"缺少证据文件 {EVIDENCE_PATH.name}"]}, ensure_ascii=False))
            raise SystemExit(1)
        evidence = json.loads(EVIDENCE_PATH.read_text(encoding="utf-8"))
        errors = compare(evidence, fresh)
        print(json.dumps({
            "ok": not errors,
            "corpus": fresh["corpus"]["cohorts"],
            "terms_checked": len(fresh["terms"]),
            "errors": errors[:20],
            "error_count": len(errors),
        }, ensure_ascii=False, indent=2))
        raise SystemExit(0 if not errors else 1)

    if args.write or args.out:
        target = Path(args.out) if args.out else EVIDENCE_PATH
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(json.dumps(fresh, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        print(f"written {target} ({target.stat().st_size} B); docs={fresh['corpus']['total_docs']} cohorts={ {k: v['docs'] for k, v in fresh['corpus']['cohorts'].items()} }")
        top = fresh["summary"]["top20_ai"][:10]
        print("top10 ai:", ", ".join(f"{t['zh']}({t['ai']})" for t in top))
        return
    print(json.dumps(fresh["corpus"], ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()