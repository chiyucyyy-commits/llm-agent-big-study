# 第 0 站诊断题

共 5 题；建议先独立作答再看答案。第 3 题是“先预测再运行”题。

## S0-Q1（单选）

一次 LLM 调用的 `messages`、`system`、`temperature`、`max_tokens` 中，哪一项**不属于**调用方能直接控制的内容？

A. `system` 指令
B. `temperature` 采样参数
C. 模型权重与训练数据
D. `max_tokens` 输出上限

## S0-Q2（单选）

关于 `temperature=0`，下列说法正确的是：

A. 只要设为 0，同一输入在任何时间、任何模型版本上都会得到逐字相同的输出
B. 它能压低采样随机性，但不能冻结模型版本、服务端实现和上下文变化
C. 它会让输出 token 不计费
D. 它等价于关闭上下文窗口限制

## S0-Q3（先预测再运行）

不运行代码，先写下你的预测：在 `stations/00_baseline/repro/llm_call_anatomy.py` 的默认配置下，

1. `normal` 请求的 `prompt_tokens` 与 `available_for_output` 各是多少？
2. `over` 请求的 `fits` 与 `effective_max_output` 是什么？
3. `temperature=0` 与 `temperature=1.2`（不同 seed）的采样分支是否相同？

然后运行：

```powershell
python -X utf8 stations/00_baseline/repro/llm_call_anatomy.py
```

把输出与 `repro/expected.txt` 对照，写下不一致处的原因。

## S0-Q4（单选）

某供应商模型未登记在 `REF:ai/pricing.py` 的价目表中，`estimate_cost` 返回 `cost_est=0.0`、`priced=False`。下游预算检查最正确的处理是：

A. 直接当免费调用放行
B. 用模型名去在线搜索一个价格并自动写入价目表
C. 当作本地模型，跳过所有预算统计
D. 把“未定价”与零成本区分，标记未知并拒绝静默按 0 结算

## S0-Q5（单选）

五层骨架 Prompt → Context → Harness → Loop → Graph 中，Harness 层主要回答哪一组问题？

A. 这一次怎么说：指令、示例与输出契约怎么写
B. 模型知道什么：放哪些上下文、怎么做检索与压缩
C. 在什么环境里干、干完怎么验：工具注册与校验、状态机、预算、超时、上下文装配、审计与验证器
D. 用什么治理结构防止跑偏：谁判定、谁评测、谁生成

---

## 答案与解析

- **S0-Q1：C**。模型权重由提供方决定；调用方控制的是消息、系统指令、采样参数与最大输出等输入侧配置。对应讲义 §1。
- **S0-Q2：B**。`temperature=0` 只能压低采样随机性，不能冻结模型版本、服务端推理实现与上下文变化；对应误区 M01。来源：S16、S17、`REF:ai/client.py:250-267`。
- **S0-Q3 参考预测**：`normal` 的 `prompt_tokens=61`（其中 cached 32）、`available_for_output=31939`、`effective_max_output=500`、`fits=true`；`over` 的 `prompt_tokens=63070`、`fits=false`、`available_for_output=-31070`、`effective_max_output=0`；温度 0 输出“必须硕士”，`temperature=1.2` 在 seed=1 与 seed=2 分别走不同分支，说明采样随机性存在。解析以实跑输出为准；若预测与 `expected.txt` 不一致，回看讲义 §2–§3。
- **S0-Q4：D**。`priced=False` 表示未知成本，必须与零成本区分；对应本站失败样本 `failure.md` 的判断规则 1。
- **S0-Q5：C**。Harness 在模型之外，管“在什么环境里干、干完怎么验”的工程壳，覆盖工具注册与校验、状态机、预算、超时、重试、上下文装配、审计与验证器；A、B、D 分别对应 Prompt、Context、Graph。对应误区 M27；详见第 4 站 §3。来源：S16、S18。

---

作者：池鱼cy · 让AI更会用AI
