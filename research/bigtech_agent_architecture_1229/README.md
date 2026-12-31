# 三巨头 Agent 工程体系深度调研与 REA 逆向拆解包（2026-12-29）

本调研包对 **Anthropic（Claude）**、**OpenAI（Codex / Responses / Agents SDK）**、**Google（DeepMind / Gemini Interactions API / ADK 2.0 / A2A）** 三大厂商 2024-12 至 2026-12 的 20 份一手工程文章、官方 PDF、开源 SDK 源码与协议规范进行全文回源精读、跨厂路线对比、REA 六层逆向拆解与最小机制复现，并与本平台五层骨架（Prompt / Context / Harness / Loop / Graph）及十站讲义逐项对账。

| 文件 | 内容 |
|---|---|
| `调研报告_Claude_OpenAI_Google_Agent工程路线.md` | 20 份一手材料全量盘点、三厂演进脉络、10 维横向对比矩阵、术语规范与同名异义辨析、大厂共识与分歧、与本站十站对账及可落地改造清单 |
| `REA_逆向拆解_三巨头Agent体系.md` | L1 表层 → L2 结构层 → L3 机制层 → L4 边界层 → L5 原理层 → L6 迁移层六层拆解、跨厂 10 条硬不变量、反向清单与可执行最小样板 |
| `evidence.json` | 结构化证据台账（20 条核心事实、定量指标与源码行号锚点，含 `confidence`/`authority`/`source`/`location`/`status`） |
| [三巨头核心原语离线复现脚本](repro_bigtech_primitives.py) | 纯 Python 标准库、离线可跑的 4 项 2026 大厂核心原语最小复现（前缀缓存命中/失效、多 Agent 叙事转译、乐观并行/阻塞护栏与会话脱敏、解耦 Session/Harness 崩溃恢复与代码模式 MCP 渐进披露），带 `--selftest` |

## 证据口径与边界

- **证据标签**：`【验】` 一手页面/PDF/SDK 源码/官方 MCP 文档/本地复现实测；`【文】` 原文声明或自报基准数字（未在本机重跑）；`【推】` 基于一手证据的跨厂归纳或迁移推断；`【缺】` 原文未提供或本机未实测项。
- **采集说明**：20 份目标材料全部取得完整正文/源码（Anthropic 8 篇中 7 篇经 `r.jina.ai` 绕过前端渲染取回全文、1 篇直拉 HTML；OpenAI 34 页 PDF 直接提取全页文本、3 篇 2026 Codex/Harness 工程文直拉 HTML；`openai-agents-python`、`google/adk-python`、`a2aproject/A2A`、`anthropics/skills` 直拉 GitHub raw 源码；Google Interactions API 经官方 `gemini-api-docs` MCP 核验）。
- **边界**：大厂文章中的生产指标（如 TTFT 降幅、PR 吞吐、BrowseComp/SWE-bench/CORE-Bench 分数）均为原文口径，标 `【文】`；本包不替代站内十站正文的零依赖教学主线，只作生态对账与机制补强。

---

作者：池鱼cy · 让AI更会用AI
