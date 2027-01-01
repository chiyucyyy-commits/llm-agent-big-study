# 示例 04 · 持久化编排与浏览器自动化

审批绑定、页面重渲染引用失效、响应丢失与提交后崩溃的参考实现；证据在 `evidence/`。

```powershell
python -X utf8 examples/04-durable-orchestration/durable_orchestrator.py --selftest
python -X utf8 examples/04-durable-orchestration/durable_orchestrator.py
```

`--selftest` 覆盖 15 个故障注入场景、81 条断言；`playwright_real_check.py` 为可选实机检查（需 playwright 与 Chromium，缺失退出码 2）。生产环境未验证边界见原发布评审记录。
