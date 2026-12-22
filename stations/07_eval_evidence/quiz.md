# 第 7 站诊断题

共 5 题。第 4 题是“先预测再运行”题。

## S7-Q1（单选）

关于 Agent 评测的四层观测（Turn / Session / Trace / Outcome），下列理解正确的是：

A. 只要看最终答案对不对就够了，中间过程不重要
B. Turn 看单次调用、Session 看一轮多步是否收敛、Trace 看完整步骤链与工具/错误/成本、Outcome 看最终产物是否达标；只看 Outcome 无法定位责任
C. Trace 只用于调试，不能作为评测证据
D. Session 和 Outcome 是同一个东西

## S7-Q2（单选）

某任务单次成功率为 2/3，独立重复 3 次。`pass@3` 与 `pass^3` 分别是多少、含义是什么？

A. 都是 (2/3)^3 ≈ 0.30，含义相同
B. `pass@3` = 8/27 ≈ 0.30（至少一次成功），`pass^3` = 2/3 ≈ 0.67（全成功）
C. `pass@3` = 1 - (1/3)^3 = 26/27 ≈ 0.96（三次至少一次成功），`pass^3` = (2/3)^3 = 8/27 ≈ 0.30（三次连续全部成功）
D. `pass@3` = 2/3，`pass^3` = 1

## S7-Q3（单选）

一份评测报告写：“判据阈值和题集已在跑之前预注册并冻结，评审时隐去版本标签；先过无证据/反例 trap 硬门禁，再计算加权分。”这套做法主要防的是什么？

A. 防模型调用超时
B. 防跑完改阈值、看标签打分与平均分稀释硬门禁；保证分数可比、可复算
C. 防向量维度不一致
D. 让评测分数一定变高

## S7-Q4（先预测再运行）

不运行代码，先预测 `stations/07_eval_evidence/repro/mini_eval.py` 的输出：

1. 50 条黄金集四类来源各多少条？Rubric 四项权重是多少？
2. 系统 A（流畅但缺证据/踩 trap）与 B（证据齐全但部分错）的 `naive_mean`、`gated_mean`、`gate_failed_items` 分别约是多少？`ranking_naive` 与 `ranking_gated` 是否一致？
3. `pass_metrics_demo` 的 `pass_at_N` 与 `pass_caret_N` 是多少？
4. `repeat_scores` 的均值、最好值、极差是多少？`headline_uses` 是什么？
5. 改权重 0.40→0.50 后 `ruler_freeze.drift_detected` 是什么？

写完再运行：

```powershell
python -X utf8 stations/07_eval_evidence/repro/mini_eval.py
python -X utf8 stations/07_eval_evidence/repro/mini_eval.py --selftest
```

与 `repro/expected.txt` 对照，并回答：为什么“无证据不给过程分”必须写成硬门禁，而不能只靠加权平均？

## S7-Q5（单选）

Hello-Agents 第 12 章介绍了 BFCL（工具调用）、GAIA（通用助手）两类第三方基准，以及 LLM Judge / Win Rate 的自动评估。关于能否把它们的榜单分数直接写成本平台复现的验收结论，正确的是：

A. 可以，只要把榜单第一名的分数抄进报告，注明来源即可
B. 不行，本平台没有下载数据集、没有调用模型跑分，榜单数字不能当成自己的实测；能借的是判分机制：工具调用按结构匹配、通用任务分层并用准精确匹配、LLM Judge 与 Win Rate 只作辅助且需人工复核
C. 可以，LLM Judge 给出的分数是客观事实，不需要人工复核
D. 不行，因为第三方基准没有任何参考价值，应当完全忽略

---

## 答案与解析

- **S7-Q1：B**。四层观测各管一段，只看 Outcome 无法定位责任。来源：R02 `:288-387`（线索）、S11、S15。
- **S7-Q2：C**。`pass@3` 是三次至少一次成功：`1 - (1/3)^3 = 26/27 ≈ 0.96`；`pass^3` 是三次连续全部成功：`(2/3)^3 = 8/27 ≈ 0.30`。混淆二者是后测一票否决项。对应误区 M16；来源：S12。
- **S7-Q3：B**。预注册、盲法、硬门禁与冻结用于防事后改尺子、标签偏置和平均分稀释门禁，保证可复算。来源：`REF:docs/reviews/任务级评测基线_冻结与回归对账.md:47-91`；S12。
- **S7-Q4 参考预测**：来源分布 `expert=13, expanded=13, production=12, badcase=12`；权重 `correctness 0.40, evidence 0.25, process 0.20, format 0.15`；A `naive_mean=0.8736, gated_mean=0.7786, gate_failed_items=8, trap_hits=1`，B `naive_mean=0.8635, gated_mean=0.8635, gate_failed_items=0, trap_hits=0`；`ranking_naive=[A_fluent, B_evidence]`，`ranking_gated=[B_evidence, A_fluent]` 发生翻转；`pass_at_N=0.8`、`pass_caret_N=0.4`；`repeat_scores` 均值 82.8、最好 91、极差 19，`headline_uses="mean"`；权重改动后 `drift_detected=true`（指纹 `9d101580cdc979f9` → `0439c71af70e5d66`）。硬门禁原因：加权平均允许“证据分高”补偿“无证据/踩 trap”，无证据的过程分就会变成可交易项；硬门禁把无证据与踩反例直接归零，校准后处理也必须保持 0→0。对应误区 M17；来源：`stations/07_eval_evidence/repro/mini_eval.py`、`REF:matcher/calibration.py:67-70`。

- **S7-Q5：B**。未运行的榜单不是自己的证据；可吸收的是判分机制，LLM Judge 与 Win Rate 属辅助尺子，需防偏见并保留人工复核。对应 `docs/coverage-gap.md` 的 G9。来源：S79；`docs/chapter12/第十二章 智能体性能评估.md:65,73,905,1925-1929,2717`。

---

作者：池鱼cy · 让AI更会用AI
