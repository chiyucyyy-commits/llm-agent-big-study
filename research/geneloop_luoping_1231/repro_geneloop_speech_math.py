"""2026-12-31 两篇文章（GeneLoop 效率自进化 / 罗平 GAIR 2026 演讲）数字离线复算。

纯标准库、离线可跑。`--selftest` 时断言全过返回 0，否则抛 AssertionError。
数字来源：geneloop.ai Results（Dec 2026）/ 首页；arXiv；mmlab.hk；InfoQ 等（见 evidence.json）。
"""

import sys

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

# 主验收指标：Baseline 通过 / GeneLoop 通过 / 总数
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


def pct(a, b):
    return (b - a) / a * 100.0


def approx(x, target, tol):
    return abs(x - target) <= tol


def section_gene_loop():
    total = sum(PAIRED.values())
    assert total == 1478, total

    speed = 201.7 / 90.6
    assert approx(speed, 2.23, 0.01), speed

    chart = pct(11.0, 5.32)
    assert approx(chart, -51.6, 0.1), chart

    appworld = pct(81.77, 64.04)
    assert approx(appworld, -21.7, 0.1), appworld

    assert 448 - 427 == 21
    assert 448 - 427 == 326 - 305 == 21
    assert approx((326 - 305) / 417 * 100, 5.0, 0.05)

    last195 = pct(143, 146)
    assert last195 > 0
    assert 146 - 143 == 3

    assert approx(56.1, 56, 0.2)

    homepage = pct(208.8, 67.9)
    assert approx(homepage, -67.5, 0.1), homepage

    replays = sorted(
        ((g - b) / n * 100.0, name) for name, (b, g, n) in ACCEPT.items()
    )
    lo, hi = replays[0][0], replays[-1][0]
    assert approx(lo, 1.8, 0.05), (lo, replays[0][1])
    assert approx(hi, 15.6, 0.05), (hi, replays[-1][1])
    assert replays[0][1] == "PresentBench" and replays[-1][1] == "video"

    for name, (a, b) in REQUESTS.items():
        assert b < a, (name, a, b)

    rr = {name: pct(a, b) for name, (a, b) in REQUESTS.items()}
    assert approx(rr["AppWorld"], -16.8, 0.1)
    assert approx(rr["ChartMimic"], -43.3, 0.1)
    assert approx(rr["bibliography"], -33.8, 0.1)
    assert approx(rr["video"], -21.1, 0.1)

    return {
        "paired_total": total,
        "speed_x": round(speed, 3),
        "chartmimic_token_pct": round(chart, 2),
        "appworld_token_pct": round(appworld, 2),
        "accept_pp_range": [round(lo, 2), round(hi, 2)],
        "request_pct": {k: round(v, 1) for k, v in rr.items()},
    }


def section_luo_ping():
    pp = 31.38 - 22.48
    rel = pp / 22.48 * 100
    assert approx(pp, 8.9, 0.01)
    assert approx(rel, 39.6, 0.1)

    fold = pct(27.5, 60)
    assert approx(fold, 118.18, 0.1)

    atlas = pct(25, 63)
    assert approx(atlas, 152.0, 0.01)

    assert 36 * 2 + 43 == 115

    ratio_ego = 100000 / 538.9
    assert approx(ratio_ego, 185.6, 0.5), ratio_ego

    assert 305.49 < 350

    return {
        "physicalrsi_pp": round(pp, 2),
        "physicalrsi_rel_pct": round(rel, 1),
        "fold_pct": round(fold, 1),
        "atlas_pct": round(atlas, 1),
        "ego_ratio": round(ratio_ego, 1),
    }


def main():
    selftest = "--selftest" in sys.argv[1:]
    g = section_gene_loop()
    l = section_luo_ping()
    print("== GeneLoop ==")
    for k, v in g.items():
        print(f"  {k}: {v}")
    print("== 罗平 GAIR 2026 ==")
    for k, v in l.items():
        print(f"  {k}: {v}")
    if selftest:
        print("SELFTEST OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
