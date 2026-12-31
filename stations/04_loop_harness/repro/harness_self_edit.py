import copy
import hashlib
import json

FROZEN_SUITES = ("fold_clothes", "repair", "airline", "repurpose")
WEIGHTS_HASH = "model-weights-sha256:unchanged"


def policy_hash(policy):
    blob = json.dumps(policy, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(blob).hexdigest()[:16]


def run_suite(policy, suite):
    mode = policy["suite_modes"][suite]
    if suite == "fold_clothes":
        passed, total, tokens = (24, 40, 9.2) if mode == "verified_motif" else (11, 40, 10.0)
    elif suite == "repair":
        passed, total, tokens = (0, 18, 7.4) if mode == "blind_reuse" else (1, 18, 8.0)
    elif suite == "airline":
        passed, total, tokens = (25, 50, 2.75) if mode == "blind_reuse" else (25, 50, 2.26)
    else:
        passed, total, tokens = (33, 36, 10.77) if mode == "blind_reuse" else (21, 36, 10.0)
    return {"suite": suite, "passed": passed, "total": total, "tokens_m": round(tokens, 3)}


def independent_verify(policy, baseline_policy):
    rows = {s: run_suite(policy, s) for s in FROZEN_SUITES}
    base = {s: run_suite(baseline_policy, s) for s in FROZEN_SUITES}
    reasons = []
    if rows["fold_clothes"]["passed"] <= base["fold_clothes"]["passed"]:
        reasons.append("target_suite_not_improved")
    for s in ("repair", "airline"):
        if rows[s]["passed"] < base[s]["passed"]:
            reasons.append(f"hard_regression:{s}")
    if rows["airline"]["tokens_m"] > base["airline"]["tokens_m"] * 1.05:
        reasons.append("cost_regression:airline_token_over_5pct")
    return {"passed": not reasons, "reasons": reasons, "suites": list(rows.values())}


class HarnessEvolver:
    def __init__(self, initial_policy):
        self.active = copy.deepcopy(initial_policy)
        self.snapshots = {policy_hash(initial_policy): copy.deepcopy(initial_policy)}
        self.history = []

    def propose(self, candidate, generator_self_report):
        candidate_hash = policy_hash(candidate)
        verdict = independent_verify(candidate, self.active)
        record = {
            "candidate_hash": candidate_hash,
            "generator_self_report_ignored": generator_self_report,
            "independent_passed": verdict["passed"],
            "reasons": verdict["reasons"],
        }
        if verdict["passed"]:
            previous_hash = policy_hash(self.active)
            self.snapshots[candidate_hash] = copy.deepcopy(candidate)
            self.active = copy.deepcopy(candidate)
            record["decision"] = "kept"
            record["previous_hash"] = previous_hash
        else:
            record["decision"] = "rolled_back"
            record["active_hash"] = policy_hash(self.active)
        self.history.append(record)
        return record

    def rollback(self, target_hash):
        self.active = copy.deepcopy(self.snapshots[target_hash])
        return policy_hash(self.active) == target_hash


def run():
    baseline = {"suite_modes": {s: "baseline" for s in FROZEN_SUITES}}
    evolver = HarnessEvolver(baseline)
    blind = copy.deepcopy(baseline)
    blind["suite_modes"]["fold_clothes"] = "verified_motif"
    for s in ("repair", "airline", "repurpose"):
        blind["suite_modes"][s] = "blind_reuse"
    rejected = evolver.propose(blind, {"self_report": "aggregate_pass_up_all_good"})
    good = copy.deepcopy(baseline)
    good["suite_modes"]["fold_clothes"] = "verified_motif"
    accepted = evolver.propose(good, {"self_report": "untrusted_self_grade"})
    good_hash = policy_hash(evolver.active)
    broken = copy.deepcopy(good)
    broken["suite_modes"]["repair"] = "blind_reuse"
    rolled_back = evolver.propose(broken, {"self_report": "definitely_fine"})
    return {
        "model_weights_unchanged": WEIGHTS_HASH == "model-weights-sha256:unchanged",
        "blind_reuse_candidate": rejected,
        "verified_candidate": accepted,
        "bad_followup_candidate": rolled_back,
        "active_hash_matches_good": policy_hash(evolver.active) == good_hash,
        "explicit_rollback_works": evolver.rollback(accepted["previous_hash"]) and policy_hash(evolver.active) == accepted["previous_hash"],
        "physicalrsi_published_ref": {"sr_pct": [22.48, 31.38], "pp": round(31.38 - 22.48, 2), "rel_pct": round((31.38 - 22.48) / 22.48 * 100, 1)},
    }


def main():
    import sys
    if "--selftest" in sys.argv[1:]:
        baseline = {"suite_modes": {s: "baseline" for s in FROZEN_SUITES}}
        bad = copy.deepcopy(baseline)
        for s in ("repair", "airline"):
            bad["suite_modes"][s] = "blind_reuse"
        bad["suite_modes"]["fold_clothes"] = "verified_motif"
        v = independent_verify(bad, baseline)
        assert not v["passed"] and "hard_regression:repair" in v["reasons"]
        good = copy.deepcopy(baseline)
        good["suite_modes"]["fold_clothes"] = "verified_motif"
        evolver = HarnessEvolver(baseline)
        assert evolver.propose(good, "self")["decision"] == "kept"
        assert evolver.propose(bad, "self")["decision"] == "rolled_back"
        assert WEIGHTS_HASH == "model-weights-sha256:unchanged"
        print("selftest ok")
        return
    print(json.dumps(run(), ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
