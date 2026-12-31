# 实验 01：最小可用 Agent

> **预计耗时**：5 分钟 · **前置知识**：[概念 01 · Agent 与对话模型](../01-concepts/01-agent-vs-chat.md)、[概念 04 · Memory 与 State](../01-concepts/04-memory-and-state.md) · **代码目录**：[`examples/01-hello-agent/`](../../examples/01-hello-agent/README.md)

## 1. 学习目标

学完这一节，你将能够：

- 跑通一个不联网、不调 API 的最小 Agent 循环；
- 说出一个 Agent 的三件骨架：messages 数组、while 循环、工具清单；
- 看懂工具调用与结果如何按 id 成对写回消息，以及停止条件为什么不能只靠模型口头说停。

## 2. 最小可运行步骤

1. **确认环境**：Python 3.10 及以上，只用标准库。

```powershell
python --version
```

2. **跑自检**：在仓库根目录执行，应先看到 `selftest: ok`。

```powershell
python -X utf8 examples/01-hello-agent/hello_agent.py --selftest
```

3. **看一次完整运行**：去掉 `--selftest`，观察 3 步 trace。

```powershell
python -X utf8 examples/01-hello-agent/hello_agent.py
```

4. **读代码**：打开示例脚本，依次看 `TOOL_SPECS`、`execute_tool`、`run_loop`、`scripted_model`。

## 3. 预期结果

```text
{"selftest": "ok", "checks": 7, "answer": "还有 3 条待办没完成，第一条是：寄出三方协议。"}
```

```text
状态：done｜步数：3
步骤 1 · 工具 read_notes · {"text": "- [ ] 寄出三方协议\n- [x] 备份论文初稿\n- [ ] 预约体检\n- [ ] 读完第 4 站\n"}
步骤 2 · 工具 count_open · {"open_count": 3, "first_open": "寄出三方协议"}
步骤 3 · 回答：还有 3 条待办没完成，第一条是：寄出三方协议。
配对检查：通过
```

## 4. 自测小任务（确认自己真的懂了）

- [ ] 把 `NOTES_TEXT` 里第一条的 `[ ]` 改成 `[x]`，先预测答案会变成什么、哪条断言会失败，再跑 `--selftest` 验证。
- [ ] 把 `MAX_ROUNDS` 改成 2，不加 `--selftest` 跑一次，观察状态与步数。
- [ ] 思考：如果模型调用了一个不存在的工具名，循环应该中断还是继续？示例里是在哪一步处理的？

<details>
<summary><b>展开查看参考答案与原理补充</b></summary>

- **第 1 题**：未完成数从 3 变 2，第一条变成“预约体检”；`--selftest` 里断言答案为“还有 3 条……”的那一行会失败。这说明预期值必须写死到可检查的断言里，不能靠肉眼看。
- **第 2 题**：状态变成 `max_rounds`、步数 2。模型没有给出 `final`，循环由外部轮数上限兜底退出——这就是“停止条件不能由模型口头决定”。
- **第 3 题**：继续。`execute_tool` 对未知工具返回 `{"ok": false, "error": "unknown_tool", "available": [...]}`，结果照常作为工具消息写回 `messages`，把可选项交给模型决定下一步；循环不会因工具失败而崩溃。
- **原理补充**：示例里 `scripted_model` 只是替身，按消息历史选下一步；换成真实大模型时只替换这个函数，循环、校验与 `max_rounds` 仍留在外部。工具调用与结果必须按 id 成对（`is_paired` 检查），这是后续学习压缩、取消、恢复时最容易踩的坑。完整讲义见[第 4 站 Agent Loop 与 Harness](../../stations/04_loop_harness/讲义.md)。

</details>

---

*上一篇：[概念 05：Harness 与闭环验证](../01-concepts/05-harness-and-eval.md) · 下一篇：[实验 02：工具调用与错误处理](02-tool-calling.md)*