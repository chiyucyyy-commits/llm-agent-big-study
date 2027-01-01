# 学完头部教程，来这验一验（课程对照与验收映射）

> 定位：不替代头部教程，而是作为**低门槛 × 高严格度的「第二关」验收层**——把「看懂了」落到离线复现、失败样本与 Rubric 硬门禁上。竞品结构信息截至 2027-01-01 快照，不复制上游代码。

## 1. 四套头部课程 ↔ 本站十站 ↔ 验收入口（12 项映射）

| # | 头部教程章节 / 单元 | 对应本站站次 | 核心检验点（看懂 ≠ 真会） | 验收入口 |
|---|---|---|---|---|
| 1 | [hello-agents](https://github.com/datawhalechina/hello-agents) 第 1–3 章（大模型与基础范式） | [第 0 站](../stations/00_baseline/讲义.md) / [第 1 站](../stations/01_prompt/讲义.md) | `temperature=0` 边界、Prompt 契约与拒答对照 | [S0 诊断题](../stations/00_baseline/quiz.md) · [S1 诊断题](../stations/01_prompt/quiz.md) |
| 2 | hello-agents 第 4 章（ReAct / Plan-and-Solve / Reflection） | [第 4 站](../stations/04_loop_harness/讲义.md) | 停止条件、预算、上下文重置与错误级联 | [S4 诊断题](../stations/04_loop_harness/quiz.md) |
| 3 | hello-agents 第 7 章（自研框架与工具系统） | [第 3 站](../stations/03_tools_interfaces/讲义.md) / [第 9 站](../stations/09_capstone/讲义.md) | Schema 校验、幂等、超时与**公开靶子计算器实测** | [S3 诊断题](../stations/03_tools_interfaces/quiz.md) · [综合实战 Rubric](../eval/rubric_capstone.md) |
| 4 | hello-agents 第 8 章（记忆与检索） | [第 2 站](../stations/02_context_rag/讲义.md) / [第 5 站](../stations/05_memory_state/讲义.md) | BM25/向量/RRF 冲突显式化、记忆准入与人工升格 | [S2 诊断题](../stations/02_context_rag/quiz.md) · [S5 诊断题](../stations/05_memory_state/quiz.md) |
| 5 | hello-agents 第 9–10 章（上下文工程与 MCP/A2A） | [第 2 站](../stations/02_context_rag/讲义.md) / [第 3 站](../stations/03_tools_interfaces/讲义.md) | 前缀缓存清扫、CLI/MCP/SKILL 三层分工 | [S2 诊断题](../stations/02_context_rag/quiz.md) · [S3 诊断题](../stations/03_tools_interfaces/quiz.md) |
| 6 | hello-agents 第 12 章（智能体评测） | [第 7 站](../stations/07_eval_evidence/讲义.md) | `pass@N` vs `pass^N`、硬门禁先于平均分、冻结对账 | [S7 诊断题](../stations/07_eval_evidence/quiz.md) |
| 7 | [Microsoft AI Agents for Beginners](https://github.com/microsoft/ai-agents-for-beginners) 课程 1–4（架构、框架、设计模式、工具） | [第 0 站](../stations/00_baseline/讲义.md) / [第 3 站](../stations/03_tools_interfaces/讲义.md) | 脱离框架手写带审计与重试的最小 tool loop | [S3 诊断题](../stations/03_tools_interfaces/quiz.md) |
| 8 | Microsoft 课程 5–10（RAG、可信、规划、多智能体、元认知） | [第 2 站](../stations/02_context_rag/讲义.md) / [第 4 站](../stations/04_loop_harness/讲义.md) / [第 6 站](../stations/06_multi_agent_graph/讲义.md) | 生成/评测/判定三权分立，防自评自嗨 | [S6 诊断题](../stations/06_multi_agent_graph/quiz.md) |
| 9 | [Hugging Face Agents Course](https://github.com/huggingface/agents-course) Unit 1–2（核心原理与框架对比） | [第 3 站](../stations/03_tools_interfaces/讲义.md) / [第 8 站](../stations/08_frameworks_finetune/讲义.md) | 固定版本重写 smolagents / LangGraph 核心循环 | [S8 诊断题](../stations/08_frameworks_finetune/quiz.md) |
| 10 | HF Agents Course Unit 3–4 & Bonus（RAG、评测、最终项目） | [第 7 站](../stations/07_eval_evidence/讲义.md) / [第 9 站](../stations/09_capstone/讲义.md) | 可复现基线、RCA 归因与 5 条硬门禁 | [综合实战 Rubric](../eval/rubric_capstone.md) |
| 11 | [李博杰《深入理解 AI Agent》](https://github.com/bojieli/ai-agent-book) 前半部（模型原理、Prompt、检索与工具） | [第 0–3 站](../stations/00_baseline/讲义.md) | 契约化输入输出、冲突保留与最小离线复现 | [前测卷](../eval/pre_test.md) |
| 12 | 李博杰《深入理解 AI Agent》后半部（规划、记忆、多 Agent、评估与安全） | [第 4–7 站](../stations/04_loop_harness/讲义.md) | 三文件防自动升格、红线拦截与证据链复核 | [后测卷](../eval/post_test.md) |

## 2. 公开靶子实测入口（不复制上游代码）

本站第 9 站提供针对 `hello-agents` 第 7 章计算器工具（固定 commit `8e7cfaac`）的离线契约评测器，读者在本地自行拉取上游单文件即可对账，无需 API Key：

```bash
python -X utf8 stations/09_capstone/repro/calc_bench.py --selftest
```

完整拉取与评测流程见 [第 9 站讲义](../stations/09_capstone/讲义.md) §7；推荐先跑 [前测说明与画像读法](./pre-test-guide.md) 定位薄弱站，再按上表定向补课。
