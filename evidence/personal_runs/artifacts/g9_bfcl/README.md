# G9 BFCL 离线实跑证据

本目录记录 2026-12-21 由助手在本机执行的 BFCL 离线实跑，`operator=assistant`，用户尚未审阅。证据分两层：根目录保留最早的 12 条最小子集证据（原样未改），`full400/` 为 simple_python 全量 400 条复跑结果。详细尝试与阻塞核查报告留在项目外 `.tmp/round2/bfcl_report.md`，不随项目分发；项目内只保留本说明与脱敏后的产物。

## 共同设置

- 上游：`ShishirPatil/gorilla`，子目录 `berkeley-function-call-leaderboard`，commit `6ea57973c7a6097fd7c5915698c54c17c5b1b6c8`。GitHub 直连不通，经镜像浅克隆；独立 venv 与克隆均在项目外，上游与项目代码未被改动。
- 数据：官方包内置 BFCL v4 `simple_python`，共 400 条。
- 推理：本地 Ollama 的 OpenAI 兼容 chat 端点，实际服务模型 `qwen2.5-coder-local:7b`，`temperature=0.001`，`max_tokens=512`，单线程串行；messages 由官方 `system_prompt_pre_processing_chat_model` 按官方函数文档拼出。
- 评分：官方 `bfcl_eval` AST checker，`--partial-eval`，只评结果文件中出现的 ID。为通过官方 `MODEL_CONFIG_MAPPING` 注册表校验，结果目录复用已注册别名 `google/gemma-3-4b-it`；展示名、价格与耗时字段来自该别名，与真实服务模型无关，判分未手写。

## full400：simple_python 全量 400 条

### 真实分数

- `correct_count=366`、`total_count=400`、`accuracy=0.915`，即 **366/400 = 91.50%**（见 `full400/score/BFCL_v4_simple_python_score.json` 首行 header 与 `full400/score_summary_simple_python.json`）。
- 推理错误 0 条；34 条被官方 AST checker 判错。

### 失败类型分布（逐条解析 score JSON 的 `error_type`）

| 失败类型 | 条数 |
| --- | --- |
| `simple_function_checker:missing_required` | 8 |
| `value_error:string` | 7 |
| `type_error:simple` | 6 |
| `ast_decoder:decoder_failed` | 4 |
| `type_error:nested` | 3 |
| `simple_function_checker:missing_optional` | 2 |
| `value_error:others` | 2 |
| `value_error:list/tuple` | 2 |
| **合计** | **34** |

典型失败原因：必填参数被包进多余的 `type={...}` 字典导致缺失；布尔值被当成字符串 `true`/`false`；嵌套数组元素类型（整数 vs 浮点）不符；枚举值/日期格式与 ground truth 不一致；少数输出无法通过 Python AST 解码。逐条明细见 `full400/score_summary_simple_python.json` 的 `failure_examples`。

### 耗时

- 墙钟总时长约 1608.77 秒（约 26.8 分钟）；逐条延迟求和 1618.57 秒，平均 4.046 秒/条，中位数 1.518 秒，p95 23.115 秒，最短 0.6 秒，最长 145.84 秒。
- 本次运行与 A3、OCR 等并行任务竞争 CPU/内存，墙钟与逐条延迟受负载影响，p95 与最大值偏高；延迟数字只反映本机本次竞争环境，不作为模型推理速度的基准。

## 根目录：12 条最小子集（首轮证据，原样保留）

- 仅取前 12 条 `simple_python_0` … `simple_python_11`，官方评分 **11/12 = 91.67%**。
- 唯一失败：`simple_python_5`，错误类型 `simple_function_checker:missing_optional`，模型输出 `[solve_quadratic(a=3, b=-11, c=-4)]`，漏了 ground truth 中的 `root_type`。
- 这 12 条与 full400 是两轮独立运行，参数与模型一致；根目录分数不并入 full400 统计。

## 读法与边界

- 两轮都是 `--partial-eval` 子集评分，未覆盖 simple_java、simple_javascript、multiple、parallel、parallel_multiple、irrelevance、live、multi_turn、agentic、memory、web_search，分数不可与全量 BFCL 榜单比较。
- 官方聚合 CSV（`data_non_live.csv`、`data_overall.csv`）中未评分类别按 0 填充，其汇总百分比是伪汇总，不引用、不对外当作成绩。
- simple_java / simple_javascript 曾尝试启动推理，中途停止、未评分、未归档到本目录；GAIA 未跑。
- `faiss-cpu`、`sentence-transformers`、`rank_bm25` 未安装，只阻断 memory/web_search 懒加载类别，不影响本次 AST 评分。
- 未记录任何密钥；本地端点认证填占位值。

## 文件说明

根目录（12 条首轮）：

- `result/BFCL_v4_simple_python_result.json`：12 条模型响应 JSONL（官方结果 schema）。
- `score/BFCL_v4_simple_python_score.json`：官方评分输出，首行 header，其后为失败条目明细。
- `transcript.json`：每条样本的完整 messages、模型回复与耗时。
- `generation_meta.json`：服务模型、端点、评分别名、类别、条数与数据来源。
- `data_non_live.csv`、`data_overall.csv`：官方聚合 CSV，存在零填充，读法见上。

`full400/`（400 条全量）：

- `result/BFCL_v4_simple_python_result.json`：400 条模型响应 JSONL。
- `score/BFCL_v4_simple_python_score.json`：官方评分输出，首行 header，其后为 34 条失败明细。
- `score_summary_simple_python.json`：官方 header 结果、失败类型分布、逐条延迟统计与失败示例。
- `transcript_simple_python.jsonl`：每条样本的完整 messages、回复与耗时。
- `generation_meta_simple_python.json`：运行元数据。
- `data_non_live.csv`、`data_overall.csv`：官方聚合 CSV，存在零填充，读法见上。
