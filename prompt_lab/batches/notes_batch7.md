# 第七批大厂 Agent 工程实践盘点（B7，2026-12-23）

对应台账：`data/intake_ledger.json` 的 `B7` 批次（共 11 项）。详细调研、REA 拆解与三项目对账见 本批调研报告与同目录的 REA 拆解。

## 一、逐项清单与核验状态

| ID | 材料 | 类型 | 核验状态 | 处置 | 落点 / 说明 |
|---|---|---|---|---|---|
| B7-01 | W01 腾讯 WorkBuddy：个人长尾信息订阅（论文编辑部） | article | verified | source_registration / filed | 本批调研报告、同目录证据 JSON |
| B7-02 | W02 腾讯 WeClaw：从 Prompt 到 Agent Runtime | article | verified | source_registration / filed | 同上（上下文四层、五抽象、留出集实验） |
| B7-03 | W03 小红书：推荐系统 Agent 实践·潮汐计算 | article | verified | source_registration / filed | 同上（冻结、幂等任务号、调度算法） |
| B7-04 | W04 小红书 RednoteMT：文化有效性 | article | verified | source_registration / filed | 同上（arXiv:2612.06874 已核） |
| B7-05 | W05 MiniMax：EDA Agent 评测、RL 与国产 EDA | article | verified | source_registration / filed | 同上（arXiv:2609.33356、chipfirstexam.ai 已核） |
| B7-06 | W06 淘宝闪购：AI 时代语义平台 | article | verified | source_registration / filed | 同上（apache/ossie 仓库已核） |
| B7-07 | W07 百度 APP：Skill 自进化实践 | article | verified | source_registration / filed | 同上（arXiv:2507.19457、2605.23904 已核） |
| B7-08 | W08 腾讯云：Agent 误删代码库复盘 | article | verified | source_registration / filed | 同上（Git for Windows 2.54 行为有旁证） |
| B7-09 | W09 腾讯：微信 Harness 实践（动态 MLP 视角） | article | verified | source_registration / filed | 同上（arXiv:2602.01219、2611.07554 已核） |
| B7-10 | W10 OpenCloudOS systop：单文件持续性能剖析 | article | verified | source_registration / filed | 同上（仓库 README 与中文使用指南已核） |
| B7-11 | W11 字节跳动：OpenViking SuperAgent | article | verified | source_registration / filed | 同上（GitHub 43,484 star 与官方文档已核） |

## 二、关键闭环说明

- **来源编号**：本批 11 项未占用来源清单新编号（来源清单已 40,313 B，接近 40,960 B 预算）；在调研包内用 W01–W11 编号互引，并逐篇给出原文链接；一手论文与仓库在 同目录证据 JSON 中单列。
- **提示词库不变**：本批没有改写 `prompt_lab/prompts.json` 的 64 条提示词，也不新增题库与讲义锚点；术语与机制先沉淀在调研包。
- **结构与证据**：同目录证据 JSON 共 32 条，覆盖 11 篇与 8 项一手回源，以及 2 条对账结论（主工程、场景工程）。
- **REA 拆解**：同目录 REA 拆解按 L1–L6 六层拆 11 个系统，并列出 10 条跨系统不变量与反向清单。

---

作者：池鱼cy · 让AI更会用AI