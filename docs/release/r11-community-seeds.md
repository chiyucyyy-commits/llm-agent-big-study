# R11 社区种子：10 条 good-first-issue 与 Discussions 分类

> 状态：模板已备，尚未在 GitHub 页面创建。所有数字与命令以仓库当前 `main` 为准；创建前在仓库根跑一遍对应命令，若输出已变化，以实测为准更新正文中的数字。
>
> 发布规则：10 条 Issue 一次性创建后，统一加 `good first issue` 与对应类别标签（`docs` / `repro`）；每条标明预计耗时 ≤1 小时与验收口径。Discussions 只开 3 个分类，不额外发明分区。

## 1. Discussions 分类

| 分类名 | 用途说明（直接粘贴） | 建议首帖 |
|---|---|---|
| **Show and tell** | 晒出你的学习成果：完成的前测画像、某站复现输出、课程对照验收记录，或你用本站材料做的小项目 | 欢迎帖模板见 §3，可先由维护者发一条示例，附一次真实 60 秒自证输出 |
| **勘误** | 讲义、来源、链接、提示词、图表中的事实错误或口径不一致；请附原文位置与证据 | 说明：与 Issue 模板的分工——单点勘误可发到「勘误」获得快速确认，确认需代码修复时再转 Issue |
| **学习打卡** | 按十站路线打卡、约定每周进度、互相复核诊断题答案 | 置顶打卡格式：当前站次 + 今天跑通的命令/题目 + 一个仍不确定的问题 |

在仓库 Settings → Discussions 中启用三类后，把置顶欢迎帖放在 Show and tell，并在 `.github/ISSUE_TEMPLATE/config.yml` 的 Discussions 入口验证可跳转。

## 2. 十条好上手 Issue（每条 ≤1 小时）

> 创建时标题保留编号前缀 `[种子 01]`…`[种子 10]`；正文中的链接与命令使用当前仓库路径，不要写本机绝对路径。

### 种子 01 · 第 0 站基线复现对账

- 标题：`[种子 01] 复现第 0 站 llm_call_anatomy.py 并贴出你的对照记录`
- 标签：`good first issue`、`repro`；预计 30 分钟
- 背景：第 0 站用最小脚本解释一次模型调用从输入到返回的解剖结构，但不同 Python/终端环境的输出格式可能不同。
- 任务：运行 `python -X utf8 stations/00_baseline/repro/llm_call_anatomy.py`，对照 `stations/00_baseline/讲义.md` 中描述的输出与断言逐项核对。
- 验收：在 Issue 评论贴出系统/Python 版本、完整命令、实际输出、与讲义不一致处；若全部一致，写清「已核对项数 + 一致」；如发现讲义表述不清，给出具体行号与改法建议。

### 种子 02 · 第 1 站 Prompt A/B 复现对账

- 标题：`[种子 02] 复现第 1 站 prompt_ab.py 并核对讲义里的对照表`
- 标签：`good first issue`、`repro`；预计 40 分钟
- 背景：第 1 站用离线 A/B 脚本演示不同 Prompt 契约下的输出差异。
- 任务：运行 `python -X utf8 stations/01_prompt/repro/prompt_ab.py`，与 `stations/01_prompt/讲义.md` 中引用的结果表逐项比对。
- 验收：贴出版本、命令、实际输出与比对表；指出任何数字或文字不一致；确认无 API Key、无联网依赖。

### 种子 03 · 第 2 站 mini_rag 与预算边界对账

- 标题：`[种子 03] 复现第 2 站 mini_rag.py / gssc_budget.py 的边界结果`
- 标签：`good first issue`、`repro`；预计 50 分钟
- 背景：第 2 站通过最小 RAG 与预算脚本说明上下文选择、冲突与截断边界。
- 任务：分别运行 `python -X utf8 stations/02_context_rag/repro/mini_rag.py` 与 `python -X utf8 stations/02_context_rag/repro/gssc_budget.py`，对照讲义中的边界场景清单。
- 验收：贴两份输出与场景清单核对结果；至少挑 1 个边界场景（例如空检索或预算耗尽），说明讲义是否清楚解释了预期输出；发现偏差时给出文件与行号。

### 种子 04 · 第 3 站工具循环错误分类对账

- 标题：`[种子 04] 复现第 3 站 mini_tool_loop.py 并核对错误与重试叙事`
- 标签：`good first issue`、`repro`；预计 45 分钟
- 背景：第 3 站用最小工具循环演示参数校验、错误返回与重试边界。
- 任务：运行 `python -X utf8 stations/03_tools_interfaces/repro/mini_tool_loop.py`，对照 `stations/03_tools_interfaces/讲义.md` 中关于错误分类与重试的描述。
- 验收：用表格列出「讲义断言 → 实际输出 → 是否一致」至少 5 行；如果不一致，附最小复现输入；不要修改脚本。

### 种子 05 · 第 4 站 mini_harness 上限与上下文重置对账

- 标题：`[种子 05] 复现第 4 站 mini_harness.py 并核对上限与重置行为`
- 标签：`good first issue`、`repro`；预计 50 分钟
- 背景：第 4 站用最小 Harness 演示轮次上限、重复错误上限、每轮补丁数与上下文重置如何影响收敛。
- 任务：运行 `python -X utf8 stations/04_loop_harness/repro/mini_harness.py`，把输出中的 `limits`、`without_reset`、`with_reset`、`with_reset_trace` 与讲义中关于硬约束和上下文重置的描述逐项对应。
- 验收：在评论贴出逐条对照表（至少覆盖轮次/重复错误/补丁上限与是否重置两组）；说明是否存在讲解与输出脱节；若全部一致，给出可复核的终端输出摘要。

### 种子 06 · 第 5 站三文件记忆生命周期对账

- 标题：`[种子 06] 复现第 5 站 memory_lifecycle.py 并核对写入/升格规则`
- 标签：`good first issue`、`repro`；预计 40 分钟
- 背景：第 5 站用三文件记忆模型说明候选记忆何时写入、何时需要人工升格。
- 任务：运行 `python -X utf8 stations/05_memory_state/repro/memory_lifecycle.py`，对照 `stations/05_memory_state/讲义.md` 中关于记忆生命周期与防自动升格的描述。
- 验收：贴出运行输出与至少 4 条规则核对表；指出任何措辞含糊或与输出不一致的地方；无需修改代码。

### 种子 07 · 第 6 站多角色评审图对账

- 标题：`[种子 07] 复现第 6 站 mini_graph.py 并核对极性冲突与同行摘要截断`
- 标签：`good first issue`、`repro`；预计 45 分钟
- 背景：第 6 站通过最小多角色评审图演示同行摘要截断、极性冲突检测、证据缺失时的保留判定，以及“自评自嗨 + 规则裁判”对照。
- 任务：运行 `python -X utf8 stations/06_multi_agent_graph/repro/mini_graph.py`，与 `stations/06_multi_agent_graph/讲义.md` 中描述的冲突检测、截断上限、最终判定和 `captured_graph` 诊断对照。
- 验收：贴出关键输出（`peer_clip_limit`、`detected_conflicts`、`verdict`、`captured_graph.diagnosis` 等）与讲义预期逐项比对；如果讲义图与输出命名不一致，请列出具体术语对照。

### 种子 08 · 第 7 站评测指标与硬门禁对账

- 标题：`[种子 08] 复现第 7 站 mini_eval.py 并核对指标口径与硬门禁`
- 标签：`good first issue`、`repro`；预计 40 分钟
- 背景：第 7 站强调 `pass@N` / `pass^N` 等指标口径、硬门禁先于平均分，以及冻结评分尺与 RCA 归因。
- 任务：运行 `python -X utf8 stations/07_eval_evidence/repro/mini_eval.py`，逐项对照 `stations/07_eval_evidence/讲义.md` 中出现的指标定义与实际输出（`pass_metrics_demo`、`repeat_scores`、`hard_gate_rule`、`ranking_naive`、`ranking_gated`、`ruler_freeze`、`rca_top_modules`）。
- 验收：贴出输出与至少 4 条指标/口径对照；说明是否存在把 `pass@N` 与 `pass^N` 混写、分母不一致或术语未定义的位置；没有问题时写清核对范围。

### 种子 09 · 第 9 站综合实战评测器与公开靶子自测

- 标题：`[种子 09] 跑通第 9 站 capstone_evaluator.py 与 calc_bench.py --selftest`
- 标签：`good first issue`、`repro`；预计 35 分钟
- 背景：第 9 站同时提供综合实战评分器与 hello-agents 第 7 章公开靶子契约评测器。
- 任务：依次运行 `python -X utf8 stations/09_capstone/repro/capstone_evaluator.py --selftest`（若该脚本需要参数，以 `--help` 为准并在 Issue 说明）与 `python -X utf8 stations/09_capstone/repro/calc_bench.py --selftest`，再对照 `docs/course-verification-map.md` §2 的公开靶子说明。
- 验收：贴出两条命令的退出码与输出；核对 `docs/course-verification-map.md` §2 指向的讲义章节与命令存在且可执行；若帮助信息与文档不一致，给出截图或文本证据。

### 种子 10 · `REF:` 行号与固定版本抽检（第 0–1 站）

- 标题：`[种子 10] 抽检第 0–1 站各 5 条 REF 来源的行号与固定版本`
- 标签：`good first issue`、`docs`；预计 60 分钟
- 背景：项目用 `REF:` 标记来源行号，外部材料更新后可能发生行号漂移。
- 任务：从 `stations/00_baseline/讲义.md` 与 `stations/01_prompt/讲义.md` 各选至少 5 条 `REF:` 引用，到 `docs/sources.md` 对应来源编号核对版本、文件路径与行号（必要时拉取固定 commit）。
- 验收：提交 10 条核对表（来源编号、引用位置、核对结果、证据链接或文件行号）；发现漂移时给出旧行号 → 现行号与对应文本片段，不直接改冻结文件。

## 3. Show and tell 置顶欢迎帖

标题：`欢迎来到 LLM Agent Big Study：先跑 60 秒自证，再晒你的学习记录`

正文：

```text
这里欢迎晒出任何可复核的学习成果：前测诊断画像、某站复现输出、课程对照验收表、你写的最小实现，或者你在使用本站材料时踩过的坑。

第一次来可以先跑这三步：
1. git clone https://github.com/chiyucyyy-commits/llm-agent-big-study.git
2. cd llm-agent-big-study
3. python -X utf8 examples/01-hello-agent/hello_agent.py --selftest

把输出和你的 Python 版本一起贴出来，就是一条很好的 Show and tell。

发帖格式建议：站次/主题 + 你跑的命令 + 实际输出 + 一个仍不确定的问题。勘误请发到「勘误」分类；按路线打卡请发到「学习打卡」。请勿贴 API Key、本机绝对路径或他人隐私信息。
```
