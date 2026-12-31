# 示例 02 · 工具调用与错误处理

对应教程：[实验 02：工具调用与错误处理](../../human/02-tutorials/02-tool-calling.md)。

一个纯标准库、离线可跑的工具调用示例：参数校验、未知工具、超时重试、写入确认闸、幂等键与审计。模型决策由脚本化序列 `SCRIPTED_MODEL` 提供，工具执行在 `Sandbox` 里确定性完成。

## 运行

```powershell
python -X utf8 examples/02-tool-calling/tool_calling.py --selftest
python -X utf8 examples/02-tool-calling/tool_calling.py
```

`--selftest` 检查 10 项：终止于 final、`search_calls=2`、`save_effects=1`、错误回传 3 次、7 条审计、调用/结果成对、错误序列、重试次数、幂等命中缓存、未确认的写入被拒且零副作用。

## 看什么

1. 工具失败只返回 `{"ok": false, "error": ...}`，不抛异常，也不让循环崩掉。
2. 只有超时这类可重试错误才重试一次；参数错与未知工具不重试。
3. 写入要带确认与幂等键：同一个键第二次调用返回 `cached: true`，`save_effects` 仍是 1。

完整版（含 5 类失败场景与 7 条脱敏审计）见[第 3 站 工具与接口](../../stations/03_tools_interfaces/讲义.md)。