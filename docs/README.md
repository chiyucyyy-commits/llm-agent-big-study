# 文档索引与放置规则

项目级路线、来源、边界与审计文档集中在本目录；学习正文在各站目录，提示词库说明在 `prompt_lab/`。

## 核心导航

**先读三篇**：[能力终点](./capabilities.md) → [路线与对账](./roadmap.md) → [来源清单](./sources.md)。

| 文档 | 内容 |
|---|---|
| [能力终点](./capabilities.md) | 学完能做什么（5 条可观察行为）与前测、后测设计 |
| [路线与对账](./roadmap.md) | 10 站定位、外部 9 站基线与参考项目五层地图两次对账 |
| [外部生态调研](./external_landscape.md) | 大厂公开实践、GitHub 高热项目与教学网站对照 |
| [来源清单](./sources.md) | 一手来源编号、固定版本、行号与 `REF:` 定位规则 |
| [误区清单](./misconceptions.md) | 27 条常见误区及对应诊断题 |
| [术语与概念词典](./concept-glossary.md) | 280 条 LLM Agent 术语，按 L0–L8 九层分组：中英名、定义、阐述、易混、关联、来源、对应站点与岗位语料提及数 |
| [岗位招聘术语提及分析](./job-market-terms.md) | 11,238 条岗位（AI 相关 6,309 条）上的文档级提及统计、分层曲线、零提及清单与口径边界 |
| [跨项目与调研文章概念对账](./concept-reconciliation.md) | 39 条项目工程实践 + 59 条调研文章抽取与岗位语料的三源对账：一致区、岗位沉默区与待补面 |
| [已知不确定](./known_uncertainties.md) | 继承自参考项目调研的边界与未核实项 |
| [覆盖差距](./coverage-gap.md) | 对外部路线与框架文档的差距检查（G 系列缺口） |
| [开源发布参考原型对照](./open_source_prototypes.md) | 许可证、社区规范、README、网站外链、公开靶子与 CI 整改的原型出处、取舍与实测 |
| [外部生态与概念边界扩展](../research/agent_ecosystem_2026/外部生态与概念边界扩展调研.md) | 2026-12-23 论文、MCP 安全规范、GitHub 高热与社媒核验（含 X/小红书未达边界）|
| [手搓 Agent Harness 文章调研](../research/agent_harness_minimal_1224/调研报告_从0到1手搓AgentHarness.md) | 2026-12-24 全文深读《从 0 到 1 手搓一个 Agent Harness》：12 节逐节拆解、回源 MCP 规范与 SDK、与第 3/4/6 站对账 |
| [Qoder 视频 Agent 工程实践调研](../research/qoder_video_agent_1224/调研报告_Qoder视频Agent工程实践.md) | 2026-12-24 全文深读《Qoder 工程实践：视频 AI 正站在 Coding Agent 曾经的十字路口》：回源 FrontierCutBench 论文、QCA 文档与 HyperFrames 仓库，与第 3/4/6/7 站及用户态 harness 对账 |
| [DeltaScience v1.1 科研评测系统调研](../research/deltascience_v11_1224/调研报告_DeltaScience_v1.1.md) | 2026-12-24 全文深读深势科技《DeltaScience v1.1正式发布》：回源官方平台内嵌数据（13 套配置 × 120 题 × 5 轮）、15 个 Harbor 题包、v1.0 技术报告与 arXiv，复算均分 / CI / pass 指标 / 学科热力 / 退役清单 / 多模态表，与第 4/7 站及用户态 harness 对账 |
| [三巨头 Agent 工程路线与 REA 拆解](../research/bigtech_agent_architecture_1229/调研报告_Claude_OpenAI_Google_Agent工程路线.md) | 2026-12-29 全文回源 Anthropic / OpenAI / Google 20 份一手工程文、34 页 PDF、ADK 2.0 & Agents SDK 源码与 Interactions API / A2A 规范：10 维对比、同名异义词表、REA 六层拆解与 4 项离线原语复现 |
| [2026-12-30 五篇文章全文深读与回源](../research/five_articles_1230/调研报告_五篇文章全文深读与回源.md) | 2026-12-31 对 2026-12-30 五篇公众号文章（DataWorks DataAgent 可观测 / Kimi for Science / Agent 成本优化 / 腾讯云开发者年终盘点 / AI Infra 与内存墙）全文深读：34 条回源核验、四条共识 + 三条反证、十站与概念词典对账、REA 六层拆解与 1 处数字勘误 |
| [2026-12-31 两篇文章全文深读与回源](../research/geneloop_luoping_1231/调研报告_两篇文章全文深读与回源.md) | 2026-12-31 对机器之心 GeneLoop 效率自进化与 AI科技评论 罗平 GAIR 2026 演讲全文深读：56 行回源核验、52 条证据台账、六处口径纠偏（总 Token、两组视频案例、10 万小时 vs EgoWild 538.9 h、MM-Hand 成本等）、REA 六层拆解与离线复算 |

## 双轨入口

同一套知识点分两条轨道：人类轨道重直观、留白与正反馈；Agent 轨道重结构、契约与可验证性。

| 轨道 | 入口 | 内容 |
|---|---|---|
| 人类轨道 | [学习路线图](../human/00-roadmap.md) | 三条角色路线、5 篇概念速通（每篇 3 分钟）、2 个 5 分钟实验 |
| Agent 轨道 | [AGENTS（Agent 入口）](../AGENTS.md) | 读取顺序、能力清单、IO 契约、失败回退契约、基础自检集 |

## 审计与维护记录

- [仓库审计与精简报告（2026-12-22）](./audits/2026-12-22-repository-cleanup.md)：当日代码与前端精简快照；后续审计同目录，日期加英文短标题命名。
- 历史变更见根目录 [CHANGELOG](../CHANGELOG.md)。

## 文件该放哪里

| 类型 | 位置 | 约束 |
|---|---|---|
| 仓库入口与变更记录 | 根目录 `README.md`、`CHANGELOG.md`、`AGENTS.md` | 根目录 Markdown 白名单仅这三个；`AGENTS.md` 是 Agent 轨道入口，常驻规则合计 ≤ 2,048 B |
| 社区规范文件 | `.github/` | 行为准则、贡献指南、安全政策、Issue/PR 模板、工作流；GitHub 自动识别，不进阅读器 |
| 许可证与引用元数据 | 根目录 `LICENSE`、`LICENSE-CONTENT`、`CITATION.cff` | `LICENSE` 为代码 MIT 全文（供 GitHub 识别）；`LICENSE-CONTENT` 为讲义与文档 CC BY 4.0 全文；非 Markdown 不受根目录白名单限制 |
| 项目级正文与专题文档 | `docs/` | 中文标题或英文短横线文件名，需在 `tools/build_index.py` 的 `DOC_GROUPS` 登记 |
| 人类轨道（概念速通与教学实验） | `human/` | 路线图、5 篇概念、2 个实验；每篇 3–5 分钟读完，每篇接回十站讲义与对应 Agent 规范 |
| Agent 轨道（契约与自检） | `agent/` | 能力清单、IO 与错误回退契约、`basic-checks.jsonl`；规则简洁、命令式、可验证 |
| 最小可运行示例 | `examples/` | 纯标准库、离线可跑、带 `--selftest`；与对应实验互相链接 |
| 时点性审计报告 | 审计专题目录 | 文件名以日期开头，后接英文短标题，并标注快照日期 |
| 学习站讲义、复现与诊断题 | `stations/<站>/` | 固定五件套，不拆到其他目录 |
| 试卷、rubric 与评分脚本 | `eval/` | 改动判据或观察点须同步写入 `CHANGELOG.md` |
| 提示词正文与双语库 | `prompt_lab/prompts.json` | 唯一手改源；`library.md` 由 `build_library.py` 生成，不手改 |
| 非提示词思路与跨批归纳 | `prompt_lab/notes/` | 放长期可读的归纳文档 |
| 材料批次盘点与闭环过程稿 | `prompt_lab/batches/` | 原始分片放 `prompt_lab/shards/`，台账同步改 `data/intake_ledger.json` |
| 调研报告 | `research/` | 标明固定 commit 或访问日期，附证据文件 |
| 运行证据与快照 | `evidence/` | 冻结的预注册文件、脚本与运行日志不得回写 |
| 本机草稿、备份、聊天记录原始导出 | 本地 `.ctx/`（已忽略） | 不上传；密钥、Cookie、`.env`、微信导出文件禁止入库 |

`human/`、`agent/`、`examples/` 是双轨入口层，不拆十站五件套；十站正文与复现仍在 `stations/<站>/`。三条轨道共用同一套来源与证据标签，不另立第二真源。

## 提交前自检

```powershell
python -X utf8 tools/repo_hygiene_check.py --selftest
python -X utf8 tools/repo_hygiene_check.py
python -X utf8 tools/build_index.py
python -X utf8 tools/validate_platform.py
```
