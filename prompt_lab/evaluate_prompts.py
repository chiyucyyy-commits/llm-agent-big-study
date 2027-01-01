import json
import re
from collections import Counter
from pathlib import Path

LAB = Path(__file__).resolve().parent
ROOT = LAB.parent
PROMPTS = json.loads((LAB / "prompts.json").read_text(encoding="utf-8"))
GATES = PROMPTS["quality_gates"]
OUT = ROOT / "evidence" / "prompt_library_eval.json"

DIMS = [
    ("goal", "目标与任务"),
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

    goal = has_any(t, ["任务", "目标", "请按以下", "判断标准"])
    goal_head = bool(re.search(r"(?m)^\s*#{1,3}\s*(任务|任务与目标|任务目标|目标)", t))
    s["goal"] = 2 if (goal and goal_head) else (1 if goal else 0)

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


def _blackbox_snapshot():
    snapshot = {"status": "ready", "operator": "assistant", "review_status": "pending", "cases": 12, "models": []}
    for key, rel in (("A", "evidence/personal_runs/track_a_blackbox_ab.json"), ("A2", "evidence/personal_runs/track_a2_second_model.json")):
        path = ROOT / rel
        if not path.exists():
            continue
        doc = json.loads(path.read_text(encoding="utf-8"))
        if doc.get("status") != "ready":
            continue
        snapshot["models"].append({
            "track": key,
            "model": doc.get("model", {}).get("name"),
            "operator": doc.get("operator"),
            "review_status": doc.get("review_status"),
            "summary": doc.get("summary"),
            "integrity_root_sha256": (doc.get("integrity") or {}).get("root_sha256"),
        })
    v2_path = ROOT / "evidence" / "personal_runs" / "track_a_v2_assertion.json"
    if v2_path.exists():
        snapshot["v2_assertion"] = json.loads(v2_path.read_text(encoding="utf-8"))
    return snapshot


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

    rec("entries_count", len(rows) == PROMPTS["stats"]["total"] == GATES["entries_count"], {"rows": len(rows), "stats_total": PROMPTS["stats"]["total"], "gate": GATES["entries_count"]})
    rec("category_coverage", len(by_cat) >= GATES["category_min"], {"categories": len(by_cat), "gate": GATES["category_min"]})
    rec("unique_ids", len({r["id"] for r in rows}) == len(rows), len(rows))
    rec("revise_entries_improve", all(r["delta"] >= GATES["revise_min_delta"] for r in rows if r["action"] == "revise"), {r["id"]: r["delta"] for r in rows if r["action"] == "revise" and r["delta"] < GATES["revise_min_delta"]})
    rec("keep_entries_no_regression", all(r["delta"] >= GATES["keep_min_delta"] for r in rows if r["action"] == "keep"), {r["id"]: r["delta"] for r in rows if r["action"] == "keep" and r["delta"] < GATES["keep_min_delta"]})
    rec("new_entry_improves", all(r["delta"] >= GATES["new_min_delta"] for r in rows if r["action"] == "new"), {r["id"]: r["delta"] for r in rows if r["action"] == "new" and r["delta"] < GATES["new_min_delta"]})
    style_ids = {e["id"] for e in PROMPTS["entries"] if e["kind"] == "style"}
    non_style = [r for r in rows if r["id"] not in style_ids]
    rec("optimized_score_floor", all(r["optimized"]["total"] >= GATES["optimized_score_floor"] for r in non_style), {r["id"]: r["optimized"]["total"] for r in non_style if r["optimized"]["total"] < GATES["optimized_score_floor"]})
    rec("optimized_has_no_zero_dim", all(not r["optimized"]["gaps"] for r in non_style), {r["id"]: r["optimized"]["gaps"] for r in non_style if r["optimized"]["gaps"]})
    style_rows = [r for r in rows if r["id"] in style_ids]
    rec("style_fragment_gains", all(r["delta"] >= GATES["style_min_delta"] for r in style_rows), {r["id"]: r["delta"] for r in style_rows if r["delta"] < GATES["style_min_delta"]})
    rec("mean_score_improves", sum(opt_totals) / len(opt_totals) > sum(orig_totals) / len(orig_totals) if GATES.get("mean_score_improves") else True, {"orig_mean": round(sum(orig_totals) / len(orig_totals), 2), "opt_mean": round(sum(opt_totals) / len(opt_totals), 2)})

    for c in by_cat:
        by_cat[c]["orig_mean"] = round(by_cat[c]["orig"] / by_cat[c]["n"], 2)
        by_cat[c]["opt_mean"] = round(by_cat[c]["opt"] / by_cat[c]["n"], 2)
        by_cat[c]["delta_mean"] = round((by_cat[c]["opt"] - by_cat[c]["orig"]) / by_cat[c]["n"], 2)

    report = {
        "schema": "prompt_library_eval/v1",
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
        "author": "池鱼cy",
        "limits": [
            "本评测只测提示词契约的静态完备度，不代表真实模型下的效果提升。",
            "真实模型黑盒 A/B 已由助手在本机 Ollama 上代跑（operator=assistant，review_status=pending），结果与边界见 eval/personal_paths.md；不写成用户亲手或普遍结论。",
            "预注册的模型黑盒评测用例与断言在 prompt_lab/eval_cases.json 与 prompt_lab/run_ab.py；v2 同义扩展在 eval_cases_v2.json 与 run_ab_v2.py。",
            "静态分可被模板化写法抬高，因此结论只用于定位缺口与回归比较，不作为质量排名。",
        ],
        "blackbox_eval": _blackbox_snapshot(),
        "corpus_notes": {
            "merged_duplicates": [
                {"entry": "CHAT-05", "reason": "同一套四问重写模板在多轮对话与随手记中重复出现，合并为一条"},
                {"entry": "NOTE-04", "reason": "同一论文与项目联动复盘任务的口语版与正式版，合并为一条"},
                {"entry": "NOTE-05", "reason": "同一阶段复盘任务的两版，合并为一条"},
                {"entry": "CHAT-09", "reason": "与 CHAT-09 同源（5 条 UI 提示词），不新增"},
                {"entry": "NOTE-09", "reason": "整页复刻 Recreation Prompt 与 Hero 区复刻 Prompt 同类，合并为一条"},
                {"entry": "NOTE-12", "reason": "同一工作台一键同款提示词的长版、模块版与短版合并为一条"},
                {"entry": "CHAT-06", "reason": "随手记里的独立审查蓝图 6 条指令与 CHAT-06 同源，不新增"},
                {"entry": "NOTE-07", "reason": "深度调研早期版本与 NOTE-07 同源，只登记不新增"},
                {"entry": "NOTE-08", "reason": "毕设审查的加长版与 NOTE-08 同源，只登记不新增"},
                {"entry": "NOTE-01", "reason": "2026-12-21 批次里的“自定义指令系统审计”提示词与 NOTE-01 原文一致，不新增"},
                {"entry": "NOTE-02", "reason": "10 条复盘与思维提示词与 NOTE-02 原文一致，不新增"},
                {"entry": "NOTE-05", "reason": "项目全面复盘提示词与 NOTE-05 原文一致，不新增"},
                {"entry": "NOTE-15", "reason": "写作风格逐句调整约束与 NOTE-15 原文逐条一致，不新增"},
                {"entry": "NOTE-18", "reason": "科技类企业校招检索提示词与 NOTE-18 同源，只登记"},
                {"entry": "CHAT-05", "reason": "卡兹克“把任务做透”四问与 CHAT-05 近似，第 4 问不同，只登记"},
                {"entry": "CHAT-07", "reason": "2026-12-21 第四批粘贴的英文仓库文本审计提示词与 CHAT-07 原文同源（777 字），只登记不新增"},
            ],
            "not_processed": [
                "随手记：前两轮复筛 409 条文本（其中 100 字以上 144 条），入库 19 条（NOTE-01..NOTE-19）、补全 1 条（CHAT-07）；未入 prompt 库的思路与术语汇总见 prompt_lab/notes_ideas.md",
                "第三批（2026-12-21）：23 张截图与 1 段粘贴文本，去重后入库 6 条（NOTE-20..NOTE-25），其余思路、术语与提示词片段记入 prompt_lab/notes_ideas.md 与 prompt_lab/notes_batch3.md",
                "第四批（2026-12-21）：链接、X 帖、短链、截图与口述共 41 项，入库 6 条（NOTE-26..NOTE-31），其余进 notes_ideas.md、sources.md 与 data/intake_ledger.json，盘点见 prompt_lab/notes_batch4.md",
                "第四批未核实：X 帖文只作线索，未打开原帖；短链已解析，外部站点按抓取时点记录",
                "第三批未读全：弹窗组件长图正文截断、论文格式修改指令截图缺图，均只登记未成条",
                "其他聊天会话：仅检索本人发出的 80 字以上长文本，未发现新增提示词；未收录他人消息",
                "随手记图片、语音、视频：未做 OCR 或转写，可能漏掉图片形式的提示词；卡片文章正文未抓取",
            ],
            "local_model_probe": {"model": "qwen3:4b", "prompt": "请只输出一个JSON对象：{\"ok\":true}", "elapsed_seconds": 15.8, "result": "未按格式完成，只输出思考过程文本"},
        },
    }
    OUT.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"ok": all(c["ok"] for c in checks), "failed": [c for c in checks if not c["ok"]], "summary": report["summary"]}, ensure_ascii=False, indent=2))
    raise SystemExit(0 if all(c["ok"] for c in checks) else 1)


if __name__ == "__main__":
    main()