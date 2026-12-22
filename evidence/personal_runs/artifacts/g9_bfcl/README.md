# G9 BFCL 离线实跑证据

本目录记录 2026-12-21 起由助手在本机执行的 BFCL 离线实跑，`operator=assistant`，用户尚未审阅。根目录保留最早的 12 条最小子集证据（原样未改）；`full400/` 为 simple_python 全量 400 条复跑结果；`simple_java100/` 与 `simple_javascript50/` 为第四轮补跑的两个单轮类别全量；`multiple200/`、`parallel200/`、`parallel_multiple200/`、`irrelevance240/` 为第六轮（2026-12-22）补跑的四个单轮类别全量。详细尝试与阻塞核查报告留在项目外 `.tmp/round2/bfcl_report.md`，不随项目分发；项目内只保留本说明与脱敏后的产物。

## 共同设置

- 上游：`ShishirPatil/gorilla`，子目录 `berkeley-function-call-leaderboard`，commit `6ea57973c7a6097fd7c5915698c54c17c5b1b6c8`。GitHub 直连不通，经镜像浅克隆；独立 venv 与克隆均在项目外，上游与项目代码未被改动。
- 数据：官方包内置 BFCL v4；`simple_python` 400 条、`simple_java` 100 条、`simple_javascript` 50 条、`multiple` 200 条、`parallel` 200 条、`parallel_multiple` 200 条、`irrelevance` 240 条，均为该类别全量。
- 推理：本地 Ollama 的 OpenAI 兼容 chat 端点，实际服务模型 `qwen2.5-coder-local:7b`，`temperature=0.001`，`max_tokens=512`，单线程串行；messages 由官方 `system_prompt_pre_processing_chat_model` 按官方函数文档拼出。
- 评分：官方 `bfcl_eval` AST checker，`--partial-eval`，只评结果文件中出现的 ID。为通过官方 `MODEL_CONFIG_MAPPING` 注册表校验，结果目录复用已注册别名 `google/gemma-3-4b-it`；展示名、价格与耗时字段来自该别名，与真实服务模型无关，判分未手写。

## 汇总（官方 `--partial-eval`，逐类别）

| 类别 | 条数 | 正确 | 准确率 | 推理错误 | 证据目录 |
| --- | --- | --- | --- | --- | --- |
| `simple_python` | 400 | 366 | **91.50%** | 0 | `full400/` |
| `simple_java` | 100 | 50 | **50.00%** | 0 | `simple_java100/` |
| `simple_javascript` | 50 | 38 | **76.00%** | 0 | `simple_javascript50/` |
| `multiple` | 200 | 183 | **91.50%** | 0 | `multiple200/` |
| `parallel` | 200 | 147 | **73.50%** | 0 | `parallel200/` |
| `parallel_multiple` | 200 | 160 | **80.00%** | 0 | `parallel_multiple200/` |
| `irrelevance` | 240 | 169 | **70.42%** | 0 | `irrelevance240/` |

七类共 1390 条，各自使用官方评分器第一行 header 的 `correct_count/total_count/accuracy`；都是 `--partial-eval` 子集分数，不可与 BFCL 全量榜单比较。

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

## simple_java100：simple_java 全量 100 条

### 真实分数

- `correct_count=50`、`total_count=100`、`accuracy=0.5`，即 **50/100 = 50.00%**（见 `simple_java100/score/BFCL_v4_simple_java_score.json` 首行 header 与 `simple_java100/score_summary_simple_java.json`）。
- 推理错误 0 条；50 条被官方 AST checker 判错。

### 失败类型分布

| 失败类型 | 条数 |
| --- | --- |
| `ast_decoder:decoder_failed` | 26 |
| `type_error:simple` | 15 |
| `value_error:string` | 7 |
| `value_error:others` | 2 |
| **合计** | **50** |

`decoder_failed` 占比过半（26/50）：Java 类型/构造签名更容易让模型输出的调用文本在 Python AST 侧无法解析，属于官方 checker 对 Java 类别的解码口径，照实记录。逐条明细见 `simple_java100/score_summary_simple_java.json`。

### 耗时

- 生成分两段：首段 80 条后进程中断（elapsed 1232.05 秒），第四轮续跑最后 20 条（25.47 秒），墙钟合计约 1257.52 秒；逐条延迟求和 1257.299 秒，平均 12.573 秒/条，中位数 6.501 秒，p95 31.545 秒，最短 0.593 秒，最长 44.354 秒。
- 首段与 simple_python 等任务并行、负载更高，延迟数字同样只反映本机本次环境，不作为模型速度基准。

## simple_javascript50：simple_javascript 全量 50 条

### 真实分数

- `correct_count=38`、`total_count=50`、`accuracy=0.76`，即 **38/50 = 76.00%**（见 `simple_javascript50/score/BFCL_v4_simple_javascript_score.json` 首行 header 与 `simple_javascript50/score_summary_simple_javascript.json`）。
- 推理错误 0 条；12 条被官方 AST checker 判错。

### 失败类型分布

| 失败类型 | 条数 |
| --- | --- |
| `type_error:simple` | 5 |
| `value_error:dict_value` | 2 |
| `value_error:string` | 1 |
| `value_error:list/tuple` | 1 |
| `ast_decoder:decoder_wrong_output_format` | 1 |
| `type_error:nested` | 1 |
| `ast_decoder:decoder_failed` | 1 |
| **合计** | **12** |

### 耗时

- 墙钟 45.35 秒；逐条延迟求和 45.316 秒，平均 0.906 秒/条，中位数 0.867 秒，p95 1.295 秒，最短 0.533 秒，最长 2.096 秒。运行时模型已加载、机器空闲，速度显著快于前两类。

## multiple200：multiple 全量 200 条（第六轮，2026-12-22）

### 真实分数

- `correct_count=183`、`total_count=200`、`accuracy=0.915`，即 **183/200 = 91.50%**（见 `multiple200/score/BFCL_v4_multiple_score.json` 首行 header 与 `multiple200/score_summary_multiple.json`）。
- 推理错误 0 条；17 条被官方 checker 判错（`multiple_function_checker` 与 `simple_function_checker`）。

### 失败类型分布

| 失败类型 | 条数 |
| --- | --- |
| `multiple_function_checker:wrong_count` | 3 |
| `value_error:string` | 3 |
| `value_error:others` | 3 |
| `simple_function_checker:missing_optional` | 2 |
| `value_error:list/tuple` | 2 |
| `simple_function_checker:unexpected_param` | 1 |
| `simple_function_checker:missing_required` | 1 |
| `value_error:dict_value` | 1 |
| `type_error:simple` | 1 |
| **合计** | **17** |

典型原因：多选了一个函数（`wrong_count` 3 条）、参数取值不在允许列表或字符串大小写/单复数不符、漏可选参数、把必填参数包进 `type={...}` 字典、布尔值写成字符串 `true`、多余参数。逐条示例见 `multiple200/score_summary_multiple.json`。

### 耗时

- 墙钟 228.31 秒；逐条延迟求和 228.046 秒，平均 1.140 秒/条，中位数 1.056 秒，p95 1.625 秒，最短 0.587 秒，最长 7.91 秒。

## parallel200：parallel 全量 200 条（第六轮，2026-12-22）

### 真实分数

- `correct_count=147`、`total_count=200`、`accuracy=0.735`，即 **147/200 = 73.50%**（见 `parallel200/score/BFCL_v4_parallel_score.json` 首行 header 与 `parallel200/score_summary_parallel.json`）。
- 推理错误 0 条；53 条被官方 `parallel_function_checker_no_order` 判错。

### 失败类型分布

| 失败类型 | 条数 |
| --- | --- |
| `parallel_function_checker_no_order:cannot_find_match` | 40 |
| `parallel_function_checker_no_order:wrong_count` | 13 |
| **合计** | **53** |

典型原因：同一函数并行调用两次时把两次的参数并成一次调用（如 `spotify.play` 的 `artist` 传成单值而漏掉第二组），或并行调用次数不对；也有参数被包进 `type={...}` 字典导致缺失。逐条示例见 `parallel200/score_summary_parallel.json`。

### 耗时

- 墙钟 416.08 秒；逐条延迟求和 415.837 秒，平均 2.079 秒/条，中位数 1.884 秒，p95 3.638 秒，最短 0.873 秒，最长 8.474 秒。

## parallel_multiple200：parallel_multiple 全量 200 条（第六轮，2026-12-22）

### 真实分数

- `correct_count=160`、`total_count=200`、`accuracy=0.8`，即 **160/200 = 80.00%**（见 `parallel_multiple200/score/BFCL_v4_parallel_multiple_score.json` 首行 header 与 `parallel_multiple200/score_summary_parallel_multiple.json`）。
- 推理错误 0 条；40 条被官方 checker 判错。

### 失败类型分布

| 失败类型 | 条数 |
| --- | --- |
| `parallel_function_checker_no_order:cannot_find_match` | 31 |
| `parallel_function_checker_no_order:wrong_count` | 5 |
| `ast_decoder:decoder_failed` | 4 |
| **合计** | **40** |

典型原因：多调用了不需要的函数（`wrong_count`）、并行调用集合与参考答案对不上（参数取值或个数不符）、少数输出引号未闭合导致 AST 解码失败。逐条示例见 `parallel_multiple200/score_summary_parallel_multiple.json`。

### 耗时

- 墙钟 509.32 秒；逐条延迟求和 509.089 秒，平均 2.545 秒/条，中位数 2.478 秒，p95 4.153 秒，最短 0.935 秒，最长 14.976 秒。

## irrelevance240：irrelevance 全量 240 条（第六轮，2026-12-22）

### 真实分数

- `correct_count=169`、`total_count=240`、`accuracy=0.7041666666666667`，即 **169/240 = 70.42%**（见 `irrelevance240/score/BFCL_v4_irrelevance_score.json` 首行 header 与 `irrelevance240/score_summary_irrelevance.json`）。
- 推理错误 0 条；71 条失败全部为 `irrelevance_error:decoder_success`：本应判定“没有可调用函数”，模型却给出了可解码的函数调用。

### 耗时

- 墙钟 502.87 秒；逐条延迟求和 502.522 秒，平均 2.094 秒/条，中位数 2.004 秒，p95 4.002 秒，最短 0.42 秒，最长 7.593 秒。

## 根目录：12 条最小子集（首轮证据，原样保留）

- 仅取前 12 条 `simple_python_0` … `simple_python_11`，官方评分 **11/12 = 91.67%**。
- 唯一失败：`simple_python_5`，错误类型 `simple_function_checker:missing_optional`，模型输出 `[solve_quadratic(a=3, b=-11, c=-4)]`，漏了 ground truth 中的 `root_type`。
- 这 12 条与 full400 是两轮独立运行，参数与模型一致；根目录分数不并入 full400 统计。

## 读法与边界

- 已跑七类单轮，共 1390 条（`simple_python` 400、`simple_java` 100、`simple_javascript` 50、`multiple` 200、`parallel` 200、`parallel_multiple` 200、`irrelevance` 240）；未覆盖 live、multi_turn、agentic、memory、web_search 与 GAIA，分数不可与全量 BFCL 榜单比较。
- 第四至六轮生成时模型已加载、机器较空闲（单线程串行，未与其它推理并行），逐条延迟显著低于首轮 400 条时与 A3/OCR 并行竞争下的数字；延迟只反映本机当时状态，不作为模型速度基准。
- 官方聚合 CSV（`data_non_live.csv`、`data_overall.csv`）中未评分类别按 0 填充，其汇总百分比是伪汇总，不引用、不对外当作成绩。
- `faiss-cpu`、`sentence-transformers`、`rank_bm25` 未安装，只阻断 memory/web_search 懒加载类别，不影响本次 AST 评分。
- 未记录任何密钥；本地端点认证填占位值。

## 文件说明

根目录（12 条首轮）：

- `result/BFCL_v4_simple_python_result.json`：12 条模型响应 JSONL（官方结果 schema）。
- `score/BFCL_v4_simple_python_score.json`：官方评分输出，首行 header，其后为失败条目明细。
- `transcript.json`：每条样本的完整 messages、模型回复与耗时。
- `generation_meta.json`：服务模型、端点、评分别名、类别、条数与数据来源。
- `data_non_live.csv`、`data_overall.csv`：官方聚合 CSV，存在零填充，读法见上。

`full400/`（simple_python 400 条全量）：`result/BFCL_v4_simple_python_result.json`、`score/BFCL_v4_simple_python_score.json`、`score_summary_simple_python.json`、`transcript_simple_python.jsonl`、`generation_meta_simple_python.json`、`data_non_live.csv`、`data_overall.csv`。

`simple_java100/`（simple_java 100 条全量）：

- `result/BFCL_v4_simple_java_result.json`：100 条模型响应 JSONL。
- `score/BFCL_v4_simple_java_score.json`：官方评分输出，首行 header，其后为 50 条失败明细。
- `score_summary_simple_java.json`：官方 header 结果、失败类型分布、逐条延迟统计与失败示例。
- `transcript_simple_java.jsonl`：每条样本的完整 messages、回复与耗时。
- `generation_meta_simple_java.json`：运行元数据；`wall_time_seconds` 为两段合计（含 `wall_time_note` 说明）。

`simple_javascript50/`（simple_javascript 50 条全量）：`result/BFCL_v4_simple_javascript_result.json`、`score/BFCL_v4_simple_javascript_score.json`、`score_summary_simple_javascript.json`、`transcript_simple_javascript.jsonl`、`generation_meta_simple_javascript.json`。

`multiple200/`、`parallel200/`、`parallel_multiple200/`、`irrelevance240/`（第六轮四类）：每个目录结构相同，含 `result/BFCL_v4_<类别>_result.json`、`score/BFCL_v4_<类别>_score.json`、`score_summary_<类别>.json`、`transcript_<类别>.jsonl`、`generation_meta_<类别>.json`。