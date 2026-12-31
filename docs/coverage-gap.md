# 覆盖差距检查

对照对象：外部路线基线（黑马 9 站）、Hugging Face Agents Course、Anthropic / OpenAI 官方 Agent 指南、LangGraph 官方文档

结论先说：**没有漏掉外部 9 站中的任何一站**；有两类刻意不做，一类是外围（作品集、训练实操、框架全景），一类是当前平台形态不承载（部署、数据库、前端）。公开课程多出的主要是多模态、游戏/浏览器等具体环境和托管平台集成，暂记为缺口。

## 一、对外部路线基线（9 站）

| 外部站 | 平台是否覆盖 | 落点或缺口 | 处理与理由 |
|---|---|---|---|
| 大模型底层逻辑 | 覆盖（认知） | 第 0 站 | 只到解释幻觉、窗口、token 计费；不推导数学。超出本平台目标的部分记为“不追” |
| Prompt 工程 | 覆盖（核心） | 第 1 站 | 加契约、结构化校验、同题对照；不教提示词模板库 |
| RAG | 覆盖（核心） | 第 2 站 | 并入 Context；加来源冲突与成本边界 |
| Function Calling | 覆盖（核心） | 第 3 站 | 扩到工具契约、韧性、hooks、MCP/CLI/SKILL |
| LangChain/Dify | 覆盖（认知） | 第 8 站 | 只固定版本读 `smolagents` 与 `LangGraph`；Dify 与框架全景对比不做，避免变成产品导览 |
| AI Agent（多 Agent、记忆、自主决策） | 覆盖（核心） | 第 4、5、6 站 | 拆开教学并补治理；“自主决策”明确受停止条件、预算与权限约束 |
| 模型微调 | 覆盖（认知） | 第 8 站 | 只做决策层，不训练；理由：训练实操不是理解 Agent 的必要条件 |
| 企业级项目实战 | 部分覆盖（核心） | 第 9 站 | 参考项目副本或公开靶子（hello-agents 第 7 章计算器，讲义 §7）上的二选一小项目；企业权限、部署、监控不搬 |
| 作品集与岗位转型 | 不覆盖 | 边界外 | 与能力终点无关，且容易挤占工程时间；在 `README.md` 写明 |

## 二、对 Hugging Face Agents Course

| 课程模块 | 课程重点 | 平台对应 | 差距与处理 |
|---|---|---|---|
| Unit 0 Onboarding | 课程规则、环境与 Discord 社区 | 无 | 不设社区与答疑；平台使用说明由 `README.md` 承接 |
| Unit 1 Introduction to Agents | Agent 定义、LLM、工具、Thought-Action-Observation | 第 3、4 站 | 平台要求手写 tool loop 与 Harness，不满足于调用现成 Agent 类 |
| Unit 2 Frameworks | 用框架搭 Agent、工具与消息 | 第 8 站 | 平台只固定两个 commit 读源码并重写，不做多框架教程合集 |
| Unit 3 Agentic RAG | 用检索增强 Agent、多步检索 | 第 2、4 站 | 平台把 BM25/向量/融合拆到可复现，并补来源冲突；Agentic RAG 只作为组合应用，不单列 |
| Unit 4 Final Project | 自选主题做 Agent 并评测 | 第 9 站 | 平台综合实战落在参考项目副本或公开靶子副本（无参考项目的外部学习者用后者）并过硬门禁，范围更窄但更可复核 |
| Bonus：function calling / agents in games / fine-tuning / observability & evaluation | 各专题入门 | 第 3、7、8 站 | 游戏环境不做；可观测只做 Trace 与证据，不接托管平台；微调只做决策 |

## 三、对 Anthropic 与 OpenAI 官方 Agent 指南

| 官方材料 | 关键内容 | 平台对应 | 差距与处理 |
|---|---|---|---|
| Anthropic, *Building effective agents* | 最简方案优先；workflow 与 agent 区分；prompt chaining、routing、parallelization、orchestrator-workers、evaluator-optimizer；工具与评测 | 第 3、4、6、7 站 | 平台把 evaluator-optimizer 映射为第 4 站外循环与第 6 站复核，但只做小规模对照实验，不做生产框架 |
| Anthropic, *Effective context engineering for AI agents* | 上下文是有限资源；系统提示、工具结果、压缩、子 Agent 与按需检索 | 第 2、4 站 | 平台用字符/token 估算与确定性装配复现，未接生产级摘要模型；明确标为合成实验 |
| OpenAI, *A practical guide to building agents* | 单 Agent 优先、工具与指令、护栏、运行/停止条件、多 Agent 编排（manager / decentralized） | 第 4、6 站 | 平台采纳“先单 Agent，再按可归因与权限需要拆角色”；不做托管 Agents SDK 全流程 |
| OpenAI, *Function calling* 文档 | 工具 schema、参数、tool call 与 tool result 回传 | 第 3 站 | 只保留稳定机制；API 字段与示例标为易变层 |

## 四、对 LangGraph 官方文档

| 官方主题 | 文档内容 | 平台对应 | 差距与处理 |
|---|---|---|---|
| StateGraph / nodes / edges | 用状态图组织步骤与条件边 | 第 6、8 站 | 第 8 站用固定 `langgraph==1.2.25`（原计划 1.3.5 在 PyPI 不可得）重写带递归上限与 checkpointer 的最小循环；不铺开完整 API 教程 |
| Persistence / checkpoint | 持久化状态、恢复与时间旅行 | 第 5、8 站 | 复现里只演示内存 checkpoint 与人工升格门；MongoDB/生产存储不做 |
| Human-in-the-loop | 中断、审批与恢复 | 第 5 站 | 平台用“模型只能提候选，人工确认才升格”的确定性实现说明治理；不接前端审批台 |
| Multi-agent / subgraphs | 多 Agent 编排与子图 | 第 6 站 | 平台以参考项目四角色两阶段为主，不展开 LangGraph 多 Agent 全家桶 |

## 五、缺口登记（不偷偷补成已覆盖）

| 缺口 | 类型 | 说明 | 处理 |
|---|---|---|---|
| G1 真实在线模型横向实验 | 部分完成（本地小模型执行） | 平台复现避免依赖 API Key；真实模型方差改用四个本地 Ollama 小模型测试，非在线大模型 | 路径 A（`qwen2.5-coder-local:7b`，72 份输出，温度 0，max_tokens 768）：原版 pass@3 0.5000 / pass^3 0.4167，优化版 0.5833 / 0.5833，差值 +0.0833 / +0.1666。扩展 A2（`minicpm-v:8b`，另 72 份）：0.5000 / 0.5000 → 0.5833 / 0.4167，差值 +0.0833 / -0.0833。扩展 A3（`qwen3:4b` 原生 `/api/chat` `think=false`，另 72 份）：0.5000 / 0.5000 → 0.5000 / 0.4167，差值 +0.0000 / -0.0833；69/72 次因 reasoning 文本写入正文而截断。E03 同义词 v2 复核 A/A2 汇总不变，A3 另记 `track_a3_v2_crosscheck.json` 汇总也不变。扩展 A4（`deepseek-r1:8b`，`num_predict=2048`，另 72 格）：70 份非空 + 2 次空 content（E06 原版），按 12-22 补定的「空回答计未通过」口径计分，原版 0.5833 / 0.2500 → 优化版 0.7500 / 0.6667，差值 +0.1667 / +0.4167，v2 复核汇总不变；该口径非预注册原文，留档在 track 的 `scoring_convention`。均为本地小样本、12 条规则断言，不外推；证据见 `eval/personal_paths.md` 与 `evidence/personal_runs/`（`operator=assistant`） |
| G2 多模态 / 浏览器 / 游戏 Agent | 刻意不做 | 超出“理解 LLM Agent 核心机制”的最小闭环，会稀释五层地图 | 不列入学时；作为选学线索 |
| G3 生产部署、权限系统与密钥管理 | 刻意不做 | 用户要求不先搭前后端与数据库；平台先以内容与复现成立 | 只在第 3、6 站做设计层判断；2026-12-31 在第 4 站 §10 补窄专题《事件驱动与两级模型门控》（仅讲触发边界与成本/误差公式，不展开生产部署与监控） |
| G4 微调训练实操 | 边界外 | 与作品集包装同属外围；保留决策层 | 不做；需要时另开课程 |
| G5 Dify 与其他框架全景 | 边界外 | 全览容易变成 API 导览，无法验证理解深度 | 只固定两框架读循环 |
| G6 多模态检索与 rerank 模型实测 | 条件不足 | 第 2 站复现用哈希向量与合成语料，不冒充真实 embedding 效果 | 讲义明确边界；真实 rerank 只在参考项目锚点说明 |
| G7 Graph 层三权分离的直系论文 | 证据缺口 | 一手论文没有直接把“生成权/评测权/判定权分离”命名为理论；平台靠多智能体论文、官方指南与真实复盘三角互证 | 标为待补理论缺口。第六批新增间接佐证：S116 把技能自进化拆为 critique（提出学什么）与 validation（决定留什么）并实证二者不可互替，S117 实证专用升沉工具对自主行动失败出口的约束；二者仍非直接命名“三权分离”的理论模型 |
| G8 实证路径 | 已完成（审阅状态 `pending`） | 黑盒 A/B（含 A2 第二模型、A3 第三模型、A4 第四模型与哈希链；A4 70 份非空 + 2 次空 content 按「空回答计未通过」口径记 ready）、按 NOTE-31 搭 agent team、hello-agents 第 4/7/8/9/10/11/12 章本地示例与 Extra05/08 清点本地执行 | 模板与产物见 `eval/personal_paths.md`、`evidence/personal_runs/`（`operator=assistant`，`review_status=pending`）；`tools/personal_paths_check.py` 校验通过。第 8 章补装 `qdrant-client` 后重跑仍受 Neo4j 与 TF-IDF 未 `fit()` 阻断，第 10 章 01/11/12/13/14_test 跑通，失败与阻塞逐项留证 |
| G9 第三方基准实跑（BFCL / GAIA） | 部分完成（BFCL 七类单轮共 1390 条离线实跑；GAIA 未跑） | 需要下载数据集与官方评分脚本；已确认 BFCL 存在“官方 prompt + 本地 Ollama 生成 + 官方 AST checker”离线最小路径 | BFCL 官方内置七类，本地 `qwen2.5-coder-local:7b` 生成，官方 `bfcl_eval` AST checker `--partial-eval` 得 **simple_python 366/400 = 91.50%**、**simple_java 50/100 = 50.00%**、**simple_javascript 38/50 = 76.00%**、**multiple 183/200 = 91.50%**、**parallel 147/200 = 73.50%**、**parallel_multiple 160/200 = 80.00%**、**irrelevance 169/240 = 70.42%**；失败分布与耗时见下文与 `evidence/personal_runs/artifacts/g9_bfcl/`；首轮 12 条子集 11/12 证据保留在根目录；评分别名复用 `google/gemma-3-4b-it`，聚合 CSV 零填充分数不引用；live、多轮、agentic 与 GAIA 仍未跑，详见下文 |

### G9 记录：BFCL 离线最小实跑（2026-12-21，助手本机，operator=assistant）

- 路径可行性：官方 `bfcl generate` 不能直连 Ollama（模型标签不是 HF 仓库名、未在 `MODEL_CONFIG_MAPPING` 注册、推理走 `/v1/completions` 而非 chat completions）。可行路径是官方 `load_dataset_entry` 与 `system_prompt_pre_processing_chat_model` 构造 prompt → 本地 Ollama `/v1/chat/completions` 生成 → 官方 `eval_runner --partial-eval` 的 AST checker 判分；评分阶段不加载 tokenizer、不发起推理。
- 上游与设置：`ShishirPatil/gorilla`，子目录 `berkeley-function-call-leaderboard`，commit `6ea57973c7a6097fd7c5915698c54c17c5b1b6c8`；GitHub 与 PyPI 直连失败，经镜像浅克隆与装包，独立 venv 在项目外，上游与项目代码均未被改动。样本随包内置：`BFCL_v4_simple_python.json` 共 400 条；模型 `qwen2.5-coder-local:7b`，`temperature=0.001`，`max_tokens=512`，单线程串行。
- 全量 400 结果：官方评分器 header 为 `correct_count=366`、`total_count=400`、`accuracy=0.915`，即 **366/400 = 91.50%**，推理错误 0 条。34 条失败按 `error_type` 分布：`simple_function_checker:missing_required` 8、`value_error:string` 7、`type_error:simple` 6、`ast_decoder:decoder_failed` 4、`type_error:nested` 3、`simple_function_checker:missing_optional` 2、`value_error:others` 2、`value_error:list/tuple` 2。典型原因：必填参数被包进多余 `type={...}` 字典、布尔值落成字符串、嵌套数组元素类型不符、枚举/日期格式不符、少数输出 AST 解码失败；逐条示例见 `full400/score_summary_simple_python.json`。
- 耗时：墙钟约 1608.77 秒（约 26.8 分钟），逐条延迟求和 1618.57 秒，平均 4.046 秒/条，中位数 1.518 秒，p95 23.115 秒，最长 145.84 秒。本次与 A3、OCR 等并行任务竞争 CPU/内存，延迟与 p95/最大值受负载影响，不作为模型推理速度基准。
- 单轮扩类 simple_java 全量 100 条：官方评分器 header 为 `correct_count=50`、`total_count=100`、`accuracy=0.5`，即 **50/100 = 50.00%**，推理错误 0 条；50 条失败分布：`ast_decoder:decoder_failed` 26、`type_error:simple` 15、`value_error:string` 7、`value_error:others` 2。生成分两段（首段 80 条后进程中断，第四轮续跑最后 20 条），墙钟合计约 1257.52 秒，逐条延迟求和 1257.299 秒，平均 12.573 秒/条，中位 6.501 秒，p95 31.545 秒，最长 44.354 秒；证据在 `simple_java100/`。
- 单轮扩类 simple_javascript 全量 50 条：官方评分器 header 为 `correct_count=38`、`total_count=50`、`accuracy=0.76`，即 **38/50 = 76.00%**，推理错误 0 条；12 条失败分布：`type_error:simple` 5、`value_error:dict_value` 2、`value_error:string` 1、`value_error:list/tuple` 1、`ast_decoder:decoder_wrong_output_format` 1、`type_error:nested` 1、`ast_decoder:decoder_failed` 1；墙钟 45.35 秒，逐条延迟求和 45.316 秒，平均 0.906 秒/条；证据在 `simple_javascript50/`。
- 单轮扩类 multiple 全量 200 条（第六轮，2026-12-22）：官方评分器 header 为 `correct_count=183`、`total_count=200`、`accuracy=0.915`，即 **183/200 = 91.50%**，推理错误 0 条；17 条失败分布：`multiple_function_checker:wrong_count` 3、`value_error:string` 3、`value_error:others` 3、`simple_function_checker:missing_optional` 2、`value_error:list/tuple` 2、`simple_function_checker:unexpected_param` 1、`simple_function_checker:missing_required` 1、`value_error:dict_value` 1、`type_error:simple` 1；墙钟 228.31 秒，逐条延迟求和 228.046 秒，平均 1.140 秒/条；证据在 `multiple200/`。
- 单轮扩类 parallel 全量 200 条（第六轮，2026-12-22）：header `correct_count=147`、`total_count=200`、`accuracy=0.735`，即 **147/200 = 73.50%**，推理错误 0 条；53 条失败：`parallel_function_checker_no_order:cannot_find_match` 40、`parallel_function_checker_no_order:wrong_count` 13；墙钟 416.08 秒，逐条延迟求和 415.837 秒，平均 2.079 秒/条；证据在 `parallel200/`。
- 单轮扩类 parallel_multiple 全量 200 条（第六轮，2026-12-22）：header `correct_count=160`、`total_count=200`、`accuracy=0.8`，即 **160/200 = 80.00%**，推理错误 0 条；40 条失败：`parallel_function_checker_no_order:cannot_find_match` 31、`parallel_function_checker_no_order:wrong_count` 5、`ast_decoder:decoder_failed` 4；墙钟 509.32 秒，逐条延迟求和 509.089 秒，平均 2.545 秒/条；证据在 `parallel_multiple200/`。
- 单轮扩类 irrelevance 全量 240 条（第六轮，2026-12-22）：header `correct_count=169`、`total_count=240`、`accuracy=0.7041666666666667`，即 **169/240 = 70.42%**，推理错误 0 条；71 条失败全部为 `irrelevance_error:decoder_success`（本应判“没有可调用函数”，模型却给出了可解码的函数调用）；墙钟 502.87 秒，逐条延迟求和 502.522 秒，平均 2.094 秒/条；证据在 `irrelevance240/`。
- 首轮 12 条子集：独立一轮运行，官方评分 **11/12 = 91.67%**，唯一失败 `simple_python_5`（`simple_function_checker:missing_optional`，漏 `root_type`）；该轮证据原样保留在 `g9_bfcl/` 根目录，不并入全量 400 统计。
- 读法与阻塞：七类均为 `--partial-eval` 子集评分，已覆盖 `simple_python`、`simple_java`、`simple_javascript`、`multiple`、`parallel`、`parallel_multiple`、`irrelevance` 七个单轮类别（共 1390 条）；未跑 live、多轮（multi_turn）、agentic、memory、web_search 与 GAIA，分数不可与全量榜单比较。第六轮四类与第四、五轮同用 commit `6ea57973`、模型 `qwen2.5-coder-local:7b`、`temperature=0.001`、`max_tokens=512`、单线程串行，生成时模型已加载，逐条延迟低于首轮并行竞争时。官方 `data_overall.csv`、`data_non_live.csv` 中未评分类别按 0 填充，其汇总百分比为伪汇总，不引用。为过注册表校验，结果目录复用已注册别名 `google/gemma-3-4b-it`，别名只影响解码器类型与展示名，判分是官方 AST checker。`faiss-cpu`、`sentence-transformers`、`rank_bm25` 未装，只阻断 memory/web_search 懒加载类别。
- 证据：`evidence/personal_runs/artifacts/g9_bfcl/`（根目录为 12 条首轮，`full400/` 为 simple_python 400 条全量，`simple_java100/` 为 simple_java 100 条全量，`simple_javascript50/` 为 simple_javascript 50 条全量，`multiple200/`、`parallel200/`、`parallel_multiple200/`、`irrelevance240/` 为第六轮四类全量；各含 `result/`、`score/`、`score_summary`、`transcript` 与 `generation_meta`，`full400/` 另含两份官方 CSV；读法见 `README.md`）；详细尝试报告留在项目外 `.tmp/round2/bfcl_report.md`，不入库。

## 八、对 hello-agents 对照（第四批闭环补充）

依据 `research/hello_agents/拆解报告.md`（固定 commit `8e7cfaac`，来源 S79）。

| hello-agents 内容 | 平台对应 | 处理 |
|---|---|---|
| 第 4 章 ReAct、Reflection 与成本清单 | 第 4 站 §5 | 吸收；新增 `reflection_anchor.py` 复现反射锚点 |
| 第 9 章 GSSC 四步、NoteTool | 第 2 站 §7 | 吸收；新增 `gssc_budget.py` 复现预算选择与压缩；NoteTool 已在路径 C 由助手实跑通过（03/04）并留终端输出 |
| 第 8 章 四类记忆、consolidation、MQE/HyDE | 第 5 站 §6 | 对照吸收；强调平台候选→确认门更严；补装 `qdrant-client` 重跑后 Qdrant 内存模式可建集合，但 Neo4j 仍阻断 01/02/06/08/09，TF-IDF 未 `fit()` 使 04/05 向量化为空，07/10 超时，11 gradio 接口不兼容 |
| Extra05 / Extra08 Skills 渐进披露 | 第 3 站 §6 | 吸收一句，保留“不能替代权限与审计”的边界 |
| 第 10 章 MCP/A2A/ANP、第 2 章心智社会 | 第 6 站 §6 | 吸收为协议与治理的区分；本地实跑 MCP 内存/stdio、ANP 注册与择优、任务分发、负载均衡 01/11/12/13/14_test 通过，14_weather_agent 工具注册但最终未有效调用，其余依赖社区 MCP 或常驻 A2A 服务未跑 |
| 第 12 章 BFCL/GAIA、LLM Judge、Win Rate | 第 7 站 §10、S7-Q5、failure.md | 吸收判分机制；BFCL 单轮七类共 1390 条离线实跑（分项分数见 G9），GAIA 未跑；第 12 章仅 01 本地示例跑通，RL 脚本依赖 TRL/torch 未跑 |
| Extra10 自进化四类闭环 | 第 4 站 §6 | 外部参照，强调可评估、可回滚 |
| 第 7 章自研框架、第 11 章 Agentic RL、第 13–16 章综合项目 | 第 8 站 §5、第 9 站 §6 | 选读线索；不替换固定框架读码，不并入综合实战 |
| 第 5 章低代码、第 6 章多框架、TerminalTool | 无 | 明确不做，理由见拆解报告第五节 |

## 六、相反方向的差距：平台比公开课程多做的部分

1. **失败样本驱动**：每站都有 真实工程失败或复盘，并要求提炼判断规则。
2. **证据与冻结**：预注册、盲评、尺子指纹、回归对账、证据台账，不是“跑一遍 demo 就算过”。
3. **治理层**：把多 Agent 从“角色扮演”拉回权限、判定权与防讨好型评测。
4. **可复核输出**：每个复现都有 expected 与实跑证据，每条参考项目陈述给 file:line 与文件哈希快照。

## 七、外部生态调研补充

本次额外做了大厂公开内容、GitHub 高热项目与现成教学网站的横向调研，完整结果在 `docs/external_landscape.md`，仓库快照在 `evidence/github_repos_snapshot.json`。对覆盖差距的影响只有三点：

1. **新增对照对象**：OpenAI Academy、Anthropic Academy、Microsoft AI Agents for Beginners、Google/Kaggle 5-Day AI Agents，以及 Datawhale、李博杰开源书等中文教程。它们的共同长项是托管平台集成、多模态/浏览器环境、社区与证书；这些仍登记为 G2、G3 缺口，不补进 10 站。
2. **Harness 术语有了行业出处**：Anthropic（S39）、阿里 AgentScope（S50）、腾讯 LoopForge（S51）、DeepSeek Harness（S57）、信通院报告（S59）都以 Harness / 驾驭工程为中心词，是平台第 4 站 Harness 概念的行业出处。
3. **框架与产品继续不展开**：GitHub 高热里的 n8n、dify、LangChain、CrewAI、AutoGen（已归档）等只作生态坐标，维持 G5“框架全景不做”；Coding Agent 仓库（codex、gemini-cli、opencode、OpenHands 等）只在第 3、4、9 站作选读线索，不增加依赖。

---

## 九、第六批外部生态扩展对覆盖差距的影响（2026-12-23）

基于第六批核验（来源 S109–S128，详见 [外部生态与概念边界扩展调研](../research/agent_ecosystem_2026/外部生态与概念边界扩展调研.md)）：

1. **G7 部分补强但不关闭**：S116（critique 与 validation 职责分离）与 S117（专用升沉通道显著降低静默执行）为“生成者不能单独决定自己的产出是否被采纳/上报”提供了实证支撑；但直接把“生成权/评测权/判定权三权分离”命名为理论的直系论文仍未找到，G7 继续开放。
2. **G2（多模态 / 浏览器 / 游戏 Agent）与 G5（框架全景）维持刻意不做**：生态侧新增了 UI-TARS 归档（11,717 star）、Pi 独立迁移至 `earendil-works/pi`（128,414 star）、DeepSeek Harness 与 Pi 内核层互嵌（`dsh-llm-pi-ai` 依赖 `pi-ai`）等事实；这些只更新第 4、8 站选读坐标，不引入新框架依赖。
3. **离线评测外推风险显性化**：S111（ClawShiftBench）证明 prompt 可见 Proxy 契约到完整 Harness 契约的模型排序与配置结论会反转。本平台既有 12 条本地 Ollama 黑盒 A/B 与 G9 BFCL 离线 AST 评分同样属于特定契约下的测量，结论仅限其声明的契约，不外推到其他 Agent 宿主。
4. **社媒边界**：B 站与掘金已核到官方元数据/全文；X 与小红书本次未打通，未用社媒传言填补任何 G 系列缺口。


## 十、2026-12-29～12-31 调研落地后的覆盖口径更新

- **已补进主线但不另开 G 缺口**：三巨头 Session/Harness/Sandbox 虚拟化、Context Compiled View 与 `static_instruction`、叙事转译与乐观并行护栏、零凭证沙箱与宿主协议边界、Capability→Regression 漏斗与三层运行时格局（第 2–8 站新增小节，S176–S181）；GeneLoop 结构蒸馏/Partial Folding/只读续跑与配对负例账本、PhysicalRSI 自修改边界与 ATLAS（第 3、4、5、7、8、9 站，S182–S186）；声明式四层配置、DSH 插件树补丁层叠与 `workspace-write` 沙箱兜底、凭据引用与覆写白名单（第 3、4、7、8 站及 `agent/` 契约，S187–S189）。
- **刻意不纳入主线 / 维持原缺口**：具身机器人硬件自由度、触觉手套参数与机器人本体选型仍属 G2/物理域边界外（只取“改 harness 不改权重 + 独立验证”的架构同构对照）；多底座“一份配置无缝互换”不作为已验证能力承诺（CC/Codex 绑定自家模型，灵境 Harness 平台无公开文档）；闭源托管 Meta-Harness 不做本机部署实测承诺，生产数字均保留 `【文】` 自报标签；前后测与前/后测题库维持冻结，不因补充阅读材料改分母。

---

作者：池鱼cy · 让AI更会用AI
