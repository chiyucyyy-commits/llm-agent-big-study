# LLM Agent Big Study · 2027-01 PRD：30 天冷启动与「第二关」验收层

> 状态：v0.1 草案（待用户拍板；【待确认 Qn】按 §9 推荐默认理解）｜快照：2027-01-01（UTC+8）｜需求源：`research/competitive_analysis_2027-01/竞品分析报告.md` §六–§七（30 天行动 P0-1…P2-4）｜原语取舍：anthropic-architect（§8）｜口径：只定义需求、边界与验收，不改业务代码；材料无法确认处标【待确认】，不编造需求与数字；竞品数字均为 2027-01-01 快照。

## 0. 结论先行

- 本迭代只做一件事：把已有的「可验证性」资产（复现全部一致、rubric 硬门禁、失败样本、Agent 可读契约）搬到首屏、做成默认入口、送到头部教程的存量学习者面前；**30 天不新增站、不铺新领域**。
- 13 条需求分 3 个窗口：第 1 周 **P0**（R1–R4 首屏自证）→ 第 2–3 周 **P1**（R5–R9 入口与传播资产）→ 第 4 周 **P2**（R10–R13 发行与度量）。
- 定位：低门槛 × 高严格度——「学完头部教程，来这里确认你是真会，还是看懂了。」
- 原语（anthropic-architect）：只用**直接提示词 + 静态文档 + 确定性本地脚本**；不引入 Agent/Subagent、Skill 运行时、MCP、后端、数据库或账号。
- 两个先拍板的冲突：**README 只余 426 B**（15,958/16,384 B）装不下 P0+P1 新增文案【Q1】；**报告要打的 v1.1.0 与已有 tag / CITATION 1.1.0 冲突**【Q3】。
- 不编造目标：材料未给 star/增长目标 → 不设硬目标，只看可观测代理指标与既有验收断言。

## 1. 背景

### 1.1 现状资产（2027-01-01 实测）

| 资产 | 读数 | 证据 |
|---|---|---|
| 学习站 | 10 站（00–09），五层骨架（Prompt/Context/Harness/Loop/Graph），每站五件套 | `README.md`、`docs/roadmap.md` |
| 内嵌文档 | 83 篇 | `docs/audits/2027-01-01-architecture-review.md` |
| 复现快照 | `all_pass=true`，21/21 pass（README/CHANGELOG 仍写 20/20，待收口统一） | `evidence/repro_runs.json` |
| 提示词 | 64 条双语；10 维静态契约 5.02 → 19.02（10/10 不变量） | `evidence/prompt_library_eval.json` |
| 概念 / 词典 / 速记卡 | 60 节点 / 141 关系；280 术语；28 张 | `data/roadmap.json`、`data/concept_glossary.json`、`data/flashcards.json` |
| Agent 轨 | `AGENTS.md` + 能力规范 / IO 与失败回退契约 + AC-01…AC-13 + 离线判定器 | `agent/evals/basic-checks.jsonl`、`agent/evals/run_checks.py` |
| 评测 | 前测 22 题 100 分（限时 45 分钟）；第 9 站 rubric 80 分 + 5 条硬门禁；后测 3 条一票否决 | `eval/pre_test.json`、`eval/rubric_capstone.md` |
| 评分工具 | `tools/score_test.py <test_json> <answers_json> [--manual] [--out]`；示例答题卡已有 | `eval/answer_sheet.example.json` |

### 1.2 市场格局与定位（截至 2027-01-01 快照）

- 饱和赛道：hello-agents 89,930★ / 11,232 fork；微软 AI Agents for Beginners 82,878★；李博杰《深入理解 AI Agent》61,329★；HF Agents Course 36,274★；极客时间课到手价 ¥98、182 人已学；观察名单 learn-claude-code 81,921★。
- 本站 0★ / 0 fork / 0 open issues，2026-12-22 创建（第 10 天）。正面拼「更多章节 / 框架 / 视频 / 社区」没有胜算。
- 空象限：**低门槛 × 高严格度**。三个机会：① 可验证的「第二关」验收层；② 零依赖离线 = 课堂/学习小组/内网唯一选择；③ Agent 可读教材 + 证据品牌。
- 话术病灶：现主标题「让AI更会用AI…」是抽象口号；五家竞品标题都是「对象 + 结果 + 形态」。

### 1.3 核心问题（需求由头）

① 首屏没回答「我是谁/学完能做什么/凭什么信/比别家强在哪」；② 信任信息（20/20 复现、零依赖、评分门禁）埋太深；③ 前测已是能力但不是默认入口；④ 与头部教程的关系没写清；⑤ 0★ 冷启动缺发行与度量动作。

### 1.4 材料

竞品分析报告与同目录 `evidence.json`（2027-01-01，需求源）；`README.md`、`docs/roadmap.md`、`docs/coverage-gap.md`、`docs/open_source_prototypes.md`（现状与 G1–G5 边界）；`docs/audits/2027-01-01-architecture-review.md`（架构基线）；门禁脚本与 `.github/workflows/validate.yml`；`eval/` 前测文件；anthropic-architect skill（方法）。

## 2. 目标用户

| # | 用户群 | 前置 / 画像 | 要完成的任务 | 当前替代 | 本迭代 |
|---|---|---|---|---|---|
| U1 | 零基础小白 / 自学者 | 只要 Python 3.10+ 与浏览器；无 Key、无账号 | 5 分钟跑通闭环；知道哪站会/不会 | 视频课、照抄教程 | R1–R3、R5、R7 |
| U2 | 有编程基础的开发者 / 学生 | 会 Python，打基本功、求职 | 系统学五层，能写能评 | hello-agents、李博杰书、HF | R1、R3、R4、R6 |
| U3 | **学完头部教程的验收者**（重点） | 已读 hello-agents / 微软 / HF / 李博杰之一 | 确认「真会」还是「看懂了」 | 各课 quiz，无门禁 | R4、R5、R6 |
| U4 | **教师 / 助教与学习小组组织者**（重点） | 45 分钟一课时；机房常无网 | 低摩擦开课、可打印评测 | 自制讲义、视频课 | R3、R5、R7 |
| U5 | Agent / 编程工具用户 | 用 Claude Code / Codex / Cursor 自学 | 让 AI 助手带着读、按自检出题 | 无 | R8 |

- **非目标用户**（P0-3 写明「去哪学」）：想直接学 Coze/Dify 搭产品、想学 Agentic RL 训练、想要视频课/证书/答疑社群的人 → 分别导流极客时间/hello-agents 第 5 章、hello-agents 第 11 章/李博杰书、微软 18 课/HF/极客时间；外链逐条验链【Q13】。
- **证据缺口**：无本站真实用户调研（0★、无埋点），人群优先级为【推】；U3/U4 并重还是分先后【Q15，推荐：并列，文案先讲验收者】。

## 3. 核心需求

R1–R13 一一对应竞品分析 §七 的 P0-1…P2-4（R1↔P0-1 … R13↔P2-4），不新增材料之外的需求。

### E1 首屏自证（P0 · 第 1 周）

- **R1 重写首屏定位句（P0-1｜U1–U3）**：README 首段三行内说清 给谁（零基础小白与开发者、教学者）+ 学完能做什么（10 站手搓可验证的 Agent 基本功）+ 凭什么信（零依赖离线 / 20/20 复现 / 5 分钟跑通）；品牌句「让AI更会用AI」降为副标；首屏 ≥3 个数字证据且与门禁对账。现状：首段是口号 + 徽章。验收 §7 R1。预算【Q1】。
- **R2 加「60 秒自证」区块（P0-2｜U1–U4）**：首屏放一条可复制命令（`python -X utf8 examples/01-hello-agent/hello_agent.py --selftest` 或 `python -X utf8 tools/check_repro_offline.py`）+ 预期输出要点 + 「无需 API Key / 无需联网 / 零第三方依赖」；「60 秒」以实测为准。现状：README 有「5 分钟快速开始」，不在首屏。验收 §7 R2；口径【Q5】。
- **R3 加「适合谁 / 不适合谁」双栏（P0-3｜U1–U5 + 非目标）**：适合——零基础、打基本功、离线教学、要评测证据；不适合——想直接学 Coze/Dify 搭产品、想学 Agentic RL、要视频课与证书 → 每项给「去哪学」链接；不贬低竞品。现状：只有角色表，没有「不适合谁」。验收 §7 R3。
- **R4 6 行导学表：与头部教程的关系（P0-4｜U2–U4）**：README 或 `docs/roadmap.md` 顶部：先用本站打底 → 广度去 hello-agents → 英文/视频去微软 → 证书/榜单去 HF → 体系深度读李博杰 → 低代码看极客时间 / 第 5 章选读；每行有链接与先修/后修建议。验收 §7 R4。

### E2 入口与传播资产（P1 · 第 2–3 周）

- **R5 前测诊断做成默认 CTA（P1-1｜U1–U4）**：README 顶部与 `index.html` 首页 Hero 放「先做前测 → 拿到你的分站诊断画像」；给一条命令跑 `tools/score_test.py`；新增一页「前测说明 / 诊断画像怎么读」。已有：题面/JSON、评分脚本、示例答题卡、示例人工分；缺：说明页、1 个示例诊断输出、CTA。功能点：首页到能提交前测 ≤3 次点击；Hero 走 `tools/index_template/` 模板重建、不手改 `index.html`【Q12】；时长口径【Q4】。验收 §7 R5。
- **R6 「学完头部教程，来这验一验」对照页（P1-2｜U3）**：新增公开对照页（docs/ 下，登记 `tools/build_index.py` 的 DOC_GROUPS）：hello-agents 16 章 / 微软 18 课 / HF 4+3 单元 / 李博杰 10 章 ↔ 本站十站 ↔ 诊断题；附 hello-agents 第 7 章公开靶子实测引用，不复制上游代码；≥10 个映射。登记后内嵌 83→84，数字口径同步【Q9】。验收 §7 R6。
- **R7 「1 课时教学包」（P1-3｜U4）**：45 分钟教案（第 0 站 + 第 1 站 + 1 道诊断题）、可打印前测/后测、答案卡、rubric、离线自检命令、课堂无网说明。落点 `human/teaching/` 或 docs/ 下单页【Q8，推荐 docs/】；命令可离线执行且被 `tools/check_repro_offline.py` 或 `--selftest` 覆盖；真人试讲【Q11】。验收 §7 R7。
- **R8 「Agent 读者入口」（P1-4｜U5）**：README 加段「把仓库交给你的 AI 编程助手：先读 `AGENTS.md`，再运行 `python -X utf8 agent/evals/run_checks.py --selftest`」+ 可复制提示词块（让 Agent 按 AGENTS.md 带读第 0 站并出 3 题）。已有：`AGENTS.md`（常驻 ≤2,048 B）、`agent/capabilities/reasoning.md`、`agent/protocols/io-schema.md`、`agent/protocols/error-handling.md`、AC-01…AC-13、`agent/evals/run_checks.py`；缺：README 段、提示词块、一次外部 Agent 实测。报告笔误 AGENT.md → 统一 `AGENTS.md`【Q14】。验收 §7 R8。
- **R9 两渠道首发 + 一次社区联动（P1-5｜U3–U4 触达）**：2 个中文渠道发同一篇首发文（例：「零依赖、离线、带门禁：10 站把 LLM Agent 基本功练到能验收」）；hello-agents Discussions/Issues 以「第 7 章公开靶子复现对账」做一次非广告式分享。渠道二选一（掘金+知乎 / V2EX+即刻）【Q7，用户拍板】；不贬低、不硬广。验收 §7 R9。

### E3 发行与度量（P2 · 第 4 周与之后）

- **R10 正式发版（P2-1）**：GitHub Release（版本【Q3】）+ Release notes「60 秒自证 + 3 个新入口」+ GitHub Pages 首页可打开 + `CITATION.cff` 与 git tag 一致。
- **R11 种子 issue / 讨论区（P2-2）**：8–10 个 good-first-issue（每条 ≤1 小时：勘误、某站复现对账、REF 行号复核）；Discussions 分类 Show and tell / 勘误 / 学习打卡。已有 `.github/CONTRIBUTING.md` 与 Issue 模板。
- **R12 月度指标与《30 天复盘》（P2-3）**：记录 stars/forks、14 天 traffic（views/clones/referrers）、open issues、PR 数、前测示例下载数【Q10】；不看前测完成率；月末 1 页复盘；竞争快照季度更新。
- **R13 可选英文 README（P2-4，条件触发）**：海外 referrer 出现才扩写现有 English overview；无数据不做。

## 4. 功能优先级

| 优先级 | 需求 | 交付物 | 依赖 | 对外动作 |
|---|---|---|---|---|
| P0（第 1 周） | R1–R4 | README 首屏改造（定位句 / 60 秒自证 / 适合谁 / 导学表） | — | 否 |
| P1（第 2–3 周） | R5–R8 | 前测 CTA 与说明页、对照页、教学包、Agent 入口 | R1；Q4/Q8/Q9/Q12 | 否 |
| P1 | R9 | 2 篇首发文 + 1 次社区对账 | R6、R7 | **是**（Q7） |
| P2（第 4 周） | R10–R12 | Release、种子 issue/Discussions、《30 天复盘》 | R1–R9；Q3/Q6/Q10 | **是**（R10/R11） |
| 条件 | R13 | 英文 README | 海外 referrer | 是 |

- 排序规则：时间冲突**先保 P0 再保 P1，P2 可顺延，不压缩 P0 验收**；对外动作需用户拍板，内容准备可由助手独立完成；R13 不出数据即关闭不算未完成。
- **30 天不做（负面清单，照录报告 §七）**：❌ 不新增站点 / 不扩多模态、低代码、框架全景、RL 训练、生产部署（守 G2–G5）；❌ 不做视频、证书、付费社群；❌ 不为了 star 蹭热点（星标是结果不是动作）；❌ 不对文案贬低 hello-agents / 微软 / HF（它们是导学上游，只讲分工）；❌ 不做账号、进度追踪、后端、数据库（§6、§8）。

## 5. 业务指标

口径：只看可观测的代理指标（GitHub 公开数据 + 14 天 traffic + 仓库可点数事实）；**不看「前测完成率」**（离线无法追踪）；**不设无依据的 star 目标**；不刷星、不买评。

| 层 | 指标 | 基线（2027-01-01） | 30 天目标 | 需求 |
|---|---|---|---|---|
| 触达 | 首发渠道发文数 / 社区对账次数 | 0 / 0 | 2 篇 / 1 次 | R9 |
| 触达 | GitHub traffic 可核 referrer | 无历史 | ≥1 个可核来源 | R9 |
| 接纳 | GitHub stars / forks / 14 天 views·clones | 0 / 0 / 无历史 | 记录基线并环比；**目标【Q6】** | R12 |
| 参与 | good-first-issue / Discussions 分类 | 0 / 0 | ≥8 条（每条 ≤1 小时）/ 3 类 | R11 |
| 参与 | open issues / PR 数 | 0 / 待查 | 记录；PR 目标【待确认】 | R12 |
| 资产 | 首屏数字证据 / 首页→前测点击数 | 口号为主 / 路径长 | ≥3 个 / ≤3 次点击 | R1、R5 |
| 资产 | 对照页映射 / 教学包 / Agent 入口 | 0 / 0 / 未测 | ≥10 个 / 1 套 / 2 条指令内跑通自检 | R6–R8 |
| 护栏 | 复现一致 | `all_pass`（21/21） | 保持全过 | 全程 |
| 护栏 | 平台门禁 / 预算 | 0 errors；README 15,958/16,384 B；Markdown 2,986,236/3,200,000 B（01:15 审计实测；上限 01:14 按惯例由 2,950,000 上调） | 每次提交 0 errors、不超限 | 全程 |
| 护栏 | 不贬低竞品 | — | 0 贬损表述 | R3/R6/R9 |

- 限制：README 预算最紧（余 426 B）；全仓 Markdown 上限 01:14 已按惯例由 2,950,000 上调至 3,200,000 B，01:15 审计实测 2,986,236 B（余约 214 KB，含本 PRD 26,042 B；并行会话持续写入，需复测）【Q2】；「前测示例下载数」GitHub 不提供单文件下载计数，不可观测【Q10】。
- 复盘：每周末对验收断言点名；月末 1 页《30 天复盘》；季度复拉竞品快照；对外引用竞品数字写「截至 2027-01-01」。

## 6. 边界约束

- **范围**：负面清单见 §4（G2–G5 见 `docs/coverage-gap.md`）；30 天只做三件事（证据上首屏、前测做入口、第二关送达）。
- **证据**：标签沿用【文】【推】【验】【缺】；不写没跑过的结论；竞品数字是快照，引用带「截至 2027-01-01」；极客时间正文未购买、DeepLearning.AI 支付页未核对 → 标【缺】不外推；**不复制 hello-agents 代码**（CC BY-NC-SA 4.0 不可商用改写）；冻结证据与预注册分母不改（`eval/personal_paths.md`、`eval/rubric_blind.md`）。
- **技术不变量**：Python 3.10+ 标准库零第三方依赖、CI 不装包；`index.html` / `workbench.html` 单文件离线、`file://` 可开、无外链 JS、无后端/账号/Key；产物由 `tools/build_index.py` 生成不手改，`tools/validate_platform.py` 重算比对新鲜度；公开 lint 禁本机绝对路径、项目专名、个人语料/会话标识、写作时间戳；根目录 Markdown 白名单仅 `README.md`、`CHANGELOG.md`、`AGENTS.md`；新公开页须登记 `DOC_GROUPS`（内嵌并重建）或放非内嵌前缀（`research/`、`docs/audits/`）。
- **预算与门禁（01:15 审计实测）**：README 15,958 / 16,384 B（余 426 B）；全部 Markdown 2,986,236 / 3,200,000 B（余约 214 KB；上限 01:14 按惯例由 2,950,000 上调并记 CHANGELOG）；research 单篇 ≤ 65,536 B；常驻 Agent 规则合计 ≤ 2,048 B；单份 SKILL ≤ 32,768 B（`tools/audit_agent_surface.py`）。CI（`.github/workflows/validate.yml`）：`tools/repo_hygiene_check.py --selftest` → 扫描 → `tools/validate_platform.py`（串联 audit_agent_surface / intake_check / personal_paths_check / public_paths_check / repo_hygiene_check）→ `tools/check_repro_offline.py` → `prompt_lab/run_ab.py --selftest`、`prompt_lab/run_ab_v2.py --selftest`；10 分钟超时。
- **权限**：删除、发布、付款、对外发送先说明影响与回滚、用户拍板；R9 / R10 / R11 的对外动作需用户明确同意（渠道、账号、时间由用户定）。
- **时间与并行**：2027-01-01 → 01-31；多会话共享 `.ctx`，生成物由收口会话一次重建，不覆盖他人在途文件；本 PRD 只新增一个文档。
- **已知冲突**：Q1 README 预算 / Q2 Markdown 余量 / Q3 版本号 / Q4 前测时长 / Q5 自证时长——逐条见 §9。

## 7. 验收标准

### 7.1 需求级验收

| ID | 验收断言（可判对错） | 验证 |
|---|---|---|
| R1 | 首段 3 行内说清给谁/学完能做什么/凭什么信；首屏 ≥3 个数字证据；品牌句作副标；README ≤16,384 B | 人工审 + `tools/audit_agent_surface.py --check` + `tools/validate_platform.py` |
| R2 | 首屏含可复制命令 + 预期输出要点 + 「无需 Key / 联网 / 第三方依赖」；克隆到 selftest ok ≤60 秒；命令复验通过 | 计时实测 1 次；`tools/check_repro_offline.py` |
| R3 | 双栏齐备；「不适合谁」每项有「去哪学」链接；无贬低竞品表述 | 人工审 + 链接检查 |
| R4 | 6 行导学表，每行有链接与先修/后修建议 | 人工审 + `tools/validate_platform.py` |
| R5 | README 顶部与 Hero 有前测 CTA；`tools/score_test.py` 一条命令；新增前测说明页；示例答题卡（已有）+ ≥1 示例诊断输出；首页到提交前测 ≤3 次点击 | 走查记点击；`tools/validate_platform.py`；实跑评分脚本 |
| R6 | 对照页登记 DOC_GROUPS；≥10 个映射；覆盖 4 套课程 ↔ 十站 ↔ 诊断题；附公开靶子实测引用、不复制上游代码 | `tools/build_index.py` + `tools/validate_platform.py` |
| R7 | 教学包齐备（教案/可打印前测后测/答案卡/rubric/离线命令/无网说明）；命令离线可执行并被离线自检覆盖；非作者教师能上完 45 分钟（Q11） | 离线复跑；试讲记录（待补） |
| R8 | README 有 Agent 读者段 + 可复制提示词块；未读过仓库的 Agent 2 条指令内找到入口并跑通自检 | 外部 Agent 实测记录 |
| R9 | 2 篇发文 + 1 次社区对账；每篇回链 GitHub 与在线站点；首月 traffic 有可核 referrer | 渠道链接 + traffic 记录（用户拍板后） |
| R10 | Release 页存在且含可运行命令；`CITATION.cff` 与 git tag 一致；Pages 首页可打开 | Release 链接、`git tag`、页面访问 |
| R11 | good-first-issue ≥8 条且每条 ≤1 小时；Discussions 3 类；有 CONTRIBUTING 入口 | 仓库页面 |
| R12 | 月末 1 页《30 天复盘》含 §5 指标；竞争快照季度更新 | 复盘入库 |
| R13 | 有海外 referrer 才扩写英文 README；无数据不做 | traffic referrer 证据 |

### 7.2 整体门禁（每次提交 / 收口，全 exit 0）

```powershell
python -X utf8 tools/repo_hygiene_check.py --selftest
python -X utf8 tools/repo_hygiene_check.py
python -X utf8 tools/validate_platform.py
python -X utf8 tools/check_repro_offline.py
python -X utf8 prompt_lab/run_ab.py --selftest
python -X utf8 prompt_lab/run_ab_v2.py --selftest
```

并行会话未收口导致门禁因他人在建文件失败时，交付说明须点名「非本轮引入」并附原始报错。

### 7.3 阶段 DoD

| 里程碑 | 截止 | 必须通过 |
|---|---|---|
| M1 首屏自证 | 第 7 天 | R1–R4 全过；门禁全绿 |
| M2 入口与传播 | 第 21 天 | R5–R8 全过；R9 内容就绪待拍板 |
| M3 发行与度量 | 第 31 天 | R10–R12 完成；R13 依数据；负面清单 0 违规 |

不纳入本轮验收：star/fork 硬目标、前测完成率、视频/证书/社群答疑。

## 8. 原语与架构取舍（anthropic-architect）

**结论（最简单可工作的方案）**：保持零后端静态平台；13 条需求不需要任何新的 Agent / Subagent / Skill 运行时 / MCP / 后端，用两种最轻原语交付——① 直接提示词 + 静态文档（文案、对照页、教学包、导学表）；② 确定性脚本 / 本地 CLI（评分、复现、门禁、自检）。R8 不新造 Agent：把已有的 `AGENTS.md` 渐进披露入口 + `agent/evals/run_checks.py --selftest` 判定器交给读者的 AI 编程助手，附一段可复制提示词。

| 需求组 | 复杂度 · 复用性 | 推荐原语 | 不升级的理由 | 升级触发条件 |
|---|---|---|---|---|
| R1–R4 首屏 | 低 · 单次 | 直接提示词 + 门禁对账 | 无需运行时；数字由脚本兜底 | 无 |
| R5 前测入口 | 低 · 每名学习者 | 确定性 CLI + 首页模板 | 不建账号/后端，守住离线 | 出现线上收答题并自动反馈 |
| R6 对照页 | 中 · 单次 | 直接提示词 + 静态文档 | 资料已在仓库，无需 Agent 检索 | 无 |
| R7 教学包 | 中 · 教师复用 | 静态文档 + 离线命令 | 不建 Skill 目录，避免新常驻文本 | 多校版本化复用 |
| R8 Agent 入口 | 低–中 · 每名用户 | 既有渐进披露（AGENTS.md）+ 提示词 + 自检脚本 | 不新增 Agent、不用 MCP/插件 | 需自动批改前测/出报告再脚本化 |
| R9–R11 发布 | — | 人工 + 直接提示词 | 对外动作不可自动执行 | 无 |
| R12 复盘 | 低 · 月度 | 直接提示词 + 手工快照 | 不建自动看板（traffic 需登录、14 天窗口） | 连续 3 个月做后再写脚本 |
| R13 英文 README | 条件触发 | 直接提示词 | 无数据不做 | 出现海外 referrer |

**反模式（禁止）**：为进度/前测提交/仪表盘引入后端、账号、埋点；为每篇新文档造 Skill/Agent/插件；把长内容继续塞 README（撞预算）；把对外发布脚本化；为好看改写预注册/冻结口径。

**P0 执行提示词（可直接粘贴，按需改写）**：

```text
你在维护 LLM Agent Big Study 仓库。只执行 PRD 的 P0（R1–R4）：先读 README.md、docs/roadmap.md、research/competitive_analysis_2027-01/竞品分析报告.md 的 §七 P0 表。按 P0-1…P0-4 改 README（必要处改 docs/roadmap.md），保持 README ≤16,384 B、不改代码与讲义。完成后跑 python -X utf8 tools/audit_agent_surface.py --check 与 python -X utf8 tools/validate_platform.py，贴出输出；不通过就修到通过。
```

## 9. 待确认清单

> 未收到反对即按「推荐默认」执行；标「用户拍板」的对外动作在同意前不执行。

| 编号 | 待确认事项 | 证据 / 分歧 | 影响 | 推荐默认 |
|---|---|---|---|---|
| Q1 | README 只余 426 B，怎么装 P0 全套 + P1 两处 | 15,958/16,384 B | R1–R5、R8 | README 只留最小首屏，长表下沉 docs/；仍超按惯例调 BUDGETS + 记 CHANGELOG |
| Q2 | 全仓 Markdown 余量是否够 PRD + P1 三篇新文档 + 并行写入 | 上限 01:14 已上调至 3,200,000 B；01:15 实测 2,986,236 B（余约 214 KB） | R5–R7 | 新文档写精简版、写入后复测；再超限按惯例调预算 + 记 CHANGELOG |
| Q3 | Release 版本：报告写 v1.1.0，但 tag v1.1.0 与 CITATION 1.1.0（2026-12-23）已有 | `CITATION.cff`、tag | R10 | 为既有 v1.1.0 补 Release（不改 CITATION），或升 v1.2.0；**用户拍板** |
| Q4 | 前测时长：「5 分钟前测」(报告) vs 「建议 45 分钟」(pre_test) | `eval/pre_test.json` 限时 45 | R5、R9 | 写「22 题，建议 45 分钟」或另设 5 分钟试答 |
| Q5 | 自证时长：「60 秒」(P0-2) / 「30 秒」(P2-1) / README「5 分钟快速开始」 | 报告 P0-2、P2-1 | R1、R2、R10 | 统一「60 秒自证」 |
| Q6 | 30 天 star / fork / views 目标未定 | 材料未给（0★） | R12 | 不设硬目标；月末记基线在复盘里提下阶段目标 |
| Q7 | 首发 2 渠道（掘金+知乎 / V2EX+即刻）与社区联动形式（Discussions / Issue） | 报告 P1-5 | R9 | 渠道与发布**用户拍板**；社区联动优先 Discussions |
| Q8 | 教学包落点：`human/teaching/` 或 docs/ 单页 | 报告 P1-3「或」 | R7 | docs/ 单页并登记 DOC_GROUPS |
| Q9 | 对照页登记后内嵌 83→84，数字口径要同步 | 数字对账门禁 | R6 | 接受；收口会话一次重建 index 并同步数字 |
| Q10 | 「前测示例下载数」不可观测（traffic 无单文件下载计数） | 报告 P2-3 | R12 | 用 14 天 clones/views 代理或删该指标 |
| Q11 | 「非作者教师上完 45 分钟」需真人试讲 | 报告 P1-3 | R7 | 先验命令离线可执行 + 文档结构；试讲待补 |
| Q12 | 首页 Hero 改动范围与工作台入口优先级 | `tools/index_template/` | R5 | Hero 只加前测 CTA 与定位微调，不动导航 |
| Q13 | P0-3「去哪学」外链清单 | 报告 P0-3 | R3 | 官方公开页逐条验链，不写未验证章节号 |
| Q14 | 报告 P1-4 把 `AGENTS.md` 写成 AGENT.md | 报告 P1-4 | R8 | 统一 `AGENTS.md` |
| Q15 | U3 验收者与 U4 教师并重还是分先后 | 报告 §4.2 | R5–R7 | 并列重点；文案先讲验收者 |

## 10. 附录

- **10.A 需求映射**：R1↔P0-1、R2↔P0-2、R3↔P0-3、R4↔P0-4、R5↔P1-1、R6↔P1-2、R7↔P1-3、R8↔P1-4、R9↔P1-5、R10↔P2-1、R11↔P2-2、R12↔P2-3、R13↔P2-4；报告验收原句见竞品分析报告 §七。
- **10.B 实测快照（2027-01-01 UTC+8）**：README 15,958/16,384 B；Markdown 2,986,236/3,200,000 B（01:15 审计实测，含本 PRD；并行会话仍在写）；`evidence/repro_runs.json` all_pass、21/21；`evidence/prompt_library_eval.json` 64 条 5.02→19.02、10/10；`eval/pre_test.json` 22 题 / 45 分钟；`agent/evals/basic-checks.jsonl` 13 条。基线 `tools/validate_platform.py` 01:02 因并行会话在建文件（ingestion_pipeline 审计 profile 命中本机绝对路径）非绿，非本 PRD 引入。
- **10.C 来源**：竞品分析报告 §一/§四/§五/§六/§七/§十 与同目录 `evidence.json`；`README.md`、`docs/roadmap.md`、`docs/coverage-gap.md`、`docs/open_source_prototypes.md`、`docs/known_uncertainties.md`；`docs/audits/2027-01-01-architecture-review.md`；`tools/audit_agent_surface.py`、`tools/validate_platform.py`、`tools/repo_hygiene_check.py`、`.github/workflows/validate.yml`；`eval/` 与 `evidence/` 数据文件；anthropic-architect skill。

作者：池鱼cy · 让AI更会用AI
