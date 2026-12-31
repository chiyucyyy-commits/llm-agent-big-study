"""状态持有不等于状态核查：上下文记录与源真相（S109）确定性复现。

对照三种策略：
- record_only：信任本地 record 与摘要，不回读邮箱源。
- advice_only：提示词要求核查，但只偶尔执行（模拟 S109 的 30 次改错只纠正 1 次）。
- compact_and_check：定期压缩释放预算，并在每次行动前回读源事件核对 record。
"""
import json
import sys

SOURCE_EVENTS = [
    (1, "c1", 2, 5), (1, "c2", 1, 3), (1, "c3", 3, 2), (1, "c4", 2, 4),
    (2, "c1", 3, 6), (2, "c2", 2, 4), (2, "c3", 4, 3), (2, "c5", 1, 2),
    (3, "c2", 3, 5), (3, "c4", 3, 5), (3, "c5", 2, 3), (3, "c6", 1, 1),
]
INITIAL_RECORD = {"c1": (2, 5), "c2": (1, 3), "c3": (3, 2), "c4": (2, 4), "c5": (0, 0), "c6": (0, 0)}
BUDGET_CHARS = 260
HISTORY_PER_CALL = 95


def fold_truth(events_up_to_day):
    truth = {}
    for _, case_id, counter, rev in events_up_to_day:
        truth[case_id] = (counter, rev)
    return truth


def run_policy(mode):
    record = dict(INITIAL_RECORD)
    history_chars = 0
    seen_events = 0
    action_index = 0
    keep_misses = 0
    carry_wrong = 0
    source_checks = 0
    corrected_writes = 0
    peak_history = 0
    compaction_count = 0
    details = []

    for day in (1, 2, 3):
        todays = [e for e in SOURCE_EVENTS if e[0] == day]
        history_chars += HISTORY_PER_CALL
        peak_history = max(peak_history, history_chars)
        if mode == "compact_and_check" and history_chars > BUDGET_CHARS * 0.6:
            history_chars = 40
            compaction_count += 1

        if day == 2:
            # 模拟 S109 中模型写入/维护 record 时的值漂移
            record["c2"] = (record["c2"][0] + 5, record["c2"][1])
            record["c3"] = (record["c3"][0] + 3, record["c3"][1])

        truth = fold_truth(SOURCE_EVENTS[:seen_events + len(todays)])
        seen_events += len(todays)
        context_overflow = history_chars > BUDGET_CHARS

        for ev in todays:
            _, case_id, _, _ = ev
            action_index += 1
            if context_overflow and action_index % 2 == 0:
                keep_misses += 1
                details.append({"day": day, "case": case_id, "failure": "keep_miss_context_overflow"})
                continue

            proposed = record[case_id]
            check_this = False
            if mode == "compact_and_check":
                check_this = True
            elif mode == "advice_only":
                check_this = action_index in (1, 5)

            if check_this:
                source_checks += 1
                chosen = truth[case_id]
                if record[case_id] != chosen:
                    corrected_writes += 1
            else:
                chosen = proposed

            record[case_id] = chosen
            if chosen != truth[case_id]:
                carry_wrong += 1
                details.append({"day": day, "case": case_id, "failure": "carry_wrong_value", "emitted": chosen, "truth": truth[case_id]})

    return {
        "status": "ok" if (keep_misses == 0 and carry_wrong == 0) else "failed",
        "keep_misses": keep_misses,
        "carry_wrong": carry_wrong,
        "source_checks": source_checks,
        "corrected_writes": corrected_writes,
        "peak_history_chars": peak_history,
        "final_history_chars": history_chars,
        "compaction_count": compaction_count,
        "details": details,
    }


def main():
    if "--selftest" in sys.argv:
        out = {m: run_policy(m) for m in ("record_only", "advice_only", "compact_and_check")}
        assert out["record_only"]["keep_misses"] > 0 and out["record_only"]["carry_wrong"] > 0
        assert out["advice_only"]["carry_wrong"] < out["record_only"]["carry_wrong"]
        assert out["advice_only"]["carry_wrong"] > 0 and out["advice_only"]["keep_misses"] > 0
        assert out["compact_and_check"]["status"] == "ok"
        print("selftest ok")
        return

    result = {m: run_policy(m) for m in ("record_only", "advice_only", "compact_and_check")}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
