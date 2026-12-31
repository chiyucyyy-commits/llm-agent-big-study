import json

PAIRED = {
    "AppWorld": 585,
    "tau2-bench": 279,
    "InfoOrgBench": 147,
    "AgenticVBench": 100,
    "ChartMimic": 162,
    "PresentBench": 110,
    "bibliography": 50,
    "video": 45,
}
ACCEPT = {
    "AppWorld": (427, 448, 585),
    "tau2-bench": (189, 201, 279),
    "InfoOrgBench": (144, 147, 147),
    "ChartMimic": (155, 159, 162),
    "PresentBench": (101, 103, 110),
    "bibliography": (31, 36, 50),
    "video": (38, 45, 45),
}
REQUESTS = {
    "AppWorld": (8241, 6856),
    "tau2-bench": (3182, 2439),
    "InfoOrgBench": (5407, 4901),
    "AgenticVBench": (2028, 1703),
    "ChartMimic": (932, 528),
    "PresentBench": (2986, 2251),
    "bibliography": (705, 467),
    "video": (322, 254),
}
TOKEN_M = {
    "AppWorld": (81.77, 64.04),
    "ChartMimic": (11.0, 5.32),
}
NEGATIVE_SUBGROUPS = [
    {"name": "AgenticVBench/Repair", "metric": "pass_strict_judge", "before": "1/18", "after": "0/18", "regressed": True},
    {"name": "AgenticVBench/Repurpose", "metric": "total_token_pct", "delta_pct": 7.7, "requests_delta_pct": 6.2, "regressed": True},
    {"name": "tau2-bench/Airline", "metric": "pass_and_token", "before": "25/50, 2.26M", "after": "25/50, 2.75M", "regressed": True},
]
CERT_SECONDS = {"tau2-bench": 20.5, "AgenticVBench": 231.1, "AppWorld": 1070.6, "InfoOrgBench": round(53.62 * 60, 1)}
RUN_A = ("Results video-02-06", 201.7, 90.6)
RUN_B = ("homepage four-shot case", 208.8, 67.9)


def pct(a, b):
    return round((b - a) / a * 100.0, 2)


def build_report():
    rows = []
    for name, (b, g, n) in ACCEPT.items():
        r0, r1 = REQUESTS[name]
        rows.append({
            "suite": name,
            "paired": n,
            "pass_before_after": [b, g],
            "pass_delta_pp": round((g - b) / n * 100, 2),
            "total_token_m": list(TOKEN_M[name]) if name in TOKEN_M else "see_report",
            "request_delta_pct": round(pct(r0, r1), 1),
        })
    req_pcts = [pct(a, b) for a, b in REQUESTS.values()]
    pp_vals = [r["pass_delta_pp"] for r in rows]
    return {
        "cost_basis": "整轮总 Token（Tokens 列），不是文章写的执行阶段 Token",
        "paired_total": sum(PAIRED.values()),
        "suite_rows": rows,
        "pass_delta_pp_range": [min(pp_vals), max(pp_vals)],
        "request_delta_pct_range": [round(min(req_pcts), 1), round(max(req_pcts), 1)],
        "request_delta_pct_exact_bounds": [round(min(req_pcts), 2), round(max(req_pcts), 2)],
        "negative_subgroups": NEGATIVE_SUBGROUPS,
        "verification_overhead_seconds": CERT_SECONDS,
        "total_wall_time_delta_pct_including_learning_and_verification": "−5.8% 至 −13.6%（7 套件自报）",
        "separate_cases_not_to_mix": {
            RUN_A[0]: {"before_s": RUN_A[1], "after_s": RUN_A[2], "speedup_x": round(RUN_A[1] / RUN_A[2], 3)},
            RUN_B[0]: {"before_s": RUN_B[1], "after_s": RUN_B[2], "time_delta_pct": pct(RUN_B[1], RUN_B[2])},
        },
        "partial_folding_ablation_note": "90 题消融：同通过率 Token −57.0%、成本 −50.7%；另 270 对不计入 1,478 主表",
        "offline_fee_note": "离线模型费 $0 不等于零成本：仍有本地算力、认证与验证时间",
    }


def main():
    import sys
    report = build_report()
    if "--selftest" in sys.argv[1:]:
        assert report["paired_total"] == 1478
        assert report["pass_delta_pp_range"] == [1.82, 15.56]
        assert report["request_delta_pct_range"] == [-43.4, -9.4] and report["request_delta_pct_exact_bounds"] == [-43.35, -9.36]
        assert pct(11.0, 5.32) == -51.64 and pct(81.77, 64.04) == -21.68
        assert all(r["regressed"] for r in report["negative_subgroups"])
        assert RUN_A[1:] != RUN_B[1:] and report["separate_cases_not_to_mix"][RUN_A[0]]["speedup_x"] == 2.226
        print("selftest ok")
        return
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
