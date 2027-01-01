# 回填与重放方案（Phase 6）

**现状判定：FAIL（部分满足）。** 本管道写路径全部是「整文件、全量、确定性重建」，幂等且有界；但没有窗口参数化、没有 dry-run 开关、evidence 类产物没有指纹校验，回滚只能靠 git。

## 可重放对象矩阵

| 产物 | 重建命令（不动真源） | 幂等性 | 有界性（实测） | dry-run 方式 | 回退 |
|---|---|---|---|---|---|
| `index.html`、`workbench.html` | `python -X utf8 tools/build_index.py` | 整文件重写，两次构建字节一致 | 16–18 s / 次，1,527,412 字符 | 内存构建 `build_index.build_html()` 取 sha256 与已提交比对（本次实测两次一致：`3ba2f1fc…`，且等于当时已提交 `index.html`） | `git checkout <sha> -- index.html workbench.html` |
| `docs/concept-glossary.md` | `python -X utf8 tools/build_glossary.py`（不带 `--merge`） | 从 `data/concept_glossary.json` 重渲染 | 毫秒级 | 重渲染后 `concept_lexicon_check.py --check` 应为 0 | git |
| `prompt_lab/library.md`（连带回写 `prompts.json.stats`） | `python -X utf8 prompt_lab/build_library.py` | 先 validate 再整写，stats 由 entries 重算 | 毫秒级 | 先跑 `build_library.validate` 逻辑；无 --dry-run | git |
| `evidence/prompt_library_eval.json` | `python -X utf8 prompt_lab/evaluate_prompts.py` | 覆盖写；质量门槛在 `prompts.json.quality_gates` | 秒级 | 无 | git |
| `evidence/repro_runs.json` + `evidence/runs/*.txt` + `evidence/environment.json` | `python -X utf8 tools/build_repro_runs.py` | 覆盖写；产物不含时间戳，重复运行内容一致 | 21 个 SPECS ×(主命令+selftest)，单脚本 timeout 180 s | 无；可只读 `evidence/runs/<key>.stdout.txt` 复核 | git |

## 「窗口」怎么落

本管道没有事件时间轴，**等价窗口 = 数据子集**：

1. **台账批次窗口**（追加，不重算）：新批次只追加 `batches[]`，不重写旧批次结论；旧结论有误在批次报告勘误并用 `dedupe_of` 指回旧条目。回填 = 重跑 `intake_check.py --check`。
2. **调研包窗口**（单包独立）：`research/<pack>/` 自包含，重做某包只改该目录 `evidence.json` 与文档，不触碰其他包。
3. **提示词窗口**（按 id 区间）：`prompt_lab/shards/intake_manifest.json` 已有 4 个 12 条分片，但分片只做了切片，没有并行调度与回写脚本；当前回填仍是「改 `prompts.json` → 跑 build_library / evaluate_prompts / build_index」。
4. **词典窗口**：`tools/build_glossary.py --merge` 从 `.ctx` 分片重建整个 `concept_glossary.json`，属全量重建，不是增量。

## 下游重算顺序（缺一即不一致）

`build_library.py` → `evaluate_prompts.py` → `build_glossary.py` → `build_index.py`（内部再调 `studio/build_workbench.py`）→ `validate_platform.py`。
注意：`prompt_lab/intake_playbook.md` §二第 5 步只列了前两步与 build_index/audit/validate，**没有列 build_glossary 与 build_repro_runs**——回填时容易漏。

## 迟到与更正

- 迟到材料：追加新条目，`verify` 保持 `unreachable/partial` 原状态不升格；不覆盖旧 `verify` 结论。
- 更正已发布内容：改真源 md / json → 全量重建 → `validate_platform.py` 的 index 新鲜度比对强制「提交的 index == 重建结果」。

## 缺口与补法（按优先级）

1. `tools/build_index.py` 增加 `--dry-run`（只算不写）与 `--out` 临时文件 + `os.replace` 原子替换。
2. 新增 `tools/build_all.py`（顺序执行上面五步，写 `evidence/build_manifest.json`：产物 sha256 + 输入文件 sha256；`--check` 模式只比对）。
3. 为 `evidence/*.json` 与 `workbench.html` 补指纹校验（纳入 manifest 与 `validate_platform.py`）。
4. 复用现有分片清单，给 `prompt_lab/shards/` 配一个只做「按分片校验、合并回写」的脚本（真并行仍由会话执行）。

## 明确不做

- 不重写旧批次结论、不给已完成调研包改历史证据。
- 不删除旧链接快照文件（只加 latest 指针）。
- 回填一律提交后跑 `validate_platform.py`，不跳过 CI。
