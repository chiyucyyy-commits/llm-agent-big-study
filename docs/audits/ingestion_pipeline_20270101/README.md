# 数据摄取与发布流水线审查（ingestion-pipeline-architect，2027-01-01）

**结论：P0–P4 通过，P5–P8 未通过 —— 整条链路「契约与门禁扎实，编排与可观测缺位」，暂不能给生产就绪签署。** 审查只新增本目录与 `.ctx/ingestion_audit_20270101/` 工作目录，未改任何真源。

| 阶段 | 判定 | 一句话证据 |
|---|---|---|
| P0 源与汇画像 | PASS | 8 个数据集都有 `profiles/<ds>-profile.json`（schema/null/volume/keys/update_pattern）且 SLA 六项填满、blockers=0 |
| P1 抽取策略 | PASS | 8/8 定 `full_snapshot`：源是 git 跟踪快照（21–502 行，单文件 ≤ 480 KB），无时间戳水位，全量读 < 1 s，SLA 7–30 d 可满足（理由写在 `pipeline-dag.json` 各 dataset 节点） |
| P2 契约与漂移 | PASS | `contracts/<ds>.schema.json` ×8 基线 + `drift-policy.json`；`schema_diff.py` 8/8 退出 0（safe，0 change） |
| P3 幂等与装载 | PASS | 写路径全是整文件重写；`unique(id)` 8/8 通过；`idempotency_rerun` 8/8 通过（注意：该脚本对 merge 模式恒过，实据以 unique 为准） |
| P4 质量关卡 | PASS | `dq/<ds>.json` ×8 干跑：blocking 0、warning 1（台账 `title` 空值 B6-28）；每集有 quarantine 目标；仓库原有 4 个 CI 阻断门仍在 |
| P5 编排与依赖 | **FAIL** | 构建顺序只在 `prompt_lab/intake_playbook.md` 文字里（还漏列 build_glossary / build_repro_runs）；无编排器、无重试退避、无 poison-pill 上限、无单写者互斥 |
| P6 回填与重放 | **FAIL** | 全量重建幂等有界（`build_html()` 两次一致：sha256 前缀 `3ba2f1fc`，1,527,412 字符，16–18 s，且等于已提交 `index.html`）；但无窗口脚本、无 dry-run、evidence 无指纹、非原子写 |
| P7 可观测与血缘 | **FAIL** | 只有 `index.html` 有内容寻址新鲜度比对；无落盘指标与构建清单；台账→提示词血缘 8/64 条，24 个 NOTE- 前缀条目无台账引用 |
| P8 就绪审计 | **FAIL** | 故障模式覆盖 5/9；未覆盖 4 行未签署（见 `failure-mode-matrix.md`） |

## 1. 管道地图

| 层 | 对象（本次抽取行数） | 路径 | 写入方 |
|---|---|---|---|
| 源 | 原始材料批次（180 条，10 批） | `data/intake_ledger.json` | 主编排人工登记 |
| 源 | 提示词（64 条，双语） | `prompt_lab/prompts.json` | 批次定稿合并；`build_library.py` 回写派生 stats |
| 源 | 术语词典（280 条，9 层） | `data/concept_glossary.json` | `build_glossary.py --merge` |
| 源 | 概念图（60 节点 / 141 关系）+ 学习工具（78 节点 / 28 卡） | `data/roadmap.json`、`learning_map.json`、`flashcards.json` | 会话内构建脚本 |
| 源 | Markdown 语料（158 篇：内嵌 83 篇 + 归档若干） | `docs/`、`human/`、`stations/`、`research/` 等 | 各主题会话 |
| 源 | 调研证据（17 包 502 条） | `research/**/evidence.json` | 各调研会话（只增不改旧包） |
| 源 | 复现结果（21 个 SPEC） | `evidence/repro_runs.json` | `tools/build_repro_runs.py` 实跑后覆盖写 |
| 产物 | 首页单文件 | `index.html`（审查时点 1,527,412 字符，并行会话仍在重建） | `tools/build_index.py`（内嵌文档 / 提示词 / 概念图 / 统计） |
| 产物 | 架构工作台 | `workbench.html` | `studio/build_workbench.py`（被 build_index.main 调用） |
| 产物 | 词典、提示词库、评测 | `docs/concept-glossary.md`、`prompt_lab/library.md`、`evidence/prompt_library_eval.json` | `build_glossary.py`、`build_library.py`、`evaluate_prompts.py` |
| 门禁 | 发布前校验 | `tools/validate_platform.py`（串 intake_check / audit_agent_surface / personal_paths_check / public_paths_check / repo_hygiene_check）、`repo_hygiene_check.py`、`check_repro_offline.py`、`run_ab*.py --selftest` | CI `.github/workflows/validate.yml`（push/PR/手动，10 分钟超时） |
| 发布 | GitHub Pages | 仓库内无部署工作流（按分支发布） | — |

依赖图（含「现状 / 孤立 / 建议新增」标记与每条边）：`pipeline-dag.json`。血缘表与指标定义：`monitoring.json`。

## 2. 风险点（按严重度）

1. **高 · 构建链没有编排器与构建清单。** 五步重建（build_library → evaluate_prompts → build_glossary → build_index → validate_platform）只写在 playbook 文字里，且 playbook §二漏了 build_glossary 与 build_repro_runs。漏跑 build_library / evaluate_prompts 时旧产物不报错；只有 `index.html` 过期会被 `validate_platform.py` 抓住。evidence 类 JSON 没有指纹，失配不可见。
2. **高 · 三个现成校验器未接 CI。** `tools/concept_lexicon_check.py`（词典 md↔json 同步）与 `tools/concept_expansion_check.py` 单独跑均退出 0，但 `validate_platform.py` 的 `run_tool` 清单和 `validate.yml` 都没调用它们；本次新增的 `run_audit.py`（schema_diff + dq_checks）同样只在本目录干跑。
3. **中 · 可观测性缺位。** 数据里不写时间戳（公开版 lint 禁止 `generated_at`/`captured_at`/`reviewed_at` 这类键），新鲜度只能靠 git 提交时间；没有 freshness / volume / latency 的落盘指标；`workbench.html` 没有新鲜度比对；外链快照四份并存（`link_reachability`、`link_recheck`、`round2`、`round3`）无 latest 指针——这些均在账本范围外或只有缺口记录。
4. **中 · 台账校验器只查「键存在」，不查语义。** 实测 1 条 `title` 为 null：`B6-28`（deferred、lead_only、unreachable）；`dedupe_of` 只要求非空字符串、不校验指向的条目 id 是否存在；`verify` 与 `status` 无组合规则（如 unreachable 但 filed 允许通过）。血缘：64 条提示词仅 8 条被 `placement` 引用，24 个 NOTE- 前缀条目无台账引用。
5. **中 · 共享工作区无单写者互斥。** 审查期间（并行会话在建文件）`validate_platform.py` 曾退出 1：`public_paths_check` 报 3 处（`CHANGELOG.md` 引用新建调研目录、第 6 站讲义两处引用新增复现脚本名），对应会话重建后消失；另有一份其他会话的审计 md 触发公开 lint（本机绝对路径）。门禁对「进行中的工作区」敏感，无锁也无「回到绿再提交」的约定执行点。
6. **低 · 文档预算接近上限。** `audit_agent_surface` 读数：Markdown 合计 2,774,275 B / 2,950,000 B（94%，余量约 175 KB，未含本目录）。
7. **低 · 写产物非原子。** `build_index.py` 直接 `write_text` 覆盖 `index.html`，进程中断可能留半成品（`ledger.py` 已用 tmp+replace，其余脚本未用）。

## 3. 演进方案（三步，每步可独立验收）

**第 1 步（立即，< 20 行改动）**：`tools/validate_platform.py` 的 `run_tool` 清单追加 `concept_lexicon_check.py --check`、`concept_expansion_check.py --check`，并补 `run_audit.py` 的 schema_diff+dq 调用。
验收：`python -X utf8 tools/validate_platform.py` 退出 0；把 `docs/concept-glossary.md` 任意改一个字后复跑应变红（证明接线生效）。

**第 2 步（编排 + 清单，半天量级）**：新增 `tools/build_all.py` —— 顺序执行 `build_library → evaluate_prompts → build_glossary → build_index`，写 `evidence/build_manifest.json`（每个产物 sha256 + 输入文件 sha256）；`--check` 只比对不写；`build_index.py` 加 `--dry-run` 与 tmp+`os.replace`；在 CI 增加 `build_all --check` 与 freshness SLA 一步（`git log -1 --format=%cI -- <path>` vs SLA）。
验收：干净树 `build_all --check` 退出 0；只改 `prompts.json` 任一字段后退出 1 并指名失配产物；`validate_platform.py` 仍退出 0。

**第 3 步（血缘与规则补强，1 天量级）**：`intake_check.py` 增规则——`dedupe_of` 指向存在的条目 id、`verify`/`status` 组合矩阵、`filed` 条目 `title` 非空；给 `B6-28` 补标题或把「deferred 允许空标题」写进契约并留档；把 24 个 NOTE- 前缀条目回填 `placement` 或写明豁免；给链接快照加 `latest` 指针；`workbench.html` 纳入新鲜度比对。
验收：新增规则后 `intake_check.py --check` 退出 0 且错误样本能红；血缘覆盖 64/64 或豁免清单有据。

## 4. 验证方式（可复跑）

```powershell
set SKILL_SCRIPTS=<ingestion-pipeline-architect 技能目录>\scripts
python -X utf8 docs/audits/ingestion_pipeline_20270101/run_audit.py   # 退出 0 = 8 套 DQ 全过 + 8 份 schema_diff 全 safe
python -X utf8 tools/validate_platform.py                             # 仓库总门禁
python -X utf8 tools/repo_hygiene_check.py --check
python -X utf8 <技能目录>\scripts\ledger.py --ledger docs/audits/ingestion_pipeline_20270101/pipeline-ledger.json verify
```

本次已实测：`run_audit.py` 退出 0（blocking 0 / warning 1）；`ledger.py verify` 不变量成立（P0–P4 PASS、P5–P8 FAIL，无「低阶段未过而高阶段 PASS」）；`intake_check.py --check`、`public_paths_check.py --check`（首次即过）、`repo_hygiene_check.py --check`、`audit_agent_surface.py --check` 在审查开始时的读数均退出 0；`concept_lexicon_check.py --check`、`concept_expansion_check.py --check` 退出 0；`build_html()` 两次内存构建一致且等于当时已提交的 `index.html`。

审查收尾时复跑 `validate_platform.py` 退出 1，3 条报错**全部来自并行会话的在建文件、与本目录无关**：`docs/audits/2027-01-01-perf-solution-research.md` 触发公开 lint（本机绝对路径）；`docs/README.md` 与 `CHANGELOG.md` 引用了尚未登记内嵌/归档的 `product-proposal.json`（去路径门禁）。同次读数 `intake_check_exit=0`、`agent_surface_audit_exit=0`、`personal_paths_check_exit=0`，公开 lint 命中不含本目录任何文件；`repo_hygiene_check` 同一条越界报错也仅指向该 perf 文件。两次读数存于 `reports/gates-readings.json`（绝对路径已脱敏）。

## 5. 边界与未验证项

- **未核实**：GitHub 分支保护是否要求 `validate` 检查通过。仓库内只有 `validate.yml` 与 `welcome-pr.yml`，无部署工作流，Pages 按分支发布会与检查作业并行——CI 红灯是否阻断上线取决于仓库设置，本次未查。
- **不在账本范围**：外链可达性探测（`evidence/link_*`）、人工 Ollama A/B（`evidence/personal_runs`）。它们只作为旁路证据记录缺口。
- **并行会话**：审查期间有其他会话在改 `index.html`、`evidence/repro_runs.json`、部分讲义；文中的读数都是标注时点的实测值，`run_audit.py` 可随时复跑刷新。
- **`B6-28` 例外**：台账 `title` 空值只列为 warning（该条 deferred、lead_only、不进下游），是否豁免待裁决；若裁决为必填，则升级为 blocking 并补标题。

## 6. 本目录清单

| 文件 | 作用 |
|---|---|
| `extract_records.py` / `run_audit.py` | 从真源抽规范化记录到 `.ctx` 工作目录；一键复跑画像/契约/漂移/DQ |
| `pipeline_spec.json` | 8 个数据集的 key、装载语义、SLA、DQ 断言（机器可读单一配置） |
| `profiles/<ds>-profile.json` | P0 画像（已填 SLA、owner、volume、update_pattern 裁决） |
| `contracts/<ds>.yml`、`contracts/<ds>.schema.json`、`contracts/drift-policy.json` | P2 人读契约 + 机器基线 + 漂移策略 |
| `dq/<ds>.json`、`sla.json` | P4 DQ 套件配置；SLA 汇总 |
| `reports/dq-<ds>.json`、`reports/schema_diff-<ds>.json`、`reports/summary.json`、`reports/gates-readings.json` | 本次干跑读数 + 仓库门禁两次读数（路径脱敏） |
| `pipeline-dag.json` | P5 目标 DAG（节点/边/缺口） |
| `backfill-plan.md` | P6 回填与重放方案 |
| `monitoring.json`、`runbook.md` | P7 指标基线、血缘表、12 类故障处置 |
| `failure-mode-matrix.md` | P8 故障模式覆盖矩阵（5/9）与单一下一步 |
| `pipeline-ledger.json` | 追加式账本（P0–P8 判定 + 证据） |
