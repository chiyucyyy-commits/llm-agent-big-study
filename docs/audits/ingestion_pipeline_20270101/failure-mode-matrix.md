# 故障模式覆盖矩阵（Phase 8）

账本：`pipeline-ledger.json`（P0–P4 PASS，P5–P8 FAIL）。覆盖 **5/9**。未覆盖 4 行的残留风险没有完成签署，因此 P8 判定 FAIL。

| # | 故障类（账本枚举） | 覆盖 | 覆盖物（有实测证据的） | 残留风险 | 责任 |
|---|---|---|---|---|---|
| 1 | schema_drift | 是 | `contracts/<ds>.schema.json` ×8 基线 + `contracts/drift-policy.json` + `reports/schema_diff-<ds>.json`（8/8 safe，0 change）；`validate_platform.py` 字段/枚举检查 | 漂移比对只在审查侧运行，未接入 CI；字段示例值已从 profile 剔除（避免泄露原文） | 内容主编排 |
| 2 | duplicate_rows | 是 | `reports/dq-<ds>.json` unique(id) 8/8 通过（distinct == rows）；`idempotency_rerun` 8/8；`intake_check.py` id 唯一 + URL 规范化去重 + 落点存在 | `dedupe_of` 只要求非空、不校验指向的 id 存在；URL 归一化忽略查询串，同路径不同参数会被判重（偏保守） | 内容主编排 |
| 3 | bad_data_poisoning | 是 | CI `validate_platform.py`（题库/答案/评测 JSON 结构、卷标配对、来源编号登记、公开版 lint、index 新鲜度）+ `intake_check.py` 枚举 + `build_library.validate` 18 字段与中英变量成对 + `audit_agent_surface` 证据六字段合同 | 台账 title 空值 1/180（B6-28，deferred lead_only，仅 warning）；本次新增 dq 断言未接 CI | 内容主编排 |
| 4 | stale_data | **否** | 部分：`validate_platform.py` 的 `index.html` 新鲜度比对（fresh build == committed，阻断） | `evidence/repro_runs.json`、`evidence/prompt_library_eval.json`、`docs/concept-glossary.md`、`workbench.html` 无新鲜度/同步阻断；无 SLA 超时检查（freshness 仅能从 git 提交时间推断） | 内容主编排 |
| 5 | late_out_of_order | 是（不适用） | 无事件流：全部源为快照、写路径为整文件重写（`profiles/*` update_pattern=snapshot_replace）；迟到材料=人工补登新条目并重跑门禁 | 无 | 内容主编排 |
| 6 | unsafe_backfill | **否** | 部分：整文件全量重建幂等有界（`build_html()` 两次一致，16–18 s）；`backfill-plan.md` 给出窗口与顺序 | 无窗口参数化脚本、无 `--dry-run`、evidence 无产物指纹、无原子写（`write_text` 直接覆盖）；回滚只靠 git | 内容主编排 |
| 7 | dag_dependency_error | **否** | 部分：`validate_platform.py` 新鲜度能抓「漏跑 build_index」；`intake_check` 抓「落点不存在」 | 无编排器（顺序只在 playbook 文字里，且漏列 build_glossary / build_repro_runs）；漏跑 build_library/evaluate_prompts 时旧产物不报错 | 内容主编排 |
| 8 | rate_limit_extract_failure | **否** | 快照管道本身无外网抽取 | 外网探测（`tools/check_links.py`、调研回源）在账本范围外，且无定时重试与 latest 指针；四份链接快照并存 | 调研会话 |
| 9 | cost_blowout | 是 | CI 单作业 `timeout-minutes: 10`；CI 内无付费 API 调用；复现单脚本 timeout 180 s | 人工 Ollama A/B 不受本矩阵约束（本机算力） | 内容主编排 |

## 按严重度排序的缺口

1. **高 · 构建链无编排与构建清单**（#6/#7）：五步重建全靠人记；无产物指纹，evidence 类产物失配不会被发现。→ 新增 `tools/build_all.py`（含 `--check` 与 `evidence/build_manifest.json`）。
2. **高 · 三个现成校验器未接入 CI**：#4 的 `concept_lexicon_check.py`、`concept_expansion_check.py`（两者单独跑均退出 0），以及本次新增的 `schema_diff`+`dq_checks`（`run_audit.py`）。→ 在 `validate_platform.py` 的 `run_tool` 清单各加一行。
3. **中 · 可观测性缺位**（#4）：无 freshness / volume / latency 落盘指标；`monitoring.json` 已给出指标定义与基线，但都是「建议接 CI」状态。
4. **中 · 台账血缘弱**（#2/#3）：64 条提示词仅 8 条被台账 `placement` 引用，24 个 NOTE- 前缀条目无台账引用；`dedupe_of` 不校验指向；`verify` 与 `status` 无组合语义规则；`title` 1 条空值（B6-28）。
5. **中 · 共享工作区无单写者互斥**（#7）：审查期间观测到 `validate_platform` 因并行会话在建文件红 3 条（`CHANGELOG.md` 引用新调研目录、第 6 站讲义引用新增脚本名），以及另一会话审计文档触发公开 lint。→ 写产物前取锁或约定提交前 `build_all --check`。
6. **低 · 文档预算**：Markdown 合计 2,774,275 B / 预算 2,950,000 B（94%，余量约 175 KB，未含本目录）。
7. **低 · 非原子写**：`build_index.py` 的 `write_text` 直接覆盖 `index.html`（`ledger.py` 已用 tmp+replace）。

## 单一下一步

在 `tools/validate_platform.py` 的 `run_tool` 清单追加 `concept_lexicon_check.py --check` 与 `concept_expansion_check.py --check`（两行），顺带补一次 `run_audit.py` 的 schema_diff+dq 调用；改动 < 20 行。验证：`validate_platform.py` 退出 0；把 `docs/concept-glossary.md` 任意改一个字后复跑应变红（证明接线生效）。

## 签署

未覆盖的 4 行（stale_data / unsafe_backfill / dag_dependency_error / rate_limit_extract_failure）**未获豁免签署**。补齐上面「单一下一步」后，#4 可转覆盖；#6/#7 需 `build_all` 落地后才能转覆盖。
