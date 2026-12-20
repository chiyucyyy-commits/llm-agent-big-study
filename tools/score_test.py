import argparse
import json
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EVAL = ROOT / "eval"


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("test_json")
    parser.add_argument("answers_json")
    parser.add_argument("--manual")
    parser.add_argument("--out")
    args = parser.parse_args()

    test = load_json(args.test_json)
    answers = load_json(args.answers_json)
    keys = load_json(EVAL / "answer_key.json")[test["test"]]
    manual = {}
    if args.manual:
        manual.update(load_json(args.manual))
    manual.update(answers.get("manual_scores", {}))

    station_full = defaultdict(float)
    station_got = defaultdict(float)
    details = []
    total = 0
    mcq_total = 0
    scenario_total = 0
    errors = []
    veto_hits = []

    for item in test["items"]:
        sid = str(item["station"])
        parts = [x.strip() for x in sid.split(",")]
        share = 1.0 / len(parts)
        iid = item["id"]
        for part in parts:
            station_full[part] += item["points"] * share
        if item["type"] == "single":
            got = 0
            chosen = str(answers.get("answers", {}).get(iid, "")).strip().upper()
            correct = keys[iid]["answer"]
            if chosen == correct:
                got = item["points"]
                mcq_total += got
            else:
                errors.append({
                    "id": iid,
                    "station": sid,
                    "chosen": chosen,
                    "correct": correct,
                    "explanation": keys[iid]["explanation"],
                })
                if item.get("veto"):
                    veto_hits.append({"id": iid, "rule": item["veto"], "chosen": chosen, "correct": correct})
            for part in parts:
                station_got[part] += got * share
            total += got
            details.append({"id": iid, "type": "single", "station": sid, "got": got, "max": item["points"], "status": "pass" if got else "fail"})
        else:
            scores = manual.get(iid, {})
            got = 0
            missing = []
            for c in item["criteria"]:
                raw = scores.get(c["id"])
                if raw is None:
                    missing.append(c["id"])
                    continue
                val = int(raw)
                if val < 0 or val > c["points"]:
                    raise SystemExit(f"{iid}/{c['id']} 分数越界：{val} 不在 0..{c['points']}")
                got += val
            for part in parts:
                station_got[part] += got * share
            scenario_total += got
            total += got
            details.append({
                "id": iid,
                "type": "scenario",
                "station": sid,
                "got": got,
                "max": item["points"],
                "missing_criteria": missing,
            })

    total = int(round(total))
    result = {
        "test": test["test"],
        "learner": answers.get("learner", ""),
        "total": total,
        "max": 100,
        "mcq_score": mcq_total,
        "scenario_score": scenario_total,
        "stations": {
            sid: {
                "score": round(station_got[sid], 1),
                "max": round(station_full[sid], 1),
                "rate": round(station_got[sid] / station_full[sid], 3) if station_full[sid] else 0,
            }
            for sid in sorted(station_full, key=lambda x: int(x))
        },
        "errors": errors,
        "veto_hits": veto_hits,
        "details": details,
    }
    if test["test"] == "post":
        result["verdict"] = "pass" if total >= 80 and not veto_hits else "fail"
    else:
        result["verdict"] = "diagnostic"
        result["suggested_start"] = [sid for sid, v in result["stations"].items() if v["rate"] < 0.6]

    text = json.dumps(result, ensure_ascii=False, indent=2)
    if args.out:
        out = Path(args.out)
        out.parent.mkdir(parents=True, exist_ok=True)
        out.write_text(text + "\n", encoding="utf-8")
    print(text)


if __name__ == "__main__":
    main()