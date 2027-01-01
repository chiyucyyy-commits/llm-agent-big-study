import sys
from pathlib import Path

sys.path.insert(0, sys.argv[1])
import report_shape  # noqa: E402

root = Path(sys.argv[2])
cands = [
    "README.md", "AGENTS.md", ".github/workflows/validate.yml",
    "tools/validate_platform.py", "tools/check_repro_offline.py",
    "tools/public_paths_check.py", "tools/repo_hygiene_check.py",
    "tools/score_test.py", "studio/app.py",
    "prompt_lab/run_ab.py", "prompt_lab/run_ab_v2.py",
    "evidence/repro_runs.json", "evidence/environment.json",
]
paths = [root / c for c in cands if (root / c).is_file()]
feat = report_shape.probe_sources(paths)
print("features:", feat)
for p in paths:
    t = report_shape.read_any(p)[:200000]
    print(p.name, "dual", bool(report_shape.DUAL_CLOCK.search(t)), "reorder", bool(report_shape.REORDER.search(t)), "conflict", bool(report_shape.CONFLICT_HINT.search(t)), "open", bool(report_shape.OPEN_HINT.search(t)))
