# 第 8 站诊断题

共 5 题。第 4 题是“先预测再运行”题。

## S8-Q1（单选）

某团队用 LangGraph 搭了流程，线上仍把没有证据的结论判为通过。最可能的根因是：

A. 框架没有 checkpoint
B. 框架只接管状态图与执行控制流，不会替你验证证据；需要自己写验证节点、硬门禁与评测
C. 只要把框架升级到最新版就会自动校验事实
D. 应该立刻微调模型

## S8-Q2（单选）

关于 smolagents 与 LangGraph 的复现，下列说法正确的是：

A. smolagents 自动保证了工具调用参数合法且业务幂等
B. LangGraph 的 `recursion_limit` 只是装饰，不会阻止循环
C. 框架替我们做的是控制流与状态管理（循环、工具路由、checkpoint、递归上限）；代价是数据模型适配、依赖与调试链更长
D. 用了框架就不需要第 3、4 站手写 Harness

## S8-Q3（单选）

用户抱怨“Agent 回答里的校园招聘政策过期了”。按本站决策顺序，最先应该检查/修的是：

A. 直接微调模型写入最新政策
B. 换一个更大的上下文窗口
C. 把 temperature 调到 0
D. 检索覆盖、来源时效、上下文与工具；知识过时优先修 RAG/来源治理，而不是直接微调

## S8-Q4（先预测再运行）

不运行代码，先预测：

1. `smolagents_repro.py`：`model_calls`、`tools_exposed_to_model`、`steps` 数量、最终答案是否含“南昌”。
2. `langgraph_repro.py`：`stream_snapshots` 数量、最终 `llm_calls`、`tool_calls`、`checkpoint_threads` 数量、`recursion_limit_stop.error` 是什么。
3. 两个框架分别替我们做了什么、我们多付了什么？

预测后，在隔离环境中运行：

```powershell
cd stations\08_frameworks_finetune\repro
..\.venv\Scripts\python.exe -X utf8 smolagents_repro.py --selftest
..\.venv\Scripts\python.exe -X utf8 langgraph_repro.py --selftest
..\.venv\Scripts\python.exe -X utf8 smolagents_repro.py
..\.venv\Scripts\python.exe -X utf8 langgraph_repro.py
```

与 `smolagents_expected.txt`、`langgraph_expected.txt` 对照；再说明如果重新创建环境，应该怎样从 `requirements.lock.txt` 复现。

## S8-Q5（单选）

Freehand（S118，arXiv:2612.02442v2）在 Terminal-Bench 4 上观察到：同一批预置工作流与专用工具，在 3 个较低档模型上让第一方 Harness 比极简 Freehand 高 5.1–6.7 个百分点，而在前沿模型上顺序反转。正确理解是：

A. 所有模型都应该立即删掉全部规则、Hooks 和权限闸
B. 预置决策只在“它拦下的错误损失 > 它阻断的更优路径损失 + 重算/提示开销”时净收益为正；权限、资金精度、记录先于执行等不可逆语义应固定，具体策略工作流应按模型档位与实测弹性调整
C. Freehand 有完整沙箱，适合直接跑不可信代码
D. 预置越少永远越好，与模型能力无关

---

## 答案与解析

- **S8-Q1：B**。框架只接管控制流，不替你保证正确；对应误区 M18；来源 S22、S24、S25。
- **S8-Q2：C**。框架代做控制流与状态管理，额外成本是适配与依赖；来源：`stations/08_frameworks_finetune/repro/`、S24、S25。
- **S8-Q3：D**。知识过时先修检索与来源，不直接微调；对应误区 M18、后测 POST-17；来源：S09、S16、S17。
- **S8-Q4 参考预测**：smolagents：`model_calls=2`，`tools_exposed_to_model=["search_policy", "final_answer"]`，`steps=3`，最终答案含“南昌”（50 字符）；LangGraph：`stream_snapshots=4`，最终 `llm_calls=2`、`tool_calls=1`、`checkpoint_threads` 1 个（`demo-thread-1`），循环图触发 `GraphRecursionError`。代做：smolagents 组装提示/工具 schema、解析 tool_calls、写 ActionStep 记忆与终止；LangGraph 提供显式状态图、checkpointer、recursion_limit。多付：适配 `ChatMessage/ToolCall/TokenUsage`、依赖与日志对象、checkpoint 序列化成本、错误仍需自己处理。来源：`stations/08_frameworks_finetune/repro/smolagents_expected.txt`、`langgraph_expected.txt`。
- **S8-Q5：B**。S118 用能力×Harness 的差分（DiD）交互检验支持“拐杖到牢笼”（Claude 家族净反转 +13.7pp 等），但它仍是预印本作者团队的实验设置；Freehand 官方 README 明确标 Alpha、无内置沙箱（命令以用户权限直接运行）。S119 同时提醒不可回退语义（权限默认拒绝、金额精度、失败分类）要先于功能固化，S114 也给出“黑盒外挂式”给旧 Harness 降本的第三条路。对应误区 M23；来源 S118、S119、S114。

---

作者：池鱼cy · 让AI更会用AI
