# -*- coding: utf-8 -*-
# Agent Harness 最小工程体系（对账 research/agent_harness_minimal_1224 与第 3/4/7 站）

META = {
    "name": "Agent Harness 工程体系",
    "en": "8 Surfaces & 4 Hard Invariants",
    "paper": "手搓 Agent Harness 调研包 · 第 3 / 4 / 7 站对账",
    "theme": "核心工程 · 驾驭工程与护栏",
    "summary_pro": "Harness 是包在模型推理之外的确定性工程外壳：围绕上下文、工具契约、沙箱权限、循环控制、状态持久化、错误恢复、轨迹观测与评测门禁 8 个工作面，守住 4 条硬不变量。",
    "summary_teach": "模型负责出主意，Harness 负责把安全笼、工具台、账本、急停按钮和质检门全搭好，让 Agent 跑得稳、停得住、查得清。",
}

NODES = [
    {"id": "ctx_surf", "label": "上下文与前缀缓存面", "en": "Context & LazySweep", "shape": "工作面 1 · 预算 + 缓存",
     "x": 20, "y": 40, "w": 196, "h": 92, "color": "#0369a1", "kind": "enc"},
    {"id": "tool_surf", "label": "工具契约与协议面", "en": "CLI / MCP / SKILL", "shape": "工作面 2 · Schema 校验",
     "x": 280, "y": 40, "w": 196, "h": 92, "color": "#0284c7", "kind": "stage"},
    {"id": "sandbox", "label": "沙箱与最小权限面", "en": "Sandbox & Guardrails", "shape": "工作面 3 · 写前拦截",
     "x": 540, "y": 40, "w": 196, "h": 92, "color": "#b45309", "kind": "mid"},
    {"id": "loop_ctrl", "label": "循环控制与熔断面", "en": "Stop / Budget / Reset", "shape": "工作面 4 · 防死循环",
     "x": 800, "y": 40, "w": 196, "h": 92, "color": "#c2410c", "kind": "stage"},

    {"id": "state_surf", "label": "状态持久化与恢复面", "en": "Session / Checkpoint", "shape": "工作面 5–6 · 崩溃续跑",
     "x": 150, "y": 210, "w": 206, "h": 92, "color": "#7c3aed", "kind": "mid"},
    {"id": "obs_surf", "label": "可观测轨迹与审计面", "en": "Trace / Event Ledger", "shape": "工作面 7 · 全链路留证",
     "x": 440, "y": 210, "w": 206, "h": 92, "color": "#475569", "kind": "io"},
    {"id": "gate_surf", "label": "确定性评测与门禁面", "en": "Deterministic Eval Gate", "shape": "工作面 8 · 规则主判",
     "x": 730, "y": 210, "w": 206, "h": 92, "color": "#15803d", "kind": "dec"},
]

EDGES = [
    {"src": "ctx_surf", "dst": "tool_surf", "label": "装配后请求", "anchor": ["r", "l"]},
    {"src": "tool_surf", "dst": "sandbox", "label": "参数校验通过", "anchor": ["r", "l"]},
    {"src": "sandbox", "dst": "loop_ctrl", "label": "受控执行结果", "anchor": ["r", "l"]},
    {"src": "loop_ctrl", "dst": "state_surf", "label": "检查点落盘", "anchor": ["b", "t"]},
    {"src": "state_surf", "dst": "ctx_surf", "label": "上下文重置恢复", "anchor": ["l", "b"]},
    {"src": "sandbox", "dst": "obs_surf", "label": "工具审计日志", "anchor": ["b", "t"]},
    {"src": "loop_ctrl", "dst": "gate_surf", "label": "候选产物", "anchor": ["b", "t"]},
    {"src": "obs_surf", "dst": "gate_surf", "label": "轨迹证据", "anchor": ["r", "l"]},
]

MODULES = {
    "ctx_surf": {
        "title": "上下文与前缀缓存面", "en": "Context Budget & Prefix Cache Surface",
        "shape": "System Anchor + History + Tool Outputs",
        "concepts": ["C05", "C23", "C24"],
        "docs": [
            {"label": "第 2 站讲义 · Context 与 RAG", "path": "stations/02_context_rag/讲义.md"},
            {"label": "手搓 Agent Harness 调研报告", "path": "research/agent_harness_minimal_1224/调研报告_从0到1手搓AgentHarness.md"},
        ],
        "pro": {
            "one": "在固定窗口与前缀缓存计费下管理上下文装配：优先保系统锚点与高证据片段，用 LazySweep 延迟清扫权衡死 token 租金与前缀重算成本。",
            "mech": "避免每轮随意改动前置 System Prompt 导致 KV Cache 击穿；当旧工具输出膨胀时，按盈亏平衡点批量替换为短桩（stub），并显式记录裁剪清单，绝不静默丢弃关键约束。",
            "facts": ["前缀稳定保缓存命中", "LazySweep 延迟清扫", "裁剪明细显式可查"],
            "quote": "前缀一抖动，缓存全失效；上下文治理既是质量问题也是成本问题。",
        },
        "teach": {
            "one": "把最常用的规则固定在开头不乱动（省钱提速），过期的大段工具输出攒到划算的时候再一起清理。",
            "mech": "大模型对开头相同的内容有缓存折扣。把固定守则放最前、动态资料放后面，既不容易忘事，账单也便宜一大截。",
            "facts": ["开头固定享缓存", "过期日志按需清理"],
            "quote": "稳住开头，定期扫桌。",
        },
    },
    "tool_surf": {
        "title": "工具契约与协议面", "en": "Tool Schema & CLI / MCP / SKILL Layers",
        "shape": "JSON Schema + Progressive Disclosure",
        "concepts": ["C08", "C09", "C10", "C29"],
        "docs": [
            {"label": "第 3 站讲义 · 工具与接口", "path": "stations/03_tools_interfaces/讲义.md"},
            {"label": "第 3 站失败样本", "path": "stations/03_tools_interfaces/failure.md"},
        ],
        "pro": {
            "one": "明确 CLI（本地确定性脚本）、MCP（跨进程标准协议）与 SKILL（按需加载的流程知识）三层分工，所有工具调用强制经过强 Schema 校验与错误分类。",
            "mech": "工具数量过多会污染注意力并抬高 token 开销，需采用按需发现/渐进披露（Progressive Disclosure）；错误返回必须结构化区分可重试（网络/限流）与不可重试（参数越界/缺权限）。",
            "facts": ["CLI / MCP / SKILL 分层", "强 Schema 前置校验", "工具定义渐进披露", "错误分类回传模型"],
            "quote": "给模型 100 个模糊工具，不如给 8 个契约清晰、报错说人话的工具。",
        },
        "teach": {
            "one": "把工具说明书写清楚，调用前先检查参数对不对，工具太多时按需掏出来，别一次性全堆在桌上。",
            "mech": "本地脚本走 CLI，跨服务接 MCP，复杂操作流程打包成 SKILL，按任务需要加载，模型就不会挑花眼。",
            "facts": ["三层分工清晰", "报错要给出怎么修"],
            "quote": "工具少而精，契约硬且明。",
        },
        "graph": {
            "nodes": [
                {"id": "disc", "label": "按需工具发现", "en": "Progressive Disclosure", "x": 20, "y": 90, "w": 165, "h": 72, "color": "#0369a1"},
                {"id": "val", "label": "JSON Schema 校验", "en": "Type & Bounds Check", "x": 235, "y": 90, "w": 175, "h": 72, "color": "#d97706"},
                {"id": "idemp", "label": "幂等键与超时重试", "en": "Idempotency + Timeout", "x": 460, "y": 90, "w": 180, "h": 72, "color": "#15803d"},
                {"id": "err", "label": "结构化错误回传", "en": "Retryable vs Fatal", "x": 690, "y": 90, "w": 165, "h": 72, "color": "#9f1239"},
            ],
            "edges": [
                {"src": "disc", "dst": "val", "anchor": ["r", "l"]},
                {"src": "val", "dst": "idemp", "anchor": ["r", "l"]},
                {"src": "idemp", "dst": "err", "anchor": ["r", "l"]},
            ],
        },
    },
    "sandbox": {
        "title": "沙箱与最小权限面", "en": "Sandbox Isolation & Write Hooks",
        "shape": "Read-only Default · Explicit Write Gate",
        "concepts": ["C11", "C31"],
        "docs": [
            {"label": "第 3 站锚点 · 钩子与权限", "path": "stations/03_tools_interfaces/anchor.md"},
            {"label": "Agent 轨道 · 失败与回退契约", "path": "agent/protocols/error-handling.md"},
        ],
        "pro": {
            "one": "把读操作与写/外发/破坏性操作彻底隔离：高风险动作触发前置 Hook 审批或隔离沙箱执行，绝不靠提示词口头约束安全边界。",
            "mech": "安全边界属于 Harness 硬不变量：即便模型遭遇提示词注入（Prompt Injection），确定性权限层依然拦截越权路径、凭证读取与未授权外联。",
            "facts": ["读写权限分离", "前置 Hook 拦截写操作", "防提示词注入越权"],
            "quote": "权限边界必须写在代码里，不能写在 Prompt 里祈祷模型听话。",
        },
        "teach": {
            "one": "看文件随便看，改文件、删数据、发请求必须经过安全门禁，哪怕模型被恶意文本忽悠也越不过雷池。",
            "mech": "就像给实习生先开只读账号，涉及删库或转账的按钮必须走审批。",
            "facts": ["默认只读", "危险动作硬拦截"],
            "quote": "安全靠硬锁，不靠口头叮嘱。",
        },
    },
    "loop_ctrl": {
        "title": "循环控制与熔断面", "en": "Loop Control, Budget & Context Reset",
        "shape": "max_steps · max_cost · stagnation_detect",
        "concepts": ["C12", "C13", "C14"],
        "docs": [
            {"label": "第 4 站讲义 · Agent Loop 与 Harness", "path": "stations/04_loop_harness/讲义.md"},
            {"label": "第 4 站失败样本 · 错误级联", "path": "stations/04_loop_harness/failure.md"},
        ],
        "pro": {
            "one": "强制设定步数上限、token/费用预算、重复失败检测与上下文重置点，防止 Agent 陷入自我循环或错误级联。",
            "mech": "外循环（Loop Engineering）将长任务拆成需求→执行→验证→压缩/重置短周期；当连续 N 次工具报错相同或无进展时，触发硬熔断并交还人类决策。",
            "facts": ["步数与预算硬上限", "同错停滞检测", "长任务阶段性上下文重置"],
            "quote": "会自己停下来求助的 Agent，才敢放进生产环境。",
        },
        "teach": {
            "one": "给循环装上计步器、预算表和急停开关：连撞三次南墙就立刻停下汇报，绝不死磕烧钱。",
            "mech": "长任务越滚越乱时，把阶段成果存盘、清空杂乱对话重新开一轮，比硬撑着继续聊稳得多。",
            "facts": ["设上限防烧钱", "卡壳自动急停", "定期清场重启"],
            "quote": "停得住，才能跑得久。",
        },
        "graph": {
            "nodes": [
                {"id": "step", "label": "执行一轮 Think→Act", "en": "Single Turn", "x": 20, "y": 90, "w": 170, "h": 72, "color": "#0284c7"},
                {"id": "chk", "label": "预算 / 停滞 / 步数检查", "en": "Hard Circuit Breaker", "x": 240, "y": 90, "w": 190, "h": 72, "color": "#c2410c"},
                {"id": "rst", "label": "产物落盘 + 上下文重置", "en": "Compact / Reset", "x": 480, "y": 36, "w": 190, "h": 68, "color": "#7c3aed"},
                {"id": "esc", "label": "熔断并交还人工", "en": "Escalate to Human", "x": 480, "y": 146, "w": 190, "h": 68, "color": "#9f1239"},
            ],
            "edges": [
                {"src": "step", "dst": "chk", "anchor": ["r", "l"]},
                {"src": "chk", "dst": "rst", "label": "超窗口/阶段完成", "anchor": ["r", "l"]},
                {"src": "chk", "dst": "esc", "label": "超预算/连续失败", "anchor": ["r", "l"]},
            ],
        },
    },
    "state_surf": {
        "title": "状态持久化与崩溃恢复面", "en": "Decoupled Session & Checkpoint Recovery",
        "shape": "Append-only Log · Resumable State",
        "concepts": ["C15", "C16"],
        "docs": [
            {"label": "第 5 站讲义 · Memory 与跨会话状态", "path": "stations/05_memory_state/讲义.md"},
            {"label": "三巨头核心原语复现（崩溃恢复）", "path": "research/bigtech_agent_architecture_1229/README.md"},
        ],
        "pro": {
            "one": "将 Session 状态与执行进程解耦：每步关键状态落盘为可重放检查点，进程中断或重启后可从最近安全点无损续跑。",
            "mech": "区分临时工作记忆（Task State）与长期知识（MEMORY/AGENTS）；禁止把未完成的半截工具副作用当成已完成状态写回。",
            "facts": ["进程与状态解耦", "断点续跑不丢进度", "副作用幂等对账"],
            "quote": "把状态存在磁盘检查点里，而不是赌一个长连接永远不断。",
        },
        "teach": {
            "one": "像打游戏每过一关自动存档：中途断网或崩溃，下次接着上次存档点继续，不用从头重来。",
            "mech": "把当前做到哪一步、改了哪些文件清清楚楚记在外部状态文件里。",
            "facts": ["每步自动存档", "崩了也能接上"],
            "quote": "存档在手，崩溃不慌。",
        },
    },
    "obs_surf": {
        "title": "可观测轨迹与审计面", "en": "Trace, Metrics & Evidence Ledger",
        "shape": "Prompt + Tool IO + Latency + Cost",
        "concepts": ["C19", "C20", "C21"],
        "docs": [
            {"label": "第 7 站讲义 · 评测与证据", "path": "stations/07_eval_evidence/讲义.md"},
            {"label": "第 7 站锚点 · 系统探针与台账", "path": "stations/07_eval_evidence/anchor.md"},
        ],
        "pro": {
            "one": "完整记录每轮输入摘要、工具调用参数与返回值、耗时、token 成本与失败分类，支撑根因分析（RCA）与事后审计。",
            "mech": "在落盘轨迹前做凭证脱敏，避免把 API Key 或隐私内容写进日志；所有评测结论必须可回溯到具体 Trace ID。",
            "facts": ["全链路 Trace 记录", "日志入盘前自动脱敏", "支撑 RCA 根因定位"],
            "quote": "看不见执行轨迹的 Agent，出了错只能靠猜。",
        },
        "teach": {
            "one": "给 Agent 装上黑匣子：每一步调了什么工具、花了多少钱、哪里报了错全部记清，出问题一查就准。",
            "mech": "同时注意把密码、密钥打码，不留安全隐患。",
            "facts": ["黑匣子全记录", "敏感信息打码"],
            "quote": "有黑匣子，排错不用猜。",
        },
    },
    "gate_surf": {
        "title": "确定性评测与门禁面", "en": "Rule-First Verification Gate",
        "shape": "Tests + Lint + Schema + Rubric",
        "concepts": ["C20", "C21", "C22"],
        "docs": [
            {"label": "第 7 站讲义 · 四层评测与门禁", "path": "stations/07_eval_evidence/讲义.md"},
            {"label": "综合实战 Rubric（5 条硬门禁）", "path": "eval/rubric_capstone.md"},
        ],
        "pro": {
            "one": "把单测、静态检查、Schema 断言作为第一道硬门禁，LLM-as-a-Judge 仅作辅助，人工复核兜底；未实跑的改动绝不允许标为通过。",
            "mech": "用确定性验证反馈驱动下一轮修复，形成生成 → 确定性验证 → 精准报错 → 修复的闭环。",
            "facts": ["规则主判、LLM 辅助、人工兜底", "未运行绝不标已验证", "硬门禁驱动自修复"],
            "quote": "能用单测和脚本验证的，绝不交给另一个大模型靠感觉打分。",
        },
        "teach": {
            "one": "交卷前先过自动阅卷机（单测、格式校验），过不了直接打回修改，真跑通了才算完成。",
            "mech": "机器规则判硬指标，大模型辅助看文字质量，关键地方人来把关。",
            "facts": ["先过机器硬检查", "真跑通才放行"],
            "quote": "实跑过关，才算完成。",
        },
    },
}

FLOW = [
    {"node": "ctx_surf", "tag": "Surface 1", "op": "稳定前缀与上下文装配", "dims": "KV Cache + Budget",
     "pro": "固定系统前缀保缓存命中，按优先级装入任务锚点与检索证据。",
     "teach": "把守则固定在开头省钱提速，挑最相关资料装进窗口。"},
    {"node": "tool_surf", "tag": "Surface 2", "op": "工具发现与 Schema 校验", "dims": "CLI / MCP / SKILL",
     "pro": "按需暴露工具定义，调用前执行强 Schema 校验与参数边界检查。",
     "teach": "先检查参数对不对，再决定放不放行执行。"},
    {"node": "sandbox", "tag": "Surface 3", "op": "沙箱隔离与写前门禁", "dims": "Least Privilege",
     "pro": "只读默认放行，写操作或外联在沙箱与前置 Hook 约束下执行。",
     "teach": "危险动作进安全笼，防误操作也防注入越权。"},
    {"node": "loop_ctrl", "tag": "Surface 4", "op": "预算与停滞熔断检查", "dims": "max_steps / cost",
     "pro": "检查步数、费用与同错停滞；长任务阶段性压缩重置上下文。",
     "teach": "看计步器和预算表，卡壳立刻叫停，太长就存档清场。"},
    {"node": "state_surf", "tag": "Surface 5–6", "op": "检查点持久化", "dims": "Resumable Session",
     "pro": "将进度与产物落盘到解耦的 Session 状态，支持崩溃无损续跑。",
     "teach": "自动存档，中途断掉也能接着干。"},
    {"node": "obs_surf", "tag": "Surface 7", "op": "脱敏轨迹入账", "dims": "Trace Ledger",
     "pro": "记录脱敏后的完整调用轨迹与耗时成本，支撑事后 RCA 排查。",
     "teach": "黑匣子记清每一步，排错有据可查。"},
    {"node": "gate_surf", "tag": "Surface 8", "op": "确定性门禁验收", "dims": "Rule-First Gate",
     "pro": "跑单测与硬门禁检查，全过才放行交付，否则带精准报错回流修复。",
     "teach": "自动阅卷机全部通过才放行，不通过就带着错因返工。"},
]

PAPER = {
    "title": "Agent Harness 8 工作面与 4 条硬不变量",
    "sections": [
        {"title": "1. 为什么中心词从 Prompt 转向 Harness？",
         "pro": "2025–2026 年各大厂工程实践高度收敛：模型底座能力拉开后，决定真实任务成功率的瓶颈不在单句提示词，而在模型外围的上下文管理、工具沙箱、熔断控制与验证闭环——即 Harness（驾驭工程）。",
         "teach": "好引擎还要配好底盘、刹车和仪表盘，Harness 就是让大模型安全上路的整套底盘系统。"},
        {"title": "2. 四条硬不变量",
         "pro": "(1) 确定性执行与模型推理分离；(2) 所有权限边界落在代码而非 Prompt；(3) 任何循环必须带步数/费用/停滞硬熔断；(4) 未实跑验证的改动绝不宣称完成。",
         "teach": "四条底线：代码管护栏、权限硬锁定、循环有急停、跑过才算数。"},
        {"title": "3. 与本站第 3 / 4 / 7 站的对账",
         "pro": "第 3 站落工具契约与 MCP/CLI/SKILL；第 4 站落循环控制、重置与错误级联；第 7 站落四层评测、轨迹台账与硬门禁。",
         "teach": "这套工作面正好把本站 3、4、7 三站的核心工程串成一条完整流水线。"},
    ],
}

ARCH = {"meta": META, "nodes": NODES, "edges": EDGES, "modules": MODULES, "flow": FLOW, "paper": PAPER}
