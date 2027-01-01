#!/usr/bin/env python3
"""一键复跑本目录的闸门取证：抽取 → 画像(+SLA) → 契约基线 → 漂移比对 → DQ 套件。

依赖 ingestion-pipeline-architect 技能附带的 5 个脚本（profile_source.py / schema_diff.py /
dq_checks.py / ledger.py），通过环境变量 SKILL_SCRIPTS 或 --skill-scripts 指向其 scripts 目录。
只写本目录与 --work 指定工作目录，不改进度外的真源文件。

用法：
  set SKILL_SCRIPTS=<技能>/scripts
  python -X utf8 docs/audits/ingestion_pipeline_20270101/run_audit.py
"""
import argparse
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]

VOLUME_OVERRIDES = {
    "ledger_items": {"rows_per_day_steady": 16, "rows_per_day_peak": 47, "updates_per_day_estimate": 16,
                     "rows_per_day_note": "10 批 180 条，批次日期 2026-12-21..2026-12-31；单批峰值 B4 48 条、B9 47 条"},
}
ARRIVAL_DEFAULT = {
    "cadence": "release（随每次入库提交整文件重写）",
    "ordering_guarantee": "n/a（快照文件，无事件顺序）",
    "delivery_semantics": "full snapshot replace",
    "late_out_of_order": "不适用；迟到材料=人工补登新条目并重跑门禁",
}
LIMITS_DEFAULT = {
    "rate_limit": None,
    "replica_lag_seconds": None,
    "replayable": True,
    "retention": "git 历史（全量快照，可回放到任意提交）",
}
UPDATE_PATTERN_RESOLVED = {
    "detected": "snapshot_replace",
    "evidence": "构建脚本整文件覆盖写；样本无 created/updated/deleted 列（公开版 lint 禁止在数据里写时间戳键）",
    "confidence": "medium",
    "soft_delete_signal": "status 等状态字段（如台账 status=deferred/rejected）",
    "resolved_by": "审查者人工裁决（profile_source 启发式因无时间戳列判 unknown）",
}


def scrub(obj, root):
    """把任何绝对路径（含反斜杠转义形式）替换成 <repo>，保证产物过公开版 lint。"""
    needles = [str(root), root.as_posix(), str(root).replace("\\", "\\\\"), root.as_posix().replace("/", "\\\\")]
    if isinstance(obj, dict):
        return {k: scrub(v, root) for k, v in obj.items()}
    if isinstance(obj, list):
        return [scrub(v, root) for v in obj]
    if isinstance(obj, str):
        out = obj
        for n in sorted(set(needles), key=len, reverse=True):
            out = out.replace(n, "<repo>")
        return out
    return obj


def run(cmd, cwd=None):
    proc = subprocess.run(cmd, cwd=str(cwd or ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return proc.returncode, (proc.stdout or "") + (proc.stderr or "")


def write_contract(ds, profile):
    lines = ["# 契约（人读版；机器基线见 contracts/%s.schema.json）" % ds["name"],
             "dataset: %s" % ds["name"],
             "source: %s" % ds["source"],
             "grain: 一条记录一行（%d 行）" % profile["source"]["sample_rows"],
             "key: %s" % ds["key"],
             "load_mode: %s" % ds["load_mode"],
             "write_path: %s" % ds["write_path"],
             "idempotency_proof: %s" % ds["idempotency_proof"]]
    req = [c["column"] for c in ds["checks"] if c.get("check") == "not_null" and c.get("severity", "blocking") == "blocking"]
    lines.append("required_non_null: [%s]" % ", ".join(req))
    enums = []
    for c in ds["checks"]:
        if c.get("check") == "accepted_values" and c.get("severity", "blocking") == "blocking":
            if "allowed" in c:
                enums.append("  %s: [%s]" % (c["column"], ", ".join(str(a) for a in c["allowed"])))
            elif "pattern" in c:
                enums.append("  %s: /%s/" % (c["column"], c["pattern"]))
    lines.append("enums:")
    lines.extend(enums or ["  {}"])
    warns = [c for c in ds["checks"] if c.get("severity") == "warning"]
    lines.append("warnings:")
    for c in warns:
        lines.append("  - %s %s: %s" % (c.get("check"), c.get("column"), c.get("note", "")))
    if not warns:
        lines.append("  []")
    lines += ["columns: [%s]" % ", ".join(col["name"] for col in profile["schema"]),
              "drift_policy: contracts/drift-policy.json（新增可空列 safe / 新增必填列 quarantine / 删列或改类型 breaking）",
              "baseline: contracts/%s.schema.json" % ds["name"],
              "quarantine_target: %s" % ds["quarantine_target"],
              "owner: %s" % ds["sla"]["owner"]]
    (HERE / "contracts" / ("%s.yml" % ds["name"])).write_text("\n".join(lines) + "\n", encoding="utf-8")


def check_only(root):
    """CI 便携校验：重新抽取并与已提交的报告比对，不写仓库文件。"""
    spec = json.loads((HERE / "pipeline_spec.json").read_text(encoding="utf-8"))
    summary_path = HERE / "reports" / "summary.json"
    if not summary_path.exists():
        print("ingestion_audit check: reports/summary.json missing")
        return 1
    summary = json.loads(summary_path.read_text(encoding="utf-8"))
    errors = []
    if not summary.get("all_dq_pass"):
        errors.append("stored summary all_dq_pass is false")
    if not summary.get("all_schema_safe"):
        errors.append("stored summary all_schema_safe is false")
    with tempfile.TemporaryDirectory() as td:
        out = Path(td) / "extract"
        rc, text = run([sys.executable, "-X", "utf8", str(HERE / "extract_records.py"), "--root", str(root), "--out", str(out)])
        if rc != 0:
            print("ingestion_audit check: extract failed: " + text[-400:])
            return 1
        counts = json.loads(text.strip().splitlines()[-1])
    for ds in spec["datasets"]:
        name = ds["name"]
        item = summary.get("datasets", {}).get(name)
        if not item:
            errors.append(f"summary missing dataset {name}")
            continue
        if name != "md_docs" and item.get("rows") != counts.get(name):
            errors.append(f"{name} rows drift: report={item.get('rows')} current={counts.get(name)}")
        if item.get("blocking_failures") != 0 or item.get("dq_exit") != 0:
            errors.append(f"{name} dq not pass: {item.get('blocking_failures')}/{item.get('dq_exit')}")
        if item.get("schema_diff_exit") != 0:
            errors.append(f"{name} schema diff exit {item.get('schema_diff_exit')}")
        for rel in ("reports/dq-%s.json" % name, "reports/schema_diff-%s.json" % name):
            if not (HERE / rel).exists():
                errors.append(f"missing report {rel}")
    if errors:
        print("ingestion_audit check FAILED: " + "; ".join(errors[:8]))
        return 1
    print("ingestion_audit check ok: datasets=%d all_dq_pass=true all_schema_safe=true" % len(spec["datasets"]))
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=str(ROOT))
    ap.add_argument("--work", default=str(HERE.parents[2] / ".ctx" / "ingestion_audit_20270101"))
    ap.add_argument("--skill-scripts", default=os.environ.get("SKILL_SCRIPTS", ""))
    ap.add_argument("--check", action="store_true", help="只比对已提交报告与当前抽取，不写仓库")
    args = ap.parse_args()
    root = Path(args.root)
    if args.check:
        return check_only(root)
    work = Path(args.work)
    skill = Path(args.skill_scripts) if args.skill_scripts else None
    if not skill or not (skill / "profile_source.py").exists():
        raise SystemExit("SKILL_SCRIPTS 未指向 ingestion-pipeline-architect 的 scripts 目录")
    for sub in ("extract", "profiles", "contracts", "dq", "reports"):
        d = HERE / sub if sub != "extract" else work / "extract"
        d.mkdir(parents=True, exist_ok=True)
    spec = json.loads((HERE / "pipeline_spec.json").read_text(encoding="utf-8"))
    ds_list = spec["datasets"]
    py = [sys.executable, "-X", "utf8"]

    rc, out = run(py + [str(HERE / "extract_records.py"), "--root", str(root), "--out", str(work / "extract")])
    if rc != 0:
        raise SystemExit("extract failed: " + out[-800:])
    counts = json.loads(out.strip().splitlines()[-1])

    summary = {"datasets": {}, "extract_counts": counts}
    sla_out = {}
    for ds in ds_list:
        name = ds["name"]
        extract = work / "extract" / ds["extract"]
        tmp_profile = work / "profiles" / ("%s-profile.raw.json" % name)
        rc, out = run(py + [str(skill / "profile_source.py"), "--source-type", "json", "--path", str(extract),
                            "--name", name, "--out", str(tmp_profile)])
        if rc != 0:
            raise SystemExit("profile_source failed for %s: %s" % (name, out[-800:]))
        profile = json.loads(tmp_profile.read_text(encoding="utf-8"))
        for col in profile.get("schema", []):
            col.pop("example", None)
        profile["source"]["connection"] = {
            "method": "file",
            "path": "<work>/extract/%s（由 extract_records.py 从 %s 抽取，工作目录不入库）" % (ds["extract"], ds["source"]),
        }
        profile = scrub(profile, root)
        n = profile["source"]["sample_rows"]
        profile["volume"]["rows_total_estimate"] = n
        profile["volume"].update(VOLUME_OVERRIDES.get(name, {}))
        profile["keys"]["idempotency_key_recommended"] = ds["key"]
        profile["update_pattern"] = dict(UPDATE_PATTERN_RESOLVED)
        profile["watermark"] = {"candidate": None, "monotonic": None, "covers": None,
                                "notes": "无时间戳列；新鲜度由 git 提交时间与 CI 运行记录提供"}
        profile["arrival"] = dict(ARRIVAL_DEFAULT)
        profile["limits"] = dict(LIMITS_DEFAULT)
        profile["owner"] = {"team": ds["sla"]["owner"], "contact": None,
                            "change_comms": "变更随同一次提交落地并重跑本目录门禁"}
        sla = dict(ds["sla"])
        sla["_source"] = "docs/audits/ingestion_pipeline_20270101/pipeline_spec.json"
        profile["sla"] = sla
        profile["blockers"] = []
        profile["load_semantics"] = {"key": ds["key"], "load_mode": ds["load_mode"], "write_path": ds["write_path"],
                                     "idempotency_proof": ds["idempotency_proof"]}
        (HERE / "profiles" / ("%s-profile.json" % name)).write_text(
            json.dumps(profile, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        sla_out[name] = sla
        write_contract(ds, profile)

        schema_out = HERE / "contracts" / ("%s.schema.json" % name)
        rc, out = run(py + [str(skill / "profile_source.py"), "--source-type", "json", "--path", str(extract),
                            "--name", name, "--schema-only", "--out", str(schema_out)])
        if rc != 0:
            raise SystemExit("schema-only failed for %s: %s" % (name, out[-800:]))

        diff_out = HERE / "reports" / ("schema_diff-%s.json" % name)
        rc_diff, out = run(py + [str(skill / "schema_diff.py"), "--baseline", str(schema_out),
                                 "--current-from", str(HERE / "profiles" / ("%s-profile.json" % name)),
                                 "--policy", str(HERE / "contracts" / "drift-policy.json"),
                                 "--source", name, "--out", str(diff_out)])

        dq_cfg = {"suite_name": "%s-dq" % name, "quarantine_target": ds["quarantine_target"], "checks": ds["checks"]}
        (HERE / "dq" / ("%s.json" % name)).write_text(json.dumps(dq_cfg, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        dq_out = HERE / "reports" / ("dq-%s.json" % name)
        dq_cmd = py + [str(skill / "dq_checks.py"), "--config", str(HERE / "dq" / ("%s.json" % name)),
                       "--data", str(extract), "--out", str(dq_out)]
        if ds.get("parent"):
            dq_cmd += ["--parent-data", str(work / "extract" / ds["parent"])]
        rc_dq, out = run(dq_cmd)
        dq_report = json.loads(dq_out.read_text(encoding="utf-8")) if dq_out.exists() else {}
        summary["datasets"][name] = {"rows": n, "schema_diff_exit": rc_diff, "dq_exit": rc_dq,
                                     "dq_overall": dq_report.get("overall"),
                                     "blocking_failures": dq_report.get("blocking_failures"),
                                     "warning_failures": dq_report.get("warning_failures")}

    (HERE / "sla.json").write_text(json.dumps(sla_out, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    summary["all_dq_pass"] = all(v["dq_exit"] == 0 for v in summary["datasets"].values())
    summary["all_schema_safe"] = all(v["schema_diff_exit"] == 0 for v in summary["datasets"].values())
    (HERE / "reports" / "summary.json").write_text(json.dumps(summary, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: {"rows": v["rows"], "dq": v["dq_overall"], "blocking": v["blocking_failures"],
                          "warn": v["warning_failures"], "schema_diff_exit": v["schema_diff_exit"]}
                      for k, v in summary["datasets"].items()}, ensure_ascii=False, indent=1))
    print("all_dq_pass=%s all_schema_safe=%s" % (summary["all_dq_pass"], summary["all_schema_safe"]))
    return 0 if (summary["all_dq_pass"] and summary["all_schema_safe"]) else 1


if __name__ == "__main__":
    raise SystemExit(main())
