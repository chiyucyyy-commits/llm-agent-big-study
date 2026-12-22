# 第五批材料盘点与归档（2026-12-22）

范围：用户 2026-12-22 口述的两条知识点，编号 `B5-01`、`B5-02`，登记在 `data/intake_ledger.json`，由 `tools/intake_check.py` 校验。本批只有文本，没有外部链接，不新增提示词条目，不影响 52 条与分类、来源、处置的数字口径。

## 一、判定规则与落点

沿用 `prompt_lab/notes/synthesis.md` 第九节与 `prompt_lab/batches/notes_batch3.md` 的判断：能直接复制给模型、有任务与输出形态的，写成六段式条目入 `library.md`；术语、原则、流程、经验短句，记进 `prompt_lab/notes/notes_ideas.md`。本批两条都是原则与经验，不是可复制的完整提示词，走笔记通道（`note_idea`），不建新条目。B5-01 与第 1 站 Prompt 契约的「格式」要素同向，另在 `stations/01_prompt/讲义.md` §2 补一条「长度」。

## 二、逐项清单

| ID | 材料（用户口述） | 判定 | 处置 | 落点 |
|---|---|---|---|---|
| B5-01 | 在提示词中明确期望的长度或格式，可以让回答更简洁 | 长度与格式属可检查的输出契约；库内已有同类写法（`CHAT-04` 不超过 3 句、`NOTE-17` 每条不超过三点、`CHAT-05` 给四问加字数上限）；与 `prompt_lab/notes/synthesis.md` 第七节「长度账」不是一回事 | 记入笔记 + 讲义补条 | `prompt_lab/notes/notes_ideas.md` 十四、`stations/01_prompt/讲义.md` §2 |
| B5-02 | 多接触各类精准名词能够更好的工作 | 名词是压缩后的概念与验收口径；与现有术语表、`research/agent_surface_and_rea/85个界面交互术语.md` 的「术语 + 行为 + 验收」用法、`prompt_lab/notes/notes_ideas.md` 十一的「术语反馈问句」同向 | 记入笔记 | `prompt_lab/notes/notes_ideas.md` 十四 |

## 三、去重与边界

- 两条均为用户口述的经验，不引外部来源，不标【验】；`prompt_lab/notes/notes_ideas.md` 原文检索 `长度`、`字数`、`精准名词` 均无命中，不是重复条目。
- 不新建 NOTE 条目：两条都没有任务输入与输出形态，硬编成条目会稀释提示词库。
- 未改 `prompts.json`、`library.md` 与台账 B4 的 48 项。

## 四、对数字口径的影响

无：提示词 52 条、8 类、42 条改写 / 3 条保留 / 7 条新增均不变；台账批次 4 → 5，登记条目 48 → 50。