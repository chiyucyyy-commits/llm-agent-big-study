# 示例 03 · 上下文原子配对、指针卸载与前缀缓存

纯标准库、离线可跑。对应第 2、3 站讲义与[概念 02 · Context 不是 Prompt](../../human/01-concepts/02-context-engineering.md)，Agent 约束见 [工具使用契约](../../agent/capabilities/tool-use.md)。

## 演示的三件事

1. **原子工具配对**：裁剪或清理旧工具结果时保留 assistant 的 `tool_calls` 与 `tool_call_id` 对应关系，宁可清正文也不留下孤立 `tool` 消息；缺任一配对直接报错。
2. **指针卸载可回读**：大结果外置存 blob，上下文只放路径、`sha256` 与预览；取回时核哈希，篡改即报错（卸载 ≠ 有损摘要）。
3. **前缀缓存纪律**：`static_instruction` 保持原样、禁止 `{var}` 替换；权限或环境变化以新消息追加到尾部（`append_only`），对照回改早期消息后公共前缀长度掉到第 2 条的位置。

## 运行

```bash
python -X utf8 examples/03-context-and-tools/context_and_tools.py --selftest
python -X utf8 examples/03-context-and-tools/context_and_tools.py
```

自检预期输出：`{"selftest": "ok", "checks": 9}`。来源口径：S129、S146、S150、S180、S181（S180/S181 登记于本轮来源表）。
