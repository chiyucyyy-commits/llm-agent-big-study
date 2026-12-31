# REA 逆向拆解：Anthropic / OpenAI / Google 三巨头 Agent 工程体系

> 拆法沿用本项目统一的 REA 六层框架：L1 表层 → L2 结构层 → L3 机制层 → L4 边界层 → L5 原理层 → L6 迁移层。
> 拆解对象：基于 2026-12-29 全文回源的 20 份一手工程文章、官方 PDF、开源 SDK 源码（`openai-agents-python`、`google/adk-python`、`a2aproject/A2A`、`anthropics/skills`）与 Gemini Interactions API 官方文档。
> 证据标签：`【验】` 一手正文/源码/本地复现实测；`【文】` 原文声明或自报指标；`【推】` 推断与迁移判断；`【缺】` 未核实项。

---

## 一、Anthropic（Claude Harness & Managed Agents）六层拆解

### L1 表层
面向长程自主任务与大规模工具生态的 Agent 工程方法论 + 托管 Meta-Harness 平台（Claude Agent SDK、Claude Code、Claude Managed Agents、MCP、Agent Skills）。核心宣称：通过虚拟化 Session / Harness / Sandbox 接口与代码化 MCP 渐进披露，让外围架构活得比具体模型局限更久。`【验】【文】`

### L2 结构层
`Meta-Harness 托管层`（3 解耦接口：`Session` 只追加日志 / `Harness` 无状态循环脑 / `Sandbox` 按需容器手）← `Context 治理层`（Right-altitude 系统提示 + Tool Result Clearing + 摘要压缩 + `NOTES.md`/`feature_list.json` + 子代理压缩）← `工具与技能层`（ACI 工具契约 + MCP 文件树代码执行 + `SKILL.md` 两字段路由）← `安全隔离层`（零凭证沙箱 + 外部 Vault MCP 代理 + PII 令牌化）← `评测闭环层`（Capability→Regression 漏斗 + Code/Model/Human Grader）。`【验】`

### L3 机制层
- **解耦接口契约**：容器通过 `provision({resources})` 按需创建，脑以统一工具签名 `execute(name, input) -> string` 调手；Harness 崩溃后用 `wake(sessionId)` + `getSession(id)` 重建；推理期间以 `emitEvent(id, event)` 落盘、以 `getEvents()` 切片回查历史。`【验】`
- **零凭证与 PII 隔离**：Git 令牌仅在沙箱初始化时注入 remote；MCP OAuth 令牌存 Vault，由专用代理按 session token 代签发，Harness 与 Sandbox 均不可见密钥；PII 在 MCP 客户端入模前令牌化、出模调用时还原。`【验】`
- **代码化 MCP 渐进披露**：将 MCP Server 暴露为 `./servers/<server>/<tool>.ts` 文件树，模型按需读接口定义并在沙箱写循环/过滤代码，减少 98.7%（150k→2k）工具与中间结果 token 开销`【文】`；成熟脚本配 `SKILL.md`（仅 `name`/`description` 必填）沉淀为可复用技能。`【验】`
- **长程双会话交接**：Initializer Agent 建 `init.sh`、`claude-progress.txt`、初始 git commit 与 200+ 项 JSON `feature_list.json`（全标 failing）；Coding Agent 每轮只做 1 项、跑端到端测试、只改 `passes` 字段、留干净可合并 git 状态。`【验】`
- **多代理压缩与运维**：Lead Agent 按复杂度定量分配子代理数（1 / 2–4 / >10），两级并行（3–5 子代理 × 3+ 工具），子代理消耗数万 token 仅回传 1,000–2,000 token；产物直写外部 Artifact 防传话失真；发布采用 Rainbow Deployments。`【验】【文】`
- **评测引擎**：Task + 多 Trial + 隔离环境 + Outcome 优先判分 + 独立维度 LLM Judge（含 `"Unknown"` 逃生阀）+ `pass@k`/`pass^k`；0% `pass@100` 触发题面/评分器排错。`【验】`

### L4 边界层
- **Harness 过时律**：所有脚手架都在编码“当前模型做不到什么”的假设；Sonnet 4.5 的上下文重置到 Opus 4.5 变死重，必须持续消融。`【验】`
- **多代理高成本边界**：多代理耗 token ~15× 普通对话，不适合强共享上下文的代码修改任务。`【文】`
- **代码执行代价**：Code-mode MCP 需额外承担安全沙箱、资源限额与监控运维成本。`【验】`
- **工具观察盲区**：Puppeteer MCP 无法看见浏览器原生 `alert()` 弹窗。`【验】`

---

## 二、OpenAI（Codex Harness & Agents SDK）六层拆解

### L1 表层
围绕“人类掌舵、Agent 执行”构建的三层运行时体系（Responses API → 开源 Agents SDK → Codex Harness & App Server / Agents API）与 Agent-First 仓库工程方法论（Harness Engineering）。核心宣称：通过把仓库变成唯一真相源、把品味编码为机械 Linter 与双向 JSON-RPC App Server，实现 0 手写代码交付生产级百万行软件。`【验】【文】`

### L2 结构层
`宿主客户端层`（CLI TUI / VS Code / Xcode / Desktop / Web）⇄ `Codex App Server`（双向 JSON-RPC lite over stdio JSONL：`Thread / Turn / Item`）⇄ `Codex Core`（Agent Loop + 线程持久化 + 沙箱 + MCP/Skill 策略）⇄ `Responses API`（`/v1/responses` + `/responses/compact`）；平行提供代码优先 `openai-agents-python`（`Agent` / `Runner` / `Handoff` / `Guardrail` / `Session` / `RunState`）。`【验】`

### L3 机制层
- **精确前缀组装与缓存保活**：服务端固定 `system → tools → instructions → input` 顺序；Codex 按 `developer(<permissions>)` → `developer_instructions` → `user(AGENTS.md 逐级聚合，默认上限 32 KiB + skills 元数据)` → `user(<environment_context>)` 组装。中途沙箱/目录变更一律 **尾部追加新消息，绝不改前缀**；MCP 工具强制确定性排序防 cache miss。`【验】`
- **无状态 ZDR 与加密压缩**：Codex 禁用 `previous_response_id` 保持完全无状态以兼容 Zero Data Retention；推理连贯靠 `type=reasoning` 的 `encrypted_content`，上下文超限调 `/responses/compact` 返回不透明 `type=compaction` 加密项。`【验】`
- **Agents SDK 四态循环与双模护栏**（`run.py:1308-2850`）：`AgentRunner._run_impl` 循环分派 `NextStepFinalOutput` / `NextStepInterruption`（保存 `RunState` 供审批或检查点恢复）/ `NextStepHandoff` / `NextStepRunAgain`。输入护栏按 `run_in_parallel` 分流：`False` 在调模型前阻塞；`True` 与 `model_task` `asyncio.gather` 并发，触发 tripwire 立即取消模型任务并延迟/脱敏会话写入（`defer_interrupted_session_write`）。`【验】`
- **机械化架构与知识治理**：`AGENTS.md` 限 ~100 行作目录指向 `docs/`（设计、执行计划、技术债、质量分）；业务域强制单向分层 DAG（`Types→Config→Repo→Service→Runtime→UI`）；自定义 Linter 报错直接携带修复指令注入模型上下文；后台定时 `doc-gardening` 与 GC 重构代理持续消熵。`【验】`

### L4 边界层
- **沙箱不包 MCP**：Codex `<permissions instructions>` 明确只约束内置 shell 工具，外部 MCP 服务器须自管护栏。`【验】`
- **通用协议表达力上限**：OpenAI 实测用 MCP 承载 VS Code ↔ Codex 会话失败（难以表达 diff 流与双向审批暂停），故另建 App Server。`【验】`
- **高吞吐合并前提**：极简阻塞门禁仅适用于 Agent 吞吐远超人类注意力的环境（修正便宜、等待昂贵），低吞吐团队照搬有风险。`【文】【推】`
- **SDK 与 Harness 分层**：`openai-agents-python` 核心 `run.py` 本身不做内置 compaction，交给 `Session` / `session_input_callback` 实现。`【验】`

---

## 三、Google（ADK 2.0 / Gemini Interactions API / A2A）六层拆解

### L1 表层
面向生产级多 Agent 系统的编译式上下文框架（ADK 2.0）、统一模型与原生 Agent 的服务端交互接口（Gemini Interactions API，2026-06 起默认）及跨厂商不透明 Agent 协作标准（A2A Protocol）。核心宣称：把上下文从可变字符串升级为状态系统之上的声明式编译视图，用开放双协议（MCP + A2A）打通跨栈协作。`【验】【文】`

### L2 结构层
`Interactions API`（统一 `model=`/`agent=` + `previous_interaction_id` + `environment` + `background`）← `ADK 2.0 运行时`（`Agent`/`LlmAgent` + 确定性 `Workflow` 图 + `Flows & Ordered Processors` 编译管线）← `四层状态服务`（Working Context / `SessionService` / `MemoryService` / `ArtifactService`）← `6 处回调与插件拦截层` ← `A2A 互操作层`（`AgentCard` + `RemoteA2aAgent` + JSON-RPC 2.0 / SSE / Push）。`【验】`

### L3 机制层
- **上下文编译管线**：`SingleFlow` 按序执行 `basic → auth_preprocessor → request_confirmation → instructions → identity → contents → context_cache_processor → planning → code_execution → output_schema_processor`；`contents` 分三步（Selection → Transformation → Injection）把 `Session` 强类型 `Event` 投影为单次 `Working Context`。`【验】`
- **前缀缓存与句柄卸载**：`LlmAgent.static_instruction` 原样走 `system_instruction` 不做 `{var}` 替换以保前缀缓存，动态 `instruction` 自动下沉到 user content（`llm_agent.py:311-394`）；大文件走 `ArtifactService` 仅暴露名称+摘要句柄，按需 `LoadArtifactsTool` 临时展开后卸载。`【验】`
- **多 Agent 作用域与叙事转译**：`include_contents`（`default`/`none`）与 `disallow_transfer_to_parent`/`peers` 精确裁切继承历史（同时防止单向死胡同）；跨代理共享 Session 时通过 **Narrative Casting**（`[For context]: Agent B said...`）与 **Action Attribution** 消除三角色（system/user/assistant）错乱，底层 Session 真值不变。`【验】`
- **确定性回调短接与断点续跑**：`before/after_agent`、`before/after_model`、`before/after_tool`（及 `on_*_error`）支持插件优先拦截，`before_*` 返回非空内容/字典即短接跳过真实调用（`base_agent.py:543-647`, `llm_agent.py:520-626`）；`BaseAgentState` 支持长工具暂停与可恢复执行。`【验】`
- **混合工具暂停（Interactions API）**：原生托管 Agent 在远端环境自动执行文件系统工具，遇客户端自定义函数返回 `status == "requires_action"`，调用方按未匹配 `call_id` 本地执行后回传 `function_result`。`【验】`

### L4 边界层
- **声明式约束检查**：`LlmAgent` 严格禁止在 `generate_content_config` 中混写 `tools`/`system_instruction`/`response_schema`，禁止直接把 `BaseAgent` 塞进 `tools` 列表（须走 `AgentTool`/子代理机制）。`【验】`
- **A2A 不透明边界**：A2A 刻意不暴露对端内部记忆、状态与工具实现，只协商能力（Agent Card）、任务（Task）与模态，不能替代框架内细粒度共享上下文。`【验】`
- **Live API 限制**：`static_instruction` 在 Live 双向音频流模式不受支持（`llm_agent.py` 注释明示）。`【验】`

---

## 四、L5 原理层：跨三巨头的 10 条硬不变量

| # | 硬不变量 | 三厂一致落点 |
|---|---|---|
| 1 | **持久化事件流 ≠ 推理上下文窗口** | Anthropic Session `getEvents()` / OpenAI Thread / Google Session→Working Context 编译视图 |
| 2 | **前缀缓存是架构级一阶约束** | Anthropic Harness 缓存编排 / OpenAI 尾追加+工具排序 / Google `static_instruction` |
| 3 | **常驻指令必做目录，细节必走渐进披露** | Anthropic `SKILL.md`+Code-mode MCP / OpenAI 100 行 `AGENTS.md` / Google Artifact 句柄 |
| 4 | **凭证与敏感数据必须结构性离开模型/沙箱视野** | Anthropic 零凭证沙箱+Vault MCP 代理+PII 令牌化 / OpenAI 沙箱边界明示+会话脱敏 |
| 5 | **Harness 编码的是“当前模型弱点”，会随模型进化变死重** | Anthropic Context Anxiety 消失案例 / OpenAI 持续重构与最小脚手架 |
| 6 | **能机械化执行的约束绝不留在散文里** | OpenAI Linter 报错即修复指令+单向分层 DAG / Google 6 回调短接+schema 强校验 / Anthropic Poka-yoke 工具 |
| 7 | **先单 Agent 做深，按“逻辑分支失控/工具语义重叠/并行压缩收益”再拆多 Agent** | Anthropic +90.2% vs 15× 成本 / OpenAI PDF p.16 两触发条件 / Google `Agents-as-Tools` vs `Transfer` |
| 8 | **多 Agent 共享历史必须显式做作用域裁切与角色转译** | Google `include_contents` + Narrative Casting / OpenAI `as_tool` 不传全历史 / Anthropic Artifact 外存 |
| 9 | **评测必须评最终环境 Outcome，并分离 Capability 与 Regression** | Anthropic A7 漏斗+`pass^k`+0% `pass@100` 排错 / OpenAI 评测先行降本 / Google `adk eval` 轨迹+终态 |
| 10 | **长程可靠靠“干净检查点 + 可恢复状态”，不靠单次超大窗口** | Anthropic Initializer+`feature_list.json`+git / OpenAI `RunState`+worktree / Google `BaseAgentState`+`previous_interaction_id` |

---

## 五、L6 迁移层：我们该搬什么、不搬什么与可执行最小样板

### 5.1 迁移决策表

| 判定 | 项目 | 本项目落点 | 验收方式 |
|---|---|---|---|
| **直接搬** | Session 事件流与 Working Context 编译分离 + 前缀缓存不变性规则（尾追加不改前缀、工具名排序） | [三巨头核心原语离线复现脚本](repro_bigtech_primitives.py) 复现；第 2 站讲义后续增补 | `--selftest` 断言缓存命中率与前缀哈希不变 |
| **直接搬** | 多 Agent 叙事转译（Narrative Casting）与 `include_contents` 作用域控制 | [三巨头核心原语离线复现脚本](repro_bigtech_primitives.py) 复现；第 6 站对照 | `--selftest` 断言跨代理历史不含未归属 `assistant` 角色污染 |
| **直接搬** | 阻塞 vs 乐观并行护栏 + 拦截后延迟/脱敏会话写入 | [三巨头核心原语离线复现脚本](repro_bigtech_primitives.py) 复现；第 6/7 站对照 | `--selftest` 断言 tripwire 触发后会话中无被拦截输出 |
| **直接搬** | Code-mode MCP 渐进披露（按需加载）+ 解耦 Session/Harness 崩溃恢复 | [三巨头核心原语离线复现脚本](repro_bigtech_primitives.py) 复现；第 3/4 站对照 | `--selftest` 断言按需加载 token 远低于全量注入、新 Harness 续跑状态一致 |
| **改写后搬** | Linter 报错信息直接带修复指令（Remediation Prompt） | 逐步改进 `tools/validate_platform.py` 与 `audit_agent_surface.py` 的报错提示 | 报错行自带“违例位置 + 最小修复命令” |
| **改写后搬** | 三巨头 10 维对比与同名异义词表（Turn/Session/Harness/Compaction） | `docs/external_landscape.md` 新增第九节索引到本调研包 | `build_index.py` + `audit_agent_surface.py --check` 全过 |
| **不搬** | 托管多租户容器编排、Rainbow Deployments、自建 JSON-RPC App Server、引入 `google-adk`/`openai-agents` 运行时依赖 | 维护成本远超教学平台定位，违反零依赖离线原则 | 只记坐标与原理，不进 `requirements` |
| **不搬** | OpenAI “0 手写代码 + 极简合并门禁”的工作流 | 本项目是教学与证据库，强调人类可核验与冻结门禁，吞吐约束完全不同 | 写明前提边界，不照搬 |

### 5.2 可执行的最小样板

本调研包同目录提供纯 Python 标准库、零外链、离线可跑的 [三巨头核心原语离线复现脚本](repro_bigtech_primitives.py)，在 <260 行内将 4 项 2026 大厂核心原语做成确定性对照实验，运行：

```bash
python -X utf8 research/bigtech_agent_architecture_1229/repro_bigtech_primitives.py --selftest
```

---

作者：池鱼cy · 让AI更会用AI
