# -*- coding: utf-8 -*-
# LLM Agent 五层架构与执行流工作站（对应本站 00-09 站核心骨架）

META = {
    "name": "LLM Agent 五层架构",
    "en": "Prompt → Context → Harness → Loop → Graph",
    "paper": "LLM Agent Big Study · 第 0–9 站核心骨架",
    "theme": "核心主站 · 五层嵌套执行流",
    "summary_pro": "可靠 Agent 不是单次 Prompt 技巧，而是 Prompt 契约、Context 预算装配、Harness 工具沙箱、Loop 外循环与 Graph 三权治理的逐层嵌套系统。",
    "summary_teach": "把大模型从『聊一句答一句』变成『能查资料、能用工具、会自查纠错、还有裁判把关』的完整工程流水线。",
}

NODES = [
    {"id": "input", "label": "任务与 Prompt 契约", "en": "Prompt Contract", "shape": "第 0–1 站",
     "x": 20, "y": 140, "w": 176, "h": 92, "color": "#334155", "kind": "io"},
    {"id": "context", "label": "Context 装配与检索", "en": "Budget + Hybrid RAG", "shape": "第 2 站",
     "x": 276, "y": 130, "w": 192, "h": 110, "color": "#0369a1", "kind": "enc"},
    {"id": "loop", "label": "Agent Loop 与工具", "en": "ReAct + Tool Harness", "shape": "第 3–4 站",
     "x": 550, "y": 120, "w": 208, "h": 130, "color": "#0284c7", "kind": "stage", "badge": "核心循环"},
    {"id": "memory", "label": "跨会话记忆与状态", "en": "AGENTS / MEMORY / USER", "shape": "第 5 站",
     "x": 550, "y": 310, "w": 208, "h": 92, "color": "#7c3aed", "kind": "mid"},
    {"id": "graph", "label": "Multi-Agent 与治理", "en": "Graph · 三权分开", "shape": "第 6 站",
     "x": 844, "y": 130, "w": 196, "h": 110, "color": "#c2410c", "kind": "dec"},
    {"id": "eval", "label": "四层评测与证据台账", "en": "Turn / Session / Trace / Outcome", "shape": "第 7 站",
     "x": 844, "y": 310, "w": 196, "h": 92, "color": "#15803d", "kind": "dec"},
    {"id": "output", "label": "可验证交付物", "en": "Verified Output", "shape": "第 9 站",
     "x": 1122, "y": 140, "w": 156, "h": 92, "color": "#9f1239", "kind": "io"},
]

EDGES = [
    {"src": "input", "dst": "context", "label": "契约约束", "anchor": ["r", "l"]},
    {"src": "context", "dst": "loop", "label": "上下文", "anchor": ["r", "l"]},
    {"src": "loop", "dst": "memory", "label": "候选沉淀", "anchor": ["b", "t"]},
    {"src": "memory", "dst": "context", "label": "人工升格回流", "anchor": ["l", "b"]},
    {"src": "loop", "dst": "graph", "label": "产物轨迹", "anchor": ["r", "l"]},
    {"src": "graph", "dst": "eval", "label": "独立复核", "anchor": ["b", "t"]},
    {"src": "eval", "dst": "loop", "label": "失败回退 / 重试", "anchor": ["l", "b"]},
    {"src": "graph", "dst": "output", "label": "门禁放行", "anchor": ["r", "l"]},
]

MODULES = {
    "input": {
        "title": "任务与 Prompt 契约", "en": "Prompt Contract & Boundaries",
        "shape": "Natural Language → Structured Contract",
        "concepts": ["C01", "C02", "C03", "C04"],
        "docs": [
            {"label": "第 0 站讲义 · 基线与地图", "path": "stations/00_baseline/讲义.md"},
            {"label": "第 1 站讲义 · Prompt 契约", "path": "stations/01_prompt/讲义.md"},
        ],
        "pro": {
            "one": "把任务目标、输入边界、输出 Schema 与拒答条件写成可测试契约，并明确 Prompt 不保证确定性。",
            "mech": "将一次 LLM 调用拆解为 messages、system 指令、采样参数、token 预算与成本。通过版本化 Prompt + 同一套测试集做前后 A/B 对照，用结构化校验器拦截格式错误，同时区分JSON 解析成功与语义正确。",
            "facts": ["第 0–1 站", "10 维静态契约检查", "格式校验 ≠ 语义正确", "同题前后对照"],
            "quote": "Prompt 是接口契约，不是咒语；改一句必须用同一套题复测。",
        },
        "teach": {
            "one": "开工前先写清楚要干什么、不能干什么、交卷长什么样，别指望模型靠猜。",
            "mech": "很多人把提示词当玄学反复微调。工程做法是把它写成一份清晰的任务说明书：写明输入范围、固定输出格式、遇到不知道时如何拒答，然后拿固定测试题对比改动前后是否真的变好。",
            "facts": ["明确目标与边界", "规定交卷格式", "允许说不知道"],
            "quote": "把模糊愿望写成可验收的任务单。",
        },
    },
    "context": {
        "title": "Context 装配与混合检索", "en": "Context Budget & Hybrid Retrieval",
        "shape": "Raw Docs + History → Budgeted Messages",
        "concepts": ["C05", "C06", "C07", "C23"],
        "docs": [
            {"label": "第 2 站讲义 · Context 与 RAG", "path": "stations/02_context_rag/讲义.md"},
            {"label": "概念速通 02 · Context 不是 Prompt", "path": "human/01-concepts/02-context-engineering.md"},
        ],
        "pro": {
            "one": "在有限上下文窗口内按优先级装配锚点、近期对话与外部证据，并显式处理来源冲突与失效上下文清扫。",
            "mech": "结合 BM25 词面召回与稠密向量语义召回做融合排序（RRF/重排），按来源可信度分层；当工具输出大量失效时，结合前缀缓存价差用延迟清扫（LazySweep）权衡死 token 租金与重算成本。",
            "facts": ["第 2 站核心", "BM25 + 向量融合", "来源冲突显式化", "前缀缓存与延迟清扫"],
            "quote": "知识库真正的成本在整理与冲突治理，不在向量检索本身。",
        },
        "teach": {
            "one": "给模型上考场前准备最精炼的开卷资料，既不能塞爆桌子，也不能把相互打架的资料混在一起。",
            "mech": "大模型窗口越大越容易注意力分散、费用也越高。Context 层负责挑出最关键的规则和检索片段，遇到两份资料说法矛盾时主动标出，并及时清理过期的工具日志。",
            "facts": ["控制信息噪音", "关键词 + 语义双检", "过期内容定期清理"],
            "quote": "模型知道什么，决定了它能做对的上限。",
        },
        "graph": {
            "nodes": [
                {"id": "q", "label": "当前查询", "en": "Query", "x": 20, "y": 110, "w": 110, "h": 72, "color": "#334155"},
                {"id": "bm25", "label": "BM25 词面召回", "en": "Lexical", "x": 170, "y": 40, "w": 160, "h": 72, "color": "#0369a1"},
                {"id": "vec", "label": "向量语义召回", "en": "Dense", "x": 170, "y": 180, "w": 160, "h": 72, "color": "#0284c7"},
                {"id": "fuse", "label": "融合排序 + 冲突标注", "en": "RRF + Conflict", "x": 370, "y": 110, "w": 180, "h": 78, "color": "#7c3aed"},
                {"id": "pack", "label": "预算裁切与装配", "en": "Token Budget", "x": 590, "y": 110, "w": 150, "h": 78, "color": "#15803d"},
            ],
            "edges": [
                {"src": "q", "dst": "bm25", "anchor": ["r", "l"]},
                {"src": "q", "dst": "vec", "anchor": ["r", "l"]},
                {"src": "bm25", "dst": "fuse", "anchor": ["r", "l"]},
                {"src": "vec", "dst": "fuse", "anchor": ["r", "l"]},
                {"src": "fuse", "dst": "pack", "anchor": ["r", "l"]},
            ],
        },
    },
    "loop": {
        "title": "Agent Loop 与 Tool Harness", "en": "Execution Loop + Deterministic Harness",
        "shape": "Plan → Act → Observe → Verify (≤ max_steps)",
        "concepts": ["C08", "C09", "C12", "C13"],
        "docs": [
            {"label": "第 3 站讲义 · 工具与接口", "path": "stations/03_tools_interfaces/讲义.md"},
            {"label": "第 4 站讲义 · Agent Loop 与 Harness", "path": "stations/04_loop_harness/讲义.md"},
        ],
        "pro": {
            "one": "把模型推理与确定性执行彻底分离：工具 Schema 校验、超时重试、幂等保护、预算熔断与上下文重置由 Harness 强约束。",
            "mech": "内循环执行 Think → Tool Call → Observe，外循环（Loop Engineering）管理需求—执行—验证—迭代。CLI / MCP / SKILL 三层各司其职；所有写操作受权限边界与停止条件约束，防止死循环与错误级联。",
            "facts": ["第 3–4 站核心", "CLI / MCP / SKILL 三层", "超时 / 重试 / 幂等", "步数与费用硬熔断"],
            "quote": "没有可靠的 Harness，Loop 只会把小错放大成灾难。",
        },
        "teach": {
            "one": "给模型配上手脚（工具）和安全护栏（Harness），让它边做边查结果，到点自动停下。",
            "mech": "普通对话只说不做；Agent Loop 会先想一步、调一次工具、看真实返回结果再决定下一步。Harness 就像工厂的安全笼：参数不对先拦住、工具卡死会超时、花钱或步数超标立刻叫停。",
            "facts": ["边做边看反馈", "参数先校验再执行", "设好止损与步数上限"],
            "quote": "让确定性代码干苦活，让大模型专心做判断。",
        },
        "graph": {
            "nodes": [
                {"id": "plan", "label": "推理与工具选择", "en": "LLM Think", "x": 20, "y": 110, "w": 150, "h": 76, "color": "#0284c7"},
                {"id": "schema", "label": "Schema 与权限校验", "en": "Harness Guard", "x": 210, "y": 110, "w": 165, "h": 76, "color": "#d97706"},
                {"id": "exec", "label": "沙箱执行 + 幂等重试", "en": "Tool / MCP / CLI", "x": 415, "y": 110, "w": 175, "h": 76, "color": "#15803d"},
                {"id": "obs", "label": "结果裁剪 + 熔断检查", "en": "Budget & Stop", "x": 630, "y": 110, "w": 170, "h": 76, "color": "#7c3aed"},
            ],
            "edges": [
                {"src": "plan", "dst": "schema", "anchor": ["r", "l"]},
                {"src": "schema", "dst": "exec", "anchor": ["r", "l"]},
                {"src": "exec", "dst": "obs", "anchor": ["r", "l"]},
                {"src": "obs", "dst": "plan", "label": "继续下一轮", "anchor": ["b", "b"]},
            ],
        },
    },
    "memory": {
        "title": "跨会话记忆与状态", "en": "Memory Admission & Human Promotion",
        "shape": "Session Trace → MEMORY → (Human) → AGENTS",
        "concepts": ["C15", "C16"],
        "docs": [
            {"label": "第 5 站讲义 · Memory 与跨会话状态", "path": "stations/05_memory_state/讲义.md"},
            {"label": "概念速通 04 · Memory 与 State", "path": "human/01-concepts/04-memory-and-state.md"},
        ],
        "pro": {
            "one": "用 AGENTS（硬规则）/ MEMORY（经验候选）/ USER（偏好）三文件分层管理状态；MEMORY 升格为 AGENTS 必须由人工审核。",
            "mech": "会话结束后临时状态即销毁。记忆系统必须显式设计准入阈值、检索策略、遗忘衰减与冲突消解；严禁模型自动将未经验证的经验写入系统规则，避免错误记忆自我强化。",
            "facts": ["第 5 站核心", "三文件职责分层", "禁止模型自动升格规则", "支持遗忘与冲突消解"],
            "quote": "一次会话结束 Loop 就死了；记忆治理决定它明天是变聪明还是变固执。",
        },
        "teach": {
            "one": "把工作守则日常备忘和个人习惯分开记，备忘变守则必须由人拍板。",
            "mech": "如果让 AI 自己把每次猜出来的经验直接写进永久守则，一旦猜错就会次次踩同一个坑。分层记忆让临时笔记先放候选区，人确认没问题后再升格为长期规则。",
            "facts": ["规则与备忘分开", "人工拍板升格", "过时记忆要淘汰"],
            "quote": "好记性不如会筛选、敢忘掉。",
        },
    },
    "graph": {
        "title": "Multi-Agent 与三权治理", "en": "Role Graph & Separation of Powers",
        "shape": "Generator ≠ Verifier ≠ Judge",
        "concepts": ["C17", "C18"],
        "docs": [
            {"label": "第 6 站讲义 · Multi-Agent 与 Graph", "path": "stations/06_multi_agent_graph/讲义.md"},
            {"label": "第 6 站失败样本 · 自评自嗨", "path": "stations/06_multi_agent_graph/failure.md"},
        ],
        "pro": {
            "one": "按角色拆分权限与职责，严格分离生成权、评测权与判定权，用确定性规则裁决冲突，防止自评自嗨。",
            "mech": "多智能体的价值不是人多热闹，而是让错误可归因、权限可最小化分配。通过结构化 Handoff 传递最小上下文，独立复核官按冻结 Rubric 抽检，避免 Loop 演化为讨好评测集。",
            "facts": ["第 6 站核心", "生成 / 评测 / 判定三权分开", "最小权限与可归因", "确定性冲突裁决"],
            "quote": "没有 Graph 治理，Loop 最终只会学会讨好自己的打分器。",
        },
        "teach": {
            "one": "写代码的人不能自己给自己批卷子，把干活、质检、放行拆成不同角色。",
            "mech": "单 Agent 自查很容易顺着自己的思路越偏越远。拆出独立复核角色、各自只给必要权限，交接时只传结构化清单，既能查清谁出的错，也能防止报喜不报忧。",
            "facts": ["干活与质检分开", "交接清单化", "错误可追责"],
            "quote": "三权分开，专治自评自嗨。",
        },
        "graph": {
            "nodes": [
                {"id": "gen", "label": "执行者 (Generator)", "en": "Write / Execute", "x": 24, "y": 110, "w": 165, "h": 78, "color": "#0284c7"},
                {"id": "ver", "label": "复核官 (Verifier)", "en": "Read-only Audit", "x": 240, "y": 44, "w": 165, "h": 78, "color": "#c2410c"},
                {"id": "judge", "label": "判定门禁 (Judge)", "en": "Frozen Rubric", "x": 240, "y": 176, "w": 165, "h": 78, "color": "#15803d"},
                {"id": "gate", "label": "放行或打回", "en": "Deterministic Gate", "x": 460, "y": 110, "w": 150, "h": 78, "color": "#9f1239"},
            ],
            "edges": [
                {"src": "gen", "dst": "ver", "label": "Handoff 产物", "anchor": ["r", "l"]},
                {"src": "gen", "dst": "judge", "label": "运行日志", "anchor": ["r", "l"]},
                {"src": "ver", "dst": "gate", "anchor": ["r", "l"]},
                {"src": "judge", "dst": "gate", "anchor": ["r", "l"]},
            ],
        },
    },
    "eval": {
        "title": "四层评测与证据台账", "en": "4-Layer Eval & Evidence Ledger",
        "shape": "pass@N vs pass^N · Frozen Rubric",
        "concepts": ["C19", "C20", "C21", "C22"],
        "docs": [
            {"label": "第 7 站讲义 · 评测与证据", "path": "stations/07_eval_evidence/讲义.md"},
            {"label": "盲评 Rubric", "path": "eval/rubric_blind.md"},
        ],
        "pro": {
            "one": "贯穿第 0–6 站：覆盖 Turn / Session / Trace / Outcome 四层；规则主判、LLM 辅助、人工兜底，所有结论落盘证据台账。",
            "mech": "严格区分 pass@N（至少一次成功）与 pass^N（连续 N 次稳定成功）。先冻结判据与盲评 Rubric 再写实现；未运行的脚本绝不标为已验证。",
            "facts": ["第 7 站贯穿", "Turn/Session/Trace/Outcome", "pass@N vs pass^N", "规则主判 + 人工兜底"],
            "quote": "没有运行证据的『已完成』，在工程上等于未验证。",
        },
        "teach": {
            "one": "先定好评分标准再开工，不仅看蒙对一次，更看连跑十次稳不稳。",
            "mech": "可靠系统不能靠感觉说效果不错。先用脚本做硬性校验，再用固定评分表复核，每次实跑结果都记进台账，出错时能回溯到具体哪一步。",
            "facts": ["先定标准再开发", "看稳定性不只看运气", "保留实跑证据"],
            "quote": "跑过、留证、可复现，才算过关。",
        },
    },
    "output": {
        "title": "可验证交付物", "en": "Verified Artifact & Trace",
        "shape": "Result + Evidence + Pass/Fail",
        "concepts": ["C21", "C22"],
        "docs": [
            {"label": "第 9 站讲义 · 综合实战", "path": "stations/09_capstone/讲义.md"},
            {"label": "综合实战 Rubric", "path": "eval/rubric_capstone.md"},
        ],
        "pro": {
            "one": "最终输出不仅是自然语言回答，而是附带验证状态、执行轨迹与可复现证据的工程产物。",
            "mech": "对应第 9 站综合实战的 5 条硬门禁与 6 维 Rubric：只有全部硬门禁通过且总分达标，系统才放行交付。",
            "facts": ["第 9 站集成", "附带证据与轨迹", "硬门禁全过才放行"],
            "quote": "靠谱的 Agent 交付的是『可验证的结果』，而不只是流畅的文字。",
        },
        "teach": {
            "one": "交出来的不是一段漂亮话，而是经得起复查的结果和验收单。",
            "mech": "就像工程验收一样，结果旁边附着测试记录和关键步骤说明，人一眼就能确认它真的跑通了。",
            "facts": ["结果 + 验收单", "人可快速复核"],
            "quote": "有图有真相，有测才放行。",
        },
    },
}

FLOW = [
    {"node": "input", "tag": "Step 1 · Prompt", "op": "确立契约", "dims": "第 0–1 站",
     "pro": "将用户任务封装为带 Schema 与拒答边界的 Prompt 契约，杜绝隐式假设。",
     "teach": "先把任务目标和交卷格式写清楚，避免模型自由发挥跑偏。"},
    {"node": "context", "tag": "Step 2 · Context", "op": "混合检索与预算装配", "dims": "第 2 站",
     "pro": "通过 BM25 + 向量混合检索召回证据，标注来源冲突并在 token 预算内完成装配。",
     "teach": "挑出最相关的资料装进窗口，把相互矛盾的信息提前标出来。"},
    {"node": "loop", "tag": "Step 3 · Loop + Harness", "op": "工具执行与护栏校验", "dims": "第 3–4 站",
     "pro": "模型规划调用工具，Harness 执行 Schema 校验、沙箱运行、重试与预算熔断。",
     "teach": "模型边思考边调工具，护栏负责拦住错误参数并在超时或超预算时叫停。"},
    {"node": "memory", "tag": "Step 4 · Memory", "op": "经验候选沉淀", "dims": "第 5 站",
     "pro": "将有价值的运行观察写入 MEMORY 候选区；是否升格为 AGENTS 规则严格留给人工审核。",
     "teach": "把本次踩坑记进备忘录，等人工确认后再变成长期守则。"},
    {"node": "graph", "tag": "Step 5 · Graph", "op": "三权分开独立复核", "dims": "第 6 站",
     "activeEdges": [["memory", "context"], ["context", "loop"], ["loop", "graph"]],
     "pro": "执行产物移交独立复核官与确定性门禁，隔离生成权与判定权，防止自评自嗨。",
     "teach": "交给另一个独立角色按清单复核，不让干活的人自己给自己打满分。"},
    {"node": "eval", "tag": "Step 6 · Eval", "op": "四层评测与证据入账", "dims": "第 7 站",
     "pro": "按 Turn/Session/Trace/Outcome 四层核验稳定性（pass^N）并记录实跑证据；不通过则回退 Loop。",
     "teach": "检查每一步是不是真跑通了、连跑几次稳不稳，不达标就打回重修。"},
    {"node": "output", "tag": "Step 7 · Capstone", "op": "门禁放行交付", "dims": "第 9 站",
     "activeEdges": [["graph", "output"]],
     "pro": "全部硬门禁通过后输出最终产物与可复现证据链。",
     "teach": "验收通过，把可靠结果和检验记录一起交到用户手里。"},
]

PAPER = {
    "title": "LLM Agent 五层嵌套架构导读",
    "sections": [
        {"title": "1. 为什么是嵌套，而不是并列？",
         "pro": "Prompt → Context → Harness → Loop → Graph 是由内向外的包含关系：没有好的 Context，Harness 只是空壳；没有可靠的 Harness，Loop 只会高速放大错误；没有 Graph 治理，Loop 最终会演化为只讨好评测集的系统。",
         "teach": "五层像套娃一样一层包着一层。内层没打牢，外层越自动化翻车越快。"},
        {"title": "2. 确定性执行与模型推理分离",
         "pro": "所有可由脚本、Schema 校验、正则、单测和权限边界完成的工作必须下沉到确定性 Harness，LLM 仅负责模糊推理与决策，从而将不可控的随机性压缩到最小面。",
         "teach": "能用代码写死的检查绝不靠模型自觉，让代码当护栏，模型当大脑。"},
        {"title": "3. 记忆分层与人工升格红线",
         "pro": "跨会话记忆拆分为 AGENTS（硬约束）、MEMORY（经验候选）、USER（偏好）。任何从 MEMORY 到 AGENTS 的规则升格必须由人确认，防止错误经验自我污染。",
         "teach": "备忘录不能自动变成公司章程，人必须握住最后一道拍板权。"},
        {"title": "4. 评测先于内容与三权分开",
         "pro": "每站先冻结通过判据与盲评 Rubric，再编写实现；区分 pass@N 与 pass^N；生成者绝不自任判定者，所有结论必须对应可复现的运行证据。",
         "teach": "先写验收标准再开工，干活、检查、放行分开做，跑过有证据才算数。"},
    ],
}

ARCH = {"meta": META, "nodes": NODES, "edges": EDGES, "modules": MODULES, "flow": FLOW, "paper": PAPER}
