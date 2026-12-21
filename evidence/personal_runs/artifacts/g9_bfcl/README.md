# G9 BFCL 离线最小实跑证据

本目录记录 2026-12-21 由助手在本机执行的 BFCL simple_python 最小子集实跑，`operator=assistant`，用户尚未审阅。完整尝试与阻塞核查报告位于项目外 `.tmp/round2/bfcl_report.md`，不随项目分发；项目内只保留本说明与脱敏后的产物。

## 本次运行

- 上游：https://github.com/ShishirPatil/gorilla ，子目录 `berkeley-function-call-leaderboard`，commit `6ea57973c7a6097fd7c5915698c54c17c5b1b6c8`。GitHub 直连不通，经镜像 `gh-proxy.com` 浅克隆；venv 与克隆都在项目外。
- 数据：官方包内置 BFCL v4 `simple_python` 子集（共 400 条），只取前 12 条 `simple_python_0` … `simple_python_11`。
- 推理：本地 Ollama `http://127.0.0.1:11434/v1`，实际服务模型 `qwen2.5-coder-local:7b`，`temperature=0.001`，`max_tokens=512`，单线程串行；messages 由官方 `system_prompt_pre_processing_chat_model` 按官方函数文档拼出。
- 评分：官方 `bfcl_eval` AST checker，`--partial-eval`，仅评结果文件里出现的 12 个 ID。为通过官方 `MODEL_CONFIG_MAPPING` 注册表校验，结果目录复用已注册别名 `google/gemma-3-4b-it`；展示名、价格与耗时字段来自该别名，与真实服务模型无关，判分未手写。

## 真实分数（仅子集，不可与全量榜单比较）

- `simple_python`：**11/12 = 91.67%**（见 `score/BFCL_v4_simple_python_score.json` 首行 header，`correct_count=11`、`total_count=12`）。
- 唯一失败：`simple_python_5`，官方错误类型 `simple_function_checker:missing_optional`，模型输出 `[solve_quadratic(a=3, b=-11, c=-4)]` 漏了 ground truth 里的 `root_type`。
- `data_non_live.csv` 与 `data_overall.csv` 中的 7.64%、0.76% 是未评分类别按 0 填充后的伪汇总，不代表本模型水平，不引用。

## 边界与阻塞

- 样本 12/400，只覆盖 simple_python；未跑 simple_java/javascript、multiple、parallel、parallel_multiple、irrelevance、live、multi_turn、agentic、memory、web_search。
- 官方 `bfcl generate` 不能直接接 Ollama：需要 HF tokenizer/权重、模型注册以及 completions 而非 chat completions；本次走“官方 prompt 构造 + 本地端点生成 + 官方评分器”。
- GitHub 与 PyPI 直连失败，依赖镜像；`faiss-cpu`、`sentence-transformers`、`rank_bm25` 未装，不影响 AST 子集评分，但无法跑 memory/web_search。
- 未记录任何密钥；本地端点 api_key 填 `EMPTY`。

## 文件说明

- `result/BFCL_v4_simple_python_result.json`：12 条模型响应 JSONL（官方结果 schema）。
- `score/BFCL_v4_simple_python_score.json`：官方评分输出，首行 header，其后为唯一失败条目明细。
- `transcript.json`：每条样本的完整 messages、模型回复与耗时。
- `generation_meta.json`：服务模型、端点、评分别名、类别、条数与数据来源。
- `data_non_live.csv`、`data_overall.csv`：官方聚合 CSV，存在零填充，读法见上。