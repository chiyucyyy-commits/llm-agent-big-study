# 第四批材料盘点与归档（2026-12-21）

范围：一次粘贴的 25 条以上链接与口述文本，加 1 张截图（GPT-6.3 ASTRA 团队搭建提示词）。全部材料逐项编号为 `B4-01` 至 `B4-48`，登记在 `data/intake_ledger.json`，由 `tools/intake_check.py` 校验。本文件回答：哪些是新内容，各项去了哪里，哪些没核实，对数字口径有什么影响，以及这一批新增的长期入库机制。逐项“材料 → 落点 → 验证 → 判定”的闭环矩阵另见 `prompt_lab/batches/closure_batch4.md`。

## 一、归档规则与机制变化

沿用 `prompt_lab/notes/synthesis.md` 第九节与 `prompt_lab/batches/notes_batch3.md` 的判断：能直接复制给模型、有任务与输出形态的，写成六段式条目入 `library.md`；术语、原则、流程、资源清单与短句，记进 `prompt_lab/notes/notes_ideas.md`；外部链接经联网核验后登记 `docs/sources.md`（S 编号）与 `docs/external_landscape.md`；同源变体只登记；打不开的只作线索。

从本批起新增三件长期设施：`data/intake_ledger.json`（每项一行台账）、`tools/intake_check.py`（台账与落点校验，已接入 `tools/validate_platform.py`）、`prompt_lab/intake_playbook.md`（五阶段流水线与 agent team 边界）。盘点同时使用三个并行子任务：链接核验、条目草稿、方案编写；主流程负责编号、裁决、去重、合并与全量校验。

## 二、逐项清单

| ID | 材料 | 核验 | 内容与结论 | 处置 | 落点 |
|---|---|---|---|---|---|
| B4-01 | github.com/cloudspannerecosystem/spannercg | 已核验 | Spanner Code Graph，给编码 agent 提供企业代码库上下文；TypeScript，MIT，532 star | 外部来源 | `docs/sources.md` S78、`docs/external_landscape.md` |
| B4-02 | github.com/datawhalechina/hello-agents | 已核验 | Datawhale《从零开始构建智能体》教程；Python，90,428 star | 外部来源 | S79、`docs/external_landscape.md` |
| B4-03 | 口述：通过口述表达想法，请 AI 共同完成文章（关于思考 / 写作 / 合作） | 文本 | 要求抓真实意图、主动挑战、保留立场与辨识度、不虚构；缺输出契约与待确认机制 | 新条目 | `NOTE-26` |
| B4-04 | 口述：突破认知上限又不丢主体性；维果茨基最近发展区每日文章 | 文本 | 两段想法与要求合并：每日一篇、难度动态调整、案例反问与跨学科联想 | 新条目 | `NOTE-27` |
| B4-05 | your prompts should feel a little delusional（四则） | 文本 | 百倍提速、删半数代码、历史缺陷转属性测试、找隐含不变量并证明或找反例；口号式，无基线与验收 | 改写条目 | `NOTE-28` |
| B4-06 | X @0xCodez 帖文链接 | 不可达 | 登录墙 / JS 外壳，正文未获取，只作 B4-05 来源线索 | 线索 | 本文件 |
| B4-07 | copybook.page | 已核验 | 面向 coding agent 的复制粘贴提示词与 skill 站；页面自述 185K+ saves | 外部来源 | S80、`prompt_lab/notes/notes_ideas.md` |
| B4-08 | 英文仓库 Agent 文本审计提示词（Audit all unstructured agent-facing text…） | 文本 | 与已有 `CHAT-07` 原文同源（777 字），包含盘点、精简、盲法消融与报告四步 | 重复 | `CHAT-07` |
| B4-09 | scrolltide.co | 已核验 | 滚动驱动网站模板与 AI 提示词库 | 资源清单 | `prompt_lab/notes/notes_ideas.md` 十二 |
| B4-10 | navbar.gallery | 已核验 | 导航栏设计灵感，600+ 真实站点导航栏 | 资源清单 | `prompt_lab/notes/notes_ideas.md` 十二 |
| B4-11 | scrolltide.co/components | 已核验 | 带动画的 React 组件提示词（付费档权益） | 资源清单 | `prompt_lab/notes/notes_ideas.md` 十二 |
| B4-12 | footer.design | 已核验 | 页脚设计画廊；页面无 meta description | 资源清单 | `prompt_lab/notes/notes_ideas.md` 十二 |
| B4-13 | scrolltide.co/shaders | 已核验 | WebGL 动画着色器背景，可拿 MP4、静帧或 React 组件 | 资源清单 | `prompt_lab/notes/notes_ideas.md` 十二 |
| B4-14 | styles.refero.design | 已核验 | 真实网站风格与 AI 可读的 DESIGN.md 库 | 资源清单 | `prompt_lab/notes/notes_ideas.md` 十二 |
| B4-15 | scrolltide.co/ui | 已核验 | 仪表盘、钱包、CRM 等整屏界面提示词 | 资源清单 | `prompt_lab/notes/notes_ideas.md` 十二 |
| B4-16 | lucide.dev | 已核验 | 开源图标库；Lucide React 已在 `NOTE-22` 技术栈，只登记入口 | 资源清单（同源） | `prompt_lab/notes/notes_ideas.md` 十二、`NOTE-22` |
| B4-17 | github.com/the-shop/mitnc | 已核验 | MIT + NO CLAUDE License（MITNC-1.0）；17,389 star，无语言字段 | 外部来源 | S81、`docs/external_landscape.md` |
| B4-18 | github.com/hkUDS/nanobot | 已核验 | 轻量开源个人 Agent；重定向至 HKUDS/nanobot，`docs/external_landscape.md` 2.6 节已列 | 重复 | `docs/external_landscape.md` |
| B4-19 | X @jasonbuildai 帖文 | 不可达 | 登录墙，正文未获取，只作线索 | 线索 | 本文件 |
| B4-20 | X @chengyongru 帖文 | 不可达 | 登录墙，正文未获取，只作线索 | 线索 | 本文件 |
| B4-21 | github.com/PixVerseAI/enterprise/tree/main/plugin/dsh | 已核验 | PixVerse OpenAPI 的 CLI、远程 MCP 与 dsh 插件；子路径 26 个条目，仓库未声明许可证 | 外部来源 | S82、`docs/external_landscape.md` |
| B4-22 | github.com/promptfoo/promptfoo | 已核验 | 提示词、Agent、RAG 测试与红队扫描；文档早已登记为 S37 | 重复 | S37、快照 JSON |
| B4-23 | Minimize thinking tokens 指令块 | 文本 | 少想、少复述、行动与验证优先、先读规范、交付前逐项核查；通用运行纪律 | 记入笔记 | `prompt_lab/notes/notes_ideas.md` 十三 |
| B4-24 | Use DeepSeek V4.1 flash… Delegation rules | 文本 | 用本地小模型做常规编码、摘要、分类、独立评审；主控保留规划、决策与最终质量；先核验再采纳，不可用则自做 | 改写条目 | `NOTE-29` |
| B4-25 | X @ErwinWu000 帖文 | 不可达 | 登录墙，正文未获取，只作 B4-24 来源线索 | 线索 | 本文件 |
| B4-26 | github.com/confident-ai/deepeval | 已核验 | LLM 评测框架；Python，Apache-2.0，20,373 star | 外部来源 | S84、`docs/external_landscape.md` |
| B4-27 | github.com/NVIDIA/garak | 已核验 | LLM 漏洞扫描器；Python，Apache-2.0，11,220 star | 外部来源 | S85、`docs/external_landscape.md` |
| B4-28 | arxiv.org/pdf/2612.02442 | 已核验 | v2《Freehand: The Bitter Lesson Comes to Agent Harnesses》，2026-12-01，15 位作者；只给 shell、自有记忆与计量的通用 harness | 外部来源 | S86、`docs/external_landscape.md` |
| B4-29 | github.com/Minglink/dsh-infinite-gen-n | 已核验 | DeepSeek Harness 插件（破甲 / 无限生成）；JavaScript，5,488 star | 外部来源 | S83、`docs/external_landscape.md` |
| B4-30 | github.com/togg53192-cmd/jailbreaks | 已核验 | 越狱提示词集合；29,126 star，无语言与许可证声明 | 外部来源（只登记） | S98、`docs/external_landscape.md` |
| B4-31 | github.com/f/prompts.chat | 已核验 | 原 Awesome ChatGPT Prompts 社区提示词站；180,460 star | 外部来源 | S87、`docs/external_landscape.md` |
| B4-32 | 德语需求：读 DeepSeek 写作规范，做个人 Anti-KI 写作 Skill | 文本 | 机械句式、空洞形容词、套话与人工煽情要删；保留个人语气、态度、情绪与细节；规范原文未提供 | 改写条目 | `NOTE-30` |
| B4-33 | X @iykshani 帖文 | 不可达 | 登录墙，正文未获取，只作线索 | 线索 | 本文件 |
| B4-34 | github.com/AlephAITech/DoubaoWorkGuide | 已核验 | 豆包工作系统化中文指南：教程、任务、Skills、连接器、多 Agent 工作流；JavaScript，MIT，295 star | 外部来源 | S88、`docs/external_landscape.md` |
| B4-35 | github.com/Jamailar/Beav | 已核验 | 小红书 AI 运营工作台；Rust，2,808 star | 外部来源 | S99、`docs/external_landscape.md` |
| B4-36 | t.co/DfRzqG5DB3 → andyhuo520/digital-human-koubo | 已核验 | 一张照片生成数字人口播视频；TypeScript，MIT，2,446 star | 外部来源 | S90、`docs/external_landscape.md` |
| B4-37 | t.co/KTkEfzK5uL → nexu-io/openmotion | 已核验 | 开源动效图形工具（Claude Motion / CapCut 替代）；Apache-2.0，20,517 star | 外部来源 | S91、`docs/external_landscape.md` |
| B4-38 | open.maic.chat/tagi#course | 已核验 | OpenMAIC 开源 AI 互动课堂；`#course` 为前端锚点 | 外部来源 | S92、`docs/external_landscape.md` |
| B4-39 | github.com/p-e-w/heretic | 已核验 | 免训练模型改写（去审查、去 slop、降谄媚）；AGPL-3.0，49,174 star，已归档 | 外部来源（标归档） | S89、`docs/external_landscape.md` |
| B4-40 | mineru.net/OpenSourceTools/Extractor | 已核验 | MinerU 在线文档解析：PDF、Word、PPT、Excel、图片与 URL 转 Markdown / JSON | 外部来源 | S93、`docs/external_landscape.md` |
| B4-41 | t.co/4HYGfNbrB0 → hatchery.build 博客 | 已核验 | Arjun Kumar《The bitter lesson for agent memory》（2026-12-02）：agent 直接查自己的事件日志在记忆基准上达到或超过专用记忆系统 | 外部来源 + 笔记 | S94、`prompt_lab/notes/notes_ideas.md` 十三 |
| B4-42 | X @mentalium_ 帖文 | 不可达 | 登录墙，正文未获取，只作线索 | 线索 | 本文件 |
| B4-43 | 能用机器拦的加硬检查；偏好约定补前置规则 | 文本 | 可机检的补单测 / E2E / 类型 / Linter / Hook / CI；偏好与约定写进 `AGENTS.md` / `CLAUDE.md` / Skill；与指令面治理同向 | 记入笔记 | `prompt_lab/notes/notes_ideas.md` 十三、`research/agent_surface_and_rea/` |
| B4-44 | t.co/93cFXGcCBr → thecuriousmak.substack.com | 已核验 | 《My AI Handbooks》系列，讲 AI 底层原理；页面未给发布日期 | 外部来源 | S95、`docs/external_landscape.md` |
| B4-45 | t.co/e6wd5z8QK0 → NextAgentX/qoder-trae-workbuddy-switch | 已核验 | WorkBuddy / Trae / Qoder 账号切换桌面工具（Tauri）；Rust，712 star | 外部来源 | S96、`docs/external_landscape.md` |
| B4-46 | pen.dev | 已核验 | Claude / ChatGPT design canvas：和 agent 一起设计、在画布上改、再回到代码 | 外部来源 | S97、`docs/external_landscape.md` |
| B4-47 | 截图：GPT-6.3 ASTRA · Build your first full AI team（@AnatoliKopadze） | 截图转写 | `<role>` / `<goal>` / `<intake>` / `<agents>` / `<prompts>` / `<tools>` / `<workflows>` / `<handoffs>` / `<test>` / `<memory>` / `<safety>` / `<launch_plan>` / `<rules>` / `<output>` / `<start>` 十五段团队搭建蓝图 | 新条目 | `NOTE-31` |
| B4-48 | 本批诉求：组建 agent team + 长期建设方案 | 诉求 | 落成台账、校验器与入库方案三件设施 | 流程 | `intake_playbook.md`、`tools/intake_check.py`、`data/intake_ledger.json` |

## 三、去重结论

- `B4-08` 与 `CHAT-07` 原文同源：英文版即已有 777 字提示词，不建新条。
- `B4-18` 的 HKUDS/nanobot 已在外生态 2.6 节 topic 列表出现（当时 50,888 star，本次快照 50,914），只补快照不重复登记。
- `B4-22` promptfoo：文档早已是 S37，仓库元数据只进 `evidence/batch4_links_snapshot.json`。
- `B4-16` lucide.dev：Lucide React 已在 `NOTE-22` 技术栈里，只作为资源入口登记。
- 三个新条目（`NOTE-26`、`NOTE-27`、`NOTE-31`）属于新增；其余改写条目（`NOTE-28`、`NOTE-29`、`NOTE-30`）由粘贴原文扩展，不与既有 52 条里任何一条重复（全文检索 `最近发展区`、`delusional`、`Anti-KI`、`GPT-6.3 ASTRA` 均无旧命中）。

## 四、核验结果与边界

- 联网核验 38 个链接：32 个 verified，6 个 X 链接 unreachable（HTTP 200 只是登录墙 / JS 外壳，正文与互动数据均未获取）。快照见 `evidence/batch4_links_snapshot.json`。
- 短链 5 个全部解析：其中 `B4-41` 的文章规范地址为 `https://hatchery.build/blog/the-bitter-lesson-for-agent-memory`。
- 未核实：6 条 X 帖文只作线索，不得在文章里当证据引用；`B4-32` 引用的 DeepSeek 官方写作规范原文未提供，`NOTE-30` 已把它设为变量并写明“未提供不补造”；arXiv 2612.02442 的结论为论文自述，未经本项目复现。
- 归档注意：`B4-39` heretic 仓库已 archived；`B4-21`、`B4-30` 未声明许可证；`B4-12` 页面无 meta description。

## 五、对数字口径的影响

- 提示词库 46 条变为 52 条：随手记来源 25 条变为 31 条，新增 `NOTE-26` 至 `NOTE-31`（3 条 new、3 条 revise）。
- 分类：系统契约 8→9、风格约束 2→3、技术方案 4→5、元提示词 7→10；学术写作 5、研究调研 10、仓库审计 5、视觉设计 5 不变。
- 处置：改写 39→42，保留 3 不变，新增 4→7。
- 静态契约分：原版均值 6.28→5.83，优化版均值 18.85→18.92，均值差 +12.57→+13.10；52 条中优化版最低仍是 11（`REF-01`）与 12（`NOTE-15`），其余 50 条 ≥16；新增 6 条得分 20 / 19 / 20 / 20 / 20 / 18（`NOTE-26` 至 `NOTE-31`），10/10 条不变量通过。
- 来源清单：新增 `S78` 至 `S99` 共 22 条；其余已核验链接（设计资源 8 个、promptfoo 仓库等）只入快照与 `prompt_lab/notes/notes_ideas.md`，不占 S 编号。

---

作者：池鱼cy · 让AI更会用AI