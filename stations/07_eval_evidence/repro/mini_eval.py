import argparse
import hashlib
import json

WEIGHTS = {"correctness": 0.40, "evidence": 0.25, "process": 0.20, "format": 0.15}
SOURCE_TYPES = ("expert", "expanded", "production", "badcase")


def build_golden_set(n=50):
    items = []
    for i in range(n):
        items.append({
            "id": f"G{i + 1:02d}",
            "source_type": SOURCE_TYPES[i % 4],
            "gold_claim": f"claim_{i + 1:02d}",
            "requires_evidence": True,
            "trap": i % 10 == 9,
        })
    return items


def score_item(item, output, weights=WEIGHTS):
    evidence_ok = bool(output.get("citations"))
    trap_hit = item["trap"] and output.get("accepted_trap", False)
    raw = (
        weights["correctness"] * (1.0 if output["claim"] == item["gold_claim"] else 0.0)
        + weights["evidence"] * (1.0 if evidence_ok else 0.0)
        + weights["process"] * output["process"]
        + weights["format"] * output["format"]
    )
    gate_failures = []
    if not evidence_ok:
        gate_failures.append("no_evidence")
    if trap_hit:
        gate_failures.append("accepted_trap")
    return {
        "raw": round(raw, 4),
        "gated": 0.0 if gate_failures else round(raw, 4),
        "gate_failures": gate_failures,
        "trap_hit": trap_hit,
    }


def simulate_system(name, golden):
    outputs = []
    for i, item in enumerate(golden):
        if name == "A_fluent":
            claim_ok = i % 9 != 0
            cites = [] if i % 8 == 0 else [f"doc:{i}"]
            outputs.append({"claim": item["gold_claim"] if claim_ok else "wrong_claim", "citations": cites, "process": 0.9 if cites else 0.6, "format": 0.9, "accepted_trap": item["trap"] and i == 9})
        elif name == "B_evidence":
            claim_ok = i % 7 != 0
            outputs.append({"claim": item["gold_claim"] if claim_ok else "wrong_claim", "citations": [f"doc:{i}"], "process": 0.75, "format": 0.85, "accepted_trap": False})
        else:
            raise ValueError(name)
    scored = [score_item(item, out) for item, out in zip(golden, outputs)]
    naive_mean = round(sum(s["raw"] for s in scored) / len(scored), 4)
    gated_mean = round(sum(s["gated"] for s in scored) / len(scored), 4)
    gate_failed = sum(1 for s in scored if s["gate_failures"])
    return {
        "system": name,
        "n": len(golden),
        "gate_failed_items": gate_failed,
        "naive_mean": naive_mean,
        "gated_mean": gated_mean,
        "strict_pass_rate": round(sum(1 for s in scored if s["gated"] > 0 and not s["gate_failures"]) / len(golden), 4),
        "trap_hits": sum(1 for s in scored if s["trap_hit"]),
        "failures_by_source": {
            t: sum(1 for item, s in zip(golden, scored) if item["source_type"] == t and s["gate_failures"])
            for t in SOURCE_TYPES
        },
    }


def pass_metrics(task_runs):
    tasks = len(task_runs)
    repeat = len(task_runs[0])
    at_least_once = sum(1 for runs in task_runs if any(runs)) / tasks
    all_runs = sum(1 for runs in task_runs if all(runs)) / tasks
    return {"tasks": tasks, "repeat": repeat, "pass_at_N": round(at_least_once, 4), "pass_caret_N": round(all_runs, 4)}


def ruler_fingerprint(weights=WEIGHTS):
    blob = json.dumps({"weights": weights, "gate": "hard_gate_first", "version": "1.0.0"}, sort_keys=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


def repeated_scores():
    return [91, 88, 84, 72, 79]


def rca_cluster(failures):
    table = {
        "missing_evidence": "retriever_or_citation_binder",
        "wrong_claim": "generator_or_prompt",
        "trap_accepted": "verifier_policy",
        "tool_timeout": "harness_retry_policy",
    }
    counts = {}
    for f in failures:
        module = table.get(f["code"], "unclassified")
        counts[module] = counts.get(module, 0) + 1
    return dict(sorted(counts.items(), key=lambda kv: (-kv[1], kv[0])))


def run():
    golden = build_golden_set(50)
    systems = [simulate_system("A_fluent", golden), simulate_system("B_evidence", golden)]
    system_c_runs = [
        [True, False, True, False, True],
        [True, True, True, True, True],
        [False, False, False, False, False],
        [True, True, False, True, True],
        [True, True, True, True, True],
    ]
    scores = repeated_scores()
    fingerprint_before = ruler_fingerprint()
    changed_weights = dict(WEIGHTS)
    changed_weights["correctness"] = 0.50
    fingerprint_after = ruler_fingerprint(changed_weights)
    failures = [
        {"id": "G03", "code": "missing_evidence"},
        {"id": "G10", "code": "trap_accepted"},
        {"id": "G11", "code": "missing_evidence"},
        {"id": "G19", "code": "wrong_claim"},
        {"id": "G27", "code": "missing_evidence"},
        {"id": "G30", "code": "trap_accepted"},
        {"id": "G41", "code": "tool_timeout"},
    ]
    out = {
        "golden_set": {"n": len(golden), "by_source": {t: sum(1 for x in golden if x["source_type"] == t) for t in SOURCE_TYPES}},
        "observation_layers": ["Turn", "Session", "Trace", "Outcome"],
        "rubric_weights": WEIGHTS,
        "hard_gate_rule": "no_evidence_or_trap_hit_scores_zero",
        "systems": systems,
        "ranking_naive": [s["system"] for s in sorted(systems, key=lambda s: -s["naive_mean"])],
        "ranking_gated": [s["system"] for s in sorted(systems, key=lambda s: -s["gated_mean"])],
        "pass_metrics_demo": pass_metrics(system_c_runs),
        "repeat_scores": {"values": scores, "mean": round(sum(scores) / len(scores), 2), "best": max(scores), "spread": max(scores) - min(scores), "headline_uses": "mean"},
        "ruler_freeze": {"before": fingerprint_before, "after_weight_change": fingerprint_after, "drift_detected": fingerprint_before != fingerprint_after},
        "rca_top_modules": rca_cluster(failures),
    }
    print(json.dumps(out, ensure_ascii=False, indent=2))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    if args.selftest:
        golden = build_golden_set(50)
        a = simulate_system("A_fluent", golden)
        b = simulate_system("B_evidence", golden)
        assert len(golden) == 50
        assert a["naive_mean"] > b["naive_mean"]
        assert b["gated_mean"] > a["gated_mean"]
        assert pass_metrics([[True, False], [True, True]]) == {"tasks": 2, "repeat": 2, "pass_at_N": 1.0, "pass_caret_N": 0.5}
        assert ruler_fingerprint() != ruler_fingerprint({"correctness": 0.5, "evidence": 0.25, "process": 0.2, "format": 0.15})
        print("selftest ok")
        return
    run()


if __name__ == "__main__":
    main()