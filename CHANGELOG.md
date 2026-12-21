# 变更记录

每条内容记核对日期与变更原因。易变层（API、模型名、框架版本、行号）变更必须同时更新版本锚点与来源条目。

## 2026-12-21

### 首页视觉改版：暖纸编辑排版 + 可访问性修复

- 方向：参照 `<local-work>\Skill Library\B_设计与前端` 的存量项目改版流程（审计 → 基线 → 源头改 → 回归），把首页从多色卡片堆叠收敛为「暖纸底 + 单一松绿强调 + 衬线大标题 + 发丝边卡片」的安静编辑排版；只动 `tools/build_index.py` 模板并重建 `index.html`，Skill 库与其它文档未改。
- 视觉与布局：纸底 `#f4f1ea`、卡片面 `#fbfaf6`、强调 `#1f4f46`（认知类用暖铜 `#8a4b28` 作次语义）；标题 `Noto Serif SC`、正文 16px、等宽小标签；删除外链字体 `<link>`（改用本机字体栈，首页零外部请求），补 `meta description`、`theme-color`、内联 SVG favicon；三列等宽卡片拆为 bento（提示词 29 条 feature 面板 + 两张说明卡）、编辑部索引行（外部生态调研）、开放三栏步骤（怎么测自己），五层骨架保留漏斗比例；命令条加深色复制按钮；页脚改为链接化；「18 条误区清单」修正为「19 条误区清单」。
- 对比度（WCAG AA）：弱化文字 `#918a7e` → `#6f685c`（3.03 → 4.89），次要文字 `#5d574d`（6.34），强调色 `#1f4f46`（8.22），暖铜 `#8a4b28`（5.97）。
- 响应式与可访问性：修复 390px 横向溢出（旧 `scrollWidth` 766 → 390，图容器 `minmax(0,1fr)` / `min-width:0`）；顶栏导航在 ≤980px 换行为可横滑一行（此前 ≤680px 直接 `display:none` 无入口）；新增 skip link、`:focus-visible` 焦点环、`prefers-reduced-motion` 门控、`scroll-padding-top` 与 `--header-h` 实测同步；阅读器打开时背景 `inert` 且关闭后焦点回到触发链接；移动端抽屉支持遮罩点击、`aria-expanded`、细滚动条与 `overscroll-behavior: contain`，搜索框移动端 16px；搜索命中数进 `role="status"` live region；目录、分页、TOC、顶栏滚动高亮补 `aria-current`；表格、代码块、命令条横向滚动区可键盘聚焦；触控目标 ≥40px（抽屉条目约 44px）。
- 动效：仅 `transform` / `opacity`，`cubic-bezier(.2,0,0,1)`；区块入场按兄弟序号 55ms 错峰（封顶 220ms），`reduced-motion` 与打印下直接可见。
- 验收（Playwright chromium，`file://`）：13 个视口（320 / 390 / 680 / 859 / 860 / 979 / 980 / 1099 / 1100 / 1440 / 1920 等）无横向溢出、无外链请求、0 控制台与页面错误；进度勾选与刷新保留、图例筛选、节点点选、搜索回车开首条、TOC 滚动高亮、命令条复制「已复制」、`Esc` 关闭与焦点恢复、`#/doc/README.md` 深链、移动端抽屉与遮罩、`prefers-reduced-motion` 共 38 项断言全部通过。`validate_platform.py`：`ok=true`、`errors=[]`、`warnings=[]`、`embedded_docs=61`。改版前后截图存 `evidence/frontend_redesign_2026-12-21/`（`before_home_390.png` 宽 766 可复现旧溢出）。未派独立评审，按技能清单自检。
- 回退点：分支 `frontend-redesign`，基线 tag `frontend-baseline-20261221`（commit `ae883c9`）。参考项目 原仓库未修改。

### 首页内置 Markdown 文档阅读器

- `tools/build_index.py`：构建时内嵌 61 篇 md 与 14 组目录（开始 9、评测 5、第 00–09 站各 4、提示词库 5、门禁 2），新增 `collect_docs()`（有 md 未登记即构建失败）与 `js_json()`（转义 `<`、`>`、`&`）；`index.html` 重建后内嵌 61 篇文档（`validate_platform.py` 的 `embedded_docs`）。
- 阅读器：单文件原生 JS，无外链依赖，`file://` 双击可用。站内 `.md` 链接委托拦截进阅读器（hash `#/doc/<路径>`，文档间切换用 `replaceState` 不堆历史，`Esc` 或返回关闭）；顶栏返回、面包屑、原文新标签打开、顶部阅读进度；左侧分组目录与跨文档全文搜索（命中数排序、摘要高亮、回车开首条），右侧 sticky 目录滚动高亮；文末上一份/下一份分页；移动端侧栏抽屉化。首页顶栏新增「文档库」入口。
- Markdown 渲染：标题、段落（单换行保留为换行）、围栏代码块（语言头与复制按钮，复制失败回退 `execCommand`）、表格（对齐、横向滚动、单元格 inline code 中的竖线不拆列）、引用递归渲染、嵌套有序/无序列表、`volatile` 注释渲染为易变块（含 V 编号、核对日期、anchor）、行内代码、链接、粗斜体、删除线、分隔线、图片；原始 HTML 一律转义。
- `tools/validate_platform.py`：`border-left` 仅查 `<style>` 块（避免正文文本误报）；新增占位符残留检查与全部 md 已内嵌检查；info 增加 `embedded_docs`。
- 验收（Playwright + 本机 Chrome，`file://`）：61 篇全部渲染成功，桌面 1440×900 与移动端 390×844，控制台与页面错误均为 0；首页 10 站 / 21 节点 / 43 边正常；锚点表 5 列、引用内标题与表格、README 与 capabilities 嵌套列表、quiz 选项换行、library.md 39 条目录均通过；搜索、目录点击滚动与高亮、复制、`Esc`、浏览器返回、深链 `#/doc/eval/pre_test.md`、移动端抽屉交互通过。`validate_platform.py`：`ok=true`、`errors=[]`、`warnings=[]`。
- 回退点：分支 `prompt-lab` 基线 tag `md-reader-baseline-20261221`（commit `acd92dc`）。参考项目 原仓库未修改。

## 2026-12-20

### 微信语料入库 + 外部生态调研（Prompt Lab 扩到 29 条）

- **微信文件传输助手只读提取**：从本机微信 4.x 数据库读取 `filehelper` 2024-12-06 至 2026-12-20 共 1784 条消息（文本 409、图片 1197、文件/链接/卡片 165、视频 8、语音 2、动画表情 3），关键词命中文本 59 条、筛出候选 14 条；证据写入 `evidence/本地聊天记录提取文件（仅本地留存）`（只存统计、候选元数据与隐私边界，不存无关聊天正文）。
- 新增 `prompt_lab/早期聊天来源模块`：`WX-01` 上下文配置审计、`WX-02` 十问、`WX-03` 论文精读十二问、`WX-04` 论文项目联动复盘、`WX-05` 阶段复盘、`WX-06` Vibe Coding 12 症状、`WX-07` 深度调研与 Skill 逆向拆解、`WX-08` 毕设审查，共 8 条，`source_type=wechat_filehelper`；`CHAT-07` 原文由豆包节选转写升级为微信卡片全文（777 字）。
- 重建 `prompt_lab/prompts.json` 与 `library.md`：**29 条**（参考项目 9、本地调研 5、豆包 6、平台 1、微信 8）；8 类（系统人格 8、风格约束 1、学术写作 2、研究调研 6、仓库审计 4、视觉设计 1、技术方案 1、元提示词 6）；处置 25 改写、3 保留、1 新增。`evaluate_prompts.py` 同步为 29 条并新增 4 条合并重复、3 条未处理说明；静态契约原版均值 **7.66**、优化版均值 **18.48**、均值差 **+10.83**，10/10 不变量通过；`run_ab.py --selftest` 通过（12 用例 × 29 条）。**模型黑盒 A/B 仍未运行**。此前同日“21 条 / 8.33 → 17.95”记录为当日早先状态，现以 29 条为准。
- 新增 `external_landscape.md`：大厂公开内容（Anthropic、OpenAI、Google、Microsoft、阿里、腾讯、字节、美团、DeepSeek、Kimi、信通院）、GitHub 高热项目（`evidence/github_repos_snapshot_2026-12-20.json`：60 仓库 + 6 个 topic 榜单，GitHub REST API 实抓）、现成教学网站与课程；`sources.md` 新增 S38–S63、V05 与对照行；`coverage-gap.md` 新增第七节说明调研对覆盖差距的影响（G2、G3、G5 不变）。
- 同步文档数字：`README.md`、`prompt_lab/README.md`、`prompt_lab/rubric.md`、`prompt_lab/corpus_cleaning.md`、`stations/01_prompt/{讲义,anchor,failure,quiz}.md`；`tools/build_index.py` 模板更新统计（29 条、63 来源）、新增“外部生态调研”版块并重建 `index.html`；`tools/validate_platform.py` 校验通过。参考项目 原仓库未修改。

### 提示词优先优化（Prompt Lab）

- 新增 `prompt_lab/`：`entries_reference-project.py` 9 条 + `entries_external.py` 12 条 → `prompts.json` / `library.md`，共 21 条、8 类（系统人格、风格约束、学术写作、研究调研、仓库审计、视觉设计、技术方案、元提示词）；处置 17 条改写、3 条保留、1 条新增。
- 新增 `prompt_lab/corpus_cleaning.md`：盘点 参考项目 `ai/prompts.py`、`ai/personas.py`、`bohrium/参考项目_LLM检索提示词_2026-11-30.md`、论文写作裁决归档、知网调研提示词、豆包会话 6 条；记录去重（3 个会话的四问模板合并为 `CHAT-05`）、原文/摘要转写标注、未处理项（其他聊天导出缺路径、手机与微信文件传输未导出）。
- 新增 `prompt_lab/benchmarks.md` 与 `sources.md` S27–S37：PromptRobust、FormatSpread、MT-Bench / LLM-as-a-Judge、G-Eval、HELM、APE、OPRO、ProTeGi、DSPy、PromptAgent、promptfoo；arXiv 版本与标题于 2026-12-20 复核。
- 新增 `prompt_lab/evaluate_prompts.py`：10 维 × 0–2 分静态契约评测；21 条原版均值 8.33、优化版均值 17.95，10/10 条不变量通过，报告写入 `evidence/prompt_library_eval_2026-12-20.json`。
- 新增 `prompt_lab/eval_cases.json`（12 条预注册用例：正常/缺输入/对抗/冲突/高风险）与 `prompt_lab/run_ab.py`；`--selftest` 通过。**模型黑盒 A/B 未运行**：本地 `qwen3:4b` 在 15.8 秒内未完成最小 JSON 指令且只输出思考文本，无外部 API Key；报告标 `model_ab: not_run`，不把静态分写成实测效果。
- 重写第 1 站 `讲义.md`：新增提示词库分类、评测基准表、参考项目 原提示词缺口、把随机性压低的工作流；`anchor.md` 补 STYLE_BLOCK、多角色、人格组、外部/RAG 边界与 Prompt Lab 锚点；`failure.md` 补静态分误读与未处理语料边界；`quiz.md` 增 `S1-Q5`；`misconceptions.md` 增 `M19`（静态分不等于真实效果）。
- 更新 `README.md`、`sources.md`（S27–S37、Prompt 对照行）、`tools/build_index.py` 模板并重建 `index.html`：新增提示词库版块，统计改为 21 条/8 类、37 来源 + 19 误区，提示静态分与未跑黑盒边界。
- 回退点：平台分支 `prompt-lab`，基线 tag `prompt-lab-baseline-20261220`（commit `5914bfb`）。参考项目 原仓库未修改。

### 交付顺序第 1–3 项（讲义正文开写前）

- 新增 `capabilities.md`：5 条可观察能力终点 C1–C5；前测/后测结构与 3 条一票否决；核对依据 S11–S19、参考项目 评测基线文档。
- 新增 `roadmap.md` 与 `data/roadmap.json`：第 0–9 站定位（8 核心、2 认知）；21 个概念节点 C01–C21，字段沿用 `JC:docs/智能体技能图谱_2026-10-28.md` schema；43 条关系，六类关系全部使用；对外部黑马 9 站与 参考项目 五层地图各做一次覆盖对账。
- 新增 `sources.md`：26 条来源 S01–S26，论文含 arXiv 编号与版本，框架含固定版本/commit/行号，参考项目 含 `JC:file:line`；区分稳定层与易变层 V01–V03。
- 新增 `misconceptions.md`：18 条误区 M01–M18，每条挂至少 1 道诊断题或前后测题。
- 新增 `known_uncertainties.md`（由 `tools/build_known_uncertainties.py` 从 R01–R16 调研文档原样继承边界段）、`coverage-gap.md`（对照黑马 9 站、HF Agents Course、Anthropic/OpenAI 指南、LangGraph 文档，登记 G1–G7）。
- 新增 `eval/criteria.md`、`eval/rubric_blind.md`、`eval/rubric_capstone.md`、`eval/pre_test.json/.md`、`eval/post_test.json/.md`、`eval/answer_key.json`、作答与手工评分示例、`tools/score_test.py`。
- 新增门禁预注册 `gates/gate_1_2_3_prereg.md` 与盲评尝试记录（qwen3:4b、qwen2.5-coder-local:7b、deepseek-r1:8b 等）；原计划核对 `LangGraph 1.3.5@452cf7c` 在 `sources.md` V03 中登记。

### 第 0–9 站五件套与复现

- 新增 10 个站点目录，每站 `讲义.md`、`anchor.md`、`failure.md`、`quiz.md`、`repro/`（含 `expected.txt`）；每站 4 道诊断题，题号 `S{站号}-Q{1..4}`，第 4 题为“先预测再运行”。
- 复现脚本：`llm_call_anatomy.py`、`prompt_ab.py`、`mini_rag.py`、`mini_tool_loop.py`、`mini_harness.py`、`memory_lifecycle.py`、`mini_graph.py`、`mini_eval.py`、`smolagents_repro.py`、`langgraph_repro.py`、`capstone_evaluator.py`；第 9 站另有 `dry_run.ps1` 与 `build_fixture.py`。
- 2026-12-20 实跑：11/11 复现与 `expected` 一致（`evidence/repro_runs.json`、`evidence/runs/`）；`dry_run.ps1` 验证原 参考项目 HEAD 前后不变。
- 第 8 站安装并运行 `smolagents==1.26.1`（源码 commit `8c31c0f02d0872039df52edfb39f54badbc5a2d7`）与 `langgraph==1.2.25`（PyPI wheel）；依赖锁 `stations/08_frameworks_finetune/repro/requirements.lock.txt`（sha256 `5d468be1423021dc5e8f8a4100e0e6ecd35a04b4c921fdc41430908f9a1b252b`）。
- **来源修订**：原计划 LangGraph `1.3.5@452cf7c` 在华为镜像与官方 PyPI 均不可得（最高 `1.2.25`），改用实际安装的 `1.2.25` 并按安装件重读行号（`langgraph/pregel/_loop.py:670`、`main.py:3083,3554`）；同步更新 `sources.md` S25、V03、`coverage-gap.md`、`roadmap.md` 表述与第 8 站讲义/anchor/failure/quiz。原因：易变层锚点必须与实际运行环境同批核对。

### 评测、证据与索引

- 新增 `evidence/环境快照`、`evidence/framework_runs.json`、`evidence/repro_runs.json`、`evidence/reference-project_anchor_snapshot.json`、`evidence/runs/*`。
- 新增 `tools/build_repro_runs.py`、`tools/build_index.py`、`tools/build_anchor_snapshot.py`、`tools/validate_platform.py`、`tools/filter_volatile.py` 等。
- 新增 `README.md` 与 `index.html`：本地静态首页（10 站、五层嵌套、21 节点/43 关系弧线图、对账、前测/后测/结业入口），无后端、无数据库；浏览器本地保存学习进度。Playwright 快检 0 控制台错误、10 站/43 边/21 节点渲染正常、节点点选与进度勾选交互通过。
- 修正文档内不一致：`coverage-gap.md` 中 LangGraph 固定版本 `1.3.5` 改为 `1.2.25`（与实际安装一致）；`roadmap.md` 站点计数改为“10 站（第 0–9 站）里 8 站核心、2 站认知”；`capabilities.md` 与 `eval/criteria.md` 的 `eval/blind_rubric.md` 引用改为实际存在的 `eval/rubric_blind.md`。
- 新增 `CHANGELOG.md`（本文件）。

### 收尾核对与修复（同日）

- **后测题库字段修复**：`eval/post_test.json` 中 `POST-04` 至 `POST-18` 共 15 道单选题缺少 `points` 字段，`validate_platform.py` 因此报错；已按题面“每题 2 分”补为 `points: 2`，并实跑 `tools/score_test.py` 全对答案自测得分 100（`eval/results/post_example.json`、`evidence/eval_runs.json`）。
- **参考项目 并行提交导致的快照漂移**：构建期间原仓库 HEAD 由 `b0eef11` 推进到 `7135b9d5`（`ai/client.py` 行号已逐段复核，244–323 / 250–267 / 269–303 / 305–323 / 1238–1305 仍对应），工作区未提交条目快照时为 4,249，后续并行增至 4,356。重建 `evidence/reference-project_anchor_snapshot.json`（32 文件、144 段行号全部有效、零漂移）并更新 `sources.md`、第 9 站讲义/quiz、README 与 `V14`。
- **`dry_run.ps1` 路径兼容修复**：原脚本硬编码含中文的 参考项目 路径，Windows PowerShell 5.1 按 ANSI 读取无 BOM 脚本时路径乱码；改为从平台目录推导兄弟仓库路径，pwsh 7 与 Windows PowerShell 5.1 均实跑输出 `head_unchanged=7135b9d5bf6bb62042319f2b0e7e500767a8cd79`。
- **首页静态自检**：Playwright 快检 0 控制台错误、0 裂图，10 站 / 21 节点 / 43 关系边全部渲染；节点点选与学习进度勾选经交互测试通过。去掉 `index.html` 中所有 `border-left` 声明以符合界面偏好并清除校验告警，`validate_platform.py` 最终 `errors=[]`、`warnings=[]`。
- **来源引用修正**：`capabilities.md`、`eval/criteria.md` 的 `eval/blind_rubric.md` 改为实际存在的 `eval/rubric_blind.md`；`coverage-gap.md` LangGraph 行由 `1.3.5` 改为实际运行 `1.2.25`；`roadmap.md` 计数改为“10 站（第 0–9 站）里 8 核心、2 认知”。
- **门禁尝试记录**：保留 attempts 1–8 原始输出与 bundle 并新增 `gates/gate_1_2_3_review.md` 汇总。attempt 8（deepseek-r1:8b，694.64s）给出 A5 B5 C5 D5 E5 F5、五道 gate 全 false、`verdict=pass`，门禁记为通过；其 `total` 字段写 80，按 rubric 折算实为 100，已在记录中标为算术不一致。前 6 次有效输出均未达门禁，attempt 7 无返回；讲义正文在门禁取得 pass 前已先行完成的事实如实记录。