#!/usr/bin/env python3
"""材料入库台账校验器。

- 台账：data/intake_ledger.json 记录每一批材料的每一条：原始链接/文本、标题、处置、落点、去重对象、核验状态、归档状态。
- 校验：id 唯一且带批次前缀；字段与枚举合法；URL 去重（含解析后地址）；落点（文件、提示词 id、来源编号）真实存在；批次报告覆盖每个条目 id。
- 用法：
  python -X utf8 tools/intake_check.py --check
  python -X utf8 tools/intake_check.py
"""
import argparse
import hashlib
import json
import re
import tempfile
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "data" / "intake_ledger.json"
LINEAGE_EXEMPT = ROOT / "data" / "intake_lineage_exemptions.json"
LINK_LATEST = ROOT / "evidence" / "link_snapshot_latest.json"
MANIFEST = ROOT / "evidence" / "build_manifest.json"

ITEM_FIELDS = ["id", "raw", "type", "title", "disposition", "placement", "dedupe_of", "verify", "status"]
TYPES = {"repo", "site", "x", "shortlink", "paper", "article", "course", "tool", "text", "image", "request"}
DISPOSITIONS = {"prompt_entry", "note_idea", "source_registration", "resource_list", "duplicate", "lead_only", "process_meta"}
VERIFY = {"verified", "unreachable", "partial", "not_applicable"}
STATUS = {"filed", "deferred", "rejected"}
ALLOWED_COMBOS = {
    ("verified", "filed"),
    ("not_applicable", "filed"),
    ("unreachable", "filed"),
    ("partial", "filed"),
    ("unreachable", "deferred"),
}
URL_PREFIX = ("http://", "https://")


def resolve_dedupe_ref(ref, ids, prompts, source_ids, root):
    s = str(ref or "").strip()
    if not s:
        return True
    first = re.split(r"[\s（(，,]", s, maxsplit=1)[0].strip("。.;；:")
    if first in ids or first in prompts or first in source_ids:
        return True
    if ("/" in first or first.endswith((".md", ".json", ".py", ".html"))) and (Path(root) / first).exists():
        return True
    return False


def combo_errors(iid, verify, status, disposition, errors):
    if (verify, status) not in ALLOWED_COMBOS:
        errors.append(f"{iid} verify/status 组合不允许: {verify}+{status}")
    if verify == "unreachable" and status == "filed" and disposition != "lead_only":
        errors.append(f"{iid} unreachable 仅 lead_only 允许 filed")


def lineage_errors(missing_prompts, exempt_ids, prompts, errors):
    for nid in sorted(exempt_ids):
        if not re.fullmatch(r"NOTE-\d+", nid):
            errors.append(f"血缘豁免仅允许 NOTE-NN: {nid}")
        elif nid not in prompts:
            errors.append(f"血缘豁免指向不存在的提示词: {nid}")
    for p in missing_prompts:
        if p not in exempt_ids:
            errors.append(f"血缘缺口: {p} 未被台账 placement 引用，且不在豁免清单")
    covered = [p for p in missing_prompts if p in exempt_ids]
    return covered


def link_latest_errors(pointer_path, root, errors):
    pointer_path = Path(pointer_path)
    if not pointer_path.exists():
        errors.append("链接快照 latest 指针缺失: evidence/link_snapshot_latest.json")
        return
    try:
        data = json.loads(pointer_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"链接快照 latest 指针非法 JSON: {exc}")
        return
    latest = data.get("latest", "")
    if not latest or not (Path(root) / latest).exists():
        errors.append(f"链接快照 latest 指向不存在文件: {latest}")
    elif data.get("sha256") != hashlib.sha256((Path(root) / latest).read_bytes()).hexdigest():
        errors.append(f"链接快照 latest 哈希不匹配: {latest}")
    for prev in data.get("previous", []):
        if not (Path(root) / prev).exists():
            errors.append(f"链接快照 previous 不存在: {prev}")


def manifest_output_errors(manifest_path, root, rel, errors):
    manifest_path = Path(manifest_path)
    if not manifest_path.exists():
        errors.append("构建清单缺失: evidence/build_manifest.json")
        return
    try:
        data = json.loads(manifest_path.read_text(encoding="utf-8"))
    except Exception as exc:
        errors.append(f"构建清单非法 JSON: {exc}")
        return
    item = (data.get("outputs") or {}).get(rel)
    target = Path(root) / rel
    if not item or not target.exists():
        errors.append(f"{rel} 不在构建清单或文件缺失")
        return
    if item.get("sha256") != hashlib.sha256(target.read_bytes()).hexdigest():
        errors.append(f"{rel} 与构建清单不一致（跑 tools/build_all.py 重建）")


def selftest():
    with tempfile.TemporaryDirectory() as td:
        root = Path(td)
        ids, prompts, sources = {"B1-01"}, {"NOTE-01"}, {"S01"}
        assert resolve_dedupe_ref("B1-01", ids, prompts, sources, root)
        assert resolve_dedupe_ref("NOTE-01（说明）", ids, prompts, sources, root)
        assert not resolve_dedupe_ref("B9-99（不存在）", ids, prompts, sources, root)
        e = []
        combo_errors("X-1", "verified", "deferred", "lead_only", e)
        assert e, "bad combo must fail"
        e = []
        combo_errors("X-2", "unreachable", "filed", "source_registration", e)
        assert e, "unreachable+filed non-lead_only must fail"
        e = []
        lineage_errors(["NOTE-01", "NOTE-02"], {"NOTE-01"}, {"NOTE-01", "NOTE-02"}, e)
        assert any("NOTE-02" in x for x in e), "missing lineage must fail"
        e = []
        lineage_errors(["NOTE-01"], {"NOTE-99"}, prompts, e)
        assert any("不存在" in x for x in e), "stale exemption must fail"
        latest = root / "round.json"
        latest.write_text("{}", encoding="utf-8")
        (root / "latest.json").write_text(json.dumps({"latest": "round.json", "sha256": "bad"}), encoding="utf-8")
        e = []
        link_latest_errors(root / "latest.json", root, e)
        assert e, "bad latest hash must fail"
        (root / "wb.html").write_text("<html>", encoding="utf-8")
        (root / "m.json").write_text(json.dumps({"outputs": {"wb.html": {"sha256": "bad"}}}), encoding="utf-8")
        e = []
        manifest_output_errors(root / "m.json", root, "wb.html", e)
        assert e, "stale manifest output must fail"
    print(json.dumps({"selftest": "ok", "bad_samples_caught": 6}, ensure_ascii=False))


def norm_url(url):
    if not url or not url.lower().startswith(URL_PREFIX):
        return None
    u = urlparse(url.strip())
    host = u.netloc.lower()
    if host.startswith("www."):
        host = host[4:]
    path = u.path.rstrip("/")
    if path.startswith("/"):
        path = path[1:]
    return host + "/" + path


def collect_urls(value):
    out = [value.get("raw"), value.get("resolved_url")]
    out += [u for u in value.get("urls", []) if isinstance(u, str)]
    return [n for n in (norm_url(str(u)) for u in out if u) if n]


def check_placement(token, prompts, source_ids, errors, item_id):
    token = str(token).strip()
    if not token:
        errors.append(f"{item_id} placement 存在空项")
        return
    path_part, _, anchor = token.partition("#")
    if path_part and ("/" in path_part or path_part.endswith((".md", ".json", ".py", ".html"))):
        if not (ROOT / path_part).exists():
            errors.append(f"{item_id} placement 文件不存在: {path_part}")
            return
        if anchor:
            if re.fullmatch(r"NOTE-\d+", anchor) or re.fullmatch(r"[A-Z]+-\d+", anchor):
                if anchor not in prompts:
                    errors.append(f"{item_id} placement 提示词不存在: {anchor}")
            elif re.fullmatch(r"S\d{2,3}", anchor):
                if anchor not in source_ids:
                    errors.append(f"{item_id} placement 来源不存在: {anchor}")
        return
    if re.fullmatch(r"[A-Z]+-\d+", token):
        if token not in prompts:
            errors.append(f"{item_id} placement 提示词不存在: {token}")
        return
    if re.fullmatch(r"S\d{2,3}", token):
        if token not in source_ids:
            errors.append(f"{item_id} placement 来源不存在: {token}")
        return
    errors.append(f"{item_id} placement 无法解析: {token}")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true", help="兼容参数；有错误时始终以退出码 1 结束")
    ap.add_argument("--selftest", action="store_true", help="跑坏样本自检")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return

    errors, warnings = [], []
    if not LEDGER.exists():
        print(json.dumps({"ok": False, "errors": [f"台账不存在: {LEDGER.relative_to(ROOT)}"]}, ensure_ascii=False, indent=2))
        raise SystemExit(1)

    data = json.loads(LEDGER.read_text(encoding="utf-8"))
    prompts_path = ROOT / "prompt_lab" / "prompts.json"
    prompts = set()
    if prompts_path.exists():
        prompts = {e.get("id") for e in json.loads(prompts_path.read_text(encoding="utf-8")).get("entries", [])}
    sources_text = (ROOT / "docs" / "sources.md").read_text(encoding="utf-8") if (ROOT / "docs" / "sources.md").exists() else ""
    source_ids = set(re.findall(r"^\|\s*(S\d{2,3})\s*\|", sources_text, re.M))
    exempt_ids = set()
    if LINEAGE_EXEMPT.exists():
        try:
            exempt_data = json.loads(LINEAGE_EXEMPT.read_text(encoding="utf-8"))
            exempt_ids = set(exempt_data.get("ids", []))
            if not str(exempt_data.get("reason", "")).strip():
                errors.append("血缘豁免清单缺少 reason")
        except Exception as exc:
            errors.append(f"血缘豁免清单非法 JSON: {exc}")
    else:
        errors.append("血缘豁免清单缺失: data/intake_lineage_exemptions.json")

    seen_ids = set()
    dedupe_refs = []
    url_owner = {}
    batches = data.get("batches", [])
    if not isinstance(batches, list) or not batches:
        errors.append("batches 为空")
    total = 0
    by_disp = Counter()
    by_verify = Counter()
    by_type = Counter()
    ref_prompts = set()

    for b in batches:
        bid = b.get("id", "?")
        if not re.fullmatch(r"B\d+", bid):
            errors.append(f"批次 id 非法: {bid}")
        report = b.get("report", "")
        report_path = ROOT / report if report else None
        if not report or not report_path.exists():
            errors.append(f"批次 {bid} report 不存在: {report}")
            report_text = ""
        else:
            report_text = report_path.read_text(encoding="utf-8")
        items = b.get("items", [])
        if not isinstance(items, list) or not items:
            errors.append(f"批次 {bid} items 为空")
            continue
        for it in items:
            total += 1
            iid = it.get("id", "?")
            missing = [k for k in ITEM_FIELDS if k not in it]
            if missing:
                errors.append(f"{iid} 缺少字段: {missing}")
                continue
            if not re.fullmatch(rf"{bid}-\d{{2}}", str(iid)):
                errors.append(f"条目 id 与批次不匹配: {iid} (期望 {bid}-NN)")
            if iid in seen_ids:
                errors.append(f"条目 id 重复: {iid}")
            seen_ids.add(iid)
            if it["type"] not in TYPES:
                errors.append(f"{iid} type 非法: {it['type']}")
            if it["disposition"] not in DISPOSITIONS:
                errors.append(f"{iid} disposition 非法: {it['disposition']}")
            if it["verify"] not in VERIFY:
                errors.append(f"{iid} verify 非法: {it['verify']}")
            if it["status"] not in STATUS:
                errors.append(f"{iid} status 非法: {it['status']}")
            if not isinstance(it["title"], str) or not it["title"].strip():
                errors.append(f"{iid} title 为空（必须补标题）")
            combo_errors(iid, it["verify"], it["status"], it["disposition"], errors)
            dedupe_refs.append((iid, it["dedupe_of"]))
            if not isinstance(it["placement"], list):
                errors.append(f"{iid} placement 必须是数组")
            else:
                for tok in it["placement"]:
                    check_placement(tok, prompts, source_ids, errors, iid)
                    m = re.fullmatch(r"(?:.*#)?([A-Z]+-\d+)", str(tok))
                    if m and m.group(1) in prompts:
                        ref_prompts.add(m.group(1))
            if it["status"] == "filed" and not it["placement"]:
                errors.append(f"{iid} 已归档但 placement 为空")
            if it["disposition"] == "lead_only" and it["verify"] == "verified":
                warnings.append(f"{iid} 标为 lead_only 但 verify=verified，确认是否已归档")
            by_disp[it["disposition"]] += 1
            by_verify[it["verify"]] += 1
            by_type[it["type"]] += 1
            for nu in collect_urls(it):
                if nu in url_owner and url_owner[nu] != iid:
                    other = url_owner[nu]
                    if not (it.get("dedupe_of") or "").strip():
                        errors.append(f"URL 重复: {iid} 与 {other} 同为 {nu}（如属重复登记请在 dedupe_of 写明）")
                else:
                    url_owner[nu] = iid
            if iid not in report_text:
                errors.append(f"{iid} 未出现在批次报告 {report} 中")

    for iid, ref in dedupe_refs:
        if not resolve_dedupe_ref(ref, seen_ids, prompts, source_ids, ROOT):
            errors.append(f"{iid} dedupe_of 目标不存在: {ref}")
    missing_prompts = sorted(p for p in prompts if p.startswith("NOTE-") and p not in ref_prompts)
    exempt_covered = lineage_errors(missing_prompts, exempt_ids, prompts, errors)
    link_latest_errors(LINK_LATEST, ROOT, errors)
    manifest_output_errors(MANIFEST, ROOT, "workbench.html", errors)
    check_info = {
        "ledger_batches": len(batches),
        "ledger_items": total,
        "by_disposition": dict(sorted(by_disp.items(), key=lambda x: -x[1])),
        "by_verify": dict(sorted(by_verify.items())),
        "by_type": dict(sorted(by_type.items())),
        "prompt_entries_referenced": len([p for p in ref_prompts if p in prompts]),
        "note_prompts_not_in_ledger": len(missing_prompts),
        "note_prompts_exempted": len(exempt_covered),
        "note_prompts_unaccounted": len(missing_prompts) - len(exempt_covered),
        "dedupe_refs_checked": len([1 for _, r in dedupe_refs if str(r or "").strip()]),
    }
    out = {"ok": not errors, "info": check_info, "errors": errors, "warnings": warnings}
    print(json.dumps(out, ensure_ascii=False, indent=2))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()