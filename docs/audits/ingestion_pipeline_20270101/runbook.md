# 故障处理手册（Phase 7 · Runbook）

每条：症状 → 定位 → 修复 → 验证。命令均在仓库根目录执行。

## F1 index.html 过期

- 症状：`validate_platform.py` 报 `index.html is stale or differs from build_index.build_html()`。
- 定位：`python -X utf8 tools/build_index.py`（只重写 `index.html` 与 `workbench.html`，不动真源）。
- 验证：`python -X utf8 tools/validate_platform.py` 退出 0。
- 预防：提交前固定跑「重建 → validate」。

## F2 公开去路径门禁失败

- 症状：`public_paths_check_exit: 1`，报错形如 `docs/xxx.md: stations/...` 或 `某文件.py`。
- 定位：报错给「内嵌文档相对路径 : 命中词」；命中词是仓库内真实文件名或目录前缀（`stations/`、`prompt_lab/` 等）。
- 修复：改那份 md（去掉内部文件名/目录，或改写为说明文字）；模板与 JSON 数据同样适用。改完必须重建 `index.html`。
- 验证：`validate_platform.py` 退出 0。
- 实例（2027-01-01 审查时观测到，后由对应会话修复）：`CHANGELOG.md` 引用新建调研目录、第 6 站讲义引用新增复现脚本名，共 3 处。

## F3 公开版 lint 命中

- 症状：`public release lint: <文件>: <类别>`。
- 类别与修法：本地绝对路径（改相对路径或工程目录占位）｜项目专名（删内部项目名）｜个人语料标识（删来源会话/传输工具名）｜写作时间戳键（删 `generated_at`/`captured_at`/`reviewed_at` 这类键，改用 git 提交时间）。
- 验证：`validate_platform.py` 退出 0。

## F4 未登记的 Markdown

- 症状：`audit_agent_surface` 报「既未内嵌也未登记为非内嵌归档的 Markdown: [...]」。
- 修复：写进 `tools/build_index.py` 的 `DOC_GROUPS`（要进阅读器），或落到 `NON_EMBEDDED_PREFIXES` / `NON_EMBEDDED_EXACT` 已覆盖的目录（`docs/audits/`、`docs/每日认知拓展/`、`prompt_lab/batches/`、`prompt_lab/notes/`、`research/`、`evidence/personal_runs/artifacts/`）。
- 验证：`python -X utf8 tools/audit_agent_surface.py --check`。

## F5 台账校验失败（intake_check）

- id 重复或前缀不符 → 改条目 id 为 `B<批>-NN`。
- `placement 文件不存在 / 提示词不存在 / 来源不存在` → 先补落点，再回填 placement。
- `URL 重复 … 如属重复登记请在 dedupe_of 写明` → 填 `dedupe_of` 指向既有条目 id。
- `未出现在批次报告` → 在 `batches[].report` 指向的报告里补该条目 id。
- 验证：`python -X utf8 tools/intake_check.py --check` 退出 0。

## F6 提示词 schema / 变量失败

- 症状：`prompt_lab/build_library.py` 以 `SystemExit` 结束（duplicate ids / missing … / variable … absent / placeholder mismatch / missing slot labels …）。
- 修复：按报错 id 补 `optimized_text_en`（≥ 40 英文词、中文 ≤ 20 字）、两侧 `{{var}}` 成对、枚举归入 `taxonomy`。
- 验证顺序：`build_library.py` → `evaluate_prompts.py` → `build_index.py` → `validate_platform.py`。

## F7 词典 md 与 json 不同步

- 症状：`concept_lexicon_check.py --check` 报 `docs/concept-glossary.md 与机器可读词典不同步`。
- 修复：`python -X utf8 tools/build_glossary.py`（只渲染，不改 json）→ 再跑 `concept_lexicon_check.py --check` 与 `build_index.py`。

## F8 复现失败

- 定位：`evidence/repro_runs.json` 对应 key 的 `status=fail`、`stderr_tail`；`evidence/runs/<key>.stdout.txt` 与 `<key>.selftest.txt`。
- 修复：修脚本或 `expected*.txt`（先确认预期变化是真实的），重跑 `python -X utf8 tools/build_repro_runs.py`。
- 验证：`repro_runs.json` 全部 `status=pass` 且 `all_pass=true`；`check_repro_offline.py` 退出 0。

## F9 并行会话在建文件导致门禁红

- 症状：`validate_platform.py` 红在非本会话负责的文件（常见于共享工作区多会话并行时）。
- 处理：不代改、不代删；在提交说明与 `.ctx` 记录归属，等对应会话收尾后复跑；只对本会话产物负责。

## F10 文档预算告急

- 症状：`audit_agent_surface.py` 报 Markdown 合计超 2,950,000 B 预算（本次审查基线 2,774,275 B，余量约 175 KB）。
- 处理：把长篇调研从 md 迁到非 md 载体或合并重复章节；确需扩容须评审后改预算常量。

## F11 契约漂移（schema_diff）

- 退出 2（quarantine：新增必填列 / 可空收紧）：人工裁决后更新 `contracts/<ds>.schema.json` 基线并同步下游。
- 退出 3（breaking：删列 / 改类型 / 重命名）：停构建，先改下游读取方，再换基线。

## F12 观测渠道

- CI：`.github/workflows/validate.yml`（push/PR/手动，单作业 10 分钟超时）失败即告警。
- 本地复跑：`set SKILL_SCRIPTS=<技能>/scripts` 后 `python -X utf8 docs/audits/ingestion_pipeline_20270101/run_audit.py`。
- 账本：`docs/audits/ingestion_pipeline_20270101/pipeline-ledger.json`（`ledger.py verify` 查不变量）。
