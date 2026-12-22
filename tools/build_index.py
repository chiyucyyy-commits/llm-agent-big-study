import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TPL = Path(__file__).resolve().parent / "index_template"
DATA = json.loads((ROOT / "data" / "roadmap.json").read_text(encoding="utf-8"))
NODES = [
    {k: n[k] for k in ("id", "title", "domain", "purpose", "trigger", "inputs", "outputs", "evidence", "status", "source")}
    for n in DATA["nodes"]
]
RELATIONS = DATA["relations"]

STATIONS = [
    {
        "id": "00_baseline", "num": "00", "depth": "认知", "title": "基线与地图",
        "goal": "解剖一次 LLM 调用：messages、system、采样、上下文窗口、token、成本与流式；Transformer 只讲到能解释幻觉、窗口与计费；先做前测。",
        "anchors": "ai/client.py · ai/model_registry.py · ai/pricing.py · ai/llm_errors.py",
        "repro": "llm_call_anatomy.py",
    },
    {
        "id": "01_prompt", "num": "01", "depth": "核心", "title": "Prompt 层",
        "goal": "把指令、格式、示例、约束写成可检验契约；理解 Prompt 的确定性边界；改一句 Prompt 用同一套题前后对照。",
        "anchors": "ai/prompts.py · skills_hub/ai_flavor.py · SOP_指令面治理",
        "repro": "prompt_ab.py",
    },
    {
        "id": "02_context_rag", "num": "02", "depth": "核心", "title": "Context 层与 RAG",
        "goal": "上下文预算与装配；BM25、向量、混合检索；切块、rerank、增量维护；来源分层与冲突显式化；知识库成本在整理不在检索。",
        "anchors": "rag/ · knowledge_map/ · 百万上下文调研 · 知识库与评测基准三篇",
        "repro": "mini_rag.py",
    },
    {
        "id": "03_tools_interfaces", "num": "03", "depth": "核心", "title": "工具与接口",
        "goal": "Function Calling 的 schema、校验、错误处理、重试、超时、幂等；MCP 协议；CLI/MCP/SKILL 三层分工；不依赖框架手写 tool loop。",
        "anchors": "reference_mcp/ · ai/tool_audit.py · ai/hooks.py · kernel/",
        "repro": "mini_tool_loop.py",
    },
    {
        "id": "04_loop_harness", "num": "04", "depth": "核心", "title": "Agent Loop 与 Harness",
        "goal": "ReAct、规划、反思、停止条件、预算、超时、上下文重置、状态机、错误级联；Loop Engineering 管需求—执行—验证—迭代的外循环。",
        "anchors": "ai/orchestrator.py · ai/routing.py · ai/plans.py · kernel/bus.py · kernel/lifecycle.py",
        "repro": "mini_harness.py",
    },
    {
        "id": "05_memory_state", "num": "05", "depth": "核心", "title": "Memory 与跨会话状态",
        "goal": "一次会话结束 Loop 就死了；AGENTS / MEMORY / USER 三文件；MEMORY 升格 AGENTS 必须由人做；记忆的准入、检索、遗忘与冲突。",
        "anchors": "ai/memory.py · ai/memory_candidates.py · ai/context_segments.py",
        "repro": "memory_lifecycle.py",
    },
    {
        "id": "06_multi_agent_graph", "num": "06", "depth": "核心", "title": "Multi-Agent 与 Graph",
        "goal": "角色分工让错误可归因、让权限可分配；handoff 与共享上下文；确定性冲突判定；判定权、评测权、生成权分开，识别自评自嗨与讨好型评测。",
        "anchors": "ai/orchestrator.py 四角色两阶段 · ai/personas.py · 智能体技能图谱",
        "repro": "mini_graph.py",
    },
    {
        "id": "07_eval_evidence", "num": "07", "depth": "核心", "title": "评测与证据",
        "goal": "贯穿 0–6 站：Turn/Session/Trace/Outcome 四层；规则主判、LLM 辅助、人工兜底；pass@N 与 pass^N；黄金集四类来源；Rubric 分层与反例；预注册、盲法、证据台账、RCA 与冻结对账。",
        "anchors": "docs/experiments/ · 证据强度台账 · matcher/evaluation.py · scripts/system_probe.py",
        "repro": "mini_eval.py",
    },
    {
        "id": "08_frameworks_finetune", "num": "08", "depth": "认知", "title": "框架与微调",
        "goal": "固定版本读 smolagents 与 LangGraph 核心循环并重写第 3、4 站最小复现，写清框架替你做了什么、多付了什么；微调只到决策层，不做训练。",
        "anchors": "smolagents 1.26.1 · LangGraph 1.2.25 · requirements.lock.txt",
        "repro": "smolagents_repro.py + langgraph_repro.py",
    },
    {
        "id": "09_capstone", "num": "09", "depth": "核心", "title": "综合实战",
        "goal": "在参考项目副本上二选一：给现有角色加一个工具并配 20 题评测，或做 50 条黄金集的 Agent 评测器并出报告；用第 7 站判据评自己。",
        "anchors": "eval/rubric_capstone.md · capstone_evaluator.py · dry_run.ps1",
        "repro": "capstone_evaluator.py",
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
        ("capabilities.md", "能力终点"),
        ("roadmap.md", "路线与对账"),
        ("external_landscape.md", "外部生态调研"),
        ("sources.md", "来源清单"),
        ("misconceptions.md", "误区清单"),
        ("known_uncertainties.md", "已知不确定"),
        ("coverage-gap.md", "覆盖差距"),
        ("CHANGELOG.md", "变更记录"),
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
        ("prompt_lab/corpus_cleaning.md", "语料清洗记录"),
        ("prompt_lab/notes_ideas.md", "随手记思路汇总"),
        ("prompt_lab/notes_batch3.md", "第三批材料盘点"),
        ("prompt_lab/notes_batch4.md", "第四批材料盘点"),
        ("prompt_lab/notes_batch5.md", "第五批材料盘点"),
        ("prompt_lab/closure_batch4.md", "第四批落地闭环"),
        ("prompt_lab/intake_playbook.md", "材料入库方案"),
        ("prompt_lab/synthesis.md", "随手记提示词归纳"),
        ("prompt_lab/benchmarks.md", "评测基准调研"),
        ("prompt_lab/rubric.md", "评测 rubric"),
    ]},
    {"label": "调研", "items": [
        ("research/agent_surface_and_rea/README.md", "指令面治理调研说明"),
        ("research/agent_surface_and_rea/调研报告_指令面治理.md", "指令面治理调研报告"),
        ("research/agent_surface_and_rea/REA_skill_逆向拆解.md", "REA skill 逆向拆解"),
        ("research/agent_surface_and_rea/85个界面交互术语.md", "85 个界面交互术语"),
        ("research/hello_agents/拆解报告.md", "hello-agents 深度拆解"),
    ]},
]

# 提示词库数字承诺（tools/audit_agent_surface.py 会核对本文件与 index.html 里的条数）
PROMPT_COUNTS = (
    '<p class="sec-lead pl-lead">64 条提示词来自参考项目、对话记录、随手记与独立调研，按 10 类整理，先清洗再评测。'
    "每条优化版都有中文与 English 两版，卡片里【】与 [] 中是可直接替换的待填字段，切换右上角语言即可对照；"
    "静态契约分只查要素齐不齐，评测 rubric、12 条黑盒用例与静态评测报告都是给 AI 用的判据和数据；"
    "真实模型黑盒 A/B 由助手在本地 Ollama 上代跑，结果见 eval/personal_paths.md。</p>\n"
    '          <p class="pl-counts">参考项目 <b>9</b> · 独立调研 <b>5</b> · 对话记录 <b>6</b> · 平台原创 <b>13</b> · 随手记 <b>31</b>，'
    "合计 <b>64</b> 条；42 条改写、3 条保留、19 条新增。每条保留来源、原版、问题、优化版与改动理由。</p>"
)


def check_prompt_counts(data):
    stats = data.get("stats", {})
    src = stats.get("by_source_type", {})
    act = stats.get("by_action", {})
    cat_n = len((data.get("taxonomy") or {}).get("categories", {}))
    want = {
        "total": stats.get("total", len(data.get("entries", []))),
        "cats": cat_n,
        "src": [src.get("reference_project", 0), src.get("research", 0), src.get("chat_log", 0), src.get("platform", 0), src.get("notes", 0)],
        "act": [act.get("revise", 0), act.get("keep", 0), act.get("new", 0)],
    }
    m_total = re.search(r"<p[^>]*>(\d+) 条提示词来自", PROMPT_COUNTS)
    m_sum = re.search(r"合计 <b>(\d+)</b> 条", PROMPT_COUNTS)
    m_cats = re.search(r"按 (\d+) 类整理", PROMPT_COUNTS)
    m_src = re.search(r"参考项目 <b>(\d+)</b> · 独立调研 <b>(\d+)</b> · 对话记录 <b>(\d+)</b> · 平台原创 <b>(\d+)</b> · 随手记 <b>(\d+)</b>", PROMPT_COUNTS)
    m_act = re.search(r"(\d+) 条改写、(\d+) 条保留、(\d+) 条新增", PROMPT_COUNTS)
    got = {
        "total": [int(m_total.group(1)) if m_total else None, int(m_sum.group(1)) if m_sum else None],
        "cats": int(m_cats.group(1)) if m_cats else None,
        "src": [int(x) for x in m_src.groups()] if m_src else None,
        "act": [int(x) for x in m_act.groups()] if m_act else None,
    }
    if got["total"] != [want["total"], want["total"]] or got["cats"] != want["cats"] or got["src"] != want["src"] or got["act"] != want["act"]:
        raise SystemExit(f"build_index: PROMPT_COUNTS 与 prompts.json stats 不一致: 文案={got} 数据={want}，请同步 PROMPT_COUNTS")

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
        if ".venv" not in p.parts and ".ctx" not in p.parts and p.relative_to(ROOT).as_posix() not in docs
    )
    if extra:
        raise SystemExit(f"build_index: 以下 Markdown 未加入 DOC_GROUPS: {extra}")
    lib = [{"label": g["label"], "items": [{"p": rel, "l": label} for rel, label in g["items"]]} for g in DOC_GROUPS]
    return lib, docs


def collect_prompts():
    path = ROOT / "prompt_lab" / "prompts.json"
    data = json.loads(path.read_text(encoding="utf-8"))
    check_prompt_counts(data)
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
    taxonomy = data.get("taxonomy", {})
    return entries, taxonomy


def js_json(obj):
    return (
        json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )


def build_html():
    style = (TPL / "style.css").read_text(encoding="utf-8")
    body = (TPL / "body.html").read_text(encoding="utf-8")
    script = (TPL / "app.js").read_text(encoding="utf-8")
    doc_lib, docs = collect_docs()
    prompts, taxonomy = collect_prompts()
    m = re.search(r"<dt>(\d+)</dt><dd>条提示词 · 中英双语</dd>", body)
    if not m or int(m.group(1)) != len(prompts):
        raise SystemExit(f"build_index: body.html 首页数字“条提示词”与 prompts.json 不一致: 模板={m.group(1) if m else None} 数据={len(prompts)}")
    ev = json.loads((ROOT / "evidence" / "prompt_library_eval.json").read_text(encoding="utf-8"))["summary"]
    claim = f"静态契约 {ev['original_mean']:.2f} → {ev['optimized_mean']:.2f}（{ev['entries']} 条，满分 20，{ev['checks_passed']}/{ev['checks_total']} 条不变量通过）"
    if claim not in body:
        raise SystemExit(f"build_index: body.html 静态契约数字与 evidence/prompt_library_eval.json 不一致，应为: {claim}")

    html = body.replace("/*__STYLE__*/", style).replace("/*__SCRIPT__*/", script)
    html = html.replace("<!--PROMPT_COUNTS-->", PROMPT_COUNTS)
    html = html.replace("__STATIONS__", js_json(STATIONS))
    html = html.replace("__NODES__", js_json(NODES))
    html = html.replace("__RELATIONS__", js_json(RELATIONS))
    html = html.replace("__PROMPTS__", js_json(prompts))
    html = html.replace("__PROMPT_TAXONOMY__", js_json(taxonomy))
    html = html.replace("__DOC_LIB__", js_json(doc_lib))
    html = html.replace("__DOCS__", js_json(docs))
    return html, len(docs), len(doc_lib), len(prompts)


def main():
    html, n_docs, n_groups, n_prompts = build_html()
    (ROOT / "index.html").write_text(html, encoding="utf-8")
    print(f"index.html written: {len(html)} chars, {n_docs} docs embedded, {n_groups} groups, {n_prompts} prompts")


if __name__ == "__main__":
    main()