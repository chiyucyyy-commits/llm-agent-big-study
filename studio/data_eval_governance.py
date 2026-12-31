# -*- coding: utf-8 -*-
# 四层评测、三权分开与记忆升格治理（对账第 5 / 6 / 7 / 9 站）

META = {
    "name": "评测、记忆与三权治理",
    "en": "Memory Promotion · 3-Power Graph · 4-Layer Eval",
    "paper": "LLM Agent Big Study · 第 5 / 6 / 7 / 9 站治理闭环",
    "theme": "可靠性与治理 · 防自评自嗨",
    "summary_pro": "聚焦 Agent 长期运行最易失效的三条红线：跨会话记忆的人工升格机制、生成/复核/判定三权分开治理，以及 Turn/Session/Trace/Outcome 四层评测与 pass^N 稳定性验证。",
    "summary_teach": "解决长任务三大顽疾：怎么记才不会越记越错？怎么分工才不会自己夸自己？怎么测才算真的稳？",
}

NODES = [
    {"id": "mem_cand", "label": "会话轨迹与记忆候选", "en": "Session → MEMORY.md", "shape": "准入 / 遗忘 / 冲突",
     "x": 20, "y": 50, "w": 200, "h": 92, "color": "#7c3aed", "kind": "mid"},
    {"id": "human_gate", "label": "人工升格红线", "en": "Human-Only Promotion", "shape": "MEMORY → AGENTS",
     "x": 286, "y": 50, "w": 196, "h": 92, "color": "#b45309", "kind": "stage", "badge": "硬红线"},
    {"id": "agents_rule", "label": "冻结规则面 (AGENTS)", "en": "Hard Constraints", "shape": "跨会话生效",
     "x": 548, "y": 50, "w": 196, "h": 92, "color": "#334155", "kind": "io"},

    {"id": "generator", "label": "执行者 (Generator)", "en": "Produce Artifact", "shape": "只有生成权",
     "x": 20, "y": 220, "w": 190, "h": 92, "color": "#0284c7", "kind": "enc"},
    {"id": "verifier", "label": "独立复核官 (Verifier)", "en": "Adversarial Audit", "shape": "只读挑错权",
     "x": 272, "y": 220, "w": 196, "h": 92, "color": "#c2410c", "kind": "mid"},
    {"id": "four_eval", "label": "四层评测与 pass^N", "en": "Turn/Session/Trace/Outcome", "shape": "冻结 Rubric · 盲评",
     "x": 530, "y": 220, "w": 214, "h": 92, "color": "#15803d", "kind": "stage"},
    {"id": "release", "label": "证据台账与放行", "en": "Evidence Ledger & RCA", "shape": "5 条硬门禁全过",
     "x": 808, "y": 135, "w": 192, "h": 96, "color": "#9f1239", "kind": "io"},
]

EDGES = [
    {"src": "mem_cand", "dst": "human_gate", "label": "候选提报", "anchor": ["r", "l"]},
    {"src": "human_gate", "dst": "agents_rule", "label": "人工拍板", "anchor": ["r", "l"]},
    {"src": "agents_rule", "dst": "generator", "label": "约束下发", "anchor": ["b", "t"]},
    {"src": "generator", "dst": "verifier", "label": "产物 + 轨迹", "anchor": ["r", "l"]},
    {"src": "verifier", "dst": "four_eval", "label": "缺陷清单", "anchor": ["r", "l"]},
    {"src": "four_eval", "dst": "release", "label": "达标放行", "anchor": ["r", "b"]},
    {"src": "agents_rule", "dst": "release", "label": "红线对账", "anchor": ["r", "t"]},
]

MODULES = {
    "mem_cand": {
        "title": "会话轨迹与记忆候选", "en": "Memory Admission, Decay & Conflict",
        "shape": "MEMORY.md (Candidate Experience)",
        "concepts": ["C15", "C16"],
        "docs": [
            {"label": "第 5 站讲义 · Memory 与跨会话状态", "path": "stations/05_memory_state/讲义.md"},
            {"label": "第 5 站失败样本 · 记忆污染", "path": "stations/05_memory_state/failure.md"},
        ],
        "pro": {
            "one": "会话结束前将可复用经验写入 MEMORY 候选层，同时显式设置准入条件、过期遗忘与冲突标记，避免陈旧记忆干扰新任务。",
            "mech": "三文件分工：AGENTS 存不可违背的硬规则，MEMORY 存待验证的经验候选，USER 存用户偏好；三者读写权限与生命周期完全不同。",
            "facts": ["三文件职责隔离", "准入 + 遗忘 + 冲突消解", "防止脏记忆滚雪球"],
            "quote": "什么都往记忆里塞，最后只会让 Agent 越来越固执。",
        },
        "teach": {
            "one": "把每次干活攒下的经验先记进草稿本，过时的要删，互相矛盾的要标出来。",
            "mech": "草稿本里的经验还不算正式规章，不能直接当硬规则用。",
            "facts": ["先入草稿本", "过时要清理"],
            "quote": "会记，更要会忘。",
        },
    },
    "human_gate": {
        "title": "人工升格红线", "en": "Human-Only Promotion Gate",
        "shape": "MEMORY → (Human Review) → AGENTS",
        "concepts": ["C16", "C18"],
        "docs": [
            {"label": "第 5 站讲义 · 为什么必须人工升格", "path": "stations/05_memory_state/讲义.md"},
            {"label": "后测一票否决红线", "path": "eval/post_test.md"},
        ],
        "pro": {
            "one": "一票否决红线：严禁模型自动将 MEMORY 候选升格为 AGENTS 系统规则，必须经过人工复核确认。",
            "mech": "一旦允许模型自写永久系统提示词，单次幻觉或过拟合捷径会被固化成永久指令，引发不可逆的系统性漂移。",
            "facts": ["后测一票否决项", "杜绝错误自我固化", "人保留最终治理权"],
            "quote": "模型可以提议改规则，但签字生效的必须是人。",
        },
        "teach": {
            "one": "备忘录变成正式守则，必须人点头签字，绝对不能让 AI 自己偷偷改章程。",
            "mech": "防止一次猜错变成以后次次照错的死规矩。",
            "facts": ["人来拍板", "不可逾越的红线"],
            "quote": "规则修改权永远留在人手里。",
        },
    },
    "agents_rule": {
        "title": "冻结规则面 (AGENTS)", "en": "Frozen Behavioral Spec",
        "shape": "AGENTS.md · Versioned & Auditable",
        "concepts": ["C03", "C16"],
        "docs": [
            {"label": "仓库 AGENTS.md 规范示例", "path": "AGENTS.md"},
        ],
        "pro": {
            "one": "面向 Agent 的无歧义操作契约：写清阅读顺序、能力边界、失败回退与验证命令，版本化管理且每次改动可审计。",
            "mech": "把高频踩坑沉淀为确定性规则与门禁脚本，而不是把教程散文塞进系统指令。",
            "facts": ["指令精炼无废话", "明确边界与回退", "与校验脚本绑定"],
            "quote": "面向人的教程和面向 Agent 的硬契约必须物理分轨。",
        },
        "teach": {
            "one": "给 AI 看的精简版操作规程：只写必须遵守的边界、步骤和检查命令，不写长篇大论。",
            "mech": "越精炼越不容易被模型忽略。",
            "facts": ["短小精悍", "有明确验收命令"],
            "quote": "给 AI 的规矩要短、硬、可验证。",
        },
    },
    "generator": {
        "title": "执行者 (Generator)", "en": "Scoped Execution Role",
        "shape": "Write Code / Run Tools ≠ Self-Approve",
        "concepts": ["C17", "C18"],
        "docs": [
            {"label": "第 6 站讲义 · Multi-Agent 与 Graph", "path": "stations/06_multi_agent_graph/讲义.md"},
        ],
        "pro": {
            "one": "只负责产出代码/方案并附带实跑日志，不拥有最终判定权；通过最小上下文 Handoff 移交下游复核。",
            "mech": "生成者天然带有确认偏误（倾向于认为自己的改动没问题），必须与复核/判定解耦。",
            "facts": ["专注产出", "无权自批自放", "附带原始运行证据"],
            "quote": "写作业的人，不能自己给自己打 100 分。",
        },
        "teach": {
            "one": "专心把活干完、把运行日志留好，但能不能过关不能自己说了算。",
            "mech": "避免顺着自己的思维盲区漏掉低级错误。",
            "facts": ["只管干活留证", "不能自批自放"],
            "quote": "运动员不兼任裁判。",
        },
    },
    "verifier": {
        "title": "独立复核官 (Verifier)", "en": "Fresh-Context Adversarial Reviewer",
        "shape": "Read-only · Try to Break It",
        "concepts": ["C18", "C21"],
        "docs": [
            {"label": "第 6 站失败样本 · 自评自嗨", "path": "stations/06_multi_agent_graph/failure.md"},
            {"label": "盲评 Rubric", "path": "eval/rubric_blind.md"},
        ],
        "pro": {
            "one": "在干净独立上下文中以对抗视角尝试复现缺陷、检查边界条件与未验证断言，识别讨好型评测与虚假通过。",
            "mech": "只授予只读与测试权限，不继承执行者的推理偏见，专门核查实跑输出与声称结论是否一致。",
            "facts": ["干净上下文防偏见", "对抗视角挑毛病", "识别讨好型打分"],
            "quote": "换一双没看过你草稿的眼睛来挑刺，最容易抓出真问题。",
        },
        "teach": {
            "one": "找一个没参与干活的独立质检员，专门拿边界情况去故意搞坏你的改动。",
            "mech": "这样能抓出绝大多数自己看不出来的隐蔽坑。",
            "facts": ["独立视角", "专找边界漏洞"],
            "quote": "挑不出毛病，才敢放心上线。",
        },
    },
    "four_eval": {
        "title": "四层评测与 pass^N", "en": "Turn / Session / Trace / Outcome",
        "shape": "pass@N (运气) vs pass^N (稳定性)",
        "concepts": ["C19", "C20", "C21", "C22"],
        "docs": [
            {"label": "第 7 站讲义 · 四层评测体系", "path": "stations/07_eval_evidence/讲义.md"},
            {"label": "前测与后测判据", "path": "eval/criteria.md"},
        ],
        "pro": {
            "one": "从单轮输出（Turn）、多轮对话（Session）、过程轨迹（Trace）到最终结果（Outcome）四层全覆盖；用 pass^N 衡量连续多次执行的真实可靠性。",
            "mech": "pass@N 表示跑 N 次至少蒙对 1 次，pass^N 表示连跑 N 次次次都对。生产 Agent 必须看 pass^N，并在开发前冻结黄金集与 Rubric。",
            "facts": ["四层全覆盖", "严分 pass@N 与 pass^N", "评测先于内容冻结", "黄金集四类来源"],
            "quote": "单次跑通叫 Demo，连续 pass^N 稳定过关才叫工程。",
        },
        "teach": {
            "one": "不只看最终答案对不对，还要看中间步骤乱不乱、连跑十次是不是每次都稳。",
            "mech": "区分碰巧对一次和每次都能稳稳做对，后者才是真可靠。",
            "facts": ["结果过程一起看", "看连续稳定性"],
            "quote": "蒙对一次不算稳，次次都对才靠谱。",
        },
        "graph": {
            "nodes": [
                {"id": "t", "label": "Turn 单轮层", "en": "Schema / 事实 / 拒答", "x": 20, "y": 40, "w": 160, "h": 68, "color": "#0284c7"},
                {"id": "s", "label": "Session 多轮层", "en": "记忆 / 追问 / 一致性", "x": 215, "y": 40, "w": 165, "h": 68, "color": "#0369a1"},
                {"id": "tr", "label": "Trace 轨迹层", "en": "工具顺序 / 成本 / 步数", "x": 415, "y": 40, "w": 170, "h": 68, "color": "#7c3aed"},
                {"id": "o", "label": "Outcome 结果层", "en": "端到端验收 + pass^N", "x": 620, "y": 40, "w": 175, "h": 68, "color": "#15803d"},
            ],
            "edges": [
                {"src": "t", "dst": "s", "anchor": ["r", "l"]},
                {"src": "s", "dst": "tr", "anchor": ["r", "l"]},
                {"src": "tr", "dst": "o", "anchor": ["r", "l"]},
            ],
        },
    },
    "release": {
        "title": "证据台账与门禁放行", "en": "Evidence Ledger & 5 Hard Gates",
        "shape": "80 分 + 5 条硬门禁全过",
        "concepts": ["C21", "C22"],
        "docs": [
            {"label": "综合实战 Rubric", "path": "eval/rubric_capstone.md"},
            {"label": "误区清单", "path": "docs/misconceptions.md"},
        ],
        "pro": {
            "one": "所有结论按【文】【推】【验】【缺】标注证据强度并入账；综合实战需总分 ≥80 且 5 条硬门禁全过才放行。",
            "mech": "失败样本自动沉淀进入黄金回归集，防止修好新 bug 复发老 bug。",
            "facts": ["四级证据标签", "5 条硬门禁一票否决", "失败样本回流回归集"],
            "quote": "把每一次翻车变成下一版永不复发的回归用例。",
        },
        "teach": {
            "one": "验收单、测试记录全齐了才放行；每次踩过的坑都存成考题，防止以后再犯。",
            "mech": "让系统越用越稳，而不是改一处坏两处。",
            "facts": ["有据可查", "踩坑变回归题"],
            "quote": "吃一堑，长一条自动化测试。",
        },
    },
}

FLOW = [
    {"node": "mem_cand", "tag": "Step 1", "op": "会话经验进入候选区", "dims": "MEMORY.md",
     "pro": "记录可复用观察并检查准入与冲突，不直接改写系统规则。",
     "teach": "先把经验写进草稿本，不急着当正式规矩。"},
    {"node": "human_gate", "tag": "Step 2", "op": "人工审核升格红线", "dims": "Human-Only",
     "pro": "人工审查候选记忆，确认无漂移风险后再升格至 AGENTS。",
     "teach": "人把关签字，才能把经验变成正式守则。"},
    {"node": "agents_rule", "tag": "Step 3", "op": "下发冻结契约", "dims": "AGENTS.md",
     "pro": "向执行者下发清晰、无歧义的操作契约与边界约束。",
     "teach": "把精简明确的规矩交给干活的角色。"},
    {"node": "generator", "tag": "Step 4", "op": "执行者产出与留证", "dims": "Generator",
     "pro": "完成实现并附带原始运行日志，移交独立复核官。",
     "teach": "专心把活干完、把运行证据打包交接。"},
    {"node": "verifier", "tag": "Step 5", "op": "独立复核官对抗挑错", "dims": "Verifier",
     "pro": "在干净上下文中按盲评清单复核边界与未验证断言。",
     "teach": "独立质检员专门找边界漏洞。"},
    {"node": "four_eval", "tag": "Step 6", "op": "四层评测与 pass^N 校验", "dims": "4-Layer Eval",
     "pro": "核验单轮、多轮、轨迹与端到端稳定性，确认 pass^N 达标。",
     "teach": "过程和结果一起查，确认连跑多次都稳定。"},
    {"node": "release", "tag": "Step 7", "op": "证据入账并放行", "dims": "5 Hard Gates",
     "pro": "全部硬门禁通过后落盘证据台账并放行交付。",
     "teach": "验收全过，留档放行！"},
]

PAPER = {
    "title": "评测、记忆与三权治理精读",
    "sections": [
        {"title": "1. 三条一票否决红线",
         "pro": "(1) 混淆 pass@N 与 pass^N；(2) 允许模型自动将 MEMORY 升格为 AGENTS 或由生成者自任判定者；(3) 把未运行验证的内容写成已验证。",
         "teach": "三条绝对不能碰的红线：别把运气当稳定、别让 AI 自己批卷改章程、没跑过绝不说通过。"},
        {"title": "2. 为什么评测要先于内容？",
         "pro": "先写死通过判据、盲评 Rubric 与回归用例，再编写提示词与代码，才能防止根据模型现有输出量身定制及格线。",
         "teach": "先出考卷和评分标准再复习，才不会被自己糊弄过去。"},
        {"title": "3. 失败样本是最好的资产",
         "pro": "每站专门配备 failure.md 失败样本集，把真实翻车现场结构化沉淀为回归测试与诊断题，形成越跑越稳的飞轮。",
         "teach": "每次翻车都记成一道防复发考题，系统才会真正变可靠。"},
    ],
}

ARCH = {"meta": META, "nodes": NODES, "edges": EDGES, "modules": MODULES, "flow": FLOW, "paper": PAPER}
