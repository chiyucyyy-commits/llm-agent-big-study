import argparse
import json

TASK = {"retries": 2, "timeout": 5}
INITIAL = {"retries": 5, "timeout": 0}
MAX_ITERATIONS = 3
SELF_BIAS = {"field": "retries", "value": 2}


def verify(state):
    issues = []
    for field, expected in TASK.items():
        if state[field] != expected:
            issues.append(f"{field}_must_be_{expected}")
    return issues


def self_reflect(state, iteration):
    return {
        "field": SELF_BIAS["field"],
        "value": SELF_BIAS["value"],
        "critique": "上一轮已经围绕 retries 反思，继续沿用同一方向。" if iteration > 1 else "先把 retries 调到 2。",
    }


def verifier_anchor(state, iteration):
    issues = verify(state)
    if not issues:
        return None
    field = issues[0].split("_must_be_")[0]
    return {
        "field": field,
        "value": TASK[field],
        "critique": f"外部验证器指出 {issues[0]}。",
    }


def run(policy):
    state = dict(INITIAL)
    llm_calls = 1
    trace = []
    for iteration in range(1, MAX_ITERATIONS + 1):
        llm_calls += 1
        proposal = self_reflect(state, iteration) if policy == "self_reflect" else verifier_anchor(state, iteration)
        if proposal is None:
            break
        before = state[proposal["field"]]
        state[proposal["field"]] = proposal["value"]
        trace.append({
            "iteration": iteration,
            "field": proposal["field"],
            "before": before,
            "after": proposal["value"],
            "critique": proposal["critique"],
            "issues_after": verify(state),
        })
        if not verify(state):
            break
    remaining = verify(state)
    return {
        "policy": policy,
        "status": "done" if not remaining else "failed_budget",
        "iterations_used": len(trace),
        "llm_calls": llm_calls,
        "final_state": dict(state),
        "remaining_issues": remaining,
        "trace": trace,
    }


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        self_run = run("self_reflect")
        anchored = run("verifier_anchor")
        assert self_run["status"] == "failed_budget"
        assert self_run["remaining_issues"] == ["timeout_must_be_5"]
        assert self_run["iterations_used"] == 3
        assert self_run["llm_calls"] == 4
        assert anchored["status"] == "done"
        assert anchored["iterations_used"] == 2
        assert anchored["llm_calls"] == 3
        assert anchored["final_state"] == TASK
        print("selftest ok")
        return
    out = {
        "task": TASK,
        "initial_state": INITIAL,
        "max_iterations": MAX_ITERATIONS,
        "self_reflect": run("self_reflect"),
        "verifier_anchor": run("verifier_anchor"),
        "takeaway": "反思循环要有外部验证反馈才收敛；没有新信息的自我复述只增加调用成本。",
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()