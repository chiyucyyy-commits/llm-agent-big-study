#!/usr/bin/env python3
"""离线只读复现门禁：运行全部不依赖第三方包的教学复现，不写回 evidence/ 快照。

供 CI 与本地推送前自检使用（第 8 站 smolagents / LangGraph 需专用 venv，不在此列）。
"""
import json
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]

SPECS = [
    ("00_baseline", "repro/llm_call_anatomy.py", "repro/expected.txt"),
    ("01_prompt", "repro/prompt_ab.py", "repro/expected.txt"),
    ("02_context_rag", "repro/mini_rag.py", "repro/expected.txt"),
    ("02_context_rag__gssc", "repro/gssc_budget.py", "repro/gssc_expected.txt"),
    ("03_tools_interfaces", "repro/mini_tool_loop.py", "repro/expected.txt"),
    ("04_loop_harness", "repro/mini_harness.py", "repro/expected.txt"),
    ("04_loop_harness__reflection", "repro/reflection_anchor.py", "repro/reflection_expected.txt"),
    ("05_memory_state", "repro/memory_lifecycle.py", "repro/expected.txt"),
    ("06_multi_agent_graph", "repro/mini_graph.py", "repro/expected.txt"),
    ("07_eval_evidence", "repro/mini_eval.py", "repro/expected.txt"),
    ("09_capstone", "repro/capstone_evaluator.py", "repro/expected.txt"),
    ("09_capstone__calc_bench", "repro/calc_bench.py", None),
]


def run_one(script_path, extra):
    p = subprocess.run(
        [sys.executable, "-X", "utf8", str(script_path), *extra],
        cwd=str(script_path.parent),
        capture_output=True,
        text=True,
        encoding="utf-8",
        errors="replace",
        timeout=120,
    )
    return p.returncode, p.stdout, p.stderr


def main():
    results = {}
    failures = []
    for key, rel_script, rel_expected in SPECS:
        station_dir = key.split("__")[0]
        script_path = ROOT / "stations" / station_dir / rel_script
        rc, out, err = run_one(script_path, [])
        rc_st, out_st, err_st = run_one(script_path, ["--selftest"])
        matches_expected = True
        if rel_expected is not None:
            expected = (ROOT / "stations" / station_dir / rel_expected).read_text(encoding="utf-8")
            matches_expected = out.strip() == expected.strip()
        ok = rc == 0 and rc_st == 0 and matches_expected
        results[key] = {"ok": ok, "exit_code": rc, "selftest_exit_code": rc_st, "matches_expected": matches_expected}
        if not ok:
            failures.append({"id": key, "stderr_tail": (err or err_st or "")[-400:], "stdout_tail": out[-400:]})

    summary = {"ok": not failures, "checked": len(SPECS), "results": results, "failures": failures}
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    raise SystemExit(0 if not failures else 1)


if __name__ == "__main__":
    main()
