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
        ("prompt_lab/synthesis.md", "随手记提示词归纳"),
        ("prompt_lab/benchmarks.md", "评测基准调研"),
        ("prompt_lab/rubric.md", "评测 rubric"),
    ]},
    {"label": "调研", "items": [
        ("research/agent_surface_and_rea/README.md", "指令面治理调研说明"),
        ("research/agent_surface_and_rea/调研报告_指令面治理.md", "指令面治理调研报告"),
        ("research/agent_surface_and_rea/REA_skill_逆向拆解.md", "REA skill 逆向拆解"),
        ("research/agent_surface_and_rea/85个界面交互术语.md", "85 个界面交互术语"),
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
        if ".venv" not in p.parts and p.relative_to(ROOT).as_posix() not in docs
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
<meta name="theme-color" content="#f4f1ea">
<link rel="icon" href="data:image/svg+xml,%3Csvg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 24 24'%3E%3Crect width='24' height='24' rx='6' fill='%23191713'/%3E%3Ccircle cx='12' cy='9.4' r='3' fill='%237fb3a4'/%3E%3C/svg%3E">
<style>
:root{--paper:#f4f1ea;--surface:#fbfaf6;--surface-2:#efeae0;--ink:#191713;--ink-2:#3b372f;--muted:#5d574d;--faint:#6f685c;--line:#e3ddd1;--line-strong:#cfc7b8;--accent:#1f4f46;--accent-2:#2f6a5e;--accent-soft:#e4ece7;--warm:#8a4b28;--warm-soft:#f4e8db;--code-bg:#1e1b17;--code-ink:#ece6d9;--code-faint:#a39b8c;--shadow-sm:0 1px 2px rgba(25,23,19,.04),0 12px 28px -24px rgba(25,23,19,.3);--shadow-md:0 1px 2px rgba(25,23,19,.05),0 24px 52px -32px rgba(25,23,19,.38);--radius-sm:8px;--radius:12px;--radius-lg:16px;--serif:"Noto Serif SC","Source Han Serif SC","Songti SC","STZhongsong",Georgia,"SimSun",serif;--sans:"Noto Sans SC","PingFang SC","Microsoft YaHei",system-ui,sans-serif;--mono:ui-monospace,"SF Mono","Cascadia Mono","JetBrains Mono",Consolas,"Microsoft YaHei",monospace;--header-h:64px;--ease:cubic-bezier(.2,0,0,1)}
*{box-sizing:border-box}
html{scroll-behavior:smooth;scroll-padding-top:calc(var(--header-h) + 18px);-webkit-text-size-adjust:100%}
body{margin:0;background:var(--paper);color:var(--ink);font-family:var(--sans);font-size:16px;line-height:1.75;-webkit-font-smoothing:antialiased;-moz-osx-font-smoothing:grayscale;font-kerning:normal}
body::before{content:"";position:fixed;inset:0;z-index:-1;pointer-events:none;background:radial-gradient(900px 520px at 16% -8%,rgba(31,79,70,.07),transparent 62%),radial-gradient(760px 460px at 94% 2%,rgba(138,75,40,.055),transparent 64%),linear-gradient(180deg,#f7f4ee 0%,var(--paper) 360px)}
a{color:inherit;text-decoration:none}
button{font:inherit;color:inherit;background:none;border:0;padding:0;cursor:pointer;-webkit-tap-highlight-color:transparent}
h1,h2,h3,.serif{font-family:var(--serif);font-weight:600;letter-spacing:-.015em;margin:0}
p{margin:0}
:focus-visible{outline:2px solid var(--accent);outline-offset:3px;border-radius:6px}
::selection{background:rgba(31,79,70,.2)}
.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap;border:0}
.skip{position:fixed;top:10px;inset-inline-start:12px;z-index:100;padding:9px 14px;background:var(--ink);color:var(--surface);border-radius:8px;font-size:13px;transform:translateY(-180%);transition:transform .18s var(--ease)}
.skip:focus{transform:none}
.wrap{width:min(1160px,calc(100% - 56px));margin-inline:auto}
.top{position:sticky;top:0;z-index:30;background:rgba(244,241,234,.86);backdrop-filter:blur(16px) saturate(1.15);-webkit-backdrop-filter:blur(16px) saturate(1.15);border-bottom:1px solid var(--line)}
.top-inner{display:flex;align-items:center;gap:24px;min-height:var(--header-h)}
.brand{display:inline-flex;align-items:center;gap:10px;flex-shrink:0;font-family:var(--serif);font-weight:700;font-size:16.5px;letter-spacing:.01em;white-space:nowrap}
.brand-mark{width:23px;height:23px;flex-shrink:0}
.brand em{font-style:normal;color:var(--accent)}
.top-nav{display:flex;gap:2px;margin-inline-start:auto;font-size:13.5px;color:var(--muted);min-width:0}
.top-nav a{position:relative;padding:7px 10px;border-radius:8px;white-space:nowrap;transition:color .15s var(--ease),background-color .15s var(--ease)}
.top-nav a[aria-current="true"]{color:var(--ink);font-weight:500}
.top-nav a[aria-current="true"]::after{content:"";position:absolute;inset-inline:10px;bottom:1px;height:2px;border-radius:2px;background:var(--accent)}
.progress-mini{flex-shrink:0;font-size:12.5px;color:var(--muted);white-space:nowrap;padding:5px 11px;border:1px solid var(--line);border-radius:999px;background:var(--surface);font-variant-numeric:tabular-nums}
section{padding:92px 0;border-top:1px solid var(--line)}
.hero{display:grid;grid-template-columns:minmax(0,1.4fr) minmax(290px,.72fr);gap:clamp(32px,5vw,72px);align-items:end;padding:84px 0 78px;border-top:0}
.hero-eyebrow{display:inline-flex;align-items:center;gap:9px;margin-bottom:22px;font-size:12px;letter-spacing:.14em;color:var(--accent)}
.hero-eyebrow::before{content:"";width:6px;height:6px;border-radius:50%;background:var(--accent)}
.hero h1{font-size:clamp(38px,5.4vw,68px);line-height:1.14;font-weight:700;letter-spacing:-.025em;text-wrap:balance}
.hero h1 em{font-style:normal;color:var(--accent);white-space:nowrap}
.lede{margin-top:24px;max-width:34em;font-size:clamp(15.5px,1.25vw,17px);line-height:1.86;color:var(--muted);text-wrap:pretty}
.actions{display:flex;flex-wrap:wrap;align-items:center;gap:8px 14px;margin-top:32px}
.btn{display:inline-flex;align-items:center;gap:8px;min-height:44px;padding:0 20px;border:1px solid var(--line-strong);border-radius:10px;font-size:14px;font-weight:500;color:var(--ink);background:var(--surface);transition:background-color .18s var(--ease),border-color .18s var(--ease),color .18s var(--ease),transform .15s var(--ease)}
.btn .arr,.link-more .arr{display:inline-block;transition:transform .18s var(--ease)}
.btn:active{transform:scale(.97)}
.btn.solid{background:var(--ink);border-color:var(--ink);color:var(--surface)}
.btn.ghost{background:transparent}
.link-more{display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 8px;font-size:14px;color:var(--muted);border-radius:8px}
.stats{border-top:1px solid var(--ink);padding-top:6px}
.stat{display:flex;align-items:baseline;justify-content:space-between;gap:16px;padding:14px 0;border-bottom:1px solid var(--line)}
.stat b{font-family:var(--serif);font-size:32px;font-weight:600;line-height:1;letter-spacing:-.02em;font-variant-numeric:tabular-nums}
.stat span{font-size:12.5px;color:var(--muted);text-align:right}
.stats-foot{margin-top:14px;font-size:13px;color:var(--faint);line-height:1.85;text-wrap:pretty}
.sec-head{display:grid;grid-template-columns:minmax(0,1fr) minmax(240px,520px);gap:12px 48px;align-items:end;margin-bottom:34px}
.sec-head h2{font-size:clamp(28px,3.2vw,38px);line-height:1.2;font-weight:600;letter-spacing:-.02em;text-wrap:balance}
.sec-head > p{justify-self:end;max-width:30em;text-align:start;font-size:13.5px;line-height:1.85;color:var(--muted);text-wrap:pretty}
.kicker{margin-bottom:10px;font-family:var(--mono);font-size:12px;letter-spacing:.14em;color:var(--accent)}
.progress-row{display:flex;align-items:center;gap:16px;margin-bottom:22px}
.progress-label{font-size:12.5px;color:var(--muted);white-space:nowrap}
.progress-track{flex:1;height:4px;border-radius:999px;background:var(--surface-2);overflow:hidden}
.progress-fill{display:block;height:100%;width:0;border-radius:inherit;background:var(--accent);transition:width .4s var(--ease)}
.progress-text{font-size:12.5px;color:var(--ink-2);white-space:nowrap;font-variant-numeric:tabular-nums}
.progress-note{font-size:12px;color:var(--faint);white-space:nowrap}
.stations{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:16px}
.station{position:relative;display:flex;flex-direction:column;min-width:0;padding:24px 28px 20px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-lg);transition:border-color .2s var(--ease),box-shadow .2s var(--ease),transform .2s var(--ease)}
.station.is-done{border-color:rgba(31,79,70,.3);background:linear-gradient(180deg,#f8faf8,var(--surface))}
.station-top{display:flex;align-items:center;justify-content:space-between;gap:12px;margin-bottom:16px}
.station-num{font-family:var(--mono);font-size:12px;letter-spacing:.06em;line-height:1;color:var(--faint);padding:5px 10px;border:1px solid var(--line);border-radius:999px;background:var(--paper);font-variant-numeric:tabular-nums}
.station.is-done .station-num{background:var(--accent);border-color:var(--accent);color:#f7f5ef}
.station-depth{font-size:11.5px;line-height:1.5;letter-spacing:.06em;padding:3px 10px;border-radius:999px;white-space:nowrap}
.station-depth.is-core{color:var(--accent);background:var(--accent-soft)}
.station-depth.is-cog{color:var(--warm);background:var(--warm-soft)}
.station h3{font-size:21px;font-weight:600;line-height:1.35;letter-spacing:-.01em;margin-bottom:8px;text-wrap:balance}
.station .goal{margin:0;flex:1;color:var(--muted);font-size:13.5px;line-height:1.82;text-wrap:pretty}
.station .anchors{margin-top:16px;font-family:var(--mono);font-size:13px;line-height:1.75;color:var(--faint);overflow-wrap:anywhere}
.station-foot{display:flex;align-items:center;justify-content:space-between;gap:10px 12px;margin-top:18px;padding-top:12px;border-top:1px solid var(--line)}
.files{display:flex;flex-wrap:wrap;gap:0 2px;margin-inline-start:-8px;font-size:12.5px}
.files a{color:var(--accent);padding:6px 8px;border-radius:8px;white-space:nowrap;transition:background-color .15s var(--ease),color .15s var(--ease)}
.done{display:inline-flex;align-items:center;gap:7px;min-height:32px;padding:0 4px;font-size:12.5px;color:var(--muted);white-space:nowrap;cursor:pointer;user-select:none}
.done input{width:16px;height:16px;margin:0;flex-shrink:0;accent-color:var(--accent);cursor:pointer}
.bento{display:grid;grid-template-columns:minmax(0,1.32fr) minmax(0,1fr);gap:16px}
.stack{display:grid;gap:16px;align-content:start}
.panel{min-width:0;display:flex;flex-direction:column;padding:28px 30px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-lg)}
.panel h3{font-size:19px;line-height:1.4;margin-bottom:8px}
.panel p{font-size:13.5px;line-height:1.85;color:var(--muted);text-wrap:pretty}
.panel.feature{padding:34px 36px 30px}
.feature .links{margin-top:auto;padding-top:24px}
.feature-num{display:flex;align-items:baseline;gap:12px;margin:2px 0 16px}
.feature-num b{font-family:var(--serif);font-weight:600;font-size:58px;line-height:.95;letter-spacing:-.03em;color:var(--ink);font-variant-numeric:tabular-nums}
.feature-num span{font-size:13px;color:var(--muted)}
.links{display:flex;flex-wrap:wrap;gap:2px 4px;margin-top:14px;margin-inline-start:-8px;font-size:13px}
.links a{display:inline-flex;align-items:center;padding:5px 8px;border-radius:8px;color:var(--accent);transition:background-color .15s var(--ease),color .15s var(--ease)}
.rows{border-top:1px solid var(--ink)}
.row{display:grid;grid-template-columns:64px minmax(0,1fr);gap:8px 20px;padding:26px 0;border-bottom:1px solid var(--line)}
.row-num{padding-top:5px;font-family:var(--serif);font-size:15px;letter-spacing:.04em;color:var(--faint);font-variant-numeric:tabular-nums}
.row-body{display:grid;grid-template-columns:minmax(170px,.34fr) minmax(0,1fr);gap:4px 36px;align-items:start}
.row-body h3{font-size:20px;line-height:1.4}
.row-body p{grid-column:2;font-size:13.5px;line-height:1.85;color:var(--muted);max-width:44em;text-wrap:pretty}
.row-body .links{grid-column:2}
.layers{display:flex;flex-direction:column;gap:10px;align-items:center}
.layer{display:grid;grid-template-columns:minmax(120px,.85fr) minmax(0,1.55fr) auto;align-items:center;gap:6px 28px;padding:20px 26px;border:1px solid rgba(31,79,70,.14);border-radius:14px;transition:transform .2s var(--ease),background-color .2s var(--ease)}
.layer h3{font-size:21px;letter-spacing:-.01em}
.layer .q{font-size:13px;color:var(--muted)}
.layer .where{font-family:var(--mono);font-size:11.5px;color:var(--accent);white-space:nowrap}
.layer.l1{width:58%;background:rgba(31,79,70,.115)}
.layer.l2{width:68%;background:rgba(31,79,70,.096)}
.layer.l3{width:79%;background:rgba(31,79,70,.078)}
.layer.l4{width:90%;background:rgba(31,79,70,.06)}
.layer.l5{width:100%;background:rgba(31,79,70,.042)}
.layers-note{margin-top:18px;font-size:12.5px;color:var(--faint);text-align:center}
.graph-layout{display:grid;grid-template-columns:minmax(0,1.55fr) minmax(280px,.7fr);gap:20px;align-items:stretch}
.graph-box{min-width:0;display:flex;flex-direction:column;padding:16px 12px 8px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-lg);box-shadow:var(--shadow-sm)}
.graph-scroll{overflow-x:auto;overscroll-behavior:contain;scrollbar-width:thin;border-radius:8px}
.graph-scroll:focus-visible{outline-offset:2px}
svg#graph{display:block;width:100%;min-width:720px;height:auto}
.legend{display:flex;flex-wrap:wrap;gap:8px;padding:12px 8px 8px;font-size:12px}
.legend button{display:inline-flex;align-items:center;gap:7px;min-height:30px;padding:4px 11px;border:1px solid var(--line);border-radius:999px;background:var(--paper);color:var(--muted);transition:border-color .15s var(--ease),color .15s var(--ease),background-color .15s var(--ease)}
.legend button.active{color:var(--ink);border-color:var(--c);background:var(--surface)}
.legend i{display:inline-block;width:16px;height:2px;border-radius:2px;background:var(--c);flex-shrink:0}
.node-detail{min-width:0;padding:26px 26px 24px;background:var(--surface);border:1px solid var(--line);border-radius:var(--radius-lg);box-shadow:var(--shadow-sm)}
.nd-top{display:flex;align-items:center;justify-content:space-between;gap:10px;margin-bottom:12px}
.nd-id{font-family:var(--mono);font-size:11px;letter-spacing:.06em;line-height:1;color:var(--faint);padding:4px 9px;border:1px solid var(--line);border-radius:999px;background:var(--paper)}
.nd-domain{font-size:12px;color:var(--accent);text-align:right}
.nd-title{margin-bottom:10px;font-size:22px;line-height:1.4}
.nd-purpose{margin-bottom:14px;font-size:13.5px;color:var(--muted);line-height:1.85;text-wrap:pretty}
.nd-row{display:grid;grid-template-columns:44px minmax(0,1fr);gap:10px;padding:9px 0;border-top:1px solid var(--line);font-size:12.5px;line-height:1.75}
.nd-row span:first-child{color:var(--faint)}
.nd-row span:last-child{color:var(--ink-2);overflow-wrap:anywhere}
.nd-rel{margin:14px 0 0;padding:0;list-style:none;display:flex;flex-direction:column;gap:7px;font-size:12px;color:var(--muted)}
.nd-rel li{display:grid;grid-template-columns:96px minmax(0,1fr);gap:8px;line-height:1.65}
.nd-rel em{font-style:normal;font-family:var(--mono);font-size:11px;color:var(--accent)}
.nd-src{margin-top:14px;font-family:var(--mono);font-size:10.5px;line-height:1.75;color:var(--faint);overflow-wrap:anywhere}
.recon{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:20px 56px}
.recon h3{margin-bottom:12px;font-size:19px}
.recon-list{list-style:none;margin:0;padding:0;border-top:1px solid var(--ink)}
.recon-list li{display:grid;grid-template-columns:140px minmax(0,1fr);gap:16px;padding:12px 0;border-bottom:1px solid var(--line);font-size:13px;line-height:1.75}
.recon-list b{font-weight:500;color:var(--ink)}
.recon-list span{color:var(--muted)}
.recon-summary{display:grid;grid-template-columns:repeat(4,minmax(0,1fr));gap:14px;margin-top:34px}
.recon-summary div{padding:20px 22px;background:var(--surface);border:1px solid var(--line);border-radius:14px}
.recon-summary b{display:block;margin-bottom:8px;font-family:var(--serif);font-size:22px;line-height:1;color:var(--accent)}
.recon-summary p{font-size:12.5px;line-height:1.8;color:var(--muted);text-wrap:pretty}
.steps{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));border-top:1px solid var(--ink);border-bottom:1px solid var(--line)}
.step{min-width:0;display:flex;flex-direction:column;padding:26px 28px 30px}
.step:first-child{padding-inline-start:0}
.step:last-child{padding-inline-end:0}
.step + .step{border-inline-start:1px solid var(--line)}
.step-num{display:flex;align-items:center;gap:12px;margin-bottom:14px;font-family:var(--serif);font-size:14px;letter-spacing:.08em;color:var(--accent);font-variant-numeric:tabular-nums}
.step-num::after{content:"";flex:1;height:1px;background:var(--line)}
.step h3{margin-bottom:8px;font-size:19px}
.step p{flex:1;font-size:13.5px;line-height:1.85;color:var(--muted);text-wrap:pretty}
.step .links{flex-direction:column;align-items:flex-start;margin-top:14px}
.cmd{display:flex;align-items:center;gap:16px;margin-top:26px;padding:10px 12px 10px 20px;background:var(--code-bg);color:var(--code-ink);border-radius:var(--radius);font-family:var(--mono);font-size:12.5px;line-height:1.9}
.cmd code{flex:1;min-width:0;overflow-x:auto;padding-block:2px;scrollbar-width:thin;scrollbar-color:rgba(255,255,255,.22) transparent;font-family:inherit;white-space:nowrap;color:inherit}
.cmd code span{color:#9cc7bb}
.cmd .copy-btn{flex-shrink:0;padding:5px 12px;border:1px solid rgba(255,255,255,.16);border-radius:8px;font-family:var(--sans);font-size:12px;color:var(--code-faint);transition:color .15s var(--ease),border-color .15s var(--ease)}
.outside{margin-top:20px;font-size:12.5px;line-height:1.85;color:var(--faint)}
footer{padding:40px 0 48px;border-top:1px solid var(--line);font-size:12.5px;color:var(--muted)}
.foot-grid{display:flex;justify-content:space-between;gap:24px 40px;flex-wrap:wrap}
.foot-links{display:flex;flex-wrap:wrap;gap:0 2px;max-width:800px;margin-inline-start:-8px}
.foot-links a{padding:6px 8px;border-radius:8px;color:var(--muted);transition:color .15s var(--ease),background-color .15s var(--ease)}
.foot-note{text-align:right;line-height:1.9;color:var(--faint)}
.motion-ok [data-reveal]{opacity:0;transform:translateY(14px);transition:opacity .6s var(--ease),transform .6s var(--ease)}
.motion-ok [data-reveal].in{opacity:1;transform:none}
.reader{position:fixed;inset:0;z-index:60;display:none;flex-direction:column;background:var(--paper);color:var(--ink)}
.reader.open{display:flex}
body.reading{overflow:hidden}
.rd-bar{position:relative;display:flex;align-items:center;gap:12px;height:60px;padding:0 20px;border-bottom:1px solid var(--line);background:rgba(244,241,234,.92);backdrop-filter:blur(16px);flex:none}
.rd-back,.rd-menu{display:inline-flex;align-items:center;justify-content:center;gap:6px;min-height:36px;padding:0 14px;border:1px solid var(--line);background:var(--surface);border-radius:10px;font-size:13px;color:var(--ink-2);white-space:nowrap;transition:border-color .15s var(--ease),color .15s var(--ease),background-color .15s var(--ease)}
.rd-menu{display:none}
.rd-crumb{display:flex;align-items:center;gap:8px;min-width:0;font-size:12.5px;color:var(--faint);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.rd-crumb b{font-weight:400;color:var(--muted);overflow:hidden;text-overflow:ellipsis}
.rd-crumb i{font-style:normal;color:var(--line-strong)}
.rd-crumb span{color:var(--ink);font-weight:500}
.rd-bar-right{margin-inline-start:auto;display:flex;align-items:center;gap:6px}
.rd-raw{display:inline-flex;align-items:center;min-height:36px;padding:0 10px;border-radius:8px;font-size:12.5px;color:var(--accent);white-space:nowrap;transition:background-color .15s var(--ease)}
.rd-progress{position:absolute;inset-inline:0;bottom:-1px;height:2px;pointer-events:none}
.rd-progress i{display:block;height:100%;width:0;background:var(--accent);transition:width .1s linear}
.rd-body{position:relative;flex:1;min-height:0;display:grid;grid-template-columns:288px minmax(0,1fr)}
.rd-side{z-index:2;display:flex;flex-direction:column;min-height:0;border-inline-end:1px solid var(--line);background:var(--surface)}
.rd-search{position:relative;padding:14px 14px 12px;border-bottom:1px solid var(--line)}
.rd-search input{width:100%;height:40px;padding:0 34px 0 12px;border:1px solid var(--line);border-radius:10px;background:var(--paper);font:inherit;font-size:14px;color:var(--ink);outline:none;transition:border-color .15s var(--ease),box-shadow .15s var(--ease)}
.rd-search input::placeholder{color:var(--faint)}
.rd-search input:focus{border-color:var(--accent);box-shadow:0 0 0 3px rgba(31,79,70,.15)}
.rd-search kbd{position:absolute;inset-inline-end:24px;top:50%;transform:translateY(-50%);padding:1px 7px;border:1px solid var(--line);border-radius:6px;background:var(--surface);font-family:var(--mono);font-size:11px;color:var(--faint);pointer-events:none}
.rd-search:focus-within kbd{opacity:0}
.rd-lib{flex:1;overflow-y:auto;overscroll-behavior:contain;padding:8px 8px 40px;scrollbar-width:thin}
.rd-group{margin-top:14px}
.rd-group:first-child{margin-top:4px}
.rd-group-title{margin:0;padding:0 12px 6px;font-family:var(--mono);font-size:10px;letter-spacing:.12em;color:var(--faint);text-transform:uppercase}
.rd-item{display:block;width:100%;padding:7px 12px;border-radius:8px;text-align:start;font-size:13.5px;line-height:1.6;color:var(--muted);white-space:nowrap;overflow:hidden;text-overflow:ellipsis;transition:background-color .12s var(--ease),color .12s var(--ease)}
.rd-item.active{color:var(--ink);background:var(--accent-soft);font-weight:500}
.rd-hits{padding:4px 0 36px}
.rd-hits-sum{margin:0;padding:10px 12px 6px;font-size:11.5px;color:var(--faint)}
.rd-hit{display:block;width:100%;margin-top:2px;padding:12px;border-radius:10px;text-align:start;transition:background-color .12s var(--ease)}
.rd-hit b{display:block;font-size:13.5px;font-weight:500;color:var(--ink)}
.rd-hit small{display:block;margin-top:2px;font-family:var(--mono);font-size:10.5px;color:var(--faint);word-break:break-all}
.rd-hit p{margin-top:4px;font-size:12px;line-height:1.65;color:var(--muted);overflow-wrap:anywhere}
.rd-hit mark{padding:0 1px;border-radius:2px;background:rgba(31,79,70,.17);color:var(--ink)}
.rd-main{position:relative;min-width:0;min-height:0;overflow-y:auto;overscroll-behavior:contain;background:var(--paper);outline:none;scrollbar-width:thin}
.rd-doc{display:grid;grid-template-columns:minmax(0,760px) 200px;gap:56px;justify-content:center;align-items:start;padding:48px 44px 128px}
.rd-doc.no-toc{grid-template-columns:minmax(0,760px)}
.rd-doc.no-toc .rd-toc{display:none}
.rd-article{min-width:0}
.rd-title{margin:0 0 14px;font-size:clamp(30px,3.4vw,42px);line-height:1.24;font-weight:700;letter-spacing:-.02em;text-wrap:balance}
.rd-meta{display:flex;flex-wrap:wrap;align-items:center;gap:6px 16px;margin-bottom:30px;padding-bottom:18px;border-bottom:1px solid var(--ink);font-size:12px;color:var(--faint)}
.rd-meta code{font-family:var(--mono);font-size:11.5px;color:var(--muted)}
.rd-content{font-size:16px;line-height:1.9;overflow-wrap:break-word;text-wrap:pretty}
.rd-content > :first-child{margin-top:0}
.rd-content h2{margin:52px 0 16px;padding-top:22px;border-top:1px solid var(--line);font-size:25px;line-height:1.4}
.rd-content h3{margin:34px 0 12px;font-size:19.5px;line-height:1.5}
.rd-content h4,.rd-content h5,.rd-content h6{margin:26px 0 10px;font-size:16.5px}
.rd-content p{margin:0 0 16px}
.rd-content ul,.rd-content ol{margin:0 0 16px;padding-inline-start:1.5em}
.rd-content li{margin:5px 0}
.rd-content li > ul,.rd-content li > ol{margin:4px 0}
.rd-content code{padding:1.5px 6px;border-radius:5px;background:rgba(25,23,19,.07);font-family:var(--mono);font-size:.85em;color:#2a2722;overflow-wrap:anywhere}
.rd-content a{color:var(--accent);text-decoration:underline;text-decoration-color:rgba(31,79,70,.35);text-decoration-thickness:1px;text-underline-offset:3px}
.rd-content strong{font-weight:600;color:var(--ink)}
.rd-content hr{margin:38px 0;border:0;border-top:1px solid var(--line)}
.rd-content img{display:block;max-width:100%;height:auto;margin:22px 0 24px;border-radius:12px;border:1px solid var(--line);background:var(--paper)}
.rd-content td img{margin:0;border-radius:8px}
.rd-content .codeblock{margin:18px 0 22px;border-radius:12px;background:var(--code-bg);color:var(--code-ink);overflow:hidden}
.rd-content .code-head{display:flex;align-items:center;justify-content:space-between;padding:8px 14px;border-bottom:1px solid rgba(255,255,255,.08);font-family:var(--mono);font-size:11px;letter-spacing:.06em;color:var(--code-faint)}
.rd-content .copy-btn{margin-inline-end:-4px;padding:3px 8px;border-radius:6px;font-size:11px;color:var(--code-faint)}
.rd-content .codeblock pre{margin:0;padding:14px 18px;overflow-x:auto;font-family:var(--mono);font-size:12.5px;line-height:1.75;tab-size:2}
.rd-content .codeblock code{padding:0;background:none;color:inherit;font-size:inherit;white-space:pre;overflow-wrap:normal}
.rd-content .table-wrap{margin:18px 0 24px;overflow-x:auto;border-top:1px solid var(--ink);border-bottom:1px solid var(--line)}
.rd-content table{width:100%;border-collapse:collapse;font-size:13.5px;line-height:1.7}
.rd-content th{padding:10px 14px;text-align:start;vertical-align:bottom;font-weight:500;color:var(--ink);white-space:nowrap;border-bottom:1px solid var(--line-strong)}
.rd-content td{padding:10px 14px;vertical-align:top;color:var(--ink-2);border-bottom:1px solid var(--line)}
.rd-content tr:last-child td{border-bottom:0}
.rd-content td code{font-size:11.5px;white-space:normal}
.rd-content blockquote{margin:20px 0 24px;padding:18px 24px 2px;border:1px solid var(--line);border-radius:12px;background:var(--surface)}
.rd-content blockquote blockquote{background:var(--paper)}
.rd-content blockquote h2{margin:6px 0 12px;padding-top:0;border-top:0;font-size:21px}
.rd-content blockquote h3{font-size:17px;margin:24px 0 8px}
.rd-content blockquote > :last-child,.rd-content .vol > :last-child{margin-bottom:14px}
.rd-content .vol{margin:22px 0;padding:16px 22px 2px;border:1px solid rgba(138,75,40,.26);border-radius:12px;background:var(--warm-soft)}
.rd-content .vol-tag{margin:0 0 10px;font-family:var(--mono);font-size:11px;letter-spacing:.03em;color:var(--warm)}
.rd-pager{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:14px;margin-top:56px;padding-top:22px;border-top:1px solid var(--line)}
.rd-page{display:flex;flex-direction:column;gap:3px;min-width:0;padding:14px 18px;border:1px solid var(--line);border-radius:12px;background:var(--surface);text-align:start;transition:border-color .15s var(--ease),background-color .15s var(--ease)}
.rd-page small{font-size:11px;letter-spacing:.06em;color:var(--faint)}
.rd-page span{font-size:13.5px;color:var(--ink);overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.rd-page.next{grid-column:2;text-align:end}
.rd-toc{position:sticky;top:36px;max-height:calc(100vh - 128px);overflow-y:auto;overscroll-behavior:contain;padding:4px 0;font-size:12px;scrollbar-width:thin}
.rd-toc-title{margin:0 0 10px;font-family:var(--mono);font-size:10.5px;letter-spacing:.16em;color:var(--faint);text-transform:uppercase}
.rd-toc a{display:block;padding:5px 0;line-height:1.55;color:var(--muted);border-radius:4px}
.rd-toc a.lv3{padding-inline-start:14px;font-size:11.5px}
.rd-toc a.active{color:var(--accent);font-weight:500}
.rd-scrim{display:none}
@media (hover:hover){
.top-nav a:hover{color:var(--ink);background:rgba(25,23,19,.05)}
.btn.solid:hover{background:var(--accent);border-color:var(--accent)}
.btn.ghost:hover{border-color:var(--ink);background:var(--surface)}
.btn:hover .arr,.link-more:hover .arr{transform:translateX(3px)}
.link-more:hover{color:var(--ink)}
.station:hover{border-color:var(--line-strong);box-shadow:var(--shadow-sm);transform:translateY(-2px)}
.files a:hover{background:var(--accent-soft);color:var(--ink)}
.links a:hover{background:var(--accent-soft);color:var(--ink)}
.layer:hover{transform:translateY(-1px);background:rgba(31,79,70,.1)}
.legend button:hover{color:var(--ink);border-color:var(--c)}
.cmd .copy-btn:hover{color:var(--code-ink);border-color:rgba(255,255,255,.32)}
.foot-links a:hover{color:var(--ink);background:rgba(25,23,19,.05)}
.rd-back:hover,.rd-menu:hover{border-color:var(--line-strong);color:var(--ink);background:#fff}
.rd-raw:hover{background:var(--accent-soft)}
.rd-item:hover,.rd-hit:hover{color:var(--ink);background:rgba(25,23,19,.045)}
.rd-content a:hover{text-decoration-color:var(--accent)}
.rd-content .copy-btn:hover{color:var(--code-ink);background:rgba(255,255,255,.08)}
.rd-page:hover{border-color:var(--line-strong);background:#fff}
.rd-toc a:hover{color:var(--ink)}
}
@media (max-width:1120px){
.rd-doc{grid-template-columns:minmax(0,760px);padding:42px 34px 110px}
.rd-toc{display:none}
}
@media (max-width:1100px){
.hero{grid-template-columns:minmax(0,1fr);gap:40px;padding:64px 0 56px}
.stats{max-width:560px}
.bento{grid-template-columns:minmax(0,1fr)}
.graph-layout{grid-template-columns:minmax(0,1fr)}
.recon{grid-template-columns:minmax(0,1fr);gap:32px}
.steps{grid-template-columns:minmax(0,1fr);border-bottom:0}
.step,.step:first-child,.step:last-child{padding:24px 0;border-inline-start:0}
.step + .step{border-top:1px solid var(--line)}
section{padding:72px 0}
}
@media (max-width:980px){
:root{--header-h:92px}
.top-inner{flex-wrap:wrap;gap:0 16px;padding-top:10px}
.brand{order:1}
.progress-mini{order:2;margin-inline-start:auto}
.top-nav{order:3;flex-basis:100%;margin-top:4px;padding-bottom:8px;overflow-x:auto;scrollbar-width:none;gap:2px}
.top-nav::-webkit-scrollbar{display:none}
.top-nav a{display:inline-flex;align-items:center;min-height:40px}
.sec-head{grid-template-columns:minmax(0,1fr);gap:10px}
.sec-head > p{justify-self:start;text-align:start}
.row-body{grid-template-columns:minmax(0,1fr)}
.row-body p,.row-body .links{grid-column:1}
.stations{grid-template-columns:minmax(0,1fr)}
.layers .layer{width:100%;grid-template-columns:minmax(0,1fr);gap:4px;padding:16px 18px}
.layer .where{white-space:normal}
.recon-summary{grid-template-columns:repeat(2,minmax(0,1fr))}
}
@media (max-width:860px){
.rd-body{grid-template-columns:minmax(0,1fr)}
.rd-side{position:absolute;inset-block:0;inset-inline-start:0;width:min(84vw,320px);transform:translateX(-102%);transition:transform .24s var(--ease);box-shadow:16px 0 40px -26px rgba(25,23,19,.45)}
.reader.side-open .rd-side{transform:none}
.rd-scrim{display:block;position:absolute;inset:0;z-index:1;background:rgba(25,23,19,.32);opacity:0;pointer-events:none;transition:opacity .2s var(--ease)}
.reader.side-open .rd-scrim{opacity:1;pointer-events:auto}
.rd-menu{display:inline-flex}
.rd-crumb{display:none}
.rd-doc{grid-template-columns:minmax(0,1fr);padding:30px 22px 96px}
.rd-bar{padding:0 12px;gap:8px}
.rd-search input{font-size:16px}
.rd-item{padding:11px 12px}
.rd-back,.rd-menu{min-height:40px}
}
@media (max-width:680px){
.wrap{width:calc(100% - 36px)}
.hero h1{font-size:clamp(34px,10.4vw,44px)}
.stat b{font-size:28px}
.row{grid-template-columns:minmax(0,1fr);gap:4px}
.row-num{display:none}
.recon-summary{grid-template-columns:minmax(0,1fr)}
.recon-list li{grid-template-columns:minmax(0,1fr);gap:2px}
.station{padding:22px 20px 16px}
.station-foot{flex-wrap:wrap}
.progress-note{display:none}
}
@media (prefers-reduced-motion:reduce){
html{scroll-behavior:auto}
*,*::before,*::after{animation-duration:.01ms!important;animation-iteration-count:1!important;transition-duration:.01ms!important}
.motion-ok [data-reveal]{opacity:1;transform:none;transition:none}
}
@media print{
.top,.skip,body::before{display:none}
.motion-ok [data-reveal]{opacity:1!important;transform:none!important}
}
</style>
</head>
<body>
<a class="skip" href="#main">跳到正文</a>
<header class="top">
  <div class="wrap top-inner">
    <a class="brand" href="#main" aria-label="LLM Agent Big Study，回到顶部">
      <svg class="brand-mark" viewBox="0 0 24 24" aria-hidden="true"><rect x="1" y="1" width="22" height="22" rx="6" fill="#191713"/><circle cx="12" cy="9.4" r="3" fill="#7fb3a4"/><path d="M6.6 17.6c1.6-2.6 3.4-3.9 5.4-3.9s3.8 1.3 5.4 3.9" fill="none" stroke="#f4f1ea" stroke-width="1.8" stroke-linecap="round"/></svg>
      <span>LLM Agent <em>Big Study</em></span>
    </a>
    <nav class="top-nav" id="topNav" aria-label="页面导航">
      <a href="#stations">十站路线</a>
      <a href="#promptlab">提示词库</a>
      <a href="#landscape">外部调研</a>
      <a href="#layers">五层骨架</a>
      <a href="#concepts">概念依赖</a>
      <a href="#recon">路线对账</a>
      <a href="#testing">怎么测自己</a>
      <a href="#/doc/README.md">文档库</a>
    </nav>
    <div class="progress-mini" id="miniProgress" aria-live="polite">已学 0 / 10</div>
  </div>
</header>

<main id="main" tabindex="-1">
  <section class="hero wrap">
    <div class="hero-copy">
      <p class="hero-eyebrow">池鱼cy 著 · 让AI更会用AI</p>
      <h1>从会用大模型，<br>到真正会做 <em>LLM Agent</em></h1>
      <p class="lede">五层骨架，十站路线。学完能独立写最小实现，也能对别人的实现给出有证据的判断。每一站都有讲义、可运行复现、真实项目锚点、失败样本与诊断题。</p>
      <div class="actions">
        <a class="btn solid" href="eval/pre_test.md">先做前测<span class="arr" aria-hidden="true">→</span></a>
        <a class="btn ghost" href="#stations">从第 0 站走</a>
        <a class="link-more" href="README.md">使用说明<span class="arr" aria-hidden="true">→</span></a>
      </div>
    </div>
    <aside class="stats" aria-label="平台数据">
      <div class="stat"><b>10</b><span>站点，第 0–9 站</span></div>
      <div class="stat"><b>21</b><span>概念节点，六类关系 43 条</span></div>
      <div class="stat"><b>11/11</b><span>复现与预期输出一致</span></div>
      <div class="stat"><b>46</b><span>提示词条目，8 类；静态契约 6.28 → 18.85</span></div>
      <div class="stat"><b>63</b><span>来源条目 + 19 条误区</span></div>
      <p class="stats-foot">复现实跑 11/11 一致 · Python 3.10 · Windows PowerShell。框架固定 smolagents 1.26.1 / LangGraph 1.2.25。提示词黑盒 A/B 已备好未跑，不把静态分写成实测效果。</p>
    </aside>
  </section>

  <section id="stations" class="wrap">
    <div class="sec-head">
      <div>
        <p class="kicker">01 / 路线</p>
        <h2>十站路线</h2>
      </div>
      <p>核心 = 学完能独立做并能评别人做的；认知 = 能读懂、能判断何时用，不要求动手精通。</p>
    </div>
    <div class="progress-row">
      <span class="progress-label">学习进度</span>
      <div class="progress-track" id="progressBar" role="progressbar" aria-label="学习进度" aria-valuemin="0" aria-valuemax="10" aria-valuenow="0"><span class="progress-fill" id="progressFill"></span></div>
      <span class="progress-text" id="progressText">已学 0 / 10</span>
      <span class="progress-note">进度只保存在浏览器里</span>
    </div>
    <div class="stations" id="stationGrid"></div>
  </section>

  <section id="promptlab" class="wrap">
    <div class="sec-head">
      <div>
        <p class="kicker">02 / 提示词</p>
        <h2>提示词库与评测</h2>
      </div>
      <p>46 条提示词来自参考项目、对话记录、随手记与独立调研，按 8 类整理，先清洗再评测。静态契约分只查要素齐不齐；真实模型黑盒对照已备好未跑。</p>
    </div>
    <div class="bento">
      <article class="panel feature">
        <div class="feature-num"><b>46</b><span>条 · 8 类</span></div>
        <p>参考项目 9、独立调研 5、对话记录 6、平台原创 1、随手记 25。39 条改写、3 条保留、4 条新增；每条保留来源、原版、问题、优化版与改动理由。</p>
        <div class="links">
          <a href="prompt_lab/library.md">提示词库（人读版）</a>
          <a href="prompt_lab/prompts.json">机器可读 JSON</a>
          <a href="prompt_lab/corpus_cleaning.md">语料清洗记录</a>
          <a href="prompt_lab/notes_ideas.md">随手记思路汇总</a>
          <a href="prompt_lab/notes_batch3.md">第三批材料盘点</a>
          <a href="prompt_lab/synthesis.md">提示词归纳</a>
        </div>
      </article>
      <div class="stack">
        <article class="panel">
          <h3>基准与 rubric</h3>
          <p>一手调研 PromptRobust、FormatSpread、MT-Bench / G-Eval、HELM、APE、OPRO、ProTeGi、DSPy、PromptAgent 与 promptfoo；落地为 10 维静态 lint 与 12 条预注册黑盒用例。</p>
          <div class="links">
            <a href="prompt_lab/benchmarks.md">评测基准调研</a>
            <a href="prompt_lab/rubric.md">评测 rubric</a>
            <a href="evidence/prompt_library_eval.json">静态评测报告</a>
          </div>
        </article>
        <article class="panel">
          <h3>对照与边界</h3>
          <p>静态契约 6.28 → 18.85（满分 20，10/10 条不变量通过）；黑盒 A/B 因本地模型未按 JSON 指令完成且无 API Key，标 not_run，不冒充实测质量提升。</p>
          <div class="links">
            <a href="prompt_lab/eval_cases.json">12 条黑盒用例</a>
            <a href="prompt_lab/run_ab.py">A/B 断言脚本</a>
            <a href="stations/01_prompt/讲义.md">第 1 站：Prompt 层</a>
          </div>
        </article>
      </div>
    </div>
    <div class="cmd codeblock"><code tabindex="0" aria-label="命令，可横向滚动">python -X utf8 prompt_lab/evaluate_prompts.py</code><button type="button" class="copy-btn" aria-label="复制命令">复制</button></div>
  </section>

  <section id="landscape" class="wrap">
    <div class="sec-head">
      <div>
        <p class="kicker">03 / 调研</p>
        <h2>外部生态调研</h2>
      </div>
      <p>大厂公开实践、GitHub 高热项目、现成教学网站三类材料，只做生态坐标与对照锚点，不替代站内讲义和复现。数字为快照值。</p>
    </div>
    <div class="rows">
      <article class="row">
        <span class="row-num" aria-hidden="true">01</span>
        <div class="row-body">
          <h3>大厂公开内容</h3>
          <p>Anthropic 的上下文工程、长程任务 harness 与工具设计；OpenAI、Google、Microsoft 的官方指南与课程；阿里 AgentScope、腾讯 LoopForge、DeepSeek Harness、Kimi 资源页与信通院《驾驭工程》报告。中心词从 Prompt 转向 Harness。</p>
          <div class="links">
            <a href="external_landscape.md">外部生态调研全文</a>
            <a href="sources.md">来源清单（新增 S38–S63）</a>
          </div>
        </div>
      </article>
      <article class="row">
        <span class="row-num" aria-hidden="true">02</span>
        <div class="row-body">
          <h3>GitHub 高热项目</h3>
          <p>GitHub API 快照抓取 60 个仓库与 6 个 topic 榜单：工作台与低代码、Coding Agent / Harness、Agent 框架、记忆/检索/MCP、教程与清单五簇。star 是快照值，不等于质量；archived 不选。</p>
          <div class="links">
            <a href="evidence/github_repos_snapshot.json">GitHub 快照 JSON</a>
            <a href="coverage-gap.md">覆盖差距（新增第七节）</a>
          </div>
        </div>
      </article>
      <article class="row">
        <span class="row-num" aria-hidden="true">03</span>
        <div class="row-body">
          <h3>现成教学网站</h3>
          <p>HF Agents Course、DeepLearning.AI、LangChain Academy、OpenAI / Anthropic Academy、Microsoft AI Agents for Beginners、Kaggle 5-Day、MCP 文档，以及 Datawhale、李博杰开源书等中文教程。选学建议按站给出，不占本站学时。</p>
          <div class="links">
            <a href="external_landscape.md">教学网站对照表</a>
            <a href="README.md">使用说明</a>
          </div>
        </div>
      </article>
    </div>
  </section>

  <section id="layers" class="wrap">
    <div class="sec-head">
      <div>
        <p class="kicker">04 / 深度</p>
        <h2>五层骨架</h2>
      </div>
      <p>Prompt → Context → Harness → Loop → Graph 是嵌套关系，外层不替代内层：没有好的 Context，Harness 只是空壳；没有好的 Harness，Loop 只会放大错误；没有 Graph，Loop 会只讨好评测集。</p>
    </div>
    <div class="layers">
      <div class="layer l1"><h3>Prompt</h3><p class="q">这一次怎么说</p><span class="where">第 1 站 · 核心</span></div>
      <div class="layer l2"><h3>Context</h3><p class="q">模型知道什么</p><span class="where">第 2、5 站 · 核心</span></div>
      <div class="layer l3"><h3>Harness</h3><p class="q">在什么环境里干、干完怎么验</p><span class="where">第 3、4、7 站 · 核心</span></div>
      <div class="layer l4"><h3>Loop</h3><p class="q">系统自己发现改进点、自己跑一轮、自己验</p><span class="where">第 4、9 站 · 核心</span></div>
      <div class="layer l5"><h3>Graph</h3><p class="q">用什么治理结构防止 Loop 跑偏</p><span class="where">第 6、7、9 站 · 核心</span></div>
    </div>
    <p class="layers-note">第 0 站是前提，第 7 站横切验证每一层，第 8 站回看框架，第 9 站集成。</p>
  </section>

  <section id="concepts" class="wrap">
    <div class="sec-head">
      <div>
        <p class="kicker">05 / 概念</p>
        <h2>概念依赖图</h2>
      </div>
      <p>节点字段沿用智能体技能图谱 schema；关系只用 depends_on / verifies / produces / governs / repairs / maps_to 六类。悬停或点选节点，右侧看定义与关系。</p>
    </div>
    <div class="graph-layout">
      <div class="graph-box">
        <div class="graph-scroll" tabindex="0" role="region" aria-label="概念依赖图，可横向滚动"><svg id="graph" viewBox="0 0 1040 420" role="img" aria-label="21 个概念节点与 43 条关系的弧线图"></svg></div>
        <div class="legend" id="legend" role="group" aria-label="按关系类型筛选"></div>
      </div>
      <aside class="node-detail" id="nodeDetail" aria-live="polite"></aside>
    </div>
  </section>

  <section id="recon" class="wrap">
    <div class="sec-head">
      <div>
        <p class="kicker">06 / 对账</p>
        <h2>两条参照线对账</h2>
      </div>
      <p>外部路线基线用来查漏与划界；参考项目五层地图用来定深度。不照抄外部 9 站，也不让并排的模块替代嵌套的深度。</p>
    </div>
    <div class="recon">
      <div>
        <h3>外部 9 站基线</h3>
        <ul class="recon-list">
          <li><b>大模型底层逻辑</b><span>收窄为第 0 站（认知），只讲到能解释幻觉、窗口与计费</span></li>
          <li><b>Prompt 工程</b><span>加深为第 1 站（核心）：契约、结构化校验、同题前后对照</span></li>
          <li><b>RAG</b><span>并入第 2 站 Context，补来源分层、冲突与整理成本</span></li>
          <li><b>Function Calling</b><span>扩为第 3 站：schema、校验、韧性、hooks 与 CLI/MCP/SKILL</span></li>
          <li><b>LangChain / Dify</b><span>缩为第 8 站（认知）：只固定版本读 smolagents 与 LangGraph</span></li>
          <li><b>AI Agent（多 Agent、记忆、自主决策）</b><span>拆为第 4、5、6 站（核心），并补停止条件、预算、权限与治理</span></li>
          <li><b>模型微调</b><span>降为第 8 站决策层（认知），不做训练实操</span></li>
          <li><b>企业级项目实战</b><span>缩为第 9 站：参考项目副本上的二选一小项目 + rubric</span></li>
          <li><b>作品集与岗位转型</b><span>砍掉，列为边界外</span></li>
        </ul>
      </div>
      <div>
        <h3>参考项目五层地图</h3>
        <ul class="recon-list">
          <li><b>Prompt</b><span>“这一次怎么说” → 第 1 站；第 0 站是前提</span></li>
          <li><b>Context</b><span>“模型知道什么” → 第 2 站检索与冲突，第 5 站跨会话记忆与人工升格</span></li>
          <li><b>Harness</b><span>“在什么环境里干、干完怎么验” → 第 3 站工具、第 4 站循环与重置、第 7 站四层评测</span></li>
          <li><b>Loop</b><span>“自己发现改进点、自己跑一轮、自己验” → 第 4 站外循环、第 9 站实战</span></li>
          <li><b>Graph</b><span>“用什么治理结构防止 Loop 跑偏” → 第 6 站角色与三权分开、第 7 站评测权、第 9 站应用</span></li>
        </ul>
      </div>
    </div>
    <div class="recon-summary">
      <div><b>并</b><p>RAG 并入 Context；Function Calling 扩为工具与接口；多 Agent / 记忆 / 自主决策拆开各归其层。</p></div>
      <div><b>降</b><p>底层逻辑、框架、微调全部降到认知级，只保留支撑判断的部分。</p></div>
      <div><b>砍</b><p>作品集与岗位包装、框架全景对比、微调训练实操、通用编程教学、先搭后端与数据库。</p></div>
      <div><b>补</b><p>安全与权限、可观测与证据、长程 Loop 外循环——来自参考项目的真实失败样本。</p></div>
    </div>
  </section>

  <section id="testing" class="wrap">
    <div class="sec-head">
      <div>
        <p class="kicker">07 / 评测</p>
        <h2>怎么测自己</h2>
      </div>
      <p>评测先于内容：每站先写通过判据，再写讲义。判据与盲评 rubric 在产出前写定，完成后另找未参与者或另一个模型盲评。</p>
    </div>
    <div class="steps">
      <article class="step">
        <span class="step-num">01</span>
        <h3>前测 · 找起点</h3>
        <p>20 道单选（每题 2 分）+ 2 道开放情景题（每题 30 分），按站汇总正确率与失分点，决定从哪一站开始补。</p>
        <div class="links">
          <a href="eval/pre_test.md">前测卷</a>
          <a href="eval/pre_test.json">结构化题库</a>
          <a href="eval/criteria.md">判据与观察点</a>
        </div>
      </article>
      <article class="step">
        <span class="step-num">02</span>
        <h3>站内 · 边学边验</h3>
        <p>每站 4 道诊断题，含 1 道“先预测再运行”；每个复现在干净环境从零跑通，对照 expected 输出，记录到 evidence/。</p>
        <div class="links">
          <a href="evidence/repro_runs.json">复现实跑汇总</a>
          <a href="misconceptions.md">19 条误区清单</a>
          <a href="stations/07_eval_evidence/quiz.md">第 7 站诊断题示例</a>
        </div>
      </article>
      <article class="step">
        <span class="step-num">03</span>
        <h3>后测与结业</h3>
        <p>后测 80 分及格，三条一票否决：混淆 pass@N/pass^N、生成者自任判定或模型自动升格、把未运行写成已验证。结业按六维 100 分、80 分通过且五条硬门禁全过。</p>
        <div class="links">
          <a href="eval/post_test.md">后测卷</a>
          <a href="eval/rubric_blind.md">盲评 rubric</a>
          <a href="eval/rubric_capstone.md">结业 rubric</a>
        </div>
      </article>
    </div>
    <div class="cmd codeblock"><code tabindex="0" aria-label="命令，可横向滚动">python -X utf8 tools/score_test.py eval/pre_test.json eval/answer_sheet.example.json --manual eval/manual_scores.example.json</code><button type="button" class="copy-btn" aria-label="复制命令">复制</button></div>
    <p class="outside">边界外：作品集与岗位转型包装、框架全景横向对比、微调训练实操、通用编程教学、先搭后端与数据库。</p>
  </section>
</main>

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
    <div class="foot-note">© 池鱼cy · 让AI更会用AI<br>纯静态页 · 无后端 · 无外链依赖</div>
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
const TYPE_COLOR = {depends_on:"#2f5a52", verifies:"#7a6248", produces:"#4d6b4a", governs:"#7a4a54", repairs:"#9a5b36", maps_to:"#615c86"};
const GRAPH_C = {surface:"#fbfaf6", ink:"#191713", accent:"#1f4f46", soft:"#e4ece7", muted:"#6f685c", line:"#cfc7b8"};
const STORE_KEY = "llm-agent-big-study-progress";

function stationCard(s) {
  const cols = [["讲义","讲义.md"],["复现","repro/"],["锚点","anchor.md"],["失败样本","failure.md"],["诊断","quiz.md"]];
  const links = cols.map(([label, file]) => `<a href="stations/${s.id}/${file}">${label}</a>`).join("");
  return `<article class="station" data-id="${s.id}">
    <div class="station-top"><span class="station-num">${s.num}</span><span class="station-depth ${s.depth === "核心" ? "is-core" : "is-cog"}">${s.depth}</span></div>
    <h3>${s.title}</h3>
    <p class="goal">${s.goal}</p>
    <p class="anchors">${s.anchors}</p>
    <div class="station-foot">
      <nav class="files">${links}</nav>
      <label class="done"><input type="checkbox" data-station="${s.id}" aria-label="标记第 ${s.num} 站为已学">学完</label>
    </div>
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
      "stroke-width": 1.35,
      "stroke-opacity": .5,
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
    const dot = el("circle", { cx: x, cy: BASE, r: 5.5, fill: GRAPH_C.surface, stroke: GRAPH_C.ink, "stroke-width": 1.5 });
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

let pinned = null;

function buildLegend() {
  const counts = {};
  RELATIONS.forEach(r => { counts[r.type] = (counts[r.type] || 0) + 1; });
  const box = document.getElementById("legend");
  box.innerHTML = Object.keys(TYPE_COLOR).map(t => `<button type="button" data-type="${t}" style="--c:${TYPE_COLOR[t]}" aria-pressed="false"><i></i>${TYPE_LABEL[t]} ${t} · ${counts[t] || 0}</button>`).join("");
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
    let opacity = .28;
    if (activeType) opacity = p.dataset.type === activeType ? .9 : .08;
    if (id) opacity = touches && typeOk ? 1 : (activeType && p.dataset.type === activeType ? .1 : .07);
    p.setAttribute("stroke-opacity", opacity);
    p.setAttribute("stroke-width", touches && typeOk ? 2.2 : 1.35);
  });
  graph.querySelectorAll(".gnode").forEach(g => {
    const nid = g.dataset.id;
    const on = nid === id || (id && neighborIds.has(nid));
    const dot = g.querySelector("circle");
    dot.setAttribute("fill", nid === id ? GRAPH_C.accent : (on ? GRAPH_C.soft : GRAPH_C.surface));
    dot.setAttribute("r", nid === id ? 7 : 5.5);
    g.querySelector("text").setAttribute("fill", nid === id ? GRAPH_C.ink : GRAPH_C.muted);
    g.setAttribute("opacity", id && !on ? .42 : 1);
  });
  renderDetail(id);
}

function renderDetail(id) {
  if (!id) {
    detail.innerHTML = `<div class="nd-top"><span class="nd-id">C01–C21</span><span class="nd-domain">概念节点</span></div>
      <h3 class="nd-title">悬停或点选一个节点</h3>
      <p class="nd-purpose">21 个节点按 C01–C21 排成一行，弧线表示依赖、验证、产出、治理、修复、映射六类关系。点选节点可固定右侧详情，再点一次取消。</p>
      <div class="nd-row"><span>图例</span><span>点击下方六类关系可只看某一类：依赖链、验证链、治理链、修复链会分别显形。</span></div>`;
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

function setupScrollSpy() {
  const links = [...document.querySelectorAll("#topNav a[href^='#']")].filter(a => {
    const id = a.getAttribute("href").slice(1);
    return id && id.charAt(0) !== "/" && document.getElementById(id);
  });
  const sections = links.map(a => document.getElementById(a.getAttribute("href").slice(1)));
  let ticking = false;
  const syncHeader = () => {
    const h = document.querySelector(".top");
    if (h) document.documentElement.style.setProperty("--header-h", h.offsetHeight + "px");
  };
  const update = () => {
    ticking = false;
    const pad = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--header-h")) || 64;
    const line = pad + 110;
    let act = "";
    sections.forEach(s => { if (s.getBoundingClientRect().top <= line) act = s.id; });
    links.forEach(a => {
      if (a.getAttribute("href") === "#" + act) a.setAttribute("aria-current", "true");
      else a.removeAttribute("aria-current");
    });
  };
  window.addEventListener("scroll", () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } }, { passive: true });
  window.addEventListener("resize", () => { syncHeader(); update(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { syncHeader(); update(); });
  syncHeader();
  update();
}

function setupReveal() {
  if (!("IntersectionObserver" in window)) return;
  if (window.matchMedia && window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const targets = [...document.querySelectorAll(".station, .panel, .row, .layer, .step, .graph-box, .node-detail, .recon > div, .recon-summary > div, .cmd, .sec-head")];
  if (!targets.length) return;
  targets.forEach(el => {
    const sibs = el.parentElement ? [...el.parentElement.children] : [];
    const idx = Math.max(0, sibs.indexOf(el));
    el.dataset.reveal = "";
    el.style.transitionDelay = Math.min(idx, 4) * 55 + "ms";
  });
  document.documentElement.classList.add("motion-ok");
  const io = new IntersectionObserver(entries => {
    entries.forEach(en => {
      if (en.isIntersecting) { en.target.classList.add("in"); io.unobserve(en.target); }
    });
  }, { rootMargin: "0px 0px -6% 0px", threshold: 0.01 });
  targets.forEach(el => io.observe(el));
  window.addEventListener("beforeprint", () => targets.forEach(el => el.classList.add("in")));
}

setupScrollSpy();
setupReveal();
</script>
</body>
</html>
'''

DOC_LIB, DOCS = collect_docs()
html = TEMPLATE.replace("__STATIONS__", json.dumps(STATIONS, ensure_ascii=False))
html = html.replace("__NODES__", json.dumps(NODES, ensure_ascii=False))
html = html.replace("__RELATIONS__", json.dumps(RELATIONS, ensure_ascii=False))
html = html.replace("__DOC_LIB__", js_json(DOC_LIB))
html = html.replace("__DOCS__", js_json(DOCS))
(ROOT / "index.html").write_text(html, encoding="utf-8")
print(f"index.html written: {len(html)} chars, {len(DOCS)} docs embedded, {len(DOC_LIB)} groups")
print(len(html))