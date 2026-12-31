#!/usr/bin/env python3
"""把分片合并成机器可读词典，并渲染为可读词典文档。

输入：
- 术语骨架：.ctx/concept_1224/skeleton.json 已在 data/concept_glossary.json 固化；本脚本以 data/concept_glossary.json 为真源时只做渲染，
  以 --merge 从 .ctx/concept_1224/shards/*.json 重建真源。
- 岗位统计：evidence/jd_term_stats.json（按术语 id 注入提及数）。

用法：
  python -X utf8 tools/build_glossary.py --merge   # 合并分片 -> data/concept_glossary.json + docs/concept-glossary.md
  python -X utf8 tools/build_glossary.py           # 只重渲染 docs/concept-glossary.md
"""
import argparse
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
GLOSSARY_JSON = ROOT / "data" / "concept_glossary.json"
GLOSSARY_MD = ROOT / "docs" / "concept-glossary.md"
JD_STATS = ROOT / "evidence" / "jd_term_stats.json"
SKELETON = ROOT / ".ctx" / "concept_1224" / "skeleton.json"
SHARD_DIR = ROOT / ".ctx" / "concept_1224" / "shards"
SHARD_ORDER = ["l0.json", "l1.json", "l2a.json", "l2b.json", "l3.json", "l4a.json", "l4b.json", "l5.json", "l6.json", "l7a.json", "l7b.json", "l8a.json", "l8b.json"]

LAYERS = [
    ("L0", "基线与模型机理", "第 0 站", "模型、token、采样与能力边界；够用即止，不做数学推导。"),
    ("L1", "Prompt 与指令", "第 1 站", "把指令写成可检验契约，同时承认 Prompt 的确定性边界。"),
    ("L2", "Context 与 RAG", "第 2 站", "上下文装配、检索通道、融合重排、来源治理与冲突。"),
    ("L3", "工具与接口", "第 3 站", "工具契约、执行韧性、MCP/CLI/SKILL 三层与安全边界。"),
    ("L4", "Loop 与 Harness", "第 4 站", "循环范式、控制与预算、编排模式、人机协同与会话恢复。"),
    ("L5", "记忆与状态", "第 5 站", "记忆类型与生命周期、三文件意识层、源真相核查。"),
    ("L6", "多智能体与 Graph", "第 6 站", "角色分工、协作机制、编排拓扑与三权分离治理。"),
    ("L7", "评测与证据", "第 7 站", "评测形态、判分方式、统计指标、公开基准与证据方法。"),
    ("L8", "框架、微调与工程化", "第 8 站", "框架核心循环、模型工程、运维治理与前沿边界。"),
]


def load_json(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))


def _strip_label(text, labels):
    t = text.strip()
    for lab in labels:
        if t.startswith(lab):
            return t[len(lab):].strip()
    return t


def merge_shards():
    skel = load_json(SKELETON)
    by_id = {}
    for name in SHARD_ORDER:
        p = SHARD_DIR / name
        if not p.exists():
            raise SystemExit(f"build_glossary: 缺少分片 {name}")
        data = load_json(p)
        for e in data.get("entries", []):
            if e["id"] in by_id:
                raise SystemExit(f"build_glossary: 重复条目 {e['id']}（{name}）")
            by_id[e["id"]] = e
    jd = {r["id"]: r for r in load_json(JD_STATS)["terms"]}
    entries = []
    for s in skel["entries"]:
        e = by_id.get(s["id"])
        if not e:
            raise SystemExit(f"build_glossary: 分片缺少条目 {s['id']} {s['zh']}")
        merged = {
            "id": s["id"], "zh": s["zh"], "en": s["en"], "layer": s["layer"],
            "group": s["group"], "station": s["station"],
            "definition": e["definition"].strip(),
            "elaboration": e["elaboration"].strip(),
            "confusable": _strip_label(e["confusable"], ("易混：", "易混:")),
            "related": list(e["related"]),
            "source": list(e["source"]),
        }
        stats = jd.get(s["id"])
        merged["jd"] = ({k: stats[k] for k in ("all", "ai", "agent", "ai_share")} if stats else None)
        entries.append(merged)
    extra = sorted(set(by_id) - {s["id"] for s in skel["entries"]})
    if extra:
        raise SystemExit(f"build_glossary: 分片含骨架外条目 {extra}")
    payload = {
        "schema": "concept_glossary/v1",
        "run_on": "2026-12-24",
        "note": "本站术语与概念词典真源。条款字段：id/zh/en/layer/group/station/definition/elaboration/confusable/related/source/jd；jd 为岗位语料文档级提及数（队列 all/ai/agent），可脚本复算。",
        "layers": [{"id": i, "name": n, "station": s, "summary": d} for i, n, s, d in LAYERS],
        "entries": entries,
    }
    GLOSSARY_JSON.write_text(json.dumps(payload, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    return payload


def fmt_related(ids, by_id):
    parts = []
    for rid in ids:
        e = by_id.get(rid)
        parts.append(f"{rid} {e['zh']}" if e else rid)
    return "、".join(parts)


def render(payload=None):
    payload = payload or load_json(GLOSSARY_JSON)
    entries = payload["entries"]
    by_id = {e["id"]: e for e in entries}
    ai_total = load_json(JD_STATS)["corpus"]["cohorts"]["ai"]["docs"]
    lines = []
    lines.append("# 术语与概念词典")
    lines.append("")
    lines.append(f"这份词典把本站十站内容、调研文章与岗位招聘语料里出现的 LLM Agent 专业术语，按 **{len(payload['layers'])} 个层** 逐条拆开：每条给中英文名、定义、阐述、易混对照、关联术语、来源与对应站点，并附岗位语料里的提及数。共 **{len(entries)} 条**，覆盖第 0–8 站；每条的岗位提及数来自 2026-12-24 的岗位语料统计（AI 相关岗位 {ai_total} 条，文档级提及，可脚本复算），提及为 0 的条目标注「未提及」，它们多是机制层与证据层词汇。")
    lines.append("")
    lines.append("## 怎么用")
    lines.append("")
    lines.append("- **查词**：按层浏览；每条都能顺「关联」跳到相邻术语，顺「对应站点」回到讲义。")
    lines.append("- **准备面试/岗位**：先看「岗位提及」一栏，高频词要能讲到机制与代价，未提及但紧邻高频词的机制往往是追问点；岗位语料的统计口径与解读见[《岗位招聘术语提及分析》](./job-market-terms.md)。")
    lines.append("- **写文档与提示词**：按固定字段引用 `Lx-nn` 条目 id，中英名与易混对照可直接搬进术语表；来源编号沿用[《来源清单》](./sources.md)。")
    lines.append("- **三源对账**：岗位语料、其它项目工程实践、调研文章如何指向同一批概念，见[《跨项目与调研文章概念对账》](./concept-reconciliation.md)。")
    lines.append("")
    lines.append("## 分层总览")
    lines.append("")
    lines.append("| 层 | 名称 | 对应站点 | 条目数 | 本层有岗位提及 | 这一层管什么 |")
    lines.append("|---|---|---|---|---|---|")
    for layer in payload["layers"]:
        lid = layer["id"]
        items = [e for e in entries if e["layer"] == lid]
        hit = sum(1 for e in items if (e.get("jd") or {}).get("ai", 0) > 0)
        lines.append(f"| {lid} | {layer['name']} | {layer['station']} | {len(items)} | {hit} | {layer['summary']} |")
    lines.append("")
    lines.append("> 层的嵌套关系：Prompt → Context → Harness（工具与循环）→ Loop → Graph，外层不能替代内层；评测横切每一层；记忆是 Context 的跨会话延伸，但受人工升格治理。")
    lines.append("")
    for layer in payload["layers"]:
        lid = layer["id"]
        items = [e for e in entries if e["layer"] == lid]
        lines.append(f"## {lid} {layer['name']}（{layer['station']} · {len(items)} 条）")
        lines.append("")
        current_group = None
        for e in items:
            if e["group"] != current_group:
                current_group = e["group"]
                lines.append(f"**分组：{current_group}**")
                lines.append("")
            jd = e.get("jd") or {}
            if jd.get("ai", 0) > 0:
                jd_txt = f"AI 岗 {jd['ai']} / {ai_total}"
            else:
                jd_txt = "AI 岗未提及"
            lines.append(f"### {e['id']} {e['zh']}（{e['en']}）")
            lines.append("")
            lines.append(f"**定义**：{e['definition']}")
            lines.append("")
            lines.append(f"**阐述**：{e['elaboration']}")
            lines.append("")
            lines.append(f"**易混**：{e['confusable']}")
            lines.append("")
            lines.append(f"**关联**：{fmt_related(e['related'], by_id)} ｜ **对应站点**：{e['station']} ｜ **岗位提及**：{jd_txt} ｜ **来源**：{'、'.join(e['source'])}")
            lines.append("")
    lines.append("---")
    lines.append("")
    lines.append("作者：池鱼cy · 让AI更会用AI")
    lines.append("")
    return "\n".join(lines)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--merge", action="store_true", help="从分片重建 data/concept_glossary.json")
    args = ap.parse_args()
    payload = merge_shards() if args.merge else None
    text = render(payload)
    GLOSSARY_MD.write_text(text, encoding="utf-8", newline="\n")
    data = payload or load_json(GLOSSARY_JSON)
    print(f"concept-glossary.md written: {len(text.encode('utf-8'))} B, {len(data['entries'])} entries")
    if args.merge:
        print(f"concept_glossary.json written: {GLOSSARY_JSON.stat().st_size} B")


if __name__ == "__main__":
    main()