# Agent 框架 TOP10 复核与 DeerFlow 拆解调研包（2026-12-24）

本包接续 2026-12-23 的 GitHub 开源 Agent 框架 TOP10 榜单核验：先用一手 API 复核榜单的 Star / 协议 / 归档状态，再对其中最同构的 DeerFlow 2.x（main @ 64c63b1，2026-12-23）做源码级拆解，并与本站第 8 站、主工程 QA、用户态 harness 逐项对照，给出可借机制与缺口清单。

## 文件

- `调研报告_Agent框架TOP10复核与DeerFlow拆解.md`：榜单复核表、可用性判定、DeerFlow 架构拆解（中间件链 / 上下文三层 / 子代理 / 技能 / 沙箱 / 记忆审批渠道）、与用户态 harness 的对照表、可借机制优先级与验收断言。
- `evidence.json`：证据条目（GitHub API 复核、LICENSE 原文、DeerFlow 源码 file:line、用户态 harness 命令面）。

## 用法与边界

- 证据等级：【验】一手代码 / API / 页面；【文】二手报道；【推】本文推断。
- 一手截点：GitHub REST API 与 PyPI JSON API 2026-12-24 00:30 前后（UTC+8）；DeerFlow 源码 main@64c63b1（2026-12-23）。
- 本包不新增来源编号（来源清单预算近上限），不写本机绝对路径与项目专名，不改讲义、题库与提示词。
- DeerFlow 只读源码与文档，未实跑：本地跑需要 Python 3.12+ 与 Docker / Node 22+，本机无 Docker。