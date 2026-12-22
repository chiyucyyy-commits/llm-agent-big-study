![LLM Agent Big Study 封面](assets/readme/hero.svg)

# LLM Agent Big Study

**让AI更会用AI。** 从会用大模型，到真正理解并会做 LLM Agent。

[![在线浏览](https://img.shields.io/badge/在线阅读-GitHub%20Pages-2ea44f?logo=github)](https://chiyucyyy-commits.github.io/llm-agent-big-study/)
[![CI 校验](https://github.com/chiyucyyy-commits/llm-agent-big-study/actions/workflows/validate.yml/badge.svg)](https://github.com/chiyucyyy-commits/llm-agent-big-study/actions/workflows/validate.yml)
[![代码许可证 MIT](https://img.shields.io/badge/代码-MIT-blue)](LICENSE)
[![讲义与文档 CC BY 4.0](https://img.shields.io/badge/讲义与文档-CC%20BY%204.0-lightgrey)](LICENSE-CONTENT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)

**仓库地址**：<https://github.com/chiyucyyy-commits/llm-agent-big-study>
**在线阅读**：<https://chiyucyyy-commits.github.io/llm-agent-big-study/>（也可 clone 后直接用浏览器双击根目录 `index.html`，零外链依赖、离线可用）

> **English overview**: An offline, zero-dependency Chinese study manual for reliable LLM agents: 10 stations across 5 nested layers (Prompt / Context / Harness / Loop / Graph) with stdlib reproductions, failure cases, quizzes, and a 64-entry bilingual prompt library. Code is MIT; text is CC BY 4.0. Issues and PRs welcome.

纯静态学习平台：五层骨架（Prompt → Context → Harness → Loop → Graph）＋ 第 0–9 站路线，每站五件套。无后端、不依赖在线大模型；除第 8 站外复现只靠标准库跑通。另有 `prompt_lab/` 64 条双语提示词库与 [`docs/external_landscape.md`](docs/external_landscape.md) 外部生态调研。

作者：池鱼cy

> **关于「参考项目」锚点的边界（首次阅读请知悉）**：锚点引用来自作者一个真实的招聘匹配 Agent 工程（下称「参考项目」，因含私有业务数据，原仓库**不随本作品分发**）。`REF:path:line` 表示参考项目的文件与行号；行号与首尾行摘录以只读快照 `evidence/anchor_snapshot.json` 记录的哈希和范围为准。即使你没有参考项目源码，所有讲义、**11 个标准库复现脚本**、提示词库、前后测和**第 9 站公开靶子综合实战**都可以独立运行与完成；锚点表格在页内也已转换为可读的机制名称与取舍说明。第 9 站公开靶子方案见 [`stations/09_capstone/讲义.md`](stations/09_capstone/讲义.md) §7。

## 它长什么样

![Light 模式首页](assets/readme/site-home.png)

![Light 模式文档阅读器](assets/readme/site-reader.png)

`index.html` 是单个静态文件：双击即可离线打开（`file://` 可用、无外链 JS）。一页看全 21 个概念节点与 43 条关系；皮肤 Light / Night 可切；64 条中英提示词可搜索筛选、一键复制；阅读器支持目录、全文搜索与深链 `#/doc/…`。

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
3. **读锚点**：读该站锚点篇，对照参考项目的真实实现与取舍（“参考项目·模块（L行号）”即源码定位）。
4. **读失败样本**：读该站失败样本篇，记住该站对应的失败模式与判断规则。
5. **做诊断题**：做该站诊断题（每站 4–5 题），至少答对四分之三且预测题要能解释与实跑的对照。答错回读对应讲义段落并核对 [《误区清单》](docs/misconceptions.md)。

## 怎么用：从零到综合实战

1. **先做前测**：[`eval/pre_test.md`](eval/pre_test.md)（20 道单选每题 2 分 + 2 道开放情景题每题 30 分，共 100 分）。前测不计入综合实战，只输出按站诊断：哪几站正确率低，就从哪几站补；完全没概念就从第 0 站按顺序走。
2. **逐站按五件套学**：讲义 → 复现 → 锚点 → 失败样本 → 诊断题（见上一节）。
3. **第 9 站综合实战**：二选一场景——在参考项目副本上做（仅作者本机可跑），或在**公开靶子**（`hello-agents` 第 7 章计算器工具，任何人可 clone、离线无需 API Key）的副本上做：加/改工具 + 20 题评测，或 50 条黄金集评测器 + 报告。用 [`eval/rubric_capstone.md`](eval/rubric_capstone.md) 评，80 分且 5 条硬门禁全过才算完成。外部学习者直接看讲义 §7 的公开靶子步骤。
4. **后测**：[`eval/post_test.md`](eval/post_test.md)。80 分及格，同时三条一票否决：混淆 `pass@N`/`pass^N`；认为模型可自动升格 MEMORY→AGENTS 或生成者自任判定；把没有证据/未运行写成已验证。后测通过但综合实战未过，记“知识通过，工程未通过”。

## 目录

| 路径 | 内容 |
|---|---|
| `index.html` | 单文件阅读器（公开文档内嵌） |
| `docs/` | 项目文档总索引（见 `docs/README.md`）与开源参考原型对照 |
| `stations/00_baseline` … `stations/09_capstone` | 十站五件套（讲义、锚点、失败样本、诊断题、`repro/`） |
| `eval/`、`prompt_lab/` | 前后测与 rubric；提示词库（源文件 `prompt_lab/prompts.json`）与评测 |
| `research/`、`data/`、`evidence/`、`tools/` | 外部拆解、概念图与台账、实跑快照、构建与门禁脚本 |

生态对照、误区、不确定项与差距分别见 [生态调研](docs/external_landscape.md)、[误区清单](docs/misconceptions.md)、[已知不确定](docs/known_uncertainties.md)、[覆盖差距](docs/coverage-gap.md)。

## 跑复现

需要 Python 3.10+（标准库即可，无需安装任何第三方包或配置 API Key）。以下命令在项目根目录执行，Windows PowerShell、macOS/Linux bash 与 Git Bash 通用：

```bash
python -X utf8 stations/00_baseline/repro/llm_call_anatomy.py --selftest
python -X utf8 stations/00_baseline/repro/llm_call_anatomy.py
```

第 9 站公开靶子（离线评测 `hello-agents` 第 7 章计算器契约，无需参考项目）：

```bash
python -X utf8 stations/09_capstone/repro/calc_bench.py --selftest
# 克隆公开靶子后跑基线：
git clone --no-checkout https://github.com/datawhalechina/hello-agents.git ha_ch7_target
git -C ha_ch7_target checkout 8e7cfaac1449512e12d85d8bf10271bfa39a8b9e -- code/chapter7/my_calculator_tool.py
python -X utf8 stations/09_capstone/repro/calc_bench.py --target ha_ch7_target/code/chapter7/my_calculator_tool.py --out my_baseline.json
# 也可以直接看内置参考实现的满分输出：
python -X utf8 stations/09_capstone/repro/calc_bench.py --target reference
```

完整公开靶子修复步骤与评分映射见 [第 9 站讲义](stations/09_capstone/讲义.md) §7。

批量重跑全部复现并刷新 `evidence/repro_runs.json` 与 `evidence/runs/`：

```powershell
python -X utf8 tools/build_repro_runs.py
```

- 实跑结果：`evidence/repro_runs.json` 中 13/13 个复现脚本与预期输出一致，selftest 均退出 0。离线一键自检（11 个标准库复现 + 公开靶子）运行 `python -X utf8 tools/check_repro_offline.py`。
- 第 8 站框架复现需联网建 venv 安装 `smolagents==1.26.1` 与 `langgraph==1.2.25`（锁文件 `stations/08_frameworks_finetune/repro/requirements.lock.txt`），步骤见[第 8 站讲义](stations/08_frameworks_finetune/讲义.md)。
- 第 9 站 `dry_run.ps1` 在参考项目副本上验证原仓库 HEAD 不变（外部学习者请改用上面的公开靶子命令）。环境快照见 `evidence/environment.json` 与 `evidence/framework_runs.json`。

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

- 64 条：参考项目 9、独立调研 5、对话记录 6、平台原创 13、随手记 31（共 64 条提示词，中英双语）。
- 静态契约分（10 维 × 0–2，满分 20）：原版均值 5.02，优化版均值 19.02，均值差 +14.00；10/10 条不变量通过，报告在 `evidence/prompt_library_eval.json`。
- 非提示词思路与跨批归纳在 `prompt_lab/notes/`，各批次盘点与落地闭环在 `prompt_lab/batches/`。
- 批次入库台账与机制见 `data/intake_ledger.json`、`tools/intake_check.py`、`prompt_lab/intake_playbook.md`；来源清洗口径见 `prompt_lab/corpus_cleaning.md`。
- 黑盒 A/B（本地 Ollama 小模型代跑，`operator=assistant`，待用户审阅）：12 条规则断言、小样本不外推；逐模型 `pass@3`/`pass^3` 数字、截断与口径说明见 [`eval/personal_paths.md`](eval/personal_paths.md)。路径 C 外部项目重跑与 G9 BFCL 七类 1390 条单轮离线 AST 评分见 [`docs/coverage-gap.md`](docs/coverage-gap.md) 与[拆解报告](research/hello_agents/拆解报告.md)。

## 结构与首页构建

结构校验：

```powershell
python -X utf8 tools/repo_hygiene_check.py
python -X utf8 tools/validate_platform.py
```

校验脚本默认不依赖参考项目；设 `REFERENCE_REPO` 指向其根目录可查快照哈希漂移。新增、改名或删除 md 后必须重跑 `python -X utf8 tools/build_index.py` 重建 `index.html`（未登记到 `DOC_GROUPS` 会报错）；易变块筛选见 `tools/filter_volatile.py`。

## 证据与规则

- 证据标签：`【文】` 原文、`【推】` 推断、`【验】` 实跑、`【缺】` 未核实；结论回到一手出处或 `REF:` 行号复核。
- 参考项目只读、改动只在副本；`evidence/anchor_snapshot.json` 记录哈希与行号范围（设 `REFERENCE_REPO` 可跑 `validate_platform.py` 查漂移）。
- 已知缺口与不做项（求职包装、框架全景对比、微调实操、通用编程教学）见[已知不确定](docs/known_uncertainties.md)与[覆盖差距](docs/coverage-gap.md)。

## 评审状态

内容在写讲义前先冻结判据与盲评 rubric；模型盲评未作为稳定结论发布，引用前建议独立评审者按 `eval/rubric_blind.md` 复核。

## 问题反馈与参与贡献

这是第一个公开版本，欢迎你来一起把它改得更扎实：

- **报告勘误、来源失效或复现不一致**：到 [Issues](https://github.com/chiyucyyy-commits/llm-agent-big-study/issues/new/choose) 提交「内容勘误或复现问题」，请附上原文链接、运行命令和终端输出（不要贴本机个人目录、密钥或聊天原文）。
- **提交修改**：Fork 后开分支提 Pull Request，先读 [`CONTRIBUTING.md`](.github/CONTRIBUTING.md)（目录放置规则、冻结证据保护、提交前自检命令都在里面），并遵守 [`CODE_OF_CONDUCT.md`](.github/CODE_OF_CONDUCT.md)（行为准则）。
- **安全或隐私问题**：不要公开建 Issue，请按 [`SECURITY.md`](.github/SECURITY.md) 走 [私密报告入口](https://github.com/chiyucyyy-commits/llm-agent-big-study/security/advisories/new)。
- **觉得有用**：欢迎给仓库点个 Star，或把在线阅读页分享给也在学 Agent 的朋友。

## 引用与致谢

欢迎引用（机器可读元数据见 `CITATION.cff`，GitHub 右侧自动显示 “Cite this repository”）：

```bibtex
@misc{chiyu2026_llm_agent_big_study,
  title  = {LLM Agent Big Study：从会用大模型到真正会做 LLM Agent},
  author = {池鱼cy},
  year   = {2026},
  url    = {https://github.com/chiyucyyy-commits/llm-agent-big-study},
  note   = {GitHub repository, v1.0.0}
}
```

致谢与来源边界：

- **[datawhalechina/hello-agents](https://github.com/datawhalechina/hello-agents)**：第 2–7、9 站「外部对照」拆解了其经典范式、GSSC、记忆与评估机制，第 9 站公开靶子取自其第 7 章；上游采用 **CC BY-NC-SA 4.0**，本站均已注明来源与固定 commit `8e7cfaac`（见[拆解报告](research/hello_agents/拆解报告.md)），上游原文版权归原作者所有。
- **参考原型**：开源整改参考了 [generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners)、[agents-course](https://github.com/huggingface/agents-course) 与 [Contributor Covenant](https://www.contributor-covenant.org/)，逐项原型与取舍见[原型对照](docs/open_source_prototypes.md)；其余论文与官方指南见[来源清单](docs/sources.md)。

## 开源许可证

采用**代码与内容分离的双许可证**（选型依据见[原型对照](docs/open_source_prototypes.md)）：

- **代码**（Python 脚本、页面模板 JS/CSS/HTML、CI 配置）：[MIT](LICENSE)。
- **讲义、题目与说明文档**：以 [CC BY 4.0](LICENSE-CONTENT) 授权，使用时请署名「池鱼cy」并附仓库链接。
- **第三方材料**：`hello-agents`（CC BY-NC-SA 4.0）、行为准则（CC BY-SA 4.0）等转引内容遵循各自上游许可证；不随仓库分发的「参考项目」不在授权范围内。

---

作者：池鱼cy · 让AI更会用AI
