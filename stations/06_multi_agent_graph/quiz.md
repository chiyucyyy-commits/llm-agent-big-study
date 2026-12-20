# 第 6 站诊断题

共 4 题。第 4 题是“先预测再运行”题。

## S6-Q1（单选）

团队为了“更准”，把一个单 Agent 拆成 12 个角色互相讨论，结果延迟和 token 翻了几倍，错误仍无人负责。最符合本站观点的诊断是：

A. 角色越多一定越准，只是预算不够
B. 多角色会增加 token、延迟与上下文漂移；只有分工带来可归因、权限分离与独立复核时才值得
C. 应该把 12 个角色再拆成 24 个
D. 多 Agent 本质上就是并行采样取多数

## S6-Q2（单选）

参考项目 的 `peer_digest` 设置 `PEER_CLIP=600`，主要目的是：

A. 提升模型的 temperature
B. 把阶段一三角色结论裁剪后再交给复核官，防止同侪摘要 token 爆炸
C. 让复核官看不到同侪结论，保持独立
D. 把三个角色合并成一个角色以减少调用次数

## S6-Q3（单选）

四个角色都基于同一份 JD、同一份画像、同一个模型，最后都说“匹配”。下列判断最准确的是：

A. 四个角色一致，结论一定可靠
B. 只要投票比例超过 3:1 就可以免检
C. 同源上下文里的“一致”可能是同一种偏差；还需要独立证据、确定性冲突检测与不同权限
D. 应该让模型自己判断它们是否真的一致

## S6-Q4（先预测再运行）

不运行代码，先预测 `stations/06_multi_agent_graph/repro/mini_graph.py` 的输出：

1. 阶段一三角色共多少字符？复核官实际收到多少字符？为什么？
2. `detected_conflicts` 有几条？哪两个角色相反？
3. `final_artifact.verdict` 与规则裁判 `judge.score` 是什么？为什么？
4. `captured_graph` 的 `self_score_trend` 与 `judge_score_trend` 分别怎样？它说明什么病？

写完再运行：

```powershell
<local-python>\Python310\python.exe -X utf8 stations/06_multi_agent_graph/repro/mini_graph.py
<local-python>\Python310\python.exe -X utf8 stations/06_multi_agent_graph/repro/mini_graph.py --selftest
```

与 `repro/expected.txt` 对照，再对照 `JC:ai/orchestrator.py:43,60-109,341-430`，说出生产实现与教学复现的两点差异。

---

## 答案与解析

- **S6-Q1：B**。角色多会增加成本与漂移；多角色价值在可归因、权限分离与独立复核。对应误区 M14；来源 S07、S08、S18。
- **S6-Q2：B**。`PEER_CLIP=600` 裁剪阶段一结论，防复核阶段 token 爆炸。来源：`JC:ai/orchestrator.py:43,134-143`。
- **S6-Q3：C**。同源一致可能是同一种偏差；对应误区 M15；来源：`JC:ai/orchestrator.py:60-109`、S18。
- **S6-Q4 参考预测**：阶段一共 1870 字符，复核官收到 1800 字符（每个角色截到 600 字符）；`detected_conflicts` 1 条，`hr_analyst` 正面 vs `tech_interviewer` 负面；`verdict=hold_pending_evidence`，`judge.score=0`，因为复核官认为存在关键冲突且缺 `candidate.python` 证据，规则裁判按硬门禁拒绝；`captured_graph` 的 `self_score_trend=[86,92,98]` 上升，`judge_score_trend=[0,0,0]`，诊断 `generator_self_grading_without_evidence`，即生成者自评自嗨、无证据不给分。生产实现差异示例：① 参考项目 的 `detect_role_conflicts` 只比较复核官与阶段一多数及算法争议，不检测阶段一内部两两冲突；② 生产 `peer_digest` 按角色依次取前缀摘录并带中文角色名，复现简化了格式。来源：`stations/06_multi_agent_graph/repro/mini_graph.py`、`JC:ai/orchestrator.py:43,60-109,134-143,341-430`。