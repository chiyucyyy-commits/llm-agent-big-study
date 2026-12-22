# Prompt Lab：提示词清洗、评测与结构化库

位置：`LLM Agent Big Study/prompt_lab`｜当前状态：静态契约评测已通过；两条本地模型黑盒 A/B 与 E03 断言 v2 复核已由助手代跑，待用户审阅（`operator=assistant`）。

## 这个目录解决什么

把散落在参考项目代码、日常对话记录、随手记与独立调研文档里的提示词收拢成**可分类、双语可读、可评测、可直接复制**的一套资产，并给第 1 站提供真实案例与复现。

| 文件 | 作用 |
|---|---|
| `prompts.json` | 机器可读提示词库：64 条，含来源、分类、原版、问题、优化版（中文 `optimized_text` + 英文 `optimized_text_en`）、变更、变量、风险；顶层带 `languages`、`slot_labels` |
| `library.md` | 人读版：按 10 类分组，列出每条的问题、改动与可直接复制的优化版；每条含 **中文版** 与 **English** 两个代码块，不写版本号，变量渲染成 `【中文标签】` / `[English label]` |
| `translations_en.json` | 64 条英文优化版底稿（schema `prompt_library_translations_en/v1`），构建时与中文条目按 id 合并 |
| `slot_labels.py` | 157 个变量（156 个槽位 + `role`）的中英标签表；`build_library.py` 用它把 `{{var}}` 渲染成可读待填字段并校验覆盖齐全 |
| `build_library.py` | 从 `entries_reference.py`、`entries_external.py`、`entries_notes.py`、`entries_notes_extra.py`、`entries_notes_batch3.py`、`entries_notes_batch4.py`、`entries_platform.py` 与 `translations_en.json` 重新生成 `prompts.json` 与 `library.md`，并校验双语占位符集合一致、槽位标签齐全、英文 ≥40 词且 CJK ≤20、无版本前缀 |
| `notes_ideas.md` | 随手记里不入 prompt 库的高质思路：85 个设计交互词汇、术语对照、SCI 七步流程、项目评审 rubric、游戏科学十条、许愿式编程（Wish Coding）与最小模板、求职提示词索引、文章线索，第三批的论文语言检查、UI 设计方法、语域错配代号表、后端词汇与元提示词，第四批的外部资源索引与协作笔记，以及第五批（2026-12-22）的输出长度/格式约束与精准名词两条 |
| `notes_batch3.md` | 第三批（2026-12-21）23 张截图与粘贴文本的盘点、去重结论、未读全清单与落点 |
| `notes_batch4.md` | 第四批（2026-12-21）链接、X 帖、短链、截图与口述共 48 项的盘点、核验结论与落点 |
| `notes_batch5.md` | 第五批（2026-12-22）用户口述两条知识点的盘点、判定与落点 |
| `closure_batch4.md` | 第四批 48 项逐项落地闭环：材料 → 落点 → 验证 → 判定，只登记项写清理由 |
| `intake_playbook.md` | 材料入库长期方案：五阶段流水线、agent team 边界、台账 schema、规模扩展策略与质量门禁 |
| `synthesis.md` | 前两轮 19 条随手记条目的归纳：六类触发场景、五段式母版、原话到原则、七个反模式、长度账与归档判断（第三批见 `notes_batch3.md`） |
| `evaluate_prompts.py` | 10 维 × 0–2 分静态契约评测，门槛从 `prompts.json.quality_gates` 读取，写 `evidence/prompt_library_eval.json`（内含 A/A2/v2 黑盒快照） |
| `benchmarks.md` | 一手来源调研：PromptRobust、FormatSpread、MT-Bench、G-Eval、HELM、APE、OPRO、ProTeGi、DSPy、PromptAgent、promptfoo |
| `rubric.md` | 静态契约 rubric 与黑盒 A/B 验收规则 |
| `eval_cases.json` | 12 条预注册黑盒用例（正常、缺输入、对抗、冲突、高风险） |
| `run_ab.py` | 黑盒 A/B 的请求构造与 v1 断言校验；`--selftest` 已通过 |
| `eval_cases_v2.json`、`run_ab_v2.py` | 仅扩充 E03 同义表达的 v2 断言与独立评分器；不改 v1 文件，复核记录见 `evidence/personal_runs/track_a_v2_assertion.json` |
| `corpus_cleaning.md` | 语料来源、清洗规则、去重记录、未处理项与隐私边界 |

## 当前结果（先看数字）

- 条目：64 条（参考项目 9、独立调研 5、对话记录 6、平台原创 13、随手记 31）；处置：42 条改写、3 条保留（`REF-07`、`CHAT-10`、`RESEARCH-01`）、19 条新增（`PLAT-01` 至 `PLAT-13`、`NOTE-16`、`NOTE-21`、`NOTE-23`、`NOTE-26`、`NOTE-27`、`NOTE-31`）。
- 分类：10 类（系统契约 10、风格约束 3、学术写作 6、研究调研 11、工程编码 4、数据分析 2、仓库审计 5、视觉设计 6、技术方案 5、元提示词 12）。
- 去角色人设（2026-12-22）：中文与英文优化版去掉“你是……”“You are …”类角色扮演句，改为任务、输入边界、输出契约、验收的写法；`系统人格` 分类更名为 `系统契约`，新增 `工程编码`、`数据分析` 两类与 12 条平台原创（`PLAT-02` 至 `PLAT-13`）。
- 静态契约分（满分 20）：原版均值 5.02，优化版均值 19.02，均值差 +14.00；64 条中优化版最低 11（风格片段 `REF-01`）与 12（风格片段 `NOTE-15`），按片段豁免结构分，其余 62 条均 ≥16。2026-12-22 扩充的 12 条平台原创为 19–20 分，只说明要素齐全。
- 静态评测 10/10 条不变量通过；`run_ab.py --selftest` 与 `run_ab_v2.py --selftest` 通过（12 用例 × 64 条目引用合法）。
- 注：`synthesis.md` 属归纳文档，前两轮 19 条随手记条目的结构、原则与反模式已整理在内；第三批 6 条见 `notes_batch3.md`，第四批 6 条见 `notes_batch4.md`。
- **已代跑（待用户审阅）**：黑盒 A/B 由助手在本机 Ollama 执行，`operator=assistant`。路径 A `qwen2.5-coder-local:7b` 72 份输出：原版 pass@3 0.5000 / pass^3 0.4167，优化版 0.5833 / 0.5833。第二模型 A2 `minicpm-v:8b` 另 72 份：原版 0.5000 / 0.5000，优化版 0.5833 / 0.4167；两个本地小样本、12 条规则断言，不外推。E03 同义词 v2 对 144 份输出重打分，汇总与逐格不变。详见 `eval/personal_paths.md` 与 `evidence/personal_runs/`（`review_status=pending`）；A/B 汇总与哈希链用 `tools/personal_ab_tally.py`。

## 怎么用

1. 找现成提示词：打开 `library.md`，按分类找到条目，按需复制 **中文版** 或 **English** 代码块；首页提示词库卡片可直接切换语言、展开全文、复制当前语言版本。
2. 查原版与差异：在 `prompts.json` 里按 `id` 搜索，看 `original_text`、`issues`、`changes` 与 `optimized_text_en`。
3. 改完提示词后回归：把 `entry["optimized_text"]` 改写为新的 `original_text`（如涉及英文版同步改 `translations_en.json`），运行 `build_library.py` 与 `evaluate_prompts.py`，检查 10 条不变量与分数变化。
4. 接真实模型做黑盒：用 `run_ab.py --request E01 --variant optimized` 生成请求，跑 3 次后用 `--check E01 --response-file ...` 校验；不要只跑一次就宣布提升。
5. 新增条目：在 `entries_external.py`、`entries_notes.py`、`entries_notes_extra.py`、`entries_notes_batch3.py` 或 `entries_notes_batch4.py`、`entries_platform.py` 按同 schema 添加，并在 `build_library.py` 的 `ENTRIES` 里登记，同时在 `translations_en.json` 补英文版；非提示词的思路与术语放 `notes_ideas.md`；新批次按 `intake_playbook.md` 先写台账 `data/intake_ledger.json` 并用 `tools/intake_check.py --check` 校验；`variables` 里每个 `{{var}}` 必须出现在 `optimized_text`，变量须在 `slot_labels.py` 有中英标签，`build_library.py` 会校验。

## 三条边界

- 静态契约分只测“要素齐不齐、边界清不清”，不测“模型答得对不对”，且可被模板化写法抬高；不作质量排名。
- 随手记来源经过两轮全量复筛（409 条文本，100 字以上 144 条）：入库 19 条（`NOTE-01` 至 `NOTE-19`，其中 `NOTE-16` 由阅读笔记转化）并补全 `CHAT-07` 原文；2026-12-21 第三批从 23 张截图与粘贴文本再入 6 条（`NOTE-20` 至 `NOTE-25`，其中 `NOTE-21`、`NOTE-23` 由笔记转化），盘点见 `notes_batch3.md`；第四批从链接、截图与口述文本再入 6 条（`NOTE-26` 至 `NOTE-31`），盘点见 `notes_batch4.md`；重复、过短、求职个案与非提示词思路不入库（思路见 `notes_ideas.md`）；图片与语音未做 OCR 转写，其他聊天只复查本人长文本且无新增；2026-12-22 第五批 2 条口述知识点属原则与经验，不入 prompt 库，盘点见 `notes_batch5.md`。
- 参考项目只读：9 条参考项目提示词的优化版只存在本库，未回写原仓库；要落到参考项目需另开副本与回归评测。

---

作者：池鱼cy · 让AI更会用AI