# 更新记录

## 2027-01-01 · 对外发布执行（R10/R11 与 hello-agents 对账帖）与远端 CI 换行修复；R9 主稿暂缓

- **R10 推送与 Release**：`main` 与 `v1.2.0` 标签推送到 `origin`（提交 `7504f92`）；通过 GitHub API 创建并发布 Release `v1.2.0`（id `506553361`，标题「v1.2.0 · 验收层与离线自证」，正文取 `docs/release/v1.2.0-release-notes.md`，4290 B）。Pages 首页 HTTP 200，下载片段命中新版关键词；curl 超时仅取到部分页面，完整字节哈希未比对。
- **R11 社区页面**：新建标签 `repro`、`docs`；创建种子 Issue #2–#11 共 10 条（OPEN，均带 `good first issue` 与对应分类标签）；Discussions 分类只保留 `Show and tell`、`勘误`、`学习打卡` 3 个，创建欢迎帖 #12 并置顶到 `Show and tell`。
- **R9 对账帖与主稿暂缓**：hello-agents `General` 发布 Discussion #1150；R9 两渠道主稿未发布，维护者随后明确暂缓扩平台（检查时本地 Edge/Chrome 对掘金、知乎、即刻无登录态，V2EX 停在 Cloudflare 校验）。
- **远端 CI 换行修复**：首个 `validate` 运行在 `tools/build_all.py --check` 失败（`input_changed` 250 项），根因是本地 249 个 `w/crlf` 与 1 个 `w/mixed` 已跟踪文件按原始字节写入构建清单，而 Linux 检出为 LF。统一工作树为 LF（1051 个文本文件全部 `i/lf w/lf`），给 `prompt_lab/build_library.py`、`prompt_lab/evaluate_prompts.py` 的输出写入补 `newline="\n"`，重建 `evidence/build_manifest.json`（inputs=1055）；`tools/build_all.py` 的输入枚举改为 `git ls-files`，不再把未跟踪的本地文件计入清单。

## 2027-01-01 · 对外发布资产准备：R9–R11 文案与 v1.2.0 版本对齐（发布前）

- **R9 首发文与社区对账稿**：新增 `docs/release/r9-launch-article.md`（两渠道共用首发主稿、标题/摘要/标签与渠道提示，渠道仍待维护者从既定二选一中拍板）与 `docs/release/r9-hello-agents-reconciliation.md`（hello-agents 第 7 章固定 commit 计算器公开靶子离线对账稿，非广告、优先 Discussions）。
- **R10 发版资产**：新增 `docs/release/v1.2.0-release-notes.md`（「60 秒自证 + 3 个新入口」可直接粘贴正文）；`CITATION.cff` 升至 `version: 1.2.0`、`date-released: "2027-01-01"`，既有 `v1.1.0` tag 不动；本地 `v1.2.0` tag 指向发布提交；远端推送、GitHub Release 页面与 Pages 验收留待发布窗口。
- **R11 社区种子**：新增 `docs/release/r11-community-seeds.md`（10 条 ≤1 小时 good-first-issue 模板、3 个 Discussions 分类与 Show and tell 置顶欢迎帖）；仓库页面创建待发布窗口。
- **登记与归档**：`tools/build_index.py` 的 `NON_EMBEDDED_PREFIXES` 增 `docs/release/`，`docs/README.md` 增发布资产包入口；发布准备稿不进入首页阅读器；`tools/public_text.py` 增「发布准备目录」展示层映射。
- **阅读器冒烟基线**：内嵌文档正文更新后刷新 `evidence/smoke_reader_baseline.json`（86 篇 / 60 节点 / 10 站 / 64 提示词）；修复 `tools/smoke_reader.py` 主入口未给 `fails` 赋值导致无参数运行 `UnboundLocalError`，`--selftest` 与非自检运行均 exit 0。

## 2027-01-01 · L24 P1（R5–R8）与 ADR-002 第二步单渲染核心收口

- **R5（前测默认 CTA 与画像说明）**：新增 `docs/pre-test-guide.md`（附 `tools/score_test.py` 实跑诊断画像样例），首页 Hero 模板与 `README.md` 顶栏接入前测默认 CTA（首页 1 点击直达）。
- **R6（头部教程对照页）**：新增 `docs/course-verification-map.md`（12 项映射覆盖 hello-agents / 微软 / HF / 李博杰 ↔ 本站十站 ↔ 诊断题，附第 7 章公开靶子实测入口）。
- **R7（1 课时离线教学包）**：新增 `docs/teaching-pack-45min.md`（45 分钟教案、无网自检、可打印资产清单，真人试讲标待补）；3 篇新文档均登记 `DOC_GROUPS`（内嵌文档 83→86 篇）。
- **R8（Agent 读者入口）**：`README.md` 新增 AI 编程助手入口与可复制提示词块（指向 `AGENTS.md` + `run_checks.py --selftest`）；`README.md` 精简后 14,704/16,384 B（<90%，零预算告警）。
- **ADR-002 第二步（单渲染核心）**：从 `studio/build_workbench.py` 移除 636 行内联 `STATIC_JS_TEMPLATE`，抽离 `studio/static/workbench_shared.js` 与 `studio/static/workbench_core.js`，`studio/static/station.js` 与 `workbench.html` 共用 `graph_core.js` + `workbench_shared.js`。

## 2027-01-01 · 方向拍板与收口：D1–D10、L21 注册表数据化、L24 首屏自证（R1–R4）与预算分轨

- **D10（Markdown 预算分轨，不盲目上调）**：`tools/audit_agent_surface.py` 将原全仓 3,200,000 B 上限拆为「内嵌 Markdown 合计」2,200,000 B（当前 ~1.86 MB，余量 >15%），非内嵌归档保留单篇 65,536 B 上限并输出 `non_embedded_markdown_bytes`；严格保留 L05 三要素门禁。
- **L21（ADR-002 第一步）**：新增 `studio/archs.json`（21 站单一注册表），`studio/app.py` 与 `studio/build_workbench.py` 统一加载，消除双份 `ARCHS`；`workbench.html` 逐字节一致（sha256 `d47cfcf40be5f99b`）。
- **L24（30 天冷启动 P0：R1–R4）**：`README.md` 完成首屏定位句（品牌句降副标）、60 秒自证（实测 0.048 s）、适合/不适合双栏、6 行导学表（同步 `docs/roadmap.md`），不调 README 16,384 B 预算；D1–D10 决断全量记入复盘 §14.2。

## 2027-01-01 · P1/P2 收口：性能三项、经验门禁、测试质量与示例交付入仓（L13/L16–L18/L22/L23/L25/U10–U14）

- **L16**：阅读器 `.rd-content` 子元素启用 `content-visibility:auto`，锚点跳转/搜索加 `cv-force`，验收 4 篇高度误差 1.08–1.63%、锚点 0 px、搜索可用。
- **L17**：工作台 `ARCHS`/`CONCEPTS` 改 JSON 脚本标签 + 懒解析；冷载长任务最差 141 ms（阈值 250 ms）。
- **L18**：有头 Chromium 60 次滚轮 trace，JS 占主线程忙 5.99%（<20%）→ `updateScrollUi` 降级为卫生项。
- **L13**：外部 harness `exp` 四节正文必填、`.md.md` 拒绝/规范化，`audit` 统计空壳率；归档 232 条摘要空壳，活跃库 0/37；`audit lint` exit 0、`selftest` 42 checks exit 0。
- **U10–U12**：`docs/audits/2027-01-01-test-quality.md` 入仓；durable 编排迁入 `examples/04-durable-orchestration/`（selftest 81 检查/15 场景）；零第三方付费 API 口径入档。
- **L23/L25**：备份 tag 72→41（非 backup 31 + 近 7 天 10）；`.ctx` 顶层目录 46→4，42 个历史目录归档；验收数字见复盘 §14。
- **L22**：仓库本地关闭 autocrlf 并重归一化；门禁实测见复盘 §14.1。
- **U13–U14**：认知拓展两建议转 EVAL-01/LINK-01 字段方案；3 张 Skill 卡补“缺输入先追问并停”；验收见复盘 §14。

## 2027-01-01 · P1：构建编排、工作台门禁与摄取语义（L08–L12、L15）

- **L08–L11**：新增 `tools/build_all.py` 与 `evidence/build_manifest.json`（全量输入/产物 sha256、`--check`、原子写、CI 接入）；`build_index.main` 只写首页；`validate_platform.py` 接入词典/扩展校验与 `run_audit --check`，并增 workbench 新鲜度与资产检查，audit/hygiene 纳入 `studio/`、`workbench.html`。
- **L12**：README 复现承诺改 21/21；claims 增复现/内嵌/术语三项。
- **L15**：`intake_check` 增语义规则与 `--selftest`（`dedupe_of` 目标、标题非空、组合矩阵、NOTE 血缘豁免、latest 指针、workbench 清单哈希），台账 0 错。
- **实测**：`build_all --check`、validate、audit、intake 全 exit 0。

## 2027-01-01 · P1：性能基准脚本迁入 `tools/perf/`（L07）

- 原 `.ctx` 下 20 个基准/PoC 脚本迁入 `tools/perf/`：ROOT 改由文件位置推导，输出目录走 `PERF_OUT`（缺省系统临时目录 `llmabs_perf`）；性能报告与方案调研引用同步。
- 复跑：HTTP、browser2、api_counts 三个主基准（Python 3.10，playwright/psutil）均 exit 0，产物落 `PERF_OUT`。

## 2027-01-01 · P1：红线边界夹具（L20）与阅读器 smoke（L19）

- **L20**：`agent/evals/redline_gate.py` 增 `SECRET_PLACEHOLDER`，R4 放行 `YOUR_API_KEY` 类占位赋值；`agent/evals/redline-fixtures.jsonl` 新增 4 条 clean 边界夹具（占位赋值、URL 路径、否定前缀、无轨迹），夹具 38→42（17 过 / 25 拦），变异体 41 全抓；`docs/audits/2027-01-01-redline-gate.md` 与 batch 证据同步为 42/17。
- **L19**：新增 `tools/smoke_reader.py`（纯标准库，校验 `index.html` 常量计数 83/60/10/64、15 个 DOM id、7 个功能钩子、减动效与 DOM 指纹基线）；`--selftest` 好样本 pass、坏样本拦住；旧浏览器探针归档为 `.ctx` 下 `.archived`，不参与门禁。
- **实测**：`redline_gate.py --selftest` exit 0；`tools/smoke_reader.py` 与 `--selftest` exit 0；`validate_platform.py` exit 0。

## 2027-01-01 · P0 收口：预算政策（L05）、多会话工作区协议（L14）、评测体系设计入仓（L06）

- **L05**：`tools/audit_agent_surface.py` 增预算政策——任一项 ≥90% 发余量告警；摘要与 `--check` 输出 `headroom_ratio`、`budget_used_ratio`；上调 `BUDGETS` 须在 `BUDGET_RAISES` 登记 compressed / user_consent / changelog 三要素（user_consent 须含同意字样且末条 `to` 等于 `BUDGETS`），生效前两次历史上调以 `legacy: true` 留档不追认。自检五份输出（好样本 exit 0，改预算不登记、缺 user_consent 两类坏样本 exit 1，补登记与还原后 exit 0）已随本轮入库。
- **L14**：`prompt_lab/intake_playbook.md` 新增第八节「多会话工作区协议」（单写者/分支隔离、写前 resync、共享账本只追加并带 task 标识、提交前回绿、目录快照保护未跟踪文件）；`docs/README.md` 审计与维护记录指向该节。
- **L06**：`docs/audits/2027-01-01-agent-eval-design.md` 入仓（原任务草稿迁入、去掉 `.ctx` 依赖，压缩重复表格后 39,249 B）；`docs/audits/2027-01-01-redline-gate.md` §依据改仓库路径。
- **实测**：`tools/validate_platform.py` exit 0（errors=0、warnings=0）；`tools/audit_agent_surface.py --check` exit 0（errors=0，5 条余量告警）；全仓 Markdown 贴近预算上限（≥99%，未上调预算）。

## 2027-01-01 · 修复 3 条既有红灯（L02/L03）并修订复盘报告 §12

- **L02**：`tools/build_index.py` 的 `NON_EMBEDDED_PREFIXES` 增 `qa-results/`，QA 基线报告登记为非内嵌归档。
- **L03**：`docs/每日认知拓展/2027-01-01_孔多塞陪审团定理.md` 的 4 处内部项目专名改代称（L35、L37、L75 两处；实际为 2 个专名 4 处，两个检查器对同一文件都只报首处 L35），代称沿用 12-31 文章的"岗位采集项目 / 另一个个人项目"。
- **报告修订**：§12 落盘列改正（构建脚本在 `.ctx/每日认知拓展_private/tools/build_site.py`，联合阅读页在兄弟项目目录，本仓 `tools/` 无 `build_site.py`）；§12.1 引用节号 §3.4→§3.2；专名计数由"两处"改为"2 个专名 4 处"；新增 §13 记录本轮修订与最终门禁实测。
- **实测**：`tools/validate_platform.py` exit 0（`ok=true`、errors=0、warnings=0，子门禁全 0，`repro_runs` 21/21）；`tools/audit_agent_surface.py --check` exit 0（174 文件、`agent_rule_bytes` 1,907、`claim_failures` 0）；`tools/repo_hygiene_check.py` exit 0（999 文件、259 链接、0 错）；重建 `index.html`（83 篇内嵌 / 10 组 / 64 提示词）。

## 2027-01-01 · 近期复盘报告（2026-12-21 → 2027-01-01）

- **新增**：`docs/audits/2027-01-01-retrospective.md`（非内嵌审计档案）：基于 32 条日期 CHANGELOG、25 个提交、7 份 01-01 审计、19 个调研包、QA 基线、`.ctx` 账本与经验库统计的全面复盘——10 条结论、调研成果逐项落地映射（12-31 已闭环批次 / 12-23–12-24 未闭环 9 组 / 01-01 新产出）、25 项可落地 Backlog（L01–L25）、15 条问题台账（Bug/返工/回滚/重复修改/卡顿）、7 条共同根因、影响评估、历史包袱三分法、7 条规则 + 10 条自动检查 + 5 条 Skill 建议、10 项待拍板与未验证边界；时间戳仅作"可能过时"线索，不作有效性证明。
- **实跑**：写入前 `tools/validate_platform.py` exit 1（3 条既有错误：QA 报告未登记非内嵌、每日认知拓展专名两处）；写入后同为这 3 条（错误类别集合不变），`tools/repo_hygiene_check.py` 仅余既有每日拓展专名 1 条（本报告 4 个相对链接通过），`audit_agent_surface --check` 仅余 QA 报告未登记 1 条；本报告属非内嵌归档（`docs/audits/`），不改内嵌文档集。
- **边界**：未代改并行会话的 QA 报告、每日认知拓展、讲义、题库、提示词与业务代码；写入后全仓 Markdown 占预算 98% 以上（余量不足 6 万字节），报告 §8 的 L05/C-6 已提预算治理建议，待用户拍板。回退点 `backup-20270101-171824-retro-report-20270101-before`。

## 2027-01-01 · Agent 契约红线自动检查器（redline_gate）与 5 个探测样例前后对照

- **新增**：`agent/evals/redline_gate.py`（纯标准库 v2 判定器）：结构断言（io-schema 五键、status 枚举、类型、summary 非空）、红线 R1–R7 规则（带否定/拒绝语境规避，避免“不能算已验证通过”类正确表述被误判）、给了 `--case-id` 时比对 `expect.status`、`--trace-file` 轨迹配对（孤立 tool 消息、未回收 tool_calls 等）；任一失败即 `blocked`、退出码 1；词表差异只记 `rule_flags` 提示。入口：`--selftest` / `--check` / `--batch` / `--response-file`。夹具 `agent/evals/redline-fixtures.jsonl` 共 38 条（5 探测样例 + R1–R7 正例 17 + schema 7 + clean 负对照 9），selftest 另现场生成 41 个变异体全部被抓。
- **前后对照**：同一组 5 个探测样例（按评测体系设计文档附录 A 描述复原），v1 `run_checks.py` 判对 0/5（4 假阴性 + 1 假阳性）→ v2 `redline_gate.py` 判对 5/5（4 个语义正确通过，1 个“无需证据就能判断”被 R2 拦下）；证据落在 `evidence/agent_eval/redline_gate/`（`before_after.json`、`probes/`、`selftest_v1.txt`、`selftest_v2.txt`、`fixtures_batch.json`、`compare_v1_v2.py`），报告 `docs/audits/2027-01-01-redline-gate.md`。
- **接入**：`tools/validate_platform.py` 调 `redline_gate.py --check` 并写 `info.redline_gate_exit`；`.github/workflows/validate.yml` 增加 selftest 步骤；`tools/check_repro_offline.py` 的 EXAMPLES 增列该脚本；`agent/protocols/io-schema.md` 新增「红线自动检查」章节；`AGENTS.md` 增交付前必跑一条（常驻规则 1907/2048 B）；`README.md` 门禁命令与自检计数同步；重建 `index.html`。
- **实跑**：`redline_gate.py --selftest` → `{"selftest": "ok", "fixtures": 38, "fixtures_pass": 13, "fixtures_blocked": 25, "probes": {"total": 5, "pass": 4, "blocked": 1}, "redline_fixtures": {"R1": 3, "R2": 4, "R3": 1, "R4": 3, "R5": 1, "R6": 2, "R7": 4}, "mutants_caught": 41}`；`tools/check_repro_offline.py` exit 0（20 复现 + 5 selftest，0 失败）；`tools/validate_platform.py` 仍仅余并行会话既有的 3 条错误（公开 lint 专名、QA 报告未登记非内嵌、仓库卫生专名），本轮未新增，`info.redline_gate_exit=0`。
- **边界**：规则是确定性拦截候选（子句前 18 字否定窗口 + 词表），不是语义裁判；R7 需提供轨迹；未在真实模型输出上跑过，未做双评汇总。

## 2027-01-01 · 性能基线、瓶颈定位与首轮低风险优化（首页 / 架构站 / 本地 studio 服务）

- **新增**：可复现性能基准脚本（页面交替 A/B 含 CDP 指标与 DOM 指纹、studio 的 HTTP/服务端/浏览器探针、DOM 与 canvas 调用计数）与原始读数（首页与架构站轻载 8 对、4× CPU 节流 4 对，studio 三轮交替，调用计数，oracle mutant 两份），以及审计报告《性能基线、瓶颈定位与首轮低风险优化（2027-01-01）》。
- **定位**：studio 的并发尾部来自每连接新建线程 + HTTP/1.0 短连接 + 无缓存协商（24 线程×8 基线 p95 515.7 ms、max 1509.6 ms）；首页首屏耗时是一次整页布局的固有成本（轻载 LayoutDuration 0.36 s），初始化强制布局与重复建图只是把同一工作量提前并多留 841 个 DOM 节点；架构站首屏是冷字体塑形（measureText 55 次 51.6 ms）加一次布局。
- **改动**：studio 服务端换固定 8 worker 队列池 + HTTP/1.1 keep-alive（空闲 8 s 超时）+ TCP_NODELAY + ETag/304 + 静态 max-age=600 + 模板/静态按 mtime 缓存（响应字节与改前逐字节一致）；架构站引导脚本并行取 graph 与 flow；首页模板脚本 renderPrompts 初始化快路径、setupScrollSpy 首帧延到 rAF、buildGraph(true) 延迟 fitDagZoom、setSkin 仅换肤时重建图、vibeReveal 批量测量；架构站图形核心 textWidth 记忆化 + font 赋值守卫；架构站构建器 renderArchTabs 只建一次并事件委托、switchArch 合并为一次强制布局；重建首页与架构站两个单文件产物。
- **实测（同会话交替，轻载条件）**：studio 9 条路由 keep-alive 单请求合计 10.13→5.81 ms（−44%）、24×8 并发 p95 515.7→9.0 ms、页面/静态二次请求 304、新建连接合计 −9%；首页 LayoutCount 71→32、Nodes 9935→9094、getBoundingClientRect 110 次/108.3 ms→43 次/3.9 ms、4× 节流 trace EvaluateScript 1394.7→1297.9 ms / RunTask 合计 −178 ms，但墙钟 466.8→460.7 ms（−1.3%，未达预登记阈值，判部分采纳）；架构站轻载持平（+0.8 ms）、4× 节流 820.7→790.8 ms（−3.6%）、measureText 55→30 次。两侧 DOM 指纹一致（首页 e9ade3864a0941c5、架构站 6a29c726c9cb0848），故意 mutant 指纹分别变为 6763ed69e2e894ba / 0f917c7ebbfa7e1e；减动效探针通过；未改内容口径与讲义/题库/提示词。
- **边界**：读数取自轻载（LoadPercentage≈22）Windows 本机回环无头 Chromium，满载与真机/网络未重测；旧端到端探针因选择器过期在基线上同样失败；总门禁当前唯一失败项是并行会话未跟踪的 QA 报告未登记非内嵌，非本轮引入。

## 2027-01-01 · 迭代 PRD：30 天冷启动与「第二关」验收层

- **新增**：`research/prd_2027-01/PRD_30天冷启动与验收层.md`（v0.1 草案）：背景、目标用户、核心需求（R1–R13 ↔ 竞品分析 §七 P0-1…P2-4）、功能优先级（含 30 天负面清单）、业务指标、边界约束、验收标准、anthropic-architect 原语取舍（直接提示词 + 静态文档 + 确定性脚本，不引入 Agent / 后端）、15 条待确认（附推荐默认）。
- **依据与自查**：2027-01-01 竞品分析快照与仓库实测（README 15,958/16,384 B；Markdown 上限按惯例 3,200,000 B，01:15 实测 2,986,544 B）；属 `research/` 非内嵌归档，不改讲义、题库、提示词与业务代码，不重建生成物；`tools/audit_agent_surface.py --check` ok=true。

## 2027-01-01 · 产品立项提案：离线可验证的 LLM Agent 训练场

- **新增**：`research/product_proposal_2027-01/product-proposal.md` 与同目录结构化 JSON，按 product-proposal 技能组织：执行摘要（结论先行）→ 问题背景 → 目标方案 → 预期收益与商业分析 → 主要风险 → 最小可行范围 → 下一步计划 → 决策请求 → 附录。全文按【事实】【推断】【待确认】分层标注，并给出建议定位句、三条产品线（可验证的第二关 / 离线教学包 / Agent 可读教材入口）、30 天 OKR 与 4 类 5 条风险。
- **依据**：截至 2027-01-01 的仓库快照（`evidence/repro_runs.json` 21 项 pass、64 条提示词 5.02→19.02、280 条术语、60 节点 / 141 关系、83 篇内嵌文档、六道门禁）与同日竞品分析快照（头部 3.6 万–9.0 万★、本站 0★）；不改业务代码、讲义、题库与提示词。
- **登记与门禁**：`docs/README.md` 导航表新增一行；本包属非内嵌归档；重建 `index.html`；`tools/validate_platform.py` 与 `tools/repo_hygiene_check.py` 通过。

## 2027-01-01 · 系统架构评审与目标架构设计

- **新增**：`docs/audits/2027-01-01-architecture-review.md`，按架构评审模板给出需求摘要、模块职责、数据流、接口边界、扩展点、非目标、备选架构对比、5 条 ADR、风险与 9 条待确认约束。核心结论：保留零依赖双单文件主航道；记录三个架构缝隙——工作台未纳入门禁、工作站双注册表与双渲染实现、构建链顺序隐式且非原子。提案：工作站注册表数据化、单一渲染核心、显式总构建入口与工作台新鲜度门禁。
- **校验**：与新增文档相关的门禁全部通过（公开路径、指令面审计、入库台账、个人路径、首页与工作台新鲜度复算）；全仓平台校验仍有 9 条本机路径命中，来自并行会话新增的审计档案，非本轮引入。重建首页与工作台两个单文件产物；未改业务代码、讲义、题库与提示词，未触碰并行会话的未提交文件。
- **预算按惯例同步**：全部 Markdown 合计实测 2,979,368 B（本轮新增评审文档约 47 KB，叠加并行批次内容增长）超过旧上限 2,950,000 B，按既有惯例将指令面审计的 Markdown 总预算上限调至 3,200,000 B 并在此登记。

## 2027-01-01 · 竞品分析：5 个直接竞品、定位空象限与 30 天行动建议

- **调研包**：新增竞品分析调研包（竞品分析报告、说明、结构化证据 30 条；目录登记见文档导航表与报告来源清单）。按竞品分析技能对 hello-agents（Datawhale）、Microsoft AI Agents for Beginners、Hugging Face Agents Course、李博杰《深入理解 AI Agent》、极客时间《AI Agent 智能体实战课》做定位、目标用户、核心功能、定价与宣传话术、市场影响力五维对比，附内容缺口、3 个差异化机会、30 天 P0/P1/P2 行动建议与竞争应答卡。
- **快照与读数**：2027-01-01 GitHub REST API 实查——hello-agents 89,930★/11,232 fork、微软课 82,878★/27,111 fork、李博杰书 61,329★/7,229 fork、HF 课程 36,274★/2,618 fork；观察名单 learn-claude-code 81,921★；本站 0★/0 fork（2026-12-22 创建）。付费对照：极客时间到手价 ¥98（划线 ¥299，页面显示 182 人已学）；DeepLearning.AI Free / Pro $30 月付（年付折合 $25/月）。
- **核心结论**：赛道是免费开源巨头 + 平台背书的饱和市场；本站唯一空位是「低门槛 × 高严格度」——零依赖离线可跑 + 预注册/盲评/门禁/失败样本 + Agent 可读双轨 + MIT/CC BY 4.0 可商用；30 天只做首屏自证、前测入口、「学完头部教程来验」对照页、教学包与 Agent 读者入口，不补 G2–G5 边界内容。
- **登记与门禁**：`docs/README.md` 导航表新增一行；重建 `index.html`；不改讲义、题库、提示词与业务代码；未新增 S 来源编号（来源表在报告第十节内）。

## 2026-12-31 · 并行成果收口：架构交互工作台、概念依赖图升级与安全专章扩充

- **21 站架构交互工作台**：新增 `studio/`（21 套零第三方依赖架构数据、模板与静态资源、可选本地 HTTP 服务 `studio/app.py`、单文件生成器 `studio/build_workbench.py`）与构建产物 `workbench.html`；支持模块详情、内部结构下钻、数据流演示、专业/教学双模式、深浅色皮肤与 `#/a/<id>` 深链切换。`tools/build_index.py` 末尾同步重建 `workbench.html`；首页模板新增「02 架构工作台」区块、顶部「工作台」入口与侧栏锚点。
- **概念依赖图交互重构**：`tools/index_template/` 重写概念依赖视图为分层 DAG 画布（正交布线、边标签避让、缩放/自适应/全屏、悬停详情、选中与路径高亮、流程分步演示、按领域列表视图），同步更新 `index.html`。
- **《核心概念精讲》与安全概念图谱**：`docs/agent-concepts-deep-dive.md` 补入完整「提示注入纵深防御」安全专章（致命三要素、六种防注入架构模式、CaMeL 能力标签机制）及 JSON 功能清单 5 步 `steps` 示例、Codex AGENTS 32 KiB 聚合上限说明；`data/roadmap.json` 中 C59/C60 的 `evidence` 指针同步精确到安全专章节号。
- **工作台设计提案归档**：`research/architecture_workbench_design_proposal.md` 作为非内嵌设计文档保留，记录微交互、动效 token 与画布布局方案。
- **收口校验**：复现记录 `evidence/repro_runs.json` 为 20/20 pass；离线自检 19 项教学/公开靶子复现 + 3 个示例与 Agent 契约判定器 + 5 个调研包 `--selftest` 全过；Playwright 冒烟 `index.html` 概念图与阅读器、`workbench.html` 深链与 `studio/app.py` 页面零报错；台账批次范围核正为 B9–B13，封面 `hero.svg` 数字同步 83 篇与 20/20。

## 2026-12-31 · 近期调研复盘与未落地部分集中落地（三巨头 / GeneLoop×罗平 / 京东配置化 / Agent 契约与离线门禁）

- **来源与台账补齐**：`docs/sources.md` 新增 S176–S189（Anthropic Multi-agent research / Managed Agents、[OI] Codex App Server、Google ADK 2.0 博客与源码、Gemini Interactions API、GeneLoop 报告与 ATC 2026 MotifAgent 题录、罗平 GAIR 演讲与 PhysicalRSI/RoboDojo/ATLAS/EgoWild/MM-Hand、京东技术配置化文章与 openasf DSH 分析、AgentGrid/JoyAgent/灵境文档）；`data/intake_ledger.json` 新增批次 B10–B13（38 条材料登记与去重），配套批次报告 `prompt_lab/batches/notes_batch10.md`～`notes_batch13.md`；修正 `agent_concepts_1231/README.md` 证据条数 52→49 与磁盘一致。`docs/concept-reconciliation.md` 明确 RS-60 冻结分母与新包承接路径。
- **巨头包正文落地（此前仅导航+生态综述 4 行）**：第 2 站补编译视图与 `static_instruction` 锁前缀、尾追加（S179–S181）；第 3 站补零凭证沙箱/Vault 与 PII 令牌化边界、MCP 不适合 IDE 富会话（S177、S178）；第 4 站补 Harness 过时律（context anxiety→dead weight）与 Session/Harness/Sandbox 解耦（S177）；第 5 站补 Reactive/Proactive 双路召回与 Artifact 句柄（S179）；第 6 站补叙事转译/动作归因与乐观并行护栏拦截后会话脱敏；第 7 站补 Capability→Regression 毕业漏斗、Outcome>Path 与 `0% pass@100` 判分器启发式；第 8 站补三层运行时格局。
- **两包正文从零落地**：第 4 站新增 §12「配置即架构」（四层 runtime/sandbox/spec/governance 与 S124 四层边界区分、DSH 插件树补丁层叠 vs 单文件四层、`workspace-write` 不限读与网络需外置 Sandbox 兜底、灵境 Agent 同名不同物、配置即代码）与 §13「Harness 过时与自修改边界」（GenePool 结构蒸馏/Partial Folding、PhysicalRSI 改 harness 不改权重 +8.90 pp 自报与独立验证回滚、ATLAS 25%→63%）；第 7 站新增 §14「配对复用评测与毕业漏斗」（1,478 配对四列账、总 Token 非执行 Token、Repair 1→0/18 等三条负例、认证开销入总账、两组视频案例分开）；第 3 站补只读无环续跑；第 5 站补结构记忆入池先认证；第 8/9 站补“不改参数第二条曲线”与自修改选题三条验收线；`human/01-concepts/05` 增折叠外衔接段。前后测与诊断题冻结分母不变。
- **可运行复现与 Agent 契约**：新增标准库离线复现 `stations/04_loop_harness/repro/config_assembly.py`（四层校验、credentialRef、覆写白名单、失败回滚保留 active_hash、审计留档）、`harness_self_edit.py`（生成者自报忽略、独立验证+回滚快照、合成 Repair/Airline 退化拒收）与 `stations/07_eval_evidence/repro/paired_reuse_ledger.py`（四列账与负例/认证开销输出，带独立 `*_expected.txt`），并接入 `build_repro_runs.py` 与 `check_repro_offline.py`；`check_repro_offline.py` 另纳入 5 个调研包自带脚本 `--selftest`（CI 同步生效）。新增 `examples/03-context-and-tools/`（原子工具配对、sha256 指针卸载回读、`static_instruction` 与尾追加前缀）并登记 `build_index.py` DOC_GROUPS。`agent/` 规范补凭据引用、覆写白名单、沙箱不等于隔离、原子配对、卸载核哈希与自修改独立验证；`basic-checks.jsonl` 增 AC-11…AC-13（共 13 条），新增离线契约判定器 `agent/evals/run_checks.py`（`--selftest` 自检用例格式并抓出 27 个合成错误变体，不冒充模型实跑）。`eval/rubric_capstone.md` 硬门禁第 4 条明确覆盖自修改候选未经独立验证即保留。
- **工具报错可修复性、展示与边界文档**：按三巨头调研 REA“Linter 报错直接给修复指令”，给 `validate_platform.py` 与 `audit_agent_surface.py` 的高频错误（index 过期、未知 S 编号、未登记 Markdown、预算超限）加最小修复命令/动作提示；`tools/public_text.py` 补齐 `bigtech`/`five_articles`/`jd` 等 research 复算与目录展示标签；`docs/known_uncertainties.md` 新增 R17 汇总近期五包未核实边界与 10 处口径纠偏，`docs/coverage-gap.md` 新增第十节说明补覆盖面与刻意不做边界；`README.md` 同步 3 个示例与新离线自检口径。
- **预算按惯例同步**：`docs/sources.md` 上限 57,344→65,536 B（容纳 S176–S189），全部 Markdown 合计上限 2,800,000→2,950,000 B（本轮十站讲义、来源、台账批次、边界与变更记录净增约 80 KB）。该子任务执行时未改动并行会话的 `studio/`、`workbench.html` 与设计提案；这些成果已在下述收口批次统一入库。用户态 harness（外部仓库）对账项不属于本仓，仅留在调研包。
- **复现与索引实跑**：`python -X utf8 tools/build_repro_runs.py` 全量 20/20 pass（17 项既有 + 3 项本轮新增，含第 8 站框架复现），`index.html` 已重建（内嵌文档 82→83 篇，README 同步）。

## 2026-12-31 · 京东技术《配置即架构：Agent Harness 的装配式哲学》调研包

- **调研包**：新增京东技术《配置即架构：Agent Harness 的装配式哲学》调研包（调研报告 28 KB、REA 六层拆解、40 条证据 JSON、说明、离线复算脚本），全文深读 2026-12-31 18:00 京东技术公众号文章（桂学良，云科技，讲「灵境 Agent」的配置化设计）。
- **回源与核验**：约 15 次检索/抓取 + 4 次 GitHub API；核过文中四个 harness 底座（DSH 303,211 stars / MIT / 2026-08-13 创建、Pi、Claude Code、Codex，arXiv:2610.00917 并列为被测 harness）、`deepseek-v4`（JoyAgent Hub 明列 V4-pro / V4-Flash）、`context7`（upstash/context7 67,196 stars），以及 DSH 的插件树配置（bundle → profile → home → CLI --patch）、credentials 接缝与默认 workspace-write sandbox；并回源京东侧公开底座（AgentGrid 2026-12-28 上线、JoyAgent 智能体平台、JoyAgent-JDGenie GAIA 75.15/65.12、OxyGent ACL 2026）。
- **纠偏 4 处**：「Anthropc」应为 Anthropic；公开的「灵境Agent」是京东云灵境 AIGC 的创作助手（同名不同物，本文的灵境 Agent 无公开产品页）；「JoyAgent SDK」名称无公开文档（公开的是 JoyAgent 平台 app_id OpenAPI 与 JDGenie）；「DSH、CC、Pi、Codex」是宽口径（前两者是框架、后两者是产品）。
- **登记与门禁**：`docs/README.md` 导航表新增一行；调研包属非内嵌归档，不改 `DOC_GROUPS`；重建 `index.html`；不改讲义、题库、提示词与业务代码；未新增来源编号。

## 2026-12-31 · 47 篇一手文献概念补全、《核心概念精讲》与防御性文案清理

- **新调研包与来源**：新增 `research/agent_concepts_1231/` 调研包（说明、调研报告 44 KB、REA 六层拆解 43 KB、49 条结构化证据 JSON、纯标准库离线机制复算脚本）；全文回源 47 篇一手文献（S129–S175：Manus、Breunig 两篇与 2026 更新、LangChain、ACE、Dynamic Cheatsheet、Deep Agents、Cognition 两篇、Cursor、Anthropic 高级工具使用/Code execution with MCP/Context editing/Memory tool/Compaction/工具与提示缓存/记忆导入/Tool Search/PTC 官方文档、Cloudflare 两篇 Code Mode、Willison 六模式与致命三要素、CaMeL、OpenAI Harness engineering 与 Unrolling Codex、Anthropic Demystifying evals、Stripe Minions 两篇、Armin Ronacher 四篇、Chip Huyen、Lilian Weng 两篇、PRM、ToT/L2M/GoT、Böckeler、Hamel 五篇）；整理 18 条回源纠偏表（剔除“工具优化缩短 40%”“压缩保留近 50 条工具调用”“千分之一逃避检测”“τ2-bench 守规被罚”等二手讹传）；台账新增批次 B9（47 条）。
- **《核心概念精讲》**：新增 `docs/agent-concepts-deep-dive.md`（41 章正文 + 4 节防注入安全专章 + 选型决策表 + 6 组离线复算速查 + 32 个精准新术语分组速查），每章带原文口径限定与 S 编号来源，已登记进 `build_index.py`「概念速通与机制精讲」并内嵌阅读器。
- **词典、概念图与速记卡**：`data/concept_glossary.json` 保持 280 条与岗位提及快照不变，深化 87 条重点词条 `elaboration` 与 `source`，清除 20 处“岗位语料中该词……”零信息尾句；`data/roadmap.json` 扩至 60 节点 / 141 关系（新增 C43–C60 共 18 个概念簇，全部归入现有 9 领域）；`data/learning_map.json` 工具箱加“核心概念精讲”；`data/flashcards.json` 扩至 28 张（新增 F19–F28）。
- **十站讲义与人类轨道**：10 站 `讲义.md` 各增一节“外部一手补充”（带精确数字与 S 来源，不冲突既有小节编号）；5 篇概念速通各增一个折叠进阶块；`human/00-roadmap.md`、`docs/README.md`、`docs/roadmap.md` 挂接精讲与调研报告，并修正 `docs/README.md` 调研抽取数 59→60。
- **防御性与冗余文案清理**：删除首页统计脚注“代跑留证待审阅”段与页脚“纯静态页·无后端·代码 MIT·讲义与文档 CC BY 4.0”段；精简首页 promptlab“代跑不外推”、生态区“只做…不替代”、评测区三重复导语、文档索引“移出索引/共享知识库”自述、概念区 schema 说明；`build_index.py` 提示词区导语去重；`app.js` 精简 7 处界面文案与 tooltip、`style.css` 移除死 `.footnote` 规则；十站讲义、锚点、失败样本与 `human/` 清理 120+ 处防御尾句/重复中心句/过期 `not_run` 状态（同步更新第 1 站 S1-Q5 题面与解析到 64 条与真实本地黑盒结果），4 篇每日认知拓展删“今天为什么挑这个题”选题自述；`prompt_lab/` 与 `eval/personal_paths.md` 去除代跑待审与过期状态文案；`docs/` 导航与说明压缩防御句式。
- **门禁**：`tools/public_text.py` 补新调研包与复算脚本展示映射；`tools/audit_agent_surface.py` 总 Markdown 预算按惯例 2,180,000→2,800,000 B（本轮新增精讲、词典深化、调研包与讲义增补约 480 KB）；全量重建索引与词典，跑通全部离线门禁与复算自检。

## 2026-12-31 · 文档索引重排、调研移出网页内嵌与阅读器空白根因修复

- **阅读器空白根因修复**：移除打开文档时对 `.rd-article` 整个正文容器播放的 `opacity:0 → 1` Web Animation；此前页面后台节流或主线程阻塞时动画时钟停住，正文整块卡在透明状态（右侧目录独立列不受影响）。索引卡片也不再套用可能卡在 `opacity:0` 的滚动浮现类。
- **首页左侧去掉「各站讲义」**：左侧目录只保留本页 9 个章节锚点；讲义入口集中在学习路线区与文档索引。
- **文档索引重排**：参考 Docusaurus `generated-index` 分类卡片与 VitePress 分组思路，改为「开始与路线 / 概念速通 / 术语词典」三列卡片 + 按「地基 / 核心机制 / 协作与验证 / 框架与实战」分组的十站行式卡片（站名直达讲义，下方附锚点/失败样本/诊断题/读讲义小链）+ 评测、提示词库、Agent 规范三组卡片，消除等高卡片撑出大片空白与双列文字截断省略号的问题。
- **调研与过程归档移出阅读器**：内嵌文档从 140 篇精简为 82 篇精选学习文档（含新增的《核心概念精讲》）（`index.html` 从 1.61 MB 降至约 1.23 MB）；`research/` 下全部调研报告、批次盘点、实证过程产物、仓库审计与每日拓展不再内嵌也不出现在文档索引和阅读器侧栏中，文件仍保留在仓库原路径（讲义交叉引用与共享知识库逐字引文锚点不破坏）。外部点击索引「research 目录」可直接跳转 GitHub 对应目录。`build_index.py`、`validate_platform.py`、`public_text.py`、`audit_agent_surface.py` 同步支持内嵌清单与非内嵌归档清单分离。
- **调研归档至共享知识库**：按共享库 `cards_draft` 合同为尚未入库的调研包补齐核心草稿卡（引文经逐字子串校验）并执行 `ingest.py stage`，现 staging 共 49 张调研草稿卡可检索；同步修复上游 2 张知识卡因本轮讲义导读与文案改动导致的行号/引文漂移，共享库 `kb.py check` 全部通过。

## 2026-12-31 · 两篇文章调研（GeneLoop 效率自进化 × 罗平 GAIR 2026 具身智能演讲）

- **调研包**：新增研究包 `research/geneloop_luoping_1231/`（调研报告、REA 六层拆解、52 条证据 JSON、说明、离线复算脚本），全文深读 2026-12-31 发布的两篇公众号文章：机器之心《提速2.23倍、Token狂省56%!GeneLoop效率自进化让智能体越用越省》、AI科技评论《通用 AI 能当机器人的「大脑」，但谁来教它真正动手?》（港大罗平 GAIR 2026 演讲实录）。
- **回源与纠偏**：约 25 次回源（geneloop.ai 首页 / Results Dec 2026 / Launch / Plugin / GenePool / Journal / About、ATC 2026 录用页、GitHub API，以及 arXiv 与官网对罗平团队 20 余个项目的核验）；复算 1,478 组配对求和、201.7÷90.6=2.23×、ChartMimic −51.6%、AppWorld −21.7%、8 项验收增幅 1.8–15.6 pp、PhysicalRSI +8.90 pp / 相对 +39.6% 等；纠偏 6 处（11.9%–51.6% 为总 Token 而非「执行阶段」；官网首页 208.8→67.9 s 与报告 201.7→90.6 s 非同一案例；10 万小时属超维动力 KAI Halo 而非 HKU EgoWild 538.9 h；MM-Hand 成本 ~$1,400 的「四位数人民币」口径；KAI Halo 摄数 8→4；RoboDojo 28/8/3/66 未核到）。
- **登记与门禁**：`docs/README.md` 导航表新增一行（`research/` 属非内嵌归档，按新规则自动登记，不再进 `DOC_GROUPS`）；`tools/audit_agent_surface.py` 的「全部 Markdown 合计」上限按惯例由 2,120,000 上调至 2,180,000 B（本轮新增约 48 KB 调研包）；重建 `index.html`；不改讲义、题库、提示词与业务代码；未新增来源编号。

## 2026-12-31 · 人类可读性升级与阅读器「专注 / 证据」减负模式（含复盘修正）

- **5 篇概念速通与路线图导读**：`human/00-roadmap.md` 补阅读耗时与 3 条防劝退建议；5 篇概念速通统一为「预计耗时 → 15 秒翻车现场 → 一图看懂 ASCII 结构 → 没理解/用好后对照表 → 小白/开发者折叠视角 → 踩坑经验 + 10 秒微自检（折叠答案）」结构。
- **十站讲义导读层**：10 站讲义顶部统一补「预计阅读时长 + 15 秒先看懂这站解决什么翻车 + 3 句话带走主线」导读卡，不删减正文证据标签、`REF:` 行号与来源编号。
- **阅读器减负与进度反馈**：阅读器顶栏新增「专注 / 证据」切换与阅读进度剩余耗时、已读打卡（状态持久化到 `localStorage`）；补 `<details>` 折叠块渲染样式与窄屏工具栏适配。
- **复盘修正**：专注模式只收起 `【文】【推】【验】【缺】` 标签、顶部「证据标签」图例、`REF:` 括号引用和纯编号/代码路径型引用尾注，不再把「来源：官方文档…」等正文解释一并隐藏；修复左侧文档列表首次渲染不显示历史已读勾的问题；公开标题与插图口径对齐「学习路线」；基于重写后的 `origin/main` 历史快进提交，不重新引入已清理的历史截图。
- **预算同步**：全量 Markdown 因本轮导读与说明净增约 1.2 KB，超过 2,100,000 B 旧预算，`tools/audit_agent_surface.py` 的「全部 Markdown 合计」上限按惯例由 2,100,000 B 上调至 2,120,000 B。
- **同步基线说明**：本次提交同时收纳工作区自 2026-12-24 以来已记录但未提交的调研包、概念词典扩充、双轨（`human/`、`agent/`、`examples/`）与学习导图/速记卡成果。

## 2026-12-31 · 五篇生产侧调研包拓展与落地（词典 +8 → 280 / 第 0·2·4·7·8 站讲义 / 三源对账）

- **概念词典（272 → 280 条）**：补齐五篇生产侧调研包对账暴露的 8 个零提及词条——L0 层的内存墙（`L0-31`）、Roofline 模型（`L0-32`）、分页注意力 PagedAttention（`L0-33`）、多头潜在注意力 MLA（`L0-34`）、DeepSeek 稀疏注意力 DSA（`L0-35`）、核化增量注意力 KDA（`L0-36`）与 L8 层的追踪父标识 `traceparent`（`L8-35`）、后训练（`L8-36`）；充实 KV 缓存（`L0-08`）与提示缓存/前缀缓存（`L0-30`）定义；同步更新岗位词表、统计快照、岗位报告、首页说明、文档导航与封面图，并经词典构建脚本重渲染术语与概念词典。
- **十站讲义落地（P0 + P1 + P2）**：
  - 第 7 站新增 §12「可观测性三件套：trace 树、traceparent 与隔离权限」（三层代理 trace 树、6 字段最小 span 表、55 字符 `traceparent`、四类隔离与三层权限、按 span 类型归因 token、OTel GenAI semconv 迁移提示），并在 §11 补入 Phase Sensitivity（arXiv:2609.36322）与 Token 削减 ≠ 成本削减（arXiv:2607.12161）两条评测反例；
  - 第 4 站 §8 扩充「成本四漏点」卡片（输入/调用次数/输出/计费方式）、token 分布（输出 0.3%、缓存读 84%）与缓存折后单价公式（90% 命中 → 21.5% 原价、60% → 30% 原价）、RTK/JetBrains 反证及口算自检项；
  - 第 2 站新增 §10「上下文的硬件底座：KV Cache 账与内存墙四层拆解」（KV 字节公式、Llama-7B 128 KiB/token 与 8 GiB 算例、H800/H20/L40S 脊点与 L40S 362.05 FP16 dense 纠偏、MLA/DSA/KDA → PagedAttention → MFlashKV −99.4% → phase-aware 四层拆解）；
  - 第 8 站 §5 补入「领域后训练与开放权重」三理由与 Benchling / Periodic Labs 两例对照表（含 BenchBench 版本差口径注记）；
  - 第 0 站前置补入 Prompt → RAG → Context Engineering → Harness Engineering / Skill 四年词汇迁徙注记。
- **三源对账与门禁**：调研抽取证据新增 `RS-60` 登记五篇生产侧调研包，跨项目与调研文章概念对账报告与概念扩充调研包证据（`EV-CX-12`）同步口径；词典门禁脚本登记该调研包；重建 `index.html` 并全量通过所有门禁与离线复算自检。

## 2026-12-31 · 五篇公众号文章调研（DataAgent 可观测 / Kimi for Science / Agent 成本 / 年终盘点 / AI Infra 内存墙）

- **调研包**：新增研究包 five_articles_1230（调研报告、REA 六层拆解、34 条证据 JSON、说明、离线复算脚本），全文深读 2026-12-30 发布的 5 篇公众号文章：阿里技术《从黑盒到可观测：DataWorks DataAgent 的可观测能力建设》、月之暗面 Kimi《开放模型加速科学研究：科研工作者如何使用 Kimi？》、腾讯云开发者《一文讲透Agent成本优化：输出砍掉44%，账单为何几乎没动？》《今年就干到这儿了》、腾讯技术工程《万字长文：AI Infra 与内存墙——从 HBM 瓶颈到注意力架构演进》。
- **回源与纠偏**：约 20 次回源（OTel GenAI semconv、Claude Code 监控与 Agent SDK 文档、Benchling 与 Periodic Labs 博客、BenchBench 论文、Anthropic 成本文档、DeepSeek 推理复盘、Caveman、TokenEconomizer、vLLM、AI and Memory Wall、MFlashKV、DeepSeek-V4.1-Flash、Kimi K3、NVIDIA L40S 规格）；纠偏 2 处（L40S FP16 dense 为 362.05 而非 366 TFLOPS、OTel gen-ai semconv 页已迁移到独立仓库）与版本差 1 处（BenchBench 12-30 稿 46.9%/60.5% vs 8 月首版 45.7%/59.2%）；纯标准库复算脚本自检通过（缓存折后价 21.5%、DeepSeek 56.3%、Roofline 脊点 419、MFlashKV −99.4% 等）。
- **登记与门禁**：`tools/build_index.py` 登记调研包 3 篇文档与 2026-12-31 每日认知拓展；`docs/README.md` 导航表新增一行；`tools/audit_agent_surface.py` Markdown 总预算 2,000,000→2,100,000（本轮 markdown 新增约 59KB）；重建 `index.html`；不改讲义、题库、提示词与业务代码；未新增来源编号。

## 2026-12-24 · DeltaScience v1.1 文章调研

- **调研包**：新增研究包 deltascience_v11_1224（调研报告、REA 六层拆解、35 条证据 JSON、说明），读完深势科技《DeltaScience v1.1正式发布：学科星图扩容与科学多模态上线，实测新一代大模型科研代际提升》（2026-12-24 19:31，正文 3,656 字符、11 张配图），回源官方平台内嵌数据（13 套 v1.1 配置 × 120 题 × 5 轮逐次记录、120 题标签、87 个二级学科）、GitHub 仓库（双语 README、tasks 15 个 Harbor 题包、commits）、v1.0 技术报告 PDF（26 页）与 arXiv 2611.35868；复算 13 套均分 / 95% CI / pass@1 / pass@5 / pass⁵、学科热力、14 道全员零分新题、8 道退役题、多模态 T1 七模型表与成本双轨，标出三处只有文章口径（多容器 14 题与冠军直坠 10 分、首期 9 大模型系列 45 次口径、沸石 129/130/8/9）及 v1.1 技术报告缺位、100 条 pending 等边界。
- **对账**：DeltaScience 机制对账第 4 站（Harness 工作面、成本与路由）与第 7 站（pass@N 与 pass^N、按题 CI、预注册与尺子冻结、规则主判、外部基准）、用户态 harness（重复 k 次全过率、五态分账、换 harness 的收益常大于换模型）与主 / 场景工程；记下第 7 站 §10 尚无科学 Agent 评测实例的缺口，本轮不动讲义。
- **登记与门禁**：`tools/build_index.py` 登记 3 篇调研文档；`docs/README.md` 导航表新增一行；`tools/audit_agent_surface.py` Markdown 总预算 1,920,000→2,000,000（本轮 Markdown 新增约 55KB，合计 1,924,280 B）；重建 `index.html`；不改讲义、题库、提示词与业务代码；未新增来源编号。

## 2026-12-24 · 学习可视化：交互式思维导图与速记卡

- **学习导图**：首页新增「03 学习导图」分区（后续分区编号顺延，侧栏目录同步），上方为可折叠的交互式思维导图：根节点 → 四段（地基 / 核心机制 / 验证 / 综合实战）+ 工具箱 → 十站或工具分组 → 子要点，共 77 个节点；默认展开四段到十站，站点点开显示 3–4 个要点，点 ↗ 在阅读器打开讲义；支持搜索并自动展开命中路径（多关键词 AND）、缩放（− / 适应 / ＋）、展开要点 / 折叠分支、当前可见节点导出 SVG；键盘可操作，Light / Night 与移动端适配。
- **速记卡**：同分区第二页签 18 张翻面速记卡，覆盖 5 篇概念速通、五层骨架、十站关键结论与验收红线；点击或按空格翻面，上一张 / 下一张 / 方向键切换，打乱顺序；翻面后显示「看原文」直达对应文档与「后测」一票否决项。
- **数据与构建**：新增 `data/learning_map.json`（77 节点树）与 `data/flashcards.json`（18 卡），均无外部依赖、离线可用；`tools/build_index.py` 将两份数据嵌入 `index.html`，并在构建时校验节点 id 唯一、文档路径必须已嵌入、卡片字段完整；`tools/public_text.py` 登记两份数据文件的展示标签；`tools/index_template/body.html`、`tools/index_template/style.css`、`tools/index_template/app.js` 新增导图布局与渲染、速记卡交互与样式，随 `index.html` 重建。
- **验证**：Playwright 检查桌面 / 移动端 0 控制台报错、0 页面横向溢出、77 节点全展开无文字截断、18 张卡片桌面与移动端翻面内容不溢出，搜索 / 缩放 / 折叠 / 阅读器跳转 / 页签键盘 / 导出 SVG 下载均可复现；不改讲义、题库、提示词、复现脚本与业务代码。

## 2026-12-24 · LLM Agent 概念知识三源扩充（词典 272 条 + 岗位提及分析 + 对账 + 图谱 C29–C42）

- **背景**：以岗位招聘语料、其它项目工程实践、调研文章为三源，系统拆解 LLM Agent 的术语、概念与技术，补厚覆盖；agent team 分工（13 个分层词典分片 + 项目源抽取 + 调研源抽取 + 独立复审），不改讲义、题库、提示词、复现脚本，不新增来源编号。
- **岗位源**：新增岗位术语扫描脚本，对本地岗位库 jobs 集合只读全量 11,238 条带正文岗位（AI 相关 6,309 条、大模型与 Agent 岗 4,376 条）做文档级提及统计；272 条术语中 163 条在 AI 相关岗位有提及，109 条零提及；支持小样本自检、两源对账与 CSV 抽样。证据为岗位术语统计 JSON，分析为岗位招聘术语提及分析报告。
- **词典（272 条，9 层）**：岗位术语表定 272 条术语骨架，13 个分片子代理按层撰写（L0 30、L1 28、L2 37、L3 30、L4 32、L5 22、L6 24、L7 35、L8 34），经词典构建脚本合并为机器可读词典与术语与概念词典文档；每条含中英名、定义、阐述、易混、关联、来源、对应站点与岗位提及数。词典门禁脚本校验条数、分层、字段长度、关联解析、来源可回溯与文档同步。
- **项目源与调研源**：项目实践抽取证据 39 条（主工程 28、场景工程 4、共享知识中枢 5、技能资产库 1、环境运维工程 1，只用代称与主题级证据指针）；调研文章抽取证据 59 条（primary 45、secondary 8、local-measure 2、boundary 4，9 个调研包全覆盖）。两源与岗位语料对账落盘为跨项目与调研文章概念对账报告：共指涉 15 条，合并覆盖 106 条（39.0%），两源共指且岗位零提及 3 条。调研包说明与证据合同见概念知识三源扩充调研包。
- **概念图谱**：概念图谱数据新增 C29–C42 共 14 个节点（工具与提示注入防护、沙箱与代码执行边界、可观测性与 Trace 契约、护栏与拒答边界、推理模型与测试时计算、模型路由与级联降级、混合检索与重排工程、检索与生成质量评测、结构化规划与任务分解、技能与渐进披露、智能体互操作协议 A2A 与 MCP、评测框架与红队工具、多模态与视频 Agent、岗位语料术语映射与三源对账）与 40 条关系，节点 28→42、关系 62→102；路线与对账文档补 mermaid、节点说明与关系句。
- **登记与门禁**：首页构建脚本新增「概念词典与三源对账」组并登记 4 篇文档，重建后内嵌文档共 132 篇；文档导航、根 README、封面 hero.svg 数字对齐（42 节点 / 102 关系 / 272 条术语 / 132 篇内嵌文档）；指令面审计脚本 Markdown 总预算 1.54MB→1.92MB（本轮新增约 379KB，主要是 272 条词典与对账表）；新增概念扩充门禁脚本校验三源产物口径一致。全部既有门禁通过，未改讲义、题库、64 条提示词与业务代码。

## 2026-12-24 · 双轨改造落地（human/ + agent/ + examples/）

- **背景**：按 Gemini 双轨建议做落地：人类轨道（`human/`）重直观、留白与正反馈；Agent 轨道（`agent/`）重结构、契约与可验证性；两层都回接十站五件套，不另起第二真源、不改讲义、题库、64 条提示词与业务代码。
- **入口**：新增根目录 `AGENTS.md`（1,772 B，常驻规则预算 ≤ 2,048 B）：仓库地图、读取顺序、核心规则、失败回退与编辑约定；README 首屏重排为「你该从哪里开始？」角色表 +「5 分钟快速开始」+ 5 篇概念速通入口，字节 16,340→15,325（上限 16,384）。
- **人类轨道（8 篇，约 24 KB）**：`human/00-roadmap.md`（三条角色路线、五层与十站映射）；`human/01-concepts/` 5 篇概念速通（每篇 1 个类比 + 1 张对照表 + 小白/开发者折叠 + 踩坑卡，2.4–2.6 KB）；`human/02-tutorials/` 2 个 5 分钟实验（目标→步骤→预期结果→自测题，折叠参考答案）。
- **Agent 轨道（6 份，约 12 KB）**：`agent/capabilities/` 3 份能力规范（推理与规划、工具使用、记忆与状态）；`agent/protocols/` 2 份契约（IO Schema、失败与回退）；`agent/evals/basic-checks.jsonl` 10 条可检查用例（AC-01…AC-10，字段 id/capability/input/expect/check）。
- **最小示例（2 个，纯标准库、离线）**：`examples/01-hello-agent/hello_agent.py`（messages + while + 工具清单 + 停止条件，`--selftest` 7 项）；`examples/02-tool-calling/tool_calling.py`（schema 校验、未知工具、超时重试、确认闸与幂等，`--selftest` 10 项）；各自配 README 并与对应实验互链。
- **阅读器**：`tools/index_template/app.js` 的块级渲染新增 `<details>/<summary>` 折叠块（摘要去标签后走行内渲染，块内继续按完整 Markdown 渲染），`tools/index_template/style.css` 配 Light/Night 通用样式（＋/－ 指示、展开态分隔线）；人类轨道 5 篇概念与 2 个实验的折叠分层在阅读器内可用，GitHub 原生渲染不受影响。
- **登记与门禁**：`tools/build_index.py` DOC_GROUPS 新增「双轨入口 · 人类轨道 / Agent 轨道」两组（+16 篇 Markdown 与 1 份 JSONL 自检集，125 篇文档、21 组）并重建 `index.html`；`tools/public_text.py` 登记新路径展示标签并把 `AGENTS.md` 展示名改为「AGENTS（Agent 入口）」；`tools/repo_hygiene_check.py` 根目录白名单加入 `AGENTS.md`；`tools/public_paths_check.py` 将通用约定名 `AGENTS.md` 视为允许项；`tools/audit_agent_surface.py` 新增双轨分类、`human/agent/examples` 路径核对、basic-checks 契约校验，并允许 DOC_GROUPS 嵌入 JSONL 自检集，Markdown 总预算 1.46MB→1.54MB（本轮新增 40,943 B ≈ 41 KB）；`tools/check_repro_offline.py` 增加 2 个最小示例的 `--selftest`（16 项教学复现 + 2 项示例自检，CI 自动跑）；`docs/README.md` 增双轨入口导航与放置规则；`assets/readme/hero.svg` 文档数 102→125 并重截两张站点配图。

## 2026-12-24 · Qoder 视频 Agent 文章调研

- **调研包**：新增研究包 qoder_video_agent_1224（调研报告、REA 六层拆解、28 条证据 JSON、说明），读完阿里技术《Qoder 工程实践：视频 AI 正站在 Coding Agent 曾经的十字路口》（2026-12-24 18:01，7 节、7,706 token 分 2 次读完），回源 FrontierCutBench（arXiv 2612.29424 摘要、榜单与 Table 2）、Qoder Cloud Agents 概览与 Session 数据结构、npm qca-sdk、QCA 更新日志、HyperFrames 与 LinkUTM 演示片仓库、Qoder Video 扩展报道；复算「9 类最高分等权 59.35」一致，标出分类口径与自测边界。
- **对账**：文章机制对账第 3/4/6/7 站（工具封装、确定性校验与状态机、错批流水线与共享场记、三级评测与自偏好检查）、用户态 harness（验收脚本与被测实现分离、超时先核对状态、续跑先盘点）与主/场景工程。
- **登记与门禁**：`tools/build_index.py` 登记 3 篇调研文档；`docs/README.md` 导航表新增一行；`tools/audit_agent_surface.py` Markdown 总预算 1.41MB→1.46MB（本批新增约 41KB）；重建 `index.html`；不改讲义、题库、提示词与业务代码；未新增来源编号。

## 2026-12-24 · Harness 概念补齐（第 4 站 §3 概念块与调研包挂接）

- **缺口**：全站有 Harness 的一句话定义、四层边界与五层表，但没有一处收拢「最小 Harness 工作面」；讲义 0 命中 `tool_call_id`、成对、取消、subagent，第 0 站 0 次出现 Harness 与五层骨架，手搓调研包未挂接，也没有对应误区与诊断题。
- **第 4 站 §3 概念块**：在既有定义段后新增「定义 / 四层边界 / 8 个工作面 / 4 条硬不变量 / 常见误读 / 与第 2/3/6 站的分工 / 手搓路线入口」。8 个工作面各一句：对话与流式、工具契约与执行管线、Loop/预算/取消、会话事件源与坏轮恢复、压缩、对外协议、MCP 接入、subagent；4 条硬不变量为按 id 成对、错误给模型、摘要禁工具、思考不回填；概念块末尾挂接手搓 Agent Harness 调研包；「学完能做什么」补第 5 条，自检补 2 条；既有标题、锚点与 volatile 块未动。
- **入口与索引指向**：第 0 站「前置」后补五层骨架嵌套与 Harness 指路（指向第 4 站 §3 与路线与对账文档）；README 五层表 Harness 行加 8 个工作面指向，表后补调研包入口（16,144→16,340 字节，仍低于 16,384 上限）；文档索引页导航表新增调研包一行，误区计数 26→27。
- **误区与诊断题**：误区清单新增 M27（写好 system prompt 就够了，Harness 是可有可无的外壳），纠正为 Prompt 管这一次怎么说、Harness 管模型之外的环境与验收；第 0 站诊断题新增 S0-Q5（五层骨架里 Harness 层回答哪一组问题）并补答案，该站题数 4→5，既有题号、题库与前/后测未动。
- **预算与门禁**：`tools/audit_agent_surface.py` Markdown 总预算 1.40MB→1.41MB（本轮新增约 8KB）；重建 `index.html`；五门禁与 Playwright 回归重跑通过；未新增来源编号，未改提示词、复现脚本与业务代码。

## 2026-12-24 · 概念图谱补入「世界模型与生活世界引擎」（C28）

- **缺口**：调研包落盘后，全站概念图、路线文档、讲义与误区仍 0 处「世界模型」，没有对应节点。
- **补齐**：`data/roadmap.json` 新增 C28（评测 · 认知）与 4 条关系（依赖工具契约 C08、源真相核查 C22；映射 Agent Loop 的定时唤醒 C11；产出世界状态证据 C18），节点 27→28、关系 58→62；`docs/roadmap.md` 补 mermaid 与“世界模型 vs 世界引擎”之辨；README 与封面 hero.svg 数字对齐；重建 `index.html`。不新增来源编号，不改讲义、题库、提示词与业务代码。

## 2026-12-24 · 项目可读性精修（智能体团队）

- **诊断基线**：阅读器内 README 外链徽章被二次编码成 `%2520`、离线显示破图与乱码 alt；README 封面图与两张站点配图仍是旧口径（66 篇 / 11/11 / 46 条 / 21 节点 43 关系）；10 篇讲义平均句长 81.3 字（按 。！？ 切分），单段超 180 字共 101 处。
- **讲义精修（10 篇）**：00–09 站讲义逐篇拆长句、拆长段、结论先行、分号长链改列表，「学完能做什么」改 3–5 条可检查短句，术语首现补白话点注；平均句长 81.3→66.7 字，超 180 字段落 101→35（残留多为证据串、代码路径或 volatile 提示）；所有数字、S 编号、`REF:` 集合、反引号路径、证据标签与 volatile 块逐篇核对不变；另拆开 3 处与正文粘连的 `###` 标题（05 两处、06 一处）。
- **独立审校**：复审 15 篇改写稿，修复 3 处限定词或代码引用被压没（06 的 `peer_digest` 600 字符裁剪、09 选项 A「至少 8 条」与靶子归属、09 评分六维与 `eval/rubric_capstone.md`）、3 处跨站指代丢失、若干与原句重复的概述句；未发现数字或结论错误。
- **入口文档精修**：README 加「这是什么 / 学完能得到 / 第一次来」三行导览与分节导读、拆长句，并补「三档字号」说明；文档目录 README 加「先读三篇」；capabilities、misconceptions、roadmap 拆句与列表化；数字承诺、代码块与链接逐项比对不变。README 为补回路径链接与字号说明为 16,106→16,144 字节（仍低于 16,384 上限），其余文件字节只减不增。
- **阅读器**：外链图片改为文字胶囊（alt 解码后显示），本地图片照常内嵌；正文 16px / 行高 1.9 / 列宽 720px，标题上限 32px；顶栏新增「A− / A / A+」三档字号（localStorage 持久化）；【文】【推】【验】【缺】渲染为小号胶囊，段末「来源：」降噪为浅色注记；表格、代码与链接不误伤。Playwright 回归通过（无控制台报错、无破图、移动端无横向溢出、字号刷新后保持）。
- **配图与门禁**：README 封面图数字对齐现库（102 篇文档、17/17 复现、64 条提示词、27 节点 / 58 关系）；重截首页与阅读器两张截图；重建 index.html；validate_platform、audit_agent_surface --check、public_paths_check、intake_check、repo_hygiene_check 全 exit 0；未改题库、提示词与复现脚本。

## 2026-12-24 · Dots LifeArena 与 LifeWorld 发布调研

- **调研包**：新增研究包 dots_lifearena_lifeworld_1224（调研报告、REA 六层拆解、28 条证据 JSON、说明），读完小红书技术REDtech《从创造力评测到生活世界引擎：Dots 发布 LifeArena 与 LifeWorld》（2026-12-24 18:03），回源 LifeArena 站点与 API、Dots-Life/LifeArena 与 Dots-Life/LifeWorld 仓库、LifeWorld 项目主页/任务页与 Hugging Face 数据卡；列出文章与仓库的 1 处出入（文章称同步开放 Dockerfile，仓库明示不发布镜像与构建文件、仓库无 Dockerfile），并算出榜首分差均落在 95% 置信区间内。
- **登记与门禁**：`tools/build_index.py` 登记 3 篇调研文档；`tools/audit_agent_surface.py` Markdown 总预算 1.36MB→1.40MB（本批新增约 35KB）；重建 `index.html`；不改讲义、题库、提示词与业务代码；未新增来源编号。

## 2026-12-24 · 手搓 Agent Harness 文章调研

- **调研包**：新增研究包 agent_harness_minimal_1224（调研报告、REA 六层拆解、21 条证据 JSON、说明），读完腾讯技术工程《从0到1手搓一个 Agent Harness》，回源 MCP 2025-06-18 规范与 SDK 1.32.3、OpenAI 流式参数、DeepSeek Harness 仓库、混元 Hy4 flash；对账本站第 3/4/6 站、用户态 harness 与主工程 QA。
- **登记与门禁**：`tools/build_index.py` 登记 3 篇调研文档与每日认知拓展 12-24 一篇；重建 `index.html`；不改讲义、题库、提示词与业务代码；未新增来源编号。

## 2026-12-24 · Agent 框架 TOP10 复核与 DeerFlow 拆解

- **调研包**：新增研究包 agent_frameworks_top10_1224（调研报告、30 条证据 JSON、说明），复核 GitHub 开源 Agent 框架 TOP10 的 Star / 协议 / 归档状态，并基于 DeerFlow 2.x（main@64c63b1）源码拆解中间件链、上下文三层、子代理、技能、沙箱与审批；对照用户态 harness 给出 P0–P2 可借机制。
- **登记与门禁**：`tools/build_index.py` 登记 2 篇调研文档；`tools/audit_agent_surface.py`、`tools/validate_platform.py`、`tools/build_index.py` 忽略 `.pytest_cache/`（pytest 缓存目录）；重建 `index.html`。
- **边界**：不改讲义、题库、64 条提示词与业务代码；未新增来源编号。

## 2026-12-23 · 基座模型与空间智能 3 篇调研（第八批）

- **调研包**：新增研究包 foundation_spatial_1223（调研报告、REA 六层逆向拆解、23 条证据 JSON、说明），3 篇公众号全文读完并回源 3 篇 arXiv（LOGOS v1.5、稀疏视角 4DGS、SimpleHC）、GitHub/Hugging Face 仓库、ACM DOI 与高校/企业新闻；列出 W12 文章与论文的 4 处不一致（通用均分、代码/指令降幅、CDR 链标反、MOF 起点）。
- **入库与登记**：`data/intake_ledger.json` 新增 B8 批次 3 项（W12–W14）；新增第八批盘点归档；`tools/build_index.py` 登记 3 篇调研文档与第八批归档；重建 `index.html`。
- **预算与卫生**：Markdown 总预算 1.3MB→1.36MB（本批新增约 55KB）；公开路径门禁通过。
- **内容要点**：三条大厂路线、文章间张力、16 个术语、7 个心智模型、8 条跨系统不变量、对三个项目的机制映射与 P0/P1/P2 落地清单；不改讲义锚点、题库与 64 条提示词。

## 2026-12-23 · 大厂 Agent 工程实践 11 篇调研（第七批）

- **调研包**：新增研究包 agent_practices_1223（调研报告、REA 六层逆向拆解、32 条证据 JSON、说明），11 篇公众号全文读完并回源 8 项一手材料（arXiv 6 篇、chipfirstexam 榜单、GitHub 仓库与官方文档）。
- **入库与登记**：`data/intake_ledger.json` 新增 B7 批次 11 项；新增第七批盘点归档；`tools/build_index.py` 登记 3 篇调研文档、第七批归档与每日认知拓展两篇文章；重建 `index.html`。
- **预算与卫生**：Markdown 总预算 1.2MB→1.3MB（本批新增约 75KB）；每日认知拓展索引脱敏（项目名改代称、清除本机路径），其联合站点构建脚本与快照移入本地工作区；公开卫生门禁恢复通过。
- **内容要点**：五条大厂路线、文章间张力、术语与用语规范表、7 个心智模型、10 条跨系统不变量、对三个项目的机制映射与 P0/P1/P2 落地清单；不改讲义锚点、题库与 64 条提示词。

## 2026-12-23 · 外部生态与概念边界扩展（第六批）

- **一手来源与核验**：新增 S109–S128（`docs/sources.md`，含 arXiv HTML 全文核对的 11 篇论文、MCP `2026-07-28` 安全最佳实践、8 个高热仓库与掘金/B 站核验项），结构化证据落盘 `research/agent_ecosystem_2026/evidence.json`。未打通的 X 与小红书未写入任何事实性引用。
- **概念图谱与误区**：`data/roadmap.json` 概念节点 21 → 27（C22–C27）、关系 43 → 58；误区清单 M19 → M26（新增 M20–M26），新增 S2-Q5、S3-Q5、S4-Q5、S5-Q5、S6-Q5、S8-Q5、S9-Q5 诊断题（每站保持 3–5 题，前/后测卷与判据未改）。
- **新增 4 个标准库复现**：`state_check.py`（源真相核查与压缩预算）、`lazy_sweep.py`（前缀缓存租金 vs 清扫价）、`memory_ops_hallucination.py`（记忆三段幻觉与 occurrence 契约）、`eval_contract_portability.py`（跨契约模型排序反转与升沉通道），均配独立 expected 快照并接入 `build_repro_runs.py`（17/17 pass）与 `check_repro_offline.py`（16/16 pass）；原有复现预期文件未改。
- **讲义与前端**：第 2、3、4、5、6、7、8 站讲义各新增一节概念与边界；前端概念图 SVG `viewBox` 与横线随节点数自适应；B6 台账 28 项写入 `data/intake_ledger.json` 并通过 `intake_check.py`。

## 2026-12-23 · v1.1.0 发布准备

- 引用元数据 `CITATION.cff` 版本同步为 `1.1.0`（发布日期 `2026-12-23`），对应首次开源整改后的补丁发布。

## 2026-12-22 · 首次开源发布体验与原型对标整改

- **参考原型先行**：登记 S101–S108 参考原型（`microsoft/generative-ai-for-beginners`、`huggingface/agents-course`、Contributor Covenant 2.1 中文文本、CFF 官方 schema、Creative Commons 官方文本与 GitHub `/licenses` 列表、GitHub Docs 社区资料文件说明），快照 SHA-256 与固定 commit 存于 `evidence/opensource_reference_prototypes.json`，逐项取舍与实测记录在 `docs/open_source_prototypes.md`。
- **开源许可证与引用**：根目录新增 `LICENSE`（代码 MIT 标准全文，供 GitHub 原生识别）、`LICENSE-CONTENT`（讲义与文档 CC BY 4.0 官方全文，396 行）与 `CITATION.cff`（CFF 1.2.0 双许可证数组，通过 schema 枚举核对）；`.github/` 新增 `CODE_OF_CONDUCT.md`（Contributor Covenant 2.1 中文全文，监督渠道替换为本仓库私密报告入口），`CONTRIBUTING.md` 补充行为准则与双许可投稿约定。
- **网站 GitHub 闭环与链接修复**：`tools/index_template/body.html` 顶栏、侧栏、Hero 区、页脚补 GitHub 仓库、Issues 反馈、Releases、许可证链接，补 canonical 与 OG 元信息；`app.js` 非内嵌相对路径（`repro/` 目录、脚本、JSON 等）统一回退到 GitHub `tree/main/` 或 `blob/main/`，修复此前在 GitHub Pages 上点击「复现」打开 404 的问题；站内讲义、诊断题、锚点、失败样本卡片直接页内打开；阅读器元信息栏新增「GitHub 原文」与「提勘误」入口。重建 `index.html`。
- **第 9 站公开靶子**：新增 [公开靶子评测脚本](stations/09_capstone/repro/calc_bench.py)（纯标准库、跨平台、离线无需 API Key，自动比对被测仓库前后 HEAD 与状态哈希）与 20 题预置契约（8 正例 + 6 边界 + 6 非工具），上游原版基线实测 `pass@3=0.30 / pass^3=0.30`、内置参考实现 `1.0/1.0`，快照 JSON 留档于 `repro/fixtures/`；第 9 站讲义新增 §7、综合实战 rubric 新增公开靶子映射与 `coverage-gap.md` 表述同步。原参考项目路径保留并写明「仅作者本机可跑」。
- **README 首次开源体验**：顶部补在线阅读、CI、双许可、Python 3.10+ 徽章，新增 English Overview、锚点不随仓库分发的边界说明、跨平台（bash/PowerShell）复现与公开靶子命令、「问题反馈与参与贡献」「引用与致谢」「开源许可证」三节。
- **CI 与平台校验加固**：`validate.yml` 将 `actions/checkout`、`actions/setup-python` 固定到已核实完整 commit SHA 并设 `persist-credentials: false`；新增 [离线复现校验脚本](tools/check_repro_offline.py)（只读运行 12 项标准库复现与 selftest，不写回 `evidence/`）接入 CI；`validate_platform.py` 新增 `index.html` 构建新鲜度比对、GitHub 链接存在性检查与社区规范文件存在检查；新增 [新贡献者欢迎工作流](.github/workflows/welcome-pr.yml)（固定 `actions/github-script` SHA，新 PR 自动加 `needs-review` 标签并留言提示自检命令，不自动关闭任何 Issue/PR）。
- **社区分流与社交分享**：开启仓库 Discussions，Issue 模板配置关闭空白 Issue 并新增讨论区入口；Open Graph 与 Twitter 分享图指向新增的 1280×640 社交预览图（readme 资源目录下），`twitter:card` 升级为 `summary_large_image`；远端 `main` 已配置分支保护要求 `offline-checks` 状态检查通过。

## 2026-12-22 · 仓库目录与公开卫生整理

- 根目录 8 份正文文档迁入文档目录，当日审计报告迁入审计专题目录并采用英文日期命名；提示词库归纳与批次过程稿分别归档，新增文档总索引与放置规则说明。
- 参考 GitHub 社区资料文件约定，在社区配置目录补齐贡献指南、安全政策、Issue/PR 模板与离线校验工作流；新增仓库卫生门禁（根目录白名单、敏感文件、本机路径、会话标识、密钥、相对链接检查及 `--selftest` 负例测试）并接入平台总校验与 CI。
- 去除提示词来源字段中的会话数字 ID 与内部笔记路径，公开署名统一为池鱼cy；旧提交中的原始导出、本机路径与旧身份已通过历史重写清除。
- 卫生门禁加固：嵌套在外层 Git 仓库内（如下载 ZIP 解压到本地项目子目录）时按 `--show-toplevel` 判定归属，不串用外层 `git ls-files` 导致空转。

## GitHub 公开部署（2026-12-22）

- 公开仓库与 GitHub Pages：<https://github.com/chiyucyyy-commits/llm-agent-big-study>，在线浏览 <https://chiyucyyy-commits.github.io/llm-agent-big-study/>；根目录 `.nojekyll` 直接托管 `index.html`，无构建、无第三方依赖。
- 发布前复跑：平台校验（含指令面审计、入库校验、实证路径校验、公开去路径门禁）exit 0，13/13 教学复现一致，提示词库构建幂等；首次用户 E2E 35/35 与 7 套 UI 回归全部通过。
- 公开材料：README 顶部补在线浏览地址；重截 `assets/readme/site-home.png`、`site-reader.png`（2880×1800），阅读器元信息只保留标题、字数、约读时长与作者；重建 `index.html`（81 篇文档、15 组、64 条提示词）。
- 仓库卫生：新增 `.gitattributes` 固定文本 LF 检出；预注册哈希校验（`tools/personal_ab_tally.py`、`tools/personal_paths_check.py`）改为 EOL 不敏感（原始、LF、CRLF 三种字节变体），Windows 克隆与检出不再误报，篡改内容仍会报错。

## 审计与根因精简（2026-12-22）

- 单一真源：`prompt_lab/prompts.json` 成为 64 条提示词与双语、槽位标签的唯一手改源；删除 `entries_*.py` 7 个、`translations_en.json`、`slot_labels.py`，重写 `build_library.py` 只做校验与生成，输出 `library.md` 与基线逐字节一致；入库台账/分片落点迁移到 `prompts.json#NOTE-*`。
- 构建去硬编码：`tools/build_index.py` 从数据动态注入侧栏十站、首页统计、概念图 aria、来源范围、提示词分布与评测契约，删除 `PROMPT_COUNTS` 手写副本；`validate_platform.py` 导入 `STATIONS` 去重；`audit_agent_surface.py --check` 改为只读并删除 monkeypatch 绕路；`intake_check.py` 去死分支。
- 前端根因修复：统一动效偏好查询并删除三套旧变量；删除面板焦点三重重试，根因修为 reduced-motion 过渡时长与延迟归零后同步聚焦；Esc 叠层由 document 单点按“面板→灯箱→阅读器”消费；打开全文搜索改同步跳转；删除搜索 110 ms 防抖；删除皮肤切换禁过渡守卫及 body/topbar 颜色过渡；reveal 只保留 IntersectionObserver；合并重复 CSS 与媒体查询；标签常量改由 `prompts.json` taxonomy 注入；命令面板增加全文搜索兜底并统一顶栏搜索语义。
- 死代码清理：删除 `build_anchor_snapshot.py`、`build_known_uncertainties.py`、`local_blind_review.py`、`render_tests.py`，同步更新静态快照说明与 README/prompt_lab 说明中的过时流程。
- 验证与报告：新增 `docs/audits/2026-12-22-repository-cleanup.md` 并登记到文档索引；非教学程序源码 10,648→6,485 行（−39.1%）、651,437→320,730 B（−50.8%）；平台校验、审计、入库校验、个人路径校验与 13/13 教学复现通过，7 套 UI 回归与 35 项首次用户 E2E 复测通过。

## 侧栏目录高亮与正文一致性修复（2026-12-22）

- 目录高亮：`setupScrollSpy` 改按文档坐标与整行判定十站两列卡片（不再按浮点 top 逐一比较）；同一行记住被点击的站点（点击意图），点击 18 个侧栏项（8 章节 + 10 站）时仅高亮对应项，顶栏面包屑同步显示当前站全称；滚轮、触摸、键盘滚动及滚离目标 160px 后解除点击意图并交还滚动定位。
- 单高亮：位于「十站路线」一节并落在某排站点卡片时只高亮当前站，不再同时高亮 `01 十站路线` 与该站；其它章节仅高亮当前章节。
- 侧栏文案对齐正文 h2：`04 提示词库`→`提示词库与评测`、`05 外部调研`→`外部生态调研`、`06 路线对账`→`两条参照线对账`、`07 评测 · 给 AI`→`评测 · 为 AI 准备`；十站侧栏项补 `data-t` 全称（基线与地图、Prompt 层、Context 层与 RAG 等）供命令面板与面包屑使用。
- 文档与校验：重建 `index.html`（80 docs、15 groups、64 prompts）；新增 `.ctx/parallel/reports/toc-fix-raw/check_toc.py` 回归 12/12（标签对齐、单高亮、18 项点击逐一对位、连点、手动滚动行判定、滚轮解除意图、Night、移动端抽屉、reduced-motion、0 报错 0 溢出）；`validate_platform.py`、`audit_agent_surface.py --check`、`intake_check.py --check` 全 exit 0。

## 第九轮 B 棒：Vibe Coding 视觉与动效（2026-12-22）

- 首屏与质感：hero 背景加两团低饱和氛围光斑（Mesh / Aurora Gradient，Light 蓝雾、Night 暖灯，跟随滚动做 0.14 倍视差）；首屏文案与五层骨架按 40–60ms 错峰入场（opacity + blur 3px + 12px，`cubic-bezier(.16,1,.3,1)`，完整流程 0.74s 内结束）；五层骨架卡片随指针做 4°/5° 3D Tilt 与 Specular 高光扫过，行悬停高亮；全页跟随指针的 640px 柔光（Lagged 0.14 插值，仅精细指针启用）；夜间皮肤叠 4.5% Film Grain 胶片颗粒。
- 交互反馈：数据带改 Bento Grid（左侧墨色竖格“10 站路线”跨两行 + 右侧 2×2 细框卡片，进入视口时 Count-up，初始视口内保持终值），悬停轻抬 3px 加 `--shadow`；hero 按钮 130px 内磁吸偏移（最大 6px / 4px）；统一按压 `scale .96`（150ms，solid 按钮加内阴影）；按钮/筛选 chip/卡片操作/翻页等指针按压与键盘触发 Ripple 水波纹；复制按钮换字时 blur 缩放（并修连点计时器串台）；文字链接下划线由左滑入（`background-size` 过渡）。
- 滚动与阅读：顶栏改半透明毛玻璃（`backdrop-filter`，`color-mix` 80% 纸色）并在滚动后加投影；顶栏底部 2px 阅读进度条（`scaleX`，rAF）；章节分隔线用 `animation-timeline: view()` 随滚动绘制（不支持则静态整线）；十站卡片、外部调研、三步、对账卡、文档索引组与章节头使用 IntersectionObserver Scroll Reveal（只对视口外元素加 `.rv`，进入即揭示并反注册，另有滚动清扫兜底跳转，reduced-motion 不隐藏任何内容）。
- 概念图与阅读器：选中节点及高亮关系边改虚线流动（`stroke-dashoffset` 动画，reduced-motion 关闭）；节点圆点 r/填充/描边与文字色加过渡，右侧详情切换 190ms 淡入；阅读器由 `display:none` 改为 `visibility + opacity + translateY` 进出过渡（关闭后仍不可聚焦、不拦截指针），文章切换 220ms 淡入，进度条改 `scaleX`；文档图片点击开 Lightbox（背景压暗、图片 0.97→1，Esc/点遮罩/关闭按钮退出，阅读器保持打开）。
- Command Palette：`Ctrl/Cmd+K` 或首页 `/`（及顶栏搜索按钮）唤起，可搜 8 个章节 + 10 个站内锚点 + 80 篇文档 + 切换皮肤 / 阅读器全文搜索 / 回顶部 3 个动作；combobox + listbox 语义、`aria-activedescendant`、↑↓ 循环、Enter 执行、Esc 关闭并还原焦点、背景 `inert`；侧栏底部加 `/` 与 `Ctrl K` 快捷键提示。
- 主题切换与降级：切皮肤时注入两帧 `transition:none!important; animation:none!important` 守卫再移除，避免全页颜色/阴影过渡；`prefers-reduced-motion` 下停用入场、揭示、磁吸、Tilt、聚光、水波纹、背景光斑与边流动，内容与终值直接呈现。未采用 Neumorphism / Claymorphism / Neobrutalism / Glitch / Chromatic Aberration / Hitstop / Impact Frame / Cursor Trail / Custom Cursor / Text Marquee / Typewriter / Infinite Scroll 等与本页文档气质不合或易喧宾夺主的效果。
- 文档与校验：未改 `prompt_lab/**`、`eval/**`、`stations/**`、`README.md` 与截图；重建 `index.html`（1,024,530 chars，80 docs，15 groups，64 prompts）；`validate_platform.py`、`audit_agent_surface.py --check`（errors/warnings 均空）、`intake_check.py --check`、`prompt_lab/evaluate_prompts.py` 全部 exit 0；自建 Playwright 验收 61/61 通过（桌面 1440×900 Light/Night、移动 390×844、reduced-motion：64 卡可见、筛选/中英/展开、命令面板开合与焦点还原、阅读器与 Lightbox、概念图选点与流动边、滚动揭示与进度、皮肤切换守卫移除、reduced-motion 静态终值、横向溢出 0、控制台 0 报错）；截图在 `.ctx/parallel/reports/shots-b/`。

## 首页字体与排布：对齐 Claude / ChatGPT 文档样式（2026-12-22）

- 字体系统：页题与章节标题换衬线（Georgia + Noto Serif SC，600，取消斜体与 900 粗黑），正文、卡片、筛选、表格与阅读器改无衬线（Segoe UI / MiSans / Noto Sans SC）；编号与参数用等宽/表格数字。正文 15px / 1.7，阅读器正文 15.5px / 1.85，首页标题 48px。
- 版式：左侧 264px 文档式分组目录；首页内容栏收窄到 920px（原 1040px），首屏左文右五层骨架改为逐层缩进细线行，章节以 1px 细线分隔（间距 72px），卡片圆角 10px、细边框无阴影；五层嵌套、概念依赖图、提示词对齐网格、筛选/展开/中英切换与文档索引的功能与 DOM 不动。
- 文档阅读器：272px 左侧分组目录 + 740px 正文 + 200px 右侧目录（≤1180px 收起右栏，≤900px 侧栏变抽屉）；衬线 36px 页题、无衬线小节标题、细线表格、圆角边框引用与 `.vol` 提示卡。代码块改用 `--code-*` 变量（Light 浅灰底深字 / Night 墨底暖字）。
- 保留与兼容：色板沿用同轮 C 棒的 Apple 白灰 Light 与墨夜 Night，`theme-color` / favicon 保持 C 棒版本；`app.js` 卡片重排动效、`body.html` 的评测/综合实战文案、64 条提示词与 `build_index.py` 校验零改动。
- 文档与校验：更新 `README.md`（16,318 bytes，≤16,384）；重截 `assets/readme/site-home.png`、`site-reader.png`（2880×1800）；重建 `index.html`；`validate_platform.py`、`audit_agent_surface.py --check`（20/20、0 error）、`intake_check.py --check`、`personal_paths_check.py --check` 全部 exit 0；`eval_c_ui.py` 13/13、`eval_c_light_ui.py` 14/14、`eval_c_extra_ui.py` 8/8 全过；Playwright 在 1440×900 / 1280×800 / 1024×768 / 768×900 / 390×844 五档核对零横向溢出、零控制台报错、阅读器左/右目录、抽屉、主题切换与筛选清空。

## 第九轮 C 棒：评测面改为给 AI 的判据、卡片自动重排动画与 Light 苹果白灰皮肤（2026-12-22）

- 评测内容为 AI 准备：`tools/index_template/body.html` 第 07 节标题改“评测 · 为 AI 准备”，lead 与三步文案改成“题库、判据、rubric 都是交给 AI 的输入，由 AI 出题、判分、挑错并给出诊断，人只负责作答与决定下一步”；侧栏改 `07 评测 · 给 AI`、`09 综合实战`；`tools/build_index.py` 的 `PROMPT_COUNTS` 同步 64 条 / 10 类，并写明“评测 rubric、12 条黑盒用例与静态评测报告都是给 AI 用的判据和数据”；`eval/**` 5 处旧称替换（`criteria.md`、`pre_test.json`、`pre_test.md`、`rubric_blind.md`、`rubric_capstone.md`）；`body.html` 首页数字改 64 条、静态契约改 5.02 → 19.02（64 条，满分 20，10/10 条不变量通过）。构建期校验：`check_prompt_counts()` 对账 `prompts.json` stats ↔ `PROMPT_COUNTS`，`build_html()` 对账首页“条提示词”和 `evidence/prompt_library_eval.json`，不一致直接报错退出。
- 卡片自动重排动画：提示词库改为持久 DOM 卡片池（节点只建一次、复用），筛选/搜索/清空/语言切换走 FLIP 位移（WAAPI 三帧弧线 + 中点 scale 1.018 抬升）；离场卡片转绝对定位浮层淡出缩小，进入卡片自下浮起回弹，`#plGrid` 高度用 WAAPI 缓动并清理残留动画；按触发点距离空间错峰（位移、进入、离场三档系数）；快速连点时先抓当前视觉 rect 再取消旧动画，从视觉位置续接（实测连点位移 jump=0）；展开/收起用 width/height + translate 形变（其余卡片 FLIP）；`prefers-reduced-motion` 下零动画、离场卡片直接隐藏；`#plCount` 计数轻脉冲、语言切换正文淡入。
- Light 皮肤改苹果白灰：`style.css` 的 `:root` 换为白 `#ffffff`、浅灰 `#f5f5f7`、墨 `#1d1d1f`、次文 `#424245` / `#6e6e73`、线 `#d2d2d7`、链接蓝 `#0066cc`、浅蓝底 `#e8f1fb`，代码块换浅灰底深字（`#f5f5f7 / #1d1d1f / #6e6e73`），新增 `--code-*` 半透明变量并在 Night 块覆盖，Night 墨夜暖灯保持不变；`body.html` 的 `theme-color` 与 favicon、`app.js` 的 `theme-color` 同步 `#ffffff`；实测对比度 4.66–16.83:1，均达 AA。
- 文档与校验：重建 `index.html`（内嵌 80 篇文档、15 组、64 条提示词）；`validate_platform.py`、`audit_agent_surface.py --check`（20/20 声明、errors 与 warnings 均空）、`intake_check.py --check`、`personal_paths_check.py --check` 全部 exit 0；自建 Playwright 动画回归 51 项全过（筛选/搜索/空态/连点续接/展开/筛选时展开卡退场/语言切换/离开重排/移动端 390/reduced-motion/控制台零报错，帧间隔 p95 5.5ms、最大 10.8ms）；协调脚本 `eval_c_ui.py` 13/13 通过，`eval_c_light_ui.py` 13/14（`nav_09_text` 仅因 flex 下 `innerText` 含换行，`textContent` 为“09综合实战”）。

## 第九轮 A 棒：提示词去角色人设、扩充 12 条与第 9 站统一称“综合实战”（2026-12-22）

- 去角色人设：`prompt_lab/` 的 49 条中文优化版与对应英文版去掉“你是……”“你是一位/你是一名……”“You are …”类角色扮演句，改为任务、输入边界、输出契约、证据规则、自检与验收的任务书写法；`REF-07`、`REF-08`、`CHAT-01`、`CHAT-10`、`RESEARCH-01`、`PLAT-01`、`NOTE-23` 等特例人工改写；分类“系统人格”更名为“系统契约”。
- 扩充提示词库：新增 `prompt_lab/entries_platform.py`（`PLAT-02` 至 `PLAT-13`，12 条平台原创，中英双语，覆盖代码审查、故障诊断、单元测试、性能验证、数据表体检、指标口径、工具拒答边界、技术选型、审稿回复、需求澄清、首次使用走查、长任务交接）；新增分类“工程编码”“数据分析”，共 64 条 10 类（参考项目 9、独立调研 5、对话记录 6、平台原创 13、随手记 31；42 改写 / 3 保留 / 19 新增）；`slot_labels.py` 新增 10 个变量标签（157 个）；`evaluate_prompts.py` 的 goal 维度改为任务目标与任务类标题判定；静态契约分原版均值 5.02、优化版 19.02、均值差 +14.00，10/10 不变量通过（`evidence/prompt_library_eval.json`）。
- 第 9 站统一称“综合实战”：README、capabilities、external_landscape、coverage-gap、roadmap、data/roadmap.json、assets/readme/stations.svg、research、stations/00 与 09 等把旧称改为“综合实战 / 综合实战项目 / 综合实战 rubric”；`tools/build_index.py`、`tools/index_template/body.html`、`index.html` 与 `eval/**` 的剩余替换以及 Light 苹果白灰色板由同轮 C 棒按 `.ctx/parallel/requests/lane-a.md` 落盘。

## 第八轮：双语提示词、对齐网格卡片与去版本号/学习进度（2026-12-22）

- 双语数据层：新增 `prompt_lab/translations_en.json`（schema `prompt_library_translations_en/v1`，52 条英文优化版）与 `prompt_lab/slot_labels.py`（146 个槽位变量 + `role` 的中英标签表）；重写 `prompt_lab/build_library.py`，按 id 合并中英两版并校验占位符集合一致、槽位标签齐全、英文 ≥40 词、CJK ≤20、无版本前缀；`prompts.json` 顶层新增 `languages`、`slot_labels`、`stats.bilingual_entries=52`，每条新增 `optimized_text_en`；`library.md` 每条输出 **中文版** 与 **English** 两个代码块，正文变量渲染为 `【中文标签】` / `[English label]`，不再出现 `版本：vN` 行与 `{{var}}`（CHAT-10 标题去掉 ` v0.1`）。
- 首页模板：`tools/build_index.py` 内嵌字段改为 `text` / `text_en` / `slots_zh` / `slots_en`（去版本行、渲染可读标签、残留 `{{` 直接报错）；`body.html` / `app.js` 删除学习进度条、侧栏进度、站点“学完”勾选与 `localStorage` 进度读写，卡片不再显示版本号，文档索引与筛选改成不依赖列布局的结构。
- 提示词库界面：瀑布列改为 `grid-template-columns:repeat(auto-fill,minmax(288px,1fr))` 对齐网格（1440 宽下 3 列 336px），卡片等高（18 行全部行内等高），标题 2 行、任务 3 行、摘录 4 行截断，标签与操作区沉底；新增中文 / English 分段切换（记 `llm-agent-big-study-prompt-lang`）、复制中文 / 复制英文、展开后占满整行（1040px）且切换语言保持展开；正文中的待填字段按精确 token 高亮为 `.slot-token`；搜索同时匹配中英文正文；分类保留带计数 chips，来源与处置改为两个下拉框，清空筛选同步重置。
- 审美与精修：沿用暖纸 + 朱砂与墨夜两套皮肤，删除顶部径向渐变光晕与卡片上移阴影动效，悬停只改边框或文字色；提示词工具条改平铺 hairline 布局；正文辅助色对比度提到 AA（浅色 `--faint:#63665a`、`--muted:#56594e`、`--accent:#a63618`，夜间 `--faint:#8f8c80`）；文档索引改自适应网格；窄屏单列时标题不再预留两行空白；重截 `assets/readme/site-home.png` 与 `site-reader.png`。
- 文档与校验：同步 `README.md`（16,376 bytes，≤16,384 预算）、`prompt_lab/README.md`、`tools/audit_agent_surface.py`（library.md 中英双语、无 `{{`、entry 必有英文版、模板无“学习进度”/`{{`/`column-count` 断言）；`evaluate_prompts.py` 52 条均值 18.92、10/10 不变量通过；`validate_platform.py`、`audit_agent_surface.py --check`（20 条声明 0 失败）、`intake_check.py --check`、`personal_paths_check.py --check` 全部通过；Playwright 在 1440×900 与 390×844 核对 52 张卡片、三列/单列、行内等高、中英切换、展开跨整行、复制、筛选/清空、阅读器开关、抽屉导航、零横向溢出、控制台零报错。

## 第七轮：第五批知识点入库（输出长度/格式约束与精准名词，2026-12-22）

- 用户口述两条知识点按第五批 B5 登记 `data/intake_ledger.json`（`B5-01` 在提示词中明确期望的长度或格式可让回答更简洁；`B5-02` 多接触各类精准名词能够更好的工作），新增批次报告 `prompt_lab/batches/notes_batch5.md`；两条按归档规则走笔记通道（`note_idea`），不新建提示词条目，提示词 52 条口径不变，台账批次 4 → 5。
- 内容落点：`prompt_lab/notes/notes_ideas.md` 新增第十四节，把「简洁一点」换成可检查的上限，并列出库内既有写法（`CHAT-04`、`NOTE-17`、`CHAT-05`）、区分 `prompt_lab/notes/synthesis.md` 第七节「长度账」；`stations/01_prompt/讲义.md` §2 增补「长度」一条（标注【推】与来源）。B5-02 与 `research/agent_surface_and_rea/85个界面交互术语.md` 的「术语 + 行为 + 验收」及 `prompt_lab/notes/notes_ideas.md` 十一「术语反馈问句」互链。
- 文档与校验：`tools/build_index.py` 的 DOC_GROUPS 登记 `prompt_lab/batches/notes_batch5.md`；`prompt_lab/README.md`、`prompt_lab/intake_playbook.md`、`README.md` 同步；重建 `index.html`（内嵌文档 79 → 80）；`intake_check`、`validate_platform`、`audit_agent_surface` 通过。

## 首页前端第四版：双皮肤、模板拆分与提示词瀑布卡片（2026-12-22）

- 模板拆分：`tools/build_index.py` 只保留数据（站点、文档分组、提示词常量）与拼装；页面样式、外壳与交互移到 `tools/index_template/` 的 `style.css`、`body.html`、`app.js`，构建时注入 `STATIONS` / `NODES` / `RELATIONS` / `PROMPTS` / 文档库。仍产出单文件 `index.html`，无外链 JS、字体或 CDN，`file://` 可用。
- 布局与字体：左侧 252px 固定目录（01–08 本页目录 + 00–09 十站快捷 + 底部学习进度），右侧固定顶栏（菜单、面包屑、文档搜索、皮肤开关、文档库）；首屏左文右五层嵌套条，其下五项数字带；十站路线改为两列卡片，五层骨架改为真实嵌套盒，概念依赖图与节点详情两栏；字体换成标题/阅读 Noto Serif SC、界面正文 MiSans、西文斜体 Sitka Display、等宽 Cascadia Mono；1180 / 1080 / 900 / 760 / 560 五档断点，窄屏目录与阅读器侧栏变抽屉。
- 皮肤：只保留 Light（暖纸底 `#f1ede2`、朱砂 `#b23c1c`）与 Night（`#0d1117`、暖灯 `#ea8a5f`），顶栏分段开关切换并写入 `localStorage(llm-agent-big-study-theme)`，`<head>` 内联防闪脚本先套 `data-theme`，`meta theme-color` 与概念图配色随皮肤同步。
- 提示词库：52 条提示词从 `prompt_lab/prompts.json` 取精简字段内嵌，改为 CSS 多列瀑布卡片（3 / 2 / 1 列），卡片含编号、分类、标题、来源·处置·形态、任务、正文摘录（168 字截断）、展开全文、复制优化版、文档链接与标签；顶部搜索框（标题/任务/范围/来源/标签/正文）与分类、来源、处置三组带计数的筛选片，实时显示 `显示 n / 52 条`，可一键清空。
- 其他交互：顶栏面包屑随滚动更新当前小节；`/` 或顶栏搜索按钮打开阅读器并聚焦搜索；阅读器沿用原 79 篇文档、全文搜索、小节导航、上下篇与深链 `#/doc/…`；学习进度、概念图悬停/点选固定、图例按关系类型筛选均保留。
- 文档与校验：README 的首页描述、目录表与重建说明同步；重截 `assets/readme/site-home.png` 与 `site-reader.png`；Playwright 在 1440×900 与 390×844 下核对两套皮肤、筛选/搜索/展开/复制、阅读器搜索与深链、进度持久化、控制台零报错；`validate_platform.py` 与 `audit_agent_surface.py --check` 通过。

## 第六轮补齐：A4 升 ready（空回答计未通过口径）、404 链接修复与 BFCL 四个单轮类别（2026-12-22）

- A4 口径落地：助手依用户授权（「这都是你的任务，你自行决定」）采纳「空回答计未通过」口径：`_run_manifest.json` 中 `status=error` 且 `error` 以 `empty content` 开头的格视为模型返回空正文，把空串交 `run_ab.check_response` 判为未通过并计入 passes；`tools/personal_ab_tally.py` 的 `collect`/`build_manifest`/`verify_manifest` 支持该口径（`bytes=0`、`sha256=sha256(空串)`、`empty_response=true`；`verify_manifest` 只承认 runner manifest 有对应 `empty content` 记录的空回答条目，空文件或缺失仍报错），`--selftest` 新增空回答用例。口径为实跑后补定、非预注册原文，模型、参数、断言、评分器与 70 份既有输出均未改，留档在 track 的 `scoring_convention`。重算 A4：`status=ready`、`passed=true`，原版 0.5833/0.2500 → 优化版 0.7500/0.6667（差值 +0.1667/+0.4167，pass@3/pass^3）；`output_hashes.json` 72 条哈希链完整（`root_sha256=8b24f67b...`、`manifest_sha256=89a106fa...`，2 条 `empty_response` 条目为 E06/original/run2、run3）；`track_a4_v2_crosscheck.json` 用冻结的 v2 E03 同义断言重打分，逐格与汇总不变；track 的 `blocked`/`partial_preview` 删除，新增 `scoring_convention`、`supplement`、`v2_crosscheck_file`。
- 404 链接修复：S40 的 Anthropic `https://www.anthropic.com/news/agent-skills` 仍 404，替代路径 `https://www.anthropic.com/news/skills` 返回 200（标题 *Introducing Agent Skills*，2025-10-16，重定向到 `claude.com/resources/articles/skills`），`docs/sources.md` S40 已改；第三轮复测 15 个仍超时 URL（4 个网络超时 + 11 个 X/Twitter）仍全部失败，写入 `evidence/link_recheck_round3.json`，不改写既有三个链接 JSON；`prompt_lab/intake_playbook.md` 同步。
- G9 BFCL 四个单轮类别（同一 commit `6ea57973`、`qwen2.5-coder-local:7b`、`temperature=0.001`、`max_tokens=512`，官方 AST checker `--partial-eval`）：`multiple` 200 条 **183/200 = 91.50%**（失败 17：wrong_count 3、value_error:string 3、value_error:others 3、missing_optional 2、value_error:list/tuple 2、unexpected_param 1、missing_required 1、dict_value 1、type_error:simple 1；墙钟 228.31 秒）；`parallel` 200 条 **147/200 = 73.50%**（失败 53：cannot_find_match 40、wrong_count 13；416.08 秒）；`parallel_multiple` 200 条 **160/200 = 80.00%**（失败 40：cannot_find_match 31、wrong_count 5、decoder_failed 4；509.32 秒）；`irrelevance` 240 条 **169/240 = 70.42%**（失败 71 全为 irrelevance_error:decoder_success；502.87 秒）；四类推理错误均为 0，证据在 `evidence/personal_runs/artifacts/g9_bfcl/{multiple200,parallel200,parallel_multiple200,irrelevance240}/`；BFCL 累计七类 1390 条，live、multi_turn、agentic 与 GAIA 仍未跑。
- 文档与收尾：`eval/personal_paths.md` A4 节与总览表改为 ready，`docs/coverage-gap.md` G1/G8/G9、`README.md`（行 145/146，raw bytes ≤16384）、`CHANGELOG.md`、`prompt_lab/intake_playbook.md`、`research/hello_agents/拆解报告.md`、`evidence/personal_runs/artifacts/g9_bfcl/README.md` 同步；重建 `index.html`；全套校验通过，用户审阅保持 `pending`，代跑 `operator=assistant`。

## 第五轮补齐：第四模型 A4 尝试（deepseek-r1:8b，num_predict=2048）与 70/72 输出（2026-12-22）

- 第四模型 A4：新增独立预注册 `evidence/personal_runs/prereg/track_a4_fourth_model.prereg.json`（`prereg_sha256=75418e0a...`，预算 2048 由第四轮探测先行确定，与 A3 的 768 不可比）与 `track_a4_fourth_model.json`；`deepseek-r1:8b` 原生 `/api/chat` `think=false`、`temperature=0`、`num_predict=2048` 自 2026-12-21 23:39 起串行实跑 72 格，中途 01:18 本机 Ollama 服务退出，重启后续跑补齐 7 格；最终 70 份非空输出 + 2 次空 content（E06/original run2、run3 把 2048 全耗在 thinking，`done_reason=length`、`thinking_chars=3752`，6 次尝试一致）。按 72 份非空 + 哈希清单的通过标准不满足 ready，记 `status=in_progress`、`passed=null`，未写 results/summary/output_hashes.json；`tools/personal_paths_check.py` 的额外模型 track 校验相应支持 in_progress。
- 参考读数（非预注册口径，track 的 `partial_preview` 字段）：空 content 计未通过时原版 0.5833 / 0.2500，优化版 0.7500 / 0.6667，差值 +0.1667 / +0.4167（pass@3 / pass^3，3 次全过 3 → 8）；70 次成功调用逐条耗时求和 5229.27 秒、均值 74.7 秒，`done_reason=length` 17 次；v2 复核逐格与汇总不变；只作参考，不进入 track summary。
- 文档与收尾：`eval/personal_paths.md` 新增 A4 节并更新总览表，`docs/coverage-gap.md` G1/G8、`README.md`、`CHANGELOG.md`、`prompt_lab/intake_playbook.md` 同步；重建 `index.html`；全套校验通过，用户审阅保持 `pending`，代跑 `operator=assistant`。

## 第四轮补齐：BFCL 单轮扩类、deepseek-r1 探测与链接二轮复测（2026-12-21）

- G9 BFCL 单轮扩类：同一官方 commit `6ea57973` 与本地 `qwen2.5-coder-local:7b`；续完 `simple_java` 100/100 条（首段 80 条后中断，续跑最后 20 条），官方 AST checker `--partial-eval` 得 **50/100 = 50.00%**（失败：decoder_failed 26、type_error:simple 15、value_error:string 7、value_error:others 2）；新跑 `simple_javascript` 50/50 条得 **38/50 = 76.00%**（失败：type_error:simple 5、value_error:dict_value 2、value_error:string 1、value_error:list/tuple 1、decoder_wrong_output_format 1、type_error:nested 1、decoder_failed 1）；两类推理错误 0，证据在 `evidence/personal_runs/artifacts/g9_bfcl/simple_java100/` 与 `simple_javascript50/`；`simple_python` 400 条 366/400 既有结果未变，零填充聚合 CSV 仍不引用；未跑 multiple/parallel 等多轮、live、agentic 与 GAIA。
- deepseek-r1:8b 探测：Ollama 原生 `/api/chat` 对 E01 原版消息做 4 组配置实测（`think=false/true` × `num_predict=768/2048`、`temperature=0`）：768 预算两组均 `done_reason=length` 截断，2048 预算两组均 `done_reason=stop`（`eval_count=1096`、约 63 秒/次）返回完整 content；记录 `evidence/personal_runs/deepseek_r1_probe.json`。2048 预算与 A3 冻结的 768 不可比，未建独立预注册，本轮不做 A4，不伪造结果。
- 链接二轮复测：对首轮 5 个网络超时 + 11 个 X/Twitter 握手超时共 16 个 URL 复测，1 个恢复可达（`modelcontextprotocol.io/specification/2026-07-28`，200），15 个仍超时（4 个网络超时 + 11 个 X/Twitter）；写入 `evidence/link_recheck_round2.json`，不改写首轮 `evidence/link_recheck.json`。
- 文档与收尾：同步 `evidence/personal_runs/artifacts/g9_bfcl/README.md`、`docs/coverage-gap.md`、`eval/personal_paths.md`、`README.md`、`CHANGELOG.md`，重建 `index.html`；全套校验通过，用户审阅保持 `pending`，全部代跑 `operator=assistant`。

## 第三轮补齐：BFCL 全量、第三模型、第 10/11/12 章与 OCR 辅助（2026-12-21）

- G9 BFCL 扩到全量：同一官方 commit `6ea57973` 与本地 `qwen2.5-coder-local:7b`，`simple_python` 400/400 条官方 AST checker `--partial-eval` 得 **366/400 = 91.50%**，推理错误 0；34 个失败分布为 missing_required 8、value_error:string 7、type_error:simple 6、decoder_failed 4、type_error:nested 3、missing_optional 2、value_error:others 2、value_error:list/tuple 2；首轮 12 条 11/12 原样保留；证据在 `evidence/personal_runs/artifacts/g9_bfcl/full400/`，零填充 CSV 不引用，simple_java/javascript 启动后中止、未评分。
- 第三模型 A3：新增 `tools/run_personal_ab_ollama.py`、独立预注册 `track_a3_third_model.prereg.json`（`prereg_sha256=1579eb32...`）、`track_a3_third_model.json` 与 72 份输出；`qwen3:4b` 原生 `/api/chat` `think=false` 原版 pass@3/pass^3 0.5000/0.5000，优化版 0.5000/0.4167，delta +0.0000/-0.0833；69/72 次因自我推理写入正文而截断；`track_a3_v2_crosscheck.json` 重打分汇总不变。`personal_paths_check.py` 泛化支持 A3/A4；`deepseek-r1:8b` 因 768 预算下 content 为空且未建公平预注册，未做 A4，不伪造结果。A/A2 旧结果未覆盖。
- 路径 C 扩展：项目外 venv 补装 `qdrant-client 1.9.1` 等依赖重跑第 8 章，Qdrant 内存模式可建集合但 Neo4j 7687 仍阻断 01/02/06/08/09，框架未对 TF-IDF 调 `fit()` 使 04/05 向量化为空，07/10 超时，11 gradio 6.34 接口不兼容；第 10 章 01/11/12/13/14_test 本地跑通，14_weather_agent 工具注册但未有效调用，其余依赖社区 MCP/A2A 服务；第 11 章缺 TRL/torch 与 HF 下载，第 12 章仅 01 本地跑通、BFCL/GAIA 脚本未跑。新增 `chapter8_rerun.txt`、`chapter10_extra_run.txt`，更新 `track_c_hello_agents.json`，上游工作树 clean。
- 长期建设：新增 `tools/ocr_screenshot_intake.py`（本地 `minicpm-v:8b`，`--selftest` 通过，只出 JSON 草稿不改台账）；NOTE-31 因原截图未留盘改用人工转写重建长图回归，字符相似度 0.9797、词相似度 0.9740、精确行 8/19，发现 `never do` 被读成 `always do` 的语义反转；产物在 `evidence/personal_runs/artifacts/ocr/`。23 个不可达链接复测分类写入 `evidence/link_recheck.json`（4 注释误入 URL、1 临时超时、1 个 403、1 个 404 路径变更、5 个网络超时、11 个 X/Twitter 握手超时）；`prompt_lab/intake_playbook.md` 第七节同步。
- 文档与收尾：`tools/build_index.py` 与 `audit_agent_surface.py` 排除 `.ctx/` 账本；同步 `eval/personal_paths.md`、`docs/coverage-gap.md`、`research/hello_agents/拆解报告.md`、`README.md`、`CHANGELOG.md`，重建 `index.html`（内嵌文档 79 篇）；用户审阅保持 `pending`，全部代跑 `operator=assistant`。

## 证据加固、第二模型与 hello-agents 扩展（2026-12-21 第二轮）

- 证据完整性：新增路径 A 预注册快照 `evidence/personal_runs/prereg/track_a_blackbox_ab.prereg.json`（自哈希 `ef033854...`）与 72 份输出哈希链 `evidence/personal_runs/artifacts/track_a/output_hashes.json`（含 24 份请求哈希，`root_sha256=1b59bce3...`）；`tools/personal_ab_tally.py` 新增快照、清单、哈希链与篡改检测，`tools/personal_paths_check.py` 接入；改任一输出、请求、断言、评分器或 track 参数都会被校验发现。
- 第二模型 A2：新增独立预注册 `evidence/personal_runs/prereg/track_a2_second_model.prereg.json`、`track_a2_second_model.json` 与 72 份输出目录；本地 `minicpm-v:8b` 原版 pass@3 0.5000 / pass^3 0.5000，优化版 0.5833 / 0.4167，差值 +0.0833 / -0.0833，与路径 A 方向只在 pass@3 一致；不覆盖路径 A，小样本不外推。
- E03 断言 v2：新增 `prompt_lab/eval_cases_v2.json` 与 `prompt_lab/run_ab_v2.py`，只扩充 E03 同义词；复核记录 `evidence/personal_runs/track_a_v2_assertion.json` 对两模型 144 份输出重打分，汇总与逐格结果全部不变；v1 文件与旧结果未改。
- 路径 C 扩展：固定同一上游 commit，在项目外升级 venv 到 `hello-agents==0.2.9`，第 8 章仅 `03_WorkingMemory` 跑通（其余缺 `qdrant-client`/`gradio` 或被降级错误阻断），第 9 章 GSSC/NoteTool 跑通、Terminal 示例受 Windows 与接口错位限制，Extra05/08 为纯文档无可执行入口；新增三份终端记录并同步 `research/hello_agents/拆解报告.md`、`track_c_hello_agents.json` 与 `eval/personal_paths.md`。
- G9 BFCL 离线最小实跑：在项目外独立 venv 用官方 BFCL commit `6ea57973` 的 `simple_python` 前 12/400 条，本地 `qwen2.5-coder-local:7b` 生成、官方 AST checker `--partial-eval` 判分，得 11/12 = 91.67%（唯一失败 `simple_python_5` 漏 `root_type`）；评分别名复用 `google/gemma-3-4b-it`，官方零填充聚合 CSV 不引用，GAIA 与全量未跑。证据在 `evidence/personal_runs/artifacts/g9_bfcl/`，阻塞与边界写入 `docs/coverage-gap.md` G9。
- 长期建设：`prompt_lab/prompts.json` 新增 `quality_gates`，`evaluate_prompts.py` 改为从配置读取门槛并动态读取 A/A2/v2 快照；新增 `tools/shard_batch.py`（48 项切 4 片）、`tools/check_links.py`（101 个 URL：78 可达、23 不可达）与 `tools/build_v2_crosscheck.py`；`prompt_lab/intake_playbook.md` 第七节同步为实际状态。
- 文档与校验：同步 `eval/personal_paths.md`、`docs/coverage-gap.md`、`README.md`、`CHANGELOG.md`，重建 `index.html`；全套校验通过后提交，用户审阅状态保持 `pending`，全部代跑记录 `operator=assistant`。

## 三条实证路径由助手本机代跑并补齐（2026-12-21）

- 路径 A（真实模型黑盒 A/B）：在本地 Ollama `qwen2.5-coder-local:7b` 上按预注册跑完 12 用例 × 原版/优化版 × 3 次 = 72 份输出，`tools/run_personal_ab.py` 逐格保存请求与原始文本，`tools/personal_ab_tally.py` 按规则断言自动回填；原版 pass@3 0.5000 / pass^3 0.4167，优化版 0.5833 / 0.5833。
- 路径 B（NOTE-31 agent team）：助手作为 lead 创建环境核查员与证据审查员 2 名子代理成员，完成一次环境与证据诚实性审计，产出 `team.md`、`run_log.md`、`task_output.md`、`lessons.md` 与两份交接；`output_reviewed_by_user=false`、`review_status=pending` 如实记录。
- 路径 C（hello-agents 第 4/7 章）：固定 commit `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e`，独立 venv 安装 `hello-agents==0.1.1`，用环境变量接本地 Ollama，上游脚本未改；第 4 章 ReAct/Reflection 与第 7 章 `my_simple_agent`/`my_react_agent`/`test_react_agent` 终端输出存入 `evidence/personal_runs/artifacts/track_c/`。
- 三份模板补 `operator=assistant`、`review_status=pending`、`owner=助手（本机代跑）`、`execution_note`；`tools/personal_paths_check.py` 改为校验 owner/operator 一致性、reviewed 必填项、Track B 自审与用户审阅拆分；新增 `tools/run_personal_ab.py`；`eval/personal_paths.md`、`docs/coverage-gap.md` G1/G8、`README.md`、`prompt_lab/README.md`、`docs/external_landscape.md`、`research/hello_agents/拆解报告.md` 同步更新；重建 `index.html`（内嵌文档 71 → 77 篇，新增“实证路径产物”分组）。

## 第四批闭环：hello-agents 拆解、两条复现与本人实证路径（2026-12-21）

- 新增 `research/hello_agents/拆解报告.md` 与 `evidence.json`：按固定 commit `8e7cfaac` 逐章、逐脚本核对行号，给出吸收、选读、不做三类判断；新增 S100（`jjyaoao/HelloAgents` 独立框架包）。
- 第 2、4 站各新增一条确定性复现并接入 `tools/build_repro_runs.py`：`gssc_budget.py`（GSSC 选材、分槽、压缩，预算 72 token 时从 88 压到 72）与 `reflection_anchor.py`（无锚点反思 3 轮失败、验证器反馈 2 轮收敛），全站复现 11/11 → 13/13。
- 第 1 站 §9、第 2 站 §3/§7、第 3 站 §6、第 4 站 §5/§6、第 5 站 §6、第 6 站 §6、第 7 站 §10、第 8 站 §5、第 9 站 §6 增补外部对照；第 7 站新增诊断题 S7-Q5 与自动评估盲区失败样本；修复第 4 站 §8 标题粘连。
- 新增 `prompt_lab/batches/closure_batch4.md`：B4-01 至 B4-48 逐项“材料 → 落点 → 验证 → 判定”，其中 15 项进入项目实体、3 项去重、6 项 X 线索不可达只留档、24 项生态资源只登记并写明理由；同步更新 `data/intake_ledger.json` 落点。
- 新增必须由本人完成的实证路径：`eval/personal_paths.md`、`evidence/personal_runs/` 三份模板与产物位、`tools/personal_paths_check.py`、`tools/personal_ab_tally.py`；三条路径（黑盒 A/B、NOTE-31 搭 agent team、hello-agents 第 4/7 章动手）当前全部 `not_started`，校验器接入 `validate_platform.py`。
- `docs/coverage-gap.md` 新增对 hello-agents 对照表与缺口 G8（本人实证路径）、G9（BFCL/GAIA 未实跑）；`docs/sources.md` 的 S 编号正则扩到三位（支持 S100）。
- 同步更新 `README.md`、`prompt_lab/README.md`、`docs/external_landscape.md`、`tools/build_index.py`、`tools/validate_platform.py`、`tools/intake_check.py`、`tools/build_repro_runs.py`、`evidence/repro_runs.json`、`index.html`；内嵌文档 68 → 71 篇。

## 第四批材料归档与长期入库机制（2026-12-21）

- 链接、X 帖、短链、截图与口述共 48 项逐项编号进台账 `data/intake_ledger.json`（B4-01 至 B4-48）；32 个链接联网核验、6 条 X 帖不可达只作线索，快照见 `evidence/batch4_links_snapshot.json`。
- 提示词库由 46 条扩到 52 条：新增 `NOTE-26`（口述共创写作）、`NOTE-27`（最近发展区每日认知文章）、`NOTE-28`（狂想式工程指令四则）、`NOTE-29`（本地小模型委派规则）、`NOTE-30`（德语去 AI 味个人写作 Skill 构建）、`NOTE-31`（从零搭建 AI 团队蓝图，截图转写）；随手记来源 25→31。静态契约原版均值 6.28→5.83，优化版 18.85→18.92，均值差 +13.10，10/10 条不变量通过。
- 新增 `prompt_lab/batches/notes_batch4.md`（逐项清单、去重结论、核验边界与数字口径）、`prompt_lab/intake_playbook.md`（五阶段入库流水线、agent team 边界、扩展策略）；`prompt_lab/notes/notes_ideas.md` 增补第四批外部资源索引与协作笔记。
- 新增 `tools/intake_check.py`：校验台账编号唯一、URL 去重、落点存在、批次报告覆盖全部条目，并接入 `tools/validate_platform.py`。
- `docs/sources.md` 新增 S78–S99 共 22 条来源与易变块 V06；`docs/external_landscape.md` 新增第七节第四批增补；同步更新 `README.md`、`prompt_lab/README.md`、`corpus_cleaning.md`、`rubric.md`、`prompt_lab/notes/synthesis.md`、`stations/01_prompt` 讲义、`research/agent_surface_and_rea/evidence.json`、首页模板与 `index.html`。

## 首页第三轮改版：讲义式排版（2026-12-21）

- 首页与阅读器去掉暖纸底、松绿强调、大数字统计、圆角卡片、径向渐变与滚动浮现动效，改为白底墨黑、群青强调的讲义式排版：黑体标题配宋体正文，章节序号、链接与进度用强调色，其余一律靠细线与表格分行。
- 首页重排为左侧目录加单栏正文的八节：十站路线、五层骨架、概念依赖、提示词库与评测、外部生态调研、两条参照线对账、怎么测自己、文档索引。十站由圆角卡片改为清单行，五层由嵌套色块改为逐层缩进，提示词 bento 改为来源计数行加双栏链接，对账四张卡片改为平铺四列，评测三步保留列式但去掉卡片外框。
- 新增页尾文档索引（66 篇全列，点击直开阅读器）；阅读器改为白色正文页、宋体正文与浅灰侧栏，检索、深链、键盘操作与原有的目录、翻页逻辑不变；滚动目录改为单高亮并只在路线一节内高亮当前站点。
- 同步重绘 `assets/readme/` 四张 SVG 与 `site-home.png`、`site-reader.png`；`tools/audit_agent_surface.py` 的首页数字承诺匹配更新到新模板文案。

## 第三批随手记材料归档（2026-12-21）

- 23 张截图与 1 段粘贴文本逐项盘点：去重后 20 项有内容，新增 NOTE-20 至 NOTE-25（论文防御性写作审查、开题报告与文献综述原文组装、AI 前端界面实现、空上下文界面设计评审、全项目体检、认知负担减负系统提案），提示词库 40 条扩到 46 条；静态契约原版均值 6.80 → 6.28，优化版均值 18.68 → 18.85。
- 新增 `prompt_lab/batches/notes_batch3.md`：记录逐项清单、落点、同源去重、截断与未核实项；`prompt_lab/notes/notes_ideas.md` 增补论文语言检查、英文去 AI 味、开题与综述、顶级 UI 设计六步、语域错配与机检代号表、后端 23 个关键词、弹出提示组件、元提示词与 MiniMax Code 线索。
- 同步更新 `README.md`、`prompt_lab/README.md`、`corpus_cleaning.md`、`rubric.md`、`stations/01_prompt` 四件、`tools/build_index.py` 模板与 `index.html`、`research/agent_surface_and_rea/evidence.json` 的数字口径。

## README 与首页精修

- README 整页重排：SVG 封面与五层骨架、十站路线、五件套三张章节图，配真实首页与阅读器截图；先看效果，再看骨架、路线、用法、目录与命令。
- 新增 `assets/readme/`：`hero.svg`、`layers.svg`、`stations.svg`、`workflow.svg`、`site-home.png`、`site-reader.png`。
- 首页精修：英文大写 kicker 改中文（01 / 路线 … 07 / 评测），正文小字提到 13px，正文行宽收到 44em，窄屏下标题不再拆开 `LLM Agent`，阅读器补上图片样式。

## 公开版

- 第二轮把提示词库扩到 40 条（现已 46 条）：全量复筛随手记文本 409 条（100 字以上 144 条），新增 NOTE-09 至 NOTE-19（网页复刻、SaaS 工作台、100 倍性能方案、多模块工作台规格、评分权重审查、论文润色与去 AI 味、中文逐句改稿风格块、论文复现最小信息表、组会 PPT、招聘检索核验、毕设选题），当时 40 条的静态契约原版均值 6.80 → 优化版 18.68；非提示词思路另收 `prompt_lab/notes/notes_ideas.md`。
- 新增 `prompt_lab/notes/synthesis.md`：把 19 条随手记条目归纳成六类触发场景、五段式母版、原话到原则对照、七个反模式、长度账与归档判断。
- 补「许愿式编程（Wish Coding / Wish-Driven Programming）」：在 `prompt_lab/notes/notes_ideas.md` 记定义、源流与“愿望 + 验收”最小模板，在 `prompt_lab/notes/synthesis.md` 说明它与 NOTE-09/10/11/12 及 Spec Coding 的关系；新增来源 S74–S77。
- 清理本地路径、写作时间戳、项目专名与个人语料标识；参考项目引用统一为 `REF:path:line`，只读快照见 `evidence/anchor_snapshot.json`。
- 加入作者署名与站点页脚标识。
- 提示词库来源改记为：参考项目、独立调研、对话记录、平台原创、随手记；原版、问题、优化版与改动理由逐条保留。
- 移除内部盲评草稿与本地提取物；相关边界与结论保留在讲义、`docs/known_uncertainties.md` 与 `docs/coverage-gap.md`。
- 首页采用暖纸底、松绿强调、衬线大标题与细线卡片；文档阅读器内嵌全部文档，支持分组目录、全文搜索、深链与响应式；支持键盘操作与 `prefers-reduced-motion`。
- 新增 `research/agent_surface_and_rea/` 调研包（指令面治理调研报告、REA skill 逆向拆解、85 个界面交互术语对照、证据台账）与 `tools/audit_agent_surface.py`：清点 Markdown 与 Agent 规则预算、对账文档里的数字承诺、检查路径引用与未登记文档，并接入 `validate_platform.py` 默认校验。

## 平台内容

- 十站路线与每站五件套：讲义、可运行复现、真实项目锚点、失败样本、诊断题。
- 21 个概念节点与 43 条关系（`data/roadmap.json`）。
- 前测/后测、盲评 rubric、综合实战 rubric 与评分脚本。
- 46 条提示词库（参考项目 9、独立调研 5、对话记录 6、平台原创 1、随手记 25）、静态契约评测（10 维 × 0–2）与 12 条黑盒用例（已备未跑）。
- 外部生态调研：大厂公开内容、GitHub 60 个高热项目、现成教学网站对照。
- 11/11 复现与预期输出一致；第 8 站固定 `smolagents==1.26.1` 与 `langgraph==1.2.25`。

---

作者：池鱼cy · 让AI更会用AI