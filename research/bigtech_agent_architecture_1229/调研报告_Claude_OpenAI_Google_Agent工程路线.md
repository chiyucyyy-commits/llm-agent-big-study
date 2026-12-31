# Claude、OpenAI、Google Agent 工程体系深度调研与大厂路线厘清（2026-12-29）

> 方法：20 份一手工程文章、官方 PDF 与开源 SDK 源码全文精读 + Gemini API 官方文档 MCP 核验 + 与本项目五层骨架及十站讲义逐项对账。
> 证据标签：`【验】` 一手正文/源码/本地实测确认；`【文】` 原文声明与自报数据（未在本机重跑）；`【推】` 跨厂归纳与迁移推断；`【缺】` 原文缺失或未核实项。

## 结论先说

1. **三巨头在 2026 年完成了同一场范式迁移：从“写提示词 / 拼框架”转向“设计可虚拟化、可观测、可机械校验的 Harness 与 Context Compiler”**。Anthropic 把 Agent 虚拟化成 **Session / Harness / Sandbox** 三层接口（2026-04）；OpenAI 用 **Codex App Server（Thread / Turn / Item）** 统一 CLI / IDE / Web / 桌面并提出 **Harness Engineering**（2026-01–02）；Google 用 **ADK 2.0（Context as a Compiled View）+ Interactions API + A2A** 把上下文构建变成声明式编译管线（2025-12–2026-06）。`【验】【推】`
2. **最反直觉的共识是“Session ≠ 模型上下文窗口”与“Harness 会随模型变强而过时”**。Anthropic 实证 Sonnet 4.5 因“上下文焦虑（context anxiety）”需要上下文重置，但到 Opus 4.5 该缺陷消失、重置反成死重（dead weight）；三家都把持久化事件流（Session / Thread）与单次推理喂给模型的视图（Working Context / Input Items）彻底解耦。`【验】【文】`
3. **前缀缓存（Prompt / Prefix Caching）已成为决定 Agent 经济性与架构设计的一阶约束**。OpenAI Codex 宁可追加新消息也不修改历史前缀、修掉 MCP 工具枚举乱序 bug；Google ADK 专门引入 `static_instruction` 原语固定不可变前缀；Anthropic 在 Managed Agents 的 Harness 变换层显式为缓存命中率编排事件。`【验】`
4. **对本项目的真实启发（不护短、不傲慢）**：本项目五层骨架（Prompt / Context / Harness / Loop / Graph）和“证据先于结论、评测先于生成”的方向与三巨头 2026 主线高度同频，但在 **6 个具体工程机制**上存在认知盲区或待补面：
   - 第 2 站尚未拆清“持久化事件日志 vs 单次编译工作视图”与“前缀缓存失效触发器”；
   - 第 3 站对“代码执行 + MCP 渐进披露（98.7% token 缩减）”与“MCP 代理侧 PII 脱敏 / 凭证隔离（零凭证沙箱）”尚未展开；
   - 第 4 站对“Harness 过时律（Bitter Lesson / 死重脚手架）”与“Linter 报错信息直接注入修复指令”缺少机制化说明；
   - 第 5/6 站尚未引入 Google ADK 的 **多 Agent 对话转译（Narrative Casting + Action Attribution）** 来防角色混淆；
   - 第 6/7 站缺少 OpenAI 的 **阻塞 vs 乐观并行护栏（Optimistic Parallel Guardrails）** 与拦截后会话回滚/脱敏契约；
   - 第 8 站框架对照尚未覆盖 2026 已成主流的三层运行时分层（底层 Stateful/Stateless API → 代码优先 SDK → 托管 Meta-Harness）。`【推】`

---

## 一、一手语料全量盘点（20 份正文/源码 + 1 套官方 API 文档）

| 厂 | 编号 | 材料 | 发布/形态 | 关键一手证据规模 | 抓取/核验方式 |
|---|---|---|---|---|---|
| Anthropic | A1 | *Building effective agents* | 2024-12-19 工程文 | 19,289 字；Workflow vs Agent、5 模式、ACI | `r.jina.ai` 全文 `【验】` |
| Anthropic | A2 | *How we built our multi-agent research system* | 2025-06-13 工程文 | 24,294 字；编排器-工人、+90.2%、15× token、彩虹发布 | `r.jina.ai` 全文 `【验】` |
| Anthropic | A3 | *Writing effective tools for AI agents* | 2025-09 工程文（Ken A） | 21,590 字；工具合并、命名空间、`ResponseFormat`、25k 截断 | 直拉 HTML 全文 `【验】` |
| Anthropic | A4 | *Effective context engineering for AI agents* | 2025-09-29 工程文 | 21,665 字；Context rot、注意力预算、压缩、笔记、子代理 | `r.jina.ai` 全文 `【验】` |
| Anthropic | A5 | *Code execution with MCP* | 2025-11-04 工程文 | 9,687 字；文件系统渐进披露（150k→2k, -98.7%）、PII 令牌化 | `r.jina.ai` 全文 `【验】` |
| Anthropic | A6 | *Effective harnesses for long-running agents* | 2025-11-26 工程文 | 10,473 字；Initializer+Coding 双代理、`feature_list.json`、git 检查点 | `r.jina.ai` 全文 `【验】` |
| Anthropic | A7 | *Demystifying evals for AI agents* | 2026-01-09 工程文 | 34,819 字；Task/Trial/Grader/Transcript/Outcome、Capability vs Regression | `r.jina.ai` 全文 `【验】` |
| Anthropic | A8 | *Scaling Managed Agents: Decoupling the brain from the hands* | 2026-04-08 工程文 | 13,346 字；Session/Harness/Sandbox 虚拟化、零凭证沙箱、p95 TTFT -90%+ | `r.jina.ai` 全文 `【验】` |
| Anthropic | A9 | `anthropics/skills` `README.md` | GitHub 主仓 | 5,547 字；`SKILL.md` 最小两字段（name/description）、Apache-2.0 文档技能 | GitHub raw `【验】` |
| OpenAI | O1 | *A practical guide to building agents* | 官方 34 页 PDF | 7.76 MB；单/多 Agent 拆分阈值、Manager/Decentralized、7 类护栏 | 本地提取全 34 页 `【验】` |
| OpenAI | O2 | *Unrolling the Codex agent loop* | 2026-01-23 工程文（Michael Bolin） | 22,355 字；Responses API、角色优先级、ZDR 加密推理、前缀缓存、`/responses/compact` | 直拉 HTML 全文 `【验】` |
| OpenAI | O3 | *Unlocking the Codex harness: how we built the App Server* | 2026-02-04 工程文（Celia Chen） | 17,471 字；JSON-RPC lite、Thread/Turn/Item、为何放弃用 MCP 接 IDE | 直拉 HTML 全文 `【验】` |
| OpenAI | O4 | *Harness engineering: leveraging Codex in an agent-first world* | 2026-02-11 工程文（Ryan Lopopolo） | 19,803 字；0 手写代码 100 万行、100 行 AGENTS.md 索引、机械品味检查、GC 代理 | 直拉 HTML 全文 `【验】` |
| OpenAI | O5 | `openai/openai-agents-python` `agent.py` + `run.py` | GitHub 源码 | 1,406 + 3,493 行；`Runner` 状态机、并行/阻塞护栏、`as_tool`、中断恢复 | GitHub raw `【验】` |
| Google | G1 | *Architecting efficient context-aware multi-agent framework for production* | 2025-12-04 官方博（Hangfei Lin） | 18,945 字；编译视图、4 层上下文、Flows/Processors、Artifact 句柄、叙事转译 | 直拉 HTML 全文 `【验】` |
| Google | G2 | `google/adk-python` `README.md` + `base_agent.py` + `llm_agent.py` | GitHub 源码（ADK 2.0） | 10.5 KB + 28.1 KB + 54.3 KB；`BaseAgent`/`LlmAgent`/`Workflow`、6 回调短接、`static_instruction` | GitHub raw `【验】` |
| Google | G3 | Gemini **Interactions API** 官方文档 | 2026-06 起默认接口 | `interactions.create(model=|agent=)`、`previous_interaction_id`、`environment="remote"`、`background=True`、`requires_action` | `gemini-api-docs` MCP `【验】` |
| Google / LF | G4 | `a2aproject/A2A` `README.md` | GitHub 规范仓（Apache-2.0） | 8,751 字；不透明 Agent 协作、Agent Card、Task、JSON-RPC 2.0 + SSE + Push、互补 MCP | GitHub raw `【验】` |

---

## 二、三巨头技术演进与架构解剖

### 2.1 Anthropic（Claude）：从“克制的工作流”到“脑手分离的 Meta-Harness”

Anthropic 用 16 个月（2024-12 → 2026-04）写出了一条逻辑严密、层层递进的工程主线：`【验】`

1. **边界与工具人体工学（A1, A3）**：先区分 **Workflows**（预定义代码路径编排 LLM）与 **Agents**（LLM 依据环境 ground truth 自主循环控制工具），强调“能用简单方案就别上 Agent”。把工具设计提升为 **ACI（Agent-Computer Interface）**：工具是“确定性系统与非确定性模型之间的契约”，主张 **合并高频工作流**（如 `schedule_event` 替代 3 次查-列-建调用）、**命名空间隔离**（`service_resource_action`）、**防错设计（Poka-yoke）**（强制绝对路径消除相对路径错误）、**语义返回与 `ResponseFormat`（`concise` vs `detailed`）**（Slack 示例 206 → 72 tokens，缩减约 2/3`【文】`），默认截断上限 25,000 tokens 并附带可操作报错指引。甚至让 Claude Code 直接读评测轨迹反向重构工具描述，在留出集上超过人工专家版`【文】`。
2. **注意力经济学与上下文工程（A4, A5）**：把 Prompt Engineering 升维为 **Context Engineering**，核心概念是 **Context Rot**（随 token 增长注意力被 $n^2$ 稀释、回忆精度呈梯度下降）与 **有限注意力预算（Attention Budget）**。系统提示需落在 **Right Altitude（恰当高度）**——既不硬编码脆弱 if-else，也不过于空泛。面对海量 MCP 工具与大结果回传，A5 提出 **Code Execution with MCP**：把 MCP 服务器映射为文件系统代码树（`./servers/<svc>/<tool>.ts`），让模型按需读取定义、在沙箱代码里完成循环/过滤/聚合，token 从 **150,000 降至 2,000（-98.7%）**`【文】`；更进一步在 MCP 客户端做 **PII 自动令牌化（tokenization）**，让真实敏感数据在 Sheets → Salesforce 间流转但永不进入 LLM 上下文`【验】`。
3. **长程任务与多智能体压缩（A2, A6）**：
   - 开放式研究（A2）：**Orchestrator-Worker** 架构下，Lead Agent 规划并将工作量显式编码进提示词（简单 1 代理 3–10 次调用；对比 2–4 子代理各 10–15 次；复杂 >10 子代理），并行子代理本质上是 **基于搜索的压缩引擎**（子代理消耗数万 token，只回传 1,000–2,000 token 摘要；复杂查询耗时降低高达 90%，内部研究评测比单代理 Opus 4 高 **+90.2%**，但 token 成本是普通对话的 **~15×**，单代理为 **~4×**；BrowseComp 方差分析显示 token 用量单独解释 **80%** 方差`【文】`）。生产运维引入 **彩虹部署（Rainbow Deployments）** 防止更新打断长程有状态代理，并用外部 Artifact 存储避免主代理“传话失真（Game of Telephone）”。
   - 长程编码（A6）：仅靠 compaction 不够——模型会试图 one-shot 耗尽窗口或见半成品提前宣称完工。解法是 **Initializer Agent + Coding Agent 双会话**：首轮生成 `init.sh`、`claude-progress.txt`、初始 git commit 和 **200+ 条 JSON 格式 `feature_list.json`**（实证 JSON 比 Markdown 更不易被模型误删改），后续每轮只做 1 个 feature、跑端到端测试、留干净 git 状态。同时诚实指出 Puppeteer MCP 盲区：看不到浏览器原生 `alert()` 弹窗`【验】`。
4. **评测工程化与 Meta-Harness 虚拟化（A7, A8）**：
   - A7 确立评测标准词表：**Task / Trial / Grader（code/model/human）/ Transcript / Outcome / Evaluation Harness / Agent Harness**。核心原则：区分 **Capability Evals**（低起跳、爬坡，达标后毕业进回归集）与 **Regression Evals**（近 100% 护城河）；区分 **`pass@k`**（至少一次成功）与 **`pass^k`**（连续 k 次全成功，如单次 75% 则 `pass^3 ≈ 42%`）；**评最终 Outcome 而非僵化路径**（避免误杀合理创意解法）；警惕评测任务本身有 bug（CORE-Bench 修掉僵化评分与歧义后 Opus 4.5 从 **42% 跃升至 95%**`【文】`）。
   - A8（2026-04）给出终极抽象——**Scaling Managed Agents**：以操作系统虚拟化 `process/file` 为类比，反对把一切塞进单容器养“宠物（pet）”，将 Agent 彻底解耦为三大可替换接口：**Session**（只追加持久事件流，不是上下文窗口，通过 `getEvents()` 切片查询）、**Harness**（无状态推理脑，可随时 `wake(sessionId)` 重启）、**Sandbox**（按需 `provision`、统一 `execute(name, input) -> string` 的“手”）。安全上实现 **零凭证沙箱**：Git 令牌在初始化时注入 remote，MCP OAuth 令牌存外部 Vault 由专用代理凭会话令牌代填，沙箱与 Harness 均不可见凭证。性能上按需拉起容器使 **p50 TTFT 降约 60%，p95 降超 90%**`【文】`。

---

### 2.2 OpenAI（Codex / Responses / Agents SDK）：从“单代理护栏指南”到“Harness Engineering + App Server”

OpenAI 的路线呈现出极强的 **基础设施分层与“软件工程代理化”** 特征：`【验】`

1. **三层运行时梯度（O1, O2, O3, O5）**：
   - **Responses API**（底层原语）：统一 `instructions` / `tools` / `input` + 内置工具（`web_search`、code execution、MCP）+ SSE 事件流（`response.output_item.added/done`、`response.output_text.delta`）+ 原生压缩端点 **`/responses/compact`**（返回不透明 `type=compaction` 的 `encrypted_content`，保留模型隐状态理解）。
   - **Agents SDK（`openai/openai-agents-python`）**（代码优先控制层）：实读 `agent.py`（1,406 行）与 `run.py`（3,493 行）可见其核心状态机极其克制——`AgentRunner._run_impl` 的 `while True` 循环只分派 4 类 `next_step`：**`NextStepFinalOutput`**、**`NextStepInterruption`**（审批/检查点挂起并序列化 `RunState` 供恢复）、**`NextStepHandoff`**（去中心化接管并切换 `current_agent`）、**`NextStepRunAgain`**`【验】`。支持 **两种输入护栏执行模式**：阻塞式（`run_in_parallel=False`，在调模型前 `await`）与 **乐观并行式**（`run_in_parallel=True`，与 `model_task` `asyncio.gather` 并发跑，触发 tripwire 立即 cancel 模型任务并清理/脱敏会话，防止脏数据污染历史）`【验】`。提供 `reset_tool_choice=True` 防工具死循环，以及 `tool_use_behavior`（`run_llm_again` / `stop_on_first_tool` / `StopAtTools` / 自定义函数）控制退出条件。
   - **Codex Harness & App Server / Agents API**（统一长程执行核）：O3 披露 OpenAI 曾尝试把 Codex 暴露为 MCP Server 给 VS Code 用，但发现 **MCP 语义难以承载流式进度、diff 推送与双向审批暂停**，遂设计双向 **JSON-RPC lite**（省略 `"jsonrpc":"2.0"`、走 stdio JSONL）的 **Codex App Server**，沉淀出三大对话原语：**`Thread`**（持久会话：创建/恢复/分叉/归档）、**`Turn`**（单次用户触发的完整代理工作）、**`Item`**（原子单元：`item/started` → `item/*/delta` → `item/completed`），并用 `codex app-server generate-ts / generate-json-schema` 向下游客户端生成绑定`【验】`。
2. **ZDR、无状态循环与前缀缓存纪律（O2）**：
   - Codex 故意 **不用 `previous_response_id`**，每轮显式传完整输入列表以保持完全无状态并满足 **Zero Data Retention（ZDR）**；推理链连续性靠 `type=reasoning` 中的 `encrypted_content` 维持（服务端仅保留客户解密密钥，不存数据）`【验】`。
   - 明确指出：完整重传在网络层是 $O(N^2)$，但在 **前缀缓存（Prompt Caching）命中** 下模型采样成本是线性的；任何破坏精确前缀的操作（中途改工具列表、MCP 工具未排序、`notifications/tools/list_changed` 中途生效、修改历史消息）都会导致昂贵的 cache miss。Codex 的工程解法是：**中途权限/工作目录变化一律向 `input` 尾部追加新消息，绝不回改前缀**`【验】`。
   - 明确安全边界：Codex 沙箱 `<permissions instructions>` **仅覆盖内置 shell 工具，不覆盖 MCP 服务器**；MCP 工具须自行执行护栏`【验】`。
3. **Harness Engineering 与 Agent-First 仓库范式（O4, 2026-02-11）**：
   - 5 个月实验：0 行手写代码，3→7 名工程师驱动 Codex 产出约 **100 万行代码、~1,500 个 PR（人均 3.5 PR/天）**，耗时约为手写 1/10`【文】`。
   - **把 `AGENTS.md` 缩成 ~100 行目录（Table of Contents），而非百科全书**：巨型 `AGENTS.md` 存在四大死穴（挤占上下文、全都重要=全都不重要、瞬间腐烂、无法机检）。真实知识库分层存放在 `docs/`（`design-docs/`、`exec-plans/active|completed/tech-debt-tracker.md`、`product-specs/`、`references/*-llms.txt`、`QUALITY_SCORE.md`），由定时 **“doc-gardening” 代理** 与 CI 巡检防漂移`【验】`。
   - **应用可读性（Application Legibility）**：按 git worktree 独立拉起应用实例 + 接入 Chrome DevTools Protocol + 临时本地可观测栈（LogQL / PromQL），支撑单次 Codex 自主运行 **6 小时以上**`【文】`。
   - **机械化架构与品味约束（Taste Invariants）**：业务域强制单向分层 DAG（`Types → Config → Repo → Service → Runtime → UI`），横切关注点只能走 `Providers`；**自定义 Linter 的报错信息直接写成给 Agent 的修复指令（remediation instructions）**，把人类代码评审品味一次性编码为全局约束`【验】`。
   - **熵增治理（Garbage Collection）**：放弃“每周五花 20% 时间人工清 AI slop”，改为编码 **Golden Principles** + 后台定期重构代理自动提 <1 分钟可合并的清债 PR`【验】`。

---

### 2.3 Google（DeepMind / Gemini Interactions API / ADK 2.0 / A2A）：上下文“编译视图”+ 协议双轮驱动

Google 的路线突出 **系统编译思想、强类型回调控制与跨厂商开放协议**：`【验】`

1. **核心命题：Context as a Compiled View（G1, 2025-12-04）**：
   - 明确反对把上下文当成“可变字符串缓冲区（mutable string buffer）”，而是将其建模为 **状态系统之上的编译视图**：
     - **四层存储与视图分离**：(1) **Working Context**（单次推理临时编译出的无状态视图）、(2) **Session**（持久结构化 `Event` 流 + state scratchpad）、(3) **Memory**（跨会话语义记忆，由 `MemoryService` 支撑 **Reactive 被动调用 `load_memory_tool`** 与 **Proactive 主动预加载 `preload_memory_tool`**）、(4) **Artifacts**（大文件/图片/日志，由 `ArtifactService` 管名与版本，默认只放轻量引用，需要时经 `LoadArtifactsTool` **临时展开（ephemeral expansion）** 用完即卸）`【验】`。
     - **编译管线（Flows & Processors）**：如 `SingleFlow` 的有序 `request_processors`（`basic` → `auth_preprocessor` → `request_confirmation` → `instructions` → `identity` → `contents` → `context_cache_processor` → `planning` → `code_execution` → `output_schema_processor`），每一步可观测、可单测`【验】`。
     - **前缀缓存原语**：在 `LlmAgent` 中专门拆分 `static_instruction`（原样作为 `system_instruction`，禁止 `{var}` 替换以锁死前缀缓存）与动态 `instruction`（设了静态指令后自动移入 user content）`【验】`（`llm_agent.py:311-394`）。
2. **ADK 2.0 源码机制与多 Agent 叙事转译（G1, G2）**：
   - **双范式统一**：`Agent`（`LlmAgent` 别名，支持 `chat` / `task` / `single_turn` 三种委派模式与 `parallel_worker` 并行工人）与 `Workflow`（显式图边 `edges=[("START", a, b)]`，覆盖路由/扇出扇入/循环/重试/HITL）`【验】`。
   - **6 处确定性短接回调**：`BaseAgent` 的 `before_agent_callback` / `after_agent_callback` 与 `LlmAgent` 的 `before_model_callback` / `after_model_callback` / `before_tool_callback` / `after_tool_callback`（另配 `on_model_error` / `on_tool_error`），插件钩子优先于 Agent 回调；`before_*` 返回非空内容/`dict` 即 **短接跳过真实模型/工具调用**`【验】`（`base_agent.py:543-647`, `llm_agent.py:520-626`）。
   - **多 Agent 上下文作用域与对话转译（G1 §3）**：
     - 区分 **Agents as Tools**（无历史，聚焦入参）与 **Agent Transfer**（继承 Session 视图，通过 `include_contents='default'|'none'` 与 `disallow_transfer_to_parent`/`peers` 控制边界，`llm_agent.py:440-465`）。
     - **独创性解法——Conversation Translation**：LLM 只有 `system`/`user`/`assistant` 三角色，多 Agent 共享会话极易角色错乱。ADK 在编译视图时做 **叙事转译（Narrative Casting）**（把其他 Agent 的 assistant 发言改写为 `[For context]: Agent B said...`）与 **动作归因（Action Attribution）**，同时保持底层 Session 原始真值不被破坏`【验】`。
3. **Gemini Interactions API 与 A2A 开放协议（G3, G4）**：
   - **Interactions API（2026-06 起为 Gemini 默认接口，替代 `generateContent`）**：一套接口同时驱动底层模型（`model=`）与托管原生 Agent（如 `agent="antigravity-preview-09-2026"`、Deep Research），内置服务端状态链（`previous_interaction_id`）、远端沙箱绑定（`environment="remote"` / `environment_id`）、异步后台执行（`background=True` + `interactions.get()`）以及混合工具暂停恢复（`status == "requires_action"` 时客户端执行本地工具并按 `call_id` 回传 `function_result`，而沙箱内文件系统工具由远端环境自动执行）`【验】`。
   - **A2A Protocol（`a2aproject/A2A`，Linux Foundation / Apache-2.0）**：专注 **不透明（opaque）Agent 间协作**——不暴露内部状态、记忆与私有工具，通过 **Agent Card** 发现能力，走 **JSON-RPC 2.0 over HTTP(S)** 支持同步、SSE 流式与异步 Push，显式定位为 **与 MCP 互补**（MCP = Agent ↔ Tool/Data，A2A = Agent ↔ Agent）`【验】`。

---

## 三、三巨头 10 维横向对比矩阵与术语规范辨析

### 3.1 10 维架构路线对比矩阵

| 维度 | Anthropic（Claude） | OpenAI（Codex / Agents SDK） | Google（Gemini / ADK 2.0 / A2A） |
|---|---|---|---|
| **1. 核心抽象与分层** | **Session / Harness / Sandbox** 三接口虚拟化（Meta-Harness） | **Responses API → Agents SDK → Codex App Server / Agents API**；`Thread / Turn / Item` | **Interactions API + ADK 2.0（`Agent` + `Workflow`）+ A2A**；Context = Compiled View |
| **2. 状态与会话定位** | Session 为外部只追加事件日志（非上下文窗口），`getEvents()` 切片查 | Agents SDK 双轨（客户端 `Session` 或服务端 `conversation_id`）；Codex 为 ZDR 故意无状态 + `encrypted_content` | 4 层分离：Working Context / Session（`Event` 流）/ Memory / Artifacts；Interactions API 支持 `previous_interaction_id` |
| **3. 上下文压缩与缓存** | Tool result clearing + 摘要压缩（留最近 5 文件）+ 结构化笔记；Harness 变换保缓存 | `/responses/compact` 隐状态加密压缩；**绝不回改前缀**（变更一律尾追加）、MCP 工具确定性排序 | 滑动窗口异步压缩（带 overlap 追加 `compaction` Event）+ 规则过滤；`static_instruction` 锁死前缀缓存 |
| **4. 工具协议与规模化** | MCP 发起方；**Code Execution with MCP** 文件树渐进披露（-98.7% token）+ `ResponseFormat` + `SKILL.md` | 内置工具 + Pydantic 函数工具 + MCP；IDE 侧放弃 MCP 改建 **JSON-RPC lite App Server** | `FunctionTool` / OpenAPI / MCP + **Artifact 句柄模式**（`LoadArtifactsTool` 临时展开） |
| **5. 多智能体编排** | **Orchestrator-Worker** 并行子代理做搜索压缩；Artifact 外存防传话失真 | **Manager**（`as_tool`）与 **Decentralized**（`handoffs`）；`NextStepHandoff` 一等状态 | `Agent` 三模式（`chat`/`task`/`single_turn`）+ 显式 `Workflow` 图 + `include_contents` + **叙事转译** |
| **6. 跨厂互操作** | MCP（Agent ↔ Tool）+ `agentskills.io`（Skill 打包） | 支持 MCP + 开源 `openai/skills`；App Server 偏自研高质量宿主协议 | MCP + **A2A**（Agent ↔ Opaque Agent，Agent Card + Task） |
| **7. 安全与护栏** | **零凭证沙箱** + 外部 Vault MCP 代理 + **PII 令牌化**；防错工具设计（Poka-yoke） | 7 类护栏 + **阻塞 / 乐观并行护栏** + 拦截回滚；Codex 沙箱不包 MCP；**Linter 报错注入修复指令** | **6 处 `before/after` 短接回调** + Tool Confirmation（HITL）+ 插件优先拦截 |
| **8. 长程与防衰减** | Initializer + Coding 双代理、`feature_list.json`、git 检查点；承认 **Harness 过时律** | Agent-First 仓库、100 行 `AGENTS.md` 目录、worktree 可观测、**doc-gardening + GC 代理** | `SessionService` + `MemoryService`（主动/被动召回）+ `BaseAgentState` 断点续跑 |
| **9. 评测哲学** | **Outcome > Path**、Capability vs Regression、`pass@k` vs `pass^k`、读原始轨迹 | 评测先行→强模型达标→弱模型降本；Agent-to-Agent 自动评审循环 | `adk eval` 同时核验最终响应与分步工具轨迹 |
| **10. 主战场重心** | 长程自主工作流、高信号上下文与托管 Meta-Harness 接口 | 端到端自主软件工程（Codex）与开发者分层运行时 | 企业级多 Agent 编排、状态编译管线与跨框架标准协议 |

### 3.2 跨厂术语规范与“同名异义”陷阱表

| 术语 | Anthropic 口径 | OpenAI 口径 | Google 口径 | 本项目落地用语规范 |
|---|---|---|---|---|
| **Harness / Scaffold** | 调用模型、路由工具、做上下文变换的无状态循环层；Managed Agents 称 **Meta-Harness** | Codex 核心执行循环 + 线程持久化 + 沙箱 + 扩展策略；**Harness Engineering** 指设计 Agent-First 环境与反馈闭环 | 不常单用 Harness，对应 **ADK Runtime（Flows/Processors + Runner + Session/Artifact/Memory Services）** | 沿用“Harness = 环绕模型的运行环境、约束与反馈闭环”；引用三厂时标注各自组件名 |
| **Session vs Thread** | **Session** = 持久只追加事件日志（外置于上下文窗口） | Codex 称 **Thread**（可分叉/归档的持久容器）；Agents SDK 称 **Session**（客户端历史存储） | **Session** = 单条对话线程的持久事件流 + state scratchpad | 严格区分 **持久化事件日志（Session/Thread）** 与 **单次推理工作视图（Working Context）** |
| **Turn** | 多轮对话中的一次交互周期 | Codex：**1 Turn** = 1 次用户输入到最终 assistant 回复（内含多轮推理+工具调用）；Agents SDK：**1 turn** = 1 次模型调用 + 其工具调用`【验】` | 单次用户触发的 invocation（`InvocationContext`）；`single_turn` 模式特指单轮受控输出 | **高危同名异义词**！写讲义/评测必写清“用户轮（User Turn）”还是“模型步（Model Step/Turn）” |
| **Compaction** | 摘要历史并开新窗口（最轻形式为 Tool Result Clearing） | `/responses/compact` 返回带 `encrypted_content` 的不透明压缩项 | 异步滑动窗口摘要并作为 `"compaction"` `Event` 写回 Session | 区分 **有损文本摘要**、**工具结果清理**、**加密隐状态压缩** 与 **可回溯事件日志** |
| **Artifact** | 子代理写入外部文件系统的成果，主代理只传引用 | Codex 中的增量产出（如 diff `Item`） | `ArtifactService` 管理的命名/版本化大对象，默认仅放句柄 | 统一称 **外置产物（Artifact）+ 轻量句柄（Handle）** |
| **Handoff vs Transfer** | 偏向 Orchestrator-Worker 委派（子代理不直接对用户） | **Handoff** = 单向控制权移交（去中心化）；`as_tool` = 管理者保留控制 | **Agent Transfer** = 层级控制移交（配合 `include_contents` 与叙事转译）；**Agents as Tools** = 函数式委派 | 明确区分 **函数式委派（不丢控制权）** 与 **控制权移交（交出对话权）** |

### 3.3 2026 大厂路线的四条硬共识与三条真分歧

- **四条硬共识**：
  1. **存储与视图分离**：持久化日志（Session/Thread）永不等于喂给模型的上下文窗口；上下文是按需编译/切片/压缩出的投影。`【验】`
  2. **前缀缓存是一等架构约束**：稳定前缀与动态后缀分离、禁止中途回改历史、工具顺序必须确定。`【验】`
  3. **最小常驻指令 + 渐进披露**：无论是 OpenAI 100 行 `AGENTS.md` 目录、Anthropic `SKILL.md` / Code-mode MCP 文件树，还是 Google Artifact 句柄，都拒绝把一切塞进初始上下文。`【验】`
  4. **机械化约束与端到端实测优先于口头规则**：能写成 Linter、类型校验、确定性回调、端到端测试和 Outcome 评测的，绝不只靠 Prompt 祈祷。`【验】`
- **三条真分歧（反映各自生态定位）**：
  1. **状态放服务端还是放客户端？** Google Interactions API 与 OpenAI Agents API 推服务端状态链；但 OpenAI Codex 为 ZDR 合规故意保持客户端无状态重传；Anthropic Managed Agents 折中——状态在托管 Session 对象里，但对 Harness 暴露可编排的切片查询接口。`【验】`
  2. **协议通用性 vs 宿主表达力？** Google 押注开放协议双栈（MCP + A2A）；Anthropic 押注 MCP + Code Execution + Skills；OpenAI 在 IDE/App 宿主层明确认为通用协议会收敛到最小公分母，因此自建 Codex App Server（JSON-RPC lite）保留 diff/审批等富语义。`【验】`
  3. **单 Agent 做深 vs 多 Agent 编排优先？** Anthropic 与 OpenAI 都强调“单 Agent 做到极限再拆”（多 Agent 成本 15× 且不适合强共享状态编码）；Google ADK 原生以多 Agent + 确定性 Workflow 图为核心抽象，通过 `include_contents` 和叙事转译把多 Agent 税压低。`【验】`

---

## 四、与本项目五层骨架及十站对账：我们已有与真实缺口

| 本站位置 | 项目已有（不重造） | 本次调研暴露的真实盲区 / 认知边界扩展 | 具体落地动作 |
|---|---|---|---|
| **第 2 站 Context / RAG** | 上下文预算、GSSC、LazySweep 缓存租金、`state_check` | 缺少 Google **“编译视图（Flows/Processors）”** 与 **`static_instruction` 锁前缀** 模型；缺少 OpenAI Codex **“配置变更尾追加不改前缀 + MCP 工具排序防缓存穿透”** 的真实工程案例 | 在本包 [三巨头核心原语离线复现脚本](repro_bigtech_primitives.py) 复现前缀缓存命中/失效；后续修订第 2 站讲义可补入 1 段对照 |
| **第 3 站 工具与接口** | 工具契约、MCP、CLI/MCP/SKILL 三层、SkillSpector | 缺少 Anthropic **Code Execution with MCP（文件系统渐进披露 -98.7% token）**、**PII 代理层令牌化**、**零凭证沙箱 + Vault 代理**、以及 **MCP 不适合充当 IDE 富会话协议（OpenAI 实证）** 的边界 | 在 [三巨头核心原语离线复现脚本](repro_bigtech_primitives.py) 复现代码模式渐进披露 token 对比；登记入 `docs/external_landscape.md` |
| **第 4 站 Loop / Harness** | ReAct、最小 Harness、停止条件、外循环 | 缺少 Anthropic **“Harness 过时律（Context Anxiety → 死重）”** 与 **Session/Harness/Sandbox 虚拟化**；缺少 OpenAI **Linter 报错注入修复指令** 与 **GC 定期重构代理** | 在 REA 拆解 L5 固化为硬不变量；在 [三巨头核心原语离线复现脚本](repro_bigtech_primitives.py) 复现解耦 Session/Harness 崩溃恢复 |
| **第 5 站 Memory / State** | 三文件、人工升格、事件日志、HaluMem | 缺少 Google **Reactive vs Proactive 双路记忆召回** 与 **Artifact 句柄临时展开**；缺少 Anthropic **JSON 比 Markdown 更抗误改（`feature_list.json`）** | 纳入 REA 迁移清单与术语对照表 |
| **第 6 站 Multi-Agent / Graph** | 角色分工、三权分离、handoff、A2A 坐标 | 缺少 Google ADK **多 Agent 对话转译（Narrative Casting + Action Attribution）** 解决 3 角色（system/user/assistant）错乱；缺少 OpenAI **`run_in_parallel` 乐观并行护栏 + 拦截后会话脱敏** | 在 [三巨头核心原语离线复现脚本](repro_bigtech_primitives.py) 复现叙事转译与并行/阻塞护栏拦截回滚 |
| **第 7 站 评测与证据** | 四层评测、`pass@N`/`pass^N`、盲法、冻结对账 | Anthropic A7 给出极清晰的 **Capability vs Regression 毕业漏斗**、**Outcome > Path**、**0% `pass@100` 判题面损坏启发式**、**CORE-Bench 42%→95% 评分器修bug实证** | 补强第 7 站外部佐证（不改动已冻结的既有 rubric 与题库） |
| **第 8 站 框架与微调** | 固定读 `smolagents` + `LangGraph` 源码 | 2026 生态已形成 **底层 API（Responses / Interactions）→ 代码 SDK（Agents SDK / ADK 2.0）→ 托管 Meta-Harness（Managed Agents / Agents API）** 三层格局；`smolagents`/`LangGraph` 仅代表中间层中的两家 | 在 `docs/external_landscape.md` 补录三层格局，不增加第三方包依赖 |

---

## 五、核验边界与诚实声明

1. **原文口径数据未在本机重跑**：包括 Anthropic 的 +90.2%、80% BrowseComp 方差、15× token、-98.7% MCP token、p50 -60% / p95 -90%+ TTFT、CORE-Bench 42%→95%，以及 OpenAI 的 100 万行代码 / 1,500 PR / 3.5 PR/人/天 / 6 小时单次运行，均严格标 `【文】`，不冒充本机实测。
2. **源码快照时点性**：`openai/openai-agents-python`、`google/adk-python`、`a2aproject/A2A`、`anthropics/skills` 均取自 2026-12-29 `main` 分支 raw 文件；具体行号随上游提交变化，以本包 `evidence.json` 记录的检索时点为准。
3. **未涵盖项**：未下载运行闭源托管服务（Claude Managed Agents、OpenAI Agents API、Vertex AI Agent Engine）；未复测 Google *Context Engineering: Sessions & Memory* 白皮书原 PDF（仅通过官方博客与 `adk-python` 源码交叉核验，白皮书细则标 `【缺】` 不编造）。

---

作者：池鱼cy · 让AI更会用AI
