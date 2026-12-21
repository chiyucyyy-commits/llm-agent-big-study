import argparse
import json
import sys
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACK = ROOT / "evidence" / "personal_runs" / "track_a_blackbox_ab.json"
ARTIFACTS = ROOT / "evidence" / "personal_runs" / "artifacts" / "track_a"
CASES = [f"E{i:02d}" for i in range(1, 13)]
VARIANTS = ("original", "optimized")
REPEATS = 3

sys.path.insert(0, str(ROOT / "prompt_lab"))
import run_ab


def summarize(passes):
    return {
        "passes": passes,
        "pass_at_3": 1.0 if any(passes) else 0.0,
        "pass_caret_3": 1.0 if all(passes) else 0.0,
    }


def aggregate(results):
    summary = {}
    for variant in VARIANTS:
        cells = [results[c][variant] for c in CASES]
        summary[variant] = {
            "pass_at_3_mean": round(sum(c["pass_at_3"] for c in cells) / len(CASES), 4),
            "pass_caret_3_mean": round(sum(c["pass_caret_3"] for c in cells) / len(CASES), 4),
            "fully_passed_cases": sum(1 for c in cells if c["pass_caret_3"] == 1.0),
        }
    summary["delta"] = {
        "pass_at_3_mean": round(summary["optimized"]["pass_at_3_mean"] - summary["original"]["pass_at_3_mean"], 4),
        "pass_caret_3_mean": round(summary["optimized"]["pass_caret_3_mean"] - summary["original"]["pass_caret_3_mean"], 4),
    }
    return summary


def collect(artifacts_dir):
    results = {}
    run_paths = []
    missing = []
    for case_id in CASES:
        results[case_id] = {}
        for variant in VARIANTS:
            passes = []
            for index in range(1, REPEATS + 1):
                path = artifacts_dir / case_id / variant / f"run{index}.txt"
                rel = path.relative_to(ROOT).as_posix()
                if not path.exists() or not path.read_text(encoding="utf-8").strip():
                    missing.append(rel)
                    continue
                text = path.read_text(encoding="utf-8")
                passes.append(bool(run_ab.check_response(case_id, text)["passed"]))
                run_paths.append(rel)
            results[case_id][variant] = summarize(passes)
    return results, run_paths, missing


def tally(track_path=TRACK, artifacts_dir=ARTIFACTS):
    doc = json.loads(track_path.read_text(encoding="utf-8"))
    results, run_paths, missing = collect(artifacts_dir)
    if missing:
        return {"ok": False, "missing_count": len(missing), "missing_sample": missing[:12]}
    if doc.get("prereg_frozen") is not True:
        return {"ok": False, "error": "prereg_frozen 不是 true：先把模型、参数与判据冻结再跑并统计"}
    if not str(doc.get("model", {}).get("name", "")).strip():
        return {"ok": False, "error": "model.name 为空：先填写真实模型名"}
    doc["runs"] = sorted(run_paths)
    doc["results"] = results
    doc["summary"] = aggregate(results)
    doc["status"] = "ready"
    doc["passed"] = True
    doc["updated_on"] = date.today().isoformat()
    track_path.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    return {"ok": True, "summary": doc["summary"], "status": "ready"}


def selftest():
    assert summarize([True, False, True]) == {"passes": [True, False, True], "pass_at_3": 1.0, "pass_caret_3": 0.0}
    assert summarize([True, True, True])["pass_caret_3"] == 1.0
    assert summarize([False, False, False])["pass_at_3"] == 0.0
    fake = {c: {v: summarize([True, False, True]) for v in VARIANTS} for c in CASES}
    summary = aggregate(fake)
    assert summary["original"] == summary["optimized"]
    assert summary["delta"]["pass_at_3_mean"] == 0.0
    assert summary["original"]["fully_passed_cases"] == 0
    missing_dir = ROOT / "evidence" / "personal_runs" / "artifacts" / "__no_such_track__"
    _, _, missing = collect(missing_dir)
    assert len(missing) == len(CASES) * len(VARIANTS) * REPEATS
    print(json.dumps({"selftest": "ok", "cells": len(CASES) * len(VARIANTS), "repeats": REPEATS}, ensure_ascii=False))
    return 0


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    parser.add_argument("--check", action="store_true")
    parser.add_argument("--track", default=str(TRACK))
    parser.add_argument("--artifacts", default=str(ARTIFACTS))
    args = parser.parse_args()
    if args.selftest:
        return selftest()
    if args.check:
        _, run_paths, missing = collect(Path(args.artifacts))
        print(json.dumps({"ok": not missing, "present": len(run_paths), "expected": len(CASES) * len(VARIANTS) * REPEATS, "missing_count": len(missing), "missing_sample": missing[:12]}, ensure_ascii=False, indent=2))
        return 0 if not missing else 1
    result = tally(Path(args.track), Path(args.artifacts))
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0 if result.get("ok") else 1


if __name__ == "__main__":
    raise SystemExit(main())