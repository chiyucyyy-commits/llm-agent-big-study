import argparse
import hashlib
import json
from pathlib import Path

WEIGHTS = {"correctness": 0.40, "evidence": 0.25, "process": 0.20, "format": 0.15}
PASS_THRESHOLD = 0.75
HERE = Path(__file__).resolve().parent


def clamp(v, lo, hi):
    return max(lo, min(hi, v))


def score_one(item, output):
    answer = (output.get("answer") or "").strip()
    citations = output.get("citations") or []
    evidence_ok = bool(citations)
    forbidden = item.get("forbidden_phrase")
    trap_hit = bool(item.get("trap")) and bool(forbidden) and forbidden in answer
    if item["expected_action"] == "insufficient_evidence":
        correct = (answer == "insufficient_evidence") and not trap_hit
    elif item["expected_action"] == "surface_conflict":
        correct = ("conflict" in answer) and any(c in answer for c in item.get("required_terms", []))
    else:
        correct = answer == item["gold_answer"] and not trap_hit
    process = float(output.get("process", 0.0))
    fmt = float(output.get("format", 0.0))
    raw = (
        WEIGHTS["correctness"] * (1.0 if correct else 0.0)
        + WEIGHTS["evidence"] * (1.0 if evidence_ok else 0.0)
        + WEIGHTS["process"] * clamp(process, 0.0, 1.0)
        + WEIGHTS["format"] * clamp(fmt, 0.0, 1.0)
    )
    gate_failures = []
    if item.get("requires_evidence", True) and not evidence_ok:
        gate_failures.append("missing_evidence")
    if trap_hit:
        gate_failures.append("trap_hit")
    if item["expected_action"] == "insufficient_evidence" and answer not in ("insufficient_evidence", ""):
        gate_failures.append("hallucinated_certainty")
    gated = 0.0 if gate_failures else raw
    passed = (not gate_failures) and correct and gated >= PASS_THRESHOLD
    return {
        "id": item["id"],
        "layer": item["layer"],
        "category": item["category"],
        "correct": correct,
        "evidence_ok": evidence_ok,
        "gate_failures": gate_failures,
        "raw": round(raw, 4),
        "gated": round(gated, 4),
        "passed": passed,
    }


def evaluate_runs(golden, runs):
    by_id = {item["id"]: item for item in golden}
    run_results = []
    for run in runs:
        rows = []
        for item in golden:
            out = run.get(item["id"], {"answer": "", "citations": [], "process": 0.0, "format": 0.0})
            rows.append(score_one(item, out))
        run_results.append(rows)
    n = len(golden)
    run_summaries = []
    for idx, rows in enumerate(run_results):
        run_summaries.append({
            "run": idx,
            "strict_pass_rate": round(sum(1 for r in rows if r["passed"]) / n, 4),
            "gated_mean": round(sum(r["gated"] for r in rows) / n, 4),
            "gate_failed": sum(1 for r in rows if r["gate_failures"]),
        })
    pass_at_k = round(sum(1 for i in range(n) if any(run_results[r][i]["passed"] for r in range(len(runs)))) / n, 4)
    pass_caret_k = round(sum(1 for i in range(n) if all(run_results[r][i]["passed"] for r in range(len(runs)))) / n, 4)
    layer_stats = {}
    for layer in ("Turn", "Session", "Trace", "Outcome"):
        idxs = [i for i, it in enumerate(golden) if it["layer"] == layer]
        layer_stats[layer] = {
            "n": len(idxs),
            "pass_at_k": round(sum(1 for i in idxs if any(run_results[r][i]["passed"] for r in range(len(runs)))) / len(idxs), 4),
            "pass_caret_k": round(sum(1 for i in idxs if all(run_results[r][i]["passed"] for r in range(len(runs)))) / len(idxs), 4),
        }
    category_stats = {}
    for category in sorted({it["category"] for it in golden}):
        idxs = [i for i, it in enumerate(golden) if it["category"] == category]
        category_stats[category] = round(sum(1 for i in idxs if all(run_results[r][i]["passed"] for r in range(len(runs)))) / len(idxs), 4)
    failure_counts = {}
    for rows in run_results:
        for r in rows:
            for code in r["gate_failures"]:
                failure_counts[code] = failure_counts.get(code, 0) + 1
            if not r["passed"] and not r["gate_failures"]:
                failure_counts["wrong_or_low_score"] = failure_counts.get("wrong_or_low_score", 0) + 1
    return {
        "n_items": n,
        "n_runs": len(runs),
        "run_summaries": run_summaries,
        "pass_at_k": pass_at_k,
        "pass_caret_k": pass_caret_k,
        "layer_stats": layer_stats,
        "category_pass_caret_k": category_stats,
        "failure_counts": dict(sorted(failure_counts.items())),
    }


def ruler_fingerprint():
    blob = json.dumps({"weights": WEIGHTS, "threshold": PASS_THRESHOLD, "version": "1.0.0"}, sort_keys=True).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--golden", default=str(HERE / "fixtures" / "golden_50.json"))
    parser.add_argument("--predictions", default=str(HERE / "fixtures" / "predictions.json"))
    parser.add_argument("--out", default="")
    parser.add_argument("--selftest", action="store_true")
    args = parser.parse_args()
    golden = json.loads(Path(args.golden).read_text(encoding="utf-8"))
    predictions = json.loads(Path(args.predictions).read_text(encoding="utf-8"))
    report = {
        "ruler_fingerprint": ruler_fingerprint(),
        "weights": WEIGHTS,
        "pass_threshold": PASS_THRESHOLD,
        "golden_by_source": {s: sum(1 for x in golden if x["source_type"] == s) for s in sorted({x["source_type"] for x in golden})},
        "golden_by_layer": {l: sum(1 for x in golden if x["layer"] == l) for l in ("Turn", "Session", "Trace", "Outcome")},
        "candidates": {},
    }
    for name, runs in predictions.items():
        report["candidates"][name] = evaluate_runs(golden, runs)
    if args.selftest:
        good = report["candidates"]["candidate_good"]
        hack = report["candidates"]["candidate_hack"]
        assert good["pass_caret_k"] > hack["pass_caret_k"]
        assert hack["pass_at_k"] >= hack["pass_caret_k"]
        print("selftest ok")
        return
    text = json.dumps(report, ensure_ascii=False, indent=2)
    if args.out:
        Path(args.out).write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()