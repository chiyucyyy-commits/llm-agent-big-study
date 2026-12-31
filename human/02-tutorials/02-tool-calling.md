# 实验 02：工具调用与错误处理

> **预计耗时**：5 分钟 · **前置知识**：[概念 03 · Tool Use](../01-concepts/03-tool-use.md) · **代码目录**：[`examples/02-tool-calling/`](../../examples/02-tool-calling/README.md)

## 1. 学习目标

学完这一节，你将能够：

- 跑通带参数校验、未知工具、超时重试、确认闸与幂等键的工具调用；
- 分清三类不该重试的错误（未知工具、参数错、未确认）与一类可以有限重试的错误（超时）；
- 说出“调用/结果按 id 成对”和“写入只发生一次”在代码里靠什么保证。

## 2. 最小可运行步骤

1. **跑自检**：在仓库根目录执行，应先看到 `selftest: ok`。

```powershell
python -X utf8 examples/02-tool-calling/tool_calling.py --selftest
```

2. **看一次完整运行**：去掉 `--selftest`，数一数 6 次工具调用里有几次返回错误。

```powershell
python -X utf8 examples/02-tool-calling/tool_calling.py
```

3. **读代码**：打开示例脚本，看 `TOOL_SPECS`（工具契约）、`Sandbox.execute`（校验、超时、幂等）、`run`（重试与消息写回）。

## 3. 预期结果

```text
{"selftest": "ok", "checks": 10, "save_effects": 1, "search_calls": 2}
```

```text
步骤 1 · search · unknown_tool · available=['save_job', 'search_jobs']
步骤 2 · search_jobs · invalid_arguments · details=['missing:query']
步骤 3 · search_jobs · ok（第 2 次尝试） · {"hits": ["j1"]}
步骤 4 · save_job · invalid_arguments · details=['missing:idempotency_key']
步骤 5 · save_job · ok · {"job_id": "j1", "effects": 1}
步骤 6 · save_job · ok · {"job_id": "j1", "effects": 1, "cached": true}
步骤 7 · 回答：已收藏岗位 j1，写入只发生一次。
汇总：stop_reason=final, search_calls=2, save_effects=1, errors_returned=3, audit_records=7
```

## 4. 自测小任务（确认自己真的懂了）

- [ ] 把脚本里第 5、6 步的 `idempotency_key` 改成两个不同的值，先预测 `save_effects` 会变成多少，再跑 `--selftest` 看哪条断言失败。
- [ ] 把 `Sandbox` 的 `approved` 设为 `False` 再执行一次保存，观察返回什么、`save_effects` 是否变化。
- [ ] 思考：如果“超时”不重试，或者“参数错”也重试，分别会发生什么？

<details>
<summary><b>展开查看参考答案与原理补充</b></summary>

- **第 1 题**：幂等键不同就是两次不同的写入请求，`save_effects` 变成 2；`--selftest` 里 `save_effects == 1` 的断言会失败，靠缓存命中的那条断言也会失败。幂等靠的是同一个键复用，不是“模型记得自己写过”。
- **第 2 题**：返回 `needs_confirmation`，`save_effects` 仍为 0。有副作用的写操作在用户确认前不执行，这是权限与确认闸，不是靠提示词叮嘱。
- **第 3 题**：超时不重试会把一次瞬时超时变成整步失败；参数错重试一次还是错，只是浪费一次调用。所以错误要分类：超时、瞬断可有限重试，参数错、未知工具、未确认不该重试。
- **原理补充**：工具失败不抛异常，而是返回 `{"ok": false, "error": ...}` 写回 `messages`，让模型看到错误后决定下一步；所有调用与结果按 id 成对。想继续深入，完整版复现（5 类失败场景、7 条脱敏审计）与讲义见[第 3 站 工具与接口](../../stations/03_tools_interfaces/讲义.md)。

</details>

---

*上一篇：[实验 01：最小可用 Agent](01-hello-agent.md) · 下一篇：[概念 01：Agent 和普通对话模型有什么区别？](../01-concepts/01-agent-vs-chat.md)*