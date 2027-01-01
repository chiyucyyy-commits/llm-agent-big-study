#!/usr/bin/env python3
"""阅读器 smoke：不依赖浏览器，校验 index.html 的 DOM 指纹、常量计数与功能钩子。

用法：
  python -X utf8 tools/smoke_reader.py
  python -X utf8 tools/smoke_reader.py --json
  python -X utf8 tools/smoke_reader.py --update-baseline
  python -X utf8 tools/smoke_reader.py --selftest
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
BASELINE = ROOT / "evidence" / "smoke_reader_baseline.json"

REQUIRED_IDS = (
    "stationGrid", "docIndex", "plGrid", "graph", "pageToc", "menuBtn",
    "topSearch", "palette", "paletteInput", "reader", "rdSearch", "rdBack",
    "plSearch", "plClear", "plSource",
)
REQUIRED_HOOKS = (
    "data-skin", "data-pllang", "rd-hit", "prefers-reduced-motion", "matchMedia",
    "aria-current", "localStorage",
)


def extract(html, name, pattern):
    m = re.search(pattern, html, re.S)
    if not m:
        return None
    try:
        return json.loads(m.group(1))
    except Exception:
        return None


def fingerprint(docs, nodes, stations, prompts):
    canon = {
        "docs": sorted(docs.keys()),
        "nodes": sorted(n.get("id") for n in nodes),
        "stations": sorted(str(s.get("num")) for s in stations),
        "prompts": sorted(p.get("id") for p in prompts),
        "html_sha256": hashlib.sha256(INDEX.read_bytes()).hexdigest()[:16],
    }
    blob = json.dumps(canon, ensure_ascii=False, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(blob.encode("utf-8")).hexdigest()[:16], canon


def evaluate_html(html, check_baseline=True):
    fails = []
    details = {}
    docs = extract(html, "DOCS", r"const DOCS = (\{.*?\});\n")
    nodes = extract(html, "NODES", r"const NODES = (\[.*?\]);\n")
    stations = extract(html, "STATIONS", r"const STATIONS = (\[.*?\]);\n")
    prompts = extract(html, "PROMPTS", r"const PROMPTS = (\[.*?\]);\n")
    if not (isinstance(docs, dict) and isinstance(nodes, list) and isinstance(stations, list) and isinstance(prompts, list)):
        return ["constants_parse: DOCS/NODES/STATIONS/PROMPTS 缺失或不是合法 JSON"], details
    details["counts"] = {"docs": len(docs), "nodes": len(nodes), "stations": len(stations), "prompts": len(prompts)}
    if len(docs) < 80:
        fails.append(f"docs_count_too_small: {len(docs)}")
    if len(stations) != 10:
        fails.append(f"stations_count: {len(stations)}")
    if len(nodes) < 21:
        fails.append(f"nodes_count_too_small: {len(nodes)}")
    if len(prompts) < 60:
        fails.append(f"prompts_count: {len(prompts)}")
    missing_ids = [i for i in REQUIRED_IDS if f'id="{i}"' not in html]
    if missing_ids:
        fails.append("missing_dom_ids: " + ",".join(missing_ids))
    missing_hooks = [h for h in REQUIRED_HOOKS if h not in html]
    if missing_hooks:
        fails.append("missing_feature_hooks: " + ",".join(missing_hooks))
    fp, canon = fingerprint(docs, nodes, stations, prompts)
    details["fingerprint"] = fp
    details["canon_sha"] = canon["html_sha256"]
    baseline = None
    if check_baseline and BASELINE.exists():
        try:
            baseline = json.loads(BASELINE.read_text(encoding="utf-8"))
        except Exception:
            fails.append("baseline_unreadable")
    if baseline and baseline.get("fingerprint") != fp:
        fails.append(f"fingerprint_drift: baseline={baseline.get('fingerprint')} current={fp}")
    details["baseline_match"] = bool(baseline and baseline.get("fingerprint") == fp)
    return fails, details


def update_baseline(details):
    BASELINE.parent.mkdir(parents=True, exist_ok=True)
    BASELINE.write_text(json.dumps({
        "schema": "smoke_reader_baseline/v1",
        "fingerprint": details["fingerprint"],
        "counts": details["counts"],
        "canon_sha": details["canon_sha"],
    }, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")


def selftest():
    html = INDEX.read_text(encoding="utf-8")
    fails, details = evaluate_html(html)
    if fails:
        print(json.dumps({"selftest": "failed", "reason": "baseline_good_sample_failed", "fails": fails}, ensure_ascii=False))
        return 1
    bad = html.replace('id="palette"', 'id="palette-removed"', 1)
    bad_fails, _ = evaluate_html(bad)
    if not any("missing_dom_ids" in f and "palette" in f for f in bad_fails):
        print(json.dumps({"selftest": "failed", "reason": "bad_sample_not_blocked", "fails": bad_fails}, ensure_ascii=False))
        return 1
    print(json.dumps({"selftest": "ok", "good_sample": "pass", "bad_sample": bad_fails}, ensure_ascii=False))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true")
    ap.add_argument("--update-baseline", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        return selftest()
    html = INDEX.read_text(encoding="utf-8")
    if args.update_baseline:
        fails, details = evaluate_html(html, check_baseline=False)
        if fails:
            print(json.dumps({"ok": False, "fails": fails}, ensure_ascii=False))
            return 1
        update_baseline(details)
        print(json.dumps({"ok": True, "baseline_updated": True, **details}, ensure_ascii=False))
        return 0
    fails, details = evaluate_html(html)
    out = {"ok": not fails, "fails": fails, **details}
    print(json.dumps(out, ensure_ascii=False, indent=2) if args.json else ("smoke_reader ok " + json.dumps(details, ensure_ascii=False) if not fails else "smoke_reader FAILED " + json.dumps(fails, ensure_ascii=False)))
    return 0 if not fails else 1


if __name__ == "__main__":
    sys.exit(main())
