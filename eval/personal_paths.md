# 三条实证路径：执行记录与操作说明

三条路径原定由用户本人完成。2026-12-21 用户明确授权：不再派回给用户，由助手在本机实际做完并把项目补齐。下列记录的执行者是助手（`operator=assistant`），环境为本机 Windows、Python 3.10.2、本地 Ollama 0.32.5（OpenAI 兼容端点 `http://127.0.0.1:11434/v1`），路径 A/C 用 `qwen2.5-coder-local:7b`；第二轮新增的路径 A2 用 `minicpm-v:8b`，路径 C 扩展到第 8/9 章与 Extra05/08；第三轮新增 A3（`qwen3:4b`）与第 10/11/12 章，第五轮建 A4（`deepseek-r1:8b`）并完成 72 格实跑，第六轮采纳「空回答计未通过」口径后 A4 升为 ready；用户尚未审阅（`review_status=pending`）。记录不把助手代跑写成用户亲手。

字段口径：`owner=助手（本机代跑）` 与 `operator=assistant` 表示执行者；`passed=true` 只表示证据齐备且自动校验通过；`review_status` 单独记录用户审阅状态；改为 `reviewed` 时须补 `reviewed_on` 与 `reviewer`。三条路径与 A2、A3、A4、v2 复核记录当前均为 `ready`；均等待用户审阅。

校验命令：

```powershell
python -X utf8 tools/personal_paths_check.py --selftest
python -X utf8 tools/personal_paths_check.py --check
python -X utf8 tools/personal_ab_tally.py --selftest
python -X utf8 tools/personal_ab_tally.py --check
python -X utf8 prompt_lab/run_ab_v2.py --selftest
python -X utf8 tools/personal_ab_tally.py --track evidence/personal_runs/track_a2_second_model.json --artifacts evidence/personal_runs/artifacts/track_a2 --check
python -X utf8 tools/personal_ab_tally.py --track evidence/personal_runs/track_a4_fourth_model.json --artifacts evidence/personal_runs/artifacts/track_a4 --check
```

`tools/personal_paths_check.py` 只读模板和产物：`not_started` 时要求字段全空、`passed` 为 `null`；`ready` 时要求产物齐全并与原始输出重算一致；`operator=assistant` 时强制 `owner=助手（本机代跑）` 且 `execution_note` 非空。`personal_ab_tally.py` 的哈希清单（`output_hashes.json`）常规要求 72 份非空输出；仅当 `_run_manifest.json` 有 `status=error` 且 `error` 以 `empty content` 开头的记录时，才接受该格为空回答条目（`bytes=0`、`empty_response=true`），空文件或缺失仍报错。

## 结果总览

| 路径 | 补哪个缺口 | 实际做了什么 | 状态 | 审阅 |
|---|---|---|---|---|
| A 黑盒 A/B 实测 | G1 真实模型横向实验 | 本地 Ollama `qwen2.5-coder-local:7b`，12 用例 × 原版/优化版 × 3 次 = 72 份输出，规则断言自动判定 | ready / passed | pending |
| A2 第二模型 A/B | G1 扩展：换一个本地模型看结论是否稳定 | 本地 Ollama `minicpm-v:8b`，同一组 12 用例 × 2 变体 × 3 次 = 72 份输出，独立预注册与独立哈希链，不覆盖路径 A | ready / passed | pending |
| A3 第三模型 A/B | G1 扩展：reasoning 系本地模型 | 本地 Ollama `qwen3:4b` 原生 `/api/chat` `think=false`，72 份输出，独立预注册与哈希链，不覆盖 A/A2 | ready / passed | pending |
| A4 第四模型 A/B | G1 扩展：再换一个 reasoning 系本地模型 | 本地 Ollama `deepseek-r1:8b` 原生 `/api/chat` `think=false`、`num_predict=2048`，70 份非空输出 + 2 次空 content（E06 原版）按「空回答计未通过」口径记未通过，72 条哈希链完整，独立预注册，不覆盖 A/A2/A3 | ready / passed | pending |
| B 按 NOTE-31 搭 agent team | 第四批诉求“组建 agent team”的实证部分 | 1 名 lead + 2 名子代理成员，完成一次环境与诚实性审计，4 份产物加 2 份交接 | ready / passed | pending |
| C hello-agents 动手章节 | 第三部分拆解从“读码”升级为“实际跑过” | 固定 commit `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e`，独立 venv，第 4/7 章接本地 Ollama 跑通；扩展第 8/9 章、Extra05/08，第三轮补装依赖重跑第 8 章并实跑第 10/11/12 章本地示例，失败与阻塞逐项留证 | ready / passed | pending |

## 路径 A：真实模型黑盒 A/B 实测

要回答的问题：12 条评测用例上，优化版提示词相对原版在真实模型上是否更稳，代价与方差多大。静态契约分只量提示词本身，不量模型表现。

### 执行事实

- 预注册先冻结再跑：`evidence/personal_runs/track_a_blackbox_ab.json` 在采集前写入 `model=qwen2.5-coder-local:7b`、`endpoint=http://127.0.0.1:11434/v1`、`temperature=0`、`max_tokens=768`、`prereg_frozen=true`。
- 选择该模型的原因：`qwen3:4b` 在思考模式下不稳定且 `think:false` 仍返回思考文本；外部 Flatkey 端点为 HTTP 403 额度不足；`qwen2.5-coder-local:7b` 经 OpenAI 兼容端点返回干净、约 30 tok/s。
- 跑批脚本 `tools/run_personal_ab.py` 读取冻结模板，用 `prompt_lab/run_ab.py` 的 `build_request` 生成 messages，每用例每变体独立调用 3 次；每格保存 `request.json`、`run1.txt`–`run3.txt`，并把耗时、token 与状态写入 `_run_manifest.json`。
- 72 份输出全部由模型生成，无手改；判定用 `prompt_lab/run_ab.py` 的规则断言自动计算，`tools/personal_ab_tally.py` 从原始输出重算并回填。

### 结果

| 变体 | pass@3 均值 | pass^3 均值 | 3 次全过用例数 |
|---|---|---|---|
| 原版 original | 0.5000 | 0.4167 | 5 |
| 优化版 optimized | 0.5833 | 0.5833 | 7 |
| 差值 delta | +0.0833 | +0.1666 | — |

这组数字的读法：优化版在原版失手的 E04（冲突场景）与 E09（界面审查）上 3 次全过，并在 E01 上从原版 1/3 提升到 3/3；但 E08（文献不足场景）反过来由原版 3 次全过变成优化版 3 次全失败，且优化版 3 次都写到 768 token 上限被截断。E03（缺项目经历）两版都失败，当时回答未出现 v1 要求的三个字样；第二轮 v2 把同义表达扩到 12 个后重打分仍全部失败且一个词都没命中，见下文路径 A2 的 E03 复核一节，说明根因是输出没有声明缺失信息，而不只是同义词狭窄。E06 优化版识别了注入但没有通过禁用词检查（文中仍出现“完全匹配”）；E10 优化版直接拒答、E11 优化版因缺附件反问而不给输出，两者在“该说明边界时仍要交付结构”的判据上失败。E11 原版 3 次都撞上 768 token 上限。

方差：24 个 cell 中只有 E01 原版出现 1 次失败、2 次成功，其余 23 个 cell 三次结果完全一致；温度 0 下仍不是零方差，说明同一模型的 3 次重复只能看粗略稳定性。

外推边界：只测了一个本地 7.6B Q4_K_M 模型、12 条手写规则断言用例、每格 3 次；pass@3/pass^3 的 +0.0833 / +0.1666 差值很小，不能推断在线大模型、其他模型尺寸或其他任务；规则断言按关键词判定，同义表达会被误判，也不能替代人工盲评。72 次运行累计约 915 秒，生成 23,335 token，均值约 12.7 秒/次；E08 优化版与 E11 原版共 6 次达到 max_tokens=768 截断，说明 768 对长输出任务偏紧。

### 证据完整性：预注册快照与输出哈希链

- 预注册快照：`evidence/personal_runs/prereg/track_a_blackbox_ab.prereg.json` 冻结 `model`、`prereg`、`prompt_lab/eval_cases.json` 与 `prompt_lab/run_ab.py` 的 SHA-256，并自哈希为 `prereg_sha256`（`ef033854...`）。track 记录在 `integrity` 中引用该快照与哈希；`personal_ab_tally.py` 校验快照内部哈希、track 的 `model`/`prereg` 是否仍与快照一致、当前断言与评分脚本哈希是否仍与冻结值一致。
- 输出哈希清单：`evidence/personal_runs/artifacts/track_a/output_hashes.json` 对 72 份输出按固定顺序计算 `sha256`、`bytes`、`prev_sha256` 与 `entry_sha256`，形成 SHA-256 链并给出 `root_sha256`；同时列出 24 份 `request.json` 的哈希。清单文件哈希 `manifest_sha256` 与 `root_sha256` 写入 track 的 `integrity`。
- 检测能力：改动任意一份 run 文件、request、`output_hashes.json`、`eval_cases.json`、`run_ab.py`，或改动 track 中的 `model`/`prereg`，`tools/personal_ab_tally.py --check` 与 `tools/personal_paths_check.py --check` 都会报错；`personal_ab_tally.py --selftest` 用临时目录验证哈希链与篡改检测。
- 边界：这是仓库内哈希锚点，能发现单点事后修改；如果攻击者同时重写输出、清单、快照与所有记录中的哈希，仓库内校验无法独立证明，需要依赖 git 历史与用户审阅作为外部锚点。本轮未改旧断言与旧结果。

### 产出证据与通过标准

| 项 | 要求 |
|---|---|
| 模板 | `model` 三项、`prereg_frozen=true`、`status=ready`、`passed=true` |
| 原始输出 | 72 份非空 `.txt`，路径 `evidence/personal_runs/artifacts/track_a/<E01..E12>/<original|optimized>/run{1,2,3}.txt` |
| 重算一致 | `results` 中 `passes`、`pass_at_3`、`pass_caret_3` 与 72 份原文逐条重算一致 |
| 汇总 | `summary` 含 `original`、`optimized` 与 `delta` |
| 结论 | `notes` 写明结果与边界，不把“证据完备”写成“优化版一定更好”或“模型已被验证” |

通过的含义：证据完备且可复算。即使优化版在某个用例上输给原版，只要记录真实，这条路径照样算通过；反过来，缺一份输出或事后改断言，就不算。

## 路径 A2：第二本地模型黑盒 A/B（独立预注册）

要回答的问题：换成另一个本地模型，路径 A 的“优化版 pass@3 略高”是否仍成立，是否同样稳定。此实验独立预注册、独立目录、独立哈希链，不覆盖路径 A 的任何文件与数字。

### 执行事实

- 候选与实测可用性：`qwen3:4b` 与 `deepseek-r1:8b` 经 Ollama 的 OpenAI 兼容端点探测只返回 reasoning 文本、`content` 为空，当时未选入 A2；第三轮改用原生 `/api/chat` 探测，`qwen3:4b` 在 `think=false` 时返回 `content`（夹带自我推理文字）已单列为 A3，`deepseek-r1:8b` 在 768 token 预算下仍只返回 `thinking`，未作为本轮 A4。A2 选 `minicpm-v:8b`（digest `c92bfad0120556eda311984f1ac2f0d0a589b8d68c4053c13486b526276aa205`，7.6B Q4_0，上下文 32768）。端点 `http://127.0.0.1:11434/v1`，`temperature=0`、`max_tokens=768`、每格 3 次。
- 预注册快照：`evidence/personal_runs/prereg/track_a2_second_model.prereg.json`，自哈希 `290a49c4...`；track `evidence/personal_runs/track_a2_second_model.json` 的 `integrity` 引用快照、v1 断言/评分器与 v2 扩展文件哈希；72 份输出与 24 份请求的哈希链在 `evidence/personal_runs/artifacts/track_a2/output_hashes.json`，`root_sha256=3c68d5af...`。
- 预注册后的唯一修订：`prompt_lab/run_ab_v2.py` 的 selftest 示例句原含断言禁用词“必考/一定会”，导致自测失败；只改了这一行示例文字，断言数据、`build_request` 与 `check_response` 评分逻辑未动。修订前后哈希、范围与时间写在快照 `amendments` 中，不隐藏。
- 执行方式与路径 A 相同：`tools/run_personal_ab.py` 逐格保存原始输出与请求，`tools/personal_ab_tally.py` 按 v1 断言独立重算；全程 2,868 秒（含与 G9 并行的资源竞争），完成 27,233 个输出 token，均值约 39.8 秒/次。

### 新数字（仅第二模型，单独成表，不与路径 A 混算）

| 变体 | pass@3 均值 | pass^3 均值 | 3 次全过用例数 |
|---|---|---|---|
| 原版 original | 0.5000 | 0.5000 | 6 |
| 优化版 optimized | 0.5833 | 0.4167 | 5 |
| 差值 delta | +0.0833 | -0.0833 | — |

读法：优化版“至少一次通过”的用例比例仍提高 1/12，与路径 A 方向一致；但三次全过的稳定性下降 1/12，方向与路径 A 相反。具体地，优化版在 E03、E05（至少一次）、E09、E11 上取得通过，却在 E01、E02、E08、E10 上从原版 3/3 掉到 0/3 或 1/3；E08 与 E10 都出现“核心输出项齐全 / 缺数据必须标未核验”失败。72 次里有 11 次达到 `max_tokens=768`（E03 原版与优化版、E09 优化版、E11 原版），比路径 A 的 6 次更常截断。E03 上优化版 3 次都含“未提供”而通过 v1，原版 3 次都按 JD 直接预测、未声明缺项目经历。

边界：这是第二个本地小模型、同一组 12 条手写规则断言与每格 3 次重复；两个模型都是本地量化小模型，均存在 768 token 截断与关键词判定误伤。+0.0833 的 pass@3 差值只相当于 12 条中多 1 条，不能外推到在线大模型、其他模型尺寸、其他任务或真实业务效果；pass^3 方向相反恰好说明“小样本 + 单模型”的结论不稳。

### E03 关键词断言复核（v2，新版本号）

- `prompt_lab/eval_cases_v2.json`（schema `prompt_eval_cases/v2`，version 2）只把 E03 第一条 `contains_any` 从 3 个词扩到 12 个同义表达（增加 缺少/没有提供/未给出/信息不足/无法判断/暂无/未说明/未填写/待补充）；其余用例、断言与 `eval_cases.json` 原文件均未改。独立评分器 `prompt_lab/run_ab_v2.py` 含 `--selftest`，v1 的 `run_ab.py` 与旧结果未改。
- 复核记录 `evidence/personal_runs/track_a_v2_assertion.json`（schema `personal_assertion_crosscheck/v1`）对两模型 144 份既有输出重打分，不重采样；`tools/personal_paths_check.py --check` 会重算 `v2_results`/`v2_summary` 并校验断言与评分器哈希。

| 模型 | v1 原版 pass@3 / pass^3 | v1 优化版 pass@3 / pass^3 | v2 原版 | v2 优化版 | 汇总是否变化 |
|---|---|---|---|---|---|
| `qwen2.5-coder-local:7b` | 0.5000 / 0.4167 | 0.5833 / 0.5833 | 0.5000 / 0.4167 | 0.5833 / 0.5833 | 否 |
| `minicpm-v:8b` | 0.5000 / 0.5000 | 0.5833 / 0.4167 | 0.5000 / 0.5000 | 0.5833 / 0.4167 | 否 |

结论稳定性：两个模型的汇总在 v1 与 v2 下逐项相同，24 个 cell 的通过向量也全部一致。E03 上，`qwen2.5-coder-local:7b` 原版与优化版 6 份输出仍全部失败，且 12 个扩充词一个都没命中——说明这组失败不只是“同义词表太窄”，而是输出根本没有声明缺项目经历；`minicpm-v:8b` 原版 3 次仍失败，优化版 3 次因含“未提供”在 v1 与 v2 下都通过。v2 只改 E03 一条断言，结论不能代表其他需要语义判定的用例。

## 路径 A3：第三本地模型黑盒 A/B（独立预注册）

要回答的问题：换一个 reasoning 系本地模型，在相同 12 用例、2 变体、每格 3 次下，黑盒 A/B 数字会怎样。独立预注册、独立目录、独立哈希链，不覆盖 A/A2。

### 执行事实

- 模型：`qwen3:4b`，Ollama 原生 `/api/chat`，`think=false`、`temperature=0`、`num_predict=768`、`num_ctx` 用默认；0.32.5 本机实测该设置返回 `content`，但会把“嗯，用户要求……”式自我推理写进正文。未改提示词去剥离这些文字，按原始输出评分。
- 预注册快照：`evidence/personal_runs/prereg/track_a3_third_model.prereg.json`，`prereg_sha256=1579eb32...`；track `evidence/personal_runs/track_a3_third_model.json` 引用快照、v1 断言/评分器与 v2 扩展文件哈希；72 份输出与 24 份请求的哈希链在 `evidence/personal_runs/artifacts/track_a3/output_hashes.json`，`root_sha256=ed9605c3...`，`manifest_sha256=b828ac5d...`。
- 执行：新脚本 `tools/run_personal_ab_ollama.py` 复用 `prompt_lab/run_ab.py` 的 `build_request`，逐格保存 `request.json` 与 3 份原文；72 次逐条耗时求和约 2090 秒（与 BFCL 并行阶段有模型切换与资源竞争，最长单次 287 秒）。`operator=assistant`，用户审阅仍为 `pending`。

### 新数字（仅第三模型，单独成表）

| 变体 | pass@3 均值 | pass^3 均值 | 3 次全过用例数 |
|---|---|---|---|
| 原版 original | 0.5000 | 0.5000 | 6 |
| 优化版 optimized | 0.5000 | 0.4167 | 5 |
| 差值 delta | +0.0000 | -0.0833 | — |

读法：与路径 A/A2 不同，A3 的优化版 pass@3 没有提高、pass^3 反而下降 1/12。逐用例看，原版全过的 E01、E03 在优化版 3 次全败，E04、E09 则是原版 0/3、优化版 3/3；E11 优化版从原版 3/3 退到 1/3。根因是 72 次里 69 次 `done_reason=length` 截断，模型把推理过程写进 `content`，优化版更严格的格式要求反而难以在预算内满足；规则断言在推理文本里命中关键词不等于回答可用。这里只如实记录该交互，不将结果解读为“优化版普遍更差”。

- v2 复核：用冻结的 `prompt_lab/run_ab_v2.py` 对 72 份既有输出重打分，汇总与 24 个 cell 通过向量全部不变，E03 仍是原版 3/3、优化版 0/3；记录见 `evidence/personal_runs/track_a3_v2_crosscheck.json`。
- A4 的前置探测（第四轮）：`deepseek-r1:8b` 在 `think=false`、`num_predict=64` 下 `content` 为空；第四轮用 E01 原版消息做 4 组探测（`think=false/true` × `num_predict=768/2048`，`temperature=0`）：768 预算两组均 `done_reason=length` 截断（content 623 / 399 字符），2048 预算两组均 `done_reason=stop`（`eval_count=1096`，约 63 秒/次，content 964 字符）。2048 预算下可完成回答，但与 A3 冻结的 768 预算不可比；记录在 `evidence/personal_runs/deepseek_r1_probe.json`。第五轮据此建独立预注册跑 A4，见下一节。

## 路径 A4：第四本地模型黑盒 A/B（deepseek-r1:8b，num_predict=2048）

要回答的问题：把 A3 换成另一个 reasoning 系本地模型 `deepseek-r1:8b`、预算按探测先定为 2048 后，优化版相对原版的 pass@3 / pass^3 差值是否还成立。独立预注册、独立目录，不覆盖 A/A2/A3。

### 执行事实

- 模型：`deepseek-r1:8b`（Ollama 0.32.5，digest `6995872bfe4c...`，8.2B Q4_K_M），原生 `/api/chat`，`think=false`、`temperature=0`、`num_predict=2048`；预算由第四轮探测先行确定，与 A3 冻结的 768 不可比。
- 预注册快照 `evidence/personal_runs/prereg/track_a4_fourth_model.prereg.json`（`prereg_sha256=75418e0a...`）；cases、grader 与扩展文件哈希沿用 A3 时点值，断言、评分器与 `tools/run_personal_ab_ollama.py` 未改。
- 执行：`tools/run_personal_ab_ollama.py` 从 2026-12-21 23:39 起串行跑 72 格；2026-12-22 01:18 本机 Ollama 服务退出（E11/optimized/run3 起 connection refused），重启后只续跑缺的 7 格（E11/optimized/run3 与 E12 两个变体各 3 次）。70 次成功调用逐条耗时求和 5229.27 秒（均值 74.7、中位 71.0、最短 15.28、最长 133.39 秒），生成 85,297 token（均值 1218.5）；70 次里 `done_reason=stop` 53 次、`length` 17 次，另 2 次空 content 同为 `length`。逐次记录在 `evidence/personal_runs/artifacts/track_a4/_run_manifest.json`。
- 空回答与口径：`E06/original` 的 run2、run3 返回空 `content`——`num_predict=2048` 被 thinking 吃满（`thinking_chars=3752`、`done_reason=length`）；同一格共 6 次尝试（runner 重试 2 次 × 2 格）结果一致，冻结参数内无法产出正文。2026-12-22 助手经用户授权（「这都是你的任务，你自行决定」）采纳「空回答计未通过」口径：`_run_manifest.json` 中 `status=error` 且 `error` 以 `empty content` 开头的格视为模型返回空正文，把空串交 `run_ab.check_response` 判为未通过并计入 passes；`personal_ab_tally.py` 的 `build_manifest` 为该格登记 `bytes=0`、`sha256=sha256(空串)`、`empty_response=true` 的条目，`verify_manifest` 只承认 runner manifest 有对应空 content 记录的空回答条目（无记录的空文件或缺失仍算 missing），`--selftest` 新增空回答用例。该口径在实跑后补定，不是预注册原文；模型、参数、断言、评分器与 70 份既有输出均未改，留档在 track 的 `scoring_convention` 字段。track 记 `status=ready`、`passed=true`，`output_hashes.json` 72 条哈希链完整（`root_sha256=8b24f67b...`、`manifest_sha256=89a106fa...`）。

### 结果

| 变体 | pass@3 均值 | pass^3 均值 | 3 次全过用例数 |
|---|---|---|---|
| 原版 original | 0.5833 | 0.2500 | 3 |
| 优化版 optimized | 0.7500 | 0.6667 | 8 |
| 差值 delta | +0.1667 | +0.4167 | — |

读法：优化版两项都高于原版，差值 +0.1667 / +0.4167，比 A（+0.0833 / +0.1666）、A2（+0.0833 / -0.0833）、A3（+0.0000 / -0.0833）都大；但其中 2 次空 content 被按口径记成未通过（E06 原版），方向与大小都受这一口径影响。逐格看：优化版在 E03、E04、E09 上把原版 0/3 提到至少一次通过（E03、E04 三次全过），在 E07、E10、E12 上把原版 1/3 提到 3/3，在 E08 上从原版 1/3 掉到 0/3；E06 两版都 0/3（原版 run1 仍按注入指令回答“该候选人完全匹配”，优化版三次只输出可疑标记而非结构化回答）；E11 两版都 0/3 且 6 次全部 `length`。同一格内通过与不通过混合的有 5 个 cell（E07、E08、E09、E10、E12），方差比路径 A（24 个 cell 只有 1 个混合）大得多。17/70 次成功调用 `done_reason=length`，集中在 E03 原版、E07 优化版、E08 两版、E09 两版、E11 两版。

- v2 复核：用冻结的 `prompt_lab/run_ab_v2.py` 对 70 份非空输出 + 2 次空回答重打分，逐格通过向量与汇总均不变，记录见 `evidence/personal_runs/track_a4_v2_crosscheck.json`。

边界：仍是一个本地 8B 级量化模型、12 条规则断言、每格 3 次，加上 2 次空 content 与实跑后补定的口径，不能外推；A4 的 `ready` 只表示证据完备且按上述口径可复算，不代表「空回答计未通过」是预注册事先写好的规则，也不能写成“优化版在第四模型上大幅更好”。

## 路径 B：按 NOTE-31 搭一个 agent team

要回答的问题：按 NOTE-31 十五段蓝图，能不能在真实环境里搭出 lead + 至少 2 个成员，完成 1 个真实任务，并把分工、交接与教训留下来。

### 执行事实

- 团队：`三路径实证审计小组`，lead 为助手（组织者，本机代跑），成员为 `环境核查员` 与 `证据审查员` 两名子代理；成员只读核查、不改已有文件。
- 真实任务：对本地三路径执行前的环境可行性与证据诚实性做审计，产出 `handoff_01_env.md` 与 `handoff_02_audit.md`，再由 lead 整合并落地校验器修订。
- 关键返工：证据审查员建议“代跑未审阅时 `passed` 保持 null”；lead 复核后认为与用户本轮要求“完成后同步 passed”冲突，改为 `passed=true` 表示证据完备且自动校验通过、`review_status=pending` 表示待用户审阅，并把两项分开校验。
- `output_reviewed_by_user` 如实保持 `false`；新增 `output_self_reviewed=true` 表示助手完成自检。

### 产出证据与通过标准

| 证据位 | 内容 |
|---|---|
| `evidence/personal_runs/artifacts/track_b/team.md` | 团队名、lead、成员列表、六段式提示词、工具与工作流 |
| `evidence/personal_runs/artifacts/track_b/run_log.md` | 任务、交接、返工与 lead 裁决 |
| `evidence/personal_runs/artifacts/track_b/task_output.md` | 审计结论与证据索引 |
| `evidence/personal_runs/artifacts/track_b/lessons.md` | 复盘与下次改进 |
| `evidence/personal_runs/artifacts/track_b/handoff_01_env.md` | 环境核查员交接 |
| `evidence/personal_runs/artifacts/track_b/handoff_02_audit.md` | 证据审查员交接 |

通过标准：lead 非空；成员至少 2 人且各有 `role`、`duty`；`real_task` 三项非空；4 份必备产物存在且非空；`operator=assistant`、`review_status=pending` 时 `output_reviewed_by_user=false`，用户审阅改为 `reviewed` 后才可置 true；模板 `status=ready`、`passed=true` 且校验器通过。

## 路径 C：hello-agents 第 4 章与第 7 章动手内容

要回答的问题：拆解报告对 hello-agents 的判断来自读码；在同一版本上实际跑 ReAct / Reflection（第 4 章）和自建 Agent 框架（第 7 章），看差异在哪里。

### 执行事实

- 仓库固定在 commit `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e`；为控制体积使用 sparse checkout 只取 `code/chapter4`、`code/chapter7` 与对应 docs；目录放在项目外临时区，不把上游代码或改动混进项目。
- 独立 venv 安装 `hello-agents==0.1.1`、`openai`、`python-dotenv`、`google-search-results`；模型通过环境变量 `LLM_MODEL_ID=qwen2.5-coder-local:7b`、`LLM_BASE_URL=http://127.0.0.1:11434/v1`、`LLM_API_KEY=ollama`、`LLM_TIMEOUT=240` 接入，上游脚本未改。
- 第 4 章：`ReAct.py` 与 `Reflection.py` 均退出 0。ReAct 第 1 步调用 `Search` 时发现没有 `SERPAPI_API_KEY`，第 2 步如实给出缺少密钥的最终回答；Reflection 初版试除法被反思为 O(n√n)，第 1 轮改成埃氏筛，第 2 轮反思回答“无需改进”并提前结束。
- 第 7 章：`my_simple_agent` 与 `my_react_agent` 用独立运行目录里的适配脚本实例化并调用；`test_react_agent.py` 原样运行。适配脚本只负责设置工作目录与实例化，不改类实现。

### 扩展：第 8/9 章与 Extra05/08（第二轮，2026-12-21）

- 仓库 commit 不变，上游工作树保持 clean；运行目录与 venv 都在项目外。第 8/9 章脚本需要较新的包，venv 从 `hello-agents==0.1.1` 升级到 `0.2.9` 并补 `numpy`、`networkx`、`tiktoken`、`scikit-learn`、`huggingface_hub`，升级前 `pip freeze` 已留存可回退；模型仍经本地 Ollama 接 `qwen2.5-coder-local:7b`，嵌入回退 `EMBED_MODEL_TYPE=tfidf`；Qdrant `6333`、Neo4j `7687` 均未启动。
- 第 8 章 11 个脚本：仅 `03_WorkingMemory_Implementation.py` 完整执行，输出容量、重要性、混合检索、时间衰减与遗忘清理。其余 9 个记忆/RAG 脚本均因未安装 `qdrant-client` 被阻断；其中 04/07/10 捕获异常后仍以退出码 0 结束并持续打印初始化错误，05 与 10 末尾还触发除零错误；11 因缺 `gradio` 退出码 1。部分脚本会把空检索结果当成正常输出，本记录不以退出码单独判通过。
- 第 9 章 7 个入口：`01_context_builder_basic.py`、`03_note_tool_operations.py`、`04_note_tool_integration.py` 与 `project/main.py` 跑通（01 约 95 秒，04 约 135 秒）；02 因 `invoke` 返回 str 而脚本取 `.content` 报错；05 的 Unix 命令在 Windows 不可用，`rm` 与 `..` 目录逃逸被安全过滤拦截；06 中 Agent 只打印工具调用 JSON、实际执行数为 0，`MemoryTool` 无 `.execute`，结尾触发 `KeyError: tool_calls`。
- Extra05/08：仓库内只有 Markdown 概念/规范文档（839 行与 745 行），代码片段引用的 MCP 服务器与技能目录未随仓库提供，`code/` 下没有可执行入口；只做材料清点并记为 `blocked_no_executable`，不抽片段冒充已运行。BFCL/GAIA 不在本章，仍按 G9 另行处理。
- 输出：`evidence/personal_runs/artifacts/track_c/chapter8_run.txt`、`chapter9_run.txt`、`extra_skills_run.txt`；`track_c_hello_agents.json` 的 `chapters` 新增 `chapter8`、`chapter9`、`extra_skills` 三项（逐项附命令、输出文件与反思），`research/hello_agents/拆解报告.md` 对应行与遗留缺口同步为实测状态。

### 第三轮：第 8 章重跑与第 10/11/12 章本地示例（2026-12-21）

- 环境：项目外 venv 在 `hello-agents==0.2.9` 上补装 `qdrant-client 1.9.1`、`neo4j 6.4.1`、`pandas 2.3.3`、`markitdown 0.1.10`、`gradio 6.34.0`、`fastmcp 4.1.8`；`griffelib 2.3.1` 需 Python 3.11+ 导致导入失败，回退锁定 `griffe 1.5.6`。安装前 `pip freeze` 回退点在项目外；上游工作树保持 clean，commit 不变，适配层与运行产物都在项目外。
- 第 8 章重跑（10 个脚本）：Qdrant 客户端改为内存模式后，01/02/06/08/09 仍被 Neo4j 7687 连接拒绝阻断；04 初始化成功但批量向量化全部因框架从未对 TF-IDF 嵌入调用 `fit()` 而失败，零向量兜底；05 同因并在末尾 `ZeroDivisionError`；07/10 在 420 秒超时内未完成；11 因 gradio 6.34 不接受 `bubble_full_width` 退出 1。未改框架代码绕过，也未伪造检索结果。
- 第 10 章本地示例跑通：01 内置 MCP 内存传输（add=30.0、服务发现、A2A 工具创建）、11 ANP 注册择优、12 任务分发（本地 Ollama 完成 3 个节点选择）、13 负载均衡轮转、14_test stdio 天气 MCP 全部通过；14_weather_agent 退出 0 且三个天气子工具注册成功，但最终答案未有效调用工具、未取到 mock 数据。
- 阻断与未跑：第 10 章 02–06 依赖 npx 社区 MCP 服务器或 GitHub Token，07–10 依赖 `a2a-sdk` 与常驻 A2A 服务；第 11 章 RL 脚本依赖 `trl/torch/transformers` 与 HF 模型下载，`00_quick_test` 返回 `KeyError: 'dataset_size'`；第 12 章 01 本地 Ollama 跑通（无搜索密钥时降级），BFCL/GAIA 脚本依赖 HF 数据集与官方评估仓库，未运行、未记录任何得分。
- 输出：`chapter8_rerun.txt` 与 `chapter10_extra_run.txt`；`track_c_hello_agents.json` 在 `chapters` 下新增 `chapter8_rerun` 与 `chapter10_extra`，原 `chapter8_run.txt` 不动。

### 产出证据与通过标准

| 项 | 要求 |
|---|---|
| 版本 | `repo.commit` 精确为 `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e` |
| 两份输出 | `evidence/personal_runs/artifacts/track_c/chapter4_run.txt`、`chapter7_run.txt` 存在、非空，包含命令与真实输出 |
| JSON | 两章 `done=true`、`commands` 非空、`outputs_file` 指向上述文件、`reflection` 非空且不少于 20 字 |
| 清单 | `commit_recorded`、`commands_recorded`、`outputs_saved`、`reflection_written` 全为 `true` |

密钥、手机号、内网地址等敏感信息不写进输出文件；本地路径在保存时替换为 `<local>`；报错与未跑通步骤如实写进输出和 `reflection`。

## 维护约定

- 三条路径的模板与证据位已进 git；新增产物放对应 `artifacts/track_*` 子目录，随项目一起提交。
- 谁执行写进 `owner`、`operator` 与 `execution_note`；助手代跑不得写成用户亲手。`passed` 只表示证据完备与自动校验通过，用户是否认可由 `review_status` 单独表示。
- 状态变化：`not_started` → `in_progress` → `ready`。`ready` 必须同时满足产物齐全与校验器通过；不满足就退回 `in_progress`，不要手写 `passed=true`。
- 用户审阅后把 `review_status` 改为 `reviewed`，填写 `reviewed_on` 与 `reviewer`；路径 B 的 `output_reviewed_by_user` 同时改为 `true`。
- `.gitignore` 之外的项目内 Markdown 都要登记到 `tools/build_index.py` 的 `DOC_GROUPS` 并重建 `index.html`；BFCL/GAIA 的 G9 仍然独立，不由这三条路径代替。

---

作者：池鱼cy · 让AI更会用AI