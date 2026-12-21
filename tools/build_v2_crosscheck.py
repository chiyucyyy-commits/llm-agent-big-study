import hashlib
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tools"))
sys.path.insert(0, str(ROOT / "prompt_lab"))

import personal_ab_tally as tally
import run_ab_v2 as v2

OUT = ROOT / "evidence" / "personal_runs" / "track_a_v2_assertion.json"
MODELS = (
    ("qwen2.5-coder-local:7b", "evidence/personal_runs/track_a_blackbox_ab.json", "evidence/personal_runs/artifacts/track_a"),
    ("minicpm-v:8b", "evidence/personal_runs/track_a2_second_model.json", "evidence/personal_runs/artifacts/track_a2"),
)


def sha_file(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    models = {}
    for name, track_rel, artifacts_rel in MODELS:
        track = json.loads((ROOT / track_rel).read_text(encoding="utf-8"))
        if track.get("status") != "ready" or track.get("passed") is not True:
            raise SystemExit(f"{track_rel} 尚未 ready，拒绝生成复核记录")
        artifacts = (ROOT / artifacts_rel).resolve()
        results, _, missing = tally.collect(artifacts, v2)
        if missing:
            raise SystemExit(f"{name} 缺 {len(missing)} 份输出")
        v2_summary = tally.aggregate(results)
        models[name] = {
            "track": track_rel,
            "artifacts_dir": artifacts_rel,
            "v1_summary": track.get("summary"),
            "v2_summary": v2_summary,
            "v2_results": results,
            "summary_changed": track.get("summary") != v2_summary,
            "e03_v2": {
                variant: results["E03"][variant] for variant in ("original", "optimized")
            },
        }
    doc = {
        "schema": "personal_assertion_crosscheck/v1",
        "title": "E03 关键词断言同义扩展（v2）对既有输出的复核",
        "operator": "assistant",
        "review_status": "pending",
        "updated_on": "2026-12-21",
        "cases_file": "prompt_lab/eval_cases_v2.json",
        "cases_sha256": sha_file(ROOT / "prompt_lab" / "eval_cases_v2.json"),
        "grader_file": "prompt_lab/run_ab_v2.py",
        "grader_sha256": sha_file(ROOT / "prompt_lab" / "run_ab_v2.py"),
        "v1_cases_file": "prompt_lab/eval_cases.json",
        "v1_cases_sha256": sha_file(ROOT / "prompt_lab" / "eval_cases.json"),
        "v1_grader_file": "prompt_lab/run_ab.py",
        "v1_grader_sha256": sha_file(ROOT / "prompt_lab" / "run_ab.py"),
        "change_scope": "仅扩充 E03 第一条 contains_any 断言的同义表达；v1 断言、v1 评分器与既有输出未修改。",
        "models": models,
        "notes": "两模型输出均未重采样；结论仅说明关键词断言扩充后自动判定是否变化，不外推其他用例或其他模型。",
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    for name, block in models.items():
        print(name, block["v1_summary"], block["v2_summary"], "changed=", block["summary_changed"])
    print("written", OUT.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()