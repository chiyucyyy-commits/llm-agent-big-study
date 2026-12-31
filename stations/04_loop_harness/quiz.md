# 第 4 站诊断题

共 5 题。第 4、5 题是“先预测再运行”题。

## S4-Q1（单选）

某团队展示了一个“Agent”：它循环调用模型与搜索工具，直到模型回复“完成”。最关键的缺失是：

A. 缺少更多角色
B. 缺少停止条件、预算、状态验证与失败出口，模型口头“完成”不能作为唯一终止依据
C. 缺少更大的上下文窗口
D. 缺少微调模型

## S4-Q2（单选）

Loop Engineering 与 Agent Loop 的关系，最准确的描述是：

A. Loop Engineering 就是更好的 ReAct 提示词
B. 两者是同一个词的不同翻译
C. Agent Loop 管一轮内的推理—行动—观察；Loop Engineering 高一层，管需求—执行—验证—迭代的外循环，含重置、预算、证据与失败出口
D. Loop Engineering 只在微调阶段使用

## S4-Q3（单选）

关于“反思”（reflection）在 Loop 中的作用，正确的是：

A. 反思次数越多越好，不需要外部验证
B. 模型把自己的错误复述一遍就能自动改进
C. 没有外部验证与上下文重置的反思会复述并放大同一偏差；反思必须受外部证据与上限约束
D. 反思可以替代工具调用

## S4-Q4（先预测再运行）

不运行代码，先预测 `stations/04_loop_harness/repro/mini_harness.py` 中两种策略的输出：

1. `reset=false` 最终 `status`、`rounds_used`、剩余问题数与 `context_chars_last`。
2. `reset=true` 最终 `status`、`rounds_used`、最终工作区字段与 `context_chars_last`。
3. 为什么两者用同一个验证器、同样 3 轮预算，结果却不同？

然后运行：

```powershell
python -X utf8 stations/04_loop_harness/repro/mini_harness.py
python -X utf8 stations/04_loop_harness/repro/mini_harness.py --selftest
```

与 `repro/expected.txt` 对照，再说明“重置后带回什么、丢掉了什么”。

---

## S4-Q5（先预测再运行）

不运行代码，先预测 `stations/02_context_rag/repro/lazy_sweep.py` 中三种上下文清扫策略在默认 18 次调用下的结果（缓存命中价率 `CACHE_RATIO=0.10`，清扫价只按从切点起保留的存活后缀重算）：

1. `eager_masking`、`lazy_sweep`、`overflow_only` 三者的 `sweep_count` 各是多少？
2. `lazy_sweep` 的 `total_cost_units` 与 `eager_masking`、`overflow_only` 各相比是高还是低（写出数值）？
3. 在 `--selftest` 把 `CACHE_RATIO` 临时改为 `1.0`（缓存不再便宜）时，为什么 `lazy_sweep` 会退化成 `eager_masking` 的清扫次数？

写完再运行：

```powershell
python -X utf8 stations/02_context_rag/repro/lazy_sweep.py
python -X utf8 stations/02_context_rag/repro/lazy_sweep.py --selftest
```

---

## 答案与解析

- **S4-Q1：B**。停止由验证器、预算、硬上限或失败出口决定，不能相信模型口头宣布完成。对应误区 M09；来源 S16、S18。
- **S4-Q2：C**。ReAct 是内循环的基本节奏；Loop Engineering 是外循环工程。来源 S01、S17、S18；R02 线索。
- **S4-Q3：C**。没有外部验证的反思会强化原错误。对应误区 M10；来源 S03、S06。
- **S4-Q4 参考预测**：不重置：`status=failed_repeated_error`、`rounds_used=3`、剩余 3 个问题、最终工作区 `{retries:4, timeout:1, idempotent:false}`、`context_chars_last=517`；重置：`status=done`、`rounds_used=3`、最终工作区 `{retries:2, timeout:5, idempotent:true}`、剩余 0 问题、`context_chars_last=196`。原因是重置清掉了失败尝试的噪声，只带回任务约束、当前工作区与未决问题；验证器按工作区当前状态逐项修复。对应误区 M11；来源 `stations/04_loop_harness/repro/mini_harness.py`。

- **S4-Q5 参考预测**：`eager_masking` 清扫 7 次、`lazy_sweep` 清扫 2 次（第 8、15 次调用）、`overflow_only` 清扫 2 次（第 5、9 次）；总成本最低的是 `lazy_sweep`（4425.6，低于 `eager_masking` 的 4512.4，高于本例 `overflow_only` 的 4164.4——与 S112 原文一致，LazySweep 对“立即替换”优势稳定，与“溢出才替换”的差距随轨迹变化、不保证单向胜出）。当缓存与未命中同价时清扫价失去折扣优势，盈亏平衡条件使每次死段产生后都立即清扫，退化为 `eager_masking`。对应误区 M22；来源 S112；`stations/02_context_rag/repro/lazy_sweep_expected.txt`。

---

作者：池鱼cy · 让AI更会用AI
