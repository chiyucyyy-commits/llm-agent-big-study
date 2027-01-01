# 测试质量归档与零付费 API 声明（U10 / U12）

基线：`qa-results/llm-agent-big-study-baseline/LLM Agent Big Study-QA测试方案与报告.md`（冻结 HEAD `aee5541`，26 用例：20 通过 / 1 失败 / 5 未执行；1 个 open Bug `BUG-GATE-001` S3/P1）。

## 结论与口径（U10）

- 判定：`conditional_go`。自动门禁、离线复现与静态阅读器冒烟在当前 HEAD `f01c716` 全部 exit 0（`validate_platform.py`、`build_all.py --check`、`audit_agent_surface.py --check`、`repo_hygiene_check.py`、`intake_check.py --check`、`repro_runs` 21/21）；QA 基线中工作区快照的 NO_GO 已随提交收口消失，浏览器级交互（Q-READER-001）、提示词评测重算（Q-EVAL-001）、CI 实跑三类未执行项仍未并入本报告，故不升级为无条件 GO。
- 3 条仍 open 建议（每月或发布前复核）：

| 建议 | 状态 | owner | 关闭标准 |
|---|---|---|---|
| 补 Playwright 冒烟：对 `index.html` 与 `workbench.html` 的筛选/搜索/深链/锚点做浏览器级用例 | open（L19 仅静态冒烟） | 助手（MainAgent） | 用例入仓，CI 或发布前实跑 exit 0 并留证 |
| 复测外链：按 `evidence/link_snapshot_latest.json` 的方式复测全部外链并更新 latest 指针 | open | 助手（MainAgent） | 新快照带 sha256 且 `intake_check.py --check` exit 0 |
| 21 条复现落盘后更新 QA 快照 | open | 助手（MainAgent），用户验收 | 复现证据入库、QA 报告快照指向新 HEAD |

## 零付费 API 声明（U12）

本仓库受跟踪的 115 个 `.py` 脚本不导入任何第三方付费模型 SDK、不读取付费 API 密钥（`openai|anthropic|google.generativeai|litellm|cohere|mistralai|dashscope|zhipuai` 与对应 `*_API_KEY` 检索 0 命中）；模型调用仅限本地 Ollama（`prompt_lab/` 可选 A/B 脚本），其余为纯标准库离线脚本；外链检查只发 HEAD 请求，不调用模型。
