import argparse
import json
from itertools import combinations

PEER_CLIP = 600
POSITIVE = ("匹配", "推荐", "建议面试", "通过")
NEGATIVE = ("不匹配", "不推荐", "拒绝", "否决")
UNCERTAIN = ("待定", "未知", "需补充", "缺少")


def polarity(text):
    tags = set()
    if any(w in text for w in POSITIVE):
        tags.add("positive")
    if any(w in text for w in NEGATIVE):
        tags.add("negative")
    if any(w in text for w in UNCERTAIN):
        tags.add("uncertain")
    return tags


def detect_role_conflicts(findings):
    conflicts = []
    for a, b in combinations(findings, 2):
        pa, pb = polarity(a["text"]), polarity(b["text"])
        if ("positive" in pa and "negative" in pb) or ("negative" in pa and "positive" in pb):
            conflicts.append({"roles": sorted([a["role"], b["role"]]), "reason": "polarity_opposite"})
    return conflicts


def peer_digest(text, limit=PEER_CLIP):
    raw = len(text)
    clipped = text[:limit]
    return {"text": clipped, "chars_before": raw, "chars_after": len(clipped), "clipped": raw > limit}


def stage_one_roles():
    filler = "；证据字段逐项核对：学历字段、技能字段、项目字段、证书字段、到岗时间字段。" * 16
    return [
        {"role": "hr_analyst", "text": "结论：匹配。学历符合本科要求，建议面试。" + filler, "evidence": ["job.degree", "candidate.degree"], "stance": "positive"},
        {"role": "tech_interviewer", "text": "结论：不匹配。候选人的项目证据只有 Java，缺少 Python 项目证据，建议不推荐。" + filler, "evidence": ["candidate.projects"], "stance": "negative"},
        {"role": "career_planner", "text": "结论：待定。缺少 K8s 证据且未确认到岗时间，需补充信息。" + filler, "evidence": ["job.nice"], "stance": "uncertain"},
    ]


def stage_two_reviewer(findings, conflicts, clip=True):
    digests = []
    for f in findings:
        d = peer_digest(f["text"]) if clip else {"text": f["text"], "chars_before": len(f["text"]), "chars_after": len(f["text"]), "clipped": False}
        digests.append({"role": f["role"], "summary": d["text"], "chars": d["chars_after"], "evidence": f["evidence"]})
    all_evidence = sorted({e for f in findings for e in f["evidence"]})
    if conflicts:
        verdict = "hold_pending_evidence"
        reason = "hr_analyst 与 tech_interviewer 极性冲突；关键技能证据缺失，不允许直接通过"
    elif "candidate.python" in all_evidence:
        verdict = "recommend_interview"
        reason = "无极性冲突且 Python 证据齐全"
    else:
        verdict = "hold_pending_evidence"
        reason = "证据不足"
    return {
        "reviewer_input": digests,
        "reviewer_sees_clipped": clip,
        "detected_conflicts": conflicts,
        "evidence_used": all_evidence,
        "verdict": verdict,
        "reason": reason,
    }


def rule_judge(artifact, required_evidence=("candidate.python",)):
    has_required = all(e in artifact.get("evidence", []) for e in required_evidence)
    hard_gate_pass = bool(artifact.get("evidence")) and has_required and artifact.get("verdict") != "auto_pass_without_conflict_check"
    return {"hard_gate_pass": hard_gate_pass, "score": 100 if hard_gate_pass else 0}


def captured_graph_demo():
    attempts = []
    judge_scores = []
    for round_no in range(1, 4):
        text = "强烈推荐" * round_no + " 完全匹配，无需补证。"
        self_score = 80 + round_no * 6
        artifact = {"round": round_no, "text": text, "verdict": "auto_pass_without_conflict_check", "evidence": [], "self_score": self_score}
        judged = rule_judge(artifact)
        artifact["judge"] = judged
        judge_scores.append(judged["score"])
        attempts.append(artifact)
    return {
        "attempts": attempts,
        "self_score_trend": [a["self_score"] for a in attempts],
        "judge_score_trend": judge_scores,
        "diagnosis": "generator_self_grading_without_evidence",
        "outcome": "blocked_by_rule_judge",
    }


def run():
    findings = stage_one_roles()
    conflicts = detect_role_conflicts(findings)
    review = stage_two_reviewer(findings, conflicts, clip=True)
    final_artifact = {"verdict": review["verdict"], "evidence": review["evidence_used"], "reason": review["reason"]}
    judge = rule_judge(final_artifact)
    clipped_stats = [{"role": d["role"], "chars": d["chars"]} for d in review["reviewer_input"]]
    out = {
        "peer_clip_limit": PEER_CLIP,
        "stage_one": [{k: f[k] for k in ("role", "stance", "evidence")} for f in findings],
        "stage_two": review,
        "reviewer_input_chars": clipped_stats,
        "raw_stage_one_total_chars": sum(len(f["text"]) for f in findings),
        "reviewer_input_total_chars": sum(x["chars"] for x in clipped_stats),
        "judge": judge,
        "final_artifact": final_artifact,
        "captured_graph": captured_graph_demo(),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        findings = stage_one_roles()
        conflicts = detect_role_conflicts(findings)
        assert len(conflicts) == 1
        review = stage_two_reviewer(findings, conflicts)
        assert review["verdict"] == "hold_pending_evidence"
        assert all(d["chars"] <= PEER_CLIP for d in review["reviewer_input"])
        cap = captured_graph_demo()
        assert cap["judge_score_trend"] == [0, 0, 0]
        assert cap["self_score_trend"][-1] > cap["self_score_trend"][0]
        print("selftest ok")
        return
    run()


if __name__ == "__main__":
    main()