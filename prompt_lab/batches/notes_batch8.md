# 第八批基座模型与空间智能调研盘点（B8，2026-12-23）

- 批次：B8（3 篇，W12–W14）
- 一手回源：arXiv:2612.37338 v1、arXiv:2610.04606 v2（ACM DOI 10.1145/3829341.3850009）、arXiv:2611.05984 v1；GitHub `LOGOS-Hub/LOGOS-v1.5`、`aHapBean/SimpleHC`；Hugging Face `LOGOS-Hub/LOGOSv1.5`、`LOGOSv1.5-Base`；清华新闻网与京东云稿（盲测分数/赛事规模）。
- 证据等级：【验】一手页面/论文原表核对；【文】文章或媒体自述；【推】本包推断。

## 一、逐项清单与核验状态

| 条目 | 标题 | 类型 | 核验 | 处置 / 状态 | 落点 |
|---|---|---|---|---|---|
| B8-01 | W12 阿里 LOGOS v1.5：科学语言与自然语言在同一基座中共存 | article | verified | source_registration / filed | 调研报告、REA 拆解、证据 JSON |
| B8-02 | W13 京东零售 XR 专访：稀疏视角 4DGS 换道夺冠（SIGGRAPH Asia 2026） | article | verified | source_registration / filed | 同上（arXiv:2610.04606、ACM DOI、清华新闻、京东云稿） |
| B8-03 | W14 小红书 Dots SimpleHC：Hyper-Connections 做减法 | article | verified | source_registration / filed | 同上（arXiv:2611.05984、GitHub 仓库） |

## 二、关键闭环说明

- **来源编号**：本批 3 项不占来源清单新编号（来源清单 40,313 B，已近 40,960 B 预算）；在调研包内用 W12–W14 互引，原文链接写在入库台账里，一手论文与仓库在证据 JSON 中单列。
- **文章与一手不一致（W12）**：文章称基座通用均分 83.21、差 1.71，并称代码 −3.61、指令遵循 −3.70；论文 Table 5 为 87.91 / 81.50（差 6.41），HumanEval 94.51→80.49、IFEval 86.14→73.75；文章把 CDR-H3 与 CDR-L3 标反（论文 57.52% / 80.65%）；MOF 起点 39.02% 是 Qwen3-8B 读数（论文 with/without NSC 为 41.58→53.39）。报告正文一律以论文为准。
- **取证边界**：公众号插图受防盗链限制未抓；W13 官方盲测 LPIPS 与六项加权名次来自京东云稿与清华新闻交叉，论文摘要确认两项 PSNR；W14 的 230B 为压力测试，不是完整验证。
- **提示词库不变**：本批不改提示词库、题库与讲义锚点；术语与机制先沉淀在调研包，后续讲义修订窗口再走锚点快照。
- **结构与证据**：同目录证据 JSON 共 23 条（22 条一手页面核验、1 条二手交叉），覆盖 LOGOS/4DGS/SimpleHC 与差异清单。
- **REA 拆解**：同目录 REA 拆解按 L1–L6 六层拆 3 个系统，附 8 条跨系统不变量与反向清单。

---

作者：池鱼cy · 让AI更会用AI