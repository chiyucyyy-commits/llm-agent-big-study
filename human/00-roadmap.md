# 学习路线图：先看自己站在哪，再选入口

> **预计耗时**：2 分钟 · **核心一句话**：这份手册不要求你从第一页读到最后一页。先按你的水平选一条路线，每走一小步都能跑一次、看到结果。

![学习路线：00 基线、01 Prompt、02 Context、03 工具、04 Loop、05 记忆、06 多智能体、07 评测、08 框架、09 综合实战](../assets/readme/stations.svg)

## 三条路线，选一条开始

| 你是 | 从这里开始 | 走完能得到 |
|---|---|---|
| 零基础小白 / 想先会用 | [概念 01](./01-concepts/01-agent-vs-chat.md) → 5 篇概念 → 实验 01、02 | 不再把 Agent 当“更聪明的聊天框”，知道每个环节在干什么 |
| 有编程基础的开发者 | [实验 01](./02-tutorials/01-hello-agent.md) → [第 0 站](../stations/00_baseline/讲义.md) → 第 1–4 站 | 从 if-else 思维切换到“模型请求、系统执行、外部验证” |
| Agent / Harness 读取 | [AGENTS.md](../AGENTS.md) → [能力清单](../agent/capabilities/reasoning.md) → [基础自检集](../agent/evals/basic-checks.jsonl) | 拿到能力边界、输入输出契约、失败回退规则与可检查用例 |

## 怎么读才不会半途而废？（3 条防劝退建议）

1. **每次只啃 1 小块（3–8 分钟）**：概念速通每篇 3 分钟，十站讲义先看每站顶部的「15 秒先看懂：这站解决什么翻车？」和「3 句话带走主线」，有兴趣再展开细节。
2. **先看直觉，再查证据**：如果你在网页阅读器（`index.html`）里看十站讲义，右上角可以切到 **「专注」模式**——先把 `【文】【推】【验】` 标签、源码 `REF:` 行号和来源尾注收起来，读顺主线后再切回「证据」核对出处。
3. **每学完一篇，立刻做 10 秒自检或跑一行命令**：只看不动最容易走神；猜一次输出再跑一遍，比连读三篇印象深得多。
- 想深挖某个概念背后的硬机制与真实实验数字（比如工具为什么多了反而变笨、上下文压缩怎么丢细节），随手查 [核心概念精讲](../docs/agent-concepts-deep-dive.md) 对应章节，不用通读。

## 零基础小白的路线（约 1 小时）

1. **5 篇概念速通**（每篇约 3 分钟）：[Agent 与对话模型](./01-concepts/01-agent-vs-chat.md) → [Context 不是 Prompt](./01-concepts/02-context-engineering.md) → [Tool Use](./01-concepts/03-tool-use.md) → [Memory 与 State](./01-concepts/04-memory-and-state.md) → [Harness 与闭环验证](./01-concepts/05-harness-and-eval.md)。
2. **两个 5 分钟实验**：[实验 01 · 最小可用 Agent](./02-tutorials/01-hello-agent.md)、[实验 02 · 工具调用与错误处理](./02-tutorials/02-tool-calling.md)。
3. **正式入站**：做 [前测](../eval/pre_test.md) 找到薄弱站，再从 [第 0 站](../stations/00_baseline/讲义.md) 按“五件套”顺序走完十站（每站学法见 [README](../README.md)）。

## 有编程基础开发者的路线

传统编程是“写死步骤，一定执行”；LLM Agent 是“模型提请求，外部系统校验执行，再把结果交回去”。先换这个脑筋，再学工具与循环。

- 先读 [概念 02](./01-concepts/02-context-engineering.md)、[概念 03](./01-concepts/03-tool-use.md)、[概念 05](./01-concepts/05-harness-and-eval.md)，对照自己写过的 if-else 流程。
- 跑 [实验 01](./02-tutorials/01-hello-agent.md) 与 [实验 02](./02-tutorials/02-tool-calling.md)，看“模型决策”和“确定性执行”怎么拆开。
- 从 [第 1 站 Prompt 层](../stations/01_prompt/讲义.md) 到 [第 4 站 Agent Loop 与 Harness](../stations/04_loop_harness/讲义.md) 逐站读讲义与复现，做诊断题；每站五件套见 [README](../README.md)。

## 五层骨架与十站怎么对上

| 层 | 回答的问题 | 对应站 |
|---|---|---|
| Prompt | 这一次怎么说 | 第 1 站 |
| Context | 模型知道什么 | 第 2、5 站 |
| Harness | 在什么环境里干、干完怎么验 | 第 3、4、7 站 |
| Loop | 系统自己发现改进点、自己跑一轮、自己验 | 第 4、9 站 |
| Graph | 用什么治理结构防止 Loop 跑偏 | 第 6、7、9 站 |

外层不替代内层：没有好的 Context，Harness 只是空壳；没有好的 Harness，Loop 只会放大错误；没有 Graph，Loop 会只讨好评测集。详见 [五层骨架](../docs/roadmap.md)。

## 给 Agent / Harness 的轨道

机器读的入口是 [AGENTS.md](../AGENTS.md)：先读 [输入输出契约](../agent/protocols/io-schema.md)，再读对应任务的 [能力清单](../agent/capabilities/reasoning.md)；工具失败时读 [错误回退契约](../agent/protocols/error-handling.md)；最后按[基础自检集格式](../agent/protocols/io-schema.md) 里的 10 条用例检查输出。

---

*下一步：[概念 01：Agent 和普通对话模型有什么区别？](./01-concepts/01-agent-vs-chat.md)*
