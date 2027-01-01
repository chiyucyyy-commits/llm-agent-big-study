![LLM Agent Big Study 封面](assets/readme/hero.svg)

# LLM Agent Big Study

**让AI更会用AI。** 从会用大模型，到真正理解并会做 LLM Agent。

[![在线阅读](https://img.shields.io/badge/在线阅读-GitHub%20Pages-2ea44f?logo=github)](https://chiyucyyy-commits.github.io/llm-agent-big-study/)
[![CI 校验](https://github.com/chiyucyyy-commits/llm-agent-big-study/actions/workflows/validate.yml/badge.svg)](https://github.com/chiyucyyy-commits/llm-agent-big-study/actions/workflows/validate.yml)
[![代码许可证 MIT](https://img.shields.io/badge/代码-MIT-blue)](LICENSE)
[![讲义与文档 CC BY 4.0](https://img.shields.io/badge/讲义与文档-CC%20BY%204.0-lightgrey)](LICENSE-CONTENT)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)

**在线阅读**：<https://chiyucyyy-commits.github.io/llm-agent-big-study/>（或 clone 后双击 `index.html`，零外链依赖、离线可用） · **仓库**：<https://github.com/chiyucyyy-commits/llm-agent-big-study>

**一句话**：用 **5 分钟能跑通的最小例子**，帮零基础小白与开发者建立 Agent 心智模型，也为 Agent / Harness 提供无歧义的能力边界、契约与自检用例。

> **English overview**: An offline, zero-dependency Chinese study manual for reliable LLM agents: 10 stations across 5 nested layers (Prompt / Context / Harness / Loop / Graph) with stdlib reproductions, failure cases, quizzes, and a 64-entry bilingual prompt library. Code is MIT; text is CC BY 4.0. Issues and PRs welcome.

## 你该从哪里开始？

| 你的角色 | 推荐入口 | 预期收获 |
|---|---|---|
| **零基础小白 / 教学使用** | [`human/00-roadmap.md`](human/00-roadmap.md) | 避开文字墙，建立正确的 Agent 使用直觉 |
| **有编程基础的开发者** | [`human/01-concepts/`](human/01-concepts/01-agent-vs-chat.md) + [`examples/`](examples/01-hello-agent/README.md) | 转换传统编程思维，5 分钟跑通最小闭环 |
| **Agent / Harness 读取** | [`AGENTS.md`](AGENTS.md) | 能力边界、IO 契约、失败回退规则与自检用例 |

## 5 分钟快速开始

```bash
git clone https://github.com/chiyucyyy-commits/llm-agent-big-study.git
cd llm-agent-big-study
python -X utf8 examples/01-hello-agent/hello_agent.py --selftest
```

看到 `{"selftest": "ok", "checks": 7, "answer": "还有 3 条待办没完成，第一条是：寄出三方协议。"}`，说明环境已就绪。接着读[实验 01](human/02-tutorials/01-hello-agent.md)，或直接[从第 0 站出发](stations/00_baseline/讲义.md)。

**这是什么**：零依赖、可离线的中文 LLM Agent 学习手册，五层骨架加学习路线，另配人类轨道（`human/`）与 Agent 轨道（`agent/`）双入口。
**学完能得到**：能把一次调用拆到工具、循环、记忆、治理与评测，手写最小实现并评判他人实现。
**第一次来**：先做[前测](eval/pre_test.md)定位薄弱站，再从第 0 站按顺序走完十站。

## 它长什么样

![Light 模式首页](assets/readme/site-home.png)

![Light 模式文档阅读器](assets/readme/site-reader.png)

`index.html` 是单个静态文件：双击即可离线打开（`file://` 可用、无外链 JS）。一页看全 60 个概念节点、141 条关系与 280 条术语词典；交互式学习导图可展开十站要点并导出 SVG，28 张速记卡可翻面自测；皮肤 Light / Night 可切；64 条中英提示词可搜索筛选、一键复制；阅读器内嵌 83 篇精选讲义与概念文档，支持目录、全文搜索、三档字号、深链 `#/doc/…`、「专注 / 证据」一键切换（专注模式收起 `【文】【推】【验】` 标签、`REF:` 行号与纯引用尾注）以及阅读剩余耗时与已读打卡。

## 五层骨架：嵌套，不是并列

![五层骨架：Prompt、Context、Harness、Loop、Graph 是嵌套关系](assets/readme/layers.svg)

| 层 | 回答的问题 | 站 |
|---|---|---|
| Prompt | 这一次怎么说 | 第 1 站 |
| Context | 模型知道什么 | 第 2、5 站 |
| Harness | 在什么环境里干、干完怎么验（8 个工作面见第 4 站 §3） | 第 3、4、7 站 |
| Loop | 系统自己发现改进点、自己跑一轮、自己验 | 第 4、9 站 |
| Graph | 用什么治理结构防止 Loop 跑偏 | 第 6、7、9 站 |

外层不替代内层：没有好的 Context，Harness 只是空壳；没有好的 Harness，Loop 只会放大错误；没有 Graph，Loop 会只讨好评测集。第 0 站是前提，第 7 站横切验证每一层，第 8 站回看框架，第 9 站集成。Harness 的 8 个工作面、4 条硬不变量与手搓路线见[《手搓 Agent Harness 文章调研包》](research/agent_harness_minimal_1224/README.md)。

## 学习路线

![学习路线：00 基线、01 Prompt、02 Context、03 工具、04 Loop、05 记忆、06 多智能体、07 评测、08 框架、09 综合实战](assets/readme/stations.svg)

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
| 9 | `stations/09_capstone` | 核心 | 参考项目副本或公开靶子上的可评小项目 |

深度定义：**核心** = 能独立做并能评别人做的；**认知** = 能读懂、能判断何时用，不要求动手精通；**边界外** = 不做并写清理由。

## 五个核心概念速通（每篇 3 分钟）

每篇 3 分钟：15 秒翻车现场 → 一图看懂结构 → 没理解/用好后对照表 → 「小白 / 开发者」折叠视角 → 踩坑经验卡 + 10 秒微自检（含折叠答案），末尾接回十站讲义：

- [01. Agent 和普通对话模型有什么区别？](human/01-concepts/01-agent-vs-chat.md)
- [02. 为什么 Context 比 Prompt 更决定上限？](human/01-concepts/02-context-engineering.md)
- [03. Tool Use 怎么给模型接上手和眼睛？](human/01-concepts/03-tool-use.md)
- [04. Memory 与 State：长任务为什么容易忘事？](human/01-concepts/04-memory-and-state.md)
- [05. Harness 与闭环验证：如何让 Agent 越做越稳？](human/01-concepts/05-harness-and-eval.md)
- 进阶深挖：[《核心概念精讲》](docs/agent-concepts-deep-dive.md)（47 篇新一手文献 + 32 个术语速查）

对应动手实验：[实验 01 · 最小可用 Agent](human/02-tutorials/01-hello-agent.md) · [实验 02 · 工具调用与错误处理](human/02-tutorials/02-tool-calling.md)。Agent 读取规范见 [`AGENTS.md`](AGENTS.md)、[能力清单](agent/capabilities/reasoning.md)、[失败回退契约](agent/protocols/error-handling.md)、[基础自检集格式](agent/protocols/io-schema.md)（用例文件在 `agent/evals/`）。

## 一站怎么学：五件套

![一站五件套：讲义、复现、锚点、失败样本、诊断题](assets/readme/workflow.svg)

1. **读讲义**：读 [`stations/<站>/讲义.md`](stations/01_prompt/讲义.md)，先看顶部“学完能做什么”与“前置”。
2. **跑复现**：跑 `stations/<站>/repro/`，先看 `expected.txt` 预测结果，再执行、对照；预测题就是该站 quiz 第 4 题。
3. **读锚点**：读该站锚点篇，对照参考项目的真实实现与取舍（“参考项目·模块（L行号）”即源码定位）。
4. **读失败样本**：读该站失败样本篇，记住该站对应的失败模式与判断规则。
5. **做诊断题**：每站 4–5 题，至少答对四分之三且预测题要能解释与实跑的对照。答错回读对应讲义段落并核对[《误区清单》](docs/misconceptions.md)。

## 怎么用：从零到综合实战

1. **先做前测**：[`eval/pre_test.md`](eval/pre_test.md)（20 道单选每题 2 分 + 2 道开放情景题每题 30 分，共 100 分）。按站输出诊断画像；完全没概念就从第 0 站按顺序走。
2. **逐站按五件套学**：讲义 → 复现 → 锚点 → 失败样本 → 诊断题。
3. **第 9 站综合实战**：在参考项目副本或**公开靶子**（`hello-agents` 第 7 章计算器工具，离线无需 API Key）上二选一；用 [`eval/rubric_capstone.md`](eval/rubric_capstone.md) 评，80 分且 5 条硬门禁全过才算完成。
4. **后测**：[`eval/post_test.md`](eval/post_test.md)。80 分及格，另有三条一票否决（混淆 `pass@N`/`pass^N`；认为模型可自动升格 MEMORY→AGENTS 或生成者自任判定；把没有证据/未运行写成已验证）。

## 目录

| 路径 | 内容 |
|---|---|
| `human/` | **人类轨道**：学习路线图、5 篇概念速通、2 个 5 分钟教学实验 |
| `agent/` | **Agent 轨道**：能力清单、IO 与错误回退契约、基础自检集 |
| `examples/` | 3 个最小可运行示例（纯标准库、离线、带 `--selftest`） |
| `stations/00_baseline` … `stations/09_capstone` | 十站五件套（讲义、锚点、失败样本、诊断题、`repro/`） |
| `index.html`、`docs/` | 单文件阅读器；项目文档总索引（见 [`docs/README.md`](docs/README.md)） |
| `workbench.html`、`studio/` | 21 站架构交互工作台：静态单文件免后端，或 `python -X utf8 studio/app.py` 本地启动 |
| `eval/`、`prompt_lab/` | 前后测与 rubric；提示词库（源文件 `prompt_lab/prompts.json`）与评测 |
| `research/`、`data/`、`evidence/`、`tools/` | 外部拆解、概念图与台账、实跑快照、构建与门禁脚本 |

生态对照、误区、不确定项与差距见 [生态调研](docs/external_landscape.md)、[误区清单](docs/misconceptions.md)、[已知不确定](docs/known_uncertainties.md)、[覆盖差距](docs/coverage-gap.md)。

## 跑复现

需要 Python 3.10+（标准库即可，无需第三方包或 API Key）。命令在根目录执行，PowerShell、macOS/Linux bash 与 Git Bash 通用：

```bash
python -X utf8 stations/00_baseline/repro/llm_call_anatomy.py --selftest
python -X utf8 stations/00_baseline/repro/llm_call_anatomy.py
python -X utf8 tools/check_repro_offline.py
python -X utf8 tools/build_repro_runs.py
```

第 9 站公开靶子（离线评测 `hello-agents` 第 7 章计算器契约，无需参考项目）见[第 9 站讲义](stations/09_capstone/讲义.md) §7：

```bash
python -X utf8 stations/09_capstone/repro/calc_bench.py --selftest
git clone --no-checkout https://github.com/datawhalechina/hello-agents.git ha_ch7_target
git -C ha_ch7_target checkout 8e7cfaac1449512e12d85d8bf10271bfa39a8b9e -- code/chapter7/my_calculator_tool.py
python -X utf8 stations/09_capstone/repro/calc_bench.py --target ha_ch7_target/code/chapter7/my_calculator_tool.py --out my_baseline.json
```

- 实跑结果：`evidence/repro_runs.json` 中 20/20 个复现脚本与预期输出一致，selftest 均退出 0；离线自检覆盖 18 个标准库教学复现 + 公开靶子 + 4 个最小示例与 Agent 契约自检 + 5 个调研复算 `--selftest`（见 `tools/check_repro_offline.py`）；Agent 自检集 AC-01…AC-13 的离线判定器自检用 `python -X utf8 agent/evals/run_checks.py --selftest`，红线自动检查用 `python -X utf8 agent/evals/redline_gate.py --selftest`。第 8 站框架复现需联网装 `smolagents==1.26.1` 与 `langgraph==1.2.25`（见[第 8 站讲义](stations/08_frameworks_finetune/讲义.md)）；环境快照见 `evidence/environment.json` 与 `evidence/framework_runs.json`。

## 测自己与评分

```powershell
python -X utf8 tools/score_test.py eval/pre_test.json eval/answer_sheet.example.json --manual eval/manual_scores.example.json
```

作答文件由 `eval/answer_sheet.example.json` 复制填写；开放题按 `eval/criteria.md`、`eval/rubric_blind.md` 评分后填进 `--manual`，脚本不猜分。

## 提示词库与评测

```powershell
python -X utf8 prompt_lab/build_library.py
python -X utf8 prompt_lab/evaluate_prompts.py
python -X utf8 prompt_lab/run_ab.py --selftest
```

- 64 条：参考项目 9、独立调研 5、对话记录 6、平台原创 13、随手记 31（共 64 条提示词，中英双语）。
- 静态契约分（10 维 × 0–2，满分 20）：原版均值 5.02，优化版均值 19.02，均值差 +14.00；10/10 条不变量通过，报告在 `evidence/prompt_library_eval.json`。
- 非提示词思路在 `prompt_lab/notes/`；入库台账与机制见 `data/intake_ledger.json`、`tools/intake_check.py`、`prompt_lab/intake_playbook.md`；黑盒 A/B 与口径见 [`eval/personal_paths.md`](eval/personal_paths.md)、[`docs/coverage-gap.md`](docs/coverage-gap.md)。

## 结构与门禁

```powershell
python -X utf8 tools/build_index.py
python -X utf8 tools/repo_hygiene_check.py
python -X utf8 agent/evals/redline_gate.py --selftest
python -X utf8 tools/validate_platform.py
```

新增、改名或删除 md 后必须重跑 `tools/build_index.py` 重建 `index.html`（未登记到 `DOC_GROUPS` 会报错）；易变块筛选见 `tools/filter_volatile.py`。

## 证据与规则

- 证据标签：`【文】` 原文、`【推】` 推断、`【验】` 实跑、`【缺】` 未核实；结论回到一手出处或 `REF:` 行号复核。
- 参考项目只读、改动只在副本；`evidence/anchor_snapshot.json` 记录哈希与行号范围（设 `REFERENCE_REPO` 可跑 `validate_platform.py` 查漂移）。
- 写讲义前先冻结判据与盲评 rubric（见 `eval/rubric_blind.md`）；已知缺口与边界见[已知不确定](docs/known_uncertainties.md)与[覆盖差距](docs/coverage-gap.md)。

## 问题反馈与参与贡献

- **报告勘误、来源失效或复现不一致**：到 [Issues](https://github.com/chiyucyyy-commits/llm-agent-big-study/issues/new/choose) 提交「内容勘误或复现问题」，附原文链接、命令与终端输出（不要贴本机个人目录、密钥或聊天原文）。
- **提交修改**：Fork 后开分支提 PR，先读 [CONTRIBUTING.md](.github/CONTRIBUTING.md) 与 [CODE_OF_CONDUCT.md](.github/CODE_OF_CONDUCT.md)。
- **安全或隐私问题**：不要公开建 Issue，请走 [私密报告入口](https://github.com/chiyucyyy-commits/llm-agent-big-study/security/advisories/new)。

## 引用与致谢

```bibtex
@misc{chiyu2026_llm_agent_big_study,
  title  = {LLM Agent Big Study：从会用大模型到真正会做 LLM Agent},
  author = {池鱼cy},
  year   = {2026},
  url    = {https://github.com/chiyucyyy-commits/llm-agent-big-study},
  note   = {GitHub repository, v1.0.0}
}
```

- [datawhalechina/hello-agents](https://github.com/datawhalechina/hello-agents)：第 2–7、9 站外部对照与第 9 站公开靶子来源（CC BY-NC-SA 4.0，固定 commit `8e7cfaac`，见[拆解报告](research/hello_agents/拆解报告.md)）。
- 开源整改参考了 [generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners)、[agents-course](https://github.com/huggingface/agents-course) 与 [Contributor Covenant](https://www.contributor-covenant.org/)；逐项取舍见[原型对照](docs/open_source_prototypes.md)，其余来源见[来源清单](docs/sources.md)。

## 开源许可证

代码与内容分离双许可：**代码** [MIT](LICENSE)；**讲义、题目与文档** [CC BY 4.0](LICENSE-CONTENT)（署名「池鱼cy」并附仓库链接）；第三方材料遵循各自上游许可，参考项目不在授权范围。

---

作者：池鱼cy · 让AI更会用AI