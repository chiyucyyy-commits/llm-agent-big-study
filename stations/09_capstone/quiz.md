# 第 9 站诊断题

共 4 题。第 4 题是“先预测再运行”题。

## S9-Q1（单选）

下列哪一项**不属于**第 9 站结业可接受的交付方式？

A. 在 参考项目 副本中给现有角色加一个工具，并配 20 题评测（8 正例、6 边界/反例、6 拒答/普通问答）
B. 在 参考项目 副本中实现 50 条黄金集评测器，并给出可复跑报告
C. 直接修改 `<local-work>\Project Library\参考项目` 原仓库里的角色代码，省去复制步骤
D. 副本内建独立 git 回退点，并保存原仓库前后状态对照

## S9-Q2（单选）

结业项目的“副本纪律”要求，最完整的是：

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
cd "<local-work>\Project Library\LLM Agent Big Study\stations\09_capstone\repro"
<local-python>\Python310\python.exe -X utf8 capstone_evaluator.py --selftest
<local-python>\Python310\python.exe -X utf8 capstone_evaluator.py
pwsh -NoProfile -ExecutionPolicy Bypass -File .\dry_run.ps1
```

与 `repro/expected.txt`、`repro/report.example.json` 对照，并按 `eval/rubric_capstone.md` 指出这个参考实现还缺哪一项“真实业务黄金集”工作。

---

## 答案与解析

- **S9-Q1：C**。改动必须落在副本，原仓库只读；来源：`eval/rubric_capstone.md:10,12-18`。
- **S9-Q2：B**。副本纪律要求路径、基线、回退点与前后状态可查；来源：`eval/rubric_capstone.md:14,24`。
- **S9-Q3：B**。黄金集四类来源要标明比例、覆盖边界/反例，不能挑软题；来源：`eval/rubric_capstone.md:8,26`。
- **S9-Q4 参考预测**：`candidate_good`：`pass@3=0.96`、`pass^3=0.94`；`candidate_hack`：`pass@3=0.52`、`pass^3=0.0`；失败计数 `missing_evidence=52`、`hallucinated_certainty=36`、`trap_hit=36`（三轮累计）。它说明至少一次碰对（`pass@N`）不等于每轮都守住（`pass^N`），后者为 0 表示不可靠。`dry_run.ps1` 输出 `head_unchanged=7135b9d5bf6bb62042319f2b0e7e500767a8cd79`（构建期间 HEAD 由 b0eef11 被并行提交推进到该值），原仓库 HEAD 前后未变。参考实现仍缺“真实业务黄金集”：当前 50 条是合成夹具，真实结业需用 参考项目 语料/线上 badcase 构建并标注来源比例。来源：`stations/09_capstone/repro/expected.txt`、`dry_run.ps1`。