# Agent 指令面治理与 REA Skill 拆解（调研包）

本目录是 2026-12-21 这一轮调研的落盘，四份文件：

| 文件 | 内容 |
|---|---|
| `调研报告_指令面治理.md` | poteto 演讲与四步审计提示词、arXiv 2602.11988 与公开反证、12 条修复提示词、大厂路线对比、参考项目四轮审计实证、根因与长期机制 |
| `REA_skill_逆向拆解.md` | 按 L1–L6 六层拆 `morluto/rea`（`rea-agents@6.4.0`）的 Skill、Evidence 合同、边界、九条不变量与迁移判定 |
| `85个界面交互术语.md` | 8 类 85 个界面/交互术语的定义与实现验收要点 |
| `evidence.json` | 结构化证据（claim、confidence、authority、source、location、status），供检查器校验 |

机检：`python -X utf8 tools/audit_agent_surface.py --report`；全量校验：`python -X utf8 tools/validate_platform.py`。

---

作者：池鱼cy · 让AI更会用AI