# LLM Agent Big Study · 近期复盘报告（2026-12-21 → 2027-01-01）

| 项 | 内容 |
|---|---|
| 快照 | HEAD `aee5541`（2026-12-31 20:16）+ 未提交工作树；本报告写入前实测 2027-01-01 17:18，写入后复测 17:21–17:24，§12 会话侧对账为当日晚些时候补充（UTC+8） |
| 复盘窗口 | 2026-12-21 22:18（建账）→ 2027-01-01；重点 2026-12-22 → 2027-01-01 的 11 天，01-01 当天单列 |
| 材料 | 32 条日期 CHANGELOG、12-22 起 25 个提交、`docs/audits/` 7 份审计、`research/` 19 个目录、QA 报告与 `qa-results/`、`.ctx/` 账本与命令日志、经验库（149/150 条）、门禁实跑输出 |
| 口径 | **【事实】**＝可在仓库或命令输出复核；**【推断】**＝由事实推出、尚未实测；**【建议】**＝待决策或可执行提案。时间戳只作"可能过时"的线索，不作有效性证明（见 §1.2） |

## 0. 结论先行

1. **【事实】11 天把仓库从建账推到"10 站 + 83 篇内嵌文档 + 21 站架构工作台 + 人机双轨 + 6 道门禁"的公开教材平台**：32 条日期 CHANGELOG、25 个提交、`evidence/repro_runs.json` 21/21 pass、Agent 契约自检 `basic-checks.jsonl` 13 条。最近 24 小时产出密度最高：01-01 一天写出 4 份审计（架构、性能基线、红线门禁、摄取链路）+ 3 份产品文档（竞品、提案、PRD）+ QA 基线 + 若干复现。
2. **【事实】但 01-01 的全部成果尚未提交**：工作树 21 个已跟踪文件改动 + 19 组未跟踪新文件（含 `agent/evals/redline_gate.py`、全部 01-01 报告与调研、`qa-results/`、`evidence/perf/`、`evidence/agent_eval/`）；41 个 `backup-*` tag 只覆盖已跟踪文件的 `git stash` 快照，新文件不在任何回退点里（§4.4）。
3. **【事实】17:18 快照时门禁不是绿的（17:5x 已修，见 §13）**：实跑 `tools/validate_platform.py` exit 1，3 条错误——QA 报告未登记为非内嵌归档；`docs/每日认知拓展/2027-01-01_孔多塞陪审团定理.md` 命中内部项目专名（实为 2 个专名 4 处：L35、L37、L75×2；两个检查器都只报首处 L35）。这 3 条非本报告引入；红线门禁会话 13:08 以"错误类别集合不变"交付，说明"先回绿再提交"从未闭环。
4. **【事实】预算形同记账**：全仓 Markdown 上限 8 天内从 1.41 MB 抬到 3.20 MB（+127%，CHANGELOG 中"上限按惯例/按惯例由"这类预算语句 13 处）；写入本报告前 3,076,716/3,200,000 B（96.1%，余 123,284 B），写入本报告（含 CHANGELOG 条目）并重建后 3,155,068/3,200,000 B（98.6%，余 44,932 B）；`docs/sources.md` 上限 40,960→65,536 B。预算没有约束新增，只记录了新增。
5. **【事实】调研→落地已有成功闭环，但缺"落地对账"**：12-31 一次把 5 个调研包落进 8 站讲义、S176–S189、台账 B10–B13、3 个复现与 `examples/03`；但 12-23/12-24 七个包"可借清单"没有落点跟踪——20 个抽查关键词里 9 个在 stations/human/agent/examples 0 命中（如"重复调用指纹""最小语义卡""字段消融""审批返回""装配快照""业务日期""分项计时""应拒答""换 Harness"）。
6. **【事实】并行写入是最大系统性风险**：01-01 共享 `.ctx/intent.md` 被 6 个会话换目标重写（00:44/00:52/00:54/01:03/01:09/12:54），`.ctx/state.md` 仍停在 12-31 的京东配置化调研；同一晚门禁在 QA 记录里"00:50 绿→00:59 红→01:21 绿→01:23 红"；另有 42 个 `evidence/runs/*.txt` 因 CRLF 在 `git status` 里显示为已改、内容实为零差异（§4.1 B09）。
7. **【事实+推断】性能与红线两项工作的方法论是本轮最可复用的资产**：性能按"预注册阈值+同会话交替 A/B+DOM 指纹/mutant 反证"执行，诚实判了"部分采纳"（首页墙钟 −1.3% 未达阈值）；红线 gate 用 38 夹具 + 41 变异体把 v1 0/5 翻成 5/5。**推断**：这套做法没能沉淀为规则——经验库 150 条里 113 条正文是空的（去掉标题与空白后 <40 字符），9 个文件是 `.md.md` 双扩展名，经验"写了个标题"而非"写成检查"。
8. **【事实】依据外置造成复现断点**：红线 gate 引用的设计文档（`Agent契约评测体系设计_v1.md`，42 KB）和性能报告引用的 30+ 个基准/PoC 脚本都在 gitignore 的 `.ctx/` 里；干净 clone 既打不开依据，也跑不了基准。
9. **【事实+建议】历史包袱可分三类**（§7）：应保留的有意设计（零依赖双单文件、`library.md` 内嵌、调研非内嵌、AGENTS 2048 B 常驻预算）；需验证后收拾的历史遗留（工作站双注册表双渲染、`build_index` 尾部 import 构建、`build_glossary --merge` 读 `.ctx`、`.ctx` 37 个过程目录、40 个 `backup-*` tag）；为已不存在问题引入、可安全移除的（旧 E2E 探针 `e2e_first_user.py`、已废弃的 `.md.md` 经验副本）。
10. **【建议】当天 P0（约 1 小时）**：提交并收口 01-01 成果（分 5 个逻辑提交）→ 修 3 条既有红灯 → 立三条规则：预算上调须拍板、先回绿再提交、报告依据必须入仓；**P1（本周）**：`build_all` 编排与 manifest、三校验器进 CI、workbench 新鲜度门禁、经验沉淀门禁、`qa-results/` 归档登记、`.ctx` 设计文档/基准脚本迁入；**P2**：工作站单渲染核心（ADR-002）、`content-visibility`（先过高度误差<5% 验收）、CRLF 重归一化、备份 tag 保留策略。

## 1. 复盘范围、材料与方法

### 1.1 材料与覆盖

| 材料 | 数量/规模（实测） | 用途 | 入口 |
|---|---|---|---|
| CHANGELOG | 32 条日期条目 | 时间线、改动、边界的主干 | `CHANGELOG.md` |
| git 历史 | 25 个提交（12-22 起）；72 个 tag（41 个 `backup-*`） | 提交节奏、文件 churn、回退点 | `git log` / `git tag` |
| 01-01 审计 | 架构评审 47 KB、性能基线、性能方案、红线门禁、摄取链路 | 结论、风险、待确认 | [架构评审](./2027-01-01-architecture-review.md)、[性能基线](./2027-01-01-performance-baseline-and-optimization.md)、[红线门禁](./2027-01-01-redline-gate.md)、[摄取审计](./ingestion_pipeline_20270101/README.md) |
| 调研包 | 19 个目录（含 01-01 的竞品、提案、PRD） | 调研结论与"可借清单" | `research/`、`docs/README.md` 导航表 |
| QA | 基线报告、`qa-run.json`、`evidence/` | 用例/缺陷/准出 | `qa-results/llm-agent-big-study-baseline/` |
| 账本 | `.ctx/meta.json`、`intent.md`、`state.md`、`commands.jsonl`、`evidence/` | 多会话轨迹、命令失败记录 | `.ctx/`（gitignored） |
| 经验库 | 工作区 149 条 / harness 150 条 | 沉淀质量、跨会话重复踩坑 | 经验目录与 `experience/INDEX.md` |
| 实测 | validate 33.5 s、audit 13.7 s、hygiene 2.5 s、门禁输出 | 当前健康度、卡顿点 | 本报告 §2.3、§4.5 |

### 1.2 时间戳的使用原则

文件 mtime 只回答"这个文件可能变过/可能旧了"，不回答"内容是否有效"。两个反例来自本轮实测：

- `evidence/runs/*.txt` mtime 最新（01-01 被重写），但 `git diff --numstat` 显示零内容差异——变化的只是 CRLF。
- `.ctx/intent.md` 的 mtime 是 12:54，正文确是红线 gate 的意图，但 §4 的"目标"字段与 `.ctx/state.md`（12-31 京东调研）互相矛盾——都在，但不同步。

因此本报告所有"有效/失效"判断都以**内容复核 + 可执行输出**为准；凡是仅凭 mtime 推的，均标【推断】。

## 2. 进展总览

### 2.1 时间线（据 CHANGELOG、git 与账本）

| 日期 | 事件 | 关键产出（事实） |
|---|---|---|
| 12-21 | 建账、首版 | 首个回退点 `1e9fc63`；`prompt_lab` 40 条起 |
| 12-22 | 公开上线、审计精简、v1.0.0 | 非教学源码 10,648→6,485 行（−39.1%）；`.gitattributes` eol=lf；`docs/audits/2026-12-22-repository-cleanup.md`；前端八轮返修后定型 |
| 12-23 | v1.1.0、共享知识库起手 | `CITATION.cff` 1.1.0；概念对账与三源扩充需求下发 |
| 12-24 | 双轨改造、概念三源、3 个调研包、历史改写 | `human/` 8 篇、`agent/` 6 份（AC-01…AC-10）、`examples/01–02`、`AGENTS.md` 1,772 B；词典 272 条、图谱 42 节点/102 关系；`deltascience/qoder/agent_harness_minimal`；22:39 与 23:18 两次"历史重写与强推"授权记录 |
| 12-29 | 三巨头调研 | Anthropic/OpenAI/Google 20 份一手文 + ADK 2.0 源码；REA 六层；4 项离线原语 |
| 12-31 上午 | 五篇包、索引重排、可读性、概念包 | 阅读器空白根因修复（移除 `opacity:0→1` 动画）；内嵌 140→82 篇、index 1.61→1.23 MB；`agent-concepts-deep-dive.md` 41 章；词典 280、图谱 60/141、速记卡 28 |
| 12-31 下午 | GeneLoop/罗平、京东配置化 | S182–S186 / S187–S189；`config_assembly.py`、`harness_self_edit.py`、`paired_reuse_ledger.py`；4+6 处纠偏 |
| 12-31 晚 | **集中落地 + 收口**（`aee5541`） | S176–S189、台账 B9–B13、8 站正文新增；`studio/` 21 站工作台 + `workbench.html`；概念 DAG 重做；20/20 pass |
| 01-01 00:44–01:24 | 6 个并行会话 | 性能基线（首轮优化"部分采纳"）；第 6 站 `clean_context_review.py`；评测体系设计 v1（42 KB，仅在 `.ctx`）；架构评审；产品提案；PRD；竞品分析；QA 基线（`conditional_go`，开 BUG-GATE-001） |
| 01-01 12:54–13:12 | 红线自动检查 | `redline_gate.py` v2 + 38 夹具/41 变异体；接入 validate/CI/check_repro/io-schema/AGENTS；探测样例 0/5→5/5 |
| 01-01 17:18 | 本报告 | 新 backup tag 1 个（第 41 个） |

### 2.2 资产基线（写入前 17:18 实测；含"写入后"者为 17:21–17:24 复测）

| 指标 | 值 | 来源 |
|---|---|---|
| Markdown | 173 个文件，3,076,716 B（上限 3,200,000，96.1%）；写入后 174 个 / 3,155,068 B / 98.6% | `validate_platform` 输出 |
| 内嵌文档 | 83 篇；`index.html` 1,533,770 字符 | 同上 |
| AGENTS 常驻规则 | 1,907 / 2,048 B（93.1%，余 141 B） | 同上 |
| 提示词 / 术语 / 图谱 / 速记卡 | 64 / 280 / 60 节点 141 关系 / 28 | CHANGELOG、`roadmap` info |
| 证据与自检 | evidence 502 条、Agent 自检 13 条、复现 21 项 all_pass | `audit` 输出、`evidence/repro_runs.json` |
| 调研包 | 19 个目录 | `research/` |
| 工作台 | 21 套架构（`studio/` + `workbench.html` 623,166 B） | 架构评审、性能报告 |

### 2.3 当前健康度（17:18 实跑，非引用报告）

```
tools/validate_platform.py        exit 1   33.5 s   errors: 3  categories: {公开 lint 专名 ×1, audit 未登记 ×1, hygiene 专名 ×1}
tools/audit_agent_surface.py --check  exit 1  13.7 s   唯一错误：qa-results/…QA 测试方案与报告.md 既未内嵌也未登记非内嵌
tools/repo_hygiene_check.py       exit 1   2.5 s    唯一错误：docs/每日认知拓展/2027-01-01_孔多塞陪审团定理.md:35 内部项目专名
agent/evals/redline_gate.py --selftest exit 0（13:12 记录；本轮未重跑，见 §10）
子校验 exit：intake 0 / personal 0 / public_paths 0 / redline_gate 0
```

- **【事实】红灯已持续超过 13 小时**（QA 记录 01:23 起同类错误存在；13:08 红线会话复跑仍 3 条；17:18 仍 3 条）。
- **【推断】这三条都属于"另一个并行会话留下的新文件未登记/未脱敏"，修理成本各自 1–5 分钟（§3.4 L02/L03），但因无人认领而长期置红。**
- **【事实】文档预算余 123,284 B**；本报告写入后复测余 44,932 B（98.6%，见 §10、§11）。

## 3. 调研成果逐项清单与落地映射

### 3.1 已闭环：12-31 集中落地批次（可作模板）

| 调研包 | 核心结论 / 纠偏 | 已落点（模块 / 文档） | 执行时引用的锚点 | 残留 |
|---|---|---|---|---|
| 三巨头（12-29） | 10 维对比；同名异义词表；REA 六层；4 项离线原语 | 第 2 站（`static_instruction` 锁前缀、尾追加）、第 3 站（零凭证沙箱/Vault、MCP 不适合 IDE 富会话）、第 4 站（Harness 过时律）、第 5 站（Reactive/Proactive 双路）、第 6 站（乐观并行护栏）、第 7 站（Capability→Regression）、第 8 站（三层运行时）；`examples/03-context-and-tools/`；`agent/evals/run_checks.py`；AC-11…AC-13 | S176–S181；台账 B10；`stations/04_loop_harness/repro/harness_self_edit.py`、`config_assembly.py`、`stations/07_eval_evidence/repro/paired_reuse_ledger.py` | 用户态 harness 对账项明示不在本仓（CHANGELOG L58） |
| 五篇文章（12-30） | 四条共识 + 三条反证；纠偏 2 处 + 版本差 1 处（L40S 362.05 TFLOPS、OTel semconv 迁仓、BenchBench 两版） | 第 7 站 §12「可观测性三件套」；第 4 站 §8「成本四漏点」；第 2 站 §10「KV Cache 账与内存墙」；第 8 站 §5「领域后训练」；第 0 站词汇迁徙注记；词典 272→280（L0-31…L0-36、L8-35、L8-36） | L100–L109 条目列出的站节号；`docs/known_uncertainties.md` R17 | 无（P0+P1+P2 已落） |
| GeneLoop × 罗平（12-31） | 效率自进化配对复用；6 处口径纠偏（总 Token ≠ 执行 Token、10 万小时属 KAI Halo 等） | 第 4 站 §13「Harness 会过时，自修改必须过独立验证」、第 7 站 §14「配对复用评测与毕业漏斗」、第 3/5/8/9 站增补、`human/01-concepts/05`；复现 `paired_reuse_ledger.py` | S182–S186；台账 B12；`research/geneloop_luoping_1231/`（52 条证据、56 行回源） | 用户态 harness 对账项留调研包 |
| 京东配置化（12-31） | 五问题→五部件；四层 runtime/sandbox/spec/governance；4 处纠偏（Anthropc 拼写、灵境 Agent 同名不同物、JoyAgent SDK 名、宽口径） | 第 4 站 §12「配置即架构」；Agent 契约（credentialRef、覆写白名单、沙箱≠隔离）；复现 `config_assembly.py`（失败回滚保留 `active_hash`） | S187–S189；台账 B13；`research/jd_config_harness_1231/`（40 条证据） | 无 |
| 47 篇概念补全（12-31） | 18 条回源纠偏（剔除"工具优化缩短 40%"等二手讹传）；跨篇张力 | `docs/agent-concepts-deep-dive.md`（41 章 + 4 节防注入 + 选型表 + 6 组复算 + 32 术语）；词典深化 87 条；图谱 60/141；速记卡 28；十站各增「外部一手补充」 | S129–S175；台账 B9；`research/agent_concepts_1231/`（49 条证据） | 无 |

### 3.2 未闭环：12-23/12-24 七个包的"可借清单"（待落地）

以下状态用 `git grep -l -F` 在 `stations/ human/ agent/ examples/` 检索关键词判定：**0 命中 = 未见落地**（可能换了措辞，需人工复核后再判）。落点与引用为建议。

| # | 可借机制 | 应落点 | 执行时引用 | 现状（关键词） |
|---|---|---|---|---|
| U1 | 同模型换 Harness 收益 +10.99 pp；成本双轨（缓存命中 93.7–99.4%） | 第 4 站 §8 成本/§12 配置；词条"缓存命中" | `research/deltascience_v11_1224/调研报告_DeltaScience_v1.1.md` §8「可借清单」 | "10.99"="换 Harness"="成本双轨" 0 命中 |
| U2 | 第 7 站 §10 缺科学评测实例：Harbor 题包目录约定、pass^k、按题 CI | 第 7 站 §10 课例池 + 词条"Harbor" | 同上 §8；`research/qoder_video_agent_1224/…` §6（配套） | "DeltaScience" 仅 docs 命中，站点 0 |
| U3 | 分数带 n 与 95%CI；分差<CI 不下"领先"；重复判定 + 位置对照；评委可靠性三读数；"并列/都不合格"出口；读榜先读 harness 三件套 | 第 7 站评测章 + `agent/capabilities/reasoning.md` | `research/dots_lifearena_lifeworld_1224/调研报告_Dots_LifeArena与LifeWorld.md` §9 | "置信区间" 3 文件、"留出集" 7 文件（部分已落）；"重复判定" "95%CI" 0 命中 |
| U4 | judge 自偏好检查（70.8% vs 72.7%）；验收脚本与被测分离；超时先核对状态；续跑先盘点 | 第 7 站 §10 / 第 4 站 / `agent/protocols/error-handling.md` | `research/qoder_video_agent_1224/…` §6 | "自偏好" 1 文件（部分）；"超时先核对状态" 待核 |
| U5 | 用户态 harness 四招：错误给"可选路径/可用项"；坏轮检测与回滚（半截意图单）；显式审批返回体 + 拒绝原因；每轮打印轮次/工具行 | `agent/protocols/io-schema.md`（审批返回体）、`agent/protocols/error-handling.md`、第 4 站 | `research/agent_harness_minimal_1224/调研报告_从0到1手搓AgentHarness.md` §7 | "坏轮" 3 文件（部分）；"审批返回" 0 命中 |
| U6 | 子代理只给 scope + 回报带验收断言；技能正文按需读（catalog 只留名称+一行+路径）；重复调用指纹两级告警（≥2 提示、≥3 停止）；上下文冻结快照 + 预算；交付装配快照（tag/RULES 哈希/工具 manifest/skills 哈希）；环境清洗 + 网络审批 | 第 6 站（子代理）、第 4 站（上下文）、`agent/evals/`（指纹）、`evidence/`（装配快照） | `research/agent_frameworks_top10_1224/…` §5（P0 子代理、P0 技能按需、P1 指纹、P1 快照、P2 装配、P2 环境） | "重复调用指纹" 0；"冻结快照" 0；"装配快照" 0；"技能"渐进披露已有概念节点（部分） |
| U7 | P0 最小语义卡；删除前链接枚举写进运维规程；P1 留出集隔离 + 字符预算；定时任务幂等（业务日期+任务号）；P1 B-70 双轨验收表；P2 常驻录制式性能证据；P2 事实修正库 | 第 7 站（留出集/验收表）、第 3 站（定时幂等）、运维规程、`evidence/`（性能证据常驻） | `research/agent_practices_1223/调研报告_Agent工程实践11篇.md` §5 | "语义卡" 0；"业务日期" 0；"事实修正" 0；"留出集" 7（留出集思路已部分入文） |
| U8 | P0 技能卡字段消融（离线）；P0 问答每请求分项计时；P1 留出集分轨（可答 vs 应拒答）；专用化代价账；场景分区预算 + 双轨打分；生成补盲四条件；P2 数字答案口径中间层；3D 场景性能/体积基线 | 第 4/7 站、评测方案、场景工程（外部） | `research/foundation_spatial_1223/…` §5 | "字段消融" 0；"分轨" 0；"应拒答" 0；"分项计时" 0 |
| U9 | 四条长期机制：准入闸门（自动加载指令须登记+预算）、数字承诺由数据生成或对账、失败转测试、常态用使用证据/重争议才盲法 | 本仓门禁（应升为检查 C-4） | `research/agent_surface_and_rea/…` §5 | 前 3 条已被后续事件证明是痛点（§5 RC-2/RC-3） |

### 3.3 01-01 新产出（研究 / 评审 / 设计）的落地映射

| 产出 | 核心结论 | 应落到 | 执行时引用 | 现状 |
|---|---|---|---|---|
| 竞品分析 | 赛道饱和，唯一空位"低门槛×高严格度"；30 天只做首屏自证/前测入口/对照页/教学包/Agent 入口；不补 G2–G5 | PRD R1–R13；README 首屏（P0-1…P0-4） | `research/competitive_analysis_2027-01/竞品分析报告.md` §六、§七（P0-1…P2-4 + 负面清单） | 待执行（P0 无依赖） |
| 产品立项提案 | 三条产品线（可验证的第二关 / 离线教学包 / Agent 可读教材）；30 天 OKR；5 条风险；**5 项决策请求** | 立项拍板；README、`docs/teaching-pack.md`、`eval/` | `research/product_proposal_2027-01/product-proposal.md` §5.1、§7 | 待拍板（D1–D5，§9.2） |
| PRD v0.1 | R1–R13 分三窗口；原语只用"直接提示词 + 静态文档 + 确定性脚本"；**15 条待确认**；两个先拍板冲突（README 只余 426 B；v1.1.0 tag 冲突） | R1–R4 → README 首屏；R5–R8 → 前测 CTA/对照页/教学包/Agent 入口；R10–R12 → Release/种子 issue/月度复盘 | `research/prd_2027-01/PRD_30天冷启动与验收层.md` §0、§4、§7.1、§9（Q1–Q15） | 待拍板 + 待执行 |
| 架构评审 | 三缝隙：①工作台未纳门禁 ②工作站双注册表双渲染 ③构建链隐式非原子；5 ADR（001/004/005 保留，002/003 提案）；9 待确认 Q1–Q9；8 风险 | ADR-002 注册表数据化→单渲染核心；ADR-003 `check_workbench` + `build_all.py` + `build_index.main` 只写 index；非目标写死 | `docs/audits/2027-01-01-architecture-review.md` §4（F-01…F-07）、§7（ADR-001…005）、§8（风险与缓解）、§9（Q1–Q9） | 提案未落（P1–P2，§9） |
| 性能方案调研 | 两段走：先改写法（已做），再拆结构（需拍板）；8 条待验证假设 H1–H8；不推荐换框架/单线程 | H2/H7 已由首轮验证；H1/H3/H4/H5/H6/H8 未闭环（H3 已证伪） | `docs/audits/2027-01-01-perf-solution-research.md` §1、§6（H1–H8、判定标准） | P0 已落（部分采纳）；P1/P2 未落 |
| 性能基线报告 | studio 采纳（p95 515.7→9.0 ms）；index/workbench 判"部分采纳"（墙钟 −1.3% 未达阈值）；回退点与基线 sha1 | 已改 8 个文件 + `tools/perf_bench.py`；下一步 P1（B2/C2/IntersectionObserver）、P2（拆文件需拍板） | 同目录 `2027-01-01-performance-baseline-and-optimization.md` §1、§2（回退点）、§6、§8、§9 | 已落地；P1/P2 见 §3.4 L16–L18 |
| 摄取链路审计 | P0–P4 PASS、P5–P8 FAIL："契约与门禁扎实，编排与可观测缺位"；7 风险；三步演进（<20 行 / 半天 / 1 天） | 第 1 步：`run_tool` 接 3 个闲置校验器；第 2 步：`tools/build_all.py` + `evidence/build_manifest.json` + `--check` + 原子写 + CI；第 3 步：intake 语义规则、B6-28、24 个 NOTE 回填、链接 latest、workbench 新鲜度 | `docs/audits/ingestion_pipeline_20270101/README.md` §2（风险点）、§3（三步演进）、§4（验证） | 未落（P1） |
| 评测体系设计 v1（42 KB） | 指标/评分/人工复核/灰度/回归；红线 R1–R7 | 全文在 `.ctx/agent-eval-system/`（未跟踪）；R1–R7 已实现为 `redline_gate.py` | `.ctx/agent-eval-system/Agent契约评测体系设计_v1.md` §4.2、§9.3 | **依据未入仓**（P0，L06） |
| 红线门禁 | v2 判定器；38 夹具/41 变异体；接入 validate/CI/check_repro/io-schema/AGENTS；边界 4 条 | 已落 `agent/evals/redline_gate.py`、`redline-fixtures.jsonl`、`evidence/agent_eval/redline_gate/` | `docs/audits/2027-01-01-redline-gate.md` §1–§7（§3 前后对照、§6 边界） | 已落地；未在真实模型输出上跑过 |
| QA 基线 | `conditional_go`（HEAD 冻结快照）；26 用例 20 通过/1 失败/5 未执行；BUG-GATE-001；9 条放行条件 | 提交前修 BUG-GATE-001；发布前补 5 个未执行用例；`qa-results/` 需登记非内嵌 | `qa-results/llm-agent-big-study-baseline/LLM Agent Big Study-QA测试方案与报告.md` §六（缺陷）、§八（准出） | 未闭环 |

### 3.4 串联后的可落地清单（Backlog）

> 验收断言均可执行；证据列给出复现/查看入口。P0=下次提交前，P1=本周，P2=之后。

| ID | 动作 | 类型 | 落点 | 执行时引用 | 验收断言 | 优先 |
|---|---|---|---|---|---|---|
| L01 | 分 5 个逻辑提交收口 01-01 成果：perf / redline / docs+research / qa / 每日拓展；每笔提交前 `validate` exit 0 | 流程 | git 提交 | QA 报告"放行条件"；`CHANGELOG.md` 01-01 4 条 | `git status` 干净；`validate` exit 0 | P0 |
| L02 | QA 报告登记为非内嵌归档：`tools/build_index.py` 的 `NON_EMBEDDED_PREFIXES` 增 `qa-results/`（§13 已完成） | 代码 | `tools/build_index.py` | 本报告 §2.3；`audit_agent_surface --check` 报错原文 | `audit_agent_surface --check` 的 errors 为空 | P0 |
| L03 | 每日认知拓展新文脱敏：内部项目专名改代称（2 个专名 4 处：L35、L37、L75×2；检查器单文件只报首处 L35）（§13 已完成） | 文档 | `docs/每日认知拓展/2027-01-01_孔多塞陪审团定理.md` | §2.3；`repo_hygiene_check` 输出 | hygiene exit 0、validate exit 0 | P0 |
| L04 | 提交前留"错误集合 diff"：保存 `validate` 的 errors 列表前后对照（本报告已示范） | 流程 | `.ctx/<task>/validate_before\|after.txt` | §2.3；§11 复现命令 | 新增错误数 = 0 | P0 |
| L05 | 预算政策：≥90% 告警；上调须 ①先压缩/移出 ②用户同意 ③CHANGELOG 写"为何不能压缩" | 规则 | `tools/audit_agent_surface.py` 头部注释 + CHANGELOG 模板 | §0-4；§5 RC-3；§8 PR-2 | 新预算变更记录含三要素；`audit` 输出 `headroom_ratio` | P0 |
| L06 | 红线依据文档迁入仓库：`.ctx/agent-eval-system/Agent契约评测体系设计_v1.md` → `docs/audits/2027-01-01-agent-eval-design.md`；redline 报告引用改为仓库路径 | 文档 | `docs/audits/`；`2027-01-01-redline-gate.md` §依据 | §4.2 B12 | 干净 clone 可读依据；无 `.ctx/` 依赖告警 | P0 |
| L07 | 性能基准/PoC 脚本迁入：`.ctx/perf_20270101/bench_*.py`（约 30 个）→ `tools/perf/`；报告引用改为仓内路径 | 代码 | `tools/perf/`；`tools/perf_bench.py` | 性能报告"证据"节 | 仓内可重跑至少 3 个主基准（HTTP、browser2、api_counts） | P1 |
| L08 | `tools/build_all.py` + `evidence/build_manifest.json`（产物+输入 sha256）+ `--check` + tmp+`os.replace`；CI 改 `build_all --check`；`build_index.main` 只写 index | 代码 | `tools/build_all.py`、`tools/build_index.py`、`.github/workflows/validate.yml` | 摄取审计 §3 第 2 步；架构评审 F-03/ADR-003 | 改任一输入不重建 → `--check` 红；全量构建后 `--check` 绿 | P1 |
| L09 | 三个闲置校验器进 `run_tool`/CI：`concept_lexicon_check`、`concept_expansion_check`、`run_audit` | 代码 | `tools/run_checks.py` 或 workflow | 摄取审计 §3 第 1 步（"<20 行"） | 改词典一字 → 门禁红 | P1 |
| L10 | workbench 新鲜度门禁：`check_workbench` 或 `build_all --check` 覆盖 `workbench.html` | 代码 | `tools/` / CI | 架构评审 F-01、ADR-003；摄取审计风险 ④ | 改 `studio/data_*.py` 不重建 → 红 | P1 |
| L11 | 工作台纳入常规门禁：validate/audit/hygiene 至少出现 `studio/`、`workbench.html` 的路径与预算核对 | 代码 | `tools/validate_platform.py`、`tools/audit_agent_surface.py` | 架构评审 F-01 | 删/改坏 `workbench.html` → 红 | P1 |
| L12 | 数字承诺扩面：README"20/20"改为从 `evidence/repro_runs.json` 取数或改"21/21"；`check_claims` 增 repro/内嵌数/术语数 | 代码 | `README.md`；`tools/audit_agent_surface.py` | §4.1 B08；`agent_surface_report` claims=11 | 改 repro 数不同步 → 红 | P1 |
| L13 | 经验沉淀门禁：`exp` 拒绝四节全空；清理 9 个 `.md.md` 与 1 组重名；空壳率进周报 | 流程 | 外部 harness 的 exp/校验脚本 + 经验库 | §4.2 B11；§5 RC-5 | 新写入记录正文 ≥1 行/节；`.md.md` = 0 | P1 |
| L14 | 多会话协议进 playbook：单写者/分支隔离；写前 resync；提交前回绿；共享账本只追加并带 task 标识 | 规则 | `prompt_lab/intake_playbook.md` 或 `docs/` 新页（AGENTS 仅余 141 B，勿塞） | §5 RC-1；QA 时间线；`.ctx/intent.md` | playbook 有章节且被 `docs/README.md` 指向 | P1 |
| L15 | 摄取审计第 3 步：intake_check 语义规则（`dedupe_of` 目标存在、title 非空 B6-28、血缘 NOTE 回填/豁免）、链接快照 latest、workbench 新鲜度 | 代码 | `tools/intake_check.py`、`prompt_lab/batches/` | 摄取审计 §2 风险 ③④、§3 第 3 步 | 三条坏样本各自红；现台账 0 错误 | P1 |
| L16 | `content-visibility`（B2）：先写验收（`offsetHeight` 误差<5%、锚点≤1 行、页内搜索可用），不过不落 | 代码/实验 | `tools/index_template/style.css`、`app.js` | 性能方案 H3；性能基线"下一步 P1" | 三项断言全过才合入 | P1 |
| L17 | `ARCHS` 惰性解析小实验（C2）：先试 `<script type="application/json">` + 懒 `JSON.parse`，再决定是否拆分 | 实验 | `workbench.html` 生成路径 | 性能方案 §6 P1 C2；H7 | 冷载长任务 <250 ms 才采纳 | P1 |
| L18 | `updateScrollUi` 真机 trace（H4）：有头 Chrome 录 Performance；JS<20% 则事件降级为卫生项 | 实验 | `tools/index_template/app.js` | 性能方案 H4 | 记录 trace 结论与数值 | P1 |
| L19 | 旧探针替换：`.ctx/audit/e2e_first_user.py` 选择器过期（基线即失败），改为可复现 smoke（DOM 指纹/功能计数/减动效）入仓 | 代码 | `tools/smoke_*.py` 或 `agent/evals/` | 性能基线"范围与边界"；QA 未执行 TC-READER-001/002 | 新脚本 exit 0；旧探针删除或标注归档 | P1 |
| L20 | 红线 gate 边界夹具增补：R4 占位赋值误伤、R2 URL 路径、R6 子句前缀重复、R7 缺轨迹 | 代码/测试 | `agent/evals/redline-fixtures.jsonl`、`redline_gate.py` | redline 报告 §6；本报告 §8.2 C-7 | 新增 4 类边界夹具全过，现有 38 夹具不回归 | P1 |
| L21 | ADR-002 第一步：工作站注册表数据化（`studio/archs.json`），先无行为变化；第二步再合渲染核心 | 代码 | `studio/app.py`、`studio/build_workbench.py`、`studio/static/station.js` | 架构评审 F-02、ADR-002、Q1/Q2/Q6 | 21 站深链/接口响应逐字节一致；双份 ARCHS 消失 | P2 |
| L22 | CRLF 重归一化：仓库本地 `core.autocrlf=false`；`git add --renormalize .`；`git status` 不再有 42 个幻影 M | 环境 | `.gitattributes`（已有）+ 本地 git 配置 | §4.1 B09；CHANGELOG L240 | `git status --porcelain` 无零差异条目 | P2 |
| L23 | 备份 tag 保留策略：发布后清理 7 天前的 `backup-*`；新文件回退用目录快照（`backup create` 不保护未跟踪文件） | 流程 | harness backup；tag 列表 | §4.4；`tools/backup.py` L52 | tag 总数 ≤ 发布 tag + 10 | P2 |
| L24 | 30 天冷启动执行（R1–R4 首批）：README 首屏自证、60 秒自证、适合谁双栏、导学表；对外动作等拍板 | 内容 | `README.md`（≤16,384 B）、`docs/`、`eval/` | PRD §3 E1、Q1/Q13/Q14；竞品 §七 P0 | R1–R4 各自验收断言（PRD §7.1） | P2（待 D 决策） |
| L25 | `.ctx` 过程目录治理：37 个历史目录中 >7 天且无在途任务的归档；保留 `.ctx/raw`、当前任务目录 | 清理 | `.ctx/` | §7.3 | 目录数 <15；无在途引用 | P2 |

## 4. 问题台账：Bug、返工、回滚、重复修改

### 4.1 Bug / 缺陷

| ID | 日期 | 现象 | 根因 | 处置 | 证据 | 状态 |
|---|---|---|---|---|---|---|
| B01 | 12-31 | 打开文档正文空白（右侧 TOC 正常） | 打开时对 `.rd-article` 播 `opacity:0→1` 动画，后台节流/主线程阻塞时动画时钟停住 | 移除动画与同类浮现 | CHANGELOG L79 | 已修 |
| B02 | 12-22 | 左栏目录高亮错列、双高亮、简称与 h2 不一致 | 目录索引与正文不对齐 | `check_toc.py` 回归 12/12 | CHANGELOG L250–L255 | 已修 |
| B03 | 01-01 | 红线判定 v1 对 5 个探测样例判对 0/5（4 假阴性 + 1 假阳性） | 纯词表匹配，无语境/否定/结构断言 | v2：结构断言 + R1–R7 + 否定窗口；38 夹具 + 41 变异体 | `docs/audits/2027-01-01-redline-gate.md`；`evidence/agent_eval/redline_gate/` | 已修 |
| B04 | 12-31 / 01-01 | 公开门禁红：内嵌文案出现 `research/…` 路径、讲义出现脚本名、报告/JSON 出现本机绝对路径（4 轮） | 公开文案手写内部路径；`AUX_LABELS` 未覆盖新文件名 | 文案脱敏 + `public_text.py` 补标签 + 档案改写相对路径 | QA 报告 §五；CHANGELOG L8 | 已修（01:21） |
| B05 | 01-01 | `index.html` 陈旧导致 validate 红：chars 1,527,710→1,528,775 | 并行会话改文档未重建 index | 重建 | QA 报告 §五 | 已修（13:08 后 1,533,770） |
| B06 | 01-01 → 17:18 快照 | **BUG-GATE-001**：工作树门禁红（3 条） | 未跟踪 QA 报告未登记非内嵌；每日认知拓展新文专名（实际 2 词 4 处） | 已修（§13：`qa-results/` 登记 + 4 处脱敏 + 重建） | §2.3；QA 报告 §六；§13 | **closed（17:5x）** |
| B07 | 01-01 → 至今 | README 写"20/20 个复现脚本"，`evidence/repro_runs.json` 实际 21 项（新增 `clean_context_review`） | 手写数字未由数据生成；`claim_checks` 未覆盖 repro 数 | 未修 | `README.md` L147；`evidence/repro_runs.json` `all_pass=true`，21 键 | **open** |
| B08 | 12-22 → 至今 | 42 个 `evidence/runs/*.txt` 在 `git status` 显示 M，`git diff --numstat` 无数值差异；每次 diff 刷 42 行警告 | 全局 `core.autocrlf=true` 与 12-22 才加的 `.gitattributes` eol=lf 冲突；旧检出与新写入为 CRLF | 未修 | §2.3；`git status --porcelain` 与 `git diff --name-only` 计数差 | **open** |
| B09 | 01-01 → 至今 | `.ctx/intent.md` 被 6 个会话改写；`.ctx/state.md` 停在 12-31 的京东调研；`meta.json` 说 done（13:12） | 共享账本无锁、无 task 标识 | 未修 | `.ctx/intent.md` 变更记录尾 7 行；`.ctx/state.md` | **open** |
| B10 | 01-01 → 至今 | 经验库 149 条中 110 条正文近空（harness 侧 150 条中 113 条）；9 个 `.md.md`；1 组重名 | `exp` 只写了摘要字段；文件名未规范化 | 未修 | §5 统计（去标题/空白后 <40 字符） | **open** |
| B11 | 01-01 → 至今 | 红线/性能报告引用的设计文档与 30+ 基准脚本在 `.ctx`（未跟踪） | 草稿与依据混放，未在收尾时迁入 | 未修 | §3.3；`.ctx/agent-eval-system/`、`.ctx/perf_20270101/` | **open** |
| B12 | 01-01 → 至今 | 旧端到端探针 `.ctx/audit/e2e_first_user.py` 选择器过期，基线也失败 | DOM 改版后未同步 | 未修（QA 记为未执行） | 性能基线 §9；QA 报告 §五（未执行用例） | **open** |
| B13 | 12-24 → 至今 | 台账数字漂移多次：证据条数 52→49、调研抽取 59→60、内嵌 82↔83、复现 20↔21、hero 数字同步 | 多处手写同源数字 | 修过 4 次（每次 4–5 文件） | CHANGELOG L53、L73；§4.2 | 反复出现 |
| B14 | 01-01 → 至今 | 预算触顶：写入前 3,076,716/3,200,000（96.1%），写入本报告后 3,155,068/3,200,000（98.6%，余 44,932 B）；AGENTS 1,907/2,048（93.1%） | 10 次"按惯例"上调；AGENTS 每次加规则都要替换 | 未修 | §0-4；§2.2 | **open** |
| B15 | 01-01 01:16 | `commands.jsonl` 一条 `python -X utf8 …` 调用 rc=127，且把两条命令串成一个参数 | 裸 `python` 不是期望解释器；参数拼接错误 | 之后改回完整解释器路径 | `.ctx/commands.jsonl` 01-01 01:16 行 | 已修 |

### 4.2 返工与重复修改（可数的模式）

| 模式 | 次数 / 量 | 代表证据 | 代价 |
|---|---|---|---|
| Markdown 预算上调 | 1.41→1.46→1.54→1.92→2.00→2.10→2.12→2.18→2.80→2.95→3.20 MB（10 次，+127%）；`docs/sources.md` 2 次 | CHANGELOG L58/L75/L89/L97/L115/L121/L137/L147/L153 等 | 每次一轮 CHANGELOG + 重建 + 门禁；约束信号被稀释 |
| 生成物重建 | `index.html` 19 次、`CHANGELOG.md` 18 次、`app.js` 12 次、`README.md` 12 次、`body.html` 11 次、`style.css` 11 次、`build_index.py` 10 次、`agent_surface_report.json` 9 次、`validate_platform.py` 7 次、`public_text.py` 7 次（12-22 起 25 提交） | `git log --name-only` 统计 | 高频文件两两互相触发；小改动也要全链重建 |
| 公开文案脱敏 | 同一晚 4 轮（12-31 → 01-01 01:13） | B04/B05；QA 时间线 | 每轮 validate 33.5 s + 定位 |
| 新文件名补 `AUX_LABELS` | 3 次提交、按包追加 | `git log -G AUX_LABELS -- tools/public_text.py` | 每个新调研包固定返工一步 |
| 数字口径同步 | 每个新包一次：README、hero、docs、CHANGELOG、index 同改 | B07/B13 | 手工多源；出现漂移 |
| 红线判定器重写 | v1→v2（1 天内） | B03 | 一次完整重做 + 夹具 38 + 变异 41 |
| 架构工作台晚接入 | 12-31 收口时才进验证循环（F-01） | 架构评审 F-01；CHANGELOG L45/L58 | 21 项注册表与渲染未受门禁保护至今 |
| 历史重写 + 强推 | 12-24 两次授权、1 次执行（清理历史截图） | `.ctx/intent.md` 22:39/23:18 记录；经验 `llm-agent-history-rewrite-cache-purge-1224` | 需清缓存；外部引用可能失效 |

### 4.3 回滚

- **【事实】近 11 天没有显式代码回滚提交**（`git log --grep` 对 revert/回滚/回退/撤销 仅命中初始化回退点与一条含"回滚快照"语义的提交）。实际采用"预防性回退点 + 方案否决"，不是"出事再回滚"。
- **【事实】预防性回退点**：72 个 tag 中 41 个 `backup-*`（01-01 一天 8 个：00:44、00:48、00:55、00:58、01:03、01:10、12:55、17:18），命名不统一（如 `backup-20270101-004858-6`、缺秒的 `0058`）。
- **【事实】方案级否决/回退 4 例**：`content-visibility` PoC（布局 766→7.5 ms，但高度缩水 29–77%）被否；文件拆分 B3/B4（破单文件离线承诺）需拍板；Flask/Waitress 与单线程 HTTPServer 不推荐；12-22 删除搜索 110 ms 防抖等"为已不存在问题引入"的代码。
- **【事实】回滚能力缺口**：`tools/backup.py` 的 git 回退点取 `git stash create`（`--untracked-files=no`），实测 tag `backup-20270101-125506-redline-gate` 内**没有任何 01-01 新文件**；恢复命令只 `git checkout <tag> -- .`（未跟踪文件不动）。→ 19 组新文件（含全部 01-01 报告与新代码）零保护。
- **【推断】代价**：一旦误删/覆盖新文件（如 `.ctx` 被清、新报告被并行写入覆盖），无回退手段；tag 数量本身也成为噪声（41/72）。

### 4.4 卡顿点（实测耗时 + 结构性等待）

| 卡顿点 | 量化 | 证据 | 优化方向 |
|---|---|---|---|
| 全量门禁慢 | validate 33.5 s（含 audit 13.7 s）、hygiene 2.5 s → 一轮 ≥50 s；QA 那晚至少 6 轮复跑 | 本轮计时；QA 报告 §五 | `build_all --check` 一次给出摘要；audit 结果缓存；错误信息摘要化 |
| 错误不可读 | `validate` 把子校验整段 JSON 塞进 1 条 error（"agent surface audit failed: {…}"），需人工翻 | §2.3 实跑输出 | 子校验输出 1 行摘要 + 路径；详情入 `.ctx` |
| 预算触顶→改预算→重建 | 每次新增文档都要动 `audit_agent_surface.py` + CHANGELOG + 重建（10 次） | §4.2 | 先修 `build_all` 与归档规则；预算与"新增内容"解耦（按内嵌集计） |
| 多会话抢写 | 01-01 一天 6 次换目标、4 次红绿摇摆、42 个幻影脏文件 | `.ctx/intent.md`；QA 时间线；`git status` | 单写者/分支隔离；本地 `core.autocrlf=false` + 重归一化 |
| 经验检索噪声 | 150 条中 113 条空壳（75%）；INDEX 约 60 KB 列出 150 个名字 | §5 统计 | 空壳拒写 + 补全/合并 + INDEX 分层 |
| 依据在 `.ctx` | 干净 clone 无法复现红线依据与 30+ 基准 | §3.3；B11 | L06/L07 迁入 |

## 5. 共同根因分析

> 把 4 个问题域（门禁、返工、回滚、沉淀）的所有条目归并后剩 7 条根因；每条都给出"若早做会拦住什么"。

- **RC-1 单写者缺失【事实】**：`.ctx`/工作树/CHANGELOG/index 被并发写；intent 6 次换目标、QA 红绿 4 次、并行 70+ 改动；→ 拦住 B05/B06/B09 与半数脱敏返工。
- **RC-2 手工镜像多处真源【事实】**：数字散落 README/hero/docs/CHANGELOG/index/audit info；工作站双注册表、双渲染；`AUX_LABELS`/`body.html`/`check_repro_offline.SPECS` 手写；证据 B07/B13、F-02/F-06；→ 拦住 B04/B07/B13。
- **RC-3 约束靠惯例而非阈值+裁决【事实】**：预算"按惯例"上调 13 处；"错误类别不变"被当可接受；redline 只 info；→ 拦住 B14、预算失控、长期红灯。
- **RC-4 依据/过程资产放未跟踪 `.ctx`【事实】**：评测设计 42 KB、30+ 基准/PoC、`build_glossary --merge` 依赖、旧探针；证据 §3.3、F-07、B11/B12；→ 拦住复现断点与旧依据误导。
- **RC-5 经验只留摘要、未回流规则/检查【事实】**：150 条中 113 空壳、9 个 `.md.md`；多条关键教训下一会话又踩；证据 §4.4；→ 拦住 B04 四轮、B08、B12。
- **RC-6 读数口径未固化【事实+推断】**：满载/轻载差 2–3 倍、墙钟 −1.3% 在噪声内、两次重建数字混对比；预注册/交替/指纹只在报告里；→ 拦住把噪声当收益。
- **RC-7 Windows 环境债【事实】**：`autocrlf=true` × eol=lf 产生 42 幻影 M；裸 `python` rc=127 与含空格路径问题；→ 拦住 B08/B15 与路径纪律复述。

## 6. 影响评估（效果 → 后续反应 → 对其他面 → 复杂度/维护成本）

| 改动 | 已验证效果【事实】 | 推断的后续反应【推断】 | 对其他模块/文档/用户/Agent 行为的影响 | 复杂度 / 长期维护成本 | 未验证 / 风险 |
|---|---|---|---|---|---|
| studio：8 worker 池 + keep-alive + NODELAY + ETag/304 + mtime 缓存 + `max-age=600` | 9 路由合计 10.13→5.81 ms（−44%）；24×8 p95 515.7→9.0 ms；304 生效；响应逐字节一致；新建连接 −9% | 本机单用户是常态，池化收益主要是消除尾部；`max-age=600` 让 `/static/*` 改后最多 10 分钟不刷新（开发预览场景易困惑） | 作者/Agent 在 studio 里调样式时可能看到旧 JS；并发 12 连接（两窗）时 8 worker 被空闲 keep-alive 占满至 8 s 超时——**推断**需实测 | 代码 +65 行，无新增依赖；线程安全（共享 `_FILE_CACHE` 读写字典原子） | 未测"空闲 keep-alive 连接数 >8"的饥饿；未测多浏览器兼容；建议 `--no-cache` 开关或改 `no-cache` 只做协商 |
| index 初始化：`renderPrompts` 快路径、scrollSpy rAF、deferFit、setSkin、vibeReveal 批量 | LayoutCount 71→32；Nodes 9935→9094；rect 110/108.3 ms→43/3.9 ms；4× 节流 EvaluateScript −96.8 ms；DOM 指纹与功能计数一致；轻载墙钟 −1.3% 判"部分采纳" | 逻辑路径未变但调用时机变了（rAF 延后、fit 延迟）；对首屏可感知提升有限（轻载 ≈22% 的固有布局成本） | 阅读器/概念图交互无可观察差异（指纹+减动效探针过）；后续改 `app.js` 需保留延迟 fit 不变量 | 同文件复杂度略增（3,113 行最大单体）；无新文件 | 未真机 trace（H4）；未达预登记 rect<30；4 对样本 |
| workbench：textWidth Map + renderArchTabs 一次 + 事件委托 + switchArch 单次布局 | measureText 55→30 次、font 赋值 55→23；4× 节流 820.7→790.8 ms（−3.6%，4 对同向） | 缓存 2 万上限清空无明显代价；文本宽度缓存依赖 `font` 字符串与字体加载时序 | 对 21 站渲染无可见变化（指纹 6a29c726c9cb0848 一致）；改 `graph_core.js` 需同时更新 `station.js` 与 `STATIC_JS_TEMPLATE` 双份 | 双份渲染仍在（ADR-002 未做） | 冷字体塑形（51.6→51.1 ms）几乎没降；未做 ARCHS 惰性（H7 只做了宽缓存一半） |
| 红线 gate 接入 validate/CI/check_repro/io-schema/AGENTS | 5 探测 0/5→5/5；38 夹具 + 41 变异体；validate 增 `redline_gate_exit=0`；check_repro 23 项 0 失败 | 新会话将被 AGENTS 要求"交付前跑 `redline_gate --response-file`"；词表误报会消耗维护（R4 占位误伤、R2 URL、R7 需轨迹）；词表随内容增长需维护 | Agent 行为：多一道交付前检查、回复要带 status/evidence；用户可见变化最小；AGENTS 已到 1,907 B，再加规则必须先删旧句 | 新增 2 文件（gate+夹具）；每次改 R 规则要同步 selftest 与文档三处 | 未在真实模型输出上跑过；5 探测样例是按设计附录 A 文字复原，原输出未落盘；依据文档在 `.ctx` |
| 文档索引重排 + 调研/审计移出内嵌（140→83 篇；NON_EMBEDDED_PREFIXES） | index 1.61→1.23 MB；阅读器只留学习文档；research 保留在仓库原路径 | 阅读器里不再能看到调研报告——想读要跳 GitHub；公开 lint 只管内嵌文档 → 新调研/审计文件只受历史卫生检查覆盖，专名/路径仍会被 `repo_hygiene_check` 抓到（当前 B06 即是） | 用户：阅读器更轻；Agent：`docs/README.md` 导航仍是 research 主入口 | 非内嵌清单是手工前缀表（`research/`、`docs/audits/`、`docs/每日认知拓展/`、`prompt_lab/batches/`、`prompt_lab/notes/`、`evidence/personal_runs/artifacts/` + 2 精确项）——`qa-results/` 漏在此表外 | 新目录（如 `qa-results/`）需人工记得加；`build_index` 只报"未登记"不提示该加哪里 |
| 预算上调 10 次 | 每次让新内容落地时不被挡 | 下一次接近 96% 必然再抬；读者看到"上限"失去意义 | 无用户可见影响；Agent 遇到超限先改预算而不是压缩——行为被训练成"绕闸" | 无代码成本，纯治理债 | 预算应改为"内嵌集预算"（调研/审计非内嵌已不该计入总预算却仍计入 `markdown_bytes`）——**推断**，需核 `audit_agent_surface.py` 统计口径 |
| 双轨 `human/`+`agent/`+`examples/`、`AGENTS.md` | 人轨 8 篇、Agent 轨 6 份、AC-01…AC-10→13；README 15,958/16,384 B | Agent 进入有读取顺序与失败回退；规则常驻 1,907 B 已近顶 → 新规则只能替换不能追加 | 新会话的读取顺序、编辑约定受 AGENTS 约束 | AGENTS 2048 B 是硬顶；双轨内容与十站/`eval/` 有回链需维护 | AGENTS 每次只能"替换一条"，本次建议 PR-1/PR-5 无空间写入 → 须放 docs/playbook 并在 AGENTS 指向（仍要占字节） |
| 竞品/提案/PRD/评测设计/QA 五份文档 | 产出 29 条待确认/决策（5 决策请求 + 15 Q + 9 Q） | 决策积压会拖 30 天首周：R1–R4 无依赖但卡在 Q1（README 余 426 B）与 Q3（v1.1.0 冲突）；对外动作（R9/R10）卡在 D3/D2 | 用户需要一次性拍板 10 项；Agent 可在"不拍板"范围先做 R1–R4 内容准备 | 文档本身轻；维护成本在"每条 Q 都要有默认值" | 提案的 KR 目标值（stars ≥50 等）未确认，不应写成承诺 |
| 架构工作台（21 站、`studio/` + `workbench.html`） | 21 套架构交互、深链 `#/a/<id>`、双模式双皮肤；Playwright 冒烟 0 报错 | 作为教学资产继续扩张 → 每加第 22 站要改 4 类位置（data、app.ARCHS、build_workbench.ARCHS、入口）；门禁仍未覆盖它 | 首页多区块 + 侧栏入口；阅读器之外多一个单文件产物（623 KB） | 最大单文件 `app.js` 3,113 行；21 个数据模块；双注册表双渲染 | 未纳入 validate/CI；F-01 风险 |

## 7. 历史包袱审计：有意设计 / 历史遗留 / 为已不存在的问题引入

### 7.1 有意设计（保留，勿在无新证据时动）

| 项 | 当初理由（证据） | 重评触发条件 |
|---|---|---|
| 零依赖双单文件 `index.html` + `workbench.html`（ADR-001） | 可 `file://` 离线打开、无后端、无第三方（架构评审 §7 ADR-001 Accepted） | 单文件体积突破预算或首屏劣化 |
| `library.md` 与提示词继续内嵌（ADR-004） | 离线阅读与"同源"优先（ADR-004） | 体积/首屏触发同上 |
| 调研/审计/每日拓展非内嵌（ADR-005） | 阅读器聚焦学习主线；140→83 篇（CHANGELOG L82） | 保留 |
| `AGENTS.md` 常驻规则 ≤2,048 B | 防止自动加载指令膨胀（CHANGELOG L142） | 保留；新增长规则走 playbook |
| `backup create` 前先立回退点 | RULES 第 5 条；本轮 41 个 tag | 保留机制，改保留策略（§7.3） |
| 红线 gate 做确定性拦截而非语义裁判 | 边界明示（redline 报告） | 保留；语义评测另立 |

### 7.2 历史遗留（需进一步验证后处理）

| 项 | 为何在此 | 现状 | 建议 | 验证方式 |
|---|---|---|---|---|
| 工作站双注册表（`app.py` ARCHS × `build_workbench.py` ARCHS）+ 双渲染（`station.js` vs `STATIC_JS_TEMPLATE`） | 先有 studio 本地预览、后有单文件发布，两路各自演化（F-02） | 两份各 21 项，已分叉风险 | ADR-002 两步：先数据化注册表，再评估合渲染 | 21 站在两入口的 DOM/接口逐字节对比 |
| `build_index.main` 尾部 import 执行 `build_workbench.main`（F-03） | 12-31 收口时顺手串上，保证"一次重建两个产物" | 顺序隐式、非原子、无 manifest | ADR-003：`build_all` 显式编排 + `--check` + 原子写；`build_index.main` 只写 index | 改 `studio/data_*.py` 后不重建 → 现有门禁是否红（实测：不红） |
| `build_glossary.py --merge` 读 `.ctx/concept_1224` 分片（F-07） | 12-24 一次性三源扩充用 | `.ctx` 未跟踪，干净 clone 不可复现 | 标为一次性脚本，正文注明"仅历史一次性"；或将分片归档进 `research/` | 干净目录跑 `--merge` 是否失败 |
| `.ctx` 37 个过程目录（research_1223/1224、ortho_*、readability_1224、site_fix_shots 等） | 历次任务草稿 | 仅 `agent-eval-system`、`perf_20270101` 仍被报告引用 | 先迁 L06/L07，再归档 >7 天目录 | 引用扫描 |
| 40 个 `backup-*` tag（本报告备份前；命名不统一） | RULES 第 5 条机械执行 | 与发布 tag 混在 72 个里；不保护未跟踪文件 | 保留策略（发布后清 7 天前）；未跟踪关键文件改用目录快照 | `git tag` 列表 |
| `qa-results/` 未入非内嵌清单 | QA 会话新建目录后未回填 `build_index.py` | audit 红 | L02 | `audit_agent_surface --check` |
| `prompt_lab/intake_playbook.md` 漏列 `build_glossary`、`build_repro_runs` | 构建链写在别处，playbook 未同步 | 与"五步"不一致（摄取审计风险 ①） | 在 L08 后改为引用 `build_all`；过渡期补两行 | 读 playbook 步骤对照 `build_index.py` 依赖 |
| `.ctx/state.md` 停在 12-31 | 共享账本被并发覆盖/未更新 | 与 `intent.md` 矛盾 | L14 协议：账本只追加并带 task 标识；或每会话独立文件 | 对照 `meta.updated_at` 与 `state.md` 时间 |
| `agent/evals/run_checks.py`（v1）与 `redline_gate.py`（v2）并存 | 保留 13 条 `basic-checks` 兼容 | 两套判定、两处维护 | 观察一周期；若无调用方再合 | `rg run_checks` 看谁引用 |
| 7 套 Playwright/E2E 回归在本地未跟踪目录（F-05） | 12-22 起为快而不入仓 | 换机/换会话即失 | L19 挑 1 个 smoke 入仓，其余不承诺 | 干净 clone 是否有浏览器回归 |
| 42 个 CRLF 幻影脏文件 | 12-22 前检出、12-22 才设 eol=lf；本机 autocrlf=true | `git status` 恒有 42 条 | L22 重归一化 + 仓库本地 `core.autocrlf=false` | `git status --porcelain` |

### 7.3 为已不存在的问题引入 / 可安全移除

| 项 | 当初问题 | 现在为何不成立 | 处置 |
|---|---|---|---|
| `.ctx/audit/e2e_first_user.py`（19,908 B，12-22） | 旧版 DOM `#graph .gnode` / `#docIndex .doc-group` | 12-31 概念图 DAG 重构后选择器不存在，基线即失败（性能报告已记） | 删除或移入归档；用 L19 替代 |
| 9 个 `.md.md` 经验文件 + 1 组同主题重名（`.md` 与 `.md.md` 各一份） | 早期写入把 `.md` 当标题后缀 | 命名事故，无消费方 | 删除重复/改名（L13） |
| 经验库 113/150 空壳 | 摘要式 `exp` 写入被当成完整记录 | 无正文可检索，只增噪 | 生成缺失正文或合并（L13） |
| 12-22 已删的搜索防抖/禁过渡守卫等 | 性能/焦点旧问题 | 已从代码移除（CHANGELOG L246） | 无需行动，避免回归即可 |
| 每日拓展中"因旧重写遗留的截图" | 12-24 历史改写前泄露 | 已清历史并强推 | 不重新引入（CHANGELOG L96） |
| `.ctx/audit/metrics_final.py`、`reduced_probe.py`（12-22） | 旧版指标采集 | 12-31 已由 `tools/perf_bench.py` 替代 | 移入归档或删 |

## 8. 优化与沉淀建议：规则 / 自动检查 / Skill

### 8.1 项目规则（每条：落点 + 可验收）

| 编号 | 规则（一句话） | 落点 | 验收 |
|---|---|---|---|
| PR-1 | 同一工作树同时只允许一个写者；并行任务各用独立分支/工作树；写前先 `git status` 与账本 resync | `prompt_lab/intake_playbook.md`（L14） | 发生跨会话覆盖 = 0 |
| PR-2 | 预算不是自动跟随项：≥90% 告警；上调须先压缩/移出、经用户同意、CHANGELOG 写"为何不能压缩" | `tools/audit_agent_surface.py` 头注释 + CHANGELOG 模板 | 每次上调三要素齐全 |
| PR-3 | 对外承诺数字只能由数据生成或对账（不得手写 20/20、83 篇…） | `check_claims` 扩展（C-4） | 任一数字漂移 → 红 |
| PR-4 | 报告引用的设计文档、基准脚本必须在已跟踪路径；`.ctx` 只放当天草稿，收尾迁移 | L06/L07；audit 文档模板 | 报告含 `.ctx/` 引用 → warn/红 |
| PR-5 | 先回绿再提交；不许以"错误类别不变"作为交付完成（未回绿只能开 WIP 分支/issue） | playbook | `validate` exit 0 才允许合并 |
| PR-6 | 经验四节（场景/有效动作/踩坑/下次先做什么）每节至少 1 行才允许写入；文件名不得含 `.md.md` | harness `exp` + 校验（C-8） | 新记录非空；`.md.md` = 0 |
| PR-7 | 改变"读数口径"（满载/轻载、采样轮次）必须写进报告"边界"段；同轮不可混用不同负载的绝对值 | 性能/QA 报告模板 | 报告边界段含负载值 |

### 8.2 自动化检查（按 新增/增强/修复）

| 编号 | 检查 | 拦截什么 | 实现落点 | 坏样本（必须红） |
|---|---|---|---|---|
| C-1 | `tools/preflight.py`：一屏汇总 validate/audit/hygiene/redline，errors 摘要为 1 行/条；与基线 error 集合做 diff | 长报告不可读；新错误被淹没在既有红里 | 新脚本 + CI | 人为加一条未知专名 → 摘要新条目出现 |
| C-2 | `build_all --check` + manifest（产物+输入 sha256） | 改输入不重建；构建顺序错；非原子写 | 新脚本（L08） | 改 `data_*.py` → 红 |
| C-3 | `check_workbench`（新鲜度 + 体积 + 深链存在） | 工作台静默过期（F-01） | validate 子校验或 audit | 改 ARCHS 不重建 → 红 |
| C-4 | `check_claims` 扩面：repro 数、内嵌数、术语数、图谱数全部取数断言 | 手写数字漂移（B07/B13） | `tools/audit_agent_surface.py` | 把 repro 数改 20 → 红 |
| C-5 | `check_external_refs`：docs/audits、research 报告中 `.ctx/` 引用需在白名单或标注"非仓库" | 依据外置（B11） | 新脚本 | 报告新增 `.ctx/foo` 未标注 → warn |
| C-6 | 预算余量输出 + 门槛（90% warn / 98% fail）；预算值变更须附带决策记录 | 预算静默上调 | `audit_agent_surface.py` 输出 | 预算改大但无 note → fail |
| C-7 | `redline_gate` 增边界夹具：R4 占位赋值误伤、R2 URL 路径、R6 子句前缀重复、R7 缺轨迹 | 词表回归 | `agent/evals/redline-fixtures.jsonl` | 现有 selftest 夹具 38→42 且全过 |
| C-8 | 经验库 Lint：空壳、`.md.md`、重名、front matter 必填 | 经验空转（B10） | harness 侧脚本（可只在本仓 CI 外） | 空正文记录被拒 |
| C-9 | 错误信息摘要化：子校验失败只输出"首条错误 + 总数 + 复现命令" | 可读性卡点 | `tools/validate_platform.py` | 人为破坏 `qa-results/` 登记 → 摘要 1 行 |
| C-10 | `git status` 清洁断言（`tools/repo_eol_check.py` 或 CI 前置 step） | CRLF 幻影脏（B08） | CI / pre-commit 建议 | 本机当前状态就会红（修复后转绿） |

### 8.3 Skill 建议（可写入 `SKILL.md` 的流程卡）

| 建议 | 何时用 | 正文必须包含的 3–5 条 | 落点 |
|---|---|---|---|
| S-1 调研落地对账 | 每个新调研包收口时 | ①逐条"可借清单"抽成 ID；②每条给落点 + 引用锚点（§/S 号/复现脚本）；③在 stations/human/agent/examples 做关键词 0 命中检查；④未落地项进 backlog 表并标 owner/触发 | `research/README` 或 harness skills |
| S-2 多会话工作区协议 | 检测到共享 `.ctx`/共享工作树时 | ①写前 resync + 占位；②不代改他人未跟踪文件；③提交前回绿；④交付带"错误集合 diff"；⑤备份用目录快照保护未跟踪文件 | `prompt_lab/intake_playbook.md` |
| S-3 证据先行交付（已有红线原则的流程化） | 任何"已修复/已优化"声明前 | ①前后对照（before/after JSON+命令）；②好/坏样本双向验证；③未验证项与边界段；④时间戳只作线索 | 已有 `redline_gate` + 报告模板 |
| S-4 经验沉淀质量门 | 每次 `exp` 之后 | ①四节非空；②含可复现命令/路径；③同名去重；④INDEX 更新；⑤空壳率 <10% | harness skills |
| S-5 性能 A/B 预注册 | 任何性能结论前 | ①先写阈值再测；②同会话交替；③记录负载与样本量；④未达阈值写"部分采纳"；⑤DOM 指纹/mutant 反证 | `tools/perf_bench.py` 头注释 |

## 9. 落地优先级与风险

### 9.1 排序（依赖关系写在做里）

| 级 | 项（状态） | 依赖/预计 | 风险与回退 | DoD |
|---|---|---|---|---|
| P0 | L02+L03（§13 完）→ L01 提交 | 无/~1h | 低；回退 tag 已有 | validate exit 0；5 逻辑提交；status 干净 |
| P0 | L05+L14（完成） | 无/~30m | 低；纯文档 | playbook 有章节；注释与模板就位 |
| P0 | L06（完成） | 无/~15m | 低；新文件 | 引用改仓内路径；外链告警 0 |
| P1 | L08–L11（完成） | 无/半天–1 天 | 中；21 站与 index 逐字节一致 | `build_all --check` 绿 + 3 坏样本红 |
| P1 | L12+L13+L15（完成，§14） | L08 部分/半天 | `check_claims` 暴露漂移 | claim 全过；空壳 0%；台账 0 错 |
| P1 | L07+L19+L20（完成） | 无/2–3h | 低 | 3 主基准可重跑；smoke exit 0；夹具不回归 |
| P1 | L16–L18（完成，§14） | 无/各 1–2h | H3 曾否；H4 需有头浏览器 | 每项按断言合入 |
| P2 | L21（待拍板） | Q1/Q2/Q6/1–2 天 | 双渲染合并易出视觉差 | 21 站 DOM/接口逐字节一致 |
| P2 | L22+L23+L25（完成，§14） | 无/1–2h | renormalize 改索引、内容不变 | status 无幻影；tag ≤发布+10；`.ctx` <15 目录 |
| P2 | L24（待拍板 D1–D5） | 第 1 周 | README 仅余 426 B | PRD §7.1 R1–R4 通过 |

### 9.2 需用户拍板事项汇总（来自 4 份文档的 29 条压成 10 条）

| 编号 | 问题 | 推荐默认 | 来源 |
|---|---|---|---|
| D1 | 定位句是否替换 README/Hero 主文案（品牌句作副标） | 批准 | 提案 §7-1 |
| D2 | 30 天范围冻结（不新增站、不扩 G2–G5、不做视频/证书/付费社群） | 批准 | 提案 §7-2 |
| D3 | 首发 2 渠道 + 署名 + 社区联动形式 | 第 4 周再定；先做内容 | 提案 §7-3；PRD Q7 |
| D4 | 教学包是否首推 + 是否联系非作者教师试教 | 首推；试讲标注待补 | 提案 §7-4；Q11 |
| D5 | 30 天 KR 目标值（stars ≥50 等） | 不设硬目标，只记基线 | 提案 §7-5；Q6 |
| D6 | README 只余 426 B 的装法 | README 只留最小首屏，长表下沉 docs/（不先调预算） | PRD Q1 |
| D7 | Release 版本：报告写 v1.1.0 但 tag/CITATION 已是 1.1.0 | 为既有 v1.1.0 补 Release 或升 v1.2.0 | PRD Q3 |
| D8 | 是否允许新增 `tools/build_all.py` 显式总构建（改 `build_index.main`） | 允许 | 架构 Q5 |
| D9 | 工作站是否一等产物、是否允许分两步合注册表/渲染 | 是；分两步 | 架构 Q1/Q2/Q6 |
| D10 | 预算是否接受 L05 的"上调须拍板"新规 | 接受；现阶段先按非内嵌口径重算总预算 | 本报告 §8 PR-2 |

## 10. 未验证项与边界

- **【未验证】** 红线 gate 未在真实模型输出上跑过；5 个探测样例是按设计文档附录 A 的文字复原（原输出未落盘）；未做双评/汇总；R7 需 `--trace-file`。
- **【未验证】** 性能：H1（空闲主机线程创建开销）、H4（真机 trace）、H5（词典首滚 6.9 s 是否环境伪影）、H6（拆分后首屏 gzip 200–300 KB）、H8（CDN 二次访问）均未复测；性能读数全部来自轻载（Load≈22）Windows 本机回环无头 Chromium；未做独立复核。
- **【未验证】** QA 5 项未执行：阅读器 2 项、工作台 1 项（缺浏览器自动化）、CI 1 项（无 Actions 实跑）、`evaluate_prompts` 1 项；`conditional_go` 只对 HEAD 冻结快照成立，当前工作树不满足发布门禁。
- **【复测】** 本报告写入后复跑了 `agent/evals/redline_gate.py --selftest`（exit 0：夹具 38 = 13 过 + 25 拦，探测样例 5 = 4 过 + 1 拦，变异体 41 全拦）；`check_repro_offline.py` 未单独重跑，其 21 项结果以 `validate_platform.py` 的 `repro_runs` 字段为准（写入后复测全部 pass）。
- **【未验证】** 干净 clone 下的完整构建（`build_glossary --merge` 依赖 `.ctx`；未在干净目录实测）。
- **【未验证】** GitHub 侧数据（stars/traffic/Pages）未查，竞品数字全部引自 01-01 快照报告。
- **【口径】** 本报告写入前 `markdown_bytes` 3,076,716 B（余 123,284 B）；写入本报告与 CHANGELOG 条目并重建后 3,155,068 B、174 个文件（98.6%，余 44,932 B）——L05 预算治理已属紧迫。
- **【时间戳】** 全文只用 mtime 判断"是否可能已过期"（如 `.ctx/state.md`、旧探针、`.md.md`），未用 mtime 证明任何内容有效。

## 11. 证据索引与复现命令

| 证据 | 位置 | 查看/复现 |
|---|---|---|
| 写入前门禁（17:18） | 本报告 §2.3；`.ctx/retro_20270101/validate_before.txt` | `python -X utf8 tools/validate_platform.py`；`python -X utf8 tools/audit_agent_surface.py --check`；`python -X utf8 tools/repo_hygiene_check.py` |
| 写入后实测（17:21–17:24，修复前快照） | `.ctx/retro_20270101/validate_after.txt`、`audit_after.txt`、`hygiene_after.txt` | `validate` exit 1（3 错：专名 + QA 报告未登记；`repro_runs` 全 pass、`redline_gate_exit=0`）；`audit` exit 1（174 文件/3,150,050 B/唯一错为 QA 报告）；`hygiene` exit 1（999 文件/259 链接/1 错）；`redline --selftest` exit 0（夹具 38/探测 5/变异体 41）；详见 §13 |
| 性能基线 | `docs/audits/2027-01-01-performance-baseline-and-optimization.md`；`evidence/perf/*.json`；`tools/perf_bench.py` | `python -X utf8 tools/perf_bench.py --help`（或按报告 §8 命令） |
| 红线对照 | `evidence/agent_eval/redline_gate/`；`agent/evals/redline_gate.py`；`agent/evals/redline-fixtures.jsonl` | `python -X utf8 agent/evals/redline_gate.py --selftest` |
| 架构评审 | `docs/audits/2027-01-01-architecture-review.md` | 读 §4 F-01…F-07、§7 ADR、§9 Q1–Q9 |
| 摄取审计 | `docs/audits/ingestion_pipeline_20270101/README.md` | 读 §2 风险、§3 三步 |
| 调研 | `research/*/`；`docs/README.md` 导航表 | `ls research`；`git grep -l -F "<关键词>" -- stations human agent examples` |
| QA | `qa-results/llm-agent-big-study-baseline/` | 报告 §4 时间线、§5 缺陷、§6 准出 |
| 账本 | `.ctx/intent.md`、`.ctx/state.md`、`.ctx/meta.json`、`.ctx/commands.jsonl` | `Get-Content .ctx/intent.md -Tail 20` |
| 经验库统计 | 工作区经验目录与 harness 经验目录 | 去掉标题与空白后统计正文 <40 字符的文件数（149/110、150/113） |
| 回退点与 tag | `git tag -l 'backup-*' --sort=-creatordate`；`tools/backup.py`（外部 harness） | `git tag -l 'backup-*' \| Measure-Object`；`git ls-tree -r <tag> --name-only` |
| churn 统计 | `git log --since=2026-12-22 --name-only --pretty=format:` | 分组计数（index.html 19、CHANGELOG 18…） |
| 预算历史 | `git log -p -G '"全部 Markdown 合计"' -- tools/audit_agent_surface.py` | 看 1.2M→3.2M 四段与 CHANGELOG 13 处"按惯例" |

## 12. 会话侧对账（补充）

> 补充会话侧对账：2026-12-21 22:18 建账至 2027-01-01 共 58 个会话，01-01 当天 22 个（含本会话），12-22→12-31 共 36 个（未逐读，按落盘物对账）。01-01 批次 21 个会话（不含本会话）：11 个有落盘物且已覆盖；1 个只落 `.ctx`（评测体系设计）；1 个文章落盘但建议未记；5 个有实质产出未落盘；2 个空转；1 个中断。

- 已覆盖 11 个：红线、架构评审与设计、代码库梳理/变更、技术调研、性能优化、数据摄取、QA 基线、竞品、产品提案、PRD，落盘于 `docs/audits/*`、`qa-results/`、`research/*`。
- 只落 `.ctx` 1 个：AI 评测体系设计 v1（42 KB；5 回应实测 `run_checks.py` 4 误杀 1 放行；D1–D9、G-01…G-10；v2 判定器、60 样本、`ruler_digest` 未建）。
- 文章落盘建议未记 1 个：两份认知拓展文章与联合阅读页 34 篇/34 交互（Playwright 109 项全过）；建议 eval 补评审者身份/证据来源/独立状态三组字段；`link_reachability` 改五态并保存档快照。
- 有产出未落盘 5 个：测试质量分析；durable_orchestration（24 文件、selftest 81 断言/15 场景）；付费 API 成本；产品想法 5 方案；提示词工作流骨架（据 U10–U12 与 L 清单收口）。
- 空转/中断 3 个：两个会话只收到技能卡无业务输入；ROS 检查 1 秒中断。

### 12.1 会话侧补记 Backlog（接 §3.2 的 U1–U9 编号）

| 编号 | 事项 | 落点 | 验收 | 级 |
|---|---|---|---|---|
| U10 | 测试质量分析结论落盘（GO/NO_GO 与 5 项建议） | `docs/audits/2027-01-01-test-quality.md` 或并入 QA 报告 | 文档入仓；3 条仍 open 的建议有 owner | P1（§14 完成） |
| U11 | `durable_orchestration` 从 `.ctx` 迁入 `examples/04` 或明确标注为过程稿 | `examples/04` 或 `docs/audits/` | 干净 clone 可读可跑 selftest；进入备份保护 | P1（§14 完成） |
| U12 | "仓库脚本零第三方付费 API 调用"口径声明 | README 或 `docs/audits/` | 一行可核声明 | P2（§14 完成） |
| U13 | 两篇认知拓展文章的建议进评估（eval 三组字段、`link_reachability` 五态） | `prompt_lab/`、`evidence/` 或 L 清单 | 各转成 1 条 Backlog 或字段方案 | P2（§14 完成） |
| U14 | 空转/中断会话的提示：技能卡直发需带业务输入 | playbook 或 Skill 卡 | 3 张 Skill 卡补"缺输入先追问并停"说明 | P2（§14 完成） |

---

## 13. 校验后修订记录（2027-01-01 傍晚）

- 外部交叉校验 3 处偏差复验：① `tools/` 确无 `build_site.py`，构建脚本仅在 `.ctx/每日认知拓展_private/tools/build_site.py`、联合页在兄弟项目；② U1–U9 位于 §3.2；③ 专名共 2 词 4 处（L35/L37/L75×2），两个检查器均每文件只报首处，C-11 记入建议；`redline_gate --response-file` 输入在 `.ctx/retro_20270101/response.json` 属口径说明。
- 已落盘：`tools/build_index.py` 登记 `qa-results/`（L02）；每日拓展 4 处改代称（L03）；本报告 §0-3/§12/§12.1/B06/L02/L03/§9 P0/§11 同步并加本节；CHANGELOG 置顶修复条目；重建 index/workbench。
- 当时门禁：五检全 exit 0；validate `errors=0`、`repro_runs` 21/21、`embedded_docs=83`；audit 174 文件、`agent_rule_bytes=1907`、`claim_checks=11/0`；hygiene 999 文件/259 链接/0 错；红线 38 夹具；预算见 §0-4/§2.2/§10，B06/L02/L03 关闭；L01 留待用户验收后执行。

---

## 14. P1/P2 收口执行记录（2027-01-01 晚）

| 项 | 落地 | 实测与证据 |
|---|---|---|
| L16 | `content-visibility:auto` + `.cv-force` 锚点/搜索修正（`tools/index_template/app.js`、`style.css`） | 4 篇文档高度误差 1.08–1.63%（<5%），锚点偏差 0 px，`window.find`/DOM 搜索均 true；同步渲染 4 组均大幅下降（482.7→51.9 ms 等）；`evidence/cv_acceptance.json`；复现 `python -X utf8 tools/perf/accept_cv.py` |
| L17 | `ARCHS`/`CONCEPTS` 改 `<script type="application/json">` + 懒 `JSON.parse`（`studio/build_workbench.py`） | 3 次冷载长任务 141/137/136 ms（最差 141 < 250，基线 163）；DCL 154.5/148.5/147 ms；file:// 可开、21 站；`evidence/l17_workbench_cold.json`；复现 `python -X utf8 tools/perf/accept_wb_cold.py` |
| L18 | 有头 Chromium 录 60 次滚轮 trace（`tools/perf/trace_reader_scroll.py`） | 35,518 events；JS 75.9 ms / 主线程忙 1,267.2 ms = 5.99%（<20%）→ 事件降级卫生项；`evidence/l18_scroll_trace.json` |
| L13 | 外部 harness：`exp` 四节正文必填、文件名规范化；`audit` 查 `.md.md` + 空壳率；归档摘要型空壳 | 两库 `.md.md` 均 0；归档 232 条（harness/workspace 各 116，`.ctx/archive/experience-stubs-20270101/manifest.json`）；活跃 37 条空壳 0/37（0.0%）；`audit lint` exit 0、`selftest` 42 checks exit 0；`evidence/l13_experience_gate.json` |
| U10/U12 | `docs/audits/2027-01-01-test-quality.md`：`conditional_go`、3 条 open 建议 owner 均为助手；零第三方付费 SDK/密钥口径 | 文档入仓；115 个受跟踪 `.py` 检索 0 命中 |
| U11 | 交付迁入 `examples/04-durable-orchestration/`（可运行代码+证据+README） | `python -X utf8 examples/04-durable-orchestration/durable_orchestrator.py --selftest` exit 0：`checks=81`、`scenarios=15` |
| L23 | `tools/prune_backup_tags.py`（默认 dry-run；`--days 7 --keep-extra 10 --apply`） | tag 72→41（非 backup 31 + 近 7 天 backup 10，上限 41）；删 31 个旧 backup；`evidence/l23_backup_tags.json` |
| L25 | `.ctx` 历史目录移入 `.ctx/archive/`，保留 `raw`/`perf_next`/`retro_20270101`/`archive` | 顶层目录 46→4（<15）；归档 42 个；`evidence/l25_ctx_dirs.json` |
| L22 | 仓库本地 `core.autocrlf=false` + `git add --renormalize .` | 见 §14.1 实测（待落盘后同步） |

### 14.1 最终门禁与 L22

- 门禁（提交前实跑）：`build_all --check`、`validate_platform`、`audit_agent_surface --check`、`repo_hygiene_check`、`intake_check --check`、`redline_gate --selftest`、`public_paths_check` 全 exit 0；validate `ok=true`/errors=0/warnings=0、`index_html_chars=1,540,581`、`embedded_docs=83`、`repro_runs` 21/21、子门禁全 0；audit 177 文件、`claim_checks=14`/failures 0、`agent_rule_bytes=1,907`；hygiene 1,051 文件/260 链接/0 错；红线 42 夹具（17 过+25 拦）、探测 5（4+1）、变异体 41。预算：Markdown 3,199,269 B/3,200,000 B（余 731 B，audit headroom_ratio=0.0002）。
- U13/U14：两篇文章建议转 EVAL-01/LINK-01 字段方案；3 张 Skill 卡补“缺输入先追问并停”；证据 `evidence/u13_u14_followups.json`。
- L22：repo-local `core.autocrlf=false`；`git add --renormalize .` 后暂存 0、`git status --porcelain` 0、零差异幻影 0；证据 `evidence/l22_crlf_renormalize.json`。
- 回退/验收：本轮 P1/P2 提交 `00d33f6`；D1–D10、L21、L24 与预算上调未擅做，留用户拍板。

### 14.2 最终拍板与收口（D1–D10 / L21 / L24 / 预算分轨）

- **D1–D10 决断**：D1 批准（定位句替换主文案、品牌句降副标）；D2 批准（30 天范围冻结）；D3 暂缓至第 4 周对外发布前定稿（先备内容，社区联动优先 Discussions）；D4 批准首推教学包（试讲标待补）；D5 不设硬 KR 目标，仅记基线；D6 保持 README ≤16,384 B 不调预算、长表下沉 `docs/roadmap.md`；D7 升 `v1.2.0`（不改既有 `v1.1.0` 历史 tag）；D8 批准（`tools/build_all.py` 已落地）；D9 批准工作站一等产物与 ADR-002 两步路线；D10 批准 L05 三要素政策，并按非内嵌口径分轨核算 Markdown 预算。
- **预算分轨（D10）**：`tools/audit_agent_surface.py` 将原「全部 Markdown 合计 3,200,000 B（余 731 B）」重构为「内嵌 Markdown 合计 2,200,000 B」（当前 ~1.86 MB，余量 >15%）；非内嵌归档（`research/`、`docs/audits/`、`qa-results/` 等）保留单篇 65,536 B 上限并输出 `non_embedded_markdown_bytes`，L05 三要素门禁继续严格生效。
- **L21（ADR-002 第一步）**：新增单一数据化注册表 `studio/archs.json`（21 站），`studio/app.py` 与 `studio/build_workbench.py` 统一动态加载，`audit_agent_surface.py` 增注册表一致性核对；实测 `app.ARCHS == build_workbench.ARCHS` 且 `workbench.html` 与改造前逐字节一致（sha256 `d47cfcf40be5f99b`）。
- **L24（30 天冷启动 P0：R1–R4）**：`README.md` 落地首屏定位句+数字证据（R1）、60 秒自证命令实测 0.048 s（R2）、适合/不适合双栏与官方外链（R3）、6 行导学表同步 `docs/roadmap.md`（R4）；README 严格守住 ≤16,384 B，不调预算；对外发布动作（R9–R11）按 D3 留待发布窗口。
- **L24 P1（R5–R8）与 ADR-002 第二步**：新增 `docs/pre-test-guide.md`、`docs/course-verification-map.md`、`docs/teaching-pack-45min.md` 并登记内嵌（83→86 篇），Hero 模板与 `README.md` 接入前测默认 CTA 与 R8 Agent 读者入口（`README.md` 压至 14,704/16,384 B）；`studio/build_workbench.py` 移除 636 行内联 JS 字符串，抽离 `studio/static/workbench_shared.js` + `studio/static/workbench_core.js` 供静态/动态双入口共享。

### 14.3 对外发布资产准备（R9–R11 与 v1.2.0，未对外发布）

- **R9 文案就绪**：`docs/release/r9-launch-article.md`（两渠道共用首发主稿，渠道二选一仍待维护者确认）与 `docs/release/r9-hello-agents-reconciliation.md`（hello-agents 第 7 章固定 commit `8e7cfaac…` 计算器公开靶子离线契约评测对账稿，基线 `pass@3=0.30`/参考实现 `1.0`，非广告、优先 Discussions）。
- **R10 版本对齐**：`docs/release/v1.2.0-release-notes.md`（60 秒自证 + 3 个新入口）就绪；`CITATION.cff` 升至 `version: 1.2.0`、`date-released: "2027-01-01"`，既有 `v1.1.0` tag 保持不变；本地 `v1.2.0` tag 打在本次发布准备提交上。远端推送、GitHub Release 页面与 Pages 验收属于对外动作，**未执行**，留待发布窗口。
- **R11 社区种子**：`docs/release/r11-community-seeds.md` 含 10 条 ≤1 小时 good-first-issue 模板（每条给命令、验收口径与耗时）、3 个 Discussions 分类（Show and tell / 勘误 / 学习打卡）与置顶欢迎帖；仓库页面创建**未执行**。
- **登记与展示层**：`tools/build_index.py` 的 `NON_EMBEDDED_PREFIXES` 增 `docs/release/`；`tools/public_text.py` 增「发布准备目录」展示层映射（与既有审计目录同机制）；`docs/README.md` 增发布资产包入口。发布准备稿不进入首页阅读器。
- **阅读器冒烟**：内嵌文档正文更新后刷新 `evidence/smoke_reader_baseline.json`（86 篇 / 60 节点 / 10 站 / 64 提示词，指纹 `09354b4351ee813b`、`canon_sha=cc61961c1e849449`）；修复 `tools/smoke_reader.py` 主入口未给 `fails` 赋值导致无参数运行 `UnboundLocalError`，`--selftest`、`--update-baseline` 与默认冒烟运行均 exit 0。
- **实测门禁（提交前）**：`build_all --check`、`validate_platform`（`index_html_chars=1,550,884`、`embedded_docs=86`、`repro_runs` 21/21）、`audit_agent_surface --check`（185 篇 Markdown、内嵌 `1,878,533 / 2,200,000 B`、`headroom_ratio=0.1461`、`claim_checks=16/0`、`agent_rule_bytes=1,907`）、`repo_hygiene_check`（1,062 文件 / 340 相对链接 / 0 错）、`intake_check --check`、`public_paths_check`（86 篇 / 60 节点 / 10 站 / 64 提示词）、`personal_paths_check`、`check_repro_offline`、`redline_gate --selftest`（夹具 42 = 17 过 + 25 拦、探测 5 = 4 + 1、变异体 41）、`durable_orchestrator --selftest`（81 检查 / 15 场景）、`run_ab --selftest`、`run_ab_v2 --selftest`、`smoke_reader --selftest`、`smoke_reader` 与 3 个 studio JS `node --check` 全部 exit 0；原始日志在 `.ctx/perf_next/gate_r9_*.txt`。
- **回退点**：改动前 tag `backup-20270101-r9r11-before-8a50244` 指向 `8a50244`；对外发布状态保持「仓库侧就绪、外部动作待确认」，不把未发布项写成已完成。

### 14.4 对外发布执行与远端 CI 换行修复

- **R10 发布**：`main` 与 `v1.2.0` 标签已推送到 `origin`（发布提交 `7504f92`）；GitHub Release `v1.2.0` 已发布（id `506553361`，标题「v1.2.0 · 验收层与离线自证」，正文 4290 B，非草稿、非预发布）。Pages 首页返回 HTTP 200，下载片段命中「先做前测」「分站诊断画像」「把仓库交给你的 AI 编程助手」等新版关键词；curl 120 s 超时仅取到 1,672,256 / 2,587,208 B，完整字节哈希未验证。
- **R11 页面**：标签 `repro`（`0e8a16`）、`docs`（`0075ca`）已创建，复用 `good first issue`；种子 Issue #2–#11 共 10 条全部 OPEN，均带 `good first issue` 与对应分类标签；Discussions 分类只保留 `Show and tell`（说明已更新）、`勘误`、`学习打卡` 3 个；欢迎帖 #12 已创建并置顶到 `Show and tell`。
- **R9 状态**：hello-agents `General` 已发布 [Discussion #1150](https://github.com/datawhalechina/hello-agents/discussions/1150)；两渠道首发主稿未发布到任何外部平台，维护者随后明确暂缓扩平台（检查时本地 Edge/Chrome 对掘金、知乎、即刻无登录态，V2EX 停在 Cloudflare 校验）。
- **远端 CI 换行失败与修复**：首个 `validate` 运行（run `53151676873`）在 `tools/build_all.py --check` 失败，报 `input_changed` 250 项；根因为本地工作树 249 个 `w/crlf` 与 1 个 `w/mixed` 已跟踪文件按原始字节写入 `evidence/build_manifest.json`，而 Linux 检出为 LF。已将工作树规范为 LF（`git ls-files --eol` 1051 个文本文件全部 `i/lf w/lf`），给 `prompt_lab/build_library.py`、`prompt_lab/evaluate_prompts.py` 的写文件补 `newline="\n"`，重建构建清单（inputs=1055、outputs=6）；`tools/build_all.py` 改用 `git ls-files` 枚举输入，避免未跟踪本地文件进入清单；刷新 `evidence/smoke_reader_baseline.json`（指纹 `6b1c78b1aaa35642`、`canon_sha=e5299aa64249bcf9`）。回归证据：本地 17 项门禁全部 exit 0；修复提交 `ad5f2a3` 推送后，远端 `validate` run `53154790909`（`offline-checks` 绿）与 `pages build and deployment` run `53154789195` 均 success。
- **回退点**：改动前本地 tag `backup-20270101-before-ci-lf-fix` 指向 `7504f92`（按 `CONTRIBUTING.md` 不推送 backup 标签）。

---

*本报告为 2027-01-01 快照复盘；所有计数随并行写入可能变化，引用时以文中命令复测为准。*
