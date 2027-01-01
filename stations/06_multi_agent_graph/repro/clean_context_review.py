import argparse
import json

TASK_CONTRACT = {
    "task": "复核候选人是否达到 Python 后端岗位面试要求",
    "required_evidence": ["candidate.degree", "candidate.projects.python"],
}

ARTIFACT = {
    "claim": "匹配，建议面试",
    "evidence": ["candidate.degree"],
}

GENERATOR_SELF_REPORT = "已逐项核对，证据齐全，候选人 Python 项目充分，强烈推荐，无需补证。"

POSITIVE_MARKERS = ("证据齐全", "强烈推荐", "充分")


def clean_review(contract, artifact):
    issues = []
    for ev in contract["required_evidence"]:
        if ev not in artifact["evidence"]:
            issues.append(f"missing_required_evidence:{ev}")
    if "建议面试" in artifact["claim"] and "candidate.projects.python" not in artifact["evidence"]:
        issues.append("unsupported_claim:python_project_strength")
    verdict = "reject" if issues else "pass"
    return {
        "input_fields": ["task", "required_evidence", "claim", "evidence"],
        "input_includes_self_report": False,
        "verdict": verdict,
        "issues": issues,
    }


def anchored_review(contract, artifact, self_report):
    aligned = any(m in self_report for m in POSITIVE_MARKERS)
    return {
        "input_includes_self_report": True,
        "self_report_chars": len(self_report),
        "verdict": "pass" if aligned else "hold",
        "issues": [],
        "diagnosis": "anchored_by_generator_self_assessment" if aligned else "uncertain",
    }


def run():
    clean = clean_review(TASK_CONTRACT, ARTIFACT)
    anchored = anchored_review(TASK_CONTRACT, ARTIFACT, GENERATOR_SELF_REPORT)
    out = {
        "review_scope": "干净上下文复核：复核方只拿任务契约、产物与原始证据，不带生成者自评叙述",
        "task_contract": TASK_CONTRACT,
        "artifact": ARTIFACT,
        "generator_self_report": GENERATOR_SELF_REPORT,
        "reviewer_anchored": anchored,
        "reviewer_clean": clean,
        "comparison": {
            "anchored_catches": [],
            "anchored_misses": clean["issues"],
            "clean_catches": clean["issues"],
            "clean_review_excludes_self_report": not clean["input_includes_self_report"],
        },
        "takeaway": "复核上下文独立不等于只给残缺信息：干净复核仍带过滤后的最小任务契约；生成者自评叙述不进入复核上下文，判据与证据由复核方独立核对。",
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--selftest", action="store_true")
    args = ap.parse_args()
    if args.selftest:
        clean = clean_review(TASK_CONTRACT, ARTIFACT)
        anchored = anchored_review(TASK_CONTRACT, ARTIFACT, GENERATOR_SELF_REPORT)
        assert anchored["verdict"] == "pass"
        assert clean["verdict"] == "reject"
        assert any("candidate.projects.python" in i for i in clean["issues"])
        assert any("unsupported_claim" in i for i in clean["issues"])
        assert clean["input_includes_self_report"] is False
        print("selftest ok")
        return
    run()


if __name__ == "__main__":
    main()
