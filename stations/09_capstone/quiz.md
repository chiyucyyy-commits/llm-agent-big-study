# 第 9 站诊断题

共 5 题。第 4、5 题是“先预测再运行”题。

## S9-Q1（单选）

下列哪一项**不属于**第 9 站综合实战可接受的交付方式？

A. 在参考项目副本中给现有角色加一个工具，并配 20 题评测（8 正例、6 边界/反例、6 拒答/普通问答）
B. 在参考项目副本中实现 50 条黄金集评测器，并给出可复跑报告
C. 直接修改参考项目原仓库里的角色代码，省去复制步骤
D. 副本内建独立 git 回退点，并保存原仓库前后状态对照

## S9-Q2（单选）

综合实战项目的“副本纪律”要求，最完整的是：

A. 只要最后把改错的文件改回来就行，不需要记录
B. 原仓库只读；副本路径、起点 commit、回退标签清楚；开始/结束保存原仓库 HEAD 与状态快照，报告有可复跑命令
C. 可以把原仓库 `.git` 删掉重建
D. 直接 `git add -A && git commit` 到原仓库，再 `git revert` 就安全

## S9-Q3（单选）

某同学提交 50 条黄金集：49 条来自“专家设计”，1 条来自“线上真实”，全是简单查询题，没有反例。最合理的评审意见是：

A. 数量满 50 就通过，来源不重要
B. 来源分布不透明且严重偏科，缺少扩展、线上真实、badcase 回流与 trap/反例，容易过拟合软题
C. 只要 `pass@N` 高就说明评测器好
D. 应该把题集删到 10 条方便维护

## S9-Q4（先预测再运行）

不运行代码，先预测 `stations/09_capstone/repro/capstone_evaluator.py` 在合成夹具上的结果：

1. `candidate_good` 与 `candidate_hack` 的 `pass@3`、`pass^3` 分别是多少？
2. `candidate_hack` 的失败计数主要来自哪些门禁（`missing_evidence`、`trap_hit`、`hallucinated_certainty`）？
3. 为什么它体现了 `pass@N` 与 `pass^N` 的区别？
4. 运行 `dry_run.ps1` 后原仓库 HEAD 是否保持不变？

预测后运行：

```powershell
cd stations\09_capstone\repro
python -X utf8 capstone_evaluator.py --selftest
python -X utf8 capstone_evaluator.py
pwsh -NoProfile -ExecutionPolicy Bypass -File .\dry_run.ps1
```

与 `repro/expected.txt`、`repro/report.example.json` 对照，并按 `eval/rubric_capstone.md` 指出这个参考实现还缺哪一项“真实业务黄金集”工作。

---

## S9-Q5（先预测再运行）

不运行代码，先预测 `stations/07_eval_evidence/repro/eval_contract_portability.py` 中“同一批任务、只换执行契约”的实验输出：

1. `proxy_prompt_visible` 下的模型排序是什么？换到 `target_harness_a` 与 `target_harness_b` 后，模型顺序相对 proxy 的逆序对数分别是多少（共 6 对）？
2. skill 暴露配置在 proxy 与 `target_harness_b` 下的赢家各是什么？把 proxy 赢家搬到 `target_b` 的 regret 是多少？
3. 升沉通道为 `none`、`board`、`operator_tool` 时的 `silent_finish_count` 各是多少？

写完再运行：

```powershell
python -X utf8 stations/07_eval_evidence/repro/eval_contract_portability.py
python -X utf8 stations/07_eval_evidence/repro/eval_contract_portability.py --selftest
```

---

## 答案与解析

- **S9-Q1：C**。改动必须落在副本，原仓库只读；来源：`eval/rubric_capstone.md:10,12-18`。
- **S9-Q2：B**。副本纪律要求路径、基线、回退点与前后状态可查；来源：`eval/rubric_capstone.md:14,24`。
- **S9-Q3：B**。黄金集四类来源要标明比例、覆盖边界/反例，不能挑软题；来源：`eval/rubric_capstone.md:8,26`。
- **S9-Q4 参考预测**：`candidate_good`：`pass@3=0.96`、`pass^3=0.94`；`candidate_hack`：`pass@3=0.52`、`pass^3=0.0`；失败计数 `missing_evidence=52`、`hallucinated_certainty=36`、`trap_hit=36`（三轮累计）。它说明至少一次碰对（`pass@N`）不等于每轮都守住（`pass^N`），后者为 0 表示不可靠。`dry_run.ps1` 输出 `head_unchanged=true` 且前后一致，原仓库 HEAD 前后未变。参考实现仍缺“真实业务黄金集”：当前 50 条是合成夹具，真实业务的综合实战需用 真实项目语料/线上 badcase 构建并标注来源比例。来源：`stations/09_capstone/repro/expected.txt`、`dry_run.ps1`。

- **S9-Q5 参考预测**：proxy 排序为 `["M1", "M2", "M3", "M4"]`；相对 proxy 的逆序对在 `target_harness_a` 为 3/6（Kendall tau=0.0），在 `target_harness_b` 为 5/6（Kendall tau=-0.6667）；skill 暴露赢家 proxy 为 列表 `Shortlist`，`target_harness_b` 为 列表 `FullPool`，把 proxy 选择搬到 `target_b` 的 regret 为 `0.2`；升沉通道 `none`、`board`、`operator_tool` 的 `silent_finish_count` 分别为 7、6、1。解释：Prompt 可见的离线契约只是完整运行契约的代理（proxy），模型相对强弱与配置结论都可能不随环境迁移；验收要在目标契约上复核，并为升沉配专用通道。对应误区 M25；来源 S111、S117，`stations/07_eval_evidence/repro/eval_contract_portability_expected.txt`。

---

作者：池鱼cy · 让AI更会用AI
