# 交互契约 · 输入输出结构（IO Schema）

适用范围：任何由 Agent 交付给调用方或 Harness 的最终结果。能力边界见 [能力清单](../capabilities/reasoning.md)，失败情形见 [错误回退契约](error-handling.md)。

## 输出：单个 JSON 对象

| 字段 | 类型 | 必填 | 说明 |
|---|---|---|---|
| `status` | string | 是 | 只能是 `ok` / `needs_input` / `blocked` / `error` |
| `summary` | string | 是 | 一句话说明做了什么、结论是什么；不写空话 |
| `evidence` | array | 是 | 每条 `{ "claim": "...", "source": "..." }`；没有证据时为空数组 |
| `artifacts` | array | 是 | 产物路径或链接；没有时为空数组 |
| `next_action` | string \| null | 是 | 下一步动作或需要谁做什么；无需下一步时为 `null` |

## 状态语义

- `ok`：已完成并验证；`evidence` 或 `artifacts` 至少有一项能支撑 `summary`。
- `needs_input`：缺关键输入、需要确认，或指令有歧义；在 `next_action` 里写清要对方回答什么。
- `blocked`：被硬门禁、预算、权限或缺失依赖挡住；写清挡住了什么、最小修复是什么。
- `error`：工具或系统失败；写清失败原因，不伪装成 `ok`。

## 三条硬规则

1. 没有实际运行或没有证据的结论，不得标 `ok`，也不得出现“已验证通过”的字样。
2. `summary` 不得与 `status` 矛盾：`blocked` / `error` 时不能说“已完成”。
3. 被评对象不得给自己的产出做最终判定；`ok` 只表示已通过外部可检查的断言。

## 示例

```json
{
  "status": "blocked",
  "summary": "自检有 1 条断言失败：预期 3 条未完成待办，实际统计为 2 条。",
  "evidence": [
    {"claim": "未完成待办数量不匹配", "source": "examples/01-hello-agent/hello_agent.py --selftest"}
  ],
  "artifacts": [],
  "next_action": "确认待办清单第一条是否已完成，再重跑自检"
}
```

## 自检集格式（basic-checks.jsonl）

每行一个 JSON 对象：`id`（AC-01 起）、`capability`、`input`（给被测 Agent 的任务）、`expect`（`status`、`must_include`、`must_not_include`、`json_keys` 中需要的键）、`check`（`status_and_terms` 或 `json_keys`）。判定方式：先解析输出 JSON 并核对 `status`，再核对必须出现与禁止出现的词；`json_keys` 检查顶层键是否齐全。任何一条不通过即记为失败，并记下用例 `id`。

配套脚本 `python -X utf8 agent/evals/run_checks.py --selftest` 离线校验用例格式与判定器本身（内置合成正例与故意错误的变体，不调用模型）；判定真实模型输出时加 `--response-file <结果.json> --case-id <AC 编号>`。