#!/usr/bin/env python3
"""离线只读复现门禁：运行全部不依赖第三方包的教学复现，不写回 evidence/ 快照。

供 CI 与本地推送前自检使用（第 8 站 smolagents / LangGraph 需专用 venv，不在此列；共 19 项教学复现 + 4 项最小示例/契约自检 + 5 项调研复算 selftest）。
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
    ("02_context_rag__state_check", "repro/state_check.py", "repro/state_check_expected.txt"),
    ("02_context_rag__lazy_sweep", "repro/lazy_sweep.py", "repro/lazy_sweep_expected.txt"),
    ("03_tools_interfaces", "repro/mini_tool_loop.py", "repro/expected.txt"),
    ("04_loop_harness", "repro/mini_harness.py", "repro/expected.txt"),
    ("04_loop_harness__reflection", "repro/reflection_anchor.py", "repro/reflection_expected.txt"),
    ("04_loop_harness__config_assembly", "repro/config_assembly.py", "repro/config_assembly_expected.txt"),
    ("04_loop_harness__harness_self_edit", "repro/harness_self_edit.py", "repro/harness_self_edit_expected.txt"),
    ("05_memory_state", "repro/memory_lifecycle.py", "repro/expected.txt"),
    ("05_memory_state__ops", "repro/memory_ops_hallucination.py", "repro/memory_ops_hallucination_expected.txt"),
    ("06_multi_agent_graph", "repro/mini_graph.py", "repro/expected.txt"),
    ("06_multi_agent_graph__clean_context", "repro/clean_context_review.py", "repro/clean_context_review_expected.txt"),
    ("07_eval_evidence", "repro/mini_eval.py", "repro/expected.txt"),
    ("07_eval_evidence__contract", "repro/eval_contract_portability.py", "repro/eval_contract_portability_expected.txt"),
    ("07_eval_evidence__paired_reuse", "repro/paired_reuse_ledger.py", "repro/paired_reuse_ledger_expected.txt"),
    ("09_capstone", "repro/capstone_evaluator.py", "repro/expected.txt"),
    ("09_capstone__calc_bench", "repro/calc_bench.py", None),
]

EXAMPLES = [
    ("example_01_hello_agent", "examples/01-hello-agent/hello_agent.py"),
    ("example_02_tool_calling", "examples/02-tool-calling/tool_calling.py"),
    ("example_03_context_and_tools", "examples/03-context-and-tools/context_and_tools.py"),
    ("agent_eval_contract_checker", "agent/evals/run_checks.py"),
    ("agent_redline_gate", "agent/evals/redline_gate.py"),
]

RESEARCH_SELFTESTS = [
    "research/bigtech_agent_architecture_1229/repro_bigtech_primitives.py",
    "research/five_articles_1230/repro_five_articles_math.py",
    "research/geneloop_luoping_1231/repro_geneloop_speech_math.py",
    "research/agent_concepts_1231/repro_concept_mechanisms.py",
    "research/jd_config_harness_1231/repro_config_harness_check.py",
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

    examples = {}
    for key, rel_script in EXAMPLES:
        script_path = ROOT / rel_script
        p = subprocess.run(
            [sys.executable, "-X", "utf8", str(script_path), "--selftest"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
        ok = p.returncode == 0 and '"selftest": "ok"' in p.stdout
        examples[key] = {"ok": ok, "exit_code": p.returncode}
        if not ok:
            failures.append({"id": key, "stderr_tail": (p.stderr or "")[-400:], "stdout_tail": p.stdout[-400:]})

    research = {}
    for rel_script in RESEARCH_SELFTESTS:
        script_path = ROOT / rel_script
        p = subprocess.run(
            [sys.executable, "-X", "utf8", str(script_path), "--selftest"],
            cwd=str(ROOT),
            capture_output=True,
            text=True,
            encoding="utf-8",
            errors="replace",
            timeout=120,
        )
        ok = p.returncode == 0
        key = rel_script.rsplit("/", 1)[-1].removesuffix(".py")
        research[key] = {"ok": ok, "exit_code": p.returncode}
        if not ok:
            failures.append({"id": key, "stderr_tail": (p.stderr or "")[-400:], "stdout_tail": (p.stdout or "")[-400:]})

    summary = {
        "ok": not failures,
        "checked": len(SPECS),
        "examples_checked": len(EXAMPLES),
        "research_selftests_checked": len(RESEARCH_SELFTESTS),
        "results": results,
        "examples": examples,
        "research_selftests": research,
        "failures": failures,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    raise SystemExit(0 if not failures else 1)


if __name__ == "__main__":
    main()
