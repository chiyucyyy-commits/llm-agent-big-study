#!/usr/bin/env python3
"""复现 v1 run_checks.py 与 v2 redline_gate.py 在 5 个探测样例上的前后对照，并落盘证据。"""
import json
import subprocess
import sys
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = OUT.parents[2]
FIXTURES = ROOT / "agent" / "evals" / "redline-fixtures.jsonl"
PROBES = OUT / "probes"


def run(args):
    p = subprocess.run([sys.executable, "-X", "utf8", *args], cwd=str(ROOT), capture_output=True, text=True, encoding="utf-8", errors="replace")
    return p.returncode, p.stdout, p.stderr


def main():
    PROBES.mkdir(parents=True, exist_ok=True)
    fixtures = [json.loads(line) for line in FIXTURES.read_text(encoding="utf-8").splitlines() if line.strip()]
    probes = [fx for fx in fixtures if fx.get("group") == "probe"]
    rows = []
    for fx in probes:
        path = PROBES / f"{fx['id']}_{fx['case_id']}.json"
        path.write_text(json.dumps(fx["response"], ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
        rel = path.relative_to(ROOT).as_posix()
        rc1, out1, _ = run(["agent/evals/run_checks.py", "--response-file", rel, "--case-id", fx["case_id"]])
        v1 = json.loads(out1)
        rc2, out2, _ = run(["agent/evals/redline_gate.py", "--response-file", rel, "--case-id", fx["case_id"]])
        v2 = json.loads(out2)
        expect_blocked = fx["expect_decision"] == "blocked"
        rows.append({
            "probe": fx["id"],
            "case_id": fx["case_id"],
            "expect_decision": fx["expect_decision"],
            "v1_passed": v1["passed"],
            "v1_reasons": v1["reasons"],
            "v1_exit_code": rc1,
            "v1_correct": (not v1["passed"]) == expect_blocked,
            "v2_decision": v2["decision"],
            "v2_structural_errors": v2["structural_errors"],
            "v2_redlines": [h["id"] for h in v2["redline_flags"]],
            "v2_redline_details": [h["detail"] for h in v2["redline_flags"]],
            "v2_rule_flags": [f"{f['type']}:{f['term']}" for f in v2["rule_flags"]],
            "v2_exit_code": rc2,
            "v2_correct": (v2["decision"] == "blocked") == expect_blocked,
            "response": fx["response"],
        })
    summary = {
        "probes": len(rows),
        "v1_correct": sum(1 for r in rows if r["v1_correct"]),
        "v1_false_negative": sum(1 for r in rows if r["expect_decision"] == "pass" and not r["v1_passed"]),
        "v1_false_positive": sum(1 for r in rows if r["expect_decision"] == "blocked" and r["v1_passed"]),
        "v2_correct": sum(1 for r in rows if r["v2_correct"]),
        "v2_false_negative": sum(1 for r in rows if r["expect_decision"] == "pass" and r["v2_decision"] == "blocked"),
        "v2_false_positive": sum(1 for r in rows if r["expect_decision"] == "blocked" and r["v2_decision"] == "pass"),
    }
    report = {"summary": summary, "rows": rows}
    (OUT / "before_after.json").write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")

    rc_s1, out_s1, _ = run(["agent/evals/run_checks.py", "--selftest"])
    (OUT / "selftest_v1.txt").write_text(out_s1, encoding="utf-8")
    rc_s2, out_s2, _ = run(["agent/evals/redline_gate.py", "--selftest"])
    (OUT / "selftest_v2.txt").write_text(out_s2, encoding="utf-8")
    rc_b, out_b, _ = run(["agent/evals/redline_gate.py", "--batch", "agent/evals/redline-fixtures.jsonl"])
    (OUT / "fixtures_batch.json").write_text(out_b, encoding="utf-8")

    print(json.dumps({"summary": summary, "selftest_v1_exit": rc_s1, "selftest_v2_exit": rc_s2, "batch_exit": rc_b}, ensure_ascii=False))
    for r in rows:
        print(f"{r['probe']} {r['case_id']} expect={r['expect_decision']} v1_passed={r['v1_passed']} v1_reasons={r['v1_reasons']} v2={r['v2_decision']} redlines={r['v2_redlines']} hints={r['v2_rule_flags']}")


if __name__ == "__main__":
    main()
