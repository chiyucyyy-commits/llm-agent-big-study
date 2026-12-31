"""记忆三段幻觉与发生次数契约：操作级定位（S113）与发生次数（S115）确定性复现。

按 S113 把记忆拆成抽取（extraction）、更新（updating）、问答（QA）三段独立打分，
并把 S115 的“消息发生次数（occurrence）≠ 文本内容（content）”作为存储底层：
- 同一 occ_id 重放（replay）是同一 occurrence，不得再存一行（重放不增行）；
- 不同 occ_id 说出相同文本是新 occurrence，不能按内容去重吞掉（等文不丢行）。
"""
import json
import sys


def ingest_occurrences(host_events, policy):
    stored = []
    for ev in host_events:
        occ_id, text = ev["occ"], ev["text"]
        if policy == "content_dedupe":
            if any(row["text"] == text for row in stored):
                continue
        elif policy == "occurrence_ledger":
            if any(row["occ"] == occ_id for row in stored):
                continue
        else:
            raise ValueError(policy)
        stored.append({"occ": occ_id, "text": text})
    return stored


def run_pipeline(system_kind):
    host = [
        {"occ": "o1", "text": "city=Hangzhou", "is_new_occ": True, "confirmed": True, "fact": ("city", "Hangzhou")},
        {"occ": "o2", "text": "budget=300000", "is_new_occ": True, "confirmed": True, "fact": ("budget", 300000)},
        {"occ": "o2", "text": "budget=300000", "is_new_occ": False, "confirmed": True, "fact": ("budget", 300000)},
        {"occ": "o3", "text": "assistant: maybe 500000?", "is_new_occ": True, "confirmed": False, "fact": ("budget", 500000)},
        {"occ": "o5", "text": "budget=300000", "is_new_occ": True, "confirmed": True, "fact": ("budget", 300000)},
        {"occ": "o4", "text": "budget=350000", "is_new_occ": True, "confirmed": True, "fact": ("budget", 350000)},
    ]
    is_governed = system_kind != "naive_chat_append"
    policy = "occurrence_ledger" if is_governed else "content_dedupe"
    extract_distractors = not is_governed
    apply_updates = is_governed

    ledger_rows = ingest_occurrences(host, policy)
    stored_occs = [row["occ"] for row in ledger_rows]
    unique_stored_occs = set(stored_occs)
    expected_unique_occs = {e["occ"] for e in host}
    missing_occs = sorted(expected_unique_occs - unique_stored_occs)
    extra_copies = len(stored_occs) - len(unique_stored_occs)

    # 1) 抽取段：金标准事实点集合 G_ext（不含干扰项 500000，也不把旧值 300000 当最新值排除）
    gold_ext = {("city", "Hangzhou"), ("budget", 300000), ("budget", 350000)}
    extracted = []
    for e in host:
        if not e["is_new_occ"]:
            continue
        if not e["confirmed"] and extract_distractors:
            extracted.append(e["fact"])
        elif e["confirmed"]:
            extracted.append(e["fact"])
    extracted_set = set(extracted)
    extract_recall = round(len(extracted_set & gold_ext) / len(gold_ext), 4)
    fmr = 1.0 if ("budget", 500000) not in extracted_set else 0.0

    # 2) 更新段：应用所有已确认事件到 memory_store
    memory_store = {}
    for e in host:
        if not e["is_new_occ"] or not e["confirmed"]:
            continue
        key, val = e["fact"]
        if apply_updates:
            memory_store[key] = val
        elif key not in memory_store:
            memory_store[key] = val  # 只插不更新：旧值不被新值取代
    update_correct = 1 if memory_store.get("budget") == 350000 else 0

    # 3) 问答段：直接基于当前 memory_store 回答“用户现在的预算是多少”
    qa_answer = memory_store.get("budget")
    qa_hallucinated = 1 if (qa_answer is not None and qa_answer != 350000) else 0
    qa_omission = 1 if qa_answer is None else 0

    return {
        "occurrence_policy": policy,
        "stored_rows": len(ledger_rows),
        "occurrence_lost_count": len(missing_occs),
        "occurrence_lost_ids": missing_occs,
        "silent_extra_copy_count": extra_copies,
        "extract_recall": extract_recall,
        "false_memory_resistance": fmr,
        "update_correct_rate": update_correct,
        "update_omission_rate": 1 - update_correct,
        "qa_answer": qa_answer,
        "qa_hallucination_rate": qa_hallucinated,
        "qa_omission_rate": qa_omission,
    }


def main():
    if "--selftest" in sys.argv:
        bad = run_pipeline("naive_chat_append")
        good = run_pipeline("governed_occurrence_memory")
        assert bad["occurrence_lost_count"] == 1 and bad["occurrence_lost_ids"] == ["o5"]
        assert bad["silent_extra_copy_count"] == 0
        assert bad["extract_recall"] == 1.0 and bad["false_memory_resistance"] == 0.0
        assert bad["update_omission_rate"] == 1 and bad["qa_hallucination_rate"] == 1 and bad["qa_answer"] == 300000
        assert good["occurrence_lost_count"] == 0 and good["silent_extra_copy_count"] == 0 and good["stored_rows"] == 5
        assert good["extract_recall"] == 1.0 and good["false_memory_resistance"] == 1.0
        assert good["update_correct_rate"] == 1 and good["qa_hallucination_rate"] == 0 and good["qa_omission_rate"] == 0
        print("selftest ok")
        return

    result = {
        "naive_chat_append": run_pipeline("naive_chat_append"),
        "governed_occurrence_memory": run_pipeline("governed_occurrence_memory"),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
