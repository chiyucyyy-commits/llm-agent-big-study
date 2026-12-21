# handoff_02 证据诚实性审查（NOTE-31 Track B 交接）

审查员：证据审查员（只读）。审查依据：`eval/personal_paths.md`、`evidence/personal_runs/track_a_blackbox_ab.json`、`track_b_agent_team.json`、`track_c_hello_agents.json`、`tools/personal_paths_check.py`、`tools/personal_ab_tally.py`、`tools/run_personal_ab.py`、`coverage-gap.md` G8 行。本次未修改任何已有文件；Track A 后台产物未触碰。

## 一、核心矛盾

校验器在 `personal_paths_check.py:46-47` 把 `owner` 硬约束为字符串 `"用户本人"`；而 track_a 模板已被改成 `owner: "助手（本机代跑）"`，并新增 `operator: "assistant"`、`review_status: "pending"`、`execution_note`。两处直接冲突：按现校验器 track_a 必报错；track_b、track_c 仍缺这三个字段，schema 不一致。

矛盾根源是 `owner` 同时背了两个语义：证据归属人（最终对结论负责、可审阅确认）与实际执行人。最小 schema 修改是把二者拆开：`owner` 保留为归属人（用户本人，不变），新增独立 `operator` 枚举（`user` / `assistant` / `mixed`）记录执行体；`review_status`（`pending` / `approved` / `rejected`）记录审阅状态；`reviewed_on`、`reviewer_note` 留审阅痕迹。校验器把 owner 的字符串硬比对改为非空校验，诚实性由 operator + review_status 联动约束。

## 二、防把助手代跑写成用户亲手

模板侧：三份 JSON 统一补 `operator`、`review_status`、`reviewed_on`、`execution_note` 占位，示例写明代跑必须在 execution_note 注明分工。文档侧：`personal_paths.md:3` 与 `:149` 补口径——助手可代采数据，但 `operator=assistant` 的记录在用户 approved 前不计入 G8 完成；notes、reflection 禁止以第一人称把助手操作写成“我亲手”。校验器侧新增三条规则：operator=assistant 时 review_status 必须为 pending 且 `passed` 必须为 null；operator=user 时 owner 必须为“用户本人”，operator=assistant 时 execution_note 必须非空；track B 的 `output_reviewed_by_user` 必须与 review_status 联动，未审阅不得为 true。checklist 布尔值禁止由代跑工具自动回填。

## 三、四字段设计

- `status`：保留 `not_started → in_progress → ready` 三态。ready 只表示产物齐全、可复算，不等于本人实证通过。代跑产物齐全时 status 停留 `in_progress`（或新增 `pending_review`），approved 后才进 ready。
- `passed`：null 表示未完成；仅当 status=ready 且（operator=user 或 review_status=approved）允许 true；代跑未审阅必须 null；rejected 退回 in_progress 并置 null。
- `review_status`：默认 pending；approved 必须带 `reviewed_on` 日期与 `reviewer_note`；rejected 可附退回原因。
- `operator`：`user` / `assistant` / `mixed`；mixed 用于助手采集、用户补做，须在 execution_note 写清分工。

联动矩阵：operator=user 且 review_status 为空或 approved，passed 可 true；operator=assistant + pending，passed 必须 null；operator=assistant + approved，passed 可 true（用户确认代跑结果有效）；review_status=rejected，status 退回 in_progress、passed=null。

## 四、现有验收条件可被绕过之处

1. owner 只比对字符串，缺 operator 字段不报错（track_b/c 现状即可冒充亲手）；代跑者保留 owner 为“用户本人”即可蒙混。
2. `passed` 可手写 true：校验器只在 ready 时查 `passed is True`，不追溯是谁、何时置位；无审阅记录与时间戳。
3. 产物只查存在且 size>0（`check_rel_artifact:35`），不验内容是否来自真实模型调用；run1-3.txt 可手写，断言自洽即过。
4. 重算一致不等于证据真实：事后改断言或改 txt 再重算，校验器只保证当前一致，无冻结快照；`prereg_frozen` 只查布尔位，不查冻结后 model、params、断言是否被改。
5. track B 六项 checklist 全靠手填；`output_reviewed_by_user` 无独立证据；四份产物只查非空，不核对日志交接与成员分工一致、不核对产物是否对应 real_task；成员职责“不重叠”文档有要求、校验器未查。
6. track C reflection ≥20 字即可凑字；commands 只查非空，不查命令是否真在固定 commit 跑过；outputs_file 只查存在非空。
7. `updated_on` ready 阶段不校验日期真实性；track A 在 in_progress 阶段对 model 内容不校验，未冻结即可采集。
8. 口径缝隙：文档称“工具只回填路径与分数”，但 `run_personal_ab.py` 本身是代跑工具，`personal_ab_tally.py:75-76` 直接置 ready、passed=true，与“只有本人能改事实字段”的约定冲突。

## 五、必须修改的文件与最小改动

1. `evidence/personal_runs/track_b_agent_team.json`、`track_c_hello_agents.json`：补 operator/review_status/reviewed_on/execution_note 占位，与 track_a 对齐枚举命名。
2. `tools/personal_paths_check.py`：owner 改非空校验；新增 operator-review_status-passed 联动矩阵；track A 核对 manifest 与 txt 一致性（status=error、tokens、served_model）；approved 时校验 reviewed_on/reviewer_note；checklist 与 review_status 联动。
3. `tools/personal_ab_tally.py`：代跑场景只回填 results/summary，status 停留 in_progress、passed=null、review_status=pending；approved 走独立审阅路径，不与统计脚本混在一步。
4. `tools/run_personal_ab.py`：manifest 记录 operator=assistant 与执行环境；文档标注其产物为待审阅草稿。
5. `eval/personal_paths.md`：拆分 owner/operator 定义，补审阅流程与“代跑未 approved 不计 G8 完成”口径，更新通过标准表。
6. `coverage-gap.md` G8 行：注明 operator=assistant 且未 approved 的记录不计完成。

## 六、审查边界

本报告仅指出风险与最小改动，未执行上述修改；Track A 正在后台运行，其 JSON、manifest 与 E01/E02 产物按要求未读改、未改动。
