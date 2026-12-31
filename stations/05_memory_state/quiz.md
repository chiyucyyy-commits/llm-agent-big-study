# 第 5 站诊断题

共 5 题。第 4 题是“先预测再运行”题。

## S5-Q1（单选）

关于 AGENTS、MEMORY、USER 三个文件，最准确的分工是：

A. 三者可以互换，都是为了记更多偏好
B. AGENTS 是主动规则（每次必须遵守）、MEMORY 是被动经验（按需检索）、USER 是用户判断偏好；升格需人工并可回滚
C. AGENTS 存聊天记录，MEMORY 存工具日志，USER 存 API Key
D. MEMORY 由模型自动升格为 AGENTS 才叫“自主学习”

## S5-Q2（单选）

某 Agent 把每次会话的全部聊天记录原样追加到 MEMORY 文件，认为“记住越多越聪明”。主要问题是：

A. 没有问题，上下文窗口足够大
B. 记忆需要准入、证据、敏感检查、检索、遗忘与冲突处理；无限追加会造成上下文熵增与错误旧口径回流
C. 只需要把 temperature 调成 0
D. 应该改成每天自动升格成 AGENTS

## S5-Q3（单选）

模型从对话中推断“用户可能偏好大厂”，想写入正式记忆。最合规的做法是：

A. 模型觉得重要就直接写入正式记忆
B. 让模型自己确认一下再写入
C. 无证据或模型推断只能留在候选并标记，不能直接确认；需人工确认有用户原话证据的候选
D. 写进 AGENTS 成为永久规则

## S5-Q4（先预测再运行）

不运行代码，先预测 `stations/05_memory_state/repro/memory_lifecycle.py` 的结果：

1. `c1`（偏好远程）经 `model` 确认与经 `human` 确认分别是什么结果？
2. `c2`（无证据）、`c3`（含手机号）候选状态是什么？
3. `c4`（偏好线下）确认后，`conflicts` 有几条？第 5 天检索返回哪些记忆、谁被排除？
4. 模型请求升格 `c4` 到 AGENTS 与人工带 `rp-001` 升格分别成功吗？restore 后规则数是多少？

写完再运行：

```powershell
python -X utf8 stations/05_memory_state/repro/memory_lifecycle.py
python -X utf8 stations/05_memory_state/repro/memory_lifecycle.py --selftest
```

与 `repro/expected.txt` 对照，并解释：为什么模型不能自己把 MEMORY 升格成 AGENTS？

## S5-Q5（单选）

某团队只用“给记忆库提问、看最终回答准确率”来验收记忆系统，且入库前按文本字符串去重。按 HaluMem（S113）与发生次数契约（S115），这种验收漏掉了什么？

A. 什么都没有漏，问答准确率就是唯一正确的指标
B. 漏掉了抽取、更新、问答三段各自的责任（尤其是更新遗漏与假记忆抵抗 FMR）；而且按文本去重会把不同 occurrence 的相同发言合并丢失，按宿主重放合并又会制造多余副本
C. 只要换成向量数据库，抽取和更新就不会出错
D. 应该把 agent 自己的推断也当作高置信事实直接更新记忆

---

## 答案与解析

- **S5-Q1：B**。三文件分别承担主动规则、被动经验、用户判断偏好；升格必须人工并留回滚点。来源：R02 `:111-134`；`REF:ai/memory_candidates.py:122-242`。
- **S5-Q2：B**。无限追加会导致上下文熵增、旧口径回流与隐私风险；对应误区 M12；来源：S04、S05、`REF:ai/memory.py:15-206`。
- **S5-Q3：C**。无证据的模型推断只能留在候选或拒绝，不能直接确认或升格；来源：`REF:ai/memory_candidates.py:122-242`、`REF:ai/memory.py:15-206`。
- **S5-Q4 参考预测**：`c1_model_confirm` 为 `{"ok": false, "reason": "human_only"}`，`c1_human_confirm` 为 `{"ok": true, "memory_id": "c1"}`；`c2`、`c3` 均为 `rejected`（原因 `no_evidence`、`sensitive_blocked`）；`conflicts` 为 1 条（slot `work_mode`，旧 `c1` 远程 → 新 `c4` 线下，`c1` 标 `superseded`）；第 5 天检索返回 `c4`（0.4767）与 `c5`（0.4411），`c1` 不出现；模型升格返回 `human_only` 失败，人工升格成功并生成 `rp-001`，restore 后 `rule_count=0`。模型不能自升格：升格改变未来所有会话的主动规则，影响面不可逆，必须由人确认并留回滚点。对应误区 M13；来源：`stations/05_memory_state/repro/memory_lifecycle.py`。
- **S5-Q5：B**。S113 把幻觉拆到抽取（Recall/Target P/FMR）、更新（C/H/O）与问答（C/H/O）：论文实验中多数系统抽取 Recall 低于 60%、准确率低于 62%，长对话更新遗漏率高达 82%–98%，单看端到端问答或低幻觉率（样本几乎没进入更新阶段）会误判；S115 的 occurrence 契约规定重放不产生新行、相同文本的新 occurrence 不算重放。对应误区 M24；本平台复现 `stations/05_memory_state/repro/memory_ops_hallucination.py`，来源 S113、S115。

---

作者：池鱼cy · 让AI更会用AI
