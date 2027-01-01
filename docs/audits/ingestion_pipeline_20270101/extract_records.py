#!/usr/bin/env python3
"""从仓库当前状态抽取各结构化数据集的规范化记录（只读真源，写到工作目录）。

产物是「记录数组」JSON，供 ingestion-pipeline-architect 的 profile_source.py 与
dq_checks.py 使用。不修改仓库内任何真源文件，也不写时间戳，重复运行结果一致。

用法：
  python -X utf8 docs/audits/ingestion_pipeline_20270101/extract_records.py --out .ctx/ingestion_audit_20270101/extract
"""
import argparse
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SLOT_RE = re.compile(r"\{\{([a-zA-Z0-9_]+)\}\}")
SELF_REL_PREFIX = "docs/audits/ingestion_pipeline_20270101/"


def load(root, rel):
    return json.loads((root / rel).read_text(encoding="utf-8"))


def ledger_items(root):
    led = load(root, "data/intake_ledger.json")
    rows = []
    for batch in led.get("batches", []):
        bid = batch.get("id", "")
        for it in batch.get("items", []):
            placement = it.get("placement") or []
            rows.append({
                "id": it.get("id", ""),
                "batch": bid,
                "raw": str(it.get("raw", "")),
                "type": it.get("type"),
                "title": it.get("title"),
                "disposition": it.get("disposition"),
                "verify": it.get("verify"),
                "status": it.get("status"),
                "placement_count": len(placement) if isinstance(placement, list) else 0,
                "placement": ", ".join(str(p) for p in placement) if isinstance(placement, list) else "",
                "dedupe_of": it.get("dedupe_of") or "",
                "has_url": str(it.get("raw", "")).lower().startswith(("http://", "https://")),
                "note": it.get("note") or "",
            })
    return rows


def prompt_entries(root):
    data = load(root, "prompt_lab/prompts.json")
    rows = []
    for e in data.get("entries", []):
        eid = e.get("id", "")
        zh = e.get("optimized_text", "") or ""
        en = e.get("optimized_text_en", "") or ""
        rows.append({
            "id": eid,
            "id_prefix": eid.split("-")[0],
            "title": e.get("title", ""),
            "source_type": e.get("source_type"),
            "category": e.get("category"),
            "kind": e.get("kind"),
            "action": e.get("action"),
            "risk": e.get("risk"),
            "task": e.get("task", ""),
            "scope": e.get("scope", ""),
            "tags_count": len(e.get("tags") or []),
            "variables_count": len(e.get("variables") or []),
            "has_en": bool(en.strip()),
            "zh_chars": len(zh),
            "en_chars": len(en),
            "slots_zh": len(set(SLOT_RE.findall(zh))),
            "slots_en": len(set(SLOT_RE.findall(en))),
            "optimized_version": e.get("optimized_version", ""),
        })
    return rows


def glossary_entries(root):
    data = load(root, "data/concept_glossary.json")
    rows = []
    for g in data.get("entries", []):
        jd = g.get("jd") or {}
        rows.append({
            "id": g.get("id", ""),
            "layer": g.get("layer"),
            "group": g.get("group"),
            "station": g.get("station"),
            "zh": g.get("zh"),
            "en": g.get("en"),
            "definition_chars": len(g.get("definition") or ""),
            "elaboration_chars": len(g.get("elaboration") or ""),
            "has_confusable": bool(g.get("confusable")),
            "related_count": len(g.get("related") or []),
            "source_count": len(g.get("source") or []),
            "jd_all": jd.get("all"),
            "jd_ai_share": jd.get("ai_share"),
        })
    return rows


def roadmap_nodes(root):
    data = load(root, "data/roadmap.json")
    rows = []
    for n in data.get("nodes", []):
        rows.append({
            "id": n.get("id", ""),
            "title": n.get("title"),
            "domain": n.get("domain"),
            "status": n.get("status"),
            "purpose_chars": len(n.get("purpose") or ""),
            "trigger_chars": len(n.get("trigger") or ""),
            "inputs_count": len(n.get("inputs") or []),
            "outputs_count": len(n.get("outputs") or []),
            "evidence": n.get("evidence", ""),
            "source": n.get("source", ""),
        })
    return rows


def roadmap_relations(root):
    data = load(root, "data/roadmap.json")
    rows = []
    for r in data.get("relations", []):
        rows.append({
            "id": "%s->%s:%s" % (r.get("from"), r.get("to"), r.get("type")),
            "from": r.get("from"),
            "to": r.get("to"),
            "type": r.get("type"),
            "note_chars": len(r.get("note") or ""),
        })
    return rows


def repro_runs(root):
    data = load(root, "evidence/repro_runs.json")
    rows = []
    for key, v in (data.get("stations") or {}).items():
        rows.append({
            "id": key,
            "status": v.get("status"),
            "exit_code": v.get("exit_code"),
            "selftest_exit_code": v.get("selftest_exit_code"),
            "matches_expected": bool(v.get("matches_expected")),
            "expected_sha256": v.get("expected_sha256"),
            "stdout_path": v.get("stdout_path"),
            "stderr_len": len(v.get("stderr_tail") or ""),
        })
    return rows


def research_evidence(root):
    rows = []
    for path in sorted(root.glob("research/**/evidence.json")):
        pack = path.parent.name
        data = json.loads(path.read_text(encoding="utf-8"))
        for it in data.get("items", []):
            if not isinstance(it, dict) or not it.get("id"):
                continue
            rows.append({
                "id": "%s:%s" % (pack, it.get("id")),
                "pack": pack,
                "claim_chars": len(it.get("claim") or ""),
                "confidence": it.get("confidence"),
                "authority": it.get("authority"),
                "status": it.get("status"),
                "source_chars": len(str(it.get("source") or "")),
                "has_location": bool(it.get("location")),
            })
    return rows


def md_docs(root):
    import sys
    sys.path.insert(0, str(root / "tools"))
    import build_index
    skip = {".git", ".venv", ".ctx", ".github", ".pytest_cache", "__pycache__"}
    embedded = set(build_index.embedded_doc_rels())
    rows = []
    for p in sorted(root.rglob("*.md")):
        rel = p.relative_to(root).as_posix()
        if set(p.relative_to(root).parts) & skip or rel.startswith(SELF_REL_PREFIX):
            continue
        text = p.read_text(encoding="utf-8")
        rows.append({
            "id": rel,
            "embedded": rel in embedded,
            "archive": bool(build_index.is_non_embedded(rel)),
            "chars": len(text),
            "lines": text.count("\n") + 1,
            "h1": bool(re.search(r"^#\s+\S", text, re.M)),
            "h2_count": len(re.findall(r"^##\s+", text, re.M)),
            "fenced_blocks": text.count("```") // 2,
            "has_volatile_marker": "<!-- volatile:start" in text,
        })
    return rows


DATASETS = [
    ("ledger_items", ledger_items, "data/intake_ledger.json"),
    ("prompt_entries", prompt_entries, "prompt_lab/prompts.json"),
    ("glossary_entries", glossary_entries, "data/concept_glossary.json"),
    ("roadmap_nodes", roadmap_nodes, "data/roadmap.json#nodes"),
    ("roadmap_relations", roadmap_relations, "data/roadmap.json#relations"),
    ("repro_runs", repro_runs, "evidence/repro_runs.json"),
    ("research_evidence", research_evidence, "research/**/evidence.json"),
    ("md_docs", md_docs, "**/*.md（登记内嵌或归档的文档语料）"),
]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--out", required=True)
    args = ap.parse_args()
    root = Path(args.root)
    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    manifest = {}
    for name, fn, source in DATASETS:
        rows = fn(root)
        (out / ("%s.json" % name)).write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
        manifest[name] = {"source": source, "rows": len(rows), "file": "%s.json" % name}
    (out / "_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: v["rows"] for k, v in manifest.items()}, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
