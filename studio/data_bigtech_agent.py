# -*- coding: utf-8 -*-
# 三巨头 Agent 工程路线对照（对账 research/bigtech_agent_architecture_1229 与第 8 站）

META = {
    "name": "三巨头 Agent 工程路线",
    "en": "Anthropic · OpenAI · Google (2024–2026)",
    "paper": "20 份一手官方文章 / SDK 源码 / 协议规范横向对账",
    "theme": "大厂架构对照 · 共识与分歧",
    "summary_pro": "横向拆解 Anthropic（极简循环 + 上下文工程 + Skills）、OpenAI（Responses/Agents SDK + Handoff + 护栏）与 Google（Interactions API + ADK 2.0 + A2A）三大工程体系的架构共性与路线分歧。",
    "summary_teach": "看懂 Claude、OpenAI、Google 三家各自怎么搭 Agent：哪些底层规律三家完全一致，哪些地方各有侧重，选型时不盲跟风。",
}

NODES = [
    {"id": "anthropic", "label": "Anthropic 路线", "en": "Minimal Loop + Skills + MCP", "shape": "简单组合 > 重框架",
     "x": 20, "y": 40, "w": 216, "h": 100, "color": "#c2410c", "kind": "enc"},
    {"id": "openai", "label": "OpenAI 路线", "en": "Responses + Agents SDK", "shape": "Handoff + 乐观护栏",
     "x": 20, "y": 176, "w": 216, "h": 100, "color": "#0284c7", "kind": "enc"},
    {"id": "google", "label": "Google 路线", "en": "Interactions + ADK + A2A", "shape": "分层编排 + 跨厂协议",
     "x": 20, "y": 312, "w": 216, "h": 100, "color": "#15803d", "kind": "enc"},

    {"id": "consensus", "label": "跨厂 4 大核心共识", "en": "Cache · Disclosure · Sandbox · Eval", "shape": "三家高度收敛",
     "x": 410, "y": 96, "w": 224, "h": 116, "color": "#6d28d9", "kind": "stage", "badge": "核心收敛"},
    {"id": "divergence", "label": "关键架构分歧点", "en": "SDK vs Protocol · Sync vs Async", "shape": "选型权衡区",
     "x": 410, "y": 272, "w": 224, "h": 108, "color": "#b45309", "kind": "mid"},

    {"id": "oss_fw", "label": "开源框架对账", "en": "smolagents · LangGraph · DeerFlow", "shape": "第 8 站对照",
     "x": 760, "y": 96, "w": 216, "h": 116, "color": "#0369a1", "kind": "dec"},
    {"id": "decision", "label": "工程选型决策树", "en": "When to Use What", "shape": "先手写最小循环再选框",
     "x": 760, "y": 272, "w": 216, "h": 108, "color": "#9f1239", "kind": "io"},
]

EDGES = [
    {"src": "anthropic", "dst": "consensus", "label": "上下文/Skills", "anchor": ["r", "l"]},
    {"src": "openai", "dst": "consensus", "label": "护栏/追踪", "anchor": ["r", "l"]},
    {"src": "google", "dst": "consensus", "label": "解耦状态", "anchor": ["r", "l"]},
    {"src": "anthropic", "dst": "divergence", "anchor": ["r", "l"]},
    {"src": "openai", "dst": "divergence", "anchor": ["r", "l"]},
    {"src": "google", "dst": "divergence", "anchor": ["r", "l"]},
    {"src": "consensus", "dst": "oss_fw", "label": "落入开源实现", "anchor": ["r", "l"]},
    {"src": "divergence", "dst": "decision", "label": "按场景取舍", "anchor": ["r", "l"]},
    {"src": "oss_fw", "dst": "decision", "anchor": ["b", "t"]},
]

MODULES = {
    "anthropic": {
        "title": "Anthropic (Claude) 工程路线", "en": "Building Effective Agents + Context Engineering",
        "shape": "Workflow Patterns + Minimal Loop + MCP + Skills",
        "concepts": ["C05", "C09", "C12", "C23"],
        "docs": [
            {"label": "三巨头 Agent 工程路线调研报告", "path": "research/bigtech_agent_architecture_1229/调研报告_Claude_OpenAI_Google_Agent工程路线.md"},
            {"label": "REA 六层逆向拆解", "path": "research/bigtech_agent_architecture_1229/REA_逆向拆解_三巨头Agent体系.md"},
        ],
        "pro": {
            "one": "强调能用确定性 Workflow 就别上自主 Agent；以极简模型循环配合高质量工具设计、上下文压缩、MCP 协议与按需加载的 Skills 解决长程任务。",
            "mech": "核心原语包括：前缀缓存友好排布、Tool Search 渐进披露、Sub-agent 独立上下文隔离（防止主会话污染）、以及面向长程编码任务的 Initializer + Coding Agent 交接架构。",
            "facts": ["极简循环优先于重框架", "MCP 工具标准", "Skills 渐进披露", "长程任务双阶段交接"],
            "quote": "优先把上下文与工具打磨到极致，而不是堆砌复杂编排框架。",
        },
        "teach": {
            "one": "主张能简单绝不复杂：先用清晰流程解决，实在需要自主探索再上极简循环，把精力花在工具和上下文质量上。",
            "mech": "子任务丢给干净上下文的子代理，避免把主对话塞满杂乱日志。",
            "facts": ["克制用框架", "重视上下文干净", "子任务隔离"],
            "quote": "少框架、强工具、净上下文。",
        },
        "graph": {
            "nodes": [
                {"id": "wf", "label": "确定性 Workflow 优先", "en": "Chain / Route / Parallel", "x": 20, "y": 80, "w": 180, "h": 72, "color": "#c2410c"},
                {"id": "loop", "label": "极简自主循环", "en": "Tools + Env Feedback", "x": 245, "y": 80, "w": 170, "h": 72, "color": "#0284c7"},
                {"id": "sub", "label": "子代理上下文隔离", "en": "Clean Sub-context", "x": 460, "y": 80, "w": 175, "h": 72, "color": "#7c3aed"},
            ],
            "edges": [
                {"src": "wf", "dst": "loop", "label": "开放任务升级", "anchor": ["r", "l"]},
                {"src": "loop", "dst": "sub", "label": "隔离噪音", "anchor": ["r", "l"]},
            ],
        },
    },
    "openai": {
        "title": "OpenAI 工程路线", "en": "Responses API + Agents SDK + Codex Harness",
        "shape": "Agents + Handoffs + Parallel/Blocking Guardrails",
        "concepts": ["C11", "C17", "C18"],
        "docs": [
            {"label": "三巨头 Agent 工程路线调研报告", "path": "research/bigtech_agent_architecture_1229/调研报告_Claude_OpenAI_Google_Agent工程路线.md"},
            {"label": "第 6 站讲义 · Multi-Agent 与 Graph", "path": "stations/06_multi_agent_graph/讲义.md"},
        ],
        "pro": {
            "one": "以 Responses API 统一状态与内置工具，在 Agents SDK 中抽象出 Agent、Handoff（角色移交）、Guardrails（乐观并行 / 阻塞护栏）与内置 Tracing。",
            "mech": "针对高频场景提供乐观并行护栏降低延迟（主模型与安全检查并行，违规则中断输出），高风险动作走阻塞前置护栏，并在长会话中做脱敏与压缩。",
            "facts": ["Responses API 托管状态", "Handoff 显式角色移交", "乐观并行 vs 阻塞护栏", "开箱即用 Tracing"],
            "quote": "把护栏、移交与追踪做成 SDK 一等公民。",
        },
        "teach": {
            "one": "把分工移交安全检查和过程追踪直接封装进官方 SDK，普通检查并行跑省时间，高危操作先拦住再放行。",
            "mech": "不同专长的 Agent 之间通过 Handoff 明确交棒，职责边界清楚。",
            "facts": ["官方 SDK 封装完备", "并行护栏兼顾速度与安全"],
            "quote": "开箱即用的移交与护栏套件。",
        },
        "graph": {
            "nodes": [
                {"id": "in_g", "label": "输入护栏 (阻塞/并行)", "en": "Input Guardrail", "x": 20, "y": 80, "w": 175, "h": 72, "color": "#b45309"},
                {"id": "ag", "label": "Agent + Responses", "en": "Built-in Tools + State", "x": 240, "y": 80, "w": 175, "h": 72, "color": "#0284c7"},
                {"id": "ho", "label": "Handoff 角色移交", "en": "Specialist Agent", "x": 460, "y": 80, "w": 170, "h": 72, "color": "#15803d"},
            ],
            "edges": [
                {"src": "in_g", "dst": "ag", "anchor": ["r", "l"]},
                {"src": "ag", "dst": "ho", "anchor": ["r", "l"]},
            ],
        },
    },
    "google": {
        "title": "Google 工程路线", "en": "Gemini Interactions API + ADK 2.0 + A2A",
        "shape": "Workflow Agents + Decoupled Session + A2A Protocol",
        "concepts": ["C10", "C17", "C29"],
        "docs": [
            {"label": "三巨头 Agent 工程路线调研报告", "path": "research/bigtech_agent_architecture_1229/调研报告_Claude_OpenAI_Google_Agent工程路线.md"},
            {"label": "外部生态调研全文", "path": "docs/external_landscape.md"},
        ],
        "pro": {
            "one": "强调显式组合编排（Sequential / Parallel / Loop Agent）+ 状态解耦（Session / Artifact / Memory Service）+ 跨厂商 Agent 互联协议 A2A。",
            "mech": "在 ADK 中将 LLM 推理节点与确定性编排容器严格分层，把会话状态与大文件产物从对话历史中抽离，并用 A2A（Agent-to-Agent）协议与 MCP 互补，分别解决 Agent 互联与工具接入。",
            "facts": ["ADK 显式流程容器", "Session / Artifact / Memory 分离", "A2A 跨厂 Agent 协议", "Interactions API 状态管理"],
            "quote": "MCP 连工具，A2A 连 Agent，状态服务与执行容器解耦。",
        },
        "teach": {
            "one": "把串行/并行/循环流程控制和记忆/文件存储拆得清清楚楚，还推动 A2A 协议让不同公司的 Agent 能互相协作。",
            "mech": "大文件不硬塞进聊天记录，而是放到 Artifact 服务里按引用读取。",
            "facts": ["流程容器清晰", "大产物与对话分离", "推动 A2A 互联标准"],
            "quote": "工具靠 MCP，协作靠 A2A。",
        },
        "graph": {
            "nodes": [
                {"id": "adk", "label": "ADK 编排容器", "en": "Seq / Parallel / Loop", "x": 20, "y": 80, "w": 170, "h": 72, "color": "#15803d"},
                {"id": "svc", "label": "解耦状态服务", "en": "Session / Artifact / Mem", "x": 235, "y": 80, "w": 185, "h": 72, "color": "#7c3aed"},
                {"id": "a2a", "label": "A2A 跨代理协议", "en": "Agent-to-Agent", "x": 465, "y": 80, "w": 165, "h": 72, "color": "#0284c7"},
            ],
            "edges": [
                {"src": "adk", "dst": "svc", "anchor": ["r", "l"]},
                {"src": "adk", "dst": "a2a", "anchor": ["b", "b"]},
            ],
        },
    },
    "consensus": {
        "title": "跨厂 4 大核心共识", "en": "Converged Industry Invariants",
        "shape": "Prefix Cache · Progressive Disclosure · Sandbox · Eval",
        "concepts": ["C05", "C11", "C20", "C23"],
        "docs": [
            {"label": "REA 跨厂 10 条硬不变量", "path": "research/bigtech_agent_architecture_1229/REA_逆向拆解_三巨头Agent体系.md"},
        ],
        "pro": {
            "one": "三家在四件事上完全一致：(1) 前缀缓存优先的上下文排布；(2) 工具与技能的渐进披露；(3) 确定性沙箱与权限护栏；(4) 先定评测集与轨迹留证再迭代。",
            "mech": "无论换哪家模型或 SDK，这四条都是直接影响稳定性、成本与安全性的硬底座，也是本项目五层骨架的核心落点。",
            "facts": ["前缀缓存架构", "工具/技能按需披露", "确定性安全沙箱", "轨迹驱动评测"],
            "quote": "换模型不换底座：这四条共识跨厂商长期有效。",
        },
        "teach": {
            "one": "三家虽然产品形态不同，但都认同：省钱靠缓存、提准靠按需给工具、安全靠沙箱、变稳靠评测。",
            "mech": "学会这四条，用哪家模型都能搭出靠谱系统。",
            "facts": ["跨厂商通用规律", "不绑定单一模型"],
            "quote": "流水的框架，铁打的四条底座。",
        },
    },
    "divergence": {
        "title": "关键架构分歧点", "en": "Design Trade-offs Across Vendors",
        "shape": "Minimal Loop vs Managed State vs Protocol-First",
        "concepts": ["C17", "C27"],
        "docs": [
            {"label": "三巨头 10 维横向对比矩阵", "path": "research/bigtech_agent_architecture_1229/调研报告_Claude_OpenAI_Google_Agent工程路线.md"},
        ],
        "pro": {
            "one": "分歧主要在三处：状态托管在服务端还是客户端自管、多智能体靠单进程 Handoff 还是跨服务 A2A 协议、以及工具编排偏代码模式还是结构化函数调用。",
            "mech": "客户端自管状态可迁移性强但开发量大；服务端托管上手快但存在平台绑定风险。",
            "facts": ["客户端自管 vs 服务端托管", "进程内 Handoff vs 跨网 A2A", "CodeAct vs JSON Tool Call"],
            "quote": "看懂分歧，才知道什么时候该自研、什么时候该托管。",
        },
        "teach": {
            "one": "三家的区别在于：是自己管状态还是交给云端管、是内部小团队交接还是跨系统联网协作。",
            "mech": "没有绝对的对错，取决于你更在意灵活性还是开箱即用。",
            "facts": ["灵活性 vs 省事", "按团队规模选型"],
            "quote": "没有银弹，只有匹配场景的取舍。",
        },
    },
    "oss_fw": {
        "title": "开源框架对账", "en": "smolagents · LangGraph · DeerFlow",
        "shape": "CodeAct vs Explicit StateGraph",
        "concepts": ["C27", "C28"],
        "docs": [
            {"label": "第 8 站讲义 · 框架与微调", "path": "stations/08_frameworks_finetune/讲义.md"},
            {"label": "Agent 框架 TOP10 与 DeerFlow 拆解", "path": "research/agent_frameworks_top10_1224/调研报告_Agent框架TOP10复核与DeerFlow拆解.md"},
        ],
        "pro": {
            "one": "对比 smolagents（CodeAct 极简代码循环）与 LangGraph（显式状态机 + Checkpoint + 人工中断），看清框架替你封装了什么、又让你多付了什么抽象成本。",
            "mech": "本站第 8 站固定版本（smolagents 1.26.1 / LangGraph 1.2.25）重写第 3、4 站最小复现，避免被框架魔术遮蔽底层循环。",
            "facts": ["smolagents 1.26.1", "LangGraph 1.2.25", "显式状态图 vs 代码执行循环"],
            "quote": "先手写 100 行核心循环，再决定要不要引入框架。",
        },
        "teach": {
            "one": "对比几大热门开源框架的底层套路：有的让模型直接写代码调工具，有的把流程画成严格状态图。",
            "mech": "自己手写过一遍最小循环，再看任何框架都能一眼看穿它的本质。",
            "facts": ["看清框架封装了什么", "避免被黑盒绑架"],
            "quote": "懂原理再用框架，才不会被框架带着跑。",
        },
    },
    "decision": {
        "title": "工程选型决策树", "en": "Practical Architecture Selection",
        "shape": "Single Call → Workflow → Minimal Loop → Graph",
        "concepts": ["C03", "C12", "C17", "C27"],
        "docs": [
            {"label": "能力终点与边界外清单", "path": "docs/capabilities.md"},
            {"label": "覆盖差距与选型说明", "path": "docs/coverage-gap.md"},
        ],
        "pro": {
            "one": "按复杂度逐级升级：单次 Prompt 能解就别加检索；固定链路能解就别上自主 Loop；单 Agent 权限清晰就别拆 Multi-Agent；微调只在提示词与上下文验证见顶后才评估。",
            "mech": "每升一级架构复杂度，都要先定义可量化验收指标，确认收益大于延迟、成本与维护复杂度增量。",
            "facts": ["能简单不复杂", "先 Context 后微调", "每升一级须有评测收益"],
            "quote": "最贵的架构不是算力费，而是把简单问题过度设计成多智能体黑盒。",
        },
        "teach": {
            "one": "从最简单的单次调用起步，哪一步卡住了再加对应的一层，别一上来就搭大而全的多智能体。",
            "mech": "每加一层复杂度，都要能说清它到底解决了哪个实测问题。",
            "facts": ["按需逐级加层", "拒绝过度设计"],
            "quote": "按需升级，用实测说话。",
        },
    },
}

FLOW = [
    {"node": "anthropic", "tag": "Route A", "op": "Anthropic 极简循环与上下文工程", "dims": "MCP + Skills",
     "pro": "优先确定性 Workflow，复杂任务用极简循环 + 干净子上下文 + 渐进披露工具。",
     "teach": "能简则简，重点把上下文和工具做干净。"},
    {"node": "openai", "tag": "Route B", "op": "OpenAI Responses 与护栏移交", "dims": "Agents SDK",
     "pro": "通过 Handoff 显式分工，配合乐观并行护栏与内置 Tracing 兼顾速度与安全。",
     "teach": "开箱即用的角色移交与安全护栏套件。"},
    {"node": "google", "tag": "Route C", "op": "Google ADK 与 A2A 互联", "dims": "ADK + A2A",
     "pro": "显式流程容器配合解耦的状态/产物服务，并用 A2A 协议打通跨厂 Agent 协作。",
     "teach": "流程与存储清晰分离，支持跨系统协作。"},
    {"node": "consensus", "tag": "Step 4", "op": "提炼跨厂 4 大硬共识", "dims": "4 Invariants",
     "pro": "三家在前缀缓存、渐进披露、安全沙箱与轨迹评测四点上高度收敛。",
     "teach": "提炼出换哪家模型都通用的四条底座规律。"},
    {"node": "divergence", "tag": "Step 5", "op": "识别架构分歧点", "dims": "Trade-offs",
     "pro": "厘清状态自管 vs 托管、进程内移交 vs 跨网协议等核心取舍。",
     "teach": "看懂每家取舍背后的适用场景。"},
    {"node": "oss_fw", "tag": "Step 6", "op": "对照主流开源框架", "dims": "smolagents / LangGraph",
     "pro": "对比开源实现如何落地上述原语，量化框架收益与抽象代价。",
     "teach": "用底层视角看穿开源框架的本质。"},
    {"node": "decision", "tag": "Step 7", "op": "落回工程选型决策", "dims": "Progressive Upgrade",
     "pro": "按单次调用 → Workflow → Loop → Graph 逐级升级，每步以实测指标为据。",
     "teach": "按需加层，用实测数据决定架构复杂度。"},
]

PAPER = {
    "title": "三巨头 Agent 工程体系横向精读",
    "sections": [
        {"title": "1. 三厂演进的共同主线",
         "pro": "2024 年底到 2026 年底，Anthropic、OpenAI、Google 均从早期提示词技巧 + 简单函数调用演进为完整的上下文工程 + 确定性 Harness + 状态解耦 + 协议化生态（MCP / A2A）。",
         "teach": "三家不约而同从怎么写提示词转向了怎么搭稳固的工程系统。"},
        {"title": "2. 生产级长程任务的三大核心原语",
         "pro": "(1) 前缀缓存与延迟清扫控制长对话成本；(2) 工具与技能的渐进披露控制上下文噪音；(3) 解耦 Session 状态与检查点实现崩溃恢复。",
         "teach": "省钱靠缓存、提准靠按需给工具、稳健靠存档续跑。"},
        {"title": "3. 学习与落地的实用建议",
         "pro": "先用标准库手写第 3、4 站最小工具循环与外循环，再读 smolagents / LangGraph 与三厂官方 SDK，最后按业务边界决定托管或自研。",
         "teach": "先自己手搓一遍最小闭环，再选型，绝不盲从流行名词。"},
    ],
}

ARCH = {"meta": META, "nodes": NODES, "edges": EDGES, "modules": MODULES, "flow": FLOW, "paper": PAPER}
