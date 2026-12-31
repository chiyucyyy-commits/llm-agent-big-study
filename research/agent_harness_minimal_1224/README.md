# 手搓 Agent Harness 文章调研包（2026-12-24）

腾讯技术工程《从0到1手搓一个 Agent Harness》全文深读（12 节、8,582 token、23 张截图逐张核对，文章无外链仓库），回源 MCP 2025-06-18 规范与 `@modelcontextprotocol/sdk` 1.32.3、OpenAI 流式参数、DeepSeek Harness 仓库、混元 Hy4 flash；并与本站第 3/4/6 站、用户态 harness、主工程 QA 逐项对账。

| 文件 | 内容 |
|---|---|
| `调研报告_从0到1手搓AgentHarness.md` | 逐节拆解、回源核对、边界、本站/用户态 harness/主工程与场景工程对账、可借清单 |
| `REA_逆向拆解_最小AgentHarness.md` | L1–L6 六层拆解 |
| `evidence.json` | 结构化证据（claim / confidence / authority / source / location / status） |

- 证据等级：【验】一手页面/规范/API/SDK；【文】文章正文与截图；【推】本文推断。
- 边界：demo 无公开仓库，未实跑；不新增来源编号；不写本机路径与项目专名。