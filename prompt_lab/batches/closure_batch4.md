# 第四批材料落地闭环（B4-01 至 B4-48）

口径：逐项写“材料 → 落点（项目实体） → 验证 → 判定”。落点指讲义、复现、诊断题、评测用例、工具、外生态、sources 编号、覆盖差距或提示词库；只登记不落地的写明理由。台账原始登记见 `data/intake_ledger.json`，批次报告见 `prompt_lab/batches/notes_batch4.md`。

判定汇总：48 项中，15 项进入项目实体（6 条提示词入库、1 项深度拆解与双复现、7 项讲义或研究报告落地、1 项流程设施），3 项去重，6 项 X 线索不可达只留档，24 项生态或设计资源只登记。

## 一、逐项闭环表

| ID | 材料 | 落点 | 验证 | 判定与只登记理由 |
|---|---|---|---|---|
| B4-01 | spannercg（代码图谱） | `docs/sources.md#S78`、`docs/external_landscape.md` 第七节、`evidence/batch4_links_snapshot.json` | S78 行存在；快照 verified；`audit_agent_surface.py` 过 | 只登记：编码 Agent 的代码库上下文基建，不在十站五层主线，无本地复现 |
| B4-02 | datawhalechina/hello-agents | `docs/sources.md#S79` 与 `#S100`；`research/hello_agents/拆解报告.md`、`evidence.json`；第 2 站 §7、第 3 站 §6、第 4 站 §5/§6、第 5 站 §6、第 6 站 §6、第 7 站 §10、第 8 站 §5、第 9 站 §6；`gssc_budget.py`、`reflection_anchor.py`；S7-Q5；第 7 站 `failure.md` 补充样本；`docs/coverage-gap.md` 第八节与 G8/G9；`eval/personal_paths.md` 路径 C | `build_repro_runs.py` 13/13 pass；`run_ab.py --selftest`；`validate_platform.py`；`personal_paths_check.py` | 深度拆解并落地：第 4、8、9、12 章吸收为复现/讲义/题，低代码、全框架、RL 训练、综合项目只作选读或不做（见拆解报告） |
| B4-03 | 口述成文共创要求 | `prompt_lab/prompts.json#NOTE-26`、`library.md`、`prompt_lab/batches/notes_batch4.md` | 提示词库 52 条；`prompt_library_eval.json` 记录该条静态分 | 入库（提示词实体） |
| B4-04 | 认知上限 + 最近发展区 | `prompt_lab/prompts.json#NOTE-27`、`library.md` | 同上 | 入库 |
| B4-05 | 狂想式工程指令四则 | `prompt_lab/prompts.json#NOTE-28`、`library.md` | 同上 | 入库 |
| B4-06 | X @0xCodez 帖文 | `prompt_lab/batches/notes_batch4.md` 线索表；`evidence/batch4_links_snapshot.json` 记 unreachable | 快照状态 unreachable；`intake_check.py --check` | 只留档：登录墙未打开，不作证据 |
| B4-07 | Copybook | `docs/sources.md#S80`、`docs/external_landscape.md`、`prompt_lab/notes/notes_ideas.md` 第十二节 | S80 行；快照 verified | 只登记：提示词资源站，无对照实验，仅作导航 |
| B4-08 | 文本审计提示词英文版 | `prompt_lab/prompts.json#CHAT-07` | CHAT-07 已在 52 条内；`prompt_lab/batches/notes_batch4.md` 去重结论 | 去重，不新建条目 |
| B4-09 | Scrolltide 网站模板 | `prompt_lab/notes/notes_ideas.md` 第十二节、`evidence/batch4_links_snapshot.json` | 快照 verified；链接在资源索引内 | 只登记：UI 视觉资源，平台没有设计站 |
| B4-10 | Navbar Gallery | 同 B4-09 | 同上 | 只登记：同上 |
| B4-11 | Scrolltide React 组件 | 同 B4-09 | 同上 | 只登记：同上 |
| B4-12 | Footer.design | 同 B4-09 | 同上 | 只登记：同上 |
| B4-13 | Scrolltide WebGL 背景 | 同 B4-09 | 同上 | 只登记：同上 |
| B4-14 | Refero Styles | 同 B4-09 | 同上 | 只登记：同上 |
| B4-15 | Scrolltide 仪表盘 | 同 B4-09 | 同上 | 只登记：同上 |
| B4-16 | Lucide 图标库 | `prompt_lab/notes/notes_ideas.md` 第十二节、`prompt_lab/library.md#NOTE-22` | NOTE-22 已有；快照 verified | 资源索引 + 既有条目引用，不新增 |
| B4-17 | the-shop/mitnc | `docs/sources.md#S81`、`docs/external_landscape.md` | S81 行；快照 verified | 只登记：许可证文本项目，生态坐标 |
| B4-18 | HKUDS/nanobot | `docs/external_landscape.md` 2.6 节、`evidence/batch4_links_snapshot.json` | 2.6 节已有条目；快照更新 | 去重，只更新快照 |
| B4-19 | X @jasonbuildai 帖文 | `prompt_lab/batches/notes_batch4.md`、快照 | 快照 unreachable | 只留档：登录墙 |
| B4-20 | X @chengyongru 帖文 | 同 B4-19 | 同上 | 只留档：登录墙 |
| B4-21 | PixVerseAI/enterprise 插件 | `docs/sources.md#S82`、`docs/external_landscape.md` | S82 行；快照 verified | 只登记：视频插件，超出十站范围（G2） |
| B4-22 | promptfoo | `docs/sources.md#S37`、`evidence/batch4_links_snapshot.json` | S37 原有；快照更新 | 去重，不新建来源 |
| B4-23 | 精简思考令牌指令 | `prompt_lab/notes/notes_ideas.md` 第十三节、第 1 站 §9 第 7 条 | 讲义出现 B4-23；`validate_platform.py` 过 | 讲义一句：口述线索标【缺】，不入提示词库；核查交给外部校验 |
| B4-24 | 本地小模型委派规则 | `prompt_lab/prompts.json#NOTE-29`、`library.md` | 52 条内；静态分记录 | 入库 |
| B4-25 | X @ErwinWu000 帖文 | `prompt_lab/batches/notes_batch4.md`、快照 | 快照 unreachable | 只留档：登录墙 |
| B4-26 | confident-ai/deepeval | `docs/sources.md#S84`、`docs/external_landscape.md`、第 7 站 §10 工具线索 | S84 行；讲义出现 S84；快照 verified | 来源 + 讲义一句：未安装未运行，工具线索 |
| B4-27 | NVIDIA/garak | `docs/sources.md#S85`、`docs/external_landscape.md`、第 7 站 §10 | S85 行；快照 verified | 来源 + 讲义一句：安全探测工具线索，未运行 |
| B4-28 | Freehand（arXiv 2612.02442） | `docs/sources.md#S86`、`docs/external_landscape.md`、第 4 站 §6 选读 | S86 行；快照 verified；讲义出现 S86 | 来源 + 讲义选读：论文结论自述，未复现 |
| B4-29 | dsh-infinite-gen-n | `docs/sources.md#S83`、`docs/external_landscape.md` | S83 行；快照 verified | 只登记：dsh 插件，生态坐标 |
| B4-30 | jailbreaks 越狱提示词集合 | `docs/sources.md#S98`、`docs/external_landscape.md` | S98 行；快照 verified | 只登记：风险坐标，不引入讲义与复现 |
| B4-31 | f/prompts.chat | `docs/sources.md#S87`、`docs/external_landscape.md` | S87 行；快照 verified | 只登记：提示词大库，未逐条核对，仅导航 |
| B4-32 | 德语去 AI 味写作 Skill | `prompt_lab/prompts.json#NOTE-30`、`library.md` | 52 条内；静态分记录 | 入库 |
| B4-33 | X @iykshani 帖文 | `prompt_lab/batches/notes_batch4.md`、快照 | 快照 unreachable | 只留档：登录墙 |
| B4-34 | DoubaoWorkGuide | `docs/sources.md#S88`、`docs/external_landscape.md` | S88 行；快照 verified | 只登记：中文实践指南，未逐篇核对 |
| B4-35 | Jamailar/Beav | `docs/sources.md#S99`、`docs/external_landscape.md` | S99 行；快照 verified | 只登记：运营工作台，生态坐标 |
| B4-36 | digital-human-koubo | `docs/sources.md#S90`、`docs/external_landscape.md` | S90 行；快照 verified | 只登记：数字人视频，G2 边界外 |
| B4-37 | openmotion | `docs/sources.md#S91`、`docs/external_landscape.md` | S91 行；快照 verified | 只登记：动效图形，G2 |
| B4-38 | OpenMAIC | `docs/sources.md#S92`、`docs/external_landscape.md` | S92 行；快照 verified | 只登记：互动课堂平台，G3 |
| B4-39 | p-e-w/heretic | `docs/sources.md#S89`、`docs/external_landscape.md` | S89 行；快照记 archived | 只登记：免训练模型改写，G4 边界外，已归档 |
| B4-40 | MinerU | `docs/sources.md#S93`、`docs/external_landscape.md`、第 2 站 §3 上游解析一句 | S93 行；讲义出现 S93；快照 verified | 来源 + 讲义一句：未接入，只提醒抽检解析质量 |
| B4-41 | The bitter lesson for agent memory | `docs/sources.md#S94`、`prompt_lab/notes/notes_ideas.md`、第 5 站 §6 对照 | S94 行；讲义出现 S94；快照 verified | 来源 + 讲义对照：作者自述，未复现，只作选读线索 |
| B4-42 | X @mentalium_ 帖文 | `prompt_lab/batches/notes_batch4.md`、快照 | 快照 unreachable | 只留档：登录墙 |
| B4-43 | 两条纠错分流（硬检查 / 前置规则） | `prompt_lab/notes/notes_ideas.md` 第十三节、`research/agent_surface_and_rea/调研报告_指令面治理.md` | 调研报告存在且含硬检查相关段落；`audit_agent_surface.py` 过 | 已入研究报告实体，不停在随手记 |
| B4-44 | My AI Handbooks | `docs/sources.md#S95`、`docs/external_landscape.md` | S95 行；快照 verified | 只登记：个人手册合集，导航 |
| B4-45 | qoder-trae-workbuddy-switch | `docs/sources.md#S96`、`docs/external_landscape.md` | S96 行；快照 verified | 只登记：账号切换桌面工具，不属 Agent 机制 |
| B4-46 | pen.dev | `docs/sources.md#S97`、`docs/external_landscape.md` | S97 行；快照 verified | 只登记：设计画布，G2/视觉边界外 |
| B4-47 | AI 团队架构蓝图截图（NOTE-31） | `prompt_lab/prompts.json#NOTE-31`、`library.md`、`eval/personal_paths.md` 路径 B、`evidence/personal_runs/track_b_agent_team.json`、`tools/personal_paths_check.py` | 52 条内；`personal_paths_check.py --check` 通过 | 入库 + 路径 B 后续由助手在本机真实搭建并留证，待用户审阅 |
| B4-48 | 第四批诉求（agent team + 长期入库） | `prompt_lab/intake_playbook.md`、`tools/intake_check.py`、`data/intake_ledger.json`、`prompt_lab/batches/closure_batch4.md`、`tools/personal_paths_check.py`、`tools/personal_ab_tally.py`、`docs/coverage-gap.md` G8/G9 | `intake_check.py --check` 0 errors；四个校验器全过 | 流程诉求已落成 SOP、校验器与实证路径模板；团队搭建转入路径 B，后由助手本机代跑完成，待用户审阅 |

## 二、验证口径

- 机制类落点：`python -X utf8 tools/build_repro_runs.py` 全 13 条 pass（新复现的输出与 expected 逐字对照，并在 `evidence/repro_runs.json` 记录哈希）。
- 结构与口径：`python -X utf8 tools/validate_platform.py`、`tools/audit_agent_surface.py --check`、`tools/intake_check.py --check`、`prompt_lab/run_ab.py --selftest`、`tools/personal_paths_check.py --check` 全部通过。
- 来源类落点：`docs/sources.md` 的 S78–S100 均有行；链接状态见 `evidence/batch4_links_snapshot.json`（S100 为 GitHub API 实查）。
- 用户实证类落点：先建模板与检查器；三条路径后续由助手在本机代跑完成（`operator=assistant`，`review_status=pending`），状态 `ready`，说明见 `eval/personal_paths.md`。

---

作者：池鱼cy · 让AI更会用AI