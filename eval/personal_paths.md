# 必须由用户本人完成的实证路径

设计原则：有些结论只有本人亲手做过才站得住。平台能替你做校验、算分和留位置，不能替你跑模型、搭团队、写反思。当前三条路径状态全部是 `not_started`，模板在 `evidence/personal_runs/`，证据目录在 `evidence/personal_runs/artifacts/`。

校验命令：

```powershell
python -X utf8 tools/personal_paths_check.py --selftest
python -X utf8 tools/personal_paths_check.py --check
python -X utf8 tools/personal_ab_tally.py --selftest
```

`tools/personal_paths_check.py` 只读模板和产物：状态为 `not_started` 时要求字段全空、`passed` 为 `null`；只有状态为 `ready` 且产物齐全、与模板一致时才允许 `passed=true`。模板当前不满足 `ready` 条件，这是故意留白。

## 路径总览

| 路径 | 补哪个缺口 | 要做什么 | 预计投入 | 当前状态 |
|---|---|---|---|---|
| A 黑盒 A/B 实测 | G1 真实在线模型横向实验 | 用一个真实模型跑 12 个评测用例 × 原版/优化版 × 3 次，共 72 份输出 | 2–4 小时（取决于 API 速度与费用） | not_started |
| B 亲手搭 agent team | 第四批诉求“组建 agent team”的实证部分 | 按 NOTE-31 的蓝图搭 1 个 lead + 至少 2 个成员，完成 1 个真实任务并留运行日志 | 半天到一天 | not_started |
| C hello-agents 动手章节 | 第三部分拆解从“读码”升级为“亲手跑过” | 在固定 commit 上完成第 4 章与第 7 章动手内容，保存命令、输出与反思 | 半天 | not_started |

建议顺序：C → B → A。C 帮你把 ReAct、Reflection、自研框架的坑先踩一遍；B 的团队分工需要这些判断；A 放在最后，用已经稳定的评测口径跑真实模型。

## 路径 A：真实模型黑盒 A/B 实测

要回答的问题：12 条评测用例上，优化版提示词相对原版在真实模型上是否更稳，代价与方差多大。平台里的静态契约分只量提示词本身，不量模型表现。

### 你要做什么

1. 填模板 `evidence/personal_runs/track_a_blackbox_ab.json`：`model.name`、`model.access`（`api` 或 `local`）、`model.endpoint`、`params`；把 `prereg_frozen` 改为 `true`，`status` 改为 `in_progress`，`updated_on` 填当天日期。
2. 列出用例并生成请求：

```powershell
python -X utf8 prompt_lab/run_ab.py --list
python -X utf8 prompt_lab/run_ab.py --request E01 --variant original --out evidence/personal_runs/artifacts/track_a/E01/original/request.json
python -X utf8 prompt_lab/run_ab.py --request E01 --variant optimized --out evidence/personal_runs/artifacts/track_a/E01/optimized/request.json
```

3. 把请求里的 `messages` 原样发给同一个模型，同一模型、同一参数、温度 0（或本地固定 seed），每个变体独立调用 3 次。第 1、2、3 次的纯文本回答分别存为：

```text
evidence/personal_runs/artifacts/track_a/<E01..E12>/<original|optimized>/run1.txt
evidence/personal_runs/artifacts/track_a/<E01..E12>/<original|optimized>/run2.txt
evidence/personal_runs/artifacts/track_a/<E01..E12>/<original|optimized>/run3.txt
```

   只存模型回答正文，不要手工润色。保存请求文件与原始抓包（如果有）可放在同目录，文件名不要与 `run1.txt` 等冲突。

4. 全部 72 份就位后，先检查再汇总：

```powershell
python -X utf8 tools/personal_ab_tally.py --check
python -X utf8 tools/personal_ab_tally.py
python -X utf8 tools/personal_paths_check.py --check
```

   `personal_ab_tally.py` 用 `prompt_lab/run_ab.py` 的规则断言重算每份输出，回填 `runs`、`results`、`summary`，把状态置为 `ready`、`passed` 置为 `true`。它不会替你填 `model`，也不会在你没冻结预注册时统计。

5. 在 `notes` 写结论：两个变体的 `pass@3` 均值、`pass^3` 均值与差值，哪些用例不稳定，模型名与调用日期，以及这次结果不能外推到哪里。

### 产出证据与通过标准

| 项 | 要求 |
|---|---|
| 模板 | `model` 三项、`prereg_frozen=true`、`status=ready`、`passed=true` |
| 原始输出 | 72 份非空 `.txt`，路径完全符合上表 |
| 重算一致 | `results` 中 `passes`、`pass_at_3`、`pass_caret_3` 与 72 份原文逐条重算一致 |
| 汇总 | `summary` 含 `original`、`optimized` 与 `delta` |
| 结论 | `notes` 写明结果与边界，不把“证据完备”写成“优化版一定更好”或“模型已被验证” |

通过的含义：证据完备且可复算。即使优化版在某个用例上输给原版，只要记录真实，这条路径照样算通过；反过来，缺一份输出或事后改断言，就不算。

### 记录模板（结构示例，不是完成记录）

```json
{
  "track": "A",
  "status": "ready",
  "owner": "用户本人",
  "updated_on": "<当天日期>",
  "model": {"name": "<真实模型名>", "access": "api", "endpoint": "<端点或本地地址>", "params": {"temperature": 0}, "notes": "<供应商或量化版本>"},
  "prereg_frozen": true,
  "results": {"E01": {"original": {"passes": [true, false, true], "pass_at_3": 1.0, "pass_caret_3": 0.0}}},
  "summary": {"original": {"pass_at_3_mean": 0.0, "pass_caret_3_mean": 0.0, "fully_passed_cases": 0}, "optimized": {"pass_at_3_mean": 0.0, "pass_caret_3_mean": 0.0, "fully_passed_cases": 0}, "delta": {"pass_at_3_mean": 0.0, "pass_caret_3_mean": 0.0}},
  "passed": true,
  "notes": "<结果、方差与边界>"
}
```

`results` 与 `summary` 由工具回填，不要手改数字。

## 路径 B：按 NOTE-31 亲手搭一个 agent team

要回答的问题：给你一条十五段团队搭建蓝图（`prompt_lab/notes_batch4.md` 的 NOTE-31，原文见 `prompt_lab/prompts.json`），你能不能在真实环境里搭出 lead + 至少 2 个成员，完成 1 个真实任务，并把分工、交接与教训留下来。

### 你要做什么

1. 选一个本月真实要做的任务，写清 `title`、`input`、`definition_of_done`（做完的验收条件）。任务要能产出文件或可检查结果，拒绝“聊一聊”。
2. 用 NOTE-31 的 `<role>` 到 `<start>` 十五段，按 `<intake>` 先回答它最多 5 个问题，拿到 3–5 个角色的分工表；至少保留 1 个 lead 和 2 个成员，成员职责不能重叠。
3. 在你能用的环境里真的把角色建起来（多个会话、工作台或脚本均可），每个角色的提示词、输入、输出与交接对象写进 `team.md`。
4. 让 lead 接真实任务并分派。每次交接记一行：谁交给谁、输入是什么、输出摘要、耗时、是否返工。
5. 跑完把最终结果、你的验收意见、失败与改法写进 `task_output.md` 与 `lessons.md`。
6. 回填 `evidence/personal_runs/track_b_agent_team.json`：`team`、`real_task`、`checklist` 六项全 `true`，`artifacts` 列出下面 4 个文件，`status=ready`、`passed=true`、`updated_on` 填当天日期，然后运行 `python -X utf8 tools/personal_paths_check.py --check`。

### 产出证据与通过标准

| 证据位 | 内容 |
|---|---|
| `evidence/personal_runs/artifacts/track_b/team.md` | 团队名、lead、成员列表（角色/职责/边界/工具/交接对象）、每个成员的可用提示词 |
| `evidence/personal_runs/artifacts/track_b/run_log.md` | 真实任务的运行日志：时间、发起人、每次交接、返工与原因 |
| `evidence/personal_runs/artifacts/track_b/task_output.md` | 任务最终产物或产物索引，加你的验收结论 |
| `evidence/personal_runs/artifacts/track_b/lessons.md` | 复盘：哪条分工有效、哪次交接失真、下次怎么改 |

通过标准：lead 非空；成员至少 2 人且各有 `role`、`duty`；`real_task` 三项非空；4 份产物存在且非空；`checklist` 六项全真；模板 `status=ready`、`passed=true` 且校验器通过。只有声明没有日志，或者没有真实任务产物，不算通过。

## 路径 C：亲手完成 hello-agents 第 4 章与第 7 章动手内容

要回答的问题：拆解报告对 hello-agents 的判断来自读码；你能不能在同一版本上把 ReAct / Reflection（第 4 章）和自建 Agent 框架（第 7 章）跑通，并写清与平台复现的差异。

### 你要做什么

1. 记下版本。把 `evidence/personal_runs/track_c_hello_agents.json` 的 `repo.commit` 填为 `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e`；`status=in_progress`。
2. 取仓库该 commit 的源码（`git clone` 后 `git checkout 8e7cfaac` 或下载压缩包），按第 4 章正文与 `code/chapter4` 的说明建环境、配模型 Key，跑通至少 ReAct 与 Reflection 两个脚本。
3. 按第 7 章正文与 `code/chapter7` 跑通 `my_simple_agent.py`、`my_react_agent.py`，并跑一次 `test_react_agent.py`。
4. 把每一步的实际命令（含环境与模型名，密钥打码）和终端输出追加保存到：

```text
evidence/personal_runs/artifacts/track_c/chapter4_run.txt
evidence/personal_runs/artifacts/track_c/chapter7_run.txt
```

5. 在模板的 `chapters.chapter4` 与 `chapters.chapter7` 填 `commands`（至少一条）、`outputs_file`、`done=true`、`reflection`（与平台第 4 站 `reflection_anchor.py`、第 8 站框架读码对照，写差异与踩坑）。`checklist` 四项全 `true`，`status=ready`、`passed=true`，然后运行校验器。

### 产出证据与通过标准

| 项 | 要求 |
|---|---|
| 版本 | `repo.commit` 精确为 `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e` |
| 两份输出 | `chapter4_run.txt`、`chapter7_run.txt` 存在、非空，包含命令与真实输出 |
| JSON | 两章 `done=true`、`commands` 非空、`outputs_file` 指向上述文件、`reflection` 非空且不少于 20 字（建议写 100 字以上） |
| 清单 | `commit_recorded`、`commands_recorded`、`outputs_saved`、`reflection_written` 全为 `true` |

密钥、手机号、内网地址等敏感信息不要写进输出文件；输出里贴报错也算证据，改到跑通再保存最终版，失败记录可写进 `reflection`。

## 维护约定

- 三条路径的模板与证据位已进 git；新增产物放对应 `artifacts/track_*` 子目录，随项目一起提交。
- 只有本人能改 `owner`、`model`、`team`、`chapters` 等事实字段；工具只回填路径与分数。
- 状态变化：`not_started` → `in_progress` → `ready`。`ready` 必须同时满足产物齐全与校验器通过；不满足就退回 `in_progress`，不要手写 `passed=true`。
- 三条路径全绿后，在 `coverage-gap.md` 把 G1、G8 的处理改为“已完成”并贴证据路径；BFCL/GAIA 的 G9 仍然独立，不由这三条路径代替。

---

作者：池鱼cy · 让AI更会用AI