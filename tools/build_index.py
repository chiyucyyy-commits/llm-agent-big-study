import json
import os
import re
from pathlib import Path

import public_text

ROOT = Path(__file__).resolve().parents[1]
TPL = Path(__file__).resolve().parent / "index_template"
DATA = json.loads((ROOT / "data" / "roadmap.json").read_text(encoding="utf-8"))
NODES = [
    {k: n[k] for k in ("id", "title", "domain", "purpose", "trigger", "inputs", "outputs", "evidence", "status", "source")}
    for n in DATA["nodes"]
]
RELATIONS = DATA["relations"]
LEARNING_MAP = json.loads((ROOT / "data" / "learning_map.json").read_text(encoding="utf-8"))
FLASHCARDS = json.loads((ROOT / "data" / "flashcards.json").read_text(encoding="utf-8"))

STATIONS = [
    {
        "id": "00_baseline", "num": "00", "depth": "认知", "title": "基线与地图", "nav": "基线",
        "goal": "解剖一次 LLM 调用：messages、system、采样、上下文窗口、token、成本与流式；Transformer 只讲到能解释幻觉、窗口与计费；先做前测。",
        "anchors": "一次调用解剖 · 模型目录与定价 · 错误分类",
    },
    {
        "id": "01_prompt", "num": "01", "depth": "核心", "title": "Prompt 层", "nav": "Prompt",
        "goal": "把指令、格式、示例、约束写成可检验契约；理解 Prompt 的确定性边界；改一句 Prompt 用同一套题前后对照。",
        "anchors": "提示词契约 · AI 味风格块 · 指令面治理",
    },
    {
        "id": "02_context_rag", "num": "02", "depth": "核心", "title": "Context 层与 RAG", "nav": "Context",
        "goal": "上下文预算与装配；BM25、向量、混合检索；切块、rerank、增量维护；来源分层与冲突显式化；知识库成本在整理不在检索。",
        "anchors": "混合检索 · 知识地图 · 百万上下文调研 · 知识库与评测基准",
    },
    {
        "id": "03_tools_interfaces", "num": "03", "depth": "核心", "title": "工具与接口", "nav": "工具",
        "goal": "Function Calling 的 schema、校验、错误处理、重试、超时、幂等；MCP 协议；CLI/MCP/SKILL 三层分工；不依赖框架手写 tool loop。",
        "anchors": "MCP 工具规格 · 工具审计 · 钩子与重试 · 内核",
    },
    {
        "id": "04_loop_harness", "num": "04", "depth": "核心", "title": "Agent Loop 与 Harness", "nav": "Loop",
        "goal": "ReAct、规划、反思、停止条件、预算、超时、上下文重置、状态机、错误级联；Loop Engineering 管需求—执行—验证—迭代的外循环。",
        "anchors": "调度编排 · 模型路由 · 执行计划 · 事件总线 · 生命周期",
    },
    {
        "id": "05_memory_state", "num": "05", "depth": "核心", "title": "Memory 与跨会话状态", "nav": "记忆",
        "goal": "一次会话结束 Loop 就死了；AGENTS / MEMORY / USER 三文件；MEMORY 升格 AGENTS 必须由人做；记忆的准入、检索、遗忘与冲突。",
        "anchors": "记忆读写 · 记忆候选 · 上下文分段",
    },
    {
        "id": "06_multi_agent_graph", "num": "06", "depth": "核心", "title": "Multi-Agent 与 Graph", "nav": "多智能体",
        "goal": "角色分工让错误可归因、让权限可分配；handoff 与共享上下文；确定性冲突判定；判定权、评测权、生成权分开，识别自评自嗨与讨好型评测。",
        "anchors": "四角色两阶段编排 · 角色设定 · 智能体技能图谱",
    },
    {
        "id": "07_eval_evidence", "num": "07", "depth": "核心", "title": "评测与证据", "nav": "评测",
        "goal": "贯穿 0–6 站：Turn/Session/Trace/Outcome 四层；规则主判、LLM 辅助、人工兜底；pass@N 与 pass^N；黄金集四类来源；Rubric 分层与反例；预注册、盲法、证据台账、RCA 与冻结对账。",
        "anchors": "实验记录 · 证据强度台账 · 评测匹配 · 系统探针",
    },
    {
        "id": "08_frameworks_finetune", "num": "08", "depth": "认知", "title": "框架与微调", "nav": "框架",
        "goal": "固定版本读 smolagents 与 LangGraph 核心循环并重写第 3、4 站最小复现，写清框架替你做了什么、多付了什么；微调只到决策层，不做训练。",
        "anchors": "smolagents 1.26.1 · LangGraph 1.2.25 · 依赖锁文件",
    },
    {
        "id": "09_capstone", "num": "09", "depth": "核心", "title": "综合实战", "nav": "综合实战",
        "goal": "在参考项目副本或公开靶子（hello-agents 第 7 章，离线无需 Key）上二选一：工具 + 20 题评测，或 50 条黄金集评测器并出报告；用第 7 站判据评自己。",
        "anchors": "综合实战 rubric · 综合评测器 · 试跑脚本",
    },
]

STATION_DOCS = [
    ("讲义.md", "讲义"),
    ("anchor.md", "锚点"),
    ("failure.md", "失败样本"),
    ("quiz.md", "诊断题"),
]

DOC_GROUPS = [
    {"label": "开始与学习路线", "desc": "先读这里，选对路线、避开误区", "items": [
        ("README.md", "使用说明"),
        ("human/00-roadmap.md", "学习路线图"),
        ("docs/README.md", "文档导航"),
        ("docs/capabilities.md", "能力终点"),
        ("docs/roadmap.md", "五层骨架与路线对账"),
        ("docs/course-verification-map.md", "头部教程对照与验收映射"),
        ("docs/teaching-pack-45min.md", "1 课时离线教学包（45 分钟）"),
        ("docs/misconceptions.md", "常见误区清单"),
        ("CHANGELOG.md", "更新记录"),
    ]},
    {"label": "概念速通与机制精讲", "desc": "零基础先看速通，进阶读机制精讲", "items": [
        ("human/01-concepts/01-agent-vs-chat.md", "01 · Agent 与对话模型"),
        ("human/01-concepts/02-context-engineering.md", "02 · Context 不是 Prompt"),
        ("human/01-concepts/03-tool-use.md", "03 · Tool Use 工具使用"),
        ("human/01-concepts/04-memory-and-state.md", "04 · Memory 与 State"),
        ("human/01-concepts/05-harness-and-eval.md", "05 · Harness 与闭环验证"),
        ("human/02-tutorials/01-hello-agent.md", "实验 01 · 最小可用 Agent"),
        ("human/02-tutorials/02-tool-calling.md", "实验 02 · 工具调用与错误处理"),
        ("docs/agent-concepts-deep-dive.md", "核心概念精讲（机制与数字）"),
    ]},
    {"label": "术语词典与外部参照", "desc": "查名词、看岗位需求分布与边界", "items": [
        ("docs/concept-glossary.md", "术语与概念词典（280 条）"),
        ("docs/job-market-terms.md", "岗位招聘术语提及分析"),
        ("docs/concept-reconciliation.md", "概念三源对账"),
        ("docs/external_landscape.md", "外部生态概览"),
        ("docs/sources.md", "来源清单"),
        ("docs/open_source_prototypes.md", "开源参考原型对照"),
    ]},
]
EXTRA_DOC_GROUPS = [
    {"label": "评测与评分", "desc": "前测定位薄弱站，后测检验掌握度", "items": [
        ("docs/pre-test-guide.md", "前测说明与画像读法"),
        ("eval/pre_test.md", "前测卷"),
        ("eval/post_test.md", "后测卷"),
        ("eval/criteria.md", "判据与观察点"),
        ("eval/rubric_blind.md", "盲评 rubric"),
        ("eval/rubric_capstone.md", "综合实战评分尺"),
        ("eval/personal_paths.md", "三条实证路径"),
        ("docs/known_uncertainties.md", "已知不确定项"),
    ]},
    {"label": "提示词库与示例", "desc": "64 条中英提示词与最小示例说明", "items": [
        ("prompt_lab/library.md", "提示词库总览"),
        ("prompt_lab/README.md", "提示词库使用说明"),
        ("prompt_lab/rubric.md", "评测 rubric"),
        ("prompt_lab/benchmarks.md", "评测基准说明"),
        ("examples/01-hello-agent/README.md", "示例 01 · 代码说明"),
        ("examples/02-tool-calling/README.md", "示例 02 · 代码说明"),
        ("examples/03-context-and-tools/README.md", "示例 03 · 上下文配对与卸载"),
        ("docs/coverage-gap.md", "覆盖差距说明"),
    ]},
    {"label": "给 Agent 的规范", "desc": "给编码 Agent 读取的能力边界与契约", "items": [
        ("AGENTS.md", "AGENTS.md（Agent 入口）"),
        ("agent/capabilities/reasoning.md", "能力规范 · 推理与规划"),
        ("agent/capabilities/tool-use.md", "能力规范 · 工具使用"),
        ("agent/capabilities/memory-and-state.md", "能力规范 · 记忆与状态"),
        ("agent/protocols/io-schema.md", "契约 · 输入输出结构"),
        ("agent/protocols/error-handling.md", "契约 · 失败与回退"),
        ("agent/evals/basic-checks.jsonl", "基础自检集（10 条）"),
    ]},
]
ALL_DOC_GROUPS = DOC_GROUPS + EXTRA_DOC_GROUPS

NON_EMBEDDED_PREFIXES = (
    "research/",
    "docs/audits/",
    "docs/release/",
    "docs/每日认知拓展/",
    "prompt_lab/batches/",
    "prompt_lab/notes/",
    "evidence/personal_runs/artifacts/",
    "qa-results/",
)
NON_EMBEDDED_EXACT = {
    "prompt_lab/corpus_cleaning.md",
    "prompt_lab/intake_playbook.md",
    "examples/04-durable-orchestration/README.md",
}


def is_non_embedded(rel):
    return rel in NON_EMBEDDED_EXACT or any(rel.startswith(p) for p in NON_EMBEDDED_PREFIXES)


def embedded_doc_rels():
    rels = [rel for group in ALL_DOC_GROUPS for rel, _ in group["items"]]
    for _g in STATION_GROUPS:
        for _st in _g["stations"]:
            for _d in _st["docs"]:
                if _d["p"] not in rels:
                    rels.append(_d["p"])
    return rels


def archive_label_map():
    extra = {}
    for p in sorted(ROOT.rglob("*.md")):
        if any(part in {".git", ".venv", ".ctx", ".github", ".pytest_cache"} for part in p.parts):
            continue
        rel = p.relative_to(ROOT).as_posix()
        if not is_non_embedded(rel):
            continue
        m = re.search(r"^#\s+(.+?)\s*$", p.read_text(encoding="utf-8"), re.M)
        title = m.group(1).strip() if m else rel.rsplit("/", 1)[-1]
        title = re.sub(r"（\d{4}-\d{2}-\d{2}.*?）", "", title).strip()
        extra[rel] = title
    return extra

STATION_GROUPS = [
    {"label": "地基", "desc": "基线与提示契约", "nums": ["00", "01"]},
    {"label": "核心机制", "desc": "上下文与工具循环", "nums": ["02", "03", "04", "05"]},
    {"label": "协作与验证", "desc": "多角色治理与评测证据", "nums": ["06", "07"]},
    {"label": "框架与实战", "desc": "框架取舍与综合项目", "nums": ["08", "09"]},
]
for _g in STATION_GROUPS:
    _sitems = []
    for _s in STATIONS:
        if _s["num"] not in _g["nums"]:
            continue
        _sitems.append({
            "num": _s["num"],
            "id": _s["id"],
            "title": _s["title"],
            "depth": _s.get("depth", ""),
            "docs": [{"l": label, "p": f"stations/{_s['id']}/{name}"} for name, label in STATION_DOCS],
        })
    _g["stations"] = _sitems

SLOT_RE = re.compile(r"\{\{([a-zA-Z0-9_]+)\}\}")
VERSION_LINE_RE = re.compile(r"^版本[：:]\s*v\d+(?:\.\d+)?[ \t]*\r?\n+")


def render_display(text, lang, labels):
    body = VERSION_LINE_RE.sub("", text or "")

    def sub(m):
        key = m.group(1)
        lab = (labels.get(key) or {}).get(lang)
        if not lab:
            raise SystemExit(f"build_index: 缺少字段标签 {key} ({lang})")
        return f"【{lab}】" if lang == "zh" else f"[{lab}]"

    body = SLOT_RE.sub(sub, body)
    if "{{" in body or "}}" in body:
        raise SystemExit("build_index: 展示文本仍残留 {{ }} 占位符")
    if body.startswith("版本："):
        raise SystemExit("build_index: 展示文本仍以版本号开头")
    return body


def slot_tokens(text, lang, labels):
    toks = []
    for key in SLOT_RE.findall(text or ""):
        lab = (labels.get(key) or {}).get(lang, key)
        tok = f"【{lab}】" if lang == "zh" else f"[{lab}]"
        if tok not in toks:
            toks.append(tok)
    return sorted(toks, key=len, reverse=True)


def collect_docs():
    listed = [rel for group in ALL_DOC_GROUPS for rel, _ in group["items"]]
    for _g in STATION_GROUPS:
        for _st in _g["stations"]:
            for _d in _st["docs"]:
                listed.append(_d["p"])
    missing = [rel for rel in listed if not (ROOT / rel).exists()]
    if missing:
        raise SystemExit(f"build_index: 文档不存在: {missing}")
    docs = {}
    for rel in listed:
        if rel not in docs:
            docs[rel] = (ROOT / rel).read_text(encoding="utf-8")
    lib = [{"label": g["label"], "desc": g["desc"], "items": [{"p": rel, "l": label} for rel, label in g["items"]]} for g in ALL_DOC_GROUPS]
    station_lib = [
        {"label": _g["label"], "desc": _g["desc"], "stations": _g["stations"]}
        for _g in STATION_GROUPS
    ]
    return lib, docs, station_lib


def collect_prompts():
    path = ROOT / "prompt_lab" / "prompts.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    labels = data.get("slot_labels", {})
    if not labels:
        raise SystemExit("build_index: prompts.json 缺少 slot_labels，请先运行 prompt_lab/build_library.py")
    entries = []
    for e in data.get("entries", []):
        raw_zh = e.get("optimized_text", "")
        raw_en = e.get("optimized_text_en", "")
        if not raw_en:
            raise SystemExit(f"build_index: {e.get('id')} 缺少 optimized_text_en")
        entries.append({
            "id": e.get("id", ""),
            "title": e.get("title", ""),
            "category": e.get("category", ""),
            "kind": e.get("kind", ""),
            "source_type": e.get("source_type", ""),
            "action": e.get("action", ""),
            "risk": e.get("risk", ""),
            "task": e.get("task", ""),
            "scope": e.get("scope", ""),
            "source": e.get("source", ""),
            "tags": e.get("tags", []),
            "text": render_display(raw_zh, "zh", labels),
            "text_en": render_display(raw_en, "en", labels),
            "slots_zh": slot_tokens(raw_zh, "zh", labels),
            "slots_en": slot_tokens(raw_en, "en", labels),
        })
    return entries, data.get("taxonomy", {}), data


def js_json(obj):
    return (
        json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )


def render_prompt_counts(data):
    stats = data.get("stats", {})
    tax = data.get("taxonomy", {})
    total = stats.get("total", len(data.get("entries", [])))
    source_labels = tax["source_labels"]
    action_labels = tax["action_labels"]
    by_source = stats.get("by_source_type", {})
    by_action = stats.get("by_action", {})
    src = " · ".join(f"{source_labels[k]} <b>{by_source.get(k, 0)}</b>" for k in source_labels if by_source.get(k, 0))
    act = "、".join(f"{by_action.get(k, 0)} 条{action_labels[k]}" for k in ("revise", "keep", "new"))
    return (
        f'<p class="sec-lead pl-lead">{total} 条提示词来自参考项目、对话记录、随手记与独立调研，按 {len(tax["categories"])} 类整理。'
        "每张卡片可切换中 / 英版本，【】与 [] 内为待填字段，可直接替换使用。</p>\n"
        f'          <p class="pl-counts">{src}，合计 <b>{total}</b> 条（{act}）；每条附原版、问题、优化版与改动理由。</p>'
    )


def render_stats_values(docs):
    source_ids = re.findall(r"^\|\s*(S\d{2,3})\s*\|", (ROOT / "docs" / "sources.md").read_text(encoding="utf-8"), re.M)
    mis_count = len(set(re.findall(r"\bM\d{2}\b", (ROOT / "docs" / "misconceptions.md").read_text(encoding="utf-8"))))
    runs = json.loads((ROOT / "evidence" / "repro_runs.json").read_text(encoding="utf-8"))
    stations = runs.get("stations", {})
    passed = sum(1 for v in stations.values() if v.get("status") == "pass")
    nums = [int(s[1:]) for s in source_ids]
    hi_width = 3 if max(nums) >= 100 else 2
    src_range = f"S{min(nums):02d}–S{max(nums):0{hi_width}d}"
    return {
        "<!--N_STATIONS-->": str(len(STATIONS)),
        "<!--N_NODES-->": str(len(NODES)),
        "<!--N_RELATIONS-->": str(len(RELATIONS)),
        "<!--REPRO_OK-->": f"{passed}/{len(stations)}",
        "<!--N_SOURCES-->": str(len(source_ids)),
        "<!--N_MISCONCEPTIONS-->": str(mis_count),
        "<!--SRC_RANGE-->": src_range,
        "<!--DOC_COUNT-->": str(len(docs)),
        "<!--GRAPH_ARIA-->": f"{len(NODES)} 个概念节点与 {len(RELATIONS)} 条关系的弧线图",
    }


def validate_learning_tools(docs):
    ids = set()

    def walk(node):
        nid = node.get("id", "")
        if not nid or nid in ids:
            raise SystemExit(f"build_index: learning_map 节点 id 为空或重复: {nid!r}")
        ids.add(nid)
        if not node.get("label"):
            raise SystemExit(f"build_index: learning_map 节点缺 label: {nid}")
        doc = node.get("doc")
        if doc and doc not in docs:
            raise SystemExit(f"build_index: learning_map 节点 {nid} 指向未嵌入文档 {doc}")
        for child in node.get("children", []):
            walk(child)

    walk(LEARNING_MAP["root"])
    card_ids = set()
    for card in FLASHCARDS.get("cards", []):
        for key in ("id", "tag", "q", "a", "doc"):
            if not card.get(key):
                raise SystemExit(f"build_index: flashcards 字段缺失 {card.get('id', '?')}.{key}")
        if card["id"] in card_ids:
            raise SystemExit(f"build_index: flashcards id 重复 {card['id']}")
        card_ids.add(card["id"])
        if card["doc"] not in docs:
            raise SystemExit(f"build_index: flashcards {card['id']} 指向未嵌入文档 {card['doc']}")


def build_html():
    style = (TPL / "style.css").read_text(encoding="utf-8")
    body = (TPL / "body.html").read_text(encoding="utf-8")
    script = (TPL / "app.js").read_text(encoding="utf-8")
    doc_lib, docs, station_lib = collect_docs()
    transform_groups = (
        doc_lib[:3]
        + [{"label": f"第 {_st['num']} 站 · {_st['title']}", "items": [{"p": d["p"], "l": d["l"]} for d in _st["docs"]]} for _g in station_lib for _st in _g["stations"]]
        + doc_lib[3:]
    )
    transform = public_text.build_transformer(transform_groups, extra_full=archive_label_map())
    docs = {rel: transform(txt) for rel, txt in docs.items()}
    validate_learning_tools(docs)
    nodes = [{k: (transform(v) if isinstance(v, str) else [transform(x) for x in v] if isinstance(v, list) else v) for k, v in n.items()} for n in NODES]
    prompts, taxonomy, prompt_data = collect_prompts()
    prompts = [
        {k: (transform(v) if isinstance(v, str) else [transform(x) for x in v] if isinstance(v, list) else v) if k in ("source", "task", "scope", "title", "tags") else v for k, v in p.items()}
        for p in prompts
    ]
    ev = json.loads((ROOT / "evidence" / "prompt_library_eval.json").read_text(encoding="utf-8"))["summary"]
    claim = f"静态契约 {ev['original_mean']:.2f} → {ev['optimized_mean']:.2f}（{ev['entries']} 条，满分 20，{ev['checks_passed']}/{ev['checks_total']} 条不变量通过）"
    replacements = render_stats_values(docs)
    replacements["<!--EVAL_CLAIM-->"] = claim
    replacements["<!--PROMPT_COUNTS-->"] = render_prompt_counts(prompt_data)
    replacements["<!--N_PROMPTS-->"] = str(len(prompts))
    for token, value in replacements.items():
        if token not in body:
            raise SystemExit(f"build_index: body.html 缺少占位符 {token}")
        body = body.replace(token, value)
    html = body.replace("/*__STYLE__*/", style).replace("/*__SCRIPT__*/", script)
    html = html.replace("__STATIONS__", js_json(STATIONS))
    html = html.replace("__NODES__", js_json(nodes))
    html = html.replace("__RELATIONS__", js_json(RELATIONS))
    html = html.replace("__PROMPTS__", js_json(prompts))
    html = html.replace("__PROMPT_TAXONOMY__", js_json(taxonomy))
    html = html.replace("__DOC_LIB__", js_json(doc_lib))
    html = html.replace("__STATION_LIB__", js_json(station_lib))
    html = html.replace("__DOCS__", js_json(docs))
    html = html.replace("__LEARNING_MAP__", js_json(LEARNING_MAP["root"]))
    html = html.replace("__FLASHCARDS__", js_json(FLASHCARDS["cards"]))
    return html, len(docs), len(doc_lib) + len(station_lib), len(prompts)


def main():
    html, n_docs, n_groups, n_prompts = build_html()
    target = ROOT / "index.html"
    tmp = target.with_name(target.name + ".tmp")
    tmp.write_text(html, encoding="utf-8", newline="\n")
    os.replace(tmp, target)
    print(f"index.html written: {len(html)} chars, {n_docs} docs embedded, {n_groups} groups, {n_prompts} prompts")


if __name__ == "__main__":
    main()