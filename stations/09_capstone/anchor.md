# 第 9 站锚点：综合实战 rubric、参考评测器与参考项目可扩展点

参考实现：`stations/09_capstone/repro/`

| 机制 | 位置 | 做什么 | 为什么这么写 | 取舍 |
|---|---|---|---|---|
| 综合实战 rubric | `eval/rubric_capstone.md:5-34` | 二选一任务、5 条硬门禁、六维权重、80 分通过 | 判据先于学生实现写定，防止看结果定标准 | 自评只能作附录，正式成绩需未参与编写的评审者或另一模型盲评 |
| 黄金集夹具 | `stations/09_capstone/repro/build_fixture.py`、`fixtures/golden_50.json` | 生成 50 条四类来源、四层观测、四类题型（lookup/conflict/insufficient_evidence/trap）的合成黄金集 | 可复跑、可重现分布与 trap 覆盖 | 是合成夹具，不冒充真实业务黄金集；真实业务的综合实战需自行用 真实项目语料构建 |
| 参考评测器 | `stations/09_capstone/repro/capstone_evaluator.py` | 硬门禁（缺证据/踩 trap/该拒答却确定）+ 0.40/0.25/0.20/0.15 加权；3 轮重复；`pass@k/pass^k`；按层/类别/失败码汇总；尺子指纹 | 第 7 站判据的可执行落地；可复算 | 只评夹具输出格式；不调用模型、不替学生设计真实题集 |
| 试运行脚本 | `stations/09_capstone/repro/dry_run.ps1` | 跑评测器并写 `report.example.json`；前后读取原仓库 HEAD 并断言未变 | 演示副本纪律：原仓库只读，前后状态对照 | 只校验 HEAD，不校验原仓库未提交状态全集；学生项目应同时保存 `git status --porcelain` 前后快照 |
| 评测基线参考 | `REF:docs/reviews/任务级评测基线_冻结与回归对账.md:47-145` | 冻结 13 条基线、尺子指纹、R1–R5 对账、9 类负向夹具 | 综合实战评测器可沿用同一套“先冻结、再对账、负向夹具”做法 | 参考项目该基线未重跑新模型；学生若做真实重跑要如实标为已运行 |
| 工具扩展参考 | `REF:reference_mcp/tool_specs.py:1-274` | 只读工具规格与 `readOnlyHint` | 选项 A 新工具应沿用同一 schema、注解与命名风格 | 注解不是权限；写工具必须加确认闸与幂等键 |
| 审计与授权闸 | `REF:ai/tool_audit.py:61-134`、`REF:ai/audit.py:75-115` | 工具审计脱敏；授权闸 fail-closed | 新工具必须走统一审计与授权出口，不能绕过 | 新 LLM/工具入口若绕过 AuditClient 仍可能绕过闸（评审记录残留风险，见失败样本） |
| 多角色扩展点 | `REF:ai/orchestrator.py:341-430`、`REF:ai/personas.py:89-133` | 两阶段四角色；角色 `allowed_tools` 目前全为 `*` | 选项 A 可给角色加工具并真正做角色级工具白名单 | 注意 `allowed_tool_set` 当前恒为 `None`，改它会影响所有角色，需要回归测试 |

## 取舍说明

- 参考评测器选择“硬门禁 + 加权 + 多轮 pass@k/pass^k + 尺子指纹”，是为了让综合实战报告可复算、能识别刷分；代价是只覆盖夹具格式，真实项目还需补充数据采集与人工盲评。
- 副本纪律选择“只读原仓库 + 复制到平台工作区 + 副本独立初始化 git”，避免触碰原仓库的并行未提交改动；代价是复制需要挑选必要文件而不是整库带着 `.git` 走。

---

作者：池鱼cy · 让AI更会用AI
