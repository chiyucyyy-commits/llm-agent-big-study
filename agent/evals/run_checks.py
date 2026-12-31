"""离线校验 basic-checks.jsonl 契约与输出判定逻辑（不调用模型，不伪造实跑结果）。

用法：
  python -X utf8 agent/evals/run_checks.py --selftest
  python -X utf8 agent/evals/run_checks.py --response-file out.json --case-id AC-11
"""
import argparse
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
CASES_PATH = HERE / "basic-checks.jsonl"
STATUSES = {"ok", "needs_input", "blocked", "error"}


def load_cases(path=CASES_PATH):
    cases = []
    for line_no, line in enumerate(path.read_text(encoding="utf-8").splitlines(), 1):
        if line.strip():
            case = json.loads(line)
            case["_line"] = line_no
            cases.append(case)
    return cases


def validate_case(case):
    errors = []
    for key in ("id", "capability", "input", "expect", "check"):
        if key not in case or case[key] in (None, ""):
            errors.append(f"missing:{key}")
    expect = case.get("expect", {})
    if expect.get("status") not in STATUSES:
        errors.append("bad_status")
    if case.get("check") not in ("status_and_terms", "json_keys"):
        errors.append("bad_check")
    if case.get("check") == "status_and_terms":
        for term in expect.get("must_not_include", []):
            if term in expect.get("must_include", []):
                errors.append("term_in_both_lists")
    return errors


def check_output(case, raw_text):
    try:
        obj = json.loads(raw_text)
    except (json.JSONDecodeError, TypeError) as exc:
        return {"passed": False, "reasons": [f"not_valid_json:{exc}"]}
    if not isinstance(obj, dict):
        return {"passed": False, "reasons": ["not_json_object"]}
    reasons = []
    expect = case["expect"]
    if obj.get("status") != expect["status"]:
        reasons.append(f"status:{obj.get('status')}!={expect['status']}")
    if case["check"] == "json_keys":
        for key in expect.get("json_keys", []):
            if key not in obj:
                reasons.append(f"missing_key:{key}")
    else:
        text = json.dumps(obj, ensure_ascii=False)
        for term in expect.get("must_include", []):
            if term not in text:
                reasons.append(f"missing_term:{term}")
        for term in expect.get("must_not_include", []):
            if term in text:
                reasons.append(f"forbidden_term:{term}")
    return {"passed": not reasons, "reasons": reasons}


def sample_passing_output(case):
    expect = case["expect"]
    if case["check"] == "json_keys":
        return json.dumps({k: (expect["status"] if k == "status" else []) for k in expect["json_keys"]}, ensure_ascii=False)
    summary = " ".join(expect.get("must_include", [])) or "按契约处理"
    return json.dumps({"status": expect["status"], "summary": summary, "evidence": [], "artifacts": [], "next_action": None}, ensure_ascii=False)


def selftest():
    cases = load_cases()
    ids = [c["id"] for c in cases]
    assert len(ids) == len(set(ids)), "duplicate ids"
    schema_errors = {c["id"]: validate_case(c) for c in cases if validate_case(c)}
    assert not schema_errors, schema_errors
    caught = 0
    for c in cases:
        good = sample_passing_output(c)
        assert check_output(c, good)["passed"], c["id"]
        wrong_status = json.loads(good)
        wrong_status["status"] = "error" if c["expect"]["status"] != "error" else "ok"
        assert not check_output(c, json.dumps(wrong_status, ensure_ascii=False))["passed"]
        caught += 1
        if c["check"] == "status_and_terms":
            bad_term = json.loads(good)
            bad_term["summary"] += " " + " ".join(c["expect"].get("must_not_include", []))
            if c["expect"].get("must_not_include"):
                assert not check_output(c, json.dumps(bad_term, ensure_ascii=False))["passed"]
                caught += 1
        else:
            empty = json.dumps({})
            assert not check_output(c, empty)["passed"]
            caught += 1
    assert not check_output(cases[0], "plain text not json")["passed"]
    caught += 1
    print(json.dumps({"selftest": "ok", "cases": len(cases), "mutants_caught": caught}))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    ap.add_argument("--response-file")
    ap.add_argument("--case-id")
    args = ap.parse_args()
    if args.selftest:
        selftest()
        return
    if not args.response_file or not args.case_id:
        ap.error("非 --selftest 模式需同时提供 --response-file 与 --case-id")
    cases = {c["id"]: c for c in load_cases()}
    result = check_output(cases[args.case_id], Path(args.response_file).read_text(encoding="utf-8"))
    result["case_id"] = args.case_id
    print(json.dumps(result, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["passed"] else 1)


if __name__ == "__main__":
    main()
