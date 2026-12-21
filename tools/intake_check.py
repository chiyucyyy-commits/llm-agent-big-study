#!/usr/bin/env python3
"""材料入库台账校验器。

- 台账：data/intake_ledger.json 记录每一批材料的每一条：原始链接/文本、标题、处置、落点、去重对象、核验状态、归档状态。
- 校验：id 唯一且带批次前缀；字段与枚举合法；URL 去重（含解析后地址）；落点（文件、提示词 id、来源编号）真实存在；批次报告覆盖每个条目 id。
- 用法：
  python -X utf8 tools/intake_check.py --check
  python -X utf8 tools/intake_check.py --report
"""
import argparse
import json
import re
from collections import Counter
from pathlib import Path
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
LEDGER = ROOT / "data" / "intake_ledger.json"

ITEM_FIELDS = ["id", "raw", "type", "title", "disposition", "placement", "dedupe_of", "verify", "status"]
TYPES = {"repo", "site", "x", "shortlink", "paper", "article", "course", "tool", "text", "image", "request"}
DISPOSITIONS = {"prompt_entry", "note_idea", "source_registration", "resource_list", "duplicate", "lead_only", "process_meta"}
VERIFY = {"verified", "unreachable", "partial", "not_applicable"}
STATUS = {"filed", "deferred", "rejected"}
URL_PREFIX = ("http://", "https://")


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
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--report", action="store_true")
    args = ap.parse_args()

    errors, warnings = [], []
    if not LEDGER.exists():
        print(json.dumps({"ok": False, "errors": [f"台账不存在: {LEDGER.relative_to(ROOT)}"]}, ensure_ascii=False, indent=2))
        raise SystemExit(1)

    data = json.loads(LEDGER.read_text(encoding="utf-8"))
    prompts_path = ROOT / "prompt_lab" / "prompts.json"
    prompts = set()
    if prompts_path.exists():
        prompts = {e.get("id") for e in json.loads(prompts_path.read_text(encoding="utf-8")).get("entries", [])}
    sources_text = (ROOT / "sources.md").read_text(encoding="utf-8") if (ROOT / "sources.md").exists() else ""
    source_ids = set(re.findall(r"^\|\s*(S\d{2,3})\s*\|", sources_text, re.M))

    seen_ids = set()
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

    missing_prompts = sorted(p for p in prompts if p.startswith("NOTE-") and p not in ref_prompts)
    check_info = {
        "ledger_batches": len(batches),
        "ledger_items": total,
        "by_disposition": dict(sorted(by_disp.items(), key=lambda x: -x[1])),
        "by_verify": dict(sorted(by_verify.items())),
        "by_type": dict(sorted(by_type.items())),
        "prompt_entries_referenced": len([p for p in ref_prompts if p in prompts]),
        "note_prompts_not_in_ledger": len(missing_prompts),
    }
    out = {"ok": not errors, "info": check_info, "errors": errors, "warnings": warnings}
    if args.report or not args.check:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(out, ensure_ascii=False, indent=2))
    if args.check and errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()