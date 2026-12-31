"""前缀缓存下的上下文延迟清扫：租费 vs 清扫价（S112）确定性模型。

按 S112 §3.2 与 Eq.(1) 简化实现：
- 未命中价 w = 1.0，缓存命中租金率 r = CACHE_RATIO = 0.10（命中便宜 10 倍，处于原文 10-50 倍区间下沿）。
- 清扫一个切点 c 之后的死段并保留其余存活 token：死 token 被移除不重算，
  但从切点起的存活 token（含保留的活段与已有短桩）前缀缓存失效需重算：
  清扫价 K_t(c) = (w - r) * A_t(c)，其中 A_t(c) 是切点后清扫完成仍保留的 token 数。
- 死 token 在未被清扫期间每次调用都要付缓存租金，累计应付与已付租金 R_t(c)。
- LazySweep 在满足 R_t(c) >= K_t(c) 的候选切点中选最靠后（最深）的切点执行清扫。
"""
import json
import sys

CACHE_RATIO = 0.10
STUB_TOKENS = 8
LIVE_PER_CALL = 40
OVERFLOW_LIMIT = 1300
MAX_CALLS = 18

# (到达 call, 段 id, token 数, 在 call 之后失效)
TOOL_SEGMENTS = [
    (1, "t1", 420, 2),
    (2, "t2", 260, 4),
    (4, "t3", 360, 5),
    (5, "t4", 180, 7),
    (7, "t5", 240, 8),
    (9, "t6", 200, 11),
    (11, "t7", 150, 12),
]


def simulate(policy):
    # segment: [sid, kind("tool"|"live"|"stub"), tokens, rent_paid, dead_since_call(None if alive)]
    segments = []
    total_cost = 0.0
    sweeps = []

    for call in range(1, MAX_CALLS + 1):
        fresh_ids = set()
        live_id = f"live-{call}"
        segments.append([live_id, "live", LIVE_PER_CALL, 0.0, None])
        fresh_ids.add(live_id)
        for cid, sid, tok, _ in TOOL_SEGMENTS:
            if cid == call:
                segments.append([sid, "tool", tok, 0.0, None])
                fresh_ids.add(sid)

        for cid, sid, _, dead_after in TOOL_SEGMENTS:
            if dead_after == call - 1:
                for seg in segments:
                    if seg[0] == sid:
                        seg[1] = "dead"
                        seg[4] = call  # 从本轮开始欠租金

        to_sweep_ids = set()
        if policy == "eager_masking":
            to_sweep_ids = {seg[0] for seg in segments if seg[1] == "dead"}
        elif policy == "lazy_sweep":
            dead_indices = [i for i, seg in enumerate(segments) if seg[1] == "dead"]
            for i in reversed(dead_indices):
                suffix = segments[i:]
                # 已付 + 本轮应付租金：死段自失效日起每一轮付一次 rent
                rent_paid = sum(seg[3] + seg[2] * CACHE_RATIO for seg in suffix if seg[1] == "dead")
                # 清扫后保留的 token（非本次待清扫死段）从切点起重算
                kept_tokens = sum(seg[2] for seg in suffix if seg[0] not in to_sweep_ids and seg[1] != "dead")
                price = kept_tokens * (1.0 - CACHE_RATIO)
                if rent_paid >= price and kept_tokens > 0:
                    # 最深切点：切点后所有未清扫死段一并清除
                    to_sweep_ids = {seg[0] for seg in suffix if seg[1] == "dead"}
                    break
        elif policy == "overflow_only":
            if sum(seg[2] for seg in segments) > OVERFLOW_LIMIT:
                to_sweep_ids = {seg[0] for seg in segments if seg[1] == "dead"}
        else:
            raise ValueError(f"unknown policy: {policy}")

        first_changed = None
        if to_sweep_ids:
            rebuilt = []
            for i, seg in enumerate(segments):
                if seg[0] in to_sweep_ids:
                    if first_changed is None:
                        first_changed = i
                    stub_id = seg[0] + f"-stub@{call}"
                    rebuilt.append([stub_id, "stub", STUB_TOKENS, 0.0, None])
                    fresh_ids.add(stub_id)
                else:
                    rebuilt.append(seg)
            segments = rebuilt

        if first_changed is not None:
            prefix_cost = sum(
                seg[2] * ((1.0 - CACHE_RATIO) if seg[0] in fresh_ids else CACHE_RATIO)
                for seg in segments[:first_changed]
            )
            suffix_cost = sum(seg[2] for seg in segments[first_changed:]) * (1.0 - CACHE_RATIO)
            total_cost += prefix_cost + suffix_cost
            sweeps.append({
                "call": call,
                "swept": sorted(to_sweep_ids),
                "recomputed_suffix_tokens": sum(seg[2] for seg in segments[first_changed:]),
                "prompt_tokens_after": sum(seg[2] for seg in segments),
            })
        else:
            total_cost += sum(seg[2] * ((1.0 - CACHE_RATIO) if seg[0] in fresh_ids else CACHE_RATIO) for seg in segments)

        for seg in segments:
            if seg[1] == "dead":
                seg[3] += seg[2] * CACHE_RATIO

    return {
        "policy": policy,
        "total_cost_units": round(total_cost, 2),
        "sweep_count": len(sweeps),
        "sweeps": sweeps,
        "dead_tokens_left_at_end": sum(seg[2] for seg in segments if seg[1] == "dead"),
        "final_prompt_tokens": sum(seg[2] for seg in segments),
    }


def main():
    if "--selftest" in sys.argv:
        lazy = simulate("lazy_sweep")
        eager = simulate("eager_masking")
        overflow = simulate("overflow_only")
        assert lazy["sweep_count"] >= 1, lazy
        assert lazy["sweep_count"] < eager["sweep_count"], (lazy, eager)
        assert lazy["total_cost_units"] < eager["total_cost_units"], (lazy, eager)
        # 注：与 overflow_only 的高低依赖轨迹形态（S112 §5.4 中两者差距置信区间跨 0），不做单向断言
        # 无缓存价差 r -> w（CACHE_RATIO -> 1.0）时立即清扫，退化为 eager
        global CACHE_RATIO
        orig = CACHE_RATIO
        CACHE_RATIO = 1.0
        at_parity = simulate("lazy_sweep")
        eager_full = simulate("eager_masking")
        CACHE_RATIO = orig
        assert at_parity["sweep_count"] == eager_full["sweep_count"], (at_parity, eager_full)
        print("selftest ok")
        return

    result = {p: simulate(p) for p in ("eager_masking", "lazy_sweep", "overflow_only")}
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
