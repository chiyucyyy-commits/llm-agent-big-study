# 第 2 站诊断题

共 4 题。第 2 题是“先预测再运行”题。

## S2-Q1（单选）

某团队把上下文窗口升级到 100 万 token，主张“不再需要 RAG”。最准确的评价是：

A. 对，窗口足够大就能把所有东西塞进去，检索没有价值
B. 窗口决定容量，RAG/检索决定该放什么、是否可引用、来源时效与成本；长上下文不自动解决这些问题
C. 对，只要把 temperature 设为 0 就不会漏信息
D. 只对了一半：长窗口能替代切块，因此切块不再重要

## S2-Q2（先预测再运行）

不运行代码，先预测 `stations/02_context_rag/repro/mini_rag.py` 的输出：

1. `q1`（“Kubernetes 容器 学历 实习 政策”）下，BM25 第一、dense 第一、hybrid 前三分别是谁？
2. `q2`（“Java-17 后端”）下，BM25 与 dense 的第一是谁？
3. 冲突样例 `intern_degree` 的裁决结果是什么？增量更新时为何 `reembed_count` 是 7？

写完后运行：

```powershell
<local-python>\Python310\python.exe -X utf8 stations/02_context_rag/repro/mini_rag.py
<local-python>\Python310\python.exe -X utf8 stations/02_context_rag/repro/mini_rag.py --selftest
```

对照 `repro/expected.txt`，并解释 RRF 为什么能把两路不同的第一名合成一个新的排序。

## S2-Q3（单选）

在 参考项目 的同类岗位调研里，出现“同城异技能”相似度 86.5 高于“同岗异地”82.3。这说明：

A. 余弦相似度越高越应该直接作为匹配分
B. 只要把阈值调低就能修复
C. 语义相似度适合召回，但不等同于细粒度条件满足；硬约束应分层处理
D. 向量检索完全无用，应全部改成 BM25

## S2-Q4（单选）

关于 RAG 项目的成本，下列说法最符合本站观点的是：

A. 主要成本在向量库，索引建成后几乎不用维护
B. 只要换更贵的嵌入模型，知识质量就自然提高
C. 检索调用次数决定一切，整理知识库是前期一次性小事
D. 主要成本在知识整理、来源分层与冲突显式化、切块与持续维护；坏知识进库后检索越快错得越广

---

## 答案与解析

- **S2-Q1：B**。长窗口解决容量，不解决该放什么、时效、冲突、引用与每轮成本。对应误区 M04；来源 S17、S09。
- **S2-Q2 参考预测**：`q1` BM25 第一是 `policy_2025`，dense 第一是 `job_101`，hybrid 前三为 `job_101, policy_2025, guide_k8s`；`q2` 两路第一都是 `job_102`；冲突裁决为 `policy_2026`；增量更新 `reembed_count=7`（嵌入维度从 4 变为 5，旧向量维度不符强制重嵌）。RRF 按排名累加 `1/(60+rank)`，不要求两路原始分可比，因此把在各路都靠前的文档顶到前面。来源：`stations/02_context_rag/repro/mini_rag.py`、`JC:rag/retriever.py:24-45`。
- **S2-Q3：C**。语义相似度不等于硬约束满足；对应误区 M05；来源：`JC:docs/reviews/语义相似度反向_文献与竞品调研_2026-09-21.md:30-55`。
- **S2-Q4：D**。知识库成本在整理不在检索；对应误区 M06；来源：S17、`JC:rag/preprocess.py:54-182`。