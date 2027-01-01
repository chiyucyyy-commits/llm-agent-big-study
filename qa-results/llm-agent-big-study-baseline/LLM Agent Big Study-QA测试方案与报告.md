# LLM Agent Big Study · QA 测试方案与报告

- 测试对象：LLM Agent Big Study 学习平台仓库，HEAD 提交 aee5541（2026-12-31 20:16:02 +0800）
- 测试时间：2027-01-01（CST）00:47 至 01:35
- 执行方式：本地命令行验证（Windows 11、Python 3.13.16、PowerShell 7.6.4），浏览器自动化不可用
- 配套产物：《LLM Agent Big Study-QA测试用例与追踪》（26 条用例的完整前置条件、测试数据、步骤、预期与实际结果、证据文件）

## 一、结论

**结论：conditional_go（有条件通过）**，适用范围是已提交的 HEAD aee5541 在自动门禁与离线复现范围内；未提交的工作区快照当前不满足发布门禁。

测的是什么：LLM Agent Big Study 学习平台仓库——对外发布的 index.html 单文件阅读器、十个站点的讲义与最小复现、前后测题库、prompt_lab 提示词库、studio 本地工作台，以及仓库自带的一套内容门禁（validate_platform 及其五个子门禁、check_repro_offline）。

现有证据说明什么：对 HEAD aee5541 冻结快照（853 个文件）与并行会话持续写入的工作区执行 26 条用例，20 条通过、1 条失败、5 条未执行。HEAD 快照上平台总门禁、index 新鲜度、去路径、仓库卫生、离线复现（19 项最小复现 + 4 个 examples + 5 项 research 自检）、前后测计分、studio 冒烟、prompt_lab 自检、Agent 契约与数据检查、第 8 站框架复现全部通过。失败的一条是工作区快照的总门禁：并行会话改了文档后没有重建 index.html，validate_platform 报 index.html 与实时构建输出不一致，已登记 BUG-GATE-001（S3 / P1，仅影响未提交改动，HEAD 不受影响）。

下一步要做什么：

1. 并行改动提交前：运行 tools/build_index.py 重建 index.html，再重跑 tools/validate_platform.py、tools/public_paths_check.py、tools/repo_hygiene_check.py，全部通过才 push（关闭 BUG-GATE-001）。
2. 公开发布前：在 Chrome 或 Edge 中按 TC-READER-001、TC-READER-002、TC-WORKBENCH-001 走查 index.html 与 workbench.html 并截图留证（本轮无浏览器自动化，5 条未执行用例里有 3 条在此）。
3. 公开发布前：以 push 或 PR 触发 CI validate.yml，确认 ubuntu-latest 与 Python 3.10 下五步全绿，并补跑 prompt_lab/evaluate_prompts.py 核对评测数字。

| 维度 | 数量 | 明细 |
|---|---|---|
| 需求 | 15 | P0 3、P1 6、P2 5、P3 1 |
| 风险机制 | 15 | 已验证 9、已复现（工作区快照）3、已设计未验证 3 |
| 用例 | 26 | 通过 20、失败 1、未执行 5 |
| 执行记录 | 24 | 通过 20、失败 4（其中 3 条属同一缺陷的首测与复测） |
| 正式 Bug | 1 | BUG-GATE-001，S3 / P1，状态 open |
| 验收项 | 9 | 通过 5、未通过 1、待验证 3 |

## 二、需求口径与资料冲突

**冲突 1：最小复现的基线口径是 20 项还是 21 项**

- 来源 A：README 与 evidence/repro_runs.json 记 20 项最小复现；HEAD 冻结快照的 validate_platform 读数 info.repro_runs 也是 20 项全 pass。
- 来源 B：工作区 01:06 与 01:23 两次 validate_platform 读数 info.repro_runs 已是 21 项——并行会话新增了 06_multi_agent_graph__clean_context（另含第 8 站两项框架复现）。
- 本轮口径：以 HEAD aee5541 冻结快照的 20 项为基线；工作区多出的 1 项按并行会话新增处理，用 TC-REPRO-002 单独记录（20 项全 pass），不计入基线覆盖。
- 影响范围：TC-REPRO-001、TC-REPRO-002、TC-GATE-001。

**冲突 2：工作区门禁同一晚既红又绿，以哪个状态为准**

- 来源 A：00:50 工作区与 HEAD 等价时 validate_platform ok=true；HEAD 冻结快照三道门禁全绿。
- 来源 B：00:59 至 01:13 工作区连续失败（去路径 3 处变 2 处、仓库卫生 8 错变 1 错、validate_platform ok=false）；01:21 去路径与仓库卫生复检通过；01:23 validate_platform 仍失败，原因是 index.html 未随并行改动重建。
- 本轮口径：以 HEAD aee5541 冻结快照作为通过基线；工作区快照的失败记为 BUG-GATE-001，保留首败证据与复测记录；工作区状态随并行会话持续变化，单独以“发布前必须重跑”为条件，不用来否定 HEAD 的结论。
- 影响范围：TC-GATE-004、TC-GATE-005、TC-GATE-006、AC-RELEASE-002。

**需求基线（15 条）**

| 需求 | 优先级 | 规则摘要 | 来源 |
|---|---|---|---|
| REQ-BUILD-001 | P0 | index.html 必须与 tools/build_index.py 的实时构建输出一致：内嵌 83 篇文档、无未替换占位符、无外链脚本 | tools/validate_platform.py、README |
| REQ-REPRO-001 | P0 | check_repro_offline 全量重跑：每个 repro exit 0、--selftest exit 0、stdout 与 expected 逐字一致；examples 4 项与 research 5 项自检 ok 才 exit 0 | tools/check_repro_offline.py、README |
| REQ-GATE-001 | P0 | validate_platform 总门禁：必需文件齐全、roadmap 60 节点 141 关系、十站五件套与 quiz、来源编号登记、前后测结构、公开 lint 无命中、五个子门禁 exit 0、index 新鲜度，全过才 ok=true | tools/validate_platform.py、.github/workflows/validate.yml |
| REQ-GATE-002 | P1 | public_paths_check：index.html 内嵌的 83 篇文档、60 个节点、10 站、64 条提示词元信息不得出现内部文件名或目录前缀；通过 exit 0，命中 exit 1 | tools/public_paths_check.py |
| REQ-GATE-003 | P1 | repo_hygiene_check：拦截本机绝对路径、敏感配置、令牌与内部专名，校验 Markdown 相对链接；--selftest 至少捕到 8 类样例 | tools/repo_hygiene_check.py |
| REQ-GATE-004 | P1 | 发布门禁必须在待发布提交上通过：CI validate.yml 五步全绿；工作区未提交改动引入的失败要先清零再 push | .github/workflows/validate.yml |
| REQ-EVAL-001 | P1 | score_test：pre 恒为 diagnostic 并按站正确率低于 0.6 给出 suggested_start；post 达 80 分且无 veto_hits 才 pass；人工分越界报错退出 1 | tools/score_test.py |
| REQ-STUDIO-001 | P1 | studio 本地服务：/、/a/<id> 21 个站点页、/api 的 graph/flow/paper 与 177 个模块接口 200、静态资源 200；越界与未知站点 404 | studio/app.py |
| REQ-READER-001 | P1 | index.html 浏览器内交互：深链、全文搜索、三档字号、专注与证据切换、已读打卡、皮肤、导图展开与导出 SVG、速记卡、提示词搜索与复制 | README、index.html |
| REQ-PROMPT-001 | P2 | run_ab 与 run_ab_v2 的 --selftest 离线通过（12 个用例、64 条提示词） | prompt_lab/run_ab.py、run_ab_v2.py |
| REQ-AGENT-001 | P2 | agent/evals/run_checks.py --selftest 通过；audit_agent_surface --check 返回 ok 且 claim_failures=0 | tools/audit_agent_surface.py、AGENTS.md |
| REQ-DATA-001 | P2 | 概念词典 280 条 9 层、概念扩充、收录台账 10 批 180 条、个人学习路径六轨，各自检查通过 | tools/ 下四个数据检查工具 |
| REQ-WORKBENCH-001 | P2 | workbench.html 单文件交互工作台：21 站深链切换、模块详情与数据流演示可用 | workbench.html |
| REQ-CI-001 | P2 | GitHub Actions validate.yml 在 ubuntu-latest 与 Python 3.10 上五步全绿 | .github/workflows/validate.yml |
| REQ-FW-001 | P3 | 第 8 站框架复现（smolagents 1.26.1、langgraph 1.2.25）在随仓库 venv 中可复跑，stdout 与 expected 一致且 --selftest 通过 | stations/08_frameworks_finetune/repro/ |

## 三、业务链路与范围

**被测对象的四条主链路**

1. 内容发布链路：docs、stations、roadmap、quiz、prompt_lab 等源数据，经 tools/build_index.py 生成单文件 index.html（内嵌 83 篇文档 = 43 篇文档 + 40 篇站点讲义），再由 GitHub Pages 对外发布。
2. 门禁链路：tools/validate_platform.py 一条命令串起五道子门禁（agent surface 审计、intake、personal paths、public paths、repo hygiene），外加 roadmap、quiz、前后测结构、公开 lint、index 新鲜度与全量 repro_runs；CI validate.yml 五步在 ubuntu-latest 与 Python 3.10 上复跑（repo_hygiene 自检与扫描、validate_platform、check_repro_offline、run_ab 与 run_ab_v2 自检）。
3. 学习闭环链路：tools/score_test.py 对前后测作答计分，pre 给 diagnostic 与起步站建议，post 按 80 分线与一票否决判 pass 或 fail。
4. 本地交互链路：studio/app.py 本地服务（21 个站点页、177 个模块接口、graph/flow/paper 数据），以及 index.html 与 workbench.html 的浏览器内阅读器与工作台。

**本轮范围**

- 平台总门禁 validate_platform 及其五个子门禁的通过路径与失败路径；
- index.html 的构建新鲜度（与实时构建输出逐字一致）与静态自足性（无外链脚本、无占位符、内嵌 83 篇文档）；
- 离线复现门禁 check_repro_offline（HEAD 19 项、工作区 20 项）与第 8 站框架复现（smolagents 与 langgraph，专用 venv）；
- 前后测计分（示例作答、全零人工分、人工分越界三类输入）；
- studio 本地服务的路由与越界访问；
- prompt_lab 自检、agent surface 审计、概念词典、概念扩充、收录台账、个人学习路径检查；
- CI 配置审阅（validate.yml 五步、ubuntu-latest 与 Python 3.10）。

**非范围**

- 不改写仓库源码、不回退并行会话的未提交改动；
- 不做外网抓取、不采集真实学习者作答与人工评分；
- 不做 push、打标签或 Pages 部署。

**输入清点（13 份，全部 read）**

| 输入 | 类型 | 定位 | 读到的范围 |
|---|---|---|---|
| SRC-001 | 文档 | README.md | 通读：项目定位、十站结构、index.html 阅读器功能清单、复现与门禁入口、20 项最小复现说明 |
| SRC-002 | 文档 | AGENTS.md | 通读：Agent 阅读顺序、核心规则（先读工具与仓库文件再断言、验证检查）与失败回退约定 |
| SRC-003 | 配置 | .github/workflows/validate.yml | 通读：CI 五步、ubuntu-latest 与 Python 3.10 |
| SRC-004 | 代码 | tools/validate_platform.py | 通读：必需文件、roadmap 节点与关系、十站五件套与 quiz、来源编号、前后测结构、公开 lint、五个子门禁、index 新鲜度 |
| SRC-005 | 代码 | tools/check_repro_offline.py | 通读：逐个 repro 比对 stdout 与 expected、--selftest、examples 与 research 自检 |
| SRC-006 | 代码 | tools/public_paths_check.py | 通读：扫描 index.html 内嵌文档、节点、站点、提示词元信息中的内部文件名与目录前缀 |
| SRC-007 | 代码 | tools/repo_hygiene_check.py | 通读：本机绝对路径、敏感配置、令牌、内部专名、相对链接、文档路径检查与 8 类自检样例 |
| SRC-008 | 代码 | tools/score_test.py | 通读：单选与情景计分、veto 命中、80 分线、pre 诊断与起步站、人工分越界报错 |
| SRC-009 | 代码 | studio/app.py | 通读：路由表、21 个站点注册表、177 个模块接口与静态文件边界 |
| SRC-010 | 代码 | prompt_lab/run_ab.py | 读入口与 --selftest 分支（12 个用例、64 条提示词） |
| SRC-011 | 代码 | prompt_lab/run_ab_v2.py | 读入口与 --selftest 分支（v2 口径，12 个用例、64 条提示词） |
| SRC-012 | 数据 | evidence/repro_runs.json | 核对 HEAD 快照复现台账：20 项全 pass |
| SRC-013 | 数据 | evidence/environment.json | 核对复现环境字段与版本号 |

**可观察面**

- studio 本地服务 /：hub 首页 200，响应 30051 字节，21 个站点页全部 200。
- studio 接口：graph 21/21、模块 177/177、api_errors 为空；三个越界或未知请求全部 404。
- index.html：内联脚本 2 块、doc_lib 与 station_lib 存在、内嵌 83 篇文档、无外链脚本、无占位符；浏览器内交互未执行。
- workbench.html：本轮未做浏览器级验证，列为未执行用例 TC-WORKBENCH-001。

## 四、风险排序

P0 只有三条，因为它们失守时没有第二条证据可替代：index.html 是唯一对外静态产物（RM-BUILD-001，过期或残缺等于公开站点内容错）；离线复现是十站代码正确性的唯一自动证据（RM-REPRO-001，失守则教学内容不可信）；总门禁是发布放行的唯一自动化入口（RM-GATE-001，ok=false 即不可发布）。P1 的共同特征是“会阻断发布，但不直接让核心产物内容出错”，或“读者直接接触、本轮却缺验证手段”：RM-GATE-002、RM-GATE-003、RM-GATE-004 会拦下 push 或把内部文件名、本机路径暴露到公开页面；RM-EVAL-001 出错会给出错误成绩与错误的起步站建议；RM-STUDIO-001 越界可读服务器源码；RM-READER-001 是公开站点的主交互，本轮没有浏览器自动化，只能列为待验证。

| 机制 | 风险 | 优先级 | 状态 | 关联用例 |
|---|---|---|---|---|
| RM-BUILD-001 | index.html 与源数据不同步、内嵌文档缺失或依赖外链脚本 | P0 | 已验证 | TC-BUILD-001、TC-BUILD-002 |
| RM-REPRO-001 | 最小复现 stdout 漂移或 selftest 失败而门禁未拦 | P0 | 已验证 | TC-REPRO-001、TC-REPRO-002 |
| RM-GATE-001 | 平台总门禁漏检或误报 | P0 | 已验证 | TC-GATE-001 |
| RM-GATE-002 | 公开站点内嵌内容泄露内部文件名或目录 | P1 | 已复现（工作区快照） | TC-GATE-002、TC-GATE-004 |
| RM-GATE-003 | 本机绝对路径或断链进入公开仓库 | P1 | 已复现（工作区快照） | TC-GATE-003、TC-GATE-005 |
| RM-GATE-004 | 并行未提交改动令发布门禁变红 | P1 | 已复现（工作区快照） | TC-GATE-004、TC-GATE-005、TC-GATE-006 |
| RM-EVAL-001 | 前后测计分口径错误（80 分线、一票否决、人工分越界、pre 诊断） | P1 | 已验证 | TC-EVAL-001、TC-EVAL-002、TC-EVAL-003 |
| RM-STUDIO-001 | studio 路由错误或静态目录穿越泄露源码 | P1 | 已验证 | TC-STUDIO-001、TC-STUDIO-002 |
| RM-READER-001 | 阅读器浏览器交互回归 | P1 | 已设计未验证 | TC-READER-001、TC-READER-002 |
| RM-PROMPT-001 | 提示词 A/B 自检或评测数字漂移 | P2 | 已验证（自检部分） | TC-PROMPT-001、TC-EVAL-004 |
| RM-AGENT-001 | Agent 轨道自检与 surface 契约失效 | P2 | 已验证 | TC-AGENT-001 |
| RM-DATA-001 | 词典、概念扩充、收录台账与个人路径数据检查失败 | P2 | 已验证 | TC-DATA-001、TC-DATA-002、TC-DATA-003 |
| RM-WORKBENCH-001 | workbench.html 交互未经浏览器验证 | P2 | 已设计未验证 | TC-WORKBENCH-001 |
| RM-CI-001 | CI 实跑环境与本地行为不一致 | P2 | 已设计未验证 | TC-CI-001 |
| RM-FW-001 | 第 8 站框架复现在专用 venv 漂移 | P3 | 已验证 | TC-FW-001 |

## 五、执行结果复核

**执行环境**

Windows 11、Python 3.13.16、PowerShell 7.6.4；被测仓库 HEAD aee5541，用 git archive 导出冻结快照（853 个文件）复跑门禁；另按多个时刻采集工作区快照——01:15:41 的工作区有 61 项未提交改动（50 个修改文件 + 11 个未跟踪文件），来自并行会话，本轮不改写、不回退。第 8 站框架复现在其专用 venv（Python 3.10.2、smolagents 1.26.1、langgraph 1.2.25）中执行。本机未安装浏览器自动化依赖，浏览器级用例未执行。

**HEAD aee5541 冻结快照的关键读数（三条 P0 的通过基线）**

| 检查 | 读数 | 结果 |
|---|---|---|
| repo_hygiene_check --selftest | selftest=ok，caught_error_count_min=8 | 通过 |
| repo_hygiene_check | ok=true，853 个文件、252 条相对链接、0 错 | 通过 |
| public_paths_check | 通过：83 篇文档、60 个节点、10 站、64 条提示词元信息均未出现内部文件名或目录 | 通过 |
| validate_platform | ok=true，errors=[]，warnings=[]；roadmap 60 节点 141 关系；quiz 50 题；anchor_snapshot 32 文件 0 漂移；embedded_docs 83；index_html_chars 1525811；public_lint_hits=[]；五个子门禁 exit 0；repro_runs 20 项全 pass | 通过 |
| check_repro_offline | ok=true，checked=19、examples_checked=4、research_selftests_checked=5、failures=[] | 通过 |
| run_ab 与 run_ab_v2 --selftest | selftest=ok、cases=12、prompts=64（v2 带 version=2） | 通过 |
| score_test | pre 示例 total=76（38 + 38）、verdict=diagnostic；post 全对 total=100（40 + 60）、verdict=pass、veto_hits=[] | 通过 |
| score_test 边界 | 人工分越界输出分数越界并 exit 1；全零人工分 total=40、verdict=fail | 通过 |
| audit_agent_surface --check | ok=true，claim_checks=11、claim_failures=0、path_refs_checked=90、evidence_items=502、agent_eval_cases=13 | 通过 |
| 数据检查四件 | 词典 280 条 9 层（提及 JD 术语 163）；扩充 280 词条、研究 60、项目 39；台账 10 批 180 条；个人路径六轨 ready | 通过 |
| studio 冒烟 | 端口 19699：hub 200（30051 字节）、stations 21/21、graph 21/21、modules 177/177、api_errors=[]；三个越界或未知请求 404 | 通过 |
| 第 8 站框架复现 | smolagents 与 langgraph 均 exit 0、--selftest 输出 selftest ok，stdout 与 expected 逐字符一致（1131 与 1391 字符） | 通过 |

**工作区时间线（2027-01-01 CST）**

| 时刻 | 事件 | 读数 |
|---|---|---|
| 00:47 | 工作区 repo_hygiene_check | selftest ok；ok=true，856 个文件、0 错 |
| 00:50 | 工作区 validate_platform | ok=true，errors=[]，index_html_chars 1525811，五个子门禁 exit 0 |
| 00:58 | 工作区 check_repro_offline | ok=true，checked=20，failures=[] |
| 00:59 | 工作区 public_paths_check | 失败 3 处：CHANGELOG.md 命中 research/competitive_analysis_2027-01/，06 站讲义命中 clean_context_review.py 两次 |
| 01:06 | 工作区 validate_platform | ok=false，errors 2 条（public paths 5 处命中，repo hygiene 8 个内容统计 JSON 命中本机绝对路径）；index_html_chars 1527710，repro 21 项 |
| 01:13 | 工作区 public_paths_check 与 repo_hygiene_check | public_paths 失败 2 处（docs/README.md、CHANGELOG.md 命中 product-proposal.json）；hygiene ok=false，error_count=1（docs/audits/2027-01-01-perf-solution-research.md 第 45 行本机绝对路径） |
| 01:15:41 | 工作区快照与 index 静态检查 | 61 项未提交改动；index 无外链脚本、无占位符、内嵌 83 篇文档 |
| 01:21 | 工作区复检 public_paths_check 与 repo_hygiene_check | 两项均通过：去路径通过（83 篇文档、60 节点、10 站、64 条提示词元信息）；hygiene ok=true，965 个文件、255 条相对链接、0 错 |
| 01:23 至 01:24 | 工作区复检 validate_platform | ok=false，errors 1 条：index.html 与实时构建输出不一致（index 陈旧）；index_html_chars 1528775、embedded_docs 83、public_lint_hits=[]、public_paths_check_exit=0、repo_hygiene_check_exit=0、其余子门禁 exit 0、repro 21 项全 pass |

**用例结果汇总（26 条）**

| 用例 | 优先级 | 结果 | 关键读数或说明 |
|---|---|---|---|
| TC-BUILD-001 | P0 | 通过 | HEAD 快照 ok=true，embedded_docs 83，index 1525811 字符 |
| TC-BUILD-002 | P2 | 通过 | 无外链脚本、无占位符、内联脚本 2 块、43 + 40 = 83 篇 |
| TC-REPRO-001 | P0 | 通过 | checked 19、examples 4、research 5、failures=[] |
| TC-REPRO-002 | P1 | 通过 | checked 20（含并行新增 clean_context），failures=[] |
| TC-GATE-001 | P0 | 通过 | ok=true，60 节点 141 关系，quiz 50 题，anchor 0 漂移，五子门禁 exit 0 |
| TC-GATE-002 | P1 | 通过 | 去路径门禁通过（83 篇文档、60 节点、10 站、64 条提示词） |
| TC-GATE-003 | P1 | 通过 | 853 个文件、252 条链接、0 错；自检捕到 8 类样例 |
| TC-GATE-004 | P1 | 通过（复测） | 首测 00:59 失败 3 处、01:13 失败 2 处；01:21 复测通过 |
| TC-GATE-005 | P1 | 通过（复测） | 首测 01:13 失败 1 错；01:21 复测 ok=true，965 个文件 |
| TC-GATE-006 | P1 | 失败（复测仍失败） | 首测 01:06 errors 2 条；01:23 复测仍失败：index.html 陈旧 |
| TC-EVAL-001 | P1 | 通过 | total=76、verdict=diagnostic |
| TC-EVAL-002 | P1 | 通过 | total=100、verdict=pass、veto_hits=[] |
| TC-EVAL-003 | P2 | 通过 | 越界 exit 1；全零人工分 total=40、verdict=fail |
| TC-STUDIO-001 | P1 | 通过 | hub 200；21/21；177/177；api_errors=[] |
| TC-STUDIO-002 | P1 | 通过 | 三个越界或未知请求均 404 |
| TC-PROMPT-001 | P2 | 通过 | 两个 --selftest 均 ok，12 个用例、64 条提示词 |
| TC-AGENT-001 | P2 | 通过 | claim_checks 11、claim_failures 0、path_refs 90、evidence 502 |
| TC-DATA-001 | P2 | 通过 | 词典 280 条 9 层；扩充 280 / 60 / 39 |
| TC-DATA-002 | P3 | 通过 | 台账 10 批 180 条 |
| TC-DATA-003 | P3 | 通过 | 个人路径六轨 ready（工作区与 HEAD 快照一致） |
| TC-FW-001 | P3 | 通过 | smolagents 1131 字符、langgraph 1391 字符，与 expected 逐字符一致 |
| TC-READER-001 | P1 | 未执行 | 本机无浏览器自动化依赖 |
| TC-READER-002 | P2 | 未执行 | 本机无浏览器自动化依赖 |
| TC-WORKBENCH-001 | P2 | 未执行 | 本机无浏览器自动化依赖 |
| TC-CI-001 | P2 | 未执行 | 本轮未触发 push 或 PR，无 Actions 运行记录 |
| TC-EVAL-004 | P2 | 未执行 | 本轮未重跑 prompt_lab/evaluate_prompts.py |

**复核要点**

- 共 24 条执行记录：通过 20 条、失败 4 条（EXE-GATE-004、005、006 是同一缺陷在 00:59 至 01:13 的三次首测记录；EXE-GATE-009 是 01:23 的复测记录）。按用例最新状态计：失败记录数 1（TC-GATE-006）。
- HEAD 快照的通过结论可复算：三条 P0 依赖的读数（83 篇文档与 1525811 字符、19 + 4 + 5 项复现全过、roadmap 60 与 141、quiz 50 题、anchor 0 漂移、五子门禁 exit 0）全部来自同一次 validate_platform 返回。
- 工作区失败与 HEAD 的通过互不矛盾：00:50 工作区与 HEAD 等价时校验仍 ok=true；00:59 起首次失败，时间线与并行会话开始写入一致。

## 六、已确认缺陷

失败记录数 1；正式 Bug 数 1；根因数 1。

### BUG-GATE-001：工作区待发布快照的发布门禁不通过——去路径与仓库卫生门禁命中内部路径（已修），总门禁仍因 index.html 陈旧失败

- 严重程度：S3。只影响未提交的并行改动快照，已提交的 HEAD aee5541 三道门禁全绿；失败内容是公开文案里的内部文件名、一个本机绝对路径与一份未重建的 index.html，不会造成线上数据错误或崩溃，但属于发布前必须清零的一般缺陷。
- 优先级：P1
- 状态：open
- 复现性：必现（repro_attempts 4，首次失败证据保留）
- 环境：Windows 11；Python 3.13.16；仓库工作区（HEAD aee5541 加并行会话未提交改动），观测时段 2027-01-01 00:59 至 01:24 CST
- 前置条件：并行会话在 2026-12-31 20:16 之后写入 CHANGELOG.md、docs/README.md、06 站讲义、docs/audits 下的报告与内容统计 JSON 等文件且未提交

**复现步骤**

1. git status --short 确认工作区有未提交改动（01:15:41 快照 61 项：50 个修改、11 个未跟踪）。
2. 运行 python -X utf8 tools/public_paths_check.py，记录退出码与命中清单。
3. 运行 python -X utf8 tools/repo_hygiene_check.py，记录 ok、error_count、errors。
4. 运行 python -X utf8 tools/validate_platform.py，记录 ok 与 errors。
5. 并行会话修正内部路径后依次重跑上述三条命令，并核对 validate_platform 对 index.html 新鲜度的判断。

**实际结果**

- 00:59 public_paths 失败 3 处：CHANGELOG.md 命中 research/competitive_analysis_2027-01/，06 站讲义命中 clean_context_review.py 两次。
- 01:06 validate_platform ok=false：public paths 5 处命中，repo hygiene 8 个内容统计 JSON 命中本机绝对路径（docs/audits/ingestion_pipeline_20270101 目录下）；index_html_chars 1527710。
- 01:13 public_paths 失败 2 处：docs/README.md 与 CHANGELOG.md 命中 product-proposal.json；repo_hygiene 失败 1 错：docs/audits/2027-01-01-perf-solution-research.md 第 45 行本机绝对路径。
- 01:21 复检：public_paths 与 repo_hygiene 均通过。
- 01:23 复检 validate_platform 仍 ok=false，errors 1 条：index.html 与 build_index 的实时输出不一致（index 陈旧）；index_html_chars 1528775、embedded_docs 83、public_lint_hits=[]、public_paths_check_exit=0、repo_hygiene_check_exit=0。

**期望结果**

与 HEAD 冻结快照一致：validate_platform ok=true、public_paths_check exit 0、repo_hygiene_check ok=true 且 error_count=0。

**影响**

并行改动一旦 push：CI validate.yml 第 2、3 步失败，默认分支红灯、站点无法更新；若被绕过推送，公开 index.html 会把内部文件名与研究目录名暴露给读者，或直接发布一份与源数据不同步的过期页面。

**初步分析**

- classification：内容门禁失败（工作区未提交改动引入），不是代码逻辑缺陷。
- trigger_hypothesis：并行会话新增或编辑的 Markdown 写了仓库内部文件名（station.js、tools/build_all.py、clean_context_review.py、product-proposal.json、research/competitive_analysis_2027-01/），docs/audits 下的报告与内容统计 JSON 写了本机绝对路径；两条内容门禁修正后，并行会话改了文档却没有重跑 tools/build_index.py，index.html 落后于源数据，总门禁的新鲜度检查继续报错。
- change_correlation：HEAD aee5541 三道门禁均通过；00:50 工作区与 HEAD 等价时 validate_platform ok=true；00:59 起首现 public_paths 失败，01:06 总门禁失败，01:13 仍失败；01:21 两条内容门禁复检通过，01:23 总门禁改为报 index.html 陈旧（index_html_chars 从 1527710 变为 1528775）。时间线与并行会话的写入与修正吻合，与 HEAD 代码无关。
- blast_radius：只影响未提交的工作区快照，已提交的 aee5541 不受影响；受影响路径是 validate_platform 的两条子门禁与 index 新鲜度检查，以及 CI 第 2、3 步。
- confidence：high。

**已做的处置与剩余动作**

两条内容门禁已由并行会话在 01:21 前修正（复测通过）。剩余一步：提交前运行 python -X utf8 tools/build_index.py 重建 index.html，再运行 python -X utf8 tools/validate_platform.py 确认 ok=true；之后以 CI validate.yml 的实跑结果为准。

**相关记录**：TC-GATE-004、TC-GATE-005、TC-GATE-006；EXE-GATE-004 至 EXE-GATE-009；RM-GATE-002、RM-GATE-003、RM-GATE-004；证据文件 13、16、16b、16c、30、31、32。

## 七、回归安排

1. 并行改动提交前（关闭 BUG-GATE-001）：运行 python -X utf8 tools/build_index.py，再依次运行 tools/validate_platform.py、tools/public_paths_check.py、tools/repo_hygiene_check.py；期望 ok=true 且三个命令 exit 0。覆盖 TC-GATE-004、TC-GATE-005、TC-GATE-006、TC-GATE-001，并复验 TC-BUILD-001、TC-GATE-002、TC-GATE-003。责任：仓库所有者；时限：下次 push 前。
2. 公开发布前（补齐 AC-READER-001 与 AC-COMPAT-001）：浏览器中执行 TC-READER-001、TC-READER-002、TC-WORKBENCH-001 并截图留证。责任：仓库所有者；时限：公开发布前。
3. 公开发布前：push 或 PR 触发 validate.yml，核对五步全绿（TC-CI-001）；补跑 prompt_lab/evaluate_prompts.py 复核评测数字（TC-EVAL-004）。
4. 变更触发：任何并行会话再提交后，重跑本轮的全量命令行验证（validate_platform、check_repro_offline、两个 run_ab 自检、score_test 示例三例、studio 冒烟、数据检查四件、第 8 站框架复现两个脚本），确认读数不回退。

## 八、准出条件

**结论：conditional_go。** 依据：HEAD aee5541 冻结快照上自动门禁与离线复现范围全部通过（20 条用例通过）；26 条用例中 1 条失败（工作区快照总门禁因 index.html 陈旧）、5 条未执行（浏览器级阅读器交互、workbench 浏览器交互、提示词评测重算、CI 实跑）；唯一缺陷 BUG-GATE-001 开放，定级 S3，只影响未提交的工作区快照；阻断验收项 AC-READER-001 待验证、AC-RELEASE-002 未通过。

放行条件（逐项可核验）：

1. 条件 1（提交前，仓库所有者）：并行会话改动提交前运行 tools/build_index.py 重建 index.html，再重跑 tools/validate_platform.py、tools/public_paths_check.py、tools/repo_hygiene_check.py 全部 exit 0，使 AC-RELEASE-002 转通过并关闭 BUG-GATE-001（对应 Q-GATE-001）。
2. 条件 2（公开发布前，仓库所有者）：在 Chrome 或 Edge 中按 TC-READER-001、TC-READER-002、TC-WORKBENCH-001 走查 index.html 与 workbench.html 并截图留证，使 AC-READER-001 由待验证转通过（对应 Q-READER-001）。
3. 条件 3（公开发布前，仓库所有者）：以 push 或 PR 触发 validate.yml，确认 ubuntu-latest 与 Python 3.10 下五步全绿（TC-CI-001），并补跑 prompt_lab/evaluate_prompts.py 核对评测数字（Q-EVAL-001）；任一失败即阻断发布。
4. 监控：每次 push 或 PR 自动运行 validate.yml 五步；任一子门禁失败即阻断合并，并在下次复检时重跑 tools/validate_platform.py。
5. 回滚：站点为单文件静态产物，出现回归时回退到上一个 validate_platform ok=true 的提交，当前可用回退点为 aee5541。

**未验证范围（5 条，公开可见时必须保留）**

1. index.html 的浏览器级阅读器交互（深链、搜索、字号、专注模式、已读打卡、皮肤、导图展开与导出 SVG、速记卡、提示词搜索与复制）未在浏览器中实测（TC-READER-001、TC-READER-002）：公开站点的读者体验未经真实浏览器验证，属阻断验收项 AC-READER-001，发布前必须补测。
2. workbench.html 的浏览器级交互（21 站深链切换、模块详情与数据流演示）未实测（TC-WORKBENCH-001）。
3. prompt_lab/evaluate_prompts.py 全量重算未执行（TC-EVAL-004）：提示词评测数字仍是仓库既有值，未与当前 64 条提示词重新对齐。
4. GitHub Actions（ubuntu-latest 与 Python 3.10）实跑未见记录（TC-CI-001）：本轮全部命令在本机 Windows 与 Python 3.13 上执行。
5. 前后测真实学习者作答与人工评分未采集：只用仓库自带示例作答与构造的越界、全零人工分验证了计分逻辑（TC-EVAL-001 至 TC-EVAL-003）。

**待确认事项**

| 编号 | 最小确认问题 | 状态 | 下一动作 |
|---|---|---|---|
| Q-GATE-001 | 并行会话的未提交改动全部提交后，public_paths_check 与 repo_hygiene_check 能否保持 exit 0，BUG-GATE-001 能否关闭？ | open | 改动提交后重跑三条命令并写入证据，复核 BUG-GATE-001 |
| Q-READER-001 | 本机没有浏览器自动化依赖，index.html 与 workbench.html 的浏览器级交互如何在发布前补测？ | open | 在装有 Chrome 或 Edge 的机器上按三条用例手工走查并截图，或安装 Playwright 后自动复跑留证 |
| Q-EVAL-001 | prompt_lab/evaluate_prompts.py 本轮未重跑，既有评测数字是否仍与当前 64 条提示词、12 个用例一致？ | open | 执行 prompt_lab/evaluate_prompts.py，与既有评测数字逐项比对并留证 |
| Q-CI-001 | GitHub Actions 实跑结果尚未取得，本机 Windows 与 Python 3.13 的结论能否直接迁移到 CI？ | deferred | 并行改动提交后在 Actions 页面核对 validate.yml 五步，失败则按日志定位环境差异 |

**验收清单（9 项，状态由用例最新执行派生）**

| 验收项 | 类别 | 关联用例 | 阻断 | 状态 | 备注 |
|---|---|---|---|---|---|
| AC-RELEASE-001 | core_flow | TC-GATE-001、TC-BUILD-001、TC-BUILD-002、TC-GATE-002、TC-GATE-003、TC-REPRO-001 | 是 | 通过 | HEAD aee5541 自动门禁全绿 |
| AC-RELEASE-002 | release_config | TC-GATE-004、TC-GATE-005、TC-GATE-006 | 是 | 未通过 | 01:21 两条内容门禁复测通过；01:23 总门禁复测仍失败于 index.html 陈旧 |
| AC-REPRO-001 | core_flow | TC-REPRO-001、TC-REPRO-002 | 是 | 通过 | HEAD 19 项、工作区 20 项均 failures=[] |
| AC-EVAL-001 | core_flow | TC-EVAL-001、TC-EVAL-002、TC-EVAL-003 | 是 | 通过 | pre 诊断、post 80 分线、越界报错、不足 80 判 fail 均验证 |
| AC-STUDIO-001 | permission_security | TC-STUDIO-001、TC-STUDIO-002 | 是 | 通过 | HTTP 层冒烟通过，未做浏览器渲染验证 |
| AC-PROMPT-001 | core_flow | TC-PROMPT-001、TC-EVAL-004 | 否 | 待验证 | 自检通过；evaluate_prompts 重算未执行 |
| AC-AGENT-001 | data_consistency | TC-AGENT-001、TC-DATA-001、TC-DATA-002、TC-DATA-003 | 否 | 通过 | 四项数据检查全部 ok=true |
| AC-READER-001 | core_flow | TC-READER-001、TC-READER-002 | 是 | 待验证 | 两条用例未执行，发布前必须补测 |
| AC-COMPAT-001 | compatibility | TC-WORKBENCH-001、TC-CI-001、TC-FW-001 | 否 | 待验证 | 第 8 站框架复现通过；workbench 浏览器交互与 CI 实跑未执行 |

汇总：总数 9；通过 5；未通过 1；待验证 3；阻塞 0；不适用 0。复算：5 + 1 + 3 + 0 + 0 = 9。
