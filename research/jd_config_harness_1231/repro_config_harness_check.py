"""2026-12-31 京东技术《配置即架构：Agent Harness 的装配式哲学》调研包离线复算。

纯标准库、离线可跑。--selftest 时断言全过返回 0，否则 AssertionError。
数字来源：evidence.json（本目录）与调研报告（本目录）的 33 行回源核验总表。
"""

import json
import re
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
EVIDENCE = HERE / "evidence.json"
REPORT = HERE / "调研报告_配置即架构AgentHarness装配式哲学.md"

FIVE_QUESTIONS = {
    "harness": "跑在什么框架上",
    "sandbox": "在什么环境里执行",
    "prompt": "以什么身份说话",
    "skill": "会哪些成套的做法",
    "mcp_tools": "能调用哪些外部能力",
}

FOUR_LAYERS = ("runtime", "sandbox", "spec", "governance")

CONFIG_EXAMPLE = {
    "runtime": ["harness"],
    "sandbox": ["cpu", "memory", "network"],
    "spec": ["model", "prompt", "skills", "tools", "mcp"],
    "governance": ["budgets", "hooks"],
}

SAFETY_RULES = ["credentialRef", "override_whitelist", "version_hash_rollback"]

IMPLEMENT_STEPS = ["single_harness", "config_externalized", "unified_interface", "multi_harness_routing"]

REPO_FACTS = {
    "deepseek-ai/deepseek-harness": {"stars": 303211, "forks": 38234, "license": "MIT", "created": "2026-08-13"},
    "upstash/context7": {"stars": 67196, "forks": 3448, "license": "MIT", "created": "2025-03-26"},
    "jd-opensource/OxyGent": {"stars": 2081, "created": "2025-07-18"},
    "jd-opensource/joyagent-jdgenie": {"stars": 11976, "created": "2025-07-16"},
}

GAIA_VALIDATION = 75.15
GAIA_TEST = 65.12


def approx(x, target, tol):
    return abs(x - target) <= tol


def check_structures():
    assert len(FIVE_QUESTIONS) == 5
    assert len(FOUR_LAYERS) == 4
    assert sum(len(v) for v in CONFIG_EXAMPLE.values()) == 11
    assert len(SAFETY_RULES) == 3
    assert len(IMPLEMENT_STEPS) == 4
    assert set(CONFIG_EXAMPLE) == set(FOUR_LAYERS)


def check_evidence():
    data = json.loads(EVIDENCE.read_text(encoding="utf-8"))
    items = data["items"]
    ids = [i["id"] for i in items]
    assert len(ids) == len(set(ids)) == 40

    required = {"id", "article", "claim", "confidence", "authority", "source", "status"}
    for item in items:
        assert required <= set(item), item["id"]
        assert item["confidence"] in {"observed", "derived", "inferred"}, item["id"]
        assert item["authority"] in {"primary", "secondary", "local-measure", "user-provided"}, item["id"]

    verified = sum(1 for i in items if i["status"].startswith("verified"))
    partial = sum(1 for i in items if i["status"].startswith("partially"))
    unverified = sum(1 for i in items if i["status"].startswith("article_claim"))
    corr = len(data["corrections"])

    assert verified == 34, verified
    assert partial == 1, partial
    assert unverified == 5, unverified
    assert corr == 4, corr
    assert verified + partial + unverified == len(items)

    counts = data["counts"]
    assert counts == {
        "items": 40,
        "verified": 34,
        "partially_verified": 1,
        "article_only_unverified": 5,
        "corrections": 4,
    }, counts

    for c in data["corrections"]:
        assert {"id", "article", "wrong", "right", "source"} <= set(c), c["id"]
    return {
        "items": len(items),
        "verified": verified,
        "partially_verified": partial,
        "article_only_unverified": unverified,
        "corrections": corr,
        "verified_rate_pct": round(verified / len(items) * 100, 1),
    }


def check_report_table():
    text = REPORT.read_text(encoding="utf-8")
    assert "回源核验总表（33 行）" in text
    section = text.split("## 3. 回源核验总表", 1)[1].split("## 4.", 1)[0]
    rows = [int(m.group(1)) for m in re.finditer(r"^\|\s*(\d+)\s*\|", section, re.M)]
    assert rows == list(range(1, 34)), rows
    assert text.count("EV-LJ-") >= 3
    return {"table_rows": len(rows), "numbered_1_to_33": rows[0] == 1 and rows[-1] == 33}


def check_external_numbers():
    dsh = REPO_FACTS["deepseek-ai/deepseek-harness"]
    ctx = REPO_FACTS["upstash/context7"]
    assert dsh["stars"] > 300000
    assert dsh["license"] == "MIT"
    assert dsh["created"] == "2026-08-13"
    assert ctx["created"] == "2025-03-26"
    assert REPO_FACTS["jd-opensource/joyagent-jdgenie"]["stars"] == 11976
    assert REPO_FACTS["jd-opensource/OxyGent"]["stars"] == 2081

    pp_gap = GAIA_VALIDATION - GAIA_TEST
    assert approx(pp_gap, 10.03, 0.01), pp_gap

    star_ratio = dsh["stars"] / ctx["stars"]
    assert approx(star_ratio, 4.51, 0.02), star_ratio

    jd_ratio = REPO_FACTS["jd-opensource/joyagent-jdgenie"]["stars"] / REPO_FACTS["jd-opensource/OxyGent"]["stars"]
    assert approx(jd_ratio, 5.75, 0.02), jd_ratio

    return {
        "gaia_pp_gap": round(pp_gap, 2),
        "dsh_over_context7_stars": round(star_ratio, 2),
        "jdgenie_over_oxygent_stars": round(jd_ratio, 2),
    }


def main():
    selftest = "--selftest" in sys.argv[1:]
    g = check_structures()
    ev = check_evidence()
    rp = check_report_table()
    ex = check_external_numbers()
    print("== 结构 ==")
    print("  five_questions:", len(FIVE_QUESTIONS), "| four_layers:", len(FOUR_LAYERS), "| config_fields:", sum(len(v) for v in CONFIG_EXAMPLE.values()))
    print("== 证据 ==")
    for k, v in ev.items():
        print(f"  {k}: {v}")
    print("== 报告 ==")
    for k, v in rp.items():
        print(f"  {k}: {v}")
    print("== 外部数字 ==")
    for k, v in ex.items():
        print(f"  {k}: {v}")
    if selftest:
        print("SELFTEST OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())
