# 更新记录

## 第三批随手记材料归档（2026-12-21）

- 23 张截图与 1 段粘贴文本逐项盘点：去重后 20 项有内容，新增 NOTE-20 至 NOTE-25（论文防御性写作审查、开题报告与文献综述原文组装、AI 前端界面实现、空上下文界面设计评审、全项目体检、认知负担减负系统提案），提示词库 40 条扩到 46 条；静态契约原版均值 6.80 → 6.28，优化版均值 18.68 → 18.85。
- 新增 `prompt_lab/notes_batch3.md`：记录逐项清单、落点、同源去重、截断与未核实项；`notes_ideas.md` 增补论文语言检查、英文去 AI 味、开题与综述、顶级 UI 设计六步、语域错配与机检代号表、后端 23 个关键词、弹出提示组件、元提示词与 MiniMax Code 线索。
- 同步更新 `README.md`、`prompt_lab/README.md`、`corpus_cleaning.md`、`rubric.md`、`stations/01_prompt` 四件、`tools/build_index.py` 模板与 `index.html`、`research/agent_surface_and_rea/evidence.json` 的数字口径。

## README 与首页精修

- README 整页重排：SVG 封面与五层骨架、十站路线、五件套三张章节图，配真实首页与阅读器截图；先看效果，再看骨架、路线、用法、目录与命令。
- 新增 `assets/readme/`：`hero.svg`、`layers.svg`、`stations.svg`、`workflow.svg`、`site-home.png`、`site-reader.png`。
- 首页精修：英文大写 kicker 改中文（01 / 路线 … 07 / 评测），正文小字提到 13px，正文行宽收到 44em，窄屏下标题不再拆开 `LLM Agent`，阅读器补上图片样式。

## 公开版

- 第二轮把提示词库扩到 40 条（现已 46 条）：全量复筛随手记文本 409 条（100 字以上 144 条），新增 NOTE-09 至 NOTE-19（网页复刻、SaaS 工作台、100 倍性能方案、多模块工作台规格、评分权重审查、论文润色与去 AI 味、中文逐句改稿风格块、论文复现最小信息表、组会 PPT、招聘检索核验、毕设选题），当时 40 条的静态契约原版均值 6.80 → 优化版 18.68；非提示词思路另收 `prompt_lab/notes_ideas.md`。
- 新增 `prompt_lab/synthesis.md`：把 19 条随手记条目归纳成六类触发场景、五段式母版、原话到原则对照、七个反模式、长度账与归档判断。
- 补「许愿式编程（Wish Coding / Wish-Driven Programming）」：在 `notes_ideas.md` 记定义、源流与“愿望 + 验收”最小模板，在 `synthesis.md` 说明它与 NOTE-09/10/11/12 及 Spec Coding 的关系；新增来源 S74–S77。
- 清理本地路径、写作时间戳、项目专名与个人语料标识；参考项目引用统一为 `REF:path:line`，只读快照见 `evidence/anchor_snapshot.json`。
- 加入作者署名与站点页脚标识。
- 提示词库来源改记为：参考项目、独立调研、对话记录、平台原创、随手记；原版、问题、优化版与改动理由逐条保留。
- 移除内部盲评草稿与本地提取物；相关边界与结论保留在讲义、`known_uncertainties.md` 与 `coverage-gap.md`。
- 首页采用暖纸底、松绿强调、衬线大标题与细线卡片；文档阅读器内嵌全部文档，支持分组目录、全文搜索、深链与响应式；支持键盘操作与 `prefers-reduced-motion`。
- 新增 `research/agent_surface_and_rea/` 调研包（指令面治理调研报告、REA skill 逆向拆解、85 个界面交互术语对照、证据台账）与 `tools/audit_agent_surface.py`：清点 Markdown 与 Agent 规则预算、对账文档里的数字承诺、检查路径引用与未登记文档，并接入 `validate_platform.py` 默认校验。

## 平台内容

- 十站路线与每站五件套：讲义、可运行复现、真实项目锚点、失败样本、诊断题。
- 21 个概念节点与 43 条关系（`data/roadmap.json`）。
- 前测/后测、盲评 rubric、结业 rubric 与评分脚本。
- 46 条提示词库（参考项目 9、独立调研 5、对话记录 6、平台原创 1、随手记 25）、静态契约评测（10 维 × 0–2）与 12 条黑盒用例（已备未跑）。
- 外部生态调研：大厂公开内容、GitHub 60 个高热项目、现成教学网站对照。
- 11/11 复现与预期输出一致；第 8 站固定 `smolagents==1.26.1` 与 `langgraph==1.2.25`。

---

作者：池鱼cy · 让AI更会用AI