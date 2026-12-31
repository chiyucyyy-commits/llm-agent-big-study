import json
import re
from pathlib import Path
from urllib.parse import quote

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
    {"label": "开始", "items": [
        ("README.md", "使用说明"),
        ("docs/README.md", "文档导航"),
        ("docs/capabilities.md", "能力终点"),
        ("docs/roadmap.md", "路线与对账"),
        ("docs/external_landscape.md", "外部生态调研"),
        ("docs/sources.md", "来源清单"),
        ("docs/misconceptions.md", "误区清单"),
        ("docs/known_uncertainties.md", "已知不确定"),
        ("docs/coverage-gap.md", "覆盖差距"),
        ("docs/open_source_prototypes.md", "开源发布参考原型对照"),
        ("CHANGELOG.md", "变更记录"),
    ]},
    {"label": "双轨入口 · 人类轨道", "items": [
        ("human/00-roadmap.md", "学习路线图"),
        ("human/01-concepts/01-agent-vs-chat.md", "概念 01 · Agent 与对话模型"),
        ("human/01-concepts/02-context-engineering.md", "概念 02 · Context 不是 Prompt"),
        ("human/01-concepts/03-tool-use.md", "概念 03 · Tool Use"),
        ("human/01-concepts/04-memory-and-state.md", "概念 04 · Memory 与 State"),
        ("human/01-concepts/05-harness-and-eval.md", "概念 05 · Harness 与闭环验证"),
        ("human/02-tutorials/01-hello-agent.md", "实验 01 · 最小可用 Agent"),
        ("human/02-tutorials/02-tool-calling.md", "实验 02 · 工具调用与错误处理"),
        ("examples/01-hello-agent/README.md", "示例 01 · 最小可用 Agent 说明"),
        ("examples/02-tool-calling/README.md", "示例 02 · 工具调用说明"),
    ]},
    {"label": "双轨入口 · Agent 轨道", "items": [
        ("AGENTS.md", "AGENTS（Agent 入口）"),
        ("agent/capabilities/reasoning.md", "能力规范 · 推理与规划"),
        ("agent/capabilities/tool-use.md", "能力规范 · 工具使用"),
        ("agent/capabilities/memory-and-state.md", "能力规范 · 记忆与状态"),
        ("agent/protocols/io-schema.md", "契约 · 输入输出结构"),
        ("agent/protocols/error-handling.md", "契约 · 失败与回退"),
        ("agent/evals/basic-checks.jsonl", "基础自检集（10 条 JSONL）"),
    ]},
    {"label": "评测", "items": [
        ("eval/pre_test.md", "前测卷"),
        ("eval/post_test.md", "后测卷"),
        ("eval/criteria.md", "判据与观察点"),
        ("eval/rubric_blind.md", "盲评 rubric"),
        ("eval/rubric_capstone.md", "综合实战 rubric"),
        ("eval/personal_paths.md", "三条实证路径"),
    ]},
    {"label": "实证路径产物", "items": [
        ("evidence/personal_runs/artifacts/track_b/team.md", "路径 B 团队分工"),
        ("evidence/personal_runs/artifacts/track_b/run_log.md", "路径 B 运行日志"),
        ("evidence/personal_runs/artifacts/track_b/task_output.md", "路径 B 任务结论"),
        ("evidence/personal_runs/artifacts/track_b/lessons.md", "路径 B 复盘"),
        ("evidence/personal_runs/artifacts/track_b/handoff_01_env.md", "路径 B 环境核查交接"),
        ("evidence/personal_runs/artifacts/track_b/handoff_02_audit.md", "路径 B 证据审查交接"),
        ("evidence/personal_runs/artifacts/g9_bfcl/README.md", "G9 BFCL 离线最小实跑证据"),
        ("evidence/personal_runs/artifacts/ocr/README.md", "截图 OCR 入库辅助回归"),
    ]},
]
for _s in STATIONS:
    DOC_GROUPS.append({
        "label": f"第 {_s['num']} 站 · {_s['title']}",
        "items": [(f"stations/{_s['id']}/{name}", label) for name, label in STATION_DOCS],
    })
DOC_GROUPS += [
    {"label": "提示词库", "items": [
        ("prompt_lab/library.md", "提示词库"),
        ("prompt_lab/README.md", "说明"),
        ("prompt_lab/rubric.md", "评测 rubric"),
        ("prompt_lab/benchmarks.md", "评测基准调研"),
    ]},
    {"label": "材料入库与溯源", "items": [
        ("prompt_lab/corpus_cleaning.md", "语料清洗记录"),
        ("prompt_lab/intake_playbook.md", "材料入库方案"),
        ("prompt_lab/notes/notes_ideas.md", "随手记思路汇总"),
        ("prompt_lab/notes/synthesis.md", "随手记提示词归纳"),
    ]},
    {"label": "批次归档", "items": [
        ("prompt_lab/batches/notes_batch3.md", "第三批材料盘点"),
        ("prompt_lab/batches/notes_batch4.md", "第四批材料盘点"),
        ("prompt_lab/batches/notes_batch5.md", "第五批材料盘点"),
        ("prompt_lab/batches/notes_batch6.md", "第六批材料盘点"),
        ("prompt_lab/batches/notes_batch7.md", "第七批材料盘点"),
        ("prompt_lab/batches/notes_batch8.md", "第八批材料盘点"),
        ("prompt_lab/batches/closure_batch4.md", "第四批落地闭环"),
    ]},
    {"label": "概念词典与三源对账", "items": [
        ("docs/concept-glossary.md", "术语与概念词典（272 条）"),
        ("docs/job-market-terms.md", "岗位招聘术语提及分析"),
        ("docs/concept-reconciliation.md", "跨项目与调研文章概念对账"),
    ]},
    {"label": "调研", "items": [
        ("research/concept_expansion_1224/README.md", "概念知识三源扩充调研说明"),
        ("research/agent_surface_and_rea/README.md", "指令面治理调研说明"),
        ("research/agent_surface_and_rea/调研报告_指令面治理.md", "指令面治理调研报告"),
        ("research/agent_surface_and_rea/REA_skill_逆向拆解.md", "REA skill 逆向拆解"),
        ("research/agent_surface_and_rea/85个界面交互术语.md", "85 个界面交互术语"),
        ("research/hello_agents/拆解报告.md", "hello-agents 深度拆解"),
        ("research/agent_ecosystem_2026/README.md", "外部生态扩展说明"),
        ("research/agent_ecosystem_2026/外部生态与概念边界扩展调研.md", "外部生态与概念边界扩展"),
        ("research/agent_practices_1223/README.md", "Agent 工程实践调研说明"),
        ("research/agent_practices_1223/调研报告_Agent工程实践11篇.md", "11 篇 Agent 工程实践调研报告"),
        ("research/agent_practices_1223/REA_逆向拆解_11篇系统.md", "11 篇系统 REA 逆向拆解"),
        ("research/foundation_spatial_1223/README.md", "基座模型与空间智能调研说明"),
        ("research/foundation_spatial_1223/调研报告_基座模型与空间智能3篇.md", "3 篇基座模型与空间智能调研报告"),
        ("research/foundation_spatial_1223/REA_逆向拆解_3篇系统.md", "3 篇系统 REA 逆向拆解"),
        ("research/agent_frameworks_top10_1224/README.md", "Agent 框架 TOP10 复核与 DeerFlow 拆解说明"),
        ("research/agent_frameworks_top10_1224/调研报告_Agent框架TOP10复核与DeerFlow拆解.md", "Agent 框架 TOP10 复核与 DeerFlow 拆解报告"),
        ("research/agent_harness_minimal_1224/README.md", "手搓 Agent Harness 文章调研说明"),
        ("research/agent_harness_minimal_1224/调研报告_从0到1手搓AgentHarness.md", "手搓 Agent Harness 文章调研报告"),
        ("research/agent_harness_minimal_1224/REA_逆向拆解_最小AgentHarness.md", "最小 Agent Harness REA 逆向拆解"),
        ("research/dots_lifearena_lifeworld_1224/README.md", "Dots LifeArena 与 LifeWorld 调研说明"),
        ("research/dots_lifearena_lifeworld_1224/调研报告_Dots_LifeArena与LifeWorld.md", "Dots LifeArena 与 LifeWorld 调研报告"),
        ("research/dots_lifearena_lifeworld_1224/REA_逆向拆解_LifeArena与LifeWorld.md", "LifeArena 与 LifeWorld REA 逆向拆解"),
        ("research/qoder_video_agent_1224/README.md", "Qoder 视频 Agent 文章调研说明"),
        ("research/qoder_video_agent_1224/调研报告_Qoder视频Agent工程实践.md", "Qoder 视频 Agent 工程实践调研报告"),
        ("research/qoder_video_agent_1224/REA_逆向拆解_Qoder视频Agent.md", "Qoder 视频 Agent REA 逆向拆解"),
        ("research/deltascience_v11_1224/README.md", "DeltaScience v1.1 文章调研说明"),
        ("research/deltascience_v11_1224/调研报告_DeltaScience_v1.1.md", "DeltaScience v1.1 科研评测系统调研报告"),
        ("research/deltascience_v11_1224/REA_逆向拆解_DeltaScience_v1.1.md", "DeltaScience v1.1 REA 逆向拆解"),
        ("research/bigtech_agent_architecture_1229/README.md", "三巨头 Agent 工程路线调研说明"),
        ("research/bigtech_agent_architecture_1229/调研报告_Claude_OpenAI_Google_Agent工程路线.md", "三巨头 Agent 工程路线调研报告"),
        ("research/bigtech_agent_architecture_1229/REA_逆向拆解_三巨头Agent体系.md", "三巨头 Agent 体系 REA 逆向拆解"),
        ("research/five_articles_1230/README.md", "五篇文章调研说明（2026-12-30）"),
        ("research/five_articles_1230/调研报告_五篇文章全文深读与回源.md", "五篇文章全文深读与回源调研报告"),
        ("research/five_articles_1230/REA_逆向拆解_五篇文章.md", "五篇文章 REA 逆向拆解"),
    ]},
    {"label": "仓库审计", "items": [
        ("docs/audits/2026-12-22-repository-cleanup.md", "仓库审计报告"),
    ]},
    {"label": "每日认知拓展", "items": [
        ("docs/每日认知拓展/index.md", "每日认知拓展索引"),
        ("docs/每日认知拓展/2026-12-23_必要多样性.md", "每日认知拓展 · 必要多样性"),
        ("docs/每日认知拓展/2026-12-24_上下文位置效应.md", "每日认知拓展 · 上下文位置效应"),
        ("docs/每日认知拓展/2026-12-27_率失真.md", "每日认知拓展 · 率失真"),
        ("docs/每日认知拓展/2026-12-31_链接腐烂.md", "每日认知拓展 · 链接腐烂"),
    ]},
]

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
    listed = [rel for group in DOC_GROUPS for rel, _ in group["items"]]
    missing = [rel for rel in listed if not (ROOT / rel).exists()]
    if missing:
        raise SystemExit(f"build_index: 文档不存在: {missing}")
    docs = {rel: (ROOT / rel).read_text(encoding="utf-8") for rel in listed}
    extra = sorted(
        p.relative_to(ROOT).as_posix()
        for p in ROOT.rglob("*.md")
        if ".venv" not in p.parts and ".ctx" not in p.parts and ".github" not in p.parts and ".pytest_cache" not in p.parts and p.relative_to(ROOT).as_posix() not in docs
    )
    if extra:
        raise SystemExit(f"build_index: 以下 Markdown 未加入 DOC_GROUPS: {extra}")
    lib = [{"label": g["label"], "items": [{"p": rel, "l": label} for rel, label in g["items"]]} for g in DOC_GROUPS]
    return lib, docs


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


def render_sidebar():
    rows = []
    for s in STATIONS:
        doc = f"stations/{s['id']}/讲义.md"
        href = "#/doc/" + quote(doc)
        title = f"{s['num']} {s['title']} · 讲义"
        rows.append(
            f'          <li><a href="{href}" data-doc="{doc}" data-t="{s["num"]} {s["title"]}" title="{title}"><i>{s["num"]}</i>{s["nav"]}</a></li>'
        )
    return "\n".join(rows)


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
        f'<p class="sec-lead pl-lead">{total} 条提示词来自参考项目、对话记录、随手记与独立调研，按 {len(tax["categories"])} 类整理，先清洗再评测。'
        "每条优化版都有中文与 English 两版，卡片里【】与 [] 中是可直接替换的待填字段，切换右上角语言即可对照；"
        "静态契约分只查要素齐不齐，评测 rubric、12 条黑盒用例与静态评测报告都是给 AI 用的判据和数据；"
        "真实模型黑盒 A/B 由助手在本地 Ollama 上代跑，结果见《三条实证路径》。</p>\n"
        f'          <p class="pl-counts">{src}，合计 <b>{total}</b> 条；{act}。每条保留来源、原版、问题、优化版与改动理由。</p>'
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
        "<!--SIDE_STATIONS-->": render_sidebar(),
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
    doc_lib, docs = collect_docs()
    transform = public_text.build_transformer(doc_lib)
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
    html = html.replace("__DOCS__", js_json(docs))
    html = html.replace("__LEARNING_MAP__", js_json(LEARNING_MAP["root"]))
    html = html.replace("__FLASHCARDS__", js_json(FLASHCARDS["cards"]))
    return html, len(docs), len(doc_lib), len(prompts)


def main():
    html, n_docs, n_groups, n_prompts = build_html()
    (ROOT / "index.html").write_text(html, encoding="utf-8", newline="\n")
    print(f"index.html written: {len(html)} chars, {n_docs} docs embedded, {n_groups} groups, {n_prompts} prompts")


if __name__ == "__main__":
    main()