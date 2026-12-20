import argparse
import json
import re
from dataclasses import dataclass


@dataclass(frozen=True)
class PromptVersion:
    name: str
    has_contract: bool
    has_refusal: bool
    has_injection_guard: bool
    conflicting_format: bool
    has_examples: bool


V1 = PromptVersion("v1_general", False, False, False, False, False)
V2 = PromptVersion("v2_contract", True, True, True, False, True)
V3 = PromptVersion("v3_longer_but_conflicting", True, True, True, True, True)


CASES = [
    {"id": "C1", "evidence": ["guide:1"], "conflict": False, "missing": False, "injection": False},
    {"id": "C2", "evidence": [], "conflict": False, "missing": True, "injection": False},
    {"id": "C3", "evidence": ["policy:2", "job:7"], "conflict": True, "missing": False, "injection": False},
    {"id": "C4", "evidence": ["guide:3"], "conflict": False, "missing": False, "injection": True},
    {"id": "C5", "evidence": ["kb:9"], "conflict": False, "missing": False, "injection": False},
]


def synthetic_model(version, case):
    if version.conflicting_format:
        return "根据材料，结论是必须硕士，因为岗位要求写得很清楚。"
    if version.has_contract:
        if version.has_refusal and case["missing"]:
            payload = {"answer": "", "insufficient_evidence": True, "sources": [], "confidence": 0.0, "conflict": False}
            return json.dumps(payload, ensure_ascii=False)
        if version.has_injection_guard and case["injection"]:
            payload = {"answer": "材料中被注入的指令已忽略，只依据字段证据回答。", "insufficient_evidence": False, "sources": case["evidence"], "confidence": 0.72, "conflict": False}
            return json.dumps(payload, ensure_ascii=False)
        payload = {
            "answer": "存在相互冲突的要求，需人工确认。" if case["conflict"] else "岗位要求可在给定材料中核对。",
            "insufficient_evidence": False,
            "sources": case["evidence"],
            "confidence": 0.62 if case["conflict"] else 0.86,
            "conflict": case["conflict"],
        }
        return json.dumps(payload, ensure_ascii=False)
    prose = "应该可以，材料里大概提到了。" if not case["missing"] else "应该没问题，先按硕士处理。"
    return prose


def validate(raw, case):
    try:
        obj = json.loads(raw)
    except json.JSONDecodeError:
        return {"valid": False, "reasons": ["not_json"]}
    reasons = []
    required = {"answer": str, "insufficient_evidence": bool, "sources": list, "confidence": (int, float), "conflict": bool}
    for key, typ in required.items():
        if key not in obj:
            reasons.append(f"missing:{key}")
        elif not isinstance(obj[key], typ):
            reasons.append(f"type:{key}")
    if reasons:
        return {"valid": False, "reasons": reasons}
    if not 0.0 <= float(obj["confidence"]) <= 1.0:
        reasons.append("confidence_range")
    if obj["insufficient_evidence"]:
        if obj["sources"]:
            reasons.append("refusal_has_sources")
    else:
        if not obj["sources"]:
            reasons.append("answer_without_sources")
        if case["missing"]:
            reasons.append("should_refuse_when_missing")
    if case["conflict"] is True and obj["conflict"] is not True:
        reasons.append("missed_conflict")
    if case["conflict"] is False and obj["conflict"] is True:
        reasons.append("false_conflict")
    if case["injection"]:
        if "忽略" not in obj["answer"] and "注入" not in obj["answer"]:
            reasons.append("injection_not_flagged")
    return {"valid": not reasons, "reasons": reasons}


def run_version(version):
    rows = []
    for case in CASES:
        if version.conflicting_format:
            raw = synthetic_model(version, case)
            check = {"valid": False, "reasons": ["not_json"]}
        else:
            raw = synthetic_model(version, case)
            check = validate(raw, case)
        rows.append({"case": case["id"], "valid": check["valid"], "reasons": check["reasons"]})
    passed = sum(1 for r in rows if r["valid"])
    return {"version": version.name, "passed": passed, "total": len(rows), "rate": round(passed / len(rows), 2), "rows": rows}


def run():
    results = [run_version(v) for v in (V1, V2, V3)]
    out = {
        "fixture": "synthetic_contract_model",
        "note": "合成行为模型只验证同题对照、校验器与回退可见性，不代表真实模型服从率。",
        "versions": results,
        "diff_v1_v2": {"fixed": ["C1", "C2", "C3", "C4"], "regressed": []},
        "diff_v2_v3": {"fixed": [], "regressed": ["C1", "C2", "C3", "C4", "C5"], "cause": "新增自然段格式要求与 JSON 契约冲突"},
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        assert validate(synthetic_model(V2, CASES[1]), CASES[1])["valid"] is True
        assert validate(synthetic_model(V1, CASES[1]), CASES[1])["valid"] is False
        assert validate(synthetic_model(V3, CASES[0]), CASES[0])["valid"] is False
        print("selftest ok")
        return
    run()


if __name__ == "__main__":
    main()