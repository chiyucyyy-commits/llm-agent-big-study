# 从 0 到 1 手搓一个 Agent Harness：全文深读与机制对账

- 日期：2026-12-24（UTC+8）
- 来源：腾讯技术工程《从0到1手搓一个 Agent Harness》（原创，作者 xiangxxia，2026-12-24 17:31），https://mp.weixin.qq.com/s/54tW3NQqVDbXWH-Xu6SxGg
- 读法：分页 2 次读完（总长 8,582，未截断）；23 张图（含 GIF）逐张抓取核对；文章无任何外链仓库
- 判据：【验】一手页面/规范/API/SDK 包核对；【文】文章正文或截图口径；【推】本文推断
- 说明：不新增来源编号；demo 未开源不能实跑；公开版用代称（主工程 / 场景工程 / 本站）

## 0. 先给结论

1. **一条最小可复现路线，不是框架评测。** 作者参考 DeepSeek Harness（dsh），用 TypeScript 从一次 `fetch` 起步，12 节搭到能流式、能调工具、能持久化、能对外服务、能压缩、能接 MCP、能派子 agent 的 agent。【文】【验：dsh 存在】
2. **骨架只有三件：messages 数组、while 循环、工具清单。** 其余都是围绕骨架的工程：session 把 messages 搬进 jsonl；工具系统管来源、校验、执行与审批；对外协议换输入输出通道；压缩省历史；MCP 把工具放另一进程；subagent 在工具里再跑一个 loop。【文】
3. **最硬的契约是 `tool_calls` 与 `tool` 消息按 id 成对**：恢复、取消、压缩三处都要处理，少一处就 400。作者解法是坏轮检测后追加 `turn_cancelled`、读取时截回轮首、压缩切点配对保护。【文】
4. **值得抄的句法**：工具错误不向上抛，返回 `error: ...` 字符串（未知工具附 available 列表）；并行调用 `Promise.all` 后按 `tool_call_id` 回填；只留磁盘一份 jsonl，事件是 messages 唯一来源；摘要提示词明令不许调工具；思考不回填历史。【文】
5. **边界诚实**：只保留核心原理，边界处理能省就省；长期记忆、评测、权限分级没做；demo 审批全开、`--yes` 直通、子 agent 免审批。读它是「教材」不是「生产件」。【文】
6. **回源全部对得上，两处时点差要记**：MCP 关键细节与 2025-06-18 规范及 `@modelcontextprotocol/sdk` 1.32.3 一致，但该版本已被标为 older version（latest 2026-07-28）；`stream_options.include_usage` 与 OpenAI 参考一致（usage 片 choices 为空，流中断会缺）；`hy4-flash` 是混元 Hy4 flash（1M 上下文）。【验】
7. **对本站**：第 3、4、6 站的一条「课后手搓」路线，可作自检清单，不替代本站的验证器与失败出口；本轮不改讲义与题库。【推】
8. **对用户态 harness**：两者不是同一物种——文章是「模型循环的 harness」，用户态 harness 是「固定平台外的规矩与账本」。可借三条纪律（错误带可选路径、单源账本与半截状态回滚、审批/取消显式返回体），不搬 loop、MCP 客户端与压缩器。【验/推】

## 1. 逐节拆解（12 节）

| 节 | 核心实现与常量 | 边界 / 备注 |
|---|---|---|
| 1 介绍 | 动机：概念与代码对不上；参考 dsh；效果为本地会话列表 + 工具/审批/压缩开关的控制台 | 无仓库链接 |
| 2 最小对话层 | OpenAI 兼容 `POST /chat/completions`；headers `content-type`、`Authorization: Bearer`；`AbortController` + `process.once('SIGINT')`；`stream: true` + `stream_options: {include_usage: true}`；`parseSse` 重拼跨分片与半个汉字，遇 `[DONE]` 结束；读 `delta.content` 与 `delta.reasoning_content`；`stdout.write` 不换行 | 「content-type 缺即 400、Bearer 少空格即 401」是经验口径【文】 |
| 3 多轮上下文 | `history` 定义在循环外，每轮全量发；思考不回填；`turn` AbortController 只取消当前轮且不进历史；空闲时首次 Ctrl-C 提示、第二次退出 | |
| 4 工具调用 | tools 传 JSON Schema；toolCalls 含 id/type/function.name/arguments；回填 assistant(`tool_calls`) 与 tool(`tool_call_id`)；demo `maxRounds=5` | 成对是硬契约 |
| 5 agent loop | `for round 1..maxRounds`；`Promise.all` 并行工具调用，逐条 push；打印 `[round n/max]` | 无验证器，模型自停 |
| 6 Session | append-only jsonl：user_message / assistant_message / tool_result / turn_cancelled / max_rounds_reached / compacted；messages 唯一来源是文件；恢复用 `findIncompleteRound`：Set 记 pending 的 toolCallId，按 id 销账；坏轮追加 turn_cancelled，读取时 `out.length = turnStart` 截回 | 不做内存双写 |
| 7 工具系统 | 容器：name/dependencies、`setup(ctx)`、启动查缺依赖与环并重排、`builtin.*` 命名空间。注册表：`byName` Map、名字校验、重名报错、未知工具列 available、JSON 解析、参数校验、超时；错误一律 `error: ...` 字符串。审批：`requiresApproval` → `askSerially`。管线：lookup → parse → validate → approval → timeout | 截图见 `--yes` 与子 agent 免审批 |
| 8 对外协议 | NDJSON over stdio；请求 `{id, method: 'prompt'｜'shutdown', params: {text, sessionId}}`；事件 `session / delta / approval / result`；result 含 sessionId、text、rounds、stopReason；审批回 `{id: approvalId, result: {outcome: 'allow'}}`；`serveStdio({input, output, registry, systemPrompt, approvals})` | 支持客户端发中断 |
| 9 上下文压缩 | 截图阈值：超 12000 tokens 触发，尾部保留 2000 tokens；`estimateTokens`：CJK 1 字 = 1，其余 4 字符 = 1 向上取整；system 占第 0 位；从后往前累加；切点拆开调用/结果则前移；`COMPACTION_INSTRUCTION` 明令不许调工具；落 `compacted` 事件（shadowedMessages），恢复时 `out.splice(0, shadowedMessages, {role:'user', content: 摘要})` | 估算 token；摘要未验证 |
| 10 MCP | `mcp.json`：`mcpServers.<name>.{command, args, toolCallTimeoutMs: 5000}`；自写 server 只实现 initialize（protocolVersion 2025-06-18、capabilities.tools、serverInfo、instructions）、notifications/cancelled、tools list、tools call；工具 echo / boom(isError) / slow(超时)；客户端 `Client` + `StdioClientTransport` + `connect` → `listTools` → 注入注册表（`mcp__demo__echo` 等）→ `callTool` 转发；instructions 进 system prompt；`client.close()` | 只做 stdio；MCP 自身超时先于注册表 |
| 11 subagent | 工具 run 里新建 childRegistry、childSystemPrompt、child session 并 `runAgentLoop`；只把最终文本作为 tool output 返回；截图 `depth=1/1`、子 agent 工具免审批；description 写明「看不到历史，prompt 必须自包含」 | 主 session 只见一条 tool_result |
| 12 小结 | 骨架 = messages + while + 工具清单；四条经验：成对契约、错误给模型、摘要禁工具、思考不回填 | 长期记忆、评测、权限分级未做 |

## 2. 回源核对（2026-12-24 17:40–17:50）

| 文章说法 | 一手来源 | 结果 |
|---|---|---|
| initialize：protocolVersion `2025-06-18`、capabilities.tools、serverInfo、instructions | MCP 规范 2025-06-18 Lifecycle | 对得上【验】；该页标明 older version，latest 为 2026-07-28 |
| tools list 返回 name/description/inputSchema；tools call 返回 content[] 与 isError | MCP 规范 2025-06-18 Tools | 对得上【验】；规范写 SHOULD 提供人工拒绝 |
| notifications/cancelled 带 requestId（+ reason） | MCP 规范 2025-06-18 Cancellation | 对得上【验】；禁止取消 initialize |
| 客户端 `Client` + `StdioClientTransport` | npm `@modelcontextprotocol/sdk@1.32.3` 的 client/stdio 与 client/index | 对得上【验】（文章未写包名，按类名判断） |
| `stream: true` + `stream_options.include_usage: true` | OpenAI Chat Completions API 参考（检索快照） | 对得上【验】；usage 片 choices 为空、流中断可能缺 |
| 模型 `hy4-flash` | 腾讯云 TokenHub 混元调用指南：上下文 1024k、最大输入 960k、输出 64k，OpenAI 兼容 | 对得上【验】 |
| 参考 dsh | GitHub API `deepseek-ai/deepseek-harness`：MIT、约 30 万 stars / 3.78 万 forks（17:44 复核 299,601 / 37,768）、created 2026-08-13、pushed 2026-12-23；官网 `npx @deepseek-ai/dsh web` | 对得上【验】 |
| 作者 demo（opencode2） | 文章无外链；GitHub 无 xiangxxia/xiangxiax 用户与对应仓库 | 不可复现，仅片段与截图【验】 |
| `reasoning_content` | 腾讯云 TokenHub DeepSeek 文档：思考模式响应含 reasoning_content | 字段存在；hy4-flash 是否返回未单独验证【缺】 |

另两点：照抄 `2025-06-18` 会落后一个大版本，新客户端应由 SDK 协商；示例 server 对未知请求回 `{result: {}}`、不处理 `notifications/initialized`，教学够用，接真实 SDK 以规范为准。【推】

## 3. 它没做什么（避免误读）

- **不是生产 harness**：无沙箱、权限分级、重试/退避、限流、并发锁、事件 schema 迁移、日志轮转、测试；作者自列「长期记忆、评测、权限分级」未做。【文】
- **审批只是演示阀门**：`--yes` 直通、子 agent 工具免审批，不是安全边界。【文】
- **压缩是丢前缀 + 一条摘要**：无摘要质量验证、无外置存储；唯一硬保护是配对不拆；与产品级 harness（DeerFlow、DSH）的中间件、恢复、观测、测试差距明显。【推】

## 4. 对账本站（LLM Agent Big Study）

| 文章机制 | 本站已有对应 | 差异 / 可补 |
|---|---|---|
| SSE 流式与 Abort | 第 0、3 站流式与中断概念 | 30 行 `parseSse` + AbortController 可作课后自练 |
| tools 与 tool_calls/tool 回填 | 第 3 站「模型只发请求，不执行函数」、工具契约、错误分类 | 补上「按 id 成对」硬契约及 3 处配对保护 |
| agent loop + maxRounds + 并行调用 | 第 4 站停止条件 / 预算 / 失败出口 | 文章只有轮数上限与模型自停，无验证器；本站更严 |
| session jsonl + 坏轮回滚 | 第 2 站状态核查、第 5 站记忆生命周期 | 单文件 append-only 最简实现；本站强调 schema 一致性 |
| 容器 / 注册表 / 审批 / pipeline | 第 3 站 Hooks 与 fail-closed、工具注解不是权限边界 | 教学级分层；审批不是权限边界 |
| 上下文压缩 | 第 2 站上下文预算与双载体压缩 | 12000/2000 是 demo 默认；缺摘要可信度校验 |
| MCP | 第 3 站 MCP 与 CLI/MCP/SKILL 三层 | 把 MCP 降为「工具在另一进程」+ 完整小 server |
| subagent | 第 6 站多角色、共享上下文与 handoff | 「subagent 即工具」：独立 session、system prompt、注册表 |

建议：列为第 3、4 站课后延伸「照着写一遍」，不新增来源编号、不改讲义锚点/题库/提示词；将来引用只引机制段，保留「demo 未开源、无评测」边界。【推】

## 5. 对账用户态 harness（只读）

| 维度 | 文章 opencode2 | 用户态 harness v0.10 | 判断 |
|---|---|---|---|
| 形态 | TS CLI + `--serve` + Web 控制台 | Python 单 CLI（boot/intent/forge/tool/exp/sync/doctor/finish）+ ctx.py + 规则/经验/工具 | 不同物种：它管模型循环，你管流程规矩 |
| 单一真相 | 会话 jsonl 是 messages 唯一来源 | `.ctx` 账本（state / intent / 冻结块 / checkpoint / handoff）在磁盘 | 同方向；可借坏轮检测查 resume 对半截意图单【推】 |
| 工具错误 | `error: ...` + available 列表，不抛异常 | 工具脚本以非零退出与报错文本回传 | 一致；把「错误带可选路径」写进工具约定【推】 |
| 审批 | `requiresApproval` → `askSerially`，拒绝原因回给模型 | RULES 第 4 条 + ctx.py offload/verify 的 `--approved` | 有闸门但非统一帧；拒绝也回原因值得抄【推】 |
| 压缩 | 12000/2000 + 配对保护 + compacted 事件 | state.md 字符预算、分块预算、offload 落盘 | 用字符预算与冻结块，不引 LLM 摘要 |
| 取消 / MCP | per-turn 取消；stdio MCP 客户端 | intent --amend 变更记录；无 MCP | 都不需要照搬 |
| subagent | 同进程子 loop，独立上下文，depth 1 | dispatch.py（只给 scope）+ review 独立上下文 | 本质同为「只让最终产物过边界」 |
| 循环保护 | maxRounds=5 | ctx.py loop：2 次提示、3 次停（退出码 5/6） | 已覆盖 |
| 观测 | `[round n/max]`、`[tool]` 行 | verify 证据、checkpoint、装配快照 | 可借「每轮打印轮次」到派发单模板【推】 |

不借：agent loop、SSE 解析、MCP 客户端、LLM 摘要压缩、会话 jsonl——属于平台层。【推】

## 6. 对账主工程与场景工程

- **主工程（求职数据与问答平台）**：QA 引擎已有 `MAX_ROUNDS=4` 与同参数重复调用两级告警（warn@2、stop@3），工具未知时返回 `{"ok": false, "error": "未知工具：…", "available": sorted(TOOLS)}`，与文章「错误回给模型并附可选列表」同构，对账一致，无需改动。【验】
- **场景工程（3D 历史沉浸式场景）**：无 LLM agent loop，无交集，不写映射、不引入。【推】

## 7. 可借清单（按性价比）

| 级别 | 机制 | 落点（用户态 harness） | 验收断言 |
|---|---|---|---|
| P1 | 错误信息统一带「可选路径 / 可用项」 | dispatch / review 报错文案与工具约定 | 构造未知子命令或不存在的 id，文本含 available 列表 |
| P1 | 坏轮检测与回滚（按 id 销账） | ctx.py resume / handoff 对半截意图单的处置 | 构造半截 intent，resume 能判定并给回滚提示 |
| P2 | 显式审批返回体 + 拒绝原因 | ctx.py offload / verify 的 `--approved` | 未批准时返回原因与下一步，不只非零退出码 |
| P2 | 每轮打印轮次 / 工具行 | dispatch 派发单模板 | 回报含轮次与工具调用行 |
| 不借 | agent loop、SSE、MCP、压缩器、会话存储 | — | 属于平台层 |

## 8. 未验证与边界

- 未拿到 demo 源码：无外链、GitHub 检索无果；细节判断来自文章片段与截图，无法实跑核对 400 与 token 数。
- MCP 只核对 2025-06-18 存档页，未逐条比对 2026-07-28 差异；OpenAI `stream_options` 来自 API 参考检索快照，未实发请求。
- 未独立核验：content-type 缺即 400、Bearer 少空格即 401、中文 1 token / 英文 4 字符的估算误差。
- 用户态 harness 只读命令面与规则文件，未跑自测；文章是教学向博客，不作产品性能或选型证据。

## 9. 复现线索

原文链接见文首；MCP 规范 2025-06-18 三页、npm `@modelcontextprotocol/sdk@1.32.3`、GitHub API `repos/deepseek-ai/deepseek-harness`、TokenHub 混元与 DeepSeek 思考模式文档；结构化证据见同目录 `evidence.json`。

---
作者：池鱼cy · 让AI更会用AI