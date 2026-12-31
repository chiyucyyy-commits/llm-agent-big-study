# 示例 01 · 最小可用 Agent

对应教程：[实验 01：最小可用 Agent](../../human/02-tutorials/01-hello-agent.md)。

一个纯标准库、离线可跑的 Agent 循环：`messages` 数组 + `while` 循环 + 工具清单 + 停止条件。模型决策由脚本化的 `scripted_model` 代替，它只按消息历史选下一步，不联网、不调真实大模型；所有工具执行都是确定性的。

## 运行

```powershell
python -X utf8 examples/01-hello-agent/hello_agent.py --selftest
python -X utf8 examples/01-hello-agent/hello_agent.py
```

`--selftest` 检查 7 项：正常收敛、答案正确、步数、调用/结果按 id 成对、未知工具报错、参数校验、`max_rounds` 兜底。

## 阅读顺序

1. `TOOL_SPECS`：工具契约（描述 + 入参 schema）。
2. `run_loop`：循环、停止条件、把工具结果写回 `messages`。
3. `scripted_model`：把自己想成模型，看它每步基于哪些消息做决定。
4. 换成真实大模型时，只替换 `scripted_model`，循环与校验都留在外部。

下一步：[示例 02 · 工具调用与错误处理](../02-tool-calling/README.md)；完整讲义见[第 4 站 Agent Loop 与 Harness](../../stations/04_loop_harness/讲义.md)。