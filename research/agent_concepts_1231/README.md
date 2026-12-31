# 核心概念补全与全文回源调研包

本调研包针对“相关概念讲解不够全面、只有名词缺少机制与数字口径”的问题，围绕**上下文工程与记忆演化、工具规模化与代码接口、提示注入纵深防御、Harness 工程与 Codex 循环、多代理边界、奖励黑客与评测校准**六个方向，回源全文深读 **47 篇一手文献**（编号 S129–S175，已全部登记进[来源清单](../../docs/sources.md)），并把核验后的机制补进词典、概念图谱、十站讲义、人类概念速通与一份自包含的概念精讲长文。

## 文件清单

| 文件 | 内容 |
|---|---|
| [47 篇一手文献深读与核心概念补全调研报告](./调研报告_核心概念补全与全文回源.md) | 12 条总判断、47 篇全文回源总表与入库编号（B9-01–B9-47）、18 条回源纠偏表、七组跨篇张力与统一机制、离线复算结果与十站落点对账 |
| [核心概念机制的 REA 六层拆解](./REA_逆向拆解_核心概念机制.md) | 六大机制簇按 L1 表层 → L2 结构 → L3 机制 → L4 边界 → L5 原理 → L6 迁移做六层拆解，附反向反模式清单与最小原语骨架 |
| [结构化证据合同](./evidence.json) | 49 条机器可读证据条目（`id/claim/confidence/authority/source/status` 字段合同）+ 离线复算自检记录 |
| [核心概念机制离线复算脚本](./repro_concept_mechanisms.py) | 纯标准库、零第三方依赖、离线可跑：`--selftest` 断言全部不变量与数值，直接运行打印 6 组复算结果 JSON |

## 配套落地的学习正文（非本目录内，供顺读）

- [《核心概念精讲》](../../docs/agent-concepts-deep-dive.md)：内嵌进单页阅读器的自包含机制长文（41 章正文 + 4 节安全专章 + 选型表 + 32 个精准新术语速查）。
- [《术语与概念词典》](../../docs/concept-glossary.md)：保持 280 条与岗位提及快照不变，深化了其中 87 条重点词条的 `elaboration` 与 `source`，清除了 20 处“岗位语料中该词……”式零信息尾句。
- 概念图谱：由 42 节点 / 102 关系扩充到 **60 节点 / 141 关系**（新增 C43–C60 共 18 个概念簇，全部归在原有 9 个领域内）。
- 十站讲义各增一节带数字与出处的“外部一手补充”小节；5 篇人类概念速通各增一个折叠进阶块；速记卡由 18 张增至 **28 张**。

## 证据口径

- **【文】**：原文或论文自报口径。本包在引用百分比与分数时保留样本范围、候选数、子集划分、裁判器与训练集差异等限定，不用相对提升冒充百分点差。
- **【验】**：本地离线脚本实测输出（本包 `repro_concept_mechanisms.py` 默认运行与 `--selftest` 均实测退出码 0）。模拟验证的是机制本身的结构或概率规律，不冒充商业模型 API 跑分。
- **【推】**：跨多篇一手文献归纳的工程判断。
- **【缺】**：原文未给出或只存在于二手转述的预设数据；本包专门整理了一张 18 行的纠偏表标明未采信的网传数字（见调研报告第 3 节）。

## 47 篇来源与入库台账编号对照

`B9-xx` 为仓库材料入库台账批次 `B9` 的条目编号，每条落点指向本包调研报告与对应来源编号 `S129`–`S175`。

| 台账 ID | 来源编号 | 篇目与机构 | 发布 / 版本 | 全文状态 |
|---|---|---|---|---|
| B9-01 | S129 | Manus（Yichao 'Peak' Ji）, *Context Engineering for AI Agents: Lessons from Building Manus* | 2025-07-18 | full |
| B9-02 | S130 | Drew Breunig, *How Long Contexts Fail* | 2025-06-22 | full |
| B9-03 | S131 | Drew Breunig, *How to Fix Your Context* | 2025-06-26 | full |
| B9-04 | S132 | The LangChain Team, *Context Engineering* | 2025-07-02 | full |
| B9-05 | S133 | Qizheng Zhang 等, *Agentic Context Engineering*（ACE） | arXiv:2510.04618v3 | full（arXiv HTML） |
| B9-06 | S134 | Mirac Suzgun 等, *Dynamic Cheatsheet* | arXiv:2504.07952v1 | full（arXiv HTML） |
| B9-07 | S135 | Harrison Chase（LangChain）, *Deep Agents* 与 DeepAgents 官方文档 | 2025-07-30 / living doc | full（博客与官方文档） |
| B9-08 | S136 | Walden Yan（Cognition）, *Don’t Build Multi-Agents* | 2025-06-12 | full |
| B9-09 | S137 | Walden Yan（Cognition）, *Multi-Agents: What’s Actually Working* | 2026-04-22 | full |
| B9-10 | S138 | Jediah Katz（Cursor）, *Dynamic context discovery* | 2026-01-06 | full |
| B9-11 | S139 | Anthropic（Bin Wu 等）, *Introducing advanced tool use on the Claude Developer Platform* | 2025-11-24 | full（最终 `/research/` URL） |
| B9-12 | S140 | Anthropic（Adam Jones、Conor Kelly）, *Code execution with MCP: Building more efficient agents* | living（工程文章） | full（最终 `/research/` URL） |
| B9-13 | S141 | Cloudflare（Matt Carey）, *Code Mode: give agents an entire API in 1,000 tokens* | living（工程文章） | full |
| B9-14 | S142 | Cloudflare, *Code Mode: The better way to use MCP* | living（工程文章） | full |
| B9-15 | S143 | Luca Beurer-Kellner 等, *Design Patterns for Securing LLM Agents against Prompt Injections* 及 Willison 导读 | arXiv:2506.08837v3 / 2025-06-13 | full（论文 HTML 与博客） |
| B9-16 | S144 | Simon Willison, *The lethal trifecta for AI agents* | 2025-06-16 | full |
| B9-17 | S145 | Edoardo Debenedetti 等, *Defeating Prompt Injections by Design*（CaMeL） | arXiv:2503.18813v2 | full（arXiv HTML） |
| B9-18 | S146 | Anthropic 官方文档, *Context editing* | living doc | full |
| B9-19 | S147 | Anthropic 官方文档, *Memory tool* | living doc | full |
| B9-20 | S148 | Anthropic 官方文档, *Compaction* | living doc | full |
| B9-21 | S149 | Ryan Lopopolo（OpenAI）, *Harness engineering: leveraging Codex in an agent-first world* | 2026-02-11 | full（官网 HTML 与图 alt 核对） |
| B9-22 | S150 | Michael Bolin（OpenAI）, *Unrolling the Codex agent loop* | 2026-01-23 | full（官网 HTML 代码块保留） |
| B9-23 | S151 | Mikaela Grace 等（Anthropic）, *Demystifying evals for AI agents* | 2026-01-09 | full（最终 `/research/` URL） |
| B9-24 | S152 | Alistair Gray（Stripe）, *Minions: Stripe’s one-shot, end-to-end coding agents* | 2026-02-09 | full（官方 HTML 与 Markdown） |
| B9-25 | S153 | Alistair Gray（Stripe）, *Minions... Part 2* | 2026-02-19 | full（官方 HTML 与 Markdown） |
| B9-26 | S154 | Armin Ronacher, *Tools: Code Is All You Need* | 2025-07-03 | full |
| B9-27 | S155 | Armin Ronacher, *Your MCP Doesn’t Need 30 Tools: It Needs Code* | 2025-08-18 | full |
| B9-28 | S156 | Armin Ronacher, *Skills vs Dynamic MCP Loadouts* | 2025-12-13 | full |
| B9-29 | S157 | Armin Ronacher, *Agent Design Is Still Hard* | 2025-11-21 | full |
| B9-30 | S158 | Chip Huyen, *Agents*（《AI Engineering》公开版） | 2025-01-07 | full |
| B9-31 | S159 | Lilian Weng, *LLM Powered Autonomous Agents* | 2023-06-23 | full |
| B9-32 | S160 | Lilian Weng, *Reward Hacking in Reinforcement Learning* | 2024-11-28 | full |
| B9-33 | S161 | Hunter Lightman 等（OpenAI）, *Let’s Verify Step by Step* | arXiv:2305.20050v1 | full（arXiv 摘要 + ar5iv 全文镜像交叉核对） |
| B9-34 | S162 | Shunyu Yao 等, *Tree of Thoughts* | arXiv:2305.10601v2 | full（摘要与核心指标页核对） |
| B9-35 | S163 | Denny Zhou 等, *Least-to-Most Prompting* | arXiv:2205.10625v3 | full（摘要与版本历史核对） |
| B9-36 | S164 | Maciej Besta 等, *Graph of Thoughts* | arXiv:2308.09687v4 | full（摘要与版本历史核对） |
| B9-37 | S165 | Birgitta Böckeler, *Context Engineering for Coding Agents* | 2026-02-05 | full |
| B9-38 | S166 | Hamel Husain, *Your AI Product Needs Evals* | 2024-03-29 | full |
| B9-39 | S167 | Hamel Husain, *Using LLM-as-a-Judge For Evaluation: A Complete Guide* | 2024-10-29（改 2026-09-01） | full |
| B9-40 | S168 | Hamel Husain、Shreya Shankar, *Why is “error analysis” so important in AI evals...* | 2025-06-27 | full |
| B9-41 | S169 | Anthropic 官方文档, *Tool use with prompt caching* | living doc | full |
| B9-42 | S170 | Anthropic 官方文档, *Claude Code memory management* | living doc | full |
| B9-43 | S171 | Anthropic 官方文档, *Tool search tool* | living doc | full |
| B9-44 | S172 | Anthropic 官方文档, *Programmatic tool calling* | living doc | full |
| B9-45 | S173 | Hamel Husain, *A Field Guide to Rapidly Improving AI Products* | 2025-03-24 | full |
| B9-46 | S174 | Hamel Husain 等, *What is the best approach for generating synthetic data?* | 2025-06-01 | full |
| B9-47 | S175 | Drew Breunig, *The State of Context Engineering*（AGNTCon 演讲修订稿） | 2026-10-24 | full |

## 离线复算运行方法

在仓库根目录执行（Python 3.10+，纯标准库）：

```bash
python -X utf8 research/agent_concepts_1231/repro_concept_mechanisms.py --selftest
python -X utf8 research/agent_concepts_1231/repro_concept_mechanisms.py
```

`--selftest` 通过后输出 `{"selftest": "ok"}`；不带参数打印 6 组机制复算 JSON（前缀缓存与工具遮蔽、原子束配对与哈希指针卸载、ACE 增量合并对照、来源标签策略闸与三要素布尔空间、pass 指标与试验相关性、单步 95% 复合衰减）。

---

作者：池鱼cy · 让AI更会用AI
