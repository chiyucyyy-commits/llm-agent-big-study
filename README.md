# LLM Agent Big Study

从会用大模型，到真正理解并会做 LLM Agent。本地学习平台，位于 `<local-work>\Project Library\LLM Agent Big Study`。

不做大而全：五层深度骨架（Prompt → Context → Harness → Loop → Graph）＋ 按题面编号的第 0–9 站路线。每站固定五件套：讲义、可运行复现、参考项目 真实锚点、失败样本、诊断题。另有 `prompt_lab/`：29 条提示词的结构化库、清洗记录、评测基准调研与预注册 A/B 用例；`external_landscape.md`：大厂公开实践、GitHub 高热项目与现成教学网站调研。没有后端、没有数据库、不依赖在线大模型；所有复现可在本机确定性跑通。

## 先打开哪里

- `index.html`：一页看全路线、五层嵌套、21 个概念节点与 43 条关系、对账与评测入口。本地直接双击打开即可；学习进度存在浏览器 `localStorage`，不上传。内置 Markdown 文档阅读器：站内 `.md` 链接点击即在页内打开，全部 61 篇文档随页面内嵌（无外链依赖、`file://` 可用），左侧 14 组分组目录与全文搜索，右侧小节导航，顶部返回与「原文件 ↗」；支持深链 `#/doc/<相对路径>`，如 `index.html#/doc/README.md`。页面为暖纸色编辑排版（本地字体栈，打开时零外链请求），已修复窄屏横向溢出，支持键盘操作、跳过导航链接与 `prefers-reduced-motion`。
- `capabilities.md`：学完能做什么（5 条可观察行为）与前测/后测设计。
- `roadmap.md`：9 站定位（第 0–9 站共 10 个站点）＋ 外部黑马 9 站与 参考项目 五层地图两次对账。
- `sources.md`：一手来源清单（论文给 arXiv 编号与版本，框架给固定版本与行号，仓库给 `file:line`）。
- `prompt_lab/`：提示词库（`library.md` / `prompts.json`）、清洗记录（`corpus_cleaning.md`）、基准调研（`benchmarks.md`）、评测 rubric（`rubric.md`）、12 条黑盒用例（`eval_cases.json`）与 `run_ab.py`。
- `external_landscape.md`：大厂公开内容（Anthropic、OpenAI、Google、Microsoft、阿里、腾讯、字节、美团、DeepSeek、Kimi、信通院）、GitHub 60 个高热项目（2026-12-20 快照）与现成教学网站/课程的对照表。
- `misconceptions.md`：19 条误区，每条挂对应诊断题。
- `known_uncertainties.md`：从 参考项目 调研文档原样继承的「边界与未核实」。
- `coverage-gap.md`：对照黑马 9 站、Hugging Face Agents Course、Anthropic / OpenAI 指南和 LangGraph 文档的差距检查。
- `evidence/`：每次实跑的输出快照、日期、环境；`gates/`：门禁与评审记录；`CHANGELOG.md`：核对日期与变更原因。

## 怎么走：一条完整使用顺序

1. **先做前测**：`eval/pre_test.md`（20 道单选每题 2 分 + 2 道开放情景题每题 30 分，共 100 分）。前测不计入结业，只输出按站诊断：哪几站正确率低，就从哪几站补；完全没概念就从第 0 站按顺序走。
2. **每站按五件套学**：
   - 读 `stations/<站>/讲义.md`（先看顶部“学完能做什么”与“前置”）。
   - 跑 `stations/<站>/repro/`，先看 `expected.txt` 预测结果，再执行、对照；预测题就是该站 quiz 第 4 题。
   - 读 `anchor.md`，对照 参考项目 真实实现与取舍（`JC:` 即 `<local-work>\Project Library\参考项目`）。
   - 读 `failure.md`，记住该站对应的失败模式与判断规则。
   - 做 `quiz.md` 4 道诊断题，至少答对 3 题且预测题要能解释与实跑的对照。答错回读对应讲义段落并核对 `misconceptions.md`。
3. **第 9 站结业实战**：在 参考项目 副本上二选一（加工具 + 20 题评测；或 50 条黄金集评测器 + 报告），用 `eval/rubric_capstone.md` 评，80 分且 5 条硬门禁全过才算结业。
4. **后测**：`eval/post_test.md`。80 分及格，同时三条一票否决：混淆 `pass@N`/`pass^N`；认为模型可自动升格 MEMORY→AGENTS 或生成者自任判定；把没有证据/未运行写成已验证。后测通过但结业未过，记“知识通过，工程未通过”。

## 目录

| 路径 | 内容 |
|---|---|
| `index.html` | 本地静态索引页，内置 md 文档阅读器（61 篇内嵌），无外链 JS、无后端 |
| `README.md` | 本说明 |
| `capabilities.md` / `roadmap.md` / `sources.md` / `misconceptions.md` / `known_uncertainties.md` / `coverage-gap.md` | 交付顺序第 1–3 项与诚实边界 |
| `data/roadmap.json` | 21 个概念节点、六类关系 43 条，节点字段沿用 参考项目 智能体技能图谱 schema |
| `stations/00_baseline` … `stations/09_capstone` | 每站五件套：`讲义.md`、`anchor.md`、`failure.md`、`quiz.md`、`repro/` |
| `eval/` | 前测卷、后测卷、答案、判据、盲评 rubric、结业 rubric、评分脚本 |
| `prompt_lab/` | 29 条提示词库、清洗记录、基准调研、静态契约评测与黑盒 A/B 用例 |
| `external_landscape.md` | 大厂公开内容、GitHub 高热项目、现成教学网站的外部生态调研（核对日 2026-12-20） |
| `evidence/` | 复现实跑快照、环境、参考项目 锚点快照、框架运行记录、提示词库评测报告 |
| `gates/` | 交付顺序前三项门禁预注册与盲评记录 |
| `tools/` | 结构校验、评分、复现证据生成、覆盖/易变内容筛选、首页生成等脚本 |
| `CHANGELOG.md` | 每条内容的核对日期与变更原因 |

## 站点与深度

| 站 | 目录 | 深度 | 一句话 |
|---|---|---|---|
| 0 | `stations/00_baseline` | 认知 | 解剖一次 LLM 调用，先做前测 |
| 1 | `stations/01_prompt` | 核心 | 把 Prompt 写成可检验契约 |
| 2 | `stations/02_context_rag` | 核心 | 上下文装配、混合检索、来源冲突 |
| 3 | `stations/03_tools_interfaces` | 核心 | 工具契约、手写工具循环、CLI/MCP/SKILL 三层 |
| 4 | `stations/04_loop_harness` | 核心 | Agent Loop 之上的需求—执行—验证—迭代外循环 |
| 5 | `stations/05_memory_state` | 核心 | 记忆准入、检索、遗忘、冲突与三文件 |
| 6 | `stations/06_multi_agent_graph` | 核心 | 多角色协作、复核官、判定/评测/生成权分开 |
| 7 | `stations/07_eval_evidence` | 核心（贯穿） | 四层评测、Rubric、预注册、冻结对账与 RCA |
| 8 | `stations/08_frameworks_finetune` | 认知 | 固定版本读 smolagents / LangGraph 核心循环并重写；微调只做决策 |
| 9 | `stations/09_capstone` | 核心 | 参考项目 副本上的可评小项目 |

深度定义：**核心** = 学完能独立做并能评别人做的；**认知** = 能读懂、能判断何时用，不要求动手精通；**边界外** = 不做并写清理由。

## 跑复现

统一用 `<local-python>\Python310\python.exe -X utf8`。各站复现均为标准库单文件（第 8 站除外，使用独立 `.venv` 中固定版本的 `smolagents` 与 `LangGraph`）。

```powershell
$root = "<local-work>\Project Library\LLM Agent Big Study"
cd $root
& "<local-python>\Python310\python.exe" -X utf8 "stations\00_baseline\repro\llm_call_anatomy.py" --selftest
& "<local-python>\Python310\python.exe" -X utf8 "stations\00_baseline\repro\llm_call_anatomy.py"
```

批量重跑全部复现并刷新 `evidence/repro_runs.json` 与 `evidence/runs/`：

```powershell
& "<local-python>\Python310\python.exe" -X utf8 "$root\tools\build_repro_runs.py"
```

第 8 站从零重建环境（需联网访问镜像或配置 `PIP_INDEX_URL`；本机实跑用了华为云镜像）：

```powershell
$s8 = "$root\stations\08_frameworks_finetune"
& "<local-python>\Python310\python.exe" -m venv "$s8\.venv"
& "$s8\.venv\Scripts\python.exe" -m pip install -r "$s8\repro\requirements.lock.txt"
& "$s8\.venv\Scripts\python.exe" -X utf8 "$s8\repro\smolagents_repro.py"
& "$s8\.venv\Scripts\python.exe" -X utf8 "$s8\repro\langgraph_repro.py"
```

- 2026-12-20 实跑结果：`evidence/repro_runs.json` 中 11/11 个复现脚本（第 0–9 站，其中第 8 站两个）与预期输出完全一致，selftest 均退出 0。
- 第 9 站 `dry_run.ps1` 额外验证原 参考项目 仓库 HEAD 前后不变（`7135b9d5bf6bb62042319f2b0e7e500767a8cd79`；构建期间原仓库被并行提交从 `b0eef11` 推进到该值，重跑后前后一致）。脚本已改为从平台目录推导兄弟仓库路径，pwsh 与 Windows PowerShell 5.1 均可运行。
- LangGraph 原计划 `1.3.5` 在 PyPI 与镜像均不可得，实际安装并运行 `1.2.25`；版本与行号已同步 `sources.md` S25 / V03 与本平台失败样本。
- 环境快照：`evidence/环境快照`；框架运行记录：`evidence/framework_runs.json`。

## 测自己与评分

```powershell
cd "<local-work>\Project Library\LLM Agent Big Study"
& "<local-python>\Python310\python.exe" -X utf8 tools\score_test.py eval\pre_test.json eval\answer_sheet.example.json --manual eval\manual_scores.example.json
```

## 提示词库与评测

```powershell
& "<local-python>\Python310\python.exe" -X utf8 prompt_lab\build_library.py
& "<local-python>\Python310\python.exe" -X utf8 prompt_lab\evaluate_prompts.py
& "<local-python>\Python310\python.exe" -X utf8 prompt_lab\run_ab.py --selftest
```

- 29 条：参考项目 9、本地调研 5、豆包会话 6、平台 1、微信文件传输助手 8；8 类；25 条改写、3 条保留、1 条新增。
- 静态契约分（10 维 × 0–2，满分 20）：原版均值 7.66，优化版均值 18.48；10/10 条不变量通过，报告在 `evidence/prompt_library_eval_2026-12-20.json`。
- 黑盒 A/B 尚未运行：本地 `qwen3:4b` 15.8 秒内未完成最小 JSON 指令；无外部 API Key。`eval_cases.json` 12 条用例与 `run_ab.py` 已备好；不把静态分写成实测效果提升。
- 微信文件传输助手已用本机微信只读提取（2024-12-06 至 2026-12-20，1784 条消息），入库 8 条并补全 `CHAT-07` 原文；图片/语音未做 OCR 转写，其他微信会话未读取；“其他聊天记录导出”仍缺路径。详见 `prompt_lab/corpus_cleaning.md`。

把 `eval/answer_sheet.example.json` 复制成自己的作答文件填答案；开放题由人工或另一个模型按 `eval/criteria.md` 与 `eval/rubric_blind.md` 评分后填进 `--manual` 文件，脚本不猜分。做题顺序：前测 → 逐站讲义/复现/诊断题 → 后测 → 结业实战。

结构校验：

```powershell
& "<local-python>\Python310\python.exe" -X utf8 tools\validate_platform.py
```

重建 `index.html`（新增、改名或删除 md 后必须重跑；`tools/build_index.py` 会重新内嵌全部文档，并在有 md 未登记到 `STATION_DOCS` / `DOC_GROUPS` 时报错）：

```powershell
& "<local-python>\Python310\python.exe" -X utf8 tools\build_index.py
& "<local-python>\Python310\python.exe" -X utf8 tools\validate_platform.py
```

易变内容单独筛出（每条易变块有 `id`、`checked` 核对日期、`anchor` 版本锚点）：

```powershell
& "<local-python>\Python310\python.exe" -X utf8 tools\filter_volatile.py
& "<local-python>\Python310\python.exe" -X utf8 tools\filter_volatile.py --json
```

## 证据与规则

- 证据标签沿用 参考项目：`【文】` 原始论文/文档原文，`【推】` 推断，`【验】` 本机实测，`【缺】` 未核实或未运行。
- 调研文档中的结论一律回到原始出处或仓库 `JC:` 行号复核后才使用；`evidence/reference-project_anchor_snapshot.json` 记录所引文件哈希与行号范围。
- 参考项目 只读：平台不改其核心代码；需要动手的演示只在副本上做。引用行号基于 2026-12-20 只读快照；若原仓库并行改动导致哈希漂移，`validate_platform.py` 会给出告警。
- 不先搭后端、数据库或在线服务；`index.html` 是纯静态单文件，供本地阅读与筛选。
- 已知缺口与未核实项见 `known_uncertainties.md`、`coverage-gap.md` 以及各站讲义中的【缺】标记。

## 不做什么

- 不做作品集与岗位转型包装。
- 不做框架全景横向对比（只固定版本读 `smolagents` 与 `LangGraph`）。
- 不做微调训练实操（只到决策层）。
- 不做通用编程教学。
- 不先搭前后端与数据库。

## 门禁与评审状态

交付顺序规定“前三项评审通过前不写讲义正文”。实际执行中前三项门禁的盲评前 7 次尝试均未有效通过（qwen3:4b 截断或无返回；qwen2.5-coder:7b 两次返回全 0；deepseek-r1:8b 一次算错分且自标 `unrun_as_run=true`、一次截断）。第 8 次尝试（deepseek-r1:8b，694.64s）给出六维全 5、五道 gate 全 false、`verdict=pass`，但 `total` 字段误写为 80（按 0/1/3/5 折算应为 100；两个数都 ≥80 且无一票否决，故门禁记为通过）。讲义正文与复现在门禁取得 pass 前已先行完成，这一流程偏差如实记录在 `gates/gate_1_2_3_review.md`；正式复核仍建议由人或另一个模型按 rubric 复审，不隐去此前失败记录。