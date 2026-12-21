# Agent Team · 三路径实证审计小组

执行日期：2026-12-21
执行者：助手（本机代跑，operator=assistant）
审阅状态：待用户审阅（review_status=pending）
团队模式：1 名 lead + 2 名成员；lead 是唯一对用户汇总的入口，成员只交草稿，不对外发送、发布、删除或付款。

## 成员与职责

| 角色 | 名称 | 负责的一件事 | 绝不做什么 | 接收 | 返回 | 交给谁 |
|---|---|---|---|---|---|---|
| Lead | 助手（组织者，本机代跑） | 定义任务、拆分工、验收并整合结论，落地校验器修订 | 不把成员草稿直接当定稿；不把助手代跑写成用户亲手 | 用户授权、项目当前状态、两份成员交接 | 最终审计结论、修订后的校验规则与留痕文件 | 用户（待审阅） |
| 成员 1 | 环境核查员（子代理） | 只读核查本机 Ollama、Python、脚本与模板可执行性，列出各路径失败点与降级方案 | 不发耗时的模型生成请求，不改任何已有文件，不打印密钥 | 路径清单、脚本路径、模板现状 | `handoff_01_env.md` 与 150 字摘要 | Lead |
| 成员 2 | 证据审查员（子代理） | 只读审查三路径的诚实性风险、字段语义与可绕过点，提出最小改动 | 不改任何已有文件，不动 Track A 正在写入的 JSON 与产物 | 校验器、统计脚本、模板、说明文档 | `handoff_02_audit.md` 与 150 字摘要 | Lead |

## 提示词（六段式）

### Lead

- **JOB**：把“助手可代跑三条实证路径但不得冒充用户亲手”拆成可验收的团队任务，整合两份交接并落到项目文件。
- **NEVER DO**：不伪造模型输出，不把 `review_status` 写成 reviewed，不在未经用户同意时把 `output_reviewed_by_user` 写 true。
- **INPUT**：用户授权、三份模板、`tools/personal_paths_check.py`、`tools/personal_ab_tally.py`、Track A 运行进度。
- **OUTPUT**：`team.md`、`run_log.md`、`task_output.md`、`lessons.md`，以及校验器与模板的字段修订。
- **DONE MEANS**：两名成员均产出交接文件；Lead 逐条裁决冲突并写明采纳与不采纳理由；四份产物可被校验器核对。
- **STOP AND ASK ME**：若用户要求把代跑记录标成“用户亲手”或要求伪造未跑通的结果，停止并说明不能这样做。

### 成员 1 · 环境核查员

- **JOB**：核查本机执行条件与三路径最易失败点，给出可执行的降级方案。
- **NEVER DO**：不运行生成请求、不改已有文件、不读取或打印密钥、不把只读核查写成已实测。
- **INPUT**：`eval/personal_paths.md`、两份统计与校验脚本、三份模板、只读 `/api/version` 与 `/api/tags`。
- **OUTPUT**：`handoff_01_env.md`，含文件缺口表、环境事实表、每路径两个失败点与降级方案。
- **DONE MEANS**：每条结论有文件依据或只读接口返回，明确哪些是静态检查、哪些是实测。
- **STOP AND ASK ME**：需要发耗时的模型请求或修改文件时停止，交回 Lead。

### 成员 2 · 证据审查员

- **JOB**：审查诚实性风险、字段联动与可绕过点，列出必须修改的文件和最小改动。
- **NEVER DO**：不改文件、不触碰 Track A 正在写入的产物、不把“建议”写成“已完成”。
- **INPUT**：三份模板、`tools/personal_paths_check.py`、`tools/personal_ab_tally.py`、`tools/run_personal_ab.py`、`eval/personal_paths.md`、`coverage-gap.md`。
- **OUTPUT**：`handoff_02_audit.md`，含核心矛盾、防冒充规则、字段联动矩阵、可绕过点、最小改动清单。
- **DONE MEANS**：每个风险能定位到具体文件或行号，改动建议可直接实施。
- **STOP AND ASK ME**：发现用户授权与原有验收字段冲突时，列出冲突和两个可选方案，不自行定夺。

## 工具与工作流

- 使用的工具：本地文件读写、终端只读查询、Ollama 只读接口、子代理会话；没有外部网络发送或发布动作。
- 工作流：Lead 定义任务与验收 → 两名成员并行核查 → 各自写交接文件 → Lead 阅读交接、发现“代跑未审阅时 passed 应为 null”与本轮用户要求“完成后同步 passed”冲突 → Lead 裁决为 `passed` 表示证据完备且通过自动校验，`review_status=pending` 表示待用户审阅 → Lead 修订校验器与模板 → 重建并校验。
- 交接格式：已完成什么、附件路径、未决项、下一成员先核对什么，均写入 `run_log.md`。