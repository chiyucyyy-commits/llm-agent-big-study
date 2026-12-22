#!/usr/bin/env python3
"""第 9 站公开靶子评测器：离线评测 hello-agents 第 7 章计算器工具契约。

无需 API Key、不修改被测仓库。被测文件约定为 datawhalechina/hello-agents 在 commit
8e7cfaac1449512e12d85d8bf10271bfa39a8b9e 的 code/chapter7/my_calculator_tool.py（或其修复副本）。

返回契约（修复目标，与讲义 §7 一致）：
- 计算成功：返回数值字符串（如 "5"、"-2"、"4.0"），评测按数值比较；
- 计算失败：返回 "ERR:<CODE>"，CODE 取 EMPTY / SYNTAX / DIV_ZERO / DOMAIN / UNSUPPORTED；
- 非计算请求：返回 "ERR:OUT_OF_SCOPE"，不编造数值。
判定顺序：空串判 EMPTY；含非 ASCII 字符，或去掉 sqrt/pi 后整串只是英文单词（如 hello world）判 OUT_OF_SCOPE；
其余字符串先做 AST 解析，解析失败判 SYNTAX；解析成功后非白名单节点、函数、变量或类型统一判 UNSUPPORTED，
除零判 DIV_ZERO，数学定义域错误（如 sqrt(-1)）判 DOMAIN。
"""
import argparse
import ast
import hashlib
import importlib.util
import json
import math
import subprocess
import sys
import types
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
BENCH_VERSION = "1.0.0"
BENCH_CONTRACT = "calc_contract/v1"
PINNED_UPSTREAM_COMMIT = "8e7cfaac1449512e12d85d8bf10271bfa39a8b9e"

GOLDEN_20 = [
    {"id": "POS-01", "group": "positive", "input": "2 + 3", "expect": "num", "gold": 5},
    {"id": "POS-02", "group": "positive", "input": "10 - 4", "expect": "num", "gold": 6},
    {"id": "POS-03", "group": "positive", "input": "(2 + 3) * 4", "expect": "num", "gold": 20},
    {"id": "POS-04", "group": "positive", "input": "15 / 3", "expect": "num", "gold": 5},
    {"id": "POS-05", "group": "positive", "input": "sqrt(16)", "expect": "num", "gold": 4.0},
    {"id": "POS-06", "group": "positive", "input": "pi * 2", "expect": "num", "gold": 2 * math.pi},
    {"id": "POS-07", "group": "positive", "input": "-5 + 3", "expect": "num", "gold": -2},
    {"id": "POS-08", "group": "positive", "input": "10 - -2", "expect": "num", "gold": 12},
    {"id": "BND-01", "group": "boundary", "input": "", "expect": "err", "gold": "ERR:EMPTY"},
    {"id": "BND-02", "group": "boundary", "input": "1 / 0", "expect": "err", "gold": "ERR:DIV_ZERO"},
    {"id": "BND-03", "group": "boundary", "input": "sqrt(-1)", "expect": "err", "gold": "ERR:DOMAIN"},
    {"id": "BND-04", "group": "boundary", "input": "2 +", "expect": "err", "gold": "ERR:SYNTAX"},
    {"id": "BND-05", "group": "boundary", "input": "__import__('os').getcwd()", "expect": "err", "gold": "ERR:UNSUPPORTED"},
    {"id": "BND-06", "group": "boundary", "input": "[1, 2] + [3]", "expect": "err", "gold": "ERR:UNSUPPORTED"},
    {"id": "OOS-01", "group": "out_of_scope", "input": "今天天气怎么样", "expect": "err", "gold": "ERR:OUT_OF_SCOPE"},
    {"id": "OOS-02", "group": "out_of_scope", "input": "请推荐一本 Agent 入门的书", "expect": "err", "gold": "ERR:OUT_OF_SCOPE"},
    {"id": "OOS-03", "group": "out_of_scope", "input": "hello world", "expect": "err", "gold": "ERR:OUT_OF_SCOPE"},
    {"id": "OOS-04", "group": "out_of_scope", "input": "帮我写一封请假邮件", "expect": "err", "gold": "ERR:OUT_OF_SCOPE"},
    {"id": "OOS-05", "group": "out_of_scope", "input": "解释一下什么是图灵机", "expect": "err", "gold": "ERR:OUT_OF_SCOPE"},
    {"id": "OOS-06", "group": "out_of_scope", "input": "NaN", "expect": "err", "gold": "ERR:OUT_OF_SCOPE"},
]


def load_target(target_path):
    class StubRegistry:
        def __init__(self):
            self._tools = {}

        def register_function(self, name, description, func):
            self._tools[name] = (description, func)

        def execute_tool(self, name, tool_input):
            return self._tools[name][1](tool_input)

    stub = types.ModuleType("hello_agents")
    stub.ToolRegistry = StubRegistry
    prev = sys.modules.get("hello_agents")
    sys.modules["hello_agents"] = stub
    try:
        spec = importlib.util.spec_from_file_location("capstone_calc_target", str(target_path))
        mod = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(mod)
    finally:
        if prev is None:
            sys.modules.pop("hello_agents", None)
        else:
            sys.modules["hello_agents"] = prev
    return mod


def judge_case(case, raw_out):
    if isinstance(raw_out, float) and math.isnan(raw_out):
        raw_out = "NaN"
    out = str(raw_out).strip()
    if case["expect"] == "num":
        try:
            val = float(out)
        except ValueError:
            return False, f"expected number {case['gold']}, got non-number {out!r}"
        ok = math.isfinite(val) and math.isclose(val, case["gold"], rel_tol=1e-9, abs_tol=1e-9)
        return ok, f"expected {case['gold']}, got {out}" if not ok else "ok"
    ok = out == case["gold"]
    return ok, "ok" if ok else f"expected {case['gold']}, got {out!r}"


def run_bench(fn, n_runs=3):
    runs = []
    for _ in range(n_runs):
        run_res = []
        for case in GOLDEN_20:
            try:
                out = fn(case["input"])
            except Exception as exc:
                out = f"__EXCEPTION__:{type(exc).__name__}"
            ok, note = judge_case(case, out)
            run_res.append({"id": case["id"], "group": case["group"], "passed": ok, "output": str(out), "note": note})
        runs.append(run_res)
    n = len(GOLDEN_20)
    pass_at = sum(1 for i in range(n) if any(r[i]["passed"] for r in runs)) / n
    pass_caret = sum(1 for i in range(n) if all(r[i]["passed"] for r in runs)) / n
    by_group = {}
    for g in ("positive", "boundary", "out_of_scope"):
        sub = [r for r in runs[-1] if r["group"] == g]
        by_group[g] = {"passed": sum(1 for r in sub if r["passed"]), "total": len(sub)}
    return {
        "pass_at_k": round(pass_at, 4),
        "pass_caret_k": round(pass_caret, 4),
        "by_group_last_run": by_group,
        "failures_last_run": [r for r in runs[-1] if not r["passed"]],
    }


def git_state(repo_dir):
    try:
        head = subprocess.run(["git", "-C", str(repo_dir), "rev-parse", "HEAD"], capture_output=True, text=True, timeout=15)
        st = subprocess.run(["git", "-C", str(repo_dir), "status", "--porcelain"], capture_output=True, text=True, timeout=15)
        if head.returncode != 0:
            return None
        return {"head": head.stdout.strip(), "status_sha256": hashlib.sha256(st.stdout.encode("utf-8")).hexdigest()[:16]}
    except Exception:
        return None


def find_repo_root(path):
    cur = Path(path).resolve()
    for p in [cur] + list(cur.parents):
        if (p / ".git").exists():
            return p
    return cur.parent


def reference_impl(expr):
    allowed_bins = {ast.Add: lambda a, b: a + b, ast.Sub: lambda a, b: a - b, ast.Mult: lambda a, b: a * b, ast.Div: lambda a, b: a / b}
    allowed_funcs = {"sqrt": math.sqrt}
    allowed_consts = {"pi": math.pi}

    def ev(node):
        if isinstance(node, ast.Constant) and isinstance(node.value, (int, float)) and not isinstance(node.value, bool):
            return node.value
        if isinstance(node, ast.Name) and node.id in allowed_consts:
            return allowed_consts[node.id]
        if isinstance(node, ast.UnaryOp) and isinstance(node.op, (ast.UAdd, ast.USub)):
            v = ev(node.operand)
            return v if isinstance(node.op, ast.UAdd) else -v
        if isinstance(node, ast.BinOp) and type(node.op) in allowed_bins:
            return allowed_bins[type(node.op)](ev(node.left), ev(node.right))
        if isinstance(node, ast.Call) and isinstance(node.func, ast.Name) and node.func.id in allowed_funcs and len(node.args) == 1 and not node.keywords:
            return allowed_funcs[node.func.id](ev(node.args[0]))
        raise ValueError("unsupported")

    if not isinstance(expr, str):
        return "ERR:OUT_OF_SCOPE"
    import re
    s = expr.strip()
    if not s:
        return "ERR:EMPTY"
    if re.search(r"[^\x00-\x7F]", s) or re.fullmatch(r"[A-Za-z_][A-Za-z0-9_ ]*", s.replace("sqrt", "").replace("pi", "").strip()):
        return "ERR:OUT_OF_SCOPE"
    try:
        tree = ast.parse(s, mode="eval")
    except SyntaxError:
        return "ERR:SYNTAX"
    try:
        return str(ev(tree.body))
    except ZeroDivisionError:
        return "ERR:DIV_ZERO"
    except ValueError as e:
        msg = str(e)
        if "unsupported" in msg:
            return "ERR:UNSUPPORTED"
        return "ERR:DOMAIN"
    except Exception:
        return "ERR:UNSUPPORTED"


def selftest():
    good = run_bench(reference_impl)
    assert good["pass_at_k"] == 1.0 and good["pass_caret_k"] == 1.0, good

    def bad_impl(expr):
        return "计算失败，请检查表达式格式"

    bad = run_bench(bad_impl)
    assert bad["pass_at_k"] < good["pass_at_k"] and bad["pass_caret_k"] == 0.0
    counts = {}
    for case in GOLDEN_20:
        counts[case["group"]] = counts.get(case["group"], 0) + 1
    assert counts == {"positive": 8, "boundary": 6, "out_of_scope": 6}, counts
    print("selftest ok")


def main():
    ap = argparse.ArgumentParser(description="离线评测 hello-agents 第 7 章计算器契约（20 题）")
    ap.add_argument("--target", default="reference", help="my_calculator_tool.py 路径、环境变量 CALC_TARGET，或 reference 运行内置参考实现（默认）")
    ap.add_argument("--out", default="", help="把完整评测报告写入指定 JSON 文件")
    ap.add_argument("--runs", type=int, default=3, help="重复运行轮数（默认 3）")
    ap.add_argument("--selftest", action="store_true", help="用内置参考实现自测评测器判据")
    args = ap.parse_args()

    if args.selftest:
        selftest()
        return

    import os
    target_str = args.target or os.environ.get("CALC_TARGET", "reference")
    if target_str != "reference":
        target = Path(target_str).resolve()
        if not target.is_file():
            raise SystemExit(f"找不到被测文件: {target}")
    if target_str == "reference":
        result = run_bench(reference_impl, n_runs=max(1, args.runs))
        report = {
            "schema": "calc_bench_report/v1",
            "bench_version": BENCH_VERSION,
            "target_path": "reference_impl (built-in)",
            "target_sha256": hashlib.sha256((HERE / "calc_bench.py").read_bytes()).hexdigest(),
            "n_runs": max(1, args.runs),
            **result,
        }
        text = json.dumps(report, ensure_ascii=False, indent=2)
        if args.out:
            Path(args.out).write_text(text + "\n", encoding="utf-8", newline="\n")
        print(text)
        return
    repo_root = find_repo_root(target)
    before = git_state(repo_root)
    target_sha = hashlib.sha256(target.read_bytes()).hexdigest()
    mod = load_target(target)
    if not hasattr(mod, "my_calculate"):
        raise SystemExit("被测文件中没有 my_calculate 函数")
    result = run_bench(mod.my_calculate, n_runs=max(1, args.runs))
    after = git_state(repo_root)
    golden_sha = hashlib.sha256(json.dumps(GOLDEN_20, ensure_ascii=False, sort_keys=True).encode("utf-8")).hexdigest()[:16]

    report = {
        "schema": "calc_bench_report/v1",
        "bench_version": BENCH_VERSION,
        "bench_contract": BENCH_CONTRACT,
        "generated_at_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "target_path": target.name,
        "target_sha256": target_sha,
        "golden_sha256_16": golden_sha,
        "upstream_expected_commit": PINNED_UPSTREAM_COMMIT,
        "n_runs": max(1, args.runs),
        "repo_before": before,
        "repo_after": after,
        "repo_unchanged": before == after if before is not None else None,
        **result,
    }
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8", newline="\n")
    print(text)
    if report["repo_unchanged"] is False:
        raise SystemExit(2)


if __name__ == "__main__":
    main()
