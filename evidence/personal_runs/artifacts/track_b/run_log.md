# Run Log · 三路径实证审计小组

日期：2026-12-21
执行者：助手（本机代跑，operator=assistant）
审阅状态：待用户审阅（review_status=pending）

## 1. Lead 定义任务

- 任务：在三路径正式执行前，审计当前脚本、模板与校验规则的缺口，输出诚实性修订方案。
- 验收：1 名 lead + 2 名成员；两名成员各交一份只读核查报告；Lead 整合并落地最小改动。
- 交接：Lead → 成员 1（环境核查员）、成员 2（证据审查员）。

## 2. 成员 1（环境核查员）执行

- 输入：三路径说明、两份校验/统计脚本、三份模板、本机 Ollama 只读接口。
- 做了什么：只读核查本机 Ollama 0.32.5、`qwen2.5-coder-local:7b` 在位、Python 3.10.2、GitHub 可达；读取 `tools/run_personal_ab.py`；运行校验器 selftest 与 `--check`。
- 产物：`evidence/personal_runs/artifacts/track_b/handoff_01_env.md`。
- 关键结论：路径 A 最大风险是 768 token 截断与模型争抢，续跑可依赖已有非空文件跳过；路径 B 最大风险是分工失真和四份产物留空；路径 C 最大风险是依赖缺失和模型端点接入。
- 返工/提示：指出 `tools/run_personal_ab.py` 尚未入 git，提醒 Lead 本轮提交时纳入版本管理；指出 Track A 正在写入，未并发改文件。
- 交接给：Lead。

## 3. 成员 2（证据审查员）执行

- 输入：三份模板、`tools/personal_paths_check.py`、`tools/personal_ab_tally.py`、`tools/run_personal_ab.py`、`eval/personal_paths.md`、`coverage-gap.md`。
- 做了什么：逐行检查 owner 约束、passed 语义、产物校验、预注册冻结与 checklist 联动。
- 产物：`evidence/personal_runs/artifacts/track_b/handoff_02_audit.md`。
- 关键发现：`owner` 同时承担归属人与执行人语义；旧校验器硬锁 `owner=用户本人` 与 Track A 代跑记录冲突；`output_reviewed_by_user` 在用户未审阅时不能被写成 true；产物只查非空、无来源核验。
- 返工/分歧：成员 2 建议“代跑未审阅时 `passed` 保持 null，审阅通过后才置 true”。Lead 复核后认为该建议会与用户本轮明确要求的“完成后同步 passed”冲突，改为：`passed=true` 仅表示证据完备、脚本自动校验通过；`review_status=pending` 单独表示未获用户审阅；`reviewed_on` 与 `reviewer` 在 reviewed 时必填。该分歧已写入 `lessons.md`。
- 交接给：Lead。

## 4. Lead 复核与落地

- 复核两份交接，采纳：拆分 operator 与 owner 语义、新增 `review_status`、强制 `operator=assistant` 时 `owner=助手（本机代跑）` 且 `execution_note` 非空、Track B 的 `output_reviewed_by_user` 与 `review_status` 联动且新增 `output_self_reviewed`。
- 未采纳：代跑未审阅时 `passed=null`（理由：与用户本轮要求同步 passed 的指令冲突；改为在文档与校验器中明确定义 passed 与 review_status 各管一件事）。
- 未完成：预注册快照哈希、产物与 manifest 的自动交叉核验仍待后续补；用户审阅仍为 pending。
- 状态：团队任务完成，等待用户审阅四份产物。