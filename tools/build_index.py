import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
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
        "id": "09_capstone", "num": "09", "depth": "核心", "title": "结业实战",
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
        ("eval/rubric_capstone.md", "结业 rubric"),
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


def js_json(obj):
    return (
        json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        .replace("<", "\\u003c")
        .replace(">", "\\u003e")
        .replace("&", "\\u0026")
    )


TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>LLM Agent Big Study · 池鱼cy 著｜让AI更会用AI</title>
<meta name="author" content="池鱼cy">
<meta name="copyright" content="© 池鱼cy · 让AI更会用AI">
<meta name="description" content="LLM Agent Big Study：池鱼cy著，五层骨架，十站路线，每站五件套：讲义、可运行复现、真实项目锚点、失败样本与诊断题。让AI更会用AI。">
<meta name="theme-color" content="#fcfcfa">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 32 32'%3E%3Crect width='32' height='32' fill='%23161616'/%3E%3Cpath d='M9 7v18h14' fill='none' stroke='%23ffffff' stroke-width='3'/%3E%3Crect x='18' y='7' width='6' height='6' fill='%232f56c8'/%3E%3C/svg%3E">
<style>
:root{--paper:#fcfcfa;--surface:#ffffff;--tint:#f4f4f0;--ink:#161616;--ink-2:#2e2e2b;--muted:#57574f;--faint:#6f6f68;--line:#e4e3dd;--line-strong:#c8c6bd;--accent:#1f3d99;--accent-hover:#162d75;--accent-soft:#eaeffb;--warn:#9c3a1b;--warn-soft:#fbf0e9;--code-bg:#1c1c1a;--code-ink:#ecebe4;--code-faint:#9c9a90;--serif:"Noto Serif SC","Songti SC","Source Han Serif SC","SimSun",Georgia,serif;--sans:"Noto Sans SC","PingFang SC","Microsoft YaHei",system-ui,sans-serif;--mono:"Cascadia Mono","SF Mono",Consolas,"Liberation Mono",monospace;--header-h:56px;--radius:3px}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:calc(var(--header-h) + 20px);-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);font-size:15.5px;line-height:1.75;-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;text-rendering:optimizeLegibility}
a{color:inherit;text-decoration:none}
button{font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer;-webkit-tap-highlight-color:transparent}
h1,h2,h3{font-family:var(--sans);margin:0}
p{margin:0}
:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:2px}
::selection{background:rgba(31,61,153,.18)}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
.skip{position:fixed;top:10px;inset-inline-start:12px;z-index:100;padding:8px 14px;background:var(--ink);color:#fff;border-radius:var(--radius);font-size:13px;transform:translateY(-180%);transition:transform .16s}
.skip:focus{transform:none}
.wrap{width:min(1180px,calc(100% - 48px));margin-inline:auto}
.top{position:sticky;top:0;z-index:40;background:var(--paper);border-bottom:1px solid var(--line)}
.top-inner{display:flex;align-items:center;gap:18px;min-height:var(--header-h)}
.brand{display:flex;align-items:baseline;gap:12px;min-width:0;white-space:nowrap}
.brand b{font-weight:800;font-size:16px;letter-spacing:-.01em}
.brand span{font-size:12.5px;color:var(--faint);overflow:hidden;text-overflow:ellipsis}
.top-right{margin-inline-start:auto;display:flex;align-items:center;gap:14px;flex-shrink:0}
.progress-mini{font-size:12.5px;color:var(--muted);font-variant-numeric:tabular-nums;white-space:nowrap}
.top-docs{display:inline-flex;align-items:center;min-height:32px;padding:0 13px;border:1px solid var(--ink);border-radius:var(--radius);font-size:13px;font-weight:600;background:var(--ink);color:#fff;white-space:nowrap;transition:background-color .15s,border-color .15s}
.layout{display:grid;grid-template-columns:180px minmax(0,1fr);gap:72px;align-items:start;padding-bottom:88px}
.toc{position:sticky;top:calc(var(--header-h) + 28px);max-height:calc(100vh - var(--header-h) - 56px);overflow-y:auto;padding:4px 0 8px;font-size:13px;line-height:1.5;scrollbar-width:thin}
.toc ol{list-style:none;margin:0;padding:0}
.toc a{display:flex;align-items:baseline;gap:8px;padding:5px 0;color:var(--muted);transition:color .12s}
.toc a .n{flex-shrink:0;width:18px;font-family:var(--serif);font-size:12.5px;color:var(--faint);font-variant-numeric:tabular-nums}
.toc a[aria-current="true"]{color:var(--accent);font-weight:600}
.toc a[aria-current="true"] .n{color:var(--accent)}
.toc-sep{margin:12px 0;border-top:1px solid var(--line)}
.toc-stations a{padding:4px 0;font-size:12.5px}
.toc-stations a .n{width:20px;font-family:var(--mono);font-size:11.5px}
main{min-width:0;outline:none}
.intro{padding:64px 0 8px}
.byline{margin:0 0 18px;font-size:13px;color:var(--muted);font-weight:500}
.byline span{margin:0 6px;color:var(--line-strong)}
.intro h1{margin:0;font-size:clamp(40px,5.2vw,62px);line-height:1.16;font-weight:900;letter-spacing:-.03em;text-wrap:balance}
.intro h1 em{font-style:normal;color:var(--accent);white-space:nowrap}
.lede{margin:24px 0 0;max-width:33em;font-family:var(--serif);font-size:17.5px;line-height:1.9;color:var(--ink-2);text-wrap:pretty}
.actions{display:flex;flex-wrap:wrap;align-items:center;gap:10px 12px;margin-top:28px}
.btn{display:inline-flex;align-items:center;min-height:42px;padding:0 20px;border:1px solid var(--ink);border-radius:var(--radius);font-size:14px;font-weight:600;background:transparent;color:var(--ink);transition:background-color .15s,color .15s,border-color .15s}
.btn.solid{background:var(--ink);color:#fff}
.text-link{display:inline-flex;align-items:center;min-height:42px;padding:0 8px;font-size:14px;color:var(--accent)}
.facts-line{margin:32px 0 0;padding-top:14px;border-top:1px solid var(--line);font-size:12.5px;color:var(--muted);line-height:1.9;font-variant-numeric:tabular-nums;text-wrap:pretty}
.footnote{margin:6px 0 0;font-size:12.5px;color:var(--faint);line-height:1.85;max-width:46em;text-wrap:pretty}
.sec{margin-top:64px;padding-top:24px;border-top:1px solid var(--ink);scroll-margin-top:calc(var(--header-h) + 12px)}
.sec h2{display:flex;align-items:baseline;gap:12px;margin:0 0 14px;font-size:28px;line-height:1.3;font-weight:800;letter-spacing:-.02em}
.sec h2 .ch{flex-shrink:0;font-family:var(--serif);font-size:20px;font-weight:700;color:var(--accent);letter-spacing:0}
.sec-lead{margin:0 0 22px;max-width:44em;font-size:15px;line-height:1.85;color:var(--muted);text-wrap:pretty}
.sec-lead kbd{padding:0 5px;border:1px solid var(--line-strong);border-radius:2px;background:var(--surface);font-family:var(--mono);font-size:.85em;color:var(--ink-2)}
.sec-foot{margin:14px 0 0;font-size:13px;color:var(--faint)}
.progress-row{display:flex;align-items:center;gap:14px;margin:2px 0 8px;font-size:12.5px;color:var(--muted)}
.progress-label{white-space:nowrap}
.progress-track{flex:1;height:3px;background:#e8e7e1;overflow:hidden}
.progress-fill{display:block;height:100%;width:0;background:var(--accent);transition:width .3s}
.progress-text{color:var(--ink);font-variant-numeric:tabular-nums;white-space:nowrap;font-weight:500}
.progress-note{color:var(--faint);white-space:nowrap}
.stations{border-bottom:1px solid var(--line)}
.station{display:grid;grid-template-columns:52px minmax(0,1fr) auto;column-gap:18px;padding:20px 10px 18px;margin-inline:-10px;border-top:1px solid var(--line);transition:background-color .15s}
.station-num{padding-top:3px;font-family:var(--serif);font-size:22px;font-weight:700;line-height:1.2;color:var(--accent);font-variant-numeric:tabular-nums}
.station-head{display:flex;align-items:baseline;gap:10px;flex-wrap:wrap}
.station h3{margin:0;font-size:19px;line-height:1.4;font-weight:700;letter-spacing:-.01em}
.station-depth{font-size:12px;font-weight:500;white-space:nowrap}
.station-depth.is-core{color:var(--accent)}
.station-depth.is-cog{color:var(--warn)}
.station .goal{margin:5px 0 0;color:var(--muted);font-size:13.5px;line-height:1.8;text-wrap:pretty}
.station .anchors{margin:8px 0 0;font-family:var(--mono);font-size:12px;line-height:1.7;color:var(--faint);overflow-wrap:anywhere}
.station .files{display:flex;flex-wrap:wrap;gap:2px 18px;margin-top:10px;font-size:13px}
.files a{color:var(--accent);white-space:nowrap}
.done{display:inline-flex;align-items:center;gap:6px;font-size:12.5px;color:var(--muted);cursor:pointer;user-select:none;white-space:nowrap;padding-top:4px}
.done input{width:15px;height:15px;margin:0;accent-color:var(--accent);cursor:pointer}
.station.is-done{background:#f8f8f4}
.station.is-done .station-num{color:var(--faint)}
.layers{border-bottom:1px solid var(--line)}
.layer{display:grid;grid-template-columns:minmax(96px,160px) minmax(0,1fr) auto;align-items:baseline;gap:6px 24px;padding:14px 0;border-top:1px solid var(--line)}
.layer h3{margin:0;font-size:18px;font-weight:700;letter-spacing:0}
.layer .q{margin:0;font-size:14px;color:var(--ink-2)}
.layer .where{font-size:12.5px;color:var(--muted);white-space:nowrap}
.layer.l2{padding-inline-start:26px}
.layer.l3{padding-inline-start:52px}
.layer.l4{padding-inline-start:78px}
.layer.l5{padding-inline-start:104px}
.graph-layout{display:grid;grid-template-columns:minmax(0,1fr) 268px;gap:20px;align-items:stretch}
.graph-box{min-width:0;display:flex;flex-direction:column;padding:10px 10px 8px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius)}
.graph-scroll{overflow-x:auto;overscroll-behavior:contain;border-radius:2px;scrollbar-width:thin}
.graph-scroll:focus-visible{outline-offset:2px}
svg#graph{display:block;width:100%;min-width:640px;height:auto}
.legend{display:flex;flex-wrap:wrap;gap:2px 16px;padding:8px 6px 2px;font-size:12px;color:var(--muted)}
.legend button{display:inline-flex;align-items:center;gap:6px;min-height:28px;padding:0 2px;font-size:12px;color:var(--muted)}
.legend button.active{color:var(--ink);font-weight:600;text-decoration:underline;text-underline-offset:3px;text-decoration-color:var(--c)}
.legend i{display:inline-block;width:14px;height:2px;background:var(--c);flex-shrink:0}
.legend b{font-weight:500;font-variant-numeric:tabular-nums;color:var(--faint)}
.node-detail{min-width:0;padding:18px 20px 16px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius)}
.nd-top{display:flex;align-items:center;justify-content:space-between;gap:8px;margin-bottom:8px;font-size:12px;color:var(--faint)}
.nd-id{font-family:var(--mono);font-size:11.5px;color:var(--accent)}
.nd-domain{text-align:right}
.nd-title{margin:0 0 8px;font-size:18px;line-height:1.4;font-weight:700}
.nd-purpose{margin:0 0 12px;font-size:13px;line-height:1.8;color:var(--muted);text-wrap:pretty}
.nd-row{display:grid;grid-template-columns:38px minmax(0,1fr);gap:8px;padding:7px 0;border-top:1px solid var(--line);font-size:12.5px;line-height:1.7}
.nd-row span:first-child{color:var(--faint)}
.nd-row span:last-child{color:var(--ink-2);overflow-wrap:anywhere}
.nd-rel{margin:12px 0 0;padding:0;list-style:none;display:flex;flex-direction:column;gap:6px;font-size:12px;color:var(--muted)}
.nd-rel li{display:grid;grid-template-columns:88px minmax(0,1fr);gap:8px;line-height:1.6}
.nd-rel em{font-style:normal;font-family:var(--mono);font-size:11px;color:var(--accent)}
.nd-src{margin:12px 0 0;padding-top:10px;border-top:1px solid var(--line);font-family:var(--mono);font-size:11px;line-height:1.7;color:var(--faint);overflow-wrap:anywhere}
.counts{margin:0 0 22px;padding:12px 0;border-top:1px solid var(--line);border-bottom:1px solid var(--line);font-size:13px;line-height:1.9;color:var(--muted);text-wrap:pretty}
.counts b{font-weight:600;color:var(--ink);font-variant-numeric:tabular-nums}
.blocks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:22px 48px}
.block{min-width:0}
.block h3{margin:0 0 8px;font-size:16.5px;font-weight:700}
.block p{margin:0 0 10px;font-size:13.5px;line-height:1.82;color:var(--muted);text-wrap:pretty}
.link-list{list-style:none;margin:0;padding:0;display:flex;flex-direction:column;gap:4px;font-size:13.5px}
.link-list a{color:var(--accent)}
.cmd{display:flex;align-items:center;gap:14px;margin-top:20px;padding:8px 10px 8px 16px;background:var(--code-bg);color:var(--code-ink);border-radius:var(--radius);font-family:var(--mono);font-size:12.5px;line-height:1.9}
.cmd code{flex:1;min-width:0;overflow-x:auto;padding-block:2px;scrollbar-width:thin;scrollbar-color:rgba(255,255,255,.22) transparent;font-family:inherit;white-space:nowrap;color:inherit}
.cmd .copy-btn{flex-shrink:0;padding:3px 10px;border:1px solid rgba(255,255,255,.2);border-radius:2px;font-family:var(--sans);font-size:12px;color:var(--code-faint)}
.entries{border-bottom:1px solid var(--line)}
.entry{display:grid;grid-template-columns:170px minmax(0,1fr);gap:6px 32px;padding:20px 0;border-top:1px solid var(--line)}
.entry h3{margin:0;font-size:17px;font-weight:700;line-height:1.5}
.entry p{margin:0;font-size:14px;line-height:1.85;color:var(--muted);text-wrap:pretty}
.entry .entry-links{display:flex;flex-wrap:wrap;gap:4px 18px;margin-top:8px;font-size:13px}
.entry-links a{color:var(--accent)}
.recon{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:24px 56px}
.recon h3{margin:0 0 10px;font-size:17px;font-weight:700}
.recon-list{margin:0;border-top:1px solid var(--ink)}
.recon-list div{display:grid;grid-template-columns:150px minmax(0,1fr);gap:14px;padding:9px 0;border-bottom:1px solid var(--line);font-size:13px;line-height:1.7}
.recon-list dt{font-weight:600;color:var(--ink)}
.recon-list dd{margin:0;color:var(--muted)}
.recon-summary{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px 28px;margin-top:30px;padding-top:16px;border-top:1px solid var(--line)}
.recon-summary div{min-width:0}
.recon-summary b{display:block;margin-bottom:4px;font-family:var(--serif);font-size:20px;line-height:1.3;color:var(--accent)}
.recon-summary p{margin:0;font-size:13px;line-height:1.8;color:var(--muted);text-wrap:pretty}
.steps{list-style:none;margin:0;padding:0;display:grid;grid-template-columns:repeat(3,minmax(0,1fr));gap:0 36px;border-top:1px solid var(--line)}
.step{min-width:0;padding:18px 0 0}
.step-num{display:block;margin-bottom:8px;font-size:12.5px;font-weight:600;color:var(--accent)}
.step h3{margin:0 0 6px;font-size:17px;font-weight:700}
.step p{margin:0;font-size:13.5px;line-height:1.82;color:var(--muted);text-wrap:pretty}
.step-links{display:flex;flex-direction:column;gap:4px;margin-top:10px;font-size:13px}
.step-links a{color:var(--accent)}
.outside{margin-top:16px;font-size:12.5px;line-height:1.85;color:var(--faint)}
.outside b{font-weight:600;color:var(--warn)}
.doc-index{columns:3;column-gap:36px;font-size:13px}
.doc-group{break-inside:avoid;margin:0 0 18px}
.doc-group h3{margin:0 0 4px;font-size:13px;font-weight:700;color:var(--ink)}
.doc-group ul{list-style:none;margin:0;padding:0}
.doc-group button{display:inline-block;padding:2px 0;color:var(--accent);text-align:start;font-size:13px;line-height:1.65}
footer{margin-top:24px;border-top:1px solid var(--ink);padding:22px 0 40px;font-size:12.5px;color:var(--muted)}
.foot-grid{display:flex;justify-content:space-between;align-items:baseline;gap:16px 40px;flex-wrap:wrap}
.foot-links{display:flex;flex-wrap:wrap;gap:2px 16px}
.foot-note{color:var(--faint)}
.reader{position:fixed;inset:0;z-index:60;display:none;flex-direction:column;background:var(--surface);color:var(--ink)}
.reader.open{display:flex}
body.reading{overflow:hidden}
.rd-bar{position:relative;display:flex;align-items:center;gap:12px;height:52px;padding:0 18px;border-bottom:1px solid var(--line);background:var(--surface);flex:none}
.rd-back,.rd-menu{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:32px;padding:0 12px;border:1px solid var(--line-strong);background:var(--surface);border-radius:var(--radius);font-size:13px;color:var(--ink);white-space:nowrap;transition:border-color .12s,color .12s}
.rd-menu{display:none}
.rd-crumb{display:flex;align-items:center;gap:8px;min-width:0;font-size:12.5px;color:var(--faint);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rd-crumb b{font-weight:400;color:var(--muted);overflow:hidden;text-overflow:ellipsis}
.rd-crumb i{font-style:normal;color:var(--line-strong)}
.rd-crumb span{color:var(--ink);font-weight:500}
.rd-bar-right{margin-inline-start:auto;display:flex;align-items:center;gap:8px}
.rd-raw{display:inline-flex;align-items:center;min-height:32px;padding:0 8px;font-size:12.5px;color:var(--accent);white-space:nowrap}
.rd-progress{position:absolute;inset-inline:0;bottom:-1px;height:2px;pointer-events:none}
.rd-progress i{display:block;height:100%;width:0;background:var(--accent);transition:width .1s linear}
.rd-body{position:relative;flex:1;min-height:0;display:grid;grid-template-columns:280px minmax(0,1fr)}
.rd-side{z-index:2;display:flex;flex-direction:column;min-height:0;border-inline-end:1px solid var(--line);background:#f8f8f5}
.rd-search{position:relative;padding:12px 12px 10px;border-bottom:1px solid var(--line)}
.rd-search input{width:100%;height:36px;padding:0 32px 0 10px;border:1px solid var(--line-strong);border-radius:var(--radius);background:var(--surface);font:inherit;font-size:13.5px;color:var(--ink);outline:none;transition:border-color .12s,box-shadow .12s}
.rd-search input::placeholder{color:var(--faint)}
.rd-search input:focus{border-color:var(--accent);box-shadow:0 0 0 2px rgba(31,61,153,.15)}
.rd-search kbd{position:absolute;inset-inline-end:22px;top:50%;transform:translateY(-50%);padding:0 6px;border:1px solid var(--line-strong);border-radius:2px;background:var(--surface);font-family:var(--mono);font-size:11px;line-height:18px;color:var(--faint);pointer-events:none}
.rd-search:focus-within kbd{opacity:0}
.rd-lib{flex:1;overflow-y:auto;overscroll-behavior:contain;padding:8px 8px 40px;scrollbar-width:thin}
.rd-group{margin-top:12px}
.rd-group:first-child{margin-top:2px}
.rd-group-title{margin:0;padding:4px 8px;font-family:var(--sans);font-size:11.5px;font-weight:600;letter-spacing:.02em;color:var(--faint)}
.rd-item{display:block;width:100%;padding:6px 10px;border-radius:2px;text-align:start;font-size:13.5px;line-height:1.55;color:var(--ink-2);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;transition:background-color .1s,color .1s}
.rd-hits{padding:2px 0 36px}
.rd-hits-sum{margin:0;padding:8px 10px 6px;font-size:11.5px;color:var(--faint)}
.rd-hit{display:block;width:100%;margin-top:2px;padding:10px;border-radius:2px;text-align:start;transition:background-color .1s}
.rd-hit b{display:block;font-size:13.5px;font-weight:600;color:var(--ink)}
.rd-hit small{display:block;margin-top:1px;font-family:var(--mono);font-size:10.5px;color:var(--faint);word-break:break-all}
.rd-hit p{margin-top:4px;font-size:12px;line-height:1.65;color:var(--muted);overflow-wrap:anywhere}
.rd-hit mark{padding:0 1px;background:#ffe9a8;color:var(--ink)}
.rd-main{position:relative;min-width:0;min-height:0;overflow-y:auto;overscroll-behavior:contain;background:var(--surface);outline:none;scrollbar-width:thin}
.rd-doc{display:grid;grid-template-columns:minmax(0,760px) 190px;gap:56px;justify-content:center;align-items:start;padding:44px 40px 128px}
.rd-doc.no-toc{grid-template-columns:minmax(0,760px)}
.rd-doc.no-toc .rd-toc{display:none}
.rd-article{min-width:0}
.rd-title{margin:0 0 12px;font-family:var(--serif);font-size:clamp(28px,3vw,38px);line-height:1.3;font-weight:700;letter-spacing:-.01em;text-wrap:balance}
.rd-meta{display:flex;flex-wrap:wrap;align-items:center;gap:4px 16px;margin-bottom:28px;padding-bottom:14px;border-bottom:1px solid var(--ink);font-size:12px;color:var(--faint)}
.rd-meta code{font-family:var(--mono);font-size:11.5px;color:var(--muted)}
.rd-content{font-family:var(--serif);font-size:16.5px;line-height:1.95;color:var(--ink-2);overflow-wrap:break-word;text-wrap:pretty}
.rd-content > :first-child{margin-top:0}
.rd-content h2{margin:46px 0 14px;padding-top:18px;border-top:1px solid var(--line);font-family:var(--sans);font-size:22px;line-height:1.4;font-weight:700;color:var(--ink)}
.rd-content h3{margin:30px 0 10px;font-family:var(--sans);font-size:18px;line-height:1.5;font-weight:700;color:var(--ink)}
.rd-content h4,.rd-content h5,.rd-content h6{margin:22px 0 8px;font-family:var(--sans);font-size:15.5px;color:var(--ink)}
.rd-content p{margin:0 0 14px}
.rd-content ul,.rd-content ol{margin:0 0 16px;padding-inline-start:1.4em}
.rd-content li{margin:4px 0}
.rd-content li::marker{color:var(--faint)}
.rd-content li > ul,.rd-content li > ol{margin:4px 0}
.rd-content code{padding:1px 5px;border-radius:2px;background:#f0efe9;font-family:var(--mono);font-size:.84em;color:#22221f;overflow-wrap:anywhere}
.rd-content a{color:var(--accent);text-decoration:underline;text-decoration-color:rgba(31,61,153,.4);text-decoration-thickness:1px;text-underline-offset:3px}
.rd-content strong{font-weight:700;color:var(--ink)}
.rd-content hr{margin:34px 0;border:0;border-top:1px solid var(--line)}
.rd-content img{display:block;max-width:100%;height:auto;margin:20px 0 22px;border:1px solid var(--line);border-radius:2px;background:var(--surface)}
.rd-content td img{margin:0}
.rd-content .codeblock{margin:16px 0 20px;border-radius:var(--radius);background:var(--code-bg);color:var(--code-ink);overflow:hidden}
.rd-content .code-head{display:flex;align-items:center;justify-content:space-between;padding:6px 14px;border-bottom:1px solid rgba(255,255,255,.08);font-family:var(--mono);font-size:11px;color:var(--code-faint)}
.rd-content .copy-btn{margin-inline-end:-4px;padding:2px 8px;border-radius:2px;font-size:11px;color:var(--code-faint)}
.rd-content .codeblock pre{margin:0;padding:12px 16px;overflow-x:auto;font-family:var(--mono);font-size:12.5px;line-height:1.75;tab-size:2}
.rd-content .codeblock code{padding:0;background:none;color:inherit;font-size:inherit;white-space:pre;overflow-wrap:normal}
.rd-content .table-wrap{margin:16px 0 22px;overflow-x:auto;border-top:1px solid var(--ink);border-bottom:1px solid var(--line)}
.rd-content table{width:100%;border-collapse:collapse;font-family:var(--sans);font-size:13px;line-height:1.7}
.rd-content th{padding:8px 12px;text-align:start;vertical-align:bottom;font-weight:600;color:var(--ink);white-space:nowrap;border-bottom:1px solid var(--line-strong);font-size:12.5px}
.rd-content td{padding:8px 12px;vertical-align:top;color:var(--ink-2);border-bottom:1px solid var(--line)}
.rd-content tr:last-child td{border-bottom:0}
.rd-content td code{font-size:11.5px;white-space:normal}
.rd-content blockquote{margin:18px 0 22px;padding:14px 20px 2px;border-top:1px solid var(--line-strong);border-bottom:1px solid var(--line-strong);background:#fafaf7}
.rd-content blockquote blockquote{background:transparent}
.rd-content blockquote h2{margin:4px 0 10px;padding-top:0;border-top:0;font-size:20px}
.rd-content blockquote h3{font-size:17px;margin:20px 0 8px}
.rd-content blockquote > :last-child,.rd-content .vol > :last-child{margin-bottom:12px}
.rd-content .vol{margin:20px 0;padding:12px 18px 2px;border:1px solid rgba(156,58,27,.32);border-radius:var(--radius);background:var(--warn-soft)}
.rd-content .vol-tag{margin:0 0 8px;font-family:var(--mono);font-size:11px;color:var(--warn)}
.rd-pager{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:12px;margin-top:48px;padding-top:20px;border-top:1px solid var(--line)}
.rd-page{display:flex;flex-direction:column;gap:2px;min-width:0;padding:12px 14px;border:1px solid var(--line);border-radius:var(--radius);background:var(--surface);text-align:start;transition:border-color .12s}
.rd-page small{font-size:11px;color:var(--faint)}
.rd-page span{font-size:13px;color:var(--ink);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rd-page.next{grid-column:2;text-align:end}
.rd-toc{position:sticky;top:32px;max-height:calc(100vh - 110px);overflow-y:auto;overscroll-behavior:contain;padding:4px 0;font-size:12px;scrollbar-width:thin}
.rd-toc-title{margin:0 0 8px;font-size:11.5px;font-weight:600;color:var(--faint)}
.rd-toc a{display:block;padding:4px 0;line-height:1.55;color:var(--muted);border-radius:2px}
.rd-toc a.lv3{padding-inline-start:12px;font-size:11.5px}
.rd-toc a.active{color:var(--accent);font-weight:600}
.rd-scrim{display:none}
@media (hover:hover){
.top-docs:hover{background:var(--accent);border-color:var(--accent)}
.btn:hover{border-color:var(--accent);color:var(--accent)}
.btn.solid:hover{background:var(--accent);color:#fff}
.text-link:hover,.rd-raw:hover{text-decoration:underline;text-underline-offset:3px}
.toc a:hover{color:var(--ink)}
.toc a[aria-current="true"]:hover{color:var(--accent)}
.station:hover{background:#f6f6f2}
.station.is-done:hover{background:#f4f4ef}
.files a:hover,.link-list a:hover,.entry-links a:hover,.step-links a:hover{text-decoration:underline;text-underline-offset:3px}
.legend button:hover{color:var(--ink)}
.cmd .copy-btn:hover{color:#fff;border-color:rgba(255,255,255,.45)}
.doc-group button:hover{text-decoration:underline;text-underline-offset:3px}
.foot-links a:hover{color:var(--accent);text-decoration:underline;text-underline-offset:3px}
.rd-back:hover,.rd-menu:hover{border-color:var(--ink);color:var(--accent)}
.rd-item:not(.active):hover,.rd-hit:hover{color:var(--ink);background:#efefea}
.rd-content a:hover{text-decoration-color:var(--accent)}
.rd-content .copy-btn:hover{color:#fff;background:rgba(255,255,255,.08)}
.rd-page:hover{border-color:var(--ink)}
.rd-toc a:hover{color:var(--ink)}
.rd-toc a.active:hover{color:var(--accent)}
}
.rd-item.active{color:var(--accent);background:var(--accent-soft);font-weight:600}
@media (max-width:1040px){
.rd-doc{grid-template-columns:minmax(0,760px);padding:38px 32px 110px}
.rd-toc{display:none}
.graph-layout{grid-template-columns:minmax(0,1fr)}
.blocks{grid-template-columns:minmax(0,1fr);gap:20px}
.doc-index{columns:2}
}
@media (max-width:1000px){
.layout{display:block;padding-bottom:64px}
.toc{position:static;max-height:none;overflow-x:auto;overflow-y:hidden;display:flex;gap:0 18px;flex-wrap:nowrap;white-space:nowrap;margin:0 -18px;padding:8px 18px;border-bottom:1px solid var(--line);font-size:13px;scrollbar-width:none}
.toc::-webkit-scrollbar{display:none}
.toc ol{display:flex;gap:0 18px}
.toc a{padding:4px 0}
.toc-sep,.toc ol.toc-stations{display:none}
.intro{padding-top:40px}
.sec{margin-top:48px}
}
@media (max-width:900px){
.recon{grid-template-columns:minmax(0,1fr);gap:26px}
.steps{grid-template-columns:minmax(0,1fr);gap:0}
.step{padding:16px 0 18px;border-bottom:1px solid var(--line)}
.recon-summary{grid-template-columns:repeat(2,minmax(0,1fr));gap:14px 28px}
.entry{grid-template-columns:minmax(0,1fr);gap:6px}
.rd-body{grid-template-columns:minmax(0,1fr)}
.rd-side{position:absolute;inset-block:0;inset-inline-start:0;width:min(84vw,320px);transform:translateX(-102%);transition:transform .2s ease;box-shadow:12px 0 32px -24px rgba(0,0,0,.4)}
.reader.side-open .rd-side{transform:none}
.rd-scrim{display:block;position:absolute;inset:0;z-index:1;background:rgba(22,22,22,.3);opacity:0;pointer-events:none;transition:opacity .2s}
.reader.side-open .rd-scrim{opacity:1;pointer-events:auto}
.rd-menu{display:inline-flex}
.rd-crumb{display:none}
.rd-doc{padding:28px 22px 96px}
.rd-bar{padding:0 12px;gap:8px}
.rd-search input{font-size:16px}
.rd-item{padding:9px 10px}
.rd-back,.rd-menu{min-height:38px}
}
@media (max-width:760px){
.layer{grid-template-columns:112px minmax(0,1fr);padding-block:12px}
.layer .where{grid-column:2;white-space:normal}
.layer.l2{padding-inline-start:14px}
.layer.l3{padding-inline-start:28px}
.layer.l4{padding-inline-start:42px}
.layer.l5{padding-inline-start:56px}
.doc-index{columns:1}
.brand span{display:none}
}
@media (max-width:640px){
.wrap{width:calc(100% - 36px)}
.intro h1{font-size:clamp(32px,9.4vw,42px)}
.lede{font-size:15.5px}
.station{grid-template-columns:38px minmax(0,1fr);column-gap:14px;padding-block:18px 16px}
.station .done{grid-column:2;padding-top:0}
.station-num{font-size:19px}
.station h3{font-size:17.5px}
.progress-note{display:none}
.recon-summary{grid-template-columns:minmax(0,1fr);gap:10px}
.recon-list div{grid-template-columns:minmax(0,1fr);gap:1px}
}
@media (prefers-reduced-motion:reduce){
html{scroll-behavior:auto}
*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}
}
@media print{
.top,.skip,.toc{display:none}
.layout{display:block}
.sec{break-inside:avoid}
}
</style>
</head>
<body>
<a class="skip" href="#main">跳到正文</a>
<header class="top">
  <div class="wrap top-inner">
    <a class="brand" href="#top" aria-label="LLM Agent Big Study，回到顶部"><b>LLM Agent Big Study</b><span>学习手册</span></a>
    <div class="top-right">
      <span class="progress-mini" id="miniProgress" aria-live="polite">已学 0 / 10</span>
      <a class="top-docs" href="#/doc/README.md">文档库</a>
    </div>
  </div>
</header>

<div class="layout wrap">
  <nav class="toc" id="pageToc" aria-label="本页目录">
    <ol>
      <li><a href="#stations"><span class="n">一</span>十站路线</a></li>
      <li><a href="#layers"><span class="n">二</span>五层骨架</a></li>
      <li><a href="#concepts"><span class="n">三</span>概念依赖</a></li>
      <li><a href="#promptlab"><span class="n">四</span>提示词库</a></li>
      <li><a href="#landscape"><span class="n">五</span>外部调研</a></li>
      <li><a href="#recon"><span class="n">六</span>路线对账</a></li>
      <li><a href="#testing"><span class="n">七</span>怎么测自己</a></li>
      <li><a href="#docs"><span class="n">八</span>文档索引</a></li>
    </ol>
    <div class="toc-sep" aria-hidden="true"></div>
    <ol class="toc-stations">
      <li><a href="#s-00"><span class="n">00</span>基线</a></li>
      <li><a href="#s-01"><span class="n">01</span>Prompt</a></li>
      <li><a href="#s-02"><span class="n">02</span>Context</a></li>
      <li><a href="#s-03"><span class="n">03</span>工具</a></li>
      <li><a href="#s-04"><span class="n">04</span>Loop</a></li>
      <li><a href="#s-05"><span class="n">05</span>记忆</a></li>
      <li><a href="#s-06"><span class="n">06</span>多智能体</a></li>
      <li><a href="#s-07"><span class="n">07</span>评测</a></li>
      <li><a href="#s-08"><span class="n">08</span>框架</a></li>
      <li><a href="#s-09"><span class="n">09</span>结业</a></li>
    </ol>
  </nav>

  <main id="main" tabindex="-1">
    <section class="intro" id="top">
      <p class="byline">池鱼cy 著<span>·</span>让AI更会用AI</p>
      <h1>从会用大模型，<br>到真正会做 <em>LLM Agent</em></h1>
      <p class="lede">五层骨架，十站路线。学完能独立写最小实现，也能对别人的实现给出有证据的判断。每一站都有讲义、可运行复现、真实项目锚点、失败样本与诊断题。</p>
      <div class="actions">
        <a class="btn solid" href="eval/pre_test.md">先做前测</a>
        <a class="btn" href="#stations">从第 0 站开始</a>
        <a class="text-link" href="README.md">使用说明</a>
      </div>
      <p class="facts-line">10 站 · 21 个概念节点 / 43 条关系 · 13/13 复现与预期输出一致 · 52 条提示词 · 100 条来源 + 19 条误区</p>
      <p class="footnote">复现实跑 13/13 一致 · Python 3.10 · Windows PowerShell。框架固定 smolagents 1.26.1 / LangGraph 1.2.25。实证路径与第二模型 A2 已由助手在本机代跑并留证，待用户审阅，详见 eval/personal_paths.md。</p>
    </section>

    <section id="stations" class="sec">
      <h2><span class="ch">一</span>十站路线</h2>
      <p class="sec-lead">核心 = 学完能独立做并能评别人做的；认知 = 能读懂、能判断何时用，不要求动手精通。</p>
      <div class="progress-row">
        <span class="progress-label">学习进度</span>
        <div class="progress-track" id="progressBar" role="progressbar" aria-label="学习进度" aria-valuemin="0" aria-valuemax="10" aria-valuenow="0"><span class="progress-fill" id="progressFill"></span></div>
        <span class="progress-text" id="progressText">已学 0 / 10</span>
        <span class="progress-note">进度只存在浏览器里</span>
      </div>
      <div class="stations" id="stationGrid"></div>
    </section>

    <section id="layers" class="sec">
      <h2><span class="ch">二</span>五层骨架</h2>
      <p class="sec-lead">Prompt → Context → Harness → Loop → Graph 是嵌套关系，不是并列的模块。外层不替代内层：没有好的 Context，Harness 只是空壳；没有好的 Harness，Loop 只会放大错误；没有 Graph，Loop 会只讨好评测集。</p>
      <div class="layers">
        <div class="layer l1"><h3>Graph</h3><p class="q">用什么治理结构防止 Loop 跑偏</p><span class="where">第 6、7、9 站</span></div>
        <div class="layer l2"><h3>Loop</h3><p class="q">系统自己发现改进点、自己跑一轮、自己验</p><span class="where">第 4、9 站</span></div>
        <div class="layer l3"><h3>Harness</h3><p class="q">在什么环境里干、干完怎么验</p><span class="where">第 3、4、7 站</span></div>
        <div class="layer l4"><h3>Context</h3><p class="q">模型知道什么</p><span class="where">第 2、5 站</span></div>
        <div class="layer l5"><h3>Prompt</h3><p class="q">这一次怎么说</p><span class="where">第 1 站</span></div>
      </div>
      <p class="sec-foot">第 0 站是前提，第 7 站横切验证每一层，第 8 站回看框架，第 9 站集成。</p>
    </section>

    <section id="concepts" class="sec">
      <h2><span class="ch">三</span>概念依赖</h2>
      <p class="sec-lead">节点字段沿用智能体技能图谱 schema；关系只用 depends_on / verifies / produces / governs / repairs / maps_to 六类。悬停或点选节点，右侧看定义与关系。</p>
      <div class="graph-layout">
        <div class="graph-box">
          <div class="graph-scroll" tabindex="0" role="region" aria-label="概念依赖图，可横向滚动"><svg id="graph" viewBox="0 0 1040 420" role="img" aria-label="21 个概念节点与 43 条关系的弧线图"></svg></div>
          <div class="legend" id="legend" role="group" aria-label="按关系类型筛选"></div>
        </div>
        <aside class="node-detail" id="nodeDetail" aria-live="polite"></aside>
      </div>
    </section>

    <section id="promptlab" class="sec">
      <h2><span class="ch">四</span>提示词库与评测</h2>
      <p class="sec-lead">52 条提示词来自参考项目、对话记录、随手记与独立调研，按 8 类整理，先清洗再评测。静态契约分只查要素齐不齐；真实模型黑盒 A/B 已由助手在本地 Ollama 上代跑，结果见 eval/personal_paths.md。</p>
      <p class="counts">参考项目 <b>9</b> · 独立调研 <b>5</b> · 对话记录 <b>6</b> · 平台原创 <b>1</b> · 随手记 <b>31</b>，合计 <b>52</b> 条；42 条改写、3 条保留、7 条新增。每条保留来源、原版、问题、优化版与改动理由。</p>
      <div class="blocks">
        <div class="block">
          <h3>提示词库</h3>
          <ul class="link-list">
            <li><a href="prompt_lab/library.md">提示词库（人读版）</a></li>
            <li><a href="prompt_lab/prompts.json">机器可读 JSON</a></li>
            <li><a href="prompt_lab/corpus_cleaning.md">语料清洗记录</a></li>
            <li><a href="prompt_lab/notes_ideas.md">随手记思路汇总</a></li>
            <li><a href="prompt_lab/notes_batch3.md">第三批材料盘点</a></li>
            <li><a href="prompt_lab/notes_batch4.md">第四批材料盘点</a></li>
            <li><a href="prompt_lab/intake_playbook.md">材料入库方案</a></li>
            <li><a href="prompt_lab/synthesis.md">提示词归纳</a></li>
          </ul>
        </div>
        <div class="block">
          <h3>基准、rubric 与对照</h3>
          <p>一手调研 PromptRobust、FormatSpread、MT-Bench / G-Eval、HELM、APE、OPRO、ProTeGi、DSPy、PromptAgent 与 promptfoo；落地为 10 维静态 lint 与 12 条预注册黑盒用例。</p>
          <p>静态契约 5.83 → 18.92（满分 20，10/10 条不变量通过）；黑盒 A/B 因本地模型未按 JSON 指令完成且无 API Key，标 not_run，不冒充实测质量提升。</p>
          <ul class="link-list">
            <li><a href="prompt_lab/benchmarks.md">评测基准调研</a></li>
            <li><a href="prompt_lab/rubric.md">评测 rubric</a></li>
            <li><a href="evidence/prompt_library_eval.json">静态评测报告</a></li>
            <li><a href="prompt_lab/eval_cases.json">12 条黑盒用例</a></li>
            <li><a href="prompt_lab/run_ab.py">A/B 断言脚本</a></li>
            <li><a href="stations/01_prompt/讲义.md">第 1 站：Prompt 层</a></li>
          </ul>
        </div>
      </div>
      <div class="cmd codeblock"><code tabindex="0" aria-label="命令，可横向滚动">python -X utf8 prompt_lab/evaluate_prompts.py</code><button type="button" class="copy-btn" aria-label="复制命令">复制</button></div>
    </section>

    <section id="landscape" class="sec">
      <h2><span class="ch">五</span>外部生态调研</h2>
      <p class="sec-lead">大厂公开实践、GitHub 高热项目、现成教学网站三类材料，只做生态坐标与对照锚点，不替代站内讲义和复现。数字为快照值。</p>
      <div class="entries">
        <article class="entry">
          <h3>大厂公开内容</h3>
          <div>
            <p>Anthropic 的上下文工程、长程任务 harness 与工具设计；OpenAI、Google、Microsoft 的官方指南与课程；阿里 AgentScope、腾讯 LoopForge、DeepSeek Harness、Kimi 资源页与信通院《驾驭工程》报告。中心词从 Prompt 转向 Harness。</p>
            <p class="entry-links"><a href="external_landscape.md">外部生态调研全文</a><a href="sources.md">来源清单（S01–S100）</a></p>
          </div>
        </article>
        <article class="entry">
          <h3>GitHub 高热项目</h3>
          <div>
            <p>GitHub API 快照抓取 60 个仓库与 6 个 topic 榜单：工作台与低代码、Coding Agent / Harness、Agent 框架、记忆/检索/MCP、教程与清单五簇。star 是快照值，不等于质量；archived 不选。</p>
            <p class="entry-links"><a href="evidence/github_repos_snapshot.json">GitHub 快照 JSON</a><a href="coverage-gap.md">覆盖差距（新增第七节）</a></p>
          </div>
        </article>
        <article class="entry">
          <h3>现成教学网站</h3>
          <div>
            <p>HF Agents Course、DeepLearning.AI、LangChain Academy、OpenAI / Anthropic Academy、Microsoft AI Agents for Beginners、Kaggle 5-Day、MCP 文档，以及 Datawhale、李博杰开源书等中文教程。选学建议按站给出，不占本站学时。</p>
            <p class="entry-links"><a href="external_landscape.md">教学网站对照表</a><a href="README.md">使用说明</a></p>
          </div>
        </article>
      </div>
    </section>

    <section id="recon" class="sec">
      <h2><span class="ch">六</span>两条参照线对账</h2>
      <p class="sec-lead">外部路线基线用来查漏与划界；参考项目五层地图用来定深度。不照抄外部 9 站，也不让并排的模块替代嵌套的深度。</p>
      <div class="recon">
        <div>
          <h3>外部 9 站基线</h3>
          <dl class="recon-list">
            <div><dt>大模型底层逻辑</dt><dd>收窄为第 0 站（认知），只讲到能解释幻觉、窗口与计费</dd></div>
            <div><dt>Prompt 工程</dt><dd>加深为第 1 站（核心）：契约、结构化校验、同题前后对照</dd></div>
            <div><dt>RAG</dt><dd>并入第 2 站 Context，补来源分层、冲突与整理成本</dd></div>
            <div><dt>Function Calling</dt><dd>扩为第 3 站：schema、校验、韧性、hooks 与 CLI/MCP/SKILL</dd></div>
            <div><dt>LangChain / Dify</dt><dd>缩为第 8 站（认知）：只固定版本读 smolagents 与 LangGraph</dd></div>
            <div><dt>AI Agent（多 Agent、记忆、自主决策）</dt><dd>拆为第 4、5、6 站（核心），并补停止条件、预算、权限与治理</dd></div>
            <div><dt>模型微调</dt><dd>降为第 8 站决策层（认知），不做训练实操</dd></div>
            <div><dt>企业级项目实战</dt><dd>缩为第 9 站：参考项目副本上的二选一小项目 + rubric</dd></div>
            <div><dt>作品集与岗位转型</dt><dd>砍掉，列为边界外</dd></div>
          </dl>
        </div>
        <div>
          <h3>参考项目五层地图</h3>
          <dl class="recon-list">
            <div><dt>Prompt</dt><dd>“这一次怎么说” → 第 1 站；第 0 站是前提</dd></div>
            <div><dt>Context</dt><dd>“模型知道什么” → 第 2 站检索与冲突，第 5 站跨会话记忆与人工升格</dd></div>
            <div><dt>Harness</dt><dd>“在什么环境里干、干完怎么验” → 第 3 站工具、第 4 站循环与重置、第 7 站四层评测</dd></div>
            <div><dt>Loop</dt><dd>“自己发现改进点、自己跑一轮、自己验” → 第 4 站外循环、第 9 站实战</dd></div>
            <div><dt>Graph</dt><dd>“用什么治理结构防止 Loop 跑偏” → 第 6 站角色与三权分开、第 7 站评测权、第 9 站应用</dd></div>
          </dl>
        </div>
      </div>
      <div class="recon-summary">
        <div><b>并</b><p>RAG 并入 Context；Function Calling 扩为工具与接口；多 Agent / 记忆 / 自主决策拆开各归其层。</p></div>
        <div><b>降</b><p>底层逻辑、框架、微调全部降到认知级，只保留支撑判断的部分。</p></div>
        <div><b>砍</b><p>作品集与岗位包装、框架全景对比、微调训练实操、通用编程教学、先搭后端与数据库。</p></div>
        <div><b>补</b><p>安全与权限、可观测与证据、长程 Loop 外循环——来自参考项目的真实失败样本。</p></div>
      </div>
    </section>

    <section id="testing" class="sec">
      <h2><span class="ch">七</span>怎么测自己</h2>
      <p class="sec-lead">评测先于内容：每站先写通过判据，再写讲义。判据与盲评 rubric 在产出前写定，完成后另找未参与者或另一个模型盲评。</p>
      <ol class="steps">
        <li class="step">
          <span class="step-num">第一步</span>
          <h3>前测 · 找起点</h3>
          <p>20 道单选（每题 2 分）+ 2 道开放情景题（每题 30 分），按站汇总正确率与失分点，决定从哪一站开始补。</p>
          <div class="step-links">
            <a href="eval/pre_test.md">前测卷</a>
            <a href="eval/pre_test.json">结构化题库</a>
            <a href="eval/criteria.md">判据与观察点</a>
          </div>
        </li>
        <li class="step">
          <span class="step-num">第二步</span>
          <h3>站内 · 边学边验</h3>
          <p>每站 4–5 道诊断题，含 1 道“先预测再运行”；每个复现在干净环境从零跑通，对照 expected 输出，记录到 evidence/。</p>
          <div class="step-links">
            <a href="evidence/repro_runs.json">复现实跑汇总</a>
            <a href="misconceptions.md">19 条误区清单</a>
            <a href="stations/07_eval_evidence/quiz.md">第 7 站诊断题示例</a>
          </div>
        </li>
        <li class="step">
          <span class="step-num">第三步</span>
          <h3>后测与结业</h3>
          <p>后测 80 分及格，三条一票否决：混淆 pass@N/pass^N、生成者自任判定或模型自动升格、把未运行写成已验证。结业按六维 100 分、80 分通过且五条硬门禁全过。</p>
          <div class="step-links">
            <a href="eval/post_test.md">后测卷</a>
            <a href="eval/rubric_blind.md">盲评 rubric</a>
            <a href="eval/rubric_capstone.md">结业 rubric</a>
          </div>
        </li>
      </ol>
      <div class="cmd codeblock"><code tabindex="0" aria-label="命令，可横向滚动">python -X utf8 tools/score_test.py eval/pre_test.json eval/answer_sheet.example.json --manual eval/manual_scores.example.json</code><button type="button" class="copy-btn" aria-label="复制命令">复制</button></div>
      <p class="outside"><b>边界外：</b>作品集与岗位转型包装、框架全景横向对比、微调训练实操、通用编程教学、先搭后端与数据库。</p>
    </section>

    <section id="docs" class="sec">
      <h2><span class="ch">八</span>文档索引</h2>
      <p class="sec-lead">全部 <span id="docCount">77</span> 篇文档都内嵌在这个页面里，点开即在页内阅读；打开后按 <kbd>/</kbd> 可在左侧搜索全文。</p>
      <div class="doc-index" id="docIndex"></div>
    </section>
  </main>
</div>

<footer>
  <div class="wrap foot-grid">
    <div class="foot-links">
      <a href="README.md">使用说明</a>
      <a href="capabilities.md">能力终点</a>
      <a href="roadmap.md">路线与对账</a>
      <a href="sources.md">来源清单</a>
      <a href="prompt_lab/library.md">提示词库</a>
      <a href="prompt_lab/benchmarks.md">提示词基准</a>
      <a href="external_landscape.md">外部生态调研</a>
      <a href="misconceptions.md">误区清单</a>
      <a href="known_uncertainties.md">已知不确定</a>
      <a href="coverage-gap.md">覆盖差距</a>
      <a href="CHANGELOG.md">变更记录</a>
      <a href="evidence/environment.json">运行环境</a>
    </div>
    <p class="foot-note">© 池鱼cy · 让AI更会用AI · 纯静态页 · 无后端 · 无外链依赖</p>
  </div>
</footer>

<div class="reader" id="reader" role="dialog" aria-modal="true" aria-label="文档阅读器">
  <div class="rd-bar">
    <button class="rd-back" id="rdBack" type="button">← 返回</button>
    <button class="rd-menu" id="rdMenu" type="button" aria-expanded="false" aria-controls="rdSide">目录</button>
    <div class="rd-crumb" id="rdCrumb"></div>
    <div class="rd-bar-right"><a class="rd-raw" id="rdRaw" href="#" target="_blank" rel="noopener">原文件 ↗</a></div>
    <div class="rd-progress"><i id="rdProgress"></i></div>
  </div>
  <p class="sr-only" id="rdLive" role="status" aria-live="polite"></p>
  <div class="rd-body">
    <aside class="rd-side" id="rdSide" aria-label="文档目录">
      <div class="rd-search"><input id="rdSearch" type="search" placeholder="搜索文档" autocomplete="off" spellcheck="false" aria-label="搜索文档"><kbd aria-hidden="true">/</kbd></div>
      <nav class="rd-lib" id="rdLib" aria-label="文档目录"></nav>
    </aside>
    <div class="rd-scrim" id="rdScrim" aria-hidden="true"></div>
    <div class="rd-main" id="rdMain" tabindex="-1">
      <article class="rd-doc" id="rdDoc">
        <div class="rd-article">
          <h1 class="rd-title" id="rdTitle"></h1>
          <div class="rd-meta" id="rdMeta"></div>
          <div class="rd-content" id="rdContent"></div>
          <nav class="rd-pager" id="rdPager" aria-label="相邻文档"></nav>
        </div>
        <nav class="rd-toc" id="rdToc" aria-label="本文目录"></nav>
      </article>
    </div>
  </div>
</div>

<script>
const STATIONS = __STATIONS__;
const NODES = __NODES__;
const RELATIONS = __RELATIONS__;
const TYPE_LABEL = {depends_on:"依赖", verifies:"验证", produces:"产出", governs:"治理", repairs:"修复", maps_to:"映射"};
const TYPE_COLOR = {depends_on:"#1f3d99", verifies:"#8a5a1f", produces:"#2f6b3a", governs:"#7a3b52", repairs:"#b03a24", maps_to:"#5b4b8a"};
const GRAPH_C = {surface:"#ffffff", ink:"#161616", accent:"#1f3d99", soft:"#dfe7fa", muted:"#6b6b66", line:"#c9c7be"};
const STORE_KEY = "llm-agent-big-study-progress";

function stationCard(s) {
  const cols = [["讲义","讲义.md"],["复现","repro/"],["锚点","anchor.md"],["失败样本","failure.md"],["诊断题","quiz.md"]];
  const links = cols.map(([label, file]) => `<a href="stations/${s.id}/${file}">${label}</a>`).join("");
  return `<article class="station" id="s-${s.num}" data-id="${s.id}">
    <div class="station-num" aria-hidden="true">${s.num}</div>
    <div class="station-main">
      <div class="station-head"><h3>${s.title}</h3><span class="station-depth ${s.depth === "核心" ? "is-core" : "is-cog"}">${s.depth}</span></div>
      <p class="goal">${s.goal}</p>
      <p class="anchors">${s.anchors}</p>
      <nav class="files" aria-label="第 ${s.num} 站材料">${links}</nav>
    </div>
    <label class="done"><input type="checkbox" data-station="${s.id}" aria-label="标记第 ${s.num} 站为已学"><span>学完</span></label>
  </article>`;
}

function renderStations() {
  document.getElementById("stationGrid").innerHTML = STATIONS.map(stationCard).join("");
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem(STORE_KEY) || "{}"); } catch (e) { saved = {}; }
  const boxes = [...document.querySelectorAll(".done input")];
  boxes.forEach(box => {
    box.checked = !!saved[box.dataset.station];
    box.addEventListener("change", updateProgress);
  });
  updateProgress();
}

function updateProgress() {
  const boxes = [...document.querySelectorAll(".done input")];
  const done = boxes.filter(b => b.checked).length;
  const payload = {};
  boxes.forEach(b => {
    if (b.checked) payload[b.dataset.station] = true;
    const card = b.closest(".station");
    if (card) card.classList.toggle("is-done", b.checked);
  });
  try { localStorage.setItem(STORE_KEY, JSON.stringify(payload)); } catch (e) {}
  document.getElementById("progressFill").style.width = (boxes.length ? done / boxes.length * 100 : 0) + "%";
  const bar = document.getElementById("progressBar");
  if (bar) { bar.setAttribute("aria-valuenow", String(done)); bar.setAttribute("aria-valuemax", String(boxes.length)); }
  document.getElementById("progressText").textContent = `已学 ${done} / ${boxes.length}`;
  document.getElementById("miniProgress").textContent = `已学 ${done} / ${boxes.length}`;
}

const SVGNS = "http://www.w3.org/2000/svg";
const graph = document.getElementById("graph");
const detail = document.getElementById("nodeDetail");
const X0 = 44;
const DX = 47.6;
const BASE = 325;
let activeType = null;
let activeNode = null;
let pinned = null;

function xOf(id) { return X0 + (Number(id.slice(1)) - 1) * DX; }
function el(name, attrs) {
  const node = document.createElementNS(SVGNS, name);
  for (const k in attrs) node.setAttribute(k, attrs[k]);
  return node;
}

function buildGraph() {
  graph.innerHTML = "";
  const edgesLayer = el("g", {});
  const nodesLayer = el("g", {});
  graph.appendChild(edgesLayer);
  graph.appendChild(nodesLayer);
  RELATIONS.forEach((r, i) => {
    const x1 = xOf(r.from);
    const x2 = xOf(r.to);
    const span = Math.abs(Number(r.to.slice(1)) - Number(r.from.slice(1)));
    const h = 24 + span * 12 + (i % 4) * 5;
    const path = el("path", {
      d: `M ${x1} ${BASE} C ${x1} ${BASE - h}, ${x2} ${BASE - h}, ${x2} ${BASE}`,
      fill: "none",
      stroke: TYPE_COLOR[r.type],
      "stroke-width": 1.2,
      "stroke-opacity": .3,
      "data-from": r.from,
      "data-to": r.to,
      "data-type": r.type
    });
    const tip = el("title", {});
    tip.textContent = `${r.from} ${TYPE_LABEL[r.type]} ${r.to}：${r.note || ""}`;
    path.appendChild(tip);
    edgesLayer.appendChild(path);
  });
  graph.appendChild(el("line", { x1: 20, y1: BASE, x2: 1020, y2: BASE, stroke: GRAPH_C.line, "stroke-width": 1 }));
  NODES.forEach(n => {
    const x = xOf(n.id);
    const g = el("g", { class: "gnode", "data-id": n.id, tabindex: 0 });
    const hit = el("rect", { x: x - 18, y: BASE - 16, width: 36, height: 76, fill: "transparent", style: "cursor:pointer" });
    const dot = el("circle", { cx: x, cy: BASE, r: 5, fill: GRAPH_C.surface, stroke: GRAPH_C.ink, "stroke-width": 1.4 });
    const label = el("text", { x: x, y: BASE + 30, "text-anchor": "middle", "font-size": 11, "font-family": "ui-monospace,Consolas,monospace", fill: GRAPH_C.muted });
    label.textContent = n.id;
    g.appendChild(hit);
    g.appendChild(dot);
    g.appendChild(label);
    g.addEventListener("mouseenter", () => showNode(n.id));
    g.addEventListener("mouseleave", () => { if (!pinned) showNode(null); });
    g.addEventListener("focus", () => showNode(n.id));
    g.addEventListener("click", () => { pinned = pinned === n.id ? null : n.id; showNode(pinned); });
    g.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); pinned = pinned === n.id ? null : n.id; showNode(pinned); } });
    nodesLayer.appendChild(g);
  });
}

function buildLegend() {
  const counts = {};
  RELATIONS.forEach(r => { counts[r.type] = (counts[r.type] || 0) + 1; });
  const box = document.getElementById("legend");
  box.innerHTML = Object.keys(TYPE_COLOR).map(t => `<button type="button" data-type="${t}" style="--c:${TYPE_COLOR[t]}" aria-pressed="false"><i></i>${TYPE_LABEL[t]}<b>${counts[t] || 0}</b></button>`).join("");
  box.querySelectorAll("button").forEach(b => {
    b.addEventListener("click", () => {
      activeType = activeType === b.dataset.type ? null : b.dataset.type;
      box.querySelectorAll("button").forEach(x => { const on = x.dataset.type === activeType; x.classList.toggle("active", on); x.setAttribute("aria-pressed", on ? "true" : "false"); });
      showNode(pinned);
    });
  });
}

function showNode(id) {
  activeNode = id;
  const neighborIds = new Set();
  if (id) {
    RELATIONS.forEach(r => {
      if (r.from === id || r.to === id) { neighborIds.add(r.from); neighborIds.add(r.to); }
    });
  }
  graph.querySelectorAll("path").forEach(p => {
    const touches = id && (p.dataset.from === id || p.dataset.to === id);
    const typeOk = !activeType || p.dataset.type === activeType;
    let opacity = .3;
    if (activeType) opacity = p.dataset.type === activeType ? .85 : .07;
    if (id) opacity = touches && typeOk ? 1 : (activeType && p.dataset.type === activeType ? .1 : .06);
    p.setAttribute("stroke-opacity", opacity);
    p.setAttribute("stroke-width", touches && typeOk ? 2 : 1.2);
  });
  graph.querySelectorAll(".gnode").forEach(g => {
    const nid = g.dataset.id;
    const on = nid === id || (id && neighborIds.has(nid));
    const dot = g.querySelector("circle");
    dot.setAttribute("fill", nid === id ? GRAPH_C.accent : (on ? GRAPH_C.soft : GRAPH_C.surface));
    dot.setAttribute("stroke", nid === id ? GRAPH_C.accent : GRAPH_C.ink);
    dot.setAttribute("r", nid === id ? 6.5 : 5);
    g.querySelector("text").setAttribute("fill", nid === id ? GRAPH_C.ink : GRAPH_C.muted);
    g.setAttribute("opacity", id && !on ? .42 : 1);
  });
  renderDetail(id);
}

function renderDetail(id) {
  if (!id) {
    detail.innerHTML = `<div class="nd-top"><span class="nd-id">C01–C21</span><span class="nd-domain">概念节点</span></div>
      <h3 class="nd-title">点选一个节点</h3>
      <p class="nd-purpose">21 个节点按 C01–C21 排成一行，弧线表示六类关系。悬停预览，点选固定，再点一次取消。</p>
      <div class="nd-row"><span>筛选</span><span>点下方的关系名，只看其中一类。</span></div>`;
    return;
  }
  const n = NODES.find(x => x.id === id);
  const rels = RELATIONS.filter(r => r.from === id || r.to === id).map(r => {
    const outgoing = r.from === id;
    const other = outgoing ? r.to : r.from;
    const dir = outgoing ? `${id} → ${other}` : `${other} → ${id}`;
    return `<li><em>${dir}</em><span>${TYPE_LABEL[r.type]} · ${r.note || TYPE_LABEL[r.type]}</span></li>`;
  }).join("");
  detail.innerHTML = `<div class="nd-top"><span class="nd-id">${n.id}</span><span class="nd-domain">${n.domain} · ${n.status}</span></div>
    <h3 class="nd-title">${n.title}</h3>
    <p class="nd-purpose">${n.purpose}</p>
    <div class="nd-row"><span>触发</span><span>${n.trigger}</span></div>
    <div class="nd-row"><span>输入</span><span>${n.inputs.join(" · ")}</span></div>
    <div class="nd-row"><span>产出</span><span>${n.outputs.join(" · ")}</span></div>
    <ul class="nd-rel">${rels}</ul>
    <p class="nd-src">${n.source}<br>${n.evidence}</p>`;
}

renderStations();
buildGraph();
buildLegend();
showNode(null);

/* ---------- 文档阅读器 ---------- */
const DOC_LIB = __DOC_LIB__;
const DOCS = __DOCS__;
const DOC_AT = {};
const DOC_ORDER = [];
DOC_LIB.forEach(g => g.items.forEach(it => {
  DOC_AT[it.p] = { g: g.label, l: it.l, i: DOC_ORDER.length };
  DOC_ORDER.push(it.p);
}));
const DOC_COUNT = DOC_ORDER.length;
const HOME_TITLE = document.title;
const readerEl = document.getElementById("reader");
const rdBack = document.getElementById("rdBack");
const rdMenu = document.getElementById("rdMenu");
const rdCrumb = document.getElementById("rdCrumb");
const rdRaw = document.getElementById("rdRaw");
const rdProgress = document.getElementById("rdProgress");
const rdSearch = document.getElementById("rdSearch");
const rdLib = document.getElementById("rdLib");
const rdMain = document.getElementById("rdMain");
const rdDoc = document.getElementById("rdDoc");
const rdTitle = document.getElementById("rdTitle");
const rdMeta = document.getElementById("rdMeta");
const rdContent = document.getElementById("rdContent");
const rdPager = document.getElementById("rdPager");
const rdToc = document.getElementById("rdToc");
let currentDoc = null;
let historyPushed = false;
let tocLinks = [];
let searchTimer = null;
const DOC_LC = {};

function escHtml(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
function escAttr(s) {
  return escHtml(s).replace(/"/g, "&quot;");
}
function stripTags(html) {
  const d = document.createElement("div");
  d.innerHTML = html;
  return d.textContent || "";
}
function normPath(p) {
  const parts = [];
  p.split("/").forEach(seg => {
    if (!seg || seg === ".") return;
    if (seg === "..") parts.pop(); else parts.push(seg);
  });
  return parts.join("/");
}
function resolveRel(docPath, href) {
  const clean = href.split("#")[0].split("?")[0];
  if (!clean) return docPath;
  const dir = docPath.indexOf("/") > -1 ? docPath.slice(0, docPath.lastIndexOf("/")) : "";
  return normPath((dir ? dir + "/" : "") + clean);
}
function docHash(p) {
  return "#/doc/" + encodeURIComponent(p);
}
function parseDocHash(h) {
  if (!h || h.indexOf("#/doc/") !== 0) return null;
  try { return decodeURIComponent(h.slice(6)); } catch (e) { return null; }
}

function emphasize(s) {
  s = s.replace(/\*\*(?=\S)([\s\S]*?\S)\*\*/g, "<strong>$1</strong>");
  s = s.replace(/(^|[^*])\*(?=[^\s*])([^*\n]*?[^\s*])\*(?!\*)/g, "$1<em>$2</em>");
  s = s.replace(/(^|[^\w])_(?=\S)([^_\n]*?\S)_(?!\w)/g, "$1<em>$2</em>");
  s = s.replace(/~~(?=\S)([\s\S]*?\S)~~/g, "<del>$1</del>");
  return s;
}

function extractCodeSpans(src, hold) {
  let out = "";
  let i = 0;
  while (i < src.length) {
    const ch = src[i];
    if (ch === "`") {
      let j = i;
      while (j < src.length && src[j] === "`") j++;
      const ticks = j - i;
      let k = j, close = -1;
      while (k < src.length) {
        if (src[k] === "`") {
          let m = k;
          while (m < src.length && src[m] === "`") m++;
          if (m - k === ticks) { close = k; break; }
          k = m;
        } else k++;
      }
      if (close > -1) {
        let code = src.slice(j, close).replace(/\n/g, " ");
        if (code.length > 1 && code[0] === " " && code[code.length - 1] === " " && /[^ ]/.test(code)) code = code.slice(1, -1);
        out += hold("<code>" + escHtml(code) + "</code>");
        i = close + ticks;
        continue;
      }
    }
    out += ch;
    i++;
  }
  return out;
}

function renderLink(ctx, labelHtml, url) {
  if (/^https?:\/\//i.test(url)) return `<a href="${escAttr(url)}" target="_blank" rel="noopener noreferrer">${labelHtml}</a>`;
  if (url.charAt(0) === "#") return `<a href="${escAttr(url)}">${labelHtml}</a>`;
  if (/^(mailto:|file:)/i.test(url)) return `<a href="${escAttr(url)}">${labelHtml}</a>`;
  const path = resolveRel(ctx.docPath, url);
  if (Object.prototype.hasOwnProperty.call(DOCS, path)) {
    return `<a href="${docHash(path)}" data-doc="${escAttr(path)}">${labelHtml}</a>`;
  }
  return `<a href="${escAttr(encodeURI(path))}" target="_blank" rel="noopener">${labelHtml}</a>`;
}

function makeInline(ctx) {
  return function inline(src) {
    const store = [];
    const hold = html => { store.push(html); return "\u0000" + (store.length - 1) + "\u0000"; };
    let s = extractCodeSpans(src, hold);
    s = escHtml(s);
    s = s.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g, (m, alt, url) => hold(`<img src="${escAttr(encodeURI(resolveRel(ctx.docPath, url)))}" alt="${escAttr(alt)}" loading="lazy">`));
    s = s.replace(/\[([^\]]+)\]\(([^)\s]+)(?:\s+"[^"]*")?\)/g, (m, label, url) => hold(renderLink(ctx, emphasize(label), url.replace(/&amp;/g, "&"))));
    s = s.replace(/&lt;((?:https?:\/\/|mailto:)[^\s&]+)&gt;/g, (m, url) => hold(renderLink(ctx, escHtml(url), url)));
    s = s.replace(/https?:\/\/[^\s<>"'`）】，。；、]+/g, url => {
      let tail = "";
      const mm = url.match(/[),.;:!?]+$/);
      if (mm) { tail = mm[0]; url = url.slice(0, -tail.length); }
      return hold(renderLink(ctx, escHtml(url.replace(/&amp;/g, "&")), url.replace(/&amp;/g, "&"))) + tail;
    });
    s = emphasize(s);
    let guard = 0;
    while (s.indexOf("\u0000") > -1 && guard++ < 8) {
      s = s.replace(/\u0000(\d+)\u0000/g, (m, n) => store[+n] != null ? store[+n] : "");
    }
    return s;
  };
}

const LIST_RE = /^(\s*)([-*+]|\d+[.)])\s+(.*)$/;
const FENCE_RE = /^\s{0,3}(```+|~~~+)\s*([^\s`]*)/;
const HEAD_RE = /^(#{1,6})\s+(.*?)\s*#*\s*$/;
const HR_RE = /^\s{0,3}([-*_])(\s*\1){2,}\s*$/;

function splitRow(line) {
  let s = line.trim();
  if (s.charAt(0) === "|") s = s.slice(1);
  if (s.charAt(s.length - 1) === "|") s = s.slice(0, -1);
  const cells = [];
  let cur = "";
  let inCode = false;
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (ch === "\\" && s[i + 1] === "|") { cur += "|"; i++; continue; }
    if (ch === "`") { inCode = !inCode; cur += ch; continue; }
    if (ch === "|" && !inCode) { cells.push(cur.trim()); cur = ""; continue; }
    cur += ch;
  }
  cells.push(cur.trim());
  return cells;
}

function isTableStart(lines, i) {
  if (i + 1 >= lines.length) return false;
  const a = lines[i], b = lines[i + 1];
  if (a.indexOf("|") < 0 || b.indexOf("|") < 0 || b.indexOf("-") < 0) return false;
  const cells = splitRow(b);
  return cells.length > 0 && cells.every(c => /^:?-{1,}:?$/.test(c));
}

function isBlockStart(lines, i) {
  const ln = lines[i];
  return FENCE_RE.test(ln) || HEAD_RE.test(ln) || HR_RE.test(ln) || /^\s{0,3}>/.test(ln) || /^\s*<!--/.test(ln) || LIST_RE.test(ln) || isTableStart(lines, i);
}

function parseTable(lines, start, ctx) {
  const header = splitRow(lines[start]);
  const align = splitRow(lines[start + 1]).map(c => c.charAt(0) === ":" && c.charAt(c.length - 1) === ":" ? "center" : c.charAt(c.length - 1) === ":" ? "right" : "");
  let j = start + 2;
  const rows = [];
  while (j < lines.length) {
    const ln = lines[j];
    if (!ln.trim() || ln.indexOf("|") < 0) break;
    if (/^\s{0,3}>/.test(ln) || FENCE_RE.test(ln) || HEAD_RE.test(ln) || LIST_RE.test(ln)) break;
    rows.push(splitRow(ln));
    j++;
  }
  const cols = header.length;
  const cell = (tag, txt, k) => {
    const st = align[k] ? ` style="text-align:${align[k]}"` : "";
    return `<${tag}${st}>${txt === undefined ? "" : ctx.inline(txt)}</${tag}>`;
  };
  const thead = "<thead><tr>" + header.map((h, k) => cell("th", h, k)).join("") + "</tr></thead>";
  const tbody = rows.map(r => "<tr>" + Array.from({ length: cols }, (_, k) => cell("td", r[k], k)).join("") + "</tr>").join("");
  return [`<div class="table-wrap" tabindex="0" role="region" aria-label="表格">${`<table>${thead}<tbody>${tbody}</tbody></table>`}</div>`, j];
}

function parseList(lines, start, ctx) {
  const first = lines[start].match(LIST_RE);
  const baseIndent = first[1].length;
  const ordered = /\d/.test(first[2]);
  const startNum = ordered ? parseInt(first[2], 10) : 1;
  const items = [];
  const n = lines.length;
  let i = start;
  while (i < n) {
    const m = lines[i].match(LIST_RE);
    if (!m || m[1].length !== baseIndent || /\d/.test(m[2]) !== ordered) break;
    const contentIndent = baseIndent + m[2].length + 1;
    const itemLines = [m[3]];
    i++;
    while (i < n) {
      const ln = lines[i];
      if (!ln.trim()) {
        let k = i;
        while (k < n && !lines[k].trim()) k++;
        if (k >= n) break;
        const nxt = lines[k];
        const nIndent = nxt.match(/^\s*/)[0].length;
        if (LIST_RE.test(nxt) && nIndent === baseIndent) { i = k; break; }
        if (nIndent > baseIndent) { itemLines.push(""); i = k; continue; }
        break;
      }
      const nm = ln.match(LIST_RE);
      const ind = ln.match(/^\s*/)[0].length;
      if (ind <= baseIndent) break;
      if (nm && ind <= baseIndent) break;
      itemLines.push(ln.slice(Math.min(ind, contentIndent)));
      i++;
    }
    items.push(itemLines);
  }
  const tag = ordered ? "ol" : "ul";
  const attr = ordered && startNum !== 1 ? ` start="${startNum}"` : "";
  const body = items.map(itemLines => {
    let inner = renderBlocks(itemLines, ctx).trim();
    const pm = inner.match(/^<p>([\s\S]*?)<\/p>(\n?)([\s\S]*)$/);
    if (pm && !pm[1].includes("<p>")) inner = pm[1] + (pm[3] ? "\n" + pm[3] : "");
    return `<li>${inner}</li>`;
  }).join("");
  return [`<${tag}${attr}>${body}</${tag}>`, i];
}

function renderBlocks(lines, ctx) {
  const out = [];
  const n = lines.length;
  let i = 0;
  while (i < n) {
    const line = lines[i];
    if (!line.trim()) { i++; continue; }

    if (/^\s*<!--/.test(line)) {
      const vm = line.match(/^\s*<!--\s*volatile:start\b([\s\S]*?)-->\s*$/);
      if (vm) {
        let j = i + 1, end = -1;
        while (j < n) {
          if (/^\s*<!--\s*volatile:end\s*-->\s*$/.test(lines[j])) { end = j; break; }
          j++;
        }
        if (end > -1) {
          const attrs = vm[1];
          const id = (attrs.match(/\bid="?([^\s"]+)"?/) || [])[1] || "";
          const am = attrs.match(/\banchor=(?:"([^"]*)"|([^\s]+))/);
          const anchor = am ? (am[1] !== undefined ? am[1] : am[2]) : "";
          const inner = renderBlocks(lines.slice(i + 1, end), ctx);
          const tag = ["易变", id, anchor].filter(Boolean).join(" · ");
          out.push(`<aside class="vol" data-id="${escAttr(id)}"><p class="vol-tag">${escHtml(tag)}</p>${inner}</aside>`);
          i = end + 1;
          continue;
        }
      }
      let j = i;
      while (j < n && lines[j].indexOf("-->") < 0) j++;
      i = j + 1;
      continue;
    }

    const fm = line.match(FENCE_RE);
    if (fm) {
      const fc = fm[1].charAt(0);
      const fl = fm[1].length;
      const lang = (fm[2] || "").toLowerCase();
      const closeRe = new RegExp("^\\s{0,3}" + (fc === "`" ? "`" : "~") + "{" + fl + ",}\\s*$");
      let j = i + 1;
      const buf = [];
      while (j < n && !closeRe.test(lines[j])) { buf.push(lines[j]); j++; }
      out.push(`<div class="codeblock" data-lang="${escAttr(lang)}"><div class="code-head"><span>${escHtml(lang || "text")}</span><button type="button" class="copy-btn">复制</button></div><pre tabindex="0" aria-label="代码块"><code>${escHtml(buf.join("\n"))}</code></pre></div>`);
      i = Math.min(j + 1, n);
      continue;
    }

    const hm = line.match(HEAD_RE);
    if (hm) {
      const level = hm[1].length;
      const id = "h" + (ctx.hCount++);
      const inner = ctx.inline(hm[2].trim());
      if (level >= 2 && level <= 3) ctx.toc.push({ level, id, text: stripTags(inner).replace(/\s+/g, " ").trim() });
      out.push(`<h${level} id="${id}">${inner}</h${level}>`);
      i++;
      continue;
    }

    if (HR_RE.test(line)) { out.push("<hr>"); i++; continue; }

    if (/^\s{0,3}>/.test(line)) {
      let j = i;
      const buf = [];
      while (j < n) {
        if (/^\s{0,3}>/.test(lines[j])) { buf.push(lines[j].replace(/^\s{0,3}>\s?/, "")); j++; }
        else if (!lines[j].trim()) {
          let k = j + 1;
          while (k < n && !lines[k].trim()) k++;
          if (k < n && /^\s{0,3}>/.test(lines[k])) { buf.push(""); j++; }
          else break;
        } else break;
      }
      while (buf.length && !buf[buf.length - 1].trim()) buf.pop();
      out.push(`<blockquote>${renderBlocks(buf, ctx)}</blockquote>`);
      i = j;
      continue;
    }

    if (isTableStart(lines, i)) {
      const res = parseTable(lines, i, ctx);
      out.push(res[0]);
      i = res[1];
      continue;
    }

    if (LIST_RE.test(line)) {
      const res = parseList(lines, i, ctx);
      out.push(res[0]);
      i = res[1];
      continue;
    }

    let j = i;
    const buf = [];
    while (j < n) {
      const ln = lines[j];
      if (!ln.trim()) break;
      if (j > i && isBlockStart(lines, j)) break;
      buf.push(ctx.inline(ln.trim()));
      j++;
    }
    out.push(`<p>${buf.join("<br>")}</p>`);
    i = j;
  }
  return out.join("\n");
}

function renderLib() {
  rdLib.innerHTML = DOC_LIB.map(g =>
    `<div class="rd-group"><p class="rd-group-title">${escHtml(g.label)}</p>` +
    g.items.map(it => `<button type="button" class="rd-item${it.p === currentDoc ? " active" : ""}" data-doc="${escAttr(it.p)}"${it.p === currentDoc ? ' aria-current="page"' : ""}>${escHtml(it.l)}</button>`).join("") +
    `</div>`
  ).join("");
}
function updateActiveSide() {
  rdLib.querySelectorAll(".rd-item").forEach(b => { const on = b.dataset.doc === currentDoc; b.classList.toggle("active", on); if (on) b.setAttribute("aria-current", "page"); else b.removeAttribute("aria-current"); });
  const act = rdLib.querySelector(".rd-item.active");
  if (!act) return;
  const lr = rdLib.getBoundingClientRect(), ar = act.getBoundingClientRect();
  if (ar.top < lr.top) rdLib.scrollTop -= (lr.top - ar.top) + 36;
  else if (ar.bottom > lr.bottom) rdLib.scrollTop += (ar.bottom - lr.bottom) + 36;
}

function docLower(p) {
  if (DOC_LC[p] == null) DOC_LC[p] = DOCS[p].toLowerCase();
  return DOC_LC[p];
}
function markQuery(text, q) {
  const e = escHtml(text);
  const qe = escHtml(q).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  try { return e.replace(new RegExp(qe, "gi"), m => `<mark>${m}</mark>`); } catch (err) { return e; }
}
function snippet(text, pos, len, q) {
  const s = text.lastIndexOf("\n", pos) + 1;
  let e = text.indexOf("\n", pos + len);
  if (e < 0) e = text.length;
  let line = text.slice(s, e);
  if (line.length > 120) {
    const rel = pos - s;
    let a = Math.max(0, rel - 46);
    const b = Math.min(line.length, a + 120);
    if (b - a < 120) a = Math.max(0, b - 120);
    line = (a > 0 ? "…" : "") + line.slice(a, b) + (b < line.length ? "…" : "");
  }
  return markQuery(line, q);
}
function runSearch() {
  const q = rdSearch.value.trim();
  if (!q) { renderLib(); updateActiveSide(); rdLive.textContent = ""; return; }
  rdLib.scrollTop = 0;
  const ql = q.toLowerCase();
  const results = [];
  DOC_ORDER.forEach(p => {
    const text = DOCS[p], low = docLower(p);
    let pos = low.indexOf(ql);
    if (pos < 0) return;
    const at = DOC_AT[p];
    const titleHit = (at.l + " " + at.g + " " + p).toLowerCase().indexOf(ql) > -1;
    const snips = [];
    let count = 0;
    while (pos > -1) {
      count++;
      if (snips.length < 2) snips.push(snippet(text, pos, ql.length, q));
      pos = low.indexOf(ql, pos + ql.length);
    }
    results.push({ p, at, count, snips, score: count + (titleHit ? 1000 : 0) });
  });
  results.sort((a, b) => b.score - a.score);
  if (!results.length) {
    rdLib.innerHTML = `<div class="rd-hits"><p class="rd-hits-sum">没有匹配「${escHtml(q)}」的文档</p></div>`;
    rdLive.textContent = `没有匹配「${q}」的文档`;
    return;
  }
  const total = results.reduce((s, r) => s + r.count, 0);
  const top = results.slice(0, 40);
  rdLive.textContent = `${results.length} 份文档，${total} 处匹配`;
  rdLib.innerHTML = `<div class="rd-hits"><p class="rd-hits-sum">${results.length} 份文档 · ${total} 处匹配</p>` +
    top.map(r => `<button type="button" class="rd-hit" data-doc="${escAttr(r.p)}"><b>${escHtml(r.at.l)}</b><small>${escHtml(r.at.g)} · ${escHtml(r.p)}</small>${r.snips.map(s => `<p>${s}</p>`).join("")}</button>`).join("") +
    `</div>`;
}

function scrollToHeading(id) {
  const el = document.getElementById(id);
  if (!el) return;
  const y = el.getBoundingClientRect().top - rdMain.getBoundingClientRect().top + rdMain.scrollTop - 26;
  rdMain.scrollTo({ top: Math.max(0, y), behavior: "smooth" });
}
function updateScrollUi() {
  const max = rdMain.scrollHeight - rdMain.clientHeight;
  rdProgress.style.width = (max > 0 ? Math.min(100, rdMain.scrollTop / max * 100) : 100) + "%";
  if (!tocLinks.length) return;
  const line = rdMain.getBoundingClientRect().top + 110;
  let act = tocLinks[0];
  tocLinks.forEach(a => {
    const el = document.getElementById(a.dataset.h);
    if (el && el.getBoundingClientRect().top <= line) act = a;
  });
  tocLinks.forEach(a => { const on = a === act; a.classList.toggle("active", on); if (on) a.setAttribute("aria-current", "location"); else a.removeAttribute("aria-current"); });
}

function renderArticle(path) {
  const raw = DOCS[path];
  const at = DOC_AT[path];
  let title = at.l;
  let body = raw;
  const tm = raw.match(/^#\s+(.+?)\s*#*\s*$/m);
  if (tm) {
    title = tm[1].trim();
    body = raw.slice(0, tm.index) + raw.slice(tm.index + tm[0].length);
  }
  const ctx = { docPath: path, hCount: 0, toc: [] };
  ctx.inline = makeInline(ctx);
  const html = renderBlocks(body.replace(/\r\n?/g, "\n").split("\n"), ctx);

  rdCrumb.innerHTML = `<b>${escHtml(at.g)}</b><i>/</i><span>${escHtml(at.l)}</span>`;
  rdTitle.textContent = title;
  const chars = raw.replace(/\s/g, "").length;
  const mins = Math.max(1, Math.round(chars / 450));
  rdMeta.innerHTML = `<code>${escHtml(path)}</code><span>${chars} 字</span><span>约 ${mins} 分钟</span><span>作者 池鱼cy</span>`;
  rdContent.innerHTML = html;
  rdRaw.href = encodeURI(path);

  if (ctx.toc.length) {
    rdDoc.classList.remove("no-toc");
    rdToc.innerHTML = `<p class="rd-toc-title">目录</p>` + ctx.toc.map(t => `<a href="#${t.id}" data-h="${t.id}" class="${t.level === 3 ? "lv3" : "lv2"}">${escHtml(t.text)}</a>`).join("");
  } else {
    rdDoc.classList.add("no-toc");
    rdToc.innerHTML = "";
  }
  tocLinks = Array.from(rdToc.querySelectorAll("a[data-h]"));

  const idx = at.i;
  const prev = DOC_ORDER[(idx - 1 + DOC_COUNT) % DOC_COUNT];
  const next = DOC_ORDER[(idx + 1) % DOC_COUNT];
  rdPager.innerHTML = `<button type="button" class="rd-page prev" data-doc="${escAttr(prev)}"><small>上一份</small><span>${escHtml(DOC_AT[prev].g)} / ${escHtml(DOC_AT[prev].l)}</span></button><button type="button" class="rd-page next" data-doc="${escAttr(next)}"><small>下一份</small><span>${escHtml(DOC_AT[next].g)} / ${escHtml(DOC_AT[next].l)}</span></button>`;

  document.title = title + " · LLM Agent Big Study";
  rdMain.scrollTop = 0;
  updateScrollUi();
}

const rdLive = document.getElementById("rdLive");
const pageChrome = () => [document.querySelector(".top"), document.getElementById("main"), document.querySelector("footer")].filter(Boolean);
let lastFocus = null;

function showDoc(path) {
  if (!Object.prototype.hasOwnProperty.call(DOCS, path)) return;
  if (!readerEl.classList.contains("open")) {
    lastFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    pageChrome().forEach(el => { el.inert = true; });
  }
  currentDoc = path;
  document.body.classList.add("reading");
  readerEl.classList.add("open");
  readerEl.classList.remove("side-open");
  rdMenu.setAttribute("aria-expanded", "false");
  renderArticle(path);
  updateActiveSide();
  rdMain.focus({ preventScroll: true });
  updateScrollUi();
}

function hideReader() {
  if (!readerEl.classList.contains("open")) return;
  readerEl.classList.remove("open", "side-open");
  rdMenu.setAttribute("aria-expanded", "false");
  document.body.classList.remove("reading");
  pageChrome().forEach(el => { el.inert = false; });
  currentDoc = null;
  document.title = HOME_TITLE;
  historyPushed = false;
  if (lastFocus && document.contains(lastFocus)) { try { lastFocus.focus({ preventScroll: true }); } catch (e) {} }
  lastFocus = null;
}

function switchDoc(path) {
  if (!Object.prototype.hasOwnProperty.call(DOCS, path)) return;
  try { history.replaceState(null, "", docHash(path)); } catch (e) { location.replace(docHash(path)); return; }
  if (readerEl.classList.contains("open")) showDoc(path);
  else showDoc(path);
}

function backHome() {
  if (historyPushed) { history.back(); return; }
  try { history.replaceState(null, "", location.pathname + location.search); } catch (e) { try { location.hash = ""; } catch (e2) {} }
  hideReader();
  window.scrollTo(0, 0);
}

function copyText(text, btn) {
  const done = () => {
    btn.textContent = "已复制";
    setTimeout(() => { btn.textContent = "复制"; }, 1400);
  };
  const fallback = () => {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "-1000px";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); done(); } catch (e) {}
    ta.remove();
  };
  if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done).catch(fallback);
  else fallback();
}

document.addEventListener("click", e => {
  const t = e.target instanceof Element ? e.target : null;
  if (!t) return;

  const copyBtn = t.closest(".copy-btn");
  if (copyBtn) {
    const code = copyBtn.closest(".codeblock").querySelector("code");
    copyText(code ? code.textContent : "", copyBtn);
    return;
  }
  if (t.closest("#rdBack")) { backHome(); return; }
  if (t.closest("#rdMenu")) { const open = readerEl.classList.toggle("side-open"); rdMenu.setAttribute("aria-expanded", open ? "true" : "false"); return; }
  if (t.closest("#rdScrim")) { readerEl.classList.remove("side-open"); rdMenu.setAttribute("aria-expanded", "false"); return; }

  const tocA = t.closest("a[data-h]");
  if (tocA) { e.preventDefault(); scrollToHeading(tocA.dataset.h); return; }

  const docEl = t.closest("[data-doc]");
  if (docEl) {
    e.preventDefault();
    const p = docEl.dataset.doc;
    if (rdSearch.value.trim()) { rdSearch.value = ""; renderLib(); }
    switchDoc(p);
    return;
  }

  const a = t.closest("a[href]");
  if (!a) return;
  if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
  if (a.closest(".rd-bar")) return;
  const href = a.getAttribute("href") || "";
  if (a.closest("#rdContent")) {
    if (href.charAt(0) === "#") { e.preventDefault(); scrollToHeading(href.slice(1)); }
    return;
  }
  if (/^([a-z][a-z0-9+.-]*:|\/\/|#)/i.test(href)) return;
  const clean = href.split("#")[0].split("?")[0];
  if (!/\.md$/i.test(clean)) return;
  let path;
  try { path = normPath(decodeURIComponent(clean)); } catch (err) { return; }
  if (Object.prototype.hasOwnProperty.call(DOCS, path)) {
    e.preventDefault();
    location.hash = docHash(path);
  }
});

window.addEventListener("hashchange", () => {
  const p = parseDocHash(location.hash);
  if (p && Object.prototype.hasOwnProperty.call(DOCS, p)) {
    if (!readerEl.classList.contains("open")) historyPushed = true;
    showDoc(p);
  } else {
    hideReader();
  }
});

document.addEventListener("keydown", e => {
  if (!readerEl.classList.contains("open")) return;
  if (e.key === "Escape") {
    if (document.activeElement === rdSearch && rdSearch.value) { rdSearch.value = ""; runSearch(); }
    else if (readerEl.classList.contains("side-open")) { readerEl.classList.remove("side-open"); rdMenu.setAttribute("aria-expanded", "false"); }
    else backHome();
    return;
  }
  if (e.key === "/" && !/^(INPUT|TEXTAREA)$/.test((document.activeElement && document.activeElement.tagName) || "")) {
    e.preventDefault();
    rdSearch.focus();
  }
});

rdSearch.addEventListener("input", () => {
  clearTimeout(searchTimer);
  searchTimer = setTimeout(runSearch, 110);
});
rdSearch.addEventListener("keydown", e => {
  if (e.key === "Enter") {
    const first = rdLib.querySelector(".rd-hit");
    if (first) first.click();
  }
});

let scrollTick = false;
rdMain.addEventListener("scroll", () => {
  if (scrollTick) return;
  scrollTick = true;
  requestAnimationFrame(() => { scrollTick = false; updateScrollUi(); });
});

rdSearch.placeholder = "搜索 " + DOC_COUNT + " 份文档";
renderLib();
(function () {
  const p0 = parseDocHash(location.hash);
  if (p0 && Object.prototype.hasOwnProperty.call(DOCS, p0)) {
    historyPushed = false;
    showDoc(p0);
  }
})();

function renderDocIndex() {
  const box = document.getElementById("docIndex");
  if (!box) return;
  box.innerHTML = DOC_LIB.map(g => `<section class="doc-group"><h3>${escHtml(g.label)}</h3><ul>` + g.items.map(it => `<li><button type="button" data-doc="${escAttr(it.p)}">${escHtml(it.l)}</button></li>`).join("") + `</ul></section>`).join("");
  const dc = document.getElementById("docCount");
  if (dc) dc.textContent = String(DOC_COUNT);
}
renderDocIndex();

function renderDocIndex() {
  const box = document.getElementById("docIndex");
  if (!box) return;
  box.innerHTML = DOC_LIB.map(g => `<section class="doc-group"><h3>${escHtml(g.label)}</h3><ul>` + g.items.map(it => `<li><button type="button" data-doc="${escAttr(it.p)}">${escHtml(it.l)}</button></li>`).join("") + `</ul></section>`).join("");
  const dc = document.getElementById("docCount");
  if (dc) dc.textContent = String(DOC_COUNT);
}
renderDocIndex();

function renderDocIndex() {
  const box = document.getElementById("docIndex");
  if (!box) return;
  box.innerHTML = DOC_LIB.map(g => `<section class="doc-group"><h3>${escHtml(g.label)}</h3><ul>` + g.items.map(it => `<li><button type="button" data-doc="${escAttr(it.p)}">${escHtml(it.l)}</button></li>`).join("") + `</ul></section>`).join("");
  const dc = document.getElementById("docCount");
  if (dc) dc.textContent = String(DOC_COUNT);
}
renderDocIndex();

function renderDocIndex() {
  const box = document.getElementById("docIndex");
  if (!box) return;
  box.innerHTML = DOC_LIB.map(g => `<section class="doc-group"><h3>${escHtml(g.label)}</h3><ul>` + g.items.map(it => `<li><button type="button" data-doc="${escAttr(it.p)}">${escHtml(it.l)}</button></li>`).join("") + `</ul></section>`).join("");
  const dc = document.getElementById("docCount");
  if (dc) dc.textContent = String(DOC_COUNT);
}
renderDocIndex();

function renderDocIndex() {
  const box = document.getElementById("docIndex");
  if (!box) return;
  box.innerHTML = DOC_LIB.map(g => `<section class="doc-group"><h3>${escHtml(g.label)}</h3><ul>` + g.items.map(it => `<li><button type="button" data-doc="${escAttr(it.p)}">${escHtml(it.l)}</button></li>`).join("") + `</ul></section>`).join("");
  const dc = document.getElementById("docCount");
  if (dc) dc.textContent = String(DOC_COUNT);
}
renderDocIndex();

function setupScrollSpy() {
  const all = [...document.querySelectorAll("#pageToc a[href^='#']")].map(a => {
    const id = a.getAttribute("href").slice(1);
    const el = id && id.charAt(0) !== "/" ? document.getElementById(id) : null;
    return el ? { a, el, id } : null;
  }).filter(Boolean);
  const secItems = all.filter(x => !x.el.classList.contains("station"));
  const stationItems = all.filter(x => x.el.classList.contains("station"));
  let ticking = false;
  const syncHeader = () => {
    const h = document.querySelector(".top");
    if (h) document.documentElement.style.setProperty("--header-h", h.offsetHeight + "px");
  };
  const pick = (items, line) => {
    let best = null, bestTop = -Infinity;
    items.forEach(x => {
      const top = x.el.getBoundingClientRect().top;
      if (top <= line && top > bestTop) { best = x; bestTop = top; }
    });
    return best;
  };
  const update = () => {
    ticking = false;
    const pad = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--header-h")) || 56;
    const line = pad + 140;
    const sec = pick(secItems, line);
    const st = sec && sec.id === "stations" ? pick(stationItems, line) : null;
    all.forEach(x => {
      const on = x === sec || x === st;
      if (on) x.a.setAttribute("aria-current", "true");
      else x.a.removeAttribute("aria-current");
    });
  };
  window.addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  window.addEventListener("resize", () => { syncHeader(); update(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { syncHeader(); update(); });
  syncHeader();
  update();
}

setupScrollSpy();
</script>
</body>
</html>'''

DOC_LIB, DOCS = collect_docs()
html = TEMPLATE.replace("__STATIONS__", json.dumps(STATIONS, ensure_ascii=False))
html = html.replace("__NODES__", json.dumps(NODES, ensure_ascii=False))
html = html.replace("__RELATIONS__", json.dumps(RELATIONS, ensure_ascii=False))
html = html.replace("__DOC_LIB__", js_json(DOC_LIB))
html = html.replace("__DOCS__", js_json(DOCS))
(ROOT / "index.html").write_text(html, encoding="utf-8")
print(f"index.html written: {len(html)} chars, {len(DOCS)} docs embedded, {len(DOC_LIB)} groups")
print(len(html))