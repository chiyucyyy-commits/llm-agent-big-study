# 第 0 站锚点：参考项目 的真实调用解剖

核对日期：2026-12-20｜仓库只读快照：`evidence/reference-project_anchor_snapshot.json`｜所有行号以快照摘录为准

| 机制 | file:line | 做什么 | 为什么这么写 | 取舍 |
|---|---|---|---|---|
| 客户端抽象 | `JC:ai/client.py:244-323` | 统一 `chat(messages, system, temperature, max_tokens, timeout)` 接口；基类保存 `last_usage` | 上层业务不关心 DeepSeek、Claude、Mock 的协议差异 | 抽象层要兼容各端点差异，基类不断堆端点约束字段 |
| 端点硬约束 | `JC:ai/client.py:250-267` | `fixed_temperature`、`min_max_tokens`、`drop_params`、`max_tokens_field` 等由预设写入 | 思考型模型会拒绝某些参数或返回空串，调用方设了也不算数 | 约束散落在基类与预设，读代码时容易误以为调用参数就是最终参数 |
| 用量归一与记录 | `JC:ai/client.py:269-303` | 把原始 usage 归一为统一字段，记录延迟、错误并写入 trace `llm.call` | 审计、预算和复盘需要同一口径的 token 与耗时 | trace 写入包在 `try/except` 中，记录失败不阻断主调用，但会留下观测盲区 |
| 客户端工厂 | `JC:ai/client.py:1238-1305` | 按 provider 构建；`auto` 依次尝试 DeepSeek、Claude，失败回退 Mock | 本地无 Key 也能跑通演示与测试 | 回退 Mock 只打印提示，自动化环境可能把 Mock 输出误当真实结果 |
| 价格查询 | `JC:ai/pricing.py:123-151` | 区分按 token 计费、订阅套餐、本地调用；未登记模型返回 `None` | 套餐与本地调用不能硬套 token 单价 | 价格表依赖人工维护，模型更新后会过期 |
| 费用估算 | `JC:ai/pricing.py:191-252` | 拆分输入、输出、缓存命中/写入；处理长上下文、fast、batch 倍率 | 一次调用的账单可由多个分项相乘，不能只用总 token 乘一个价 | 未登记模型按 0 估算（`:205-211`），预算侧必须看 `priced` 标记 |
| 错误分类 | `JC:ai/llm_errors.py:52-148` | `classify_http` 与 `classify_exception` 归一错误码；`redact` 脱敏 Key 与认证头 | 不同错误要触发不同处理：重试、降级、提示用户或直接失败 | 关键词分类会随供应商文案变化，需要定期用真实返回体校验 |
| 错误降级资格 | `JC:ai/llm_errors.py:72-74` | `fallback_eligible` 只看错误码是否在 `FALLBACK_CODES` | 只对可恢复错误降级，避免鉴权/坏请求反复打备用模型 | 哪些码可降级是策略表，不是自然规律 |

## 阅读路线

1. 先看 `LLMClient.__init__` 的端点字段（`ai/client.py:250-267`），理解“调用参数会被覆盖”。
2. 再看 `_record_usage`（`:269-303`），对照第 0 站 repro 的 token 与成本输出。
3. 最后看 `pricing.estimate_cost`（`:191-252`）与 `llm_errors`（`:52-148`），理解成本与错误都是结构化字段，不是自由文本。

## 小取舍说明

参考项目 在 `pricing.py:205-211` 对未登记模型返回 `priced=False` 且 `cost_est=0.0`。这不是 bug：UI 与预算可以据此显示“未定价”，但如果下游只读 `cost_est` 不看 `priced`，就会把未知成本当免费。第 0 站要求能指出这个边界。