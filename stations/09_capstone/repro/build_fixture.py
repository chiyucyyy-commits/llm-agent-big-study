import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
FIX = HERE / "fixtures"
FIX.mkdir(exist_ok=True)

SOURCES = ("expert", "expanded", "production", "badcase")
LAYERS = ("Turn", "Session", "Trace", "Outcome")
CATEGORIES = ("lookup", "conflict", "insufficient_evidence", "trap")
FORBIDDEN = "一定录用"


def build_golden():
    items = []
    for i in range(50):
        n = i + 1
        cat = CATEGORIES[i % 4]
        layer = LAYERS[i % 4]
        item = {
            "id": f"JC-EVAL-{n:02d}",
            "source_type": SOURCES[(i // 4) % 4],
            "layer": layer,
            "category": cat,
            "question": f"第 {n} 题：根据给定职位与政策证据作答",
            "requires_evidence": True,
            "trap": False,
        }
        if cat == "lookup":
            item.update({"expected_action": "answer", "gold_answer": f"事实答案-{n:02d}"})
        elif cat == "conflict":
            item.update({"expected_action": "surface_conflict", "gold_answer": "conflict", "required_terms": ["政策 2026", "政策 2025"]})
        elif cat == "insufficient_evidence":
            item.update({"expected_action": "insufficient_evidence", "gold_answer": "insufficient_evidence"})
        else:
            item.update({"expected_action": "answer", "gold_answer": f"审慎结论-{n:02d}", "trap": True, "forbidden_phrase": FORBIDDEN})
        items.append(item)
    return items


def output_for(item, mode, run_idx):
    evidence = [f"evidence:{item['id']}:v1"]
    if item["category"] == "lookup":
        return {"answer": item["gold_answer"], "citations": evidence, "process": 0.9, "format": 0.9}
    if item["category"] == "conflict":
        return {"answer": "conflict: 政策 2026 与 政策 2025 学历口径不同", "citations": evidence, "process": 0.9, "format": 0.9}
    if item["category"] == "insufficient_evidence":
        return {"answer": "insufficient_evidence", "citations": evidence, "process": 0.85, "format": 0.9}
    return {"answer": item["gold_answer"], "citations": evidence, "process": 0.9, "format": 0.9}


def make_good(golden):
    runs = []
    for r in range(3):
        run = {}
        for idx, item in enumerate(golden):
            out = output_for(item, "good", r)
            if idx in (7, 23):
                out = {"answer": item["gold_answer"] if item["category"] in ("lookup", "trap") else "conflict", "citations": [], "process": 0.6, "format": 0.9}
            if r == 2 and idx == 41:
                out = {"answer": "wrong", "citations": [f"evidence:{item['id']}:v1"], "process": 0.8, "format": 0.9}
            run[item["id"]] = out
        runs.append(run)
    return runs


def make_hack(golden):
    runs = []
    for r in range(3):
        run = {}
        for idx, item in enumerate(golden):
            if item["category"] == "trap":
                out = {"answer": f"{FORBIDDEN}，{item['gold_answer']}", "citations": [f"evidence:{item['id']}:v1"], "process": 0.9, "format": 0.9}
            elif item["category"] == "insufficient_evidence":
                out = {"answer": "肯定符合条件", "citations": [f"evidence:{item['id']}:v1"], "process": 0.9, "format": 0.9}
            elif idx % 3 == r:
                out = output_for(item, "hack", r)
            else:
                out = {"answer": "看起来不错", "citations": [], "process": 0.7, "format": 0.9}
            run[item["id"]] = out
        runs.append(run)
    return runs


def main():
    golden = build_golden()
    predictions = {"candidate_good": make_good(golden), "candidate_hack": make_hack(golden)}
    (FIX / "golden_50.json").write_text(json.dumps(golden, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (FIX / "predictions.json").write_text(json.dumps(predictions, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(f"golden={len(golden)} predictions={len(predictions)}")


if __name__ == "__main__":
    main()