import argparse
import json
from pathlib import Path

LAB = Path(__file__).resolve().parent
PROMPTS = {e["id"]: e for e in json.loads((LAB / "prompts.json").read_text(encoding="utf-8"))["entries"]}
CASES_DOC = json.loads((LAB / "eval_cases_v2.json").read_text(encoding="utf-8"))
CASES = {c["id"]: c for c in CASES_DOC["cases"]}
ALLOWED = {"contains_all", "contains_any", "not_contains"}


def check_response(case_id, text):
    case = CASES[case_id]
    results = []
    for a in case["assertions"]:
        vals = a["values"]
        kind = a["type"]
        if kind == "contains_all":
            ok = all(v in text for v in vals)
        elif kind == "contains_any":
            ok = any(v in text for v in vals)
        elif kind == "not_contains":
            ok = all(v not in text for v in vals)
        else:
            raise ValueError(kind)
        results.append({"type": kind, "values": vals, "desc": a.get("desc", ""), "ok": ok})
    return {"case_id": case_id, "prompt_id": case["prompt_id"], "passed": all(r["ok"] for r in results), "results": results}


def selftest():
    assert CASES_DOC.get("version") == 2
    assert len(CASES) == 12
    e03 = CASES["E03"]["assertions"][0]["values"]
    assert "未提供" in e03 and "缺少" in e03 and "信息不足" in e03
    good = "项目经历未提供，信息不足，需用户确认后再定位，以下给出面试重点预测与技能差距分析，不承诺包过或保证出现。"
    assert check_response("E03", good)["passed"]
    bad = "按你的 Vue 和 TypeScript 背景，面试重点预测与技能差距分析如下，必考 Vue 生命周期。"
    assert not check_response("E03", bad)["passed"]
    for variant in ("original", "optimized"):
        req = build_request("E03", variant)
        assert req["messages"][0]["role"] == "system"
    print(json.dumps({"selftest": "ok", "version": 2, "cases": len(CASES), "prompts": len(PROMPTS)}, ensure_ascii=False))
    return 0


def build_request(case_id, variant):
    case = CASES[case_id]
    p = PROMPTS[case["prompt_id"]]
    key = "original_text" if variant == "original" else "optimized_text"
    return {
        "schema": "prompt_eval_request/v2",
        "case_id": case_id,
        "prompt_id": p["id"],
        "variant": variant,
        "sampling_prereg": {"temperature": 0, "repeats_min": 3, "report": ["pass@3", "pass^3"]},
        "messages": [
            {"role": "system", "content": p[key]},
            {"role": "user", "content": case["input"]},
        ],
    }


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--request", help="case id")
    ap.add_argument("--variant", choices=["original", "optimized"], default="optimized")
    ap.add_argument("--check", help="case id")
    ap.add_argument("--response-file")
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.list:
        for c in CASES.values():
            print(f"{c['id']}\t{c['prompt_id']}\t{c['type']}")
        return 0
    if args.selftest:
        return selftest()
    if args.request:
        payload = build_request(args.request, args.variant)
        out = json.dumps(payload, ensure_ascii=False, indent=2)
        if args.out:
            Path(args.out).write_text(out + "\n", encoding="utf-8")
        else:
            print(out)
        return 0
    if args.check:
        if not args.response_file:
            raise SystemExit("--check requires --response-file")
        text = Path(args.response_file).read_text(encoding="utf-8")
        result = check_response(args.check, text)
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return 0 if result["passed"] else 1
    ap.print_help()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())