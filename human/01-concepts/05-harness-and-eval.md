# Harness 与闭环验证：如何让 Agent 越做越稳？

> **预计耗时**：3 分钟 · **核心一句话**：Harness 是“工位 + 质检标准”，让 Agent 做完自己检查。

### 15 秒先看一个翻车现场

你让 Agent 改完一段代码，它回复：“我已经修复了 bug 并通过了全部测试！”你兴冲冲合并上线，结果直接报错。回头翻记录才发现：**它根本没跑测试命令**，只是自己脑补了一句“应该过了”。

真正靠谱的 Agent 不靠“嘴上说完成了”，而靠外面的 **Harness（工位外壳 + 硬质检）**：跑命令、看断言、不通过就把报错打回重做。

```text
没有 Harness：  任务 ──▶ 模型生成 ──▶ "我做好了！" ──▶ 直接交付（踩雷）

有 Harness：    任务 ──▶ 模型生成 ──▶ [ 硬门禁 / 跑测试 / 核断言 ]
                            ▲                 │
                            └── 没过：打回修改 ┘   └── 全过：带证据交付
```

### 一眼看懂差别

| 没理解 / 没用好时 | 真正用好后 |
|---|---|
| 拿到第一版输出就直接用 | 先过硬门禁与自检，失败把错误回给模型再改一轮 |
| 只看一次 Demo 跑通 | 看完整步骤记录、连续可靠性，以及失败样本归因 |
| 听模型口头说“已验证” | 只认运行记录、断言结果与可复现的命令 |

<details>
<summary><b>不写代码怎么练</b></summary>

- **差用法**：“写完直接发给我。”
- **好用法**：“写完后先按这三条检查：数字有没有出处、有没有漏掉要求、能不能 5 分钟跑通；把检查结果和没做到的地方一起交回来。”
- **为什么有效**：做完—检查—修正才是闭环。让 Agent 交“检查结果”而不是“我觉得可以了”，你会立刻少踩很多坑。

</details>

<details>
<summary><b>开发者实现要点</b></summary>

- **思维转换**：Agent Loop 只是内部转圈；Harness 管的是“在什么环境里干、干完怎么验”。最小 Harness 只有三件：messages 数组、while 循环、工具清单；其余都是围着骨架的工程。最小 Eval 是几张固定用例加断言，每次改完先跑一遍。
- **最小骨架**：

```python
def run_with_checks(task, checks):
    result = agent.run(task)
    failed = [c["id"] for c in checks if not check(c, result)]
    if failed:
        return {"status": "blocked", "failed_checks": failed}
    return {"status": "done", "result": result}
```

- **两条硬规则**：硬门禁先于平均分；`pass@N`（至少一次成功）与 `pass^N`（连续可靠）不能混着说。完整拆解见[第 4 站 §3 Harness](../../stations/04_loop_harness/讲义.md)与[第 7 站 评测与证据](../../stations/07_eval_evidence/讲义.md)。

</details>

### 发挥实力的关键经验（踩坑总结）

- ❌ **误区**：复现跑通一次，就是“系统稳定”。
- ✅ **正确思路**：没有证据、没有运行过的，一律不算已验证；先设硬门禁与反例，再看平均分，失败要能归因到具体环节。

### 10 秒微自检

> 一个 Agent 跑 5 次同一任务，成功了 1 次、失败了 4 次。有人汇报说“`pass@5 = 100%`，已经可以上线了”。这句话哪里有问题？

<details>
<summary><b>点开看答案</b></summary>

他把 **`pass@N`（试 N 次至少蒙对 1 次）** 混成了 **`pass^N`（连续 N 次全部稳定成功）**。生产环境要看的是连续稳定性，5 次里翻车 4 次的系统根本不能上线。

</details>

---

*上一篇：[概念 04：Memory 与 State](04-memory-and-state.md) · 下一篇：[实验 01：最小可用 Agent](../02-tutorials/01-hello-agent.md) · 对应 Agent 规范：[能力清单 · 推理与规划](../../agent/capabilities/reasoning.md)*
