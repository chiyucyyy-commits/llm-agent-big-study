#!/usr/bin/env python3
"""全量构建编排与清单校验。

用法：
  python -X utf8 tools/build_all.py           # 全量构建并写 evidence/build_manifest.json
  python -X utf8 tools/build_all.py --check   # 只校验：任一输入/输出偏离清单即 exit 1
"""
import argparse
import hashlib
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "evidence" / "build_manifest.json"
IGNORE_DIRS = {".git", ".ctx", ".venv", "node_modules", "__pycache__", ".pytest_cache"}
OUTPUTS = [
    "prompt_lab/prompts.json",
    "prompt_lab/library.md",
    "evidence/prompt_library_eval.json",
    "docs/concept-glossary.md",
    "index.html",
    "workbench.html",
]
STEPS = [
    ("build_library", ["prompt_lab/build_library.py"]),
    ("evaluate_prompts", ["prompt_lab/evaluate_prompts.py"]),
    ("build_glossary", ["tools/build_glossary.py"]),
    ("build_index", ["tools/build_index.py"]),
    ("build_workbench", ["studio/build_workbench.py"]),
]
OUTPUT_SET = set(OUTPUTS)


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def iter_input_paths():
    try:
        raw = subprocess.run(
            ["git", "-C", str(ROOT), "ls-files", "-z"],
            capture_output=True,
            check=True,
        ).stdout
        rels = sorted({r for r in raw.decode("utf-8").split("\0") if r})
    except Exception:
        rels = [p.relative_to(ROOT).as_posix() for p in sorted(ROOT.rglob("*")) if p.is_file()]
    for rel in rels:
        p = ROOT / rel
        if not p.is_file():
            continue
        if any(part in IGNORE_DIRS for part in p.parts):
            continue
        if rel == MANIFEST.relative_to(ROOT).as_posix() or rel in OUTPUT_SET:
            continue
        if rel.endswith(".tmp"):
            continue
        yield rel, p


def snapshot_inputs():
    return {rel: sha256(p) for rel, p in iter_input_paths()}


def snapshot_outputs():
    out = {}
    for rel in OUTPUTS:
        p = ROOT / rel
        out[rel] = {"sha256": sha256(p), "bytes": p.stat().st_size} if p.exists() else None
    return out


def run_steps():
    for name, cmd in STEPS:
        print(f"==> {name}: {' '.join(cmd)}")
        r = subprocess.run([sys.executable, "-X", "utf8", *cmd], cwd=ROOT)
        if r.returncode != 0:
            print(f"build_all: step {name} failed with exit {r.returncode}")
            return r.returncode
    return 0


def write_manifest():
    data = {
        "schema": "build_manifest/v1",
        "outputs": snapshot_outputs(),
        "inputs": snapshot_inputs(),
    }
    tmp = MANIFEST.with_name(MANIFEST.name + ".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=1, sort_keys=True) + "\n", encoding="utf-8", newline="\n")
    os.replace(tmp, MANIFEST)
    print(f"manifest written: {MANIFEST.relative_to(ROOT).as_posix()} inputs={len(data['inputs'])} outputs={len(data['outputs'])}")


def check():
    if not MANIFEST.exists():
        print("build_all --check: manifest missing")
        return 1
    try:
        data = json.loads(MANIFEST.read_text(encoding="utf-8"))
    except Exception as e:
        print(f"build_all --check: manifest unreadable: {e}")
        return 1
    problems = []
    cur_in = snapshot_inputs()
    old_in = data.get("inputs", {})
    for rel in sorted(set(old_in) | set(cur_in)):
        if rel not in cur_in:
            problems.append(f"input_missing: {rel}")
        elif rel not in old_in:
            problems.append(f"input_added: {rel}")
        elif old_in[rel] != cur_in[rel]:
            problems.append(f"input_changed: {rel}")
    cur_out = snapshot_outputs()
    old_out = data.get("outputs", {})
    for rel in OUTPUTS:
        if cur_out.get(rel) is None:
            problems.append(f"output_missing: {rel}")
        elif old_out.get(rel) is None or old_out[rel].get("sha256") != cur_out[rel]["sha256"]:
            problems.append(f"output_changed: {rel}")
    if problems:
        print(f"build_all --check FAILED: {len(problems)} problem(s)")
        for p in problems[:20]:
            print(" -", p)
        if len(problems) > 20:
            print(f" - ... {len(problems) - 20} more")
        print("run: python -X utf8 tools/build_all.py")
        return 1
    print(f"build_all --check ok: inputs={len(cur_in)} outputs={len(OUTPUTS)}")
    return 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--check", action="store_true")
    args = ap.parse_args()
    if args.check:
        return check()
    rc = run_steps()
    if rc != 0:
        return rc
    write_manifest()
    return 0


if __name__ == "__main__":
    sys.exit(main())
