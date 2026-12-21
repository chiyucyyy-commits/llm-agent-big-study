# Prompt Lab：提示词清洗、评测与结构化库

位置：`LLM Agent Big Study/prompt_lab`｜当前状态：静态契约评测已通过；模型黑盒 A/B 未运行（如实标注）。

## 这个目录解决什么

把散落在参考项目代码、日常对话记录、随手记与独立调研文档里的提示词收拢成**可分类、可版本化、可评测、可直接复制**的一套资产，并给第 1 站提供真实案例与复现。

| 文件 | 作用 |
|---|---|
| `prompts.json` | 机器可读提示词库：29 条，含来源、分类、原版、问题、优化版、变更、变量、风险 |
| `library.md` | 人读版：按 8 类分组，列出每条的问题、改动与可直接复制的优化版 |
| `build_library.py` | 从 `entries_reference.py`、`entries_external.py`、`entries_notes.py` 重新生成 `prompts.json` 与 `library.md` |
| `evaluate_prompts.py` | 10 维 × 0–2 分静态契约评测，写 `evidence/prompt_library_eval.json` |
| `benchmarks.md` | 一手来源调研：PromptRobust、FormatSpread、MT-Bench、G-Eval、HELM、APE、OPRO、ProTeGi、DSPy、PromptAgent、promptfoo |
| `rubric.md` | 静态契约 rubric 与黑盒 A/B 验收规则 |
| `eval_cases.json` | 12 条预注册黑盒用例（正常、缺输入、对抗、冲突、高风险） |
| `run_ab.py` | 黑盒 A/B 的请求构造与断言校验；`--selftest` 已通过 |
| `corpus_cleaning.md` | 语料来源、清洗规则、去重记录、未处理项与隐私边界 |

## 当前结果（先看数字）

- 条目：29 条（参考项目 9、独立调研 5、对话记录 6、平台原创 1、随手记 8）；处置：25 条改写、3 条保留（`REF-07`、`CHAT-10`、`RESEARCH-01`）、1 条新增（`PLAT-01`）。
- 分类：8 类（系统人格 8、风格约束 1、学术写作 2、研究调研 6、仓库审计 4、视觉设计 1、技术方案 1、元提示词 6）。
- 静态契约分（满分 20）：原版均值 7.62，优化版均值 18.48，均值差 +10.86；29 条中优化版最低 11（唯一风格片段 `REF-01`，按片段豁免结构分），其余 28 条均 ≥16。
- 静态评测 10/10 条不变量通过；`run_ab.py --selftest` 通过（12 用例 × 29 条目引用合法）。
- **未运行**：真实模型黑盒 A/B。本地小模型 `qwen3:4b` 在 15.8 秒内未完成最小 JSON 指令且只输出思考文本；没有可用外部 API Key。已有 `eval_cases.json` 与 `run_ab.py`，不把静态分写成实测质量提升。

## 怎么用

1. 找现成提示词：打开 `library.md`，按分类找到条目，复制代码块。
2. 查原版与差异：在 `prompts.json` 里按 `id` 搜索，看 `original_text`、`issues`、`changes`。
3. 改完提示词后回归：把 `entry["optimized_text"]` 改写为新的 `original_text`，运行 `build_library.py` 与 `evaluate_prompts.py`，检查 10 条不变量与分数变化。
4. 接真实模型做黑盒：用 `run_ab.py --request E01 --variant optimized` 生成请求，跑 3 次后用 `--check E01 --response-file ...` 校验；不要只跑一次就宣布提升。
5. 新增条目：在 `entries_external.py` 或 `entries_notes.py` 按同 schema 添加；`variables` 里每个 `{{var}}` 必须出现在 `optimized_text`，`build_library.py` 会校验。

## 三条边界

- 静态契约分只测“要素齐不齐、边界清不清”，不测“模型答得对不对”，且可被模板化写法抬高；不作质量排名。
- 随手记来源经过阶段盘点与关键词筛选：候选 14 条，入库 8 条并补全 `CHAT-07` 原文；图片与语音未做 OCR 转写，其他聊天记录未读取。
- 参考项目只读：9 条参考项目提示词的优化版只存在本库，未回写原仓库；要落到参考项目需另开副本与回归评测。

---

作者：池鱼cy · 让AI更会用AI