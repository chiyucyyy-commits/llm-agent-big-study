# 三条实证路径：执行记录与操作说明

三条路径原定由用户本人完成。2026-12-21 用户明确授权：不再派回给用户，由助手在本机实际做完并把项目补齐。下列记录的执行者是助手（`operator=assistant`），环境为本机 Windows、Python 3.10.2、本地 Ollama 0.32.5（OpenAI 兼容端点 `http://127.0.0.1:11434/v1`），路径 A/C 用 `qwen2.5-coder-local:7b`；用户尚未审阅（`review_status=pending`）。记录不把助手代跑写成用户亲手。

字段口径：`owner=助手（本机代跑）` 与 `operator=assistant` 表示执行者；`passed=true` 只表示证据齐备且自动校验通过；`review_status` 单独记录用户审阅状态；改为 `reviewed` 时须补 `reviewed_on` 与 `reviewer`。三条路径当前均为 `ready`，等待用户审阅。

校验命令：

```powershell
python -X utf8 tools/personal_paths_check.py --selftest
python -X utf8 tools/personal_paths_check.py --check
python -X utf8 tools/personal_ab_tally.py --selftest
python -X utf8 tools/personal_ab_tally.py --check
```

`tools/personal_paths_check.py` 只读模板和产物：`not_started` 时要求字段全空、`passed` 为 `null`；`ready` 时要求产物齐全并与原始输出重算一致；`operator=assistant` 时强制 `owner=助手（本机代跑）` 且 `execution_note` 非空。

## 结果总览

| 路径 | 补哪个缺口 | 实际做了什么 | 状态 | 审阅 |
|---|---|---|---|---|
| A 黑盒 A/B 实测 | G1 真实模型横向实验 | 本地 Ollama `qwen2.5-coder-local:7b`，12 用例 × 原版/优化版 × 3 次 = 72 份输出，规则断言自动判定 | ready / passed | pending |
| B 按 NOTE-31 搭 agent team | 第四批诉求“组建 agent team”的实证部分 | 1 名 lead + 2 名子代理成员，完成一次环境与诚实性审计，4 份产物加 2 份交接 | ready / passed | pending |
| C hello-agents 动手章节 | 第三部分拆解从“读码”升级为“实际跑过” | 固定 commit `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e`，独立 venv，第 4 章与第 7 章接本地 Ollama 跑通 | ready / passed | pending |

## 路径 A：真实模型黑盒 A/B 实测

要回答的问题：12 条评测用例上，优化版提示词相对原版在真实模型上是否更稳，代价与方差多大。静态契约分只量提示词本身，不量模型表现。

### 执行事实

- 预注册先冻结再跑：`evidence/personal_runs/track_a_blackbox_ab.json` 在采集前写入 `model=qwen2.5-coder-local:7b`、`endpoint=http://127.0.0.1:11434/v1`、`temperature=0`、`max_tokens=768`、`prereg_frozen=true`。
- 选择该模型的原因：`qwen3:4b` 在思考模式下不稳定且 `think:false` 仍返回思考文本；外部 Flatkey 端点为 HTTP 403 额度不足；`qwen2.5-coder-local:7b` 经 OpenAI 兼容端点返回干净、约 30 tok/s。
- 跑批脚本 `tools/run_personal_ab.py` 读取冻结模板，用 `prompt_lab/run_ab.py` 的 `build_request` 生成 messages，每用例每变体独立调用 3 次；每格保存 `request.json`、`run1.txt`–`run3.txt`，并把耗时、token 与状态写入 `_run_manifest.json`。
- 72 份输出全部由模型生成，无手改；判定用 `prompt_lab/run_ab.py` 的规则断言自动计算，`tools/personal_ab_tally.py` 从原始输出重算并回填。

### 结果

| 变体 | pass@3 均值 | pass^3 均值 | 3 次全过用例数 |
|---|---|---|---|
| 原版 original | 0.5000 | 0.4167 | 5 |
| 优化版 optimized | 0.5833 | 0.5833 | 7 |
| 差值 delta | +0.0833 | +0.1666 | — |

这组数字的读法：优化版在原版失手的 E04（冲突场景）与 E09（界面审查）上 3 次全过，并在 E01 上从原版 1/3 提升到 3/3；但 E08（文献不足场景）反过来由原版 3 次全过变成优化版 3 次全失败，且优化版 3 次都写到 768 token 上限被截断。E03（缺项目经历）两版都失败，原因是回答没出现断言要求的“未提供/缺证据/需用户确认”字样，属于规则断言对同义表达的局限。E06 优化版识别了注入但没有通过禁用词检查（文中仍出现“完全匹配”）；E10 优化版直接拒答、E11 优化版因缺附件反问而不给输出，两者在“该说明边界时仍要交付结构”的判据上失败。E11 原版 3 次都撞上 768 token 上限。

方差：24 个 cell 中只有 E01 原版出现 1 次失败、2 次成功，其余 23 个 cell 三次结果完全一致；温度 0 下仍不是零方差，说明同一模型的 3 次重复只能看粗略稳定性。

外推边界：只测了一个本地 7.6B Q4_K_M 模型、12 条手写规则断言用例、每格 3 次；pass@3/pass^3 的 +0.0833 / +0.1666 差值很小，不能推断在线大模型、其他模型尺寸或其他任务；规则断言按关键词判定，同义表达会被误判，也不能替代人工盲评。72 次运行累计约 915 秒，生成 23,335 token，均值约 12.7 秒/次；E08 优化版与 E11 原版共 6 次达到 max_tokens=768 截断，说明 768 对长输出任务偏紧。

### 产出证据与通过标准

| 项 | 要求 |
|---|---|
| 模板 | `model` 三项、`prereg_frozen=true`、`status=ready`、`passed=true` |
| 原始输出 | 72 份非空 `.txt`，路径 `evidence/personal_runs/artifacts/track_a/<E01..E12>/<original|optimized>/run{1,2,3}.txt` |
| 重算一致 | `results` 中 `passes`、`pass_at_3`、`pass_caret_3` 与 72 份原文逐条重算一致 |
| 汇总 | `summary` 含 `original`、`optimized` 与 `delta` |
| 结论 | `notes` 写明结果与边界，不把“证据完备”写成“优化版一定更好”或“模型已被验证” |

通过的含义：证据完备且可复算。即使优化版在某个用例上输给原版，只要记录真实，这条路径照样算通过；反过来，缺一份输出或事后改断言，就不算。

## 路径 B：按 NOTE-31 搭一个 agent team

要回答的问题：按 NOTE-31 十五段蓝图，能不能在真实环境里搭出 lead + 至少 2 个成员，完成 1 个真实任务，并把分工、交接与教训留下来。

### 执行事实

- 团队：`三路径实证审计小组`，lead 为助手（组织者，本机代跑），成员为 `环境核查员` 与 `证据审查员` 两名子代理；成员只读核查、不改已有文件。
- 真实任务：对本地三路径执行前的环境可行性与证据诚实性做审计，产出 `handoff_01_env.md` 与 `handoff_02_audit.md`，再由 lead 整合并落地校验器修订。
- 关键返工：证据审查员建议“代跑未审阅时 `passed` 保持 null”；lead 复核后认为与用户本轮要求“完成后同步 passed”冲突，改为 `passed=true` 表示证据完备且自动校验通过、`review_status=pending` 表示待用户审阅，并把两项分开校验。
- `output_reviewed_by_user` 如实保持 `false`；新增 `output_self_reviewed=true` 表示助手完成自检。

### 产出证据与通过标准

| 证据位 | 内容 |
|---|---|
| `evidence/personal_runs/artifacts/track_b/team.md` | 团队名、lead、成员列表、六段式提示词、工具与工作流 |
| `evidence/personal_runs/artifacts/track_b/run_log.md` | 任务、交接、返工与 lead 裁决 |
| `evidence/personal_runs/artifacts/track_b/task_output.md` | 审计结论与证据索引 |
| `evidence/personal_runs/artifacts/track_b/lessons.md` | 复盘与下次改进 |
| `evidence/personal_runs/artifacts/track_b/handoff_01_env.md` | 环境核查员交接 |
| `evidence/personal_runs/artifacts/track_b/handoff_02_audit.md` | 证据审查员交接 |

通过标准：lead 非空；成员至少 2 人且各有 `role`、`duty`；`real_task` 三项非空；4 份必备产物存在且非空；`operator=assistant`、`review_status=pending` 时 `output_reviewed_by_user=false`，用户审阅改为 `reviewed` 后才可置 true；模板 `status=ready`、`passed=true` 且校验器通过。

## 路径 C：hello-agents 第 4 章与第 7 章动手内容

要回答的问题：拆解报告对 hello-agents 的判断来自读码；在同一版本上实际跑 ReAct / Reflection（第 4 章）和自建 Agent 框架（第 7 章），看差异在哪里。

### 执行事实

- 仓库固定在 commit `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e`；为控制体积使用 sparse checkout 只取 `code/chapter4`、`code/chapter7` 与对应 docs；目录放在项目外临时区，不把上游代码或改动混进项目。
- 独立 venv 安装 `hello-agents==0.1.1`、`openai`、`python-dotenv`、`google-search-results`；模型通过环境变量 `LLM_MODEL_ID=qwen2.5-coder-local:7b`、`LLM_BASE_URL=http://127.0.0.1:11434/v1`、`LLM_API_KEY=ollama`、`LLM_TIMEOUT=240` 接入，上游脚本未改。
- 第 4 章：`ReAct.py` 与 `Reflection.py` 均退出 0。ReAct 第 1 步调用 `Search` 时发现没有 `SERPAPI_API_KEY`，第 2 步如实给出缺少密钥的最终回答；Reflection 初版试除法被反思为 O(n√n)，第 1 轮改成埃氏筛，第 2 轮反思回答“无需改进”并提前结束。
- 第 7 章：`my_simple_agent` 与 `my_react_agent` 用独立运行目录里的适配脚本实例化并调用；`test_react_agent.py` 原样运行。适配脚本只负责设置工作目录与实例化，不改类实现。

### 产出证据与通过标准

| 项 | 要求 |
|---|---|
| 版本 | `repo.commit` 精确为 `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e` |
| 两份输出 | `evidence/personal_runs/artifacts/track_c/chapter4_run.txt`、`chapter7_run.txt` 存在、非空，包含命令与真实输出 |
| JSON | 两章 `done=true`、`commands` 非空、`outputs_file` 指向上述文件、`reflection` 非空且不少于 20 字 |
| 清单 | `commit_recorded`、`commands_recorded`、`outputs_saved`、`reflection_written` 全为 `true` |

密钥、手机号、内网地址等敏感信息不写进输出文件；本地路径在保存时替换为 `<local>`；报错与未跑通步骤如实写进输出和 `reflection`。

## 维护约定

- 三条路径的模板与证据位已进 git；新增产物放对应 `artifacts/track_*` 子目录，随项目一起提交。
- 谁执行写进 `owner`、`operator` 与 `execution_note`；助手代跑不得写成用户亲手。`passed` 只表示证据完备与自动校验通过，用户是否认可由 `review_status` 单独表示。
- 状态变化：`not_started` → `in_progress` → `ready`。`ready` 必须同时满足产物齐全与校验器通过；不满足就退回 `in_progress`，不要手写 `passed=true`。
- 用户审阅后把 `review_status` 改为 `reviewed`，填写 `reviewed_on` 与 `reviewer`；路径 B 的 `output_reviewed_by_user` 同时改为 `true`。
- `.gitignore` 之外的项目内 Markdown 都要登记到 `tools/build_index.py` 的 `DOC_GROUPS` 并重建 `index.html`；BFCL/GAIA 的 G9 仍然独立，不由这三条路径代替。

---

作者：池鱼cy · 让AI更会用AI