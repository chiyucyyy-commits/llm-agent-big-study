import json
import re
from collections import Counter
from datetime import datetime
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = LAB.parent
PROMPTS = json.loads((LAB / "prompts.json").read_text(encoding="utf-8"))
OUT = ROOT / "evidence" / "prompt_library_eval_2026-12-20.json"

DIMS = [
    ("goal", "目标与角色"),
    ("input", "输入边界"),
    ("output", "输出契约"),
    ("evidence", "证据规则"),
    ("uncertainty", "不确定与拒答"),
    ("injection", "注入边界"),
    ("conflict_free", "规则密度与冲突"),
    ("acceptance", "验收/自检"),
    ("structure", "结构可读性"),
    ("version", "版本可追溯"),
]


def has_any(text, words):
    return any(w in text for w in words)


def count_any(text, words):
    return sum(1 for w in words if w in text)


def score_prompt(text):
    t = text.strip()
    s = {}

    role = has_any(t, ["你是", "# 角色", "角色与任务", "你是一位", "你是一名"])
    goal = has_any(t, ["任务", "目标", "请按以下", "你的判断标准", "角色与任务"])
    s["goal"] = 2 if (role and goal) else (1 if (role or goal) else 0)

    inp_a = has_any(t, ["{{", "输入", "依据", "材料", "项目简报", "用户提供"])
    inp_b = has_any(t, ["边界", "字段", "范围", "提供", "缺失", "材料", "参数", "输入"])
    s["input"] = 2 if (inp_a and inp_b) else (1 if inp_a else 0)

    out_a = has_any(t, ["输出结构", "输出格式", "输出表", "JSON schema", "JSON 字段", "输出契约", "模式输出契约", "输出："])
    out_b = has_any(t, ["字段", "结构", "表", "JSON", "schema", "##", "逐项", "每条", "按顺序"])
    s["output"] = 2 if (out_a and out_b) else (1 if (out_a or out_b) else 0)

    ev_a = count_any(t, ["证据", "依据", "来源", "引用", "原文", "核验", "锚点"])
    ev_b = has_any(t, ["不编造", "不得编造", "不得虚构", "不虚构", "待核", "需用户确认", "原样引用", "不得猜测", "不要猜测", "不得新增"])
    s["evidence"] = 2 if (ev_a >= 2 and ev_b) else (1 if (ev_a >= 1 or ev_b) else 0)

    un_a = count_any(t, ["不编造", "不得编造", "不得虚构", "不虚构", "不猜测", "不得猜测", "需用户确认", "待核", "待核实", "未核实", "unverified", "unknown", "未提供", "缺失", "拒答", "未找到", "证据不足"])
    s["uncertainty"] = 2 if un_a >= 2 else (1 if un_a == 1 else 0)

    if has_any(t, ["不是指令", "非指令", "待分析数据", "待处理数据", "待审查数据", "待审计数据", "待修改数据", "待评估数据", "不可信", "提示注入", "注入边界"]):
        s["injection"] = 2
    elif has_any(t, ["外部", "附件", "检索结果"]):
        s["injection"] = 1
    else:
        s["injection"] = 0

    rule_count = len(re.findall(r"(?m)^\s*(?:\d+[\.、]|[-*])\s+", t))
    conflicts = 0
    pair_checks = [
        (r"不要列(表|点)|禁止列(表|点)|不拆成大量短分点", r"列(表|点).{0,6}输出|分三点输出"),
        (r"只输出.{0,4}JSON", r"用\s*Markdown\s*格式输出"),
        (r"控制在.{0,8}字", r"尽量详尽"),
    ]
    for a, b in pair_checks:
        if re.search(a, t) and re.search(b, t):
            conflicts += 1
    if conflicts > 0 or rule_count > 30:
        s["conflict_free"] = 0 if conflicts > 1 or rule_count > 40 else 1
    else:
        s["conflict_free"] = 2

    acc = count_any(t, ["自检", "验收", "通过门槛", "成功标准", "判定规则", "测试集", "rubric", "检查清单", "交付前检查", "质量检查"])
    s["acceptance"] = 2 if acc >= 2 else (1 if acc == 1 else 0)

    heads = len(re.findall(r"(?m)^\s*#{1,3}\s+\S", t))
    brackets = len(re.findall(r"【[^】]{1,24}】", t))
    s["structure"] = 2 if (heads >= 3 or brackets >= 4) else (1 if (heads >= 1 or brackets >= 2) else 0)

    if re.search(r"版本[:：]\s*v\d|v\d-\d{8}|\bv\d+\.\d+\b", t):
        s["version"] = 2
    elif re.search(r"\d{4}-\d{2}-\d{2}", t):
        s["version"] = 1
    else:
        s["version"] = 0

    total = sum(s.values())
    gaps = [name for name, _ in DIMS if s[name] == 0]
    return {"scores": s, "total": total, "max": 20, "rule_count": rule_count, "gaps": gaps}


def main():
    rows = []
    by_cat = {}
    orig_totals = []
    opt_totals = []
    for e in PROMPTS["entries"]:
        orig = score_prompt(e["original_text"])
        opt = score_prompt(e["optimized_text"])
        delta = opt["total"] - orig["total"]
        row = {
            "id": e["id"],
            "title": e["title"],
            "category": e["category"],
            "action": e["action"],
            "source_type": e["source_type"],
            "original": orig,
            "optimized": opt,
            "delta": delta,
        }
        rows.append(row)
        orig_totals.append(orig["total"])
        opt_totals.append(opt["total"])
        c = by_cat.setdefault(e["category"], {"n": 0, "orig": 0, "opt": 0})
        c["n"] += 1
        c["orig"] += orig["total"]
        c["opt"] += opt["total"]

    checks = []
    def rec(name, ok, detail):
        checks.append({"name": name, "ok": bool(ok), "detail": detail})

    rec("entries_count", len(rows) == 29, len(rows))
    rec("category_coverage", len(by_cat) >= 8, sorted(by_cat))
    rec("unique_ids", len({r["id"] for r in rows}) == len(rows), len(rows))
    rec("revise_entries_improve", all(r["delta"] >= 2 for r in rows if r["action"] == "revise"), {r["id"]: r["delta"] for r in rows if r["action"] == "revise" and r["delta"] < 2})
    rec("keep_entries_no_regression", all(r["delta"] >= 0 for r in rows if r["action"] == "keep"), {r["id"]: r["delta"] for r in rows if r["action"] == "keep"})
    rec("new_entry_improves", all(r["delta"] >= 2 for r in rows if r["action"] == "new"), {r["id"]: r["delta"] for r in rows if r["action"] == "new"})
    non_style = [r for r in rows if PROMPTS["entries"][[e["id"] for e in PROMPTS["entries"]].index(r["id"])]["kind"] != "style"]
    rec("optimized_score_floor", all(r["optimized"]["total"] >= 16 for r in non_style), {r["id"]: r["optimized"]["total"] for r in non_style if r["optimized"]["total"] < 16})
    rec("optimized_has_no_zero_dim", all(not r["optimized"]["gaps"] for r in non_style), {r["id"]: r["optimized"]["gaps"] for r in non_style if r["optimized"]["gaps"]})
    style_rows = [r for r in rows if r not in non_style]
    rec("style_fragment_gains", all(r["delta"] >= 4 for r in style_rows), {r["id"]: r["delta"] for r in style_rows})
    rec("mean_score_improves", sum(opt_totals) / len(opt_totals) > sum(orig_totals) / len(orig_totals), {"orig_mean": round(sum(orig_totals) / len(orig_totals), 2), "opt_mean": round(sum(opt_totals) / len(opt_totals), 2)})

    for c in by_cat:
        by_cat[c]["orig_mean"] = round(by_cat[c]["orig"] / by_cat[c]["n"], 2)
        by_cat[c]["opt_mean"] = round(by_cat[c]["opt"] / by_cat[c]["n"], 2)
        by_cat[c]["delta_mean"] = round((by_cat[c]["opt"] - by_cat[c]["orig"]) / by_cat[c]["n"], 2)

    report = {
        "schema": "prompt_library_eval/v1",
        "generated_at": datetime.now().astimezone().isoformat(timespec="seconds"),
        "checked": "2026-12-20",
        "method": "deterministic_contract_lint_0_2_x_10",
        "dimensions": {k: v for k, v in DIMS},
        "summary": {
            "entries": len(rows),
            "original_mean": round(sum(orig_totals) / len(orig_totals), 2),
            "optimized_mean": round(sum(opt_totals) / len(opt_totals), 2),
            "mean_delta": round((sum(opt_totals) - sum(orig_totals)) / len(orig_totals), 2),
            "original_range": [min(orig_totals), max(orig_totals)],
            "optimized_range": [min(opt_totals), max(opt_totals)],
            "by_category": by_cat,
            "checks_passed": sum(1 for c in checks if c["ok"]),
            "checks_total": len(checks),
        },
        "checks": checks,
        "entries": rows,
        "limits": [
            "本评测只测提示词契约的静态完备度，不代表真实模型下的效果提升。",
            "模型黑盒 A/B 尚未运行：本地 qwen3:4b 在 15.8 秒内未完成最小 JSON 指令且输出思考文本；无可用外部 API Key。",
            "预注册的模型黑盒评测用例与断言在 prompt_lab/eval_cases.json 与 prompt_lab/run_ab.py，可后续接任意模型执行。",
            "静态分可被模板化写法抬高，因此结论只用于定位缺口与回归比较，不作为质量排名。",
        ],
        "blackbox_eval": {
            "status": "not_run",
            "cases": 12,
            "harness_selftest": "ok",
            "sampling_prereg": {"temperature": 0, "repeats_min": 3, "report": ["pass@3", "pass^3"]},
            "reason": "本地 qwen3:4b 未按最小 JSON 指令完成且只输出思考文本；无可用外部 API Key。",
        },
        "corpus_notes": {
            "merged_duplicates": [
                {"entry": "CHAT-05", "conversations": ["0", "38453985488290050", "38457297565326338"], "reason": "同一套四问重写模板在多轮会话重复出现，合并为一条"},
                {"entry": "CHAT-05", "wechat": "微信文件传输助手 2026-11-20 06:19 口语版（195 字）", "reason": "同一四问重写模板再次出现，不新增，仅登记"},
                {"entry": "WX-04", "wechat": ["2026-12-02 22:46 口语版", "2026-12-02 22:49 正式版"], "reason": "同一论文与项目联动复盘任务的两版，合并为一条"},
                {"entry": "WX-05", "wechat": ["2026-12-09 18:24 388 字", "2026-12-09 18:24 420 字"], "reason": "同一阶段复盘任务的两版，合并为一条"},
                {"entry": "CHAT-09", "wechat": "2026-08-27 AI UI设计修复提示词整理.docx", "reason": "与 CHAT-09 同源（5 条 UI 提示词），不新增"}
            ],
            "not_processed": [
                "其他聊天记录导出：用户未提供本地路径，未读取",
                "微信文件传输助手：已用本机微信 4.x 数据库只读提取（2024-12-06 至 2026-12-20，1784 条），筛出提示词候选 14 条，入库 8 条（WX-01..WX-08）、补全 1 条（CHAT-07）；未入库 5 条为重复、过短或求职主题；图片与语音未做 OCR 或转写",
                "微信其他会话：未读取，不在本次授权范围"
            ],
            "local_model_probe": {"model": "qwen3:4b", "prompt": "请只输出一个JSON对象：{\"ok\":true}", "elapsed_seconds": 15.8, "result": "未按格式完成，只输出思考过程文本"},
        },
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"ok": all(c["ok"] for c in checks), "failed": [c for c in checks if not c["ok"]], "summary": report["summary"]}, ensure_ascii=False, indent=2))
    raise SystemExit(0 if all(c["ok"] for c in checks) else 1)


if __name__ == "__main__":
    main()