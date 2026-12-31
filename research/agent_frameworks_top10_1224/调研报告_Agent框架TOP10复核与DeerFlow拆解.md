# Agent 框架 TOP10 复核与 DeerFlow harness 拆解

- 日期：2026-12-24（UTC+8）
- 起因：用户转发《2026年12月实查·GitHub 现役开源生态榜》榜单图并问「有我能用上的吗？」，随后「你继续」
- 一手截点：GitHub REST API 2026-12-24 00:30 前后（UTC+8）；PyPI JSON API 同截点；DeerFlow 源码 main @ 64c63b17dd4e060f3cb8dbc69d5476f9439329d1（committer date 2026-12-23T14:39:33Z，即 22:39 +08）
- 判据：【验】一手代码 / API / 页面；【文】二手报道；【推】本文推断
- 范围：只读源码与文档，不改三项目业务，不新增框架依赖

## 0. 先给结论

1. **榜单属实**：10 个仓库的 Star 与图一致（复核时略涨），两个「商用受限」是真的，AutoGen 已归档、Semantic Kernel 已由 Microsoft Agent Framework 继任。【验】
2. **这 10 个跨了三层**：低代码工作台（n8n、Dify、LangFlow）、代码框架（LangChain/LangGraph、CrewAI、Agno、OpenAI Agents SDK、Google ADK、Pydantic AI）、Harness 宿主（DeerFlow）。Star 混排只能看热度，不能直接当选型表。【推】
3. **对你真用得上的是 3 个**：DeerFlow（用户态 harness 的同物种参照）、LangGraph（第 8 站与求职主线）、Pydantic AI（主工程 QA 的强类型与结构化输出）。OpenAI Agents SDK / CrewAI 只作低成本对照；Dify 只作求职可选项；其余跳过；场景工程不用引入。【推】
4. **DeerFlow 2.x 是服务型 harness**：Harness 包与 App 严格单向分层；行为写进「中间件链」而不是文档（顺序即行为）；子代理只继承 scope 不继承 state；技能按 index → describe → read 三级按需加载；沙箱有虚拟路径与租约；审批、记忆、渠道都做成可插拔子系统。【验】
5. **能借的是机制，不是代码**：对用户态 harness 来说，最值得抄的 4 条是「子代理只给 scope + 回报带验收断言」「技能索引瘦身、正文按需读」「重复调用指纹两级告警」「上下文预算与冻结快照」；沙箱、IM 网关、多服务前端不借。【推】

## 1. 榜单复核（2026-12-23 深夜至 12-24 凌晨）

| 仓库 | 图上 Star | 复核 Star | GitHub License | 归档 | PyPI 最新 / Python 门槛 |
|---|---:|---:|---|---|---:|
| n8n-io/n8n | 213k+ | 215,060 | NOASSERTION（SUL） | 否 | Node 系，不入 PyPI |
| langgenius/dify | 162.2k | 163,591 | NOASSERTION（修改版 Apache 2.0） | 否 | API 包 `~=3.13` |
| langflow-ai/langflow | 157.1k | 157,455 | MIT | 否 | 1.14.1，≥3.11,<3.15 |
| langchain-ai/langchain | 150.4k | 151,137 | MIT | 否 | 1.7.1，≥3.11 |
| bytedance/deer-flow | 86.3k | 86,737 | MIT | 否 | 2.3.0-dev，≥3.12 |
| crewAIInc/crewAI | 61.6k | 62,172 | MIT | 否 | 1.15.54，≥3.10,<3.14 |
| agno-agi/agno | 43.4k | 43,600 | Apache-2.0 | 否 | 3.3.5，≥3.9,<4 |
| openai/openai-agents-python | 31.1k | 31,513 | MIT | 否 | 0.29.0，≥3.10 |
| google/adk-python | 22.5k | 22,803 | Apache-2.0 | 否 | 2.17.1，≥3.11 |
| pydantic/pydantic-ai | 21.6k | 21,898 | MIT | 否 | 2.84.0，≥3.11 |
| langchain-ai/langgraph | 约 46k | 46,705 | MIT | 否 | 1.3.6，≥3.11 |
| microsoft/autogen | —（避坑栏） | 62,041 | CC-BY-4.0 | **是**（最后 push 2026-11-12） | 迁移到 Microsoft Agent Framework |
| microsoft/semantic-kernel | —（避坑栏） | 28,907 | MIT | 否（push 2026-12-21） | 官方继任者是 Microsoft Agent Framework |

**协议两条红线（看 LICENSE 原文）**【验】：

- **n8n**：GitHub 识别为 NOASSERTION，因为它用 fair-code 的 Sustainable Use License，不是 OSI 开源协议。自用、个人学习、组织内部使用免费；让组织外的人自己搭建或修改工作流、对外托管或白标，就要商业授权。学生自用没问题，拿它做对外服务要停下来看协议。
- **Dify**：修改版 Apache 2.0，可商用；附加条件两条：未授权不得多租户（一个 workspace 对一个 tenant）；使用其前端时不得删改 logo 与版权标注。
- 其余 8 个是标准 MIT / Apache-2.0，无附加条件。

**避坑栏校准**：AutoGen 仓库 `archived=true`，最后 push 2026-11-12，官方给 AutoGen → Microsoft Agent Framework 的迁移指南；Semantic Kernel 的说明首行写着 "Semantic Kernel is now Microsoft Agent Framework"，仓库仍有提交，但官方定位已是 MAF 的组成来源之一。图上「2026年11月只读归档」「已并入新框架」都成立，只是 SK 不是停更。【验】

**榜单描述的小偏差**：DeerFlow 在图上仍写作「长程研究与编码沙箱」，但 2.x（当前 main 是 2.3.0-dev）是整体重写的 super-agent harness，定位比「深度研究框架」大；Agno 已改口径为 "proactive agent platform"。这两处不影响选型结论。【验】

## 2. 对「我」的可用性判定

| 场景 | 用什么 | 判断依据 |
|---|---|---|
| 第 8 站与求职 | **LangGraph / LangChain** | 第 8 站已用独立 venv 跑过 langgraph 1.2.25；现 PyPI 到 1.3.6，要求 ≥3.11（机器上已有 3.11/3.12/3.13，可另开 venv）。公开招聘里被点名最多：猎聘 Agent 开发岗写「精通至少一种主流 Agent 框架，如 LangGraph、Dify 等」，滴滴 Agentic Engineer 看 Agent Loop / Tool Use / Memory / 评测，吉利加分项列 LangGraph、Dify、Coze、n8n、AutoGen、CrewAI【文】 |
| 主工程 QA | **Pydantic AI** | 主工程 QA 用「文本 JSON + 自解析」绕开各 provider 的 function calling 差异；Pydantic AI 强类型 tool 参数、结构化输出校验、依赖注入、evals 正对这一层。它要 ≥3.11，用独立 venv 试点，不动主工程的 3.10 环境【推】 |
| 用户态 harness | **DeerFlow** | 同物种：lead agent + subagent + skill + sandbox + memory + channels，全在 LangGraph 上；MIT 可读可借。门槛：≥3.12、Node 22+、pnpm、Docker 推荐；本机无 Docker，本轮只读源码【验】 |
| 低成本对照（3.10 可直接装） | **OpenAI Agents SDK / CrewAI** | OpenAI Agents SDK 0.29.0（≥3.10）：agent / handoff / guardrail / session / tracing，官方称支持 100+ LLM；CrewAI 1.15.54（3.10–3.13）：role / task 多角色分工。半小时重写一个小循环，看「框架替你做了什么、多付了什么」【验】 |
| 求职补低代码词条（可选） | **Dify**（n8n 次之） | Dify 方向岗要求私有化部署、二次开发、插件开发；需 Docker（本机没有）且守上面两条协议红线【文】 |
| 场景工程 | 无 | 这 10 个与 3D 场景没有交点，不引入 |
| 跳过 | LangFlow、Agno、Google ADK、AutoGen、Semantic Kernel | LangFlow 与 Dify 重叠、招聘提及少；Agno 转 proactive；ADK 绑 Gemini / GCP；AutoGen 归档；SK 指向 MAF（.NET 主场）【推】 |

## 3. DeerFlow 2.x 拆解（main @ 64c63b1）

### 3.1 是什么、多大

顶层架构文档的原话：「DeerFlow ... is an open-source super-agent harness built on LangGraph. A single "lead agent" orchestrates sub-agents, persistent memory, sandboxed code execution, and extensible skills/tools — all isolated per conversation thread」；外部 IM（飞书、Slack、Telegram、Discord、钉钉）通过 Gateway 进入同一个 agent【验】。

- **四个服务**：Nginx（2026 统一入口）、Gateway API（8001，FastAPI + 内嵌 LangGraph 兼容运行时）、Frontend（3000，Next.js 16 / React 19，要求 Node 22+ 与 pnpm 10.26.2+）、Provisioner（8002，可选）。`make dev` 或 Docker 栈拉起。【验】
- **Harness 与 App 严格单向分层**：`deerflow.*` 是可发布的 agent 框架（编排、工具、沙箱、模型、MCP、skills、memory、config）；`app.*` 是 FastAPI Gateway 与 IM 渠道；app 可 import deerflow，反向不行，CI 有边界测试。【验】
- **体量（静态计数）**：harness 30 个子目录、898 个 Python 文件、208,855 行；app 184 个 Python 文件；测试 1,443 个 Python 文件。`pyproject` 版本 2.3.0-dev，description 为「LangGraph-based AI agent system with sandbox execution capabilities」，requires-python ≥3.12；`uv.lock` 锁 langgraph 1.2.14、langchain 1.3.14、langchain-core 1.4.9。【验】
- **一句话**：这不是一个「库」，是一套可在生产跑的多租户 harness 服务。读它要读设计，不要按它的体量改造用户态 harness。【推】

### 3.2 中间件链：顺序即行为

架构文档里列的 8 步是简化版；实际代码分两段构建，最后再由扩展合并：

1. **共享基础链**：`_build_runtime_middlewares`（`deerflow/agents/middlewares/tool_error_handling_middleware.py:427-640`）。按层分：最外层 wrap_model_call（输入净化 `InputSanitizationMiddleware`、知识范围、`ToolOutputBudgetMiddleware`、工具结果净化、PII 脱敏）→ 线程钩子（ThreadData、Uploads、Sandbox）→ 尾部（悬空 tool call 修补、LLM 错误处理与模型回退、ToolReceipt、授权 Guardrail、SandboxAudit、ReadBeforeWrite、harness guard、ToolProgress、工具错误处理、产物捕获）。共 15 个 append/extend 点。
2. **Lead 专属链**：`build_middlewares`（`deerflow/agents/lead_agent/agent.py:486-896`），共 31 个 append/extend 点（含条件开关）。关键角色：
   - `DynamicContextMiddleware`（agent.py:591）：把日期等动态信息注入第一条 HumanMessage，**让 system prompt 保持完全静态**，利于前缀缓存复用。
   - `SkillActivationMiddleware`（agent.py:601-613）：用户以 `/skill-name` 开头时确定性加载整份 SKILL.md，并绑定所需 secret。
   - `DurableContextMiddleware`（agent.py:628-641）：在摘要压缩之前捕获已完成的委派与已读技能文件，注入持久上下文通道。
   - `SummarizationMiddleware`（agent.py:644-651）：上下文压缩。
   - `TitleMiddleware`、`TokenUsageMiddleware`、`MemoryMiddleware`、`ViewImageMiddleware`、`ComputerObservationMiddleware`（按配置追加）。
   - 工具发现两件套：MCP 路由中间件 + `DeferredToolFilterMiddleware`（agent.py:718-728），schema 默认隐藏，等 `tool_search` 提升后绑定。
   - `ContextUsageMiddleware`（只读记录请求的上下文构成）+ `SystemMessageCoalescingMiddleware`（agent.py:754，把所有 SystemMessage 并成最前一条，兼容 vLLM/SGLang/Qwen/Anthropic 等严格后端）。
   - 控制类：`LoopDetectionMiddleware`（agent.py:758-760，按「tool 名+参数」指纹两级处理：≥ warn 阈值在下一次模型调用注入提醒，≥ hard 阈值剥掉本轮 tool_calls 强制收尾）、`SubagentLimitMiddleware`（agent.py:763-773）、`TokenBudgetMiddleware`（agent.py:786-791）、`RunInputReplanMiddleware`、`CompletedSubagentUsageMiddleware`。
   - 最后三件：`ModelContentCompatibilityMiddleware`、`ContextBudgetMiddleware`（agent.py:820，压不到就只裁请求副本）、`TerminalResponseMiddleware`、`ModelLengthFinishReasonMiddleware`、`SafetyFinishReasonMiddleware`、`ClarificationMiddleware`（agent.py:856，永远最后）。
3. **扩展合并**：`compose_with_extensions` 把插件贡献的中间件按顺序不变量注入（`deerflow/extensions/stack.py`）。

`middlewares/AGENTS.md` 的规则说得很直：「The first middleware is the outermost model wrapper」「Order is behaviour」「Lead and subagent chains differ on purpose: subagents skip the lead-only part」。这解释了为什么这个项目能「把规则写进代码」：一条规则对应一个中间件，位置就是优先级。【验】

### 3.3 上下文三层：压缩、持久化、预算

- **压缩**：`SummarizationMiddleware` 1511 行，扩展 LangChain 的 SummarizationMiddleware；压缩前先把 durable 数据救出来（`durable_context_messages_to_rescue`）。【验】
- **持久上下文（DurableContext）**：926 行。把 goal、summary、delegations（委派账本）、skill_context、tool_artifacts 变成 checkpoint 化状态通道；**渲染一次冻结成快照，之后只追加不重写**，这样连续请求共享上一次的整段前缀，provider 前缀缓存能命中；authority 契约留在请求时的 SystemMessage。原文注释解释了原因：每次调用重渲染同一槽位会让相邻请求在该块分叉，缓存立即失效。【验】
- **预算**：`ToolOutputBudgetMiddleware`（超大工具结果外置到磁盘只留摘要）、`ContextBudgetMiddleware`（按模型 context_window 裁请求副本）、`ContextUsageMiddleware`（只读记账）、`TokenBudgetMiddleware`（按 run 限 token）。【验】
- 另有 `LoopDetectionMiddleware` 1827 行，是这批中间件里最大的一块，说明「防打转」在这个体量的 harness 里被当作 P0。【验】

### 3.4 子代理：只继承 scope，不继承 state

- 两个入口：`task`（内存中起一个子代理并等结果）与 `batch_task`（写持久行，由租约式 batch 服务执行；Gateway 或独立 worker 都能跑）。【验】
- 隔离规则（`deerflow/subagents/AGENTS.md:70`）：「A subagent inherits scope, not state」——它拿到父级的身份、用户技能存储、知识执行范围和上传文件列表的深拷贝，**不共享父级消息历史**；思考参数也不继承，未设置即关闭。【验】
- 默认额度（`deerflow/config/subagents_config.py`）：单轮总量默认 6（范围 1–50）、进程并发默认 3（硬上限 64）。`SubagentLimitMiddleware` 按轮次截断超额并行调用。【验】
- 验收在代码里：`subagents/AGENTS.md:89-90`——lead 传验收标准，`acceptance_checks.py` 用记录下来的工具结果算通过与否；另有 `report_contract.py` 约束子代理报告字段。子代理有严格终态/租约/取消清理（同一目录的 AGENTS 文档写了「first terminal write wins」「clean up before you notify」）。【验】

### 3.5 技能：index → describe → read 三级

- 内置 23 个 public skill（学术评审、数据分析、deep research、PPT、图像/音乐/视频、skill-creator、skill-reviewer 等）。【验】
- `skills/catalog.py` 的头注：「The agent sees skill names in `<skill_index>` but cannot read their metadata until it calls `describe_skill`. This keeps the system prompt compact and prefix-cache friendly」；`skills/describe.py` 返回 structured metadata（description、allowed tools、file location），由模型自己决定要不要 `read_file` 读整份 SKILL.md。【验】
- 技能包有离线确定性扫描（SkillScan）、模型复审、安装/导出/历史/演化宿主；`allowed-tools` 被明确标注为「兼容元数据，不做权限」，权限由 agent config 与授权层管。【验】

### 3.6 沙箱：虚拟路径、租约、环境清洗

- 模型看见的路径是 `/mnt/user-data/{workspace,uploads,outputs}` 与 `/mnt/skills`；虚拟路径只经 provider 的挂载表映射到宿主机，报错也要把宿主机路径翻译回虚拟路径，模型不能看到宿主路径。【验】
- 身份是 `(user_id, thread_id)`；有两类租约（跨实例的容器归属租约、进程内的引用计数租约）；子代理复用沙箱也带自己的租约与命令范围，取消时只停自己的进程。【验】
- `build_sandbox_env()` 会移除继承来的凭证环境变量；网络审批必须有人应答，无人应答的自动运行（定时、webhook、自主、子代理）直接拒绝。【验】
- 本地 provider 是开发用直跑；生产建议 Docker 的 AIO provider。仓库还有 native Windows 的 cmd.exe 回退与「Windows 路径映射改动要在原生 Windows 跑」的提醒。【验】

### 3.7 记忆、审批、渠道

- **记忆**：`MemoryManager` 是 9 个方法的接口 + 可插拔后端工厂（切换后端=换一个 backend 文件夹），有 memory 工具与中间件两种模式，支持 PII 脱敏。【验】
- **审批（HITL）**：`approvals/` 7 个文件（middleware / policy / protocol / reviewer / runtime / store），按工具名配置审批，模型辅助评审有确定性的边界与哈希摘要。【验】
- **渠道**：`app/channels/catalog.py` 声明 10 个：telegram、slack、discord、feishu、dingtalk、wechat、wecom、buzz、qq、github。渠道与 Web 共用同一 Gateway 运行生命周期。【验】

### 3.8 代价（为什么只借不搬）

- 起本地开发要 `make check` 通过（node、pnpm、uv、nginx 缺一即停），推荐 Docker；Python ≥3.12、Node 22+。本机没有 Docker，也不该为了读架构去装一套。
- harness 单体 20.9 万行、测试 1,443 个文件。用户态 harness 的价值在于轻、贴流程；照搬会失去这个优势。【推】

## 4. 与用户态 harness 的逐项对照

用户态 harness 指用户本地自建的工作内核（不在本仓库，本文不写路径）：`RULES.md` 7 条常驻规则 + 单个 CLI（boot / intent / forge / tool / exp / sync / doctor / finish）+ `context-guard` 技能（ctx.py 的 init / checkpoint / status / offload / verify / decide / handoff / resume / recall）+ 三个工具（backup / evidence / review）+ 65 条经验 + audit 目录（lint、claims、inventory、消融）。【验】

| 维度 | DeerFlow 2.x | 用户态 harness | 差距判断 |
|---|---|---|---|
| 形态 | 四服务 Web 平台 + 可发布框架包 | 规则文件 + 单 CLI + 少量脚本 | 不同物种：它是产品，你是规矩 |
| 规则落地 | 中间件：模型/工具调用每步经过，顺序即行为 | RULES.md 常驻文字 + finish 门禁（意图/回退点/经验/verify/checkpoint） | 你的规则靠模型自觉 + 收尾检查；缺「违规当场拦」的钩子 |
| 上下文 | summary + durable context（goal/summary/delegations/skill_context+冻结快照）+ 预算裁剪 | ctx.py offload 落盘 + state.md ≤2400 字符 + handoff/resume | 你已有分层，方向一致；没有「压缩前救数据」「追加不重写」的机制 |
| 子代理 | task / batch_task；只继承 scope 不继承 state；验收在代码 | 无内建子代理；多 agent 团队靠会话内派发；review 工具可 3 人复审 | 缺「输入 scope 契约 + 回报验收断言」的模板与检查 |
| 技能 | 23 个 skill；index → describe → read 三级；扫描/复审/演化 | 1 个 context-guard；SKILL.md 由运行时整段读入 | 技能少而精；但「正文按需读」的思路可直接用在团队提示词 |
| 工具体系 | builtins + configured + MCP；`tool_search` 延迟发现；receipt | 3 个工具：backup / evidence / review；forge 注册 + 自测 | 你的工具链小而可测；缺工具级授权与回执 |
| 权限与审批 | 授权 Guardrail + HITL 审批 + 参数修改后复检 | RULES 第 4 条「删除/发布/付款/发送前先说明」纯文字 | 没有机制拦截，只有文字约束 |
| 沙箱 | 虚拟路径、租约、环境清洗、网络审批、本地/Docker/K8s provider | 本机完全访问，无隔离 | 单人本机场景可不做沙箱；可先借「环境清洗」 |
| 记忆 | MemoryManager 9 方法可插拔 + memory 工具 + PII 脱敏 | 65 条经验文件 + INDEX + doctor 同步检查 | 你的经验库是「人读的」；DeerFlow 是「模型读的」 |
| 渠道 | 10 个 IM + Web 共用 Gateway | 只在会话内运行 | 不需要 |
| 可观测 | tracing + 装配描述符（工具 schema 哈希、中间件探针）+ 运行事件 | audit 清单 / claims / 消融 / REPORT | 你的审计偏「文字面」；缺每次交付的装配快照（版本、规则哈希、工具哈希） |
| 测试 | 1,443 个测试文件 + CI + make test-blocking-io | selftest.py + audit lint + doctor + 盲测 | 规模差三个量级；你的轻量自测更适合个人维护 |

## 5. 缺口与可借机制（按性价比排序）

| 优先级 | 机制 | DeerFlow 出处 | 建议落点（用户态 harness） | 验收断言 |
|---|---|---|---|---|
| P0 | 子代理「只给 scope + 回报带验收断言」 | subagents/AGENTS.md:70、89-90；acceptance_checks.py；report_contract.py | 给多 agent 派发模板固定两栏：输入只给 scope（目标、材料指针、输出位置），不贴父上下文；回报必含「产物路径 + 证据指针 + 验收断言逐条结果」 | 下一轮多 agent 任务的回报能逐条对上预设断言，不再出现「我觉得完成了」 |
| P0 | 技能正文按需读 | skills/catalog.py:1-10；skills/describe.py:1-8 | 常驻技能清单只留「名称 + 一行适用场景 + 路径」，正文等命中任务再读；把这条写进规则文本 | 常驻规则/技能索引字节数下降（可测），触发场景仍能读全 SKILL.md |
| P1 | 重复调用指纹两级告警 | loop_detection_middleware.py:1-25 | 在 ctx.py 或 audit lint 加检查：同一命令/同一失败指纹出现 ≥2 次提示，≥3 次要求停止；与「同一路线失败两次记 rejected」合并成一条自动检查 | 构造重复命令样例，检查能报；正常任务零误报 |
| P1 | 上下文预算与冻结快照 | durable_context_middleware.py:1-16；agent.py:586-596；ContextBudgetMiddleware | state/intent 采用「冻结快照块 + 只在尾部追加」的写法，不改旧块；checkpoint 时输出各块字符占用与上限 | 连续两次 checkpoint 的旧快照块逐字节一致；超限时先报预算再改内容 |
| P2 | 交付装配快照 | _complete_assembly 的 descriptor（agent.py:1012-1075） | evidence 校验加一项：每次交付记录内核 git tag、RULES 哈希、tools manifest 哈希、skills 哈希 | evidence 输出新增 4 个哈希，缺一即失败 |
| P2 | 环境清洗与网络审批边界 | sandbox/AGENTS.md:56-62；approvals/* | 外部命令/脚本运行前清掉敏感环境变量；为「需人工确认」的动作留白名单检查（不做容器沙箱） | 用带假凭证的样例验证子进程 env 已被清理 |

**不借清单**：Gateway / IM 渠道 / Next.js 前端 / 多租户认证 / K8s provisioner / 完整中间件框架（用户态 harness 没有 hook 点，规则落成脚本+文字即可）/ Docker 沙箱。【推】

**对主工程 QA 的一条小启示**：主工程 QA 的循环目前靠 MAX_ROUNDS 兜底；DeerFlow 的「相同 tool 名+参数指纹 → 警告 → 剥 tool_calls」成本低，可先以纯函数方式加到 qa_engine 的外层循环里，不改协议、不加依赖。【推】

## 6. 未验证与边界

- **没有实跑 DeerFlow**：只做源码与文档静态阅读。运行门槛（Python ≥3.12、Node 22+、pnpm、nginx、Docker 推荐）来自其安装说明与 `pyproject`，未在本机验证；本机没有 Docker。
- **行号会漂移**：所有 file:line 对应 main@64c63b1（2026-12-23）；下一版 main 变了要重查。
- **中间件计数是静态计数**：31 + 15 个 append/extend 调用点，含条件开关，不等于实际启用的层数；`factory.py` 注释里的「18 middlewares」是旧口径，与 `build_middlewares` 现状不一致，以代码为准。
- **Star 数与版本是截点值**：评审结论不随个位数变化改变。
- **用户态 harness 的评估**来自读 RULES、harness.py、ctx.py `--help`、工具索引与 audit 目录清单，未跑全量自测。

## 7. 复现

```text
# 复核 Star / 归档 / 协议
curl -s -H "User-Agent: research" https://api.github.com/repos/bytedance/deer-flow
curl -s https://pypi.org/pypi/langgraph/json

# 取 DeerFlow 源码（tarball 33 MB；git clone 直连在本机很慢）
curl -L -o deer-flow-main.tar.gz https://codeload.github.com/bytedance/deer-flow/tar.gz/refs/heads/main
tar -xzf deer-flow-main.tar.gz

# 关键位置（相对 DeerFlow 仓库根）
#   ARCHITECTURE.md
#   backend/packages/harness/deerflow/agents/lead_agent/agent.py:486-896
#   backend/packages/harness/deerflow/agents/middlewares/tool_error_handling_middleware.py:427-640
#   backend/packages/harness/deerflow/agents/middlewares/loop_detection_middleware.py:1-25
#   backend/packages/harness/deerflow/agents/middlewares/durable_context_middleware.py:1-30
#   backend/packages/harness/deerflow/subagents/AGENTS.md:70-90
#   backend/packages/harness/deerflow/skills/catalog.py:1-10
#   backend/packages/harness/deerflow/sandbox/AGENTS.md:21-62
#   backend/pyproject.toml（2.3.0-dev，requires-python ≥3.12）

# 平台门禁（本仓库根）
python -X utf8 tools/build_index.py
python -X utf8 tools/validate_platform.py
python -X utf8 tools/audit_agent_surface.py --check
python -X utf8 tools/public_paths_check.py
python -X utf8 tools/intake_check.py
```