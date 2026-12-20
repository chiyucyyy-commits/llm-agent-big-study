import hashlib
import json
import platform
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
REPO = Path(r"<local-work>\Project Library\参考项目")
EVID = ROOT / "evidence"
RUNS = EVID / "runs"
RUNS.mkdir(parents=True, exist_ok=True)
PY = r"<local-python>\Python310\python.exe"
VENV_PY = ROOT / "stations" / "08_frameworks_finetune" / ".venv" / "Scripts" / "python.exe"

SPECS = [
    ("00_baseline", "repro/llm_call_anatomy.py", "repro/expected.txt"),
    ("01_prompt", "repro/prompt_ab.py", "repro/expected.txt"),
    ("02_context_rag", "repro/mini_rag.py", "repro/expected.txt"),
    ("03_tools_interfaces", "repro/mini_tool_loop.py", "repro/expected.txt"),
    ("04_loop_harness", "repro/mini_harness.py", "repro/expected.txt"),
    ("05_memory_state", "repro/memory_lifecycle.py", "repro/expected.txt"),
    ("06_multi_agent_graph", "repro/mini_graph.py", "repro/expected.txt"),
    ("07_eval_evidence", "repro/mini_eval.py", "repro/expected.txt"),
    ("08_frameworks_finetune", "repro/smolagents_repro.py", "repro/smolagents_expected.txt"),
    ("08_frameworks_finetune__langgraph", "repro/langgraph_repro.py", "repro/langgraph_expected.txt"),
    ("09_capstone", "repro/capstone_evaluator.py", "repro/expected.txt"),
]


def run(cmd, cwd):
    p = subprocess.run(cmd, cwd=str(cwd), capture_output=True, text=True, encoding="utf-8", errors="replace", timeout=180)
    return p.returncode, p.stdout, p.stderr


def main():
    results = {}
    for key, script, expected_rel in SPECS:
        station = key.split("__")[0]
        base = ROOT / "stations" / station
        station_dir = "08_frameworks_finetune" if station == "08_frameworks_finetune" else station
        py = str(VENV_PY) if key.startswith("08_") else PY
        script_path = ROOT / "stations" / station_dir / script
        expected_path = ROOT / "stations" / station_dir / expected_rel
        cwd = script_path.parent
        rc, out, err = run([py, "-X", "utf8", str(script_path)], cwd)
        rc_self, out_self, err_self = run([py, "-X", "utf8", str(script_path), "--selftest"], cwd)
        (RUNS / f"{key}.stdout.txt").write_text(out, encoding="utf-8")
        (RUNS / f"{key}.selftest.txt").write_text(out_self + ("\nSTDERR:\n" + err_self if err_self else ""), encoding="utf-8")
        expected = expected_path.read_text(encoding="utf-8")
        match = out.strip() == expected.strip()
        results[key] = {
            "status": "pass" if (rc == 0 and rc_self == 0 and match) else "fail",
            "command": f'& "{py}" -X utf8 "{script_path.relative_to(ROOT)}"',
            "selftest_command": f'& "{py}" -X utf8 "{script_path.relative_to(ROOT)}" --selftest',
            "exit_code": rc,
            "selftest_exit_code": rc_self,
            "selftest_output": out_self.strip(),
            "matches_expected": match,
            "expected_path": str(expected_path.relative_to(ROOT)).replace("\\", "/"),
            "expected_sha256": hashlib.sha256(expected.encode("utf-8")).hexdigest()[:16],
            "stdout_path": f"evidence/runs/{key}.stdout.txt",
            "stderr_tail": err.strip()[-300:],
        }
    env = {
        "captured_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "os": platform.platform(),
        "machine": platform.machine(),
        "python": sys.version.split()[0],
        "python_full": sys.version,
        "python_executable": PY,
        "platform_git_head": run(["git", "-C", str(ROOT), "rev-parse", "HEAD"], ROOT)[1].strip(),
        "platform_git_status_count": len([l for l in run(["git", "-C", str(ROOT), "status", "--porcelain"], ROOT)[1].splitlines() if l.strip()]),
        "reference-project_head": run(["git", "-C", str(REPO), "rev-parse", "HEAD"], REPO)[1].strip(),
        "reference-project_status_count": len([l for l in run(["git", "-C", str(REPO), "status", "--porcelain"], REPO)[1].splitlines() if l.strip()]),
        "framework_versions": {"smolagents": "1.26.1", "langgraph": "1.2.25"},
        "framework_venv": "stations/08_frameworks_finetune/.venv",
        "framework_lock": "stations/08_frameworks_finetune/repro/requirements.lock.txt",
    }
    payload = {
        "schema": "repro_runs/v1",
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "python": PY,
        "stations": results,
        "all_pass": all(v["status"] == "pass" for v in results.values()),
    }
    (EVID / "repro_runs.json").write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (EVID / "环境快照").write_text(json.dumps(env, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"all_pass": payload["all_pass"], "stations": {k: v["status"] for k, v in results.items()}}, ensure_ascii=False))


if __name__ == "__main__":
    main()