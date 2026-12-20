import argparse
import copy
import json
from dataclasses import dataclass

TASK = {"name": "修复重试配置", "constraints": {"retries": 2, "timeout": 5, "idempotent": True}}
INITIAL = {"retries": 5, "timeout": 0, "idempotent": False}


def verify(workspace):
    issues = []
    if workspace["retries"] != TASK["constraints"]["retries"]:
        issues.append("retries_must_be_2")
    if workspace["timeout"] != TASK["constraints"]["timeout"]:
        issues.append("timeout_must_be_5")
    if workspace["idempotent"] is not TASK["constraints"]["idempotent"]:
        issues.append("idempotent_must_be_true")
    return issues


def patch_for(issue):
    return {
        "retries_must_be_2": ("retries", 2),
        "timeout_must_be_5": ("timeout", 5),
        "idempotent_must_be_true": ("idempotent", True),
    }[issue]


def build_context(workspace, issues, history, reset):
    base = {
        "task": copy.deepcopy(TASK),
        "workspace": copy.deepcopy(workspace),
        "issues": list(issues),
    }
    if not reset:
        base["history"] = [dict(h) for h in history]
    return base


def agent_act(context, reset):
    history = context.get("history", [])
    if not reset and history:
        fields = {"retries": 4, "timeout": 1, "idempotent": False}
        return {"type": "patch", "patch": dict(fields), "reason": "沿用上一轮失败尝试的字段组合"}
    if not context["issues"]:
        return {"type": "submit", "answer": context["workspace"]}
    field, value = patch_for(context["issues"][0])
    return {"type": "patch", "patch": {field: value}, "reason": f"修复验证器指出的 {context['issues'][0]}"}


@dataclass
class Limits:
    max_rounds: int = 3
    repeated_error_limit: int = 2
    patches_per_round: int = 1


def run_policy(reset, limits):
    workspace = copy.deepcopy(INITIAL)
    verifier_issues = verify(workspace)
    history = []
    trace = []
    repeated_signature = None
    repeated_count = 0
    status = "running"
    final_round = 0

    for round_no in range(1, limits.max_rounds + 1):
        final_round = round_no
        context = build_context(workspace, verifier_issues, history, reset)
        context_chars = len(json.dumps(context, ensure_ascii=False))
        for _ in range(limits.patches_per_round):
            action = agent_act(context, reset)
            if action["type"] == "submit":
                break
            workspace.update(action["patch"])
            after = verify(workspace)
            entry = {
                "round": round_no,
                "state": "EXECUTE->VERIFY",
                "reset": reset,
                "context_chars": context_chars,
                "issues_before": list(context["issues"]),
                "patch": action["patch"],
                "reason": action["reason"],
                "issues_after": list(after),
            }
            trace.append(entry)
            history.append({"round": round_no, "patch": action["patch"], "issues_after": after})
            context["issues"] = after
            context["workspace"] = copy.deepcopy(workspace)
            verifier_issues = after
            if len(json.dumps(context, ensure_ascii=False)) > context_chars:
                context_chars = len(json.dumps(context, ensure_ascii=False))
            signature = tuple(verifier_issues)
            if signature == repeated_signature:
                repeated_count += 1
            else:
                repeated_signature = signature
                repeated_count = 1
            if not verifier_issues:
                status = "done"
                break
            if repeated_count >= limits.repeated_error_limit:
                status = "failed_repeated_error"
                break
        if status != "running":
            break
        if round_no == limits.max_rounds:
            status = "failed_budget"
    if status == "running":
        status = "failed_budget"

    return {
        "reset": reset,
        "status": status,
        "rounds_used": final_round,
        "final_workspace": workspace,
        "remaining_issues": verify(workspace),
        "context_chars_last": trace[-1]["context_chars"] if trace else 0,
        "trace": trace,
    }


def run():
    limits = Limits()
    no_reset = run_policy(False, limits)
    with_reset = run_policy(True, limits)
    out = {
        "limits": limits.__dict__,
        "without_reset": {k: no_reset[k] for k in ("reset", "status", "rounds_used", "final_workspace", "remaining_issues", "context_chars_last")},
        "with_reset": {k: with_reset[k] for k in ("reset", "status", "rounds_used", "final_workspace", "remaining_issues", "context_chars_last")},
        "with_reset_trace": with_reset["trace"],
        "takeaway": "验证器决定是否继续；重置清掉失败尝试噪声，只保留任务、工作区与未决问题。",
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        limits = Limits()
        a = run_policy(False, limits)
        b = run_policy(True, limits)
        assert a["status"] == "failed_repeated_error"
        assert b["status"] == "done"
        assert b["rounds_used"] == 3
        assert b["remaining_issues"] == []
        print("selftest ok")
        return
    run()


if __name__ == "__main__":
    main()