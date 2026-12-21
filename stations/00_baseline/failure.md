# 第 0 站失败样本：成本 0 不等于免费

来源：`REF:ai/pricing.py:191-227`（代码级失败模式，静态可核；本平台复现见 `repro/llm_call_anatomy.py` 与 `quiz.md`）

## 片段

```python
price = price_for(provider, model, at=at)
if price is None:
    return {
        "cost_est": 0.0, "cost_native": 0.0, "currency": None,
        "priced": False, "billing_mode": billing_mode_for(provider),
        "breakdown": zero, "price": None,
        "cost_note": "未配置该模型单价，按 0 估算",
    }
```

`pricing.py:205-211` 的返回是诚实的：它同时给了 `priced=False` 和“按 0 估算”的说明。真实风险在调用方：如果预算检查、报表或排序只读 `cost_est`，未登记模型会和本地模型一样显示 0 成本，预算闸不会报警，事后也无法区分“免费”和“不知道价格”。

## 为什么会发生

- 计费字段有多个状态：本地/免费、订阅套餐、按 token 计价、未定价。把四种状态压成一个浮点数 `cost_est` 必然丢信息。
- 单测通常只覆盖已登记模型，未登记分支只断言“不抛异常”，没人断言下游是否检查 `priced`。

## 判断规则

1. **未知成本必须与零成本分开**：预算和报表读取费用时必须同时看 `priced` / `billing_mode`，未知就转人工或标红，不能当 0。
2. **错误、成本、token 都要有稳定字段**：自由文本只能给人看，不能给闸门看。
3. **观察先于优化**：没有经过 `_record_usage` 这类统一出口的调用，不进入成本优化讨论。

## 复盘用法

回答本站在线诊断题 S0-Q4 时，必须指出“未定价 ≠ 免费”这一条；只算出数字不检查字段完整性，按未通过处理。

---

作者：池鱼cy · 让AI更会用AI
