![LLM Agent Big Study 封面：从会用大模型，到真正会做 LLM Agent。五层骨架 Prompt → Context → Harness → Loop → Graph 对应第 1 至第 9 站；每站五件套：讲义、可运行复现、真实锚点、失败样本、诊断题。](assets/readme/hero.svg)

# LLM Agent Big Study

**让AI更会用AI。** 从会用大模型，到真正理解并会做 LLM Agent。

本地静态学习平台：五层深度骨架（Prompt → Context → Harness → Loop → Graph）＋ 按题面编号的第 0–9 站路线。每站固定五件套：讲义、可运行复现、真实项目锚点、失败样本、诊断题。另有 `prompt_lab/`：64 条提示词结构化库、随手记汇总、第三/四批盘点、清洗记录、基准调研、预注册 A/B 用例与入库方案；`external_landscape.md`：大厂公开实践、GitHub 高热项目与现成教学网站调研。无后端、无数据库、不依赖在线大模型；除第 8 站外，复现只靠标准库即可确定性跑通。

作者：池鱼cy

> 锚点引用来自一个真实的招聘匹配 Agent 工程（下称「参考项目」，原仓库不随本作品分发）。`REF:path:line` 表示参考项目的文件与行号；行号以只读快照 `evidence/anchor_snapshot.json` 记录的哈希与范围为准。

## 它长什么样

![Light 模式首页：左侧目录、十站路线、五层嵌套、概念依赖图与对齐网格提示词库](assets/readme/site-home.png)

![Light 模式文档阅读器：左侧分组目录与全文搜索，右侧小节导航，正文是内嵌的 Markdown 文档](assets/readme/site-reader.png)

`index.html` 是单个静态文件：双击打开即可，一页看全路线、五层嵌套、21 个概念节点与 43 条关系、对账与评测入口；全部文档随页面内嵌（无外链依赖、`file://` 可用）。皮肤两套（Light / Night），顶栏切换；字体与排布参照 Claude / ChatGPT 文档：衬线标题、无衬线正文、窄栏阅读与右侧小节导航；64 条提示词是对齐网格卡片，可切中文/English，可搜索并按分类、来源、处置筛选，【】与 [] 为待填字段。内置阅读器：站内 `.md` 页内打开，左侧目录与搜索，右侧小节导航；支持深链 `#/doc/<相对路径>`，如 `index.html#/doc/README.md`。文末列全部文档索引。

## 五层骨架：嵌套，不是并列

![五层骨架：Prompt、Context、Harness、Loop、Graph 是嵌套关系，不是并列模块；每层回答一个问题，并对应到各站](assets/readme/layers.svg)

| 层 | 回答的问题 | 站 |
|---|---|---|
| Prompt | 这一次怎么说 | 第 1 站 |
| Context | 模型知道什么 | 第 2、5 站 |
| Harness | 在什么环境里干、干完怎么验 | 第 3、4、7 站 |
| Loop | 系统自己发现改进点、自己跑一轮、自己验 | 第 4、9 站 |
| Graph | 用什么治理结构防止 Loop 跑偏 | 第 6、7、9 站 |

外层不替代内层：没有好的 Context，Harness 只是空壳；没有好的 Harness，Loop 只会放大错误；没有 Graph，Loop 会只讨好评测集。第 0 站是前提，第 7 站横切验证每一层，第 8 站回看框架，第 9 站集成。

## 十站路线

![十站路线：00 基线、01 Prompt、02 Context、03 工具、04 Loop、05 记忆、06 多智能体、07 评测、08 框架、09 综合实战](assets/readme/stations.svg)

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
| 9 | `stations/09_capstone` | 核心 | 参考项目副本上的可评小项目 |

深度定义：**核心** = 能独立做并能评别人做的；**认知** = 能读懂、能判断何时用，不要求动手精通；**边界外** = 不做并写清理由。

## 一站怎么学：五件套

![一站五件套：讲义、复现、锚点、失败样本、诊断题；证据标签分【文】【推】【验】【缺】](assets/readme/workflow.svg)

1. **读讲义**：读 [`stations/<站>/讲义.md`](stations/01_prompt/讲义.md)，先看顶部“学完能做什么”与“前置”。
2. **跑复现**：跑 `stations/<站>/repro/`，先看 `expected.txt` 预测结果，再执行、对照；预测题就是该站 quiz 第 4 题。
3. **读锚点**：读 `stations/<站>/anchor.md`，对照参考项目的真实实现与取舍（`REF:` 指向参考项目文件与行号）。
4. **读失败样本**：读 `stations/<站>/failure.md`，记住该站对应的失败模式与判断规则。
5. **做诊断题**：做 `stations/<站>/quiz.md`（每站 4–5 题），至少答对四分之三且预测题要能解释与实跑的对照。答错回读对应讲义段落并核对 [`misconceptions.md`](misconceptions.md)。

## 怎么用：从零到综合实战

1. **先做前测**：[`eval/pre_test.md`](eval/pre_test.md)（20 道单选每题 2 分 + 2 道开放情景题每题 30 分，共 100 分）。前测不计入综合实战，只输出按站诊断：哪几站正确率低，就从哪几站补；完全没概念就从第 0 站按顺序走。
2. **逐站按五件套学**：讲义 → 复现 → 锚点 → 失败样本 → 诊断题（见上一节）。
3. **第 9 站综合实战**：在参考项目副本上二选一（加工具 + 20 题评测；或 50 条黄金集评测器 + 报告），用 [`eval/rubric_capstone.md`](eval/rubric_capstone.md) 评，80 分且 5 条硬门禁全过才算完成。
4. **后测**：[`eval/post_test.md`](eval/post_test.md)。80 分及格，同时三条一票否决：混淆 `pass@N`/`pass^N`；认为模型可自动升格 MEMORY→AGENTS 或生成者自任判定；把没有证据/未运行写成已验证。后测通过但综合实战未过，记“知识通过，工程未通过”。

## 目录

| 路径 | 内容 |
|---|---|
| `index.html` | 纯静态索引页，内置 Markdown 文档阅读器（全部文档内嵌），无外链 JS、无后端 |
| [`capabilities.md`](capabilities.md) | 学完能做什么（5 条可观察行为）与前测/后测设计 |
| [`roadmap.md`](roadmap.md) | 10 个站点定位 ＋ 外部基线 9 站与参考项目五层地图两次对账 |
| [`sources.md`](sources.md) | 一手来源清单（论文给 arXiv 编号与版本，框架给固定版本与行号，参考项目给 `REF:` 行号） |
| `stations/00_baseline` … `stations/09_capstone` | 每站五件套：`讲义.md`、`anchor.md`、`failure.md`、`quiz.md`、`repro/` |
| [`eval/`](eval/pre_test.md) | 前测卷、后测卷、答案、判据、盲评 rubric、综合实战 rubric、评分脚本，以及实证路径与 A2/A3/A4/v2 复核记录（`eval/personal_paths.md`，助手本机代跑，待用户审阅） |
| [`prompt_lab/`](prompt_lab/README.md) | 64 条提示词库（`library.md` / `prompts.json`）、随手记思路汇总（`notes_ideas.md`）、第三批至第五批材料盘点（`notes_batch3.md` / `notes_batch4.md` / `notes_batch5.md`）、第四批逐项落地闭环（`closure_batch4.md`）、材料入库方案（`intake_playbook.md`）、清洗记录、基准调研、静态契约评测与黑盒 A/B 用例 |
| [`external_landscape.md`](external_landscape.md) | 大厂公开内容（Anthropic、OpenAI、Google、Microsoft、阿里、腾讯、字节、美团、DeepSeek、Kimi、信通院）、GitHub 60 个高热项目与现成教学网站/课程的对照表 |
| [`misconceptions.md`](misconceptions.md) | 19 条误区，每条挂对应诊断题 |
| [`known_uncertainties.md`](known_uncertainties.md) | 参考项目调研文档中继承下来的「边界与未核实」 |
| [`coverage-gap.md`](coverage-gap.md) | 对照外部 9 站基线、Hugging Face Agents Course、Anthropic / OpenAI 指南和 LangGraph 文档的差距检查 |
| [`research/agent_surface_and_rea/`](research/agent_surface_and_rea/README.md) | 指令面治理调研：报告、证据、REA skill 逆向拆解与 85 个界面交互术语 |
| [`research/hello_agents/`](research/hello_agents/拆解报告.md) | hello-agents 深度拆解：固定 commit 的章节/代码行号、吸收与不做判断、证据 JSON |
| `data/roadmap.json` | 21 个概念节点、六类关系 43 条，节点字段沿用智能体技能图谱 schema |
| `data/intake_ledger.json` | 材料入库台账：批次、条目编号、处置、落点、去重对象、核验状态；`tools/intake_check.py` 校验 |
| `evidence/` | 每次实跑的输出快照、环境、锚点快照、框架运行记录、提示词库评测报告与审计报告；`evidence/personal_runs/` 放实证路径模板、预注册快照、输出哈希链与产物（助手本机代跑，待用户审阅） |
| `tools/` | 结构校验、评分、复现证据生成、覆盖/易变内容筛选、指令面审计、首页生成、本人实证校验与 A/B 汇总等脚本；`tools/index_template/` 为首页模板 |
| `assets/readme/` | 本页用到的 SVG 图与站点截图 |
| [`CHANGELOG.md`](CHANGELOG.md) | 公开版整理说明 |

## 跑复现

以下命令在项目根目录执行，`python` 指你本地的 Python 3.10 解释器。

```powershell
python -X utf8 stations/00_baseline/repro/llm_call_anatomy.py --selftest
python -X utf8 stations/00_baseline/repro/llm_call_anatomy.py
```

批量重跑全部复现并刷新 `evidence/repro_runs.json` 与 `evidence/runs/`：

```powershell
python -X utf8 tools/build_repro_runs.py
```

第 8 站从零重建环境（需联网访问镜像或配置 `PIP_INDEX_URL`）：

```powershell
python -m venv stations/08_frameworks_finetune/.venv
stations/08_frameworks_finetune/.venv/Scripts/python.exe -m pip install -r stations/08_frameworks_finetune/repro/requirements.lock.txt
stations/08_frameworks_finetune/.venv/Scripts/python.exe -X utf8 stations/08_frameworks_finetune/repro/smolagents_repro.py
stations/08_frameworks_finetune/.venv/Scripts/python.exe -X utf8 stations/08_frameworks_finetune/repro/langgraph_repro.py
```

- 实跑结果：`evidence/repro_runs.json` 中 13/13 个复现脚本（第 0–9 站，第 2、4、8 站各两个）与预期输出完全一致，selftest 均退出 0。
- 第 9 站 `dry_run.ps1` 在参考项目副本上验证仓库 HEAD 前后不变；参考项目路径可用环境变量 `REFERENCE_REPO` 指定，默认取相邻目录 `参考项目`。pwsh 与 Windows PowerShell 5.1 均可运行。
- 框架固定为 `smolagents==1.26.1` 与 `langgraph==1.2.25`；版本、commit 与行号已同步 `sources.md` 与本平台失败样本。
- 环境快照：`evidence/environment.json`；框架运行记录：`evidence/framework_runs.json`。

## 测自己与评分

```powershell
python -X utf8 tools/score_test.py eval/pre_test.json eval/answer_sheet.example.json --manual eval/manual_scores.example.json
```

把 `eval/answer_sheet.example.json` 复制成作答文件填答案；开放题由人工或另一模型按 `eval/criteria.md`、`eval/rubric_blind.md` 评分后填进 `--manual`，脚本不猜分。

## 提示词库与评测

```powershell
python -X utf8 prompt_lab/build_library.py
python -X utf8 prompt_lab/evaluate_prompts.py
python -X utf8 prompt_lab/run_ab.py --selftest
```

- 64 条：参考项目 9、独立调研 5、对话记录 6、平台原创 13、随手记 31；10 类；42 条改写、3 条保留、19 条新增。中英双语唯一源 `prompt_lab/prompts.json`，`library.md` 由 `build_library.py` 生成。
- 静态契约分（10 维 × 0–2，满分 20）：原版均值 5.02，优化版均值 19.02，均值差 +14.00；10/10 条不变量通过，报告在 `evidence/prompt_library_eval.json`。
- 非提示词形态的思路与前几批盘点收在 `prompt_lab/notes_ideas.md`、`notes_batch3.md`、`notes_batch4.md`、`notes_batch5.md`。
- 前两轮 19 条随手记条目的进一步归纳（六类触发场景、五段式母版、原话到原则、七个反模式、长度账与归档判断）见 `prompt_lab/synthesis.md`；第三批 6 条见 `prompt_lab/notes_batch3.md`，第四批 6 条见 `prompt_lab/notes_batch4.md`。
- 批次入库机制：`data/intake_ledger.json`、`tools/intake_check.py`、`prompt_lab/intake_playbook.md` 与第四批逐项闭环 `prompt_lab/closure_batch4.md`（48 项：材料 → 落点 → 验证）。
- 黑盒 A/B 由助手在本机 Ollama 代跑（`operator=assistant`，待审阅）：`qwen2.5-coder-local:7b` 72 份输出 0.5000/0.4167→0.5833/0.5833，`minicpm-v:8b` 0.5000/0.5000→0.5833/0.4167，`qwen3:4b`（原生 `/api/chat` `think=false`）0.5000/0.5000→0.5000/0.4167（pass@3/pass^3）；A3 69/72 次因自我推理截断；A4（`deepseek-r1:8b`）70 份非空+2 次空答按「空答计未通过」记 ready，0.5833/0.2500→0.7500/0.6667（事后口径）；E03 v2 复核 A/A2/A3/A4 汇总均不变。小样本与规则断言，不外推；详见 `eval/personal_paths.md`。
- 路径 C 扩展：第 8 章补装 `qdrant-client` 重跑，Neo4j/TF-IDF 未 `fit()`/gradio 接口仍阻断；第 10 章 01/11/12/13/14_test 跑通，第 10–12 章其余按外部依赖阻断；G9 BFCL 单轮七类 1390 条官方 AST 评分：`simple_python` 366/400、`simple_java` 50/100、`simple_javascript` 38/50、`multiple` 183/200、`parallel` 147/200、`parallel_multiple` 160/200、`irrelevance` 169/240（详见 `coverage-gap.md`）；A4 见 `eval/personal_paths.md`。
- 来源构成与筛选口径见 `prompt_lab/corpus_cleaning.md`：原始文本、转写版本与去重合并都逐条登记，不补写未取得的材料。

## 结构与首页构建

结构校验：

```powershell
python -X utf8 tools/validate_platform.py
```

校验脚本默认不依赖参考项目；查快照哈希漂移可设 `REFERENCE_REPO` 指向其根目录。同时调用指令面审计、材料台账与实证路径校验，也可单独运行：

```powershell
python -X utf8 tools/audit_agent_surface.py --check
python -X utf8 tools/intake_check.py --check
python -X utf8 tools/personal_paths_check.py --check
```

重建 `index.html`（新增、改名或删除 md 后必须重跑；`tools/build_index.py` 会重新内嵌全部文档，并在有 md 未登记到 `DOC_GROUPS` 时报错）：

```powershell
python -X utf8 tools/build_index.py
python -X utf8 tools/validate_platform.py
```

易变内容单独筛出（每条易变块有 `id` 与 `anchor` 版本锚点）：

```powershell
python -X utf8 tools/filter_volatile.py
python -X utf8 tools/filter_volatile.py --json
```

## 证据与规则

- 证据标签：`【文】` 原始论文/文档原文，`【推】` 推断，`【验】` 实际运行验证，`【缺】` 未核实或未运行。
- 调研文档中的结论一律回到原始出处或参考项目 `REF:` 行号复核后才使用；`evidence/anchor_snapshot.json` 记录所引文件哈希与行号范围。
- 参考项目只读：平台不改其核心代码；动手演示只在副本上做。哈希漂移时可设 `REFERENCE_REPO` 跑 `validate_platform.py` 看告警。
- 不先搭后端、数据库或在线服务；`index.html` 是纯静态单文件。
- 已知缺口与未核实项见 `known_uncertainties.md`、`coverage-gap.md` 以及各站讲义中的【缺】标记。

## 不做什么

- 不做作品集与岗位转型包装。
- 不做框架全景横向对比（只固定版本读 `smolagents` 与 `LangGraph`）。
- 不做微调训练实操（只到决策层）。
- 不做通用编程教学。

## 评审状态

内容在写讲义前先冻结判据与盲评 rubric；模型盲评未作为稳定结论发布，引用前建议独立评审者按 `eval/rubric_blind.md` 复核。

---

作者：池鱼cy · 让AI更会用AI