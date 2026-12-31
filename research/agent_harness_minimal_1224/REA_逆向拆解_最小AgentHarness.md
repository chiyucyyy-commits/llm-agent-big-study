# REA 逆向拆解：最小 Agent Harness（opencode2 教学实现）

> 六层：L1 表层 → L2 结构层 → L3 机制层 → L4 边界层 → L5 原理层 → L6 迁移层。拆文章描述的系统，不是可运行二进制；常量按正文与截图（【文】），规范核对（【验】），推断（【推】）。

## L1 表层

腾讯技术工程 2026-12-24 教学长文：参考 DeepSeek Harness，用 TypeScript 从一次 LLM HTTP 请求写到流式、工具、持久化、对外服务、压缩、MCP、subagent 的最小实现；边界能省则省。【文】

## L2 结构层

`CLI（repl/serve/yes）` → `chat()（fetch + SSE）` → `messages 装配` → `agent loop（≤maxRounds，并行调用）` → `工具系统（容器→注册表→审批→pipeline）` → `session jsonl`；旁挂 `压缩（12000/2000）`、`MCP 客户端（Client + StdioClientTransport）`、`subagent（子 registry/session/loop）`、`stdio NDJSON 服务`。【文】

## L3 机制层

- 消息：tools 用 JSON Schema；toolCalls 带 id，回填 assistant(`tool_calls`) + tool(`tool_call_id`)；maxRounds=5；并行 `Promise.all` 后逐条回填。【文】
- SSE：`stream: true` + `stream_options.include_usage: true`；`parseSse` 重拼跨分片；`[DONE]` 结束；`delta.content` / `delta.reasoning_content` 分流。【文】【验】
- 取消与会话：per-turn AbortController；`turn_cancelled` 截回轮首；事件含 user_message / assistant_message / tool_result / turn_cancelled / max_rounds_reached / compacted；文件是 messages 唯一来源；恢复用 `findIncompleteRound`（Set 记 pending id）检测坏轮并回退。【文】
- 工具系统：容器管依赖与拓扑排序、`builtin.*` 命名空间；注册表管名字/重名/JSON/schema/超时；错误一律 `error: ...` 字符串（未知工具列 available）；审批 `requiresApproval` → `askSerially`，拒绝原因回模型；pipeline 五步。【文】
- 压缩：>12000 tokens 触发、尾部留 2000；`estimateTokens`（CJK 1 字=1，其余 4 字符=1 向上取整）；system 占第 0 位；从后往前累加；切点拆对则前移；摘要提示词禁止调工具；`compacted` 事件恢复时 `splice` 为一条 user 摘要。【文】
- MCP：`mcp.json`（command/args/toolCallTimeoutMs 5000）；server 四法 initialize（protocolVersion 2025-06-18、capabilities.tools、serverInfo、instructions）/ notifications/cancelled / tools list / tools call（content[]+isError）；客户端 `Client` + `StdioClientTransport` → `listTools` → 注册表（`mcp__demo__*`）→ `callTool`；instructions 进 system prompt；MCP 超时先于注册表。【文】【验】
- subagent：工具 run 起 childRegistry + childSystemPrompt + child session 的 `runAgentLoop`，只回最终文本；`depth=1/1`、子 agent 免审批；主 session 只见一条 tool_result。【文】

## L4 边界层

- 未做：长期记忆、评测、权限分级；无沙箱、重试/退避、限流、并发锁、schema 迁移、测试、公开仓库。【文】
- 审批是演示阀门（`--yes`、子 agent 免审批），不是安全边界；压缩无质量校验；token 是估算；只做 stdio MCP 与单机 jsonl。【文/推】

## L5 原理层

1. 消息是唯一契约：session、取消、恢复、压缩都保住 tool_calls ↔ tool 按 id 成对。
2. 单一真相在磁盘：append-only 日志是 messages 唯一来源。
3. 错误是数据不是异常：工具失败返回字符串，循环不中断。
4. 工具元数据就是提示词：命名空间、描述、available 列表影响模型选择。
5. 压缩 = 尾部原文 + 前缀摘要，不拆对、禁调工具；子代理 = 上下文隔离，只让最终文本过边界；思考不回填。

## L6 迁移层

- 本站：当第 3 站（tool_calls 回填、错误分类、MCP）、第 4 站（loop、maxRounds、取消）、第 6 站（subagent 隔离）的「手搓一遍」路线；文章无验证器与评测，不替代本站停止条件与失败出口。【推】
- 用户态 harness：搬三条纪律（错误带可选路径、单源账本 + 半截回滚、审批/取消显式返回体）；不搬 loop、SSE、MCP 客户端、压缩、会话存储。【推】
- 最小样板：`chat()` → 一轮工具回填 → jsonl 事件源与坏轮回滚 → 未知工具列 available 的错误函数；<200 行，先不碰 MCP 与压缩。【推】