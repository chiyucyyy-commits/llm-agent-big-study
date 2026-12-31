# Qoder 视频 Agent 文章调研包（2026-12-24）

阿里技术《Qoder 工程实践：视频 AI 正站在 Coding Agent 曾经的十字路口》全文深读（7 节、7,706 token，2 次分页读完，未截断），回源 FrontierCutBench（arXiv 2612.29424 摘要、HTML 榜单与 Table 2）、Qoder Cloud Agents 文档与 Session 数据结构、npm `qca-sdk` 示例、QCA 更新日志、HyperFrames 仓库、LinkUTM 演示片仓库、Qoder Video 扩展公开报道；并与本站第 3/4/6/7 站、用户态 harness、主工程与场景工程逐项对账。

| 文件 | 内容 |
|---|---|
| `调研报告_Qoder视频Agent工程实践.md` | 逐节拆解、回源核对、边界、对账本站与用户态 harness、可借清单 |
| `REA_逆向拆解_Qoder视频Agent.md` | L1–L6 六层拆解 |
| `evidence.json` | 结构化证据（claim / confidence / authority / source / location / status） |

- 证据等级：【验】一手论文/文档/仓库/数据页；【文】文章正文口径；【推】本文推断。
- 边界：Qoder 自测（15.5 秒 8,709、77 帧、27 帧、14 vs 15）无第三方复现；规模与 SLA 为厂商自报；不新增来源编号；不写本机路径与项目专名。