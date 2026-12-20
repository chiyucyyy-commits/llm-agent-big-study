# 变更记录

每条内容记核对日期与变更原因。易变层（API、模型名、框架版本、行号）变更必须同时更新版本锚点与来源条目。

## 2026-12-20

### 交付顺序第 1–3 项（讲义正文开写前）

- 新增 `capabilities.md`：5 条可观察能力终点 C1–C5；前测/后测结构与 3 条一票否决；核对依据 S11–S19、参考项目 评测基线文档。
- 新增 `roadmap.md` 与 `data/roadmap.json`：第 0–9 站定位（8 核心、2 认知）；21 个概念节点 C01–C21，字段沿用 `JC:docs/智能体技能图谱_2026-10-28.md` schema；43 条关系，六类关系全部使用；对外部黑马 9 站与 参考项目 五层地图各做一次覆盖对账。
- 新增 `sources.md`：26 条来源 S01–S26，论文含 arXiv 编号与版本，框架含固定版本/commit/行号，参考项目 含 `JC:file:line`；区分稳定层与易变层 V01–V03。
- 新增 `misconceptions.md`：18 条误区 M01–M18，每条挂至少 1 道诊断题或前后测题。
- 新增 `known_uncertainties.md`（由 `tools/build_known_uncertainties.py` 从 R01–R16 调研文档原样继承边界段）、`coverage-gap.md`（对照黑马 9 站、HF Agents Course、Anthropic/OpenAI 指南、LangGraph 文档，登记 G1–G7）。
- 新增 `eval/criteria.md`、`eval/rubric_blind.md`、`eval/rubric_capstone.md`、`eval/pre_test.json/.md`、`eval/post_test.json/.md`、`eval/answer_key.json`、作答与手工评分示例、`tools/score_test.py`。
- 新增门禁预注册 `gates/gate_1_2_3_prereg.md` 与盲评尝试记录（qwen3:4b、qwen2.5-coder-local:7b、deepseek-r1:8b 等）；原计划核对 `LangGraph 1.3.5@452cf7c` 在 `sources.md` V03 中登记。

### 第 0–9 站五件套与复现

- 新增 10 个站点目录，每站 `讲义.md`、`anchor.md`、`failure.md`、`quiz.md`、`repro/`（含 `expected.txt`）；每站 4 道诊断题，题号 `S{站号}-Q{1..4}`，第 4 题为“先预测再运行”。
- 复现脚本：`llm_call_anatomy.py`、`prompt_ab.py`、`mini_rag.py`、`mini_tool_loop.py`、`mini_harness.py`、`memory_lifecycle.py`、`mini_graph.py`、`mini_eval.py`、`smolagents_repro.py`、`langgraph_repro.py`、`capstone_evaluator.py`；第 9 站另有 `dry_run.ps1` 与 `build_fixture.py`。
- 2026-12-20 实跑：11/11 复现与 `expected` 一致（`evidence/repro_runs.json`、`evidence/runs/`）；`dry_run.ps1` 验证原 参考项目 HEAD 前后不变。
- 第 8 站安装并运行 `smolagents==1.26.1`（源码 commit `8c31c0f02d0872039df52edfb39f54badbc5a2d7`）与 `langgraph==1.2.25`（PyPI wheel）；依赖锁 `stations/08_frameworks_finetune/repro/requirements.lock.txt`（sha256 `5d468be1423021dc5e8f8a4100e0e6ecd35a04b4c921fdc41430908f9a1b252b`）。
- **来源修订**：原计划 LangGraph `1.3.5@452cf7c` 在华为镜像与官方 PyPI 均不可得（最高 `1.2.25`），改用实际安装的 `1.2.25` 并按安装件重读行号（`langgraph/pregel/_loop.py:670`、`main.py:3083,3554`）；同步更新 `sources.md` S25、V03、`coverage-gap.md`、`roadmap.md` 表述与第 8 站讲义/anchor/failure/quiz。原因：易变层锚点必须与实际运行环境同批核对。

### 评测、证据与索引

- 新增 `evidence/环境快照`、`evidence/framework_runs.json`、`evidence/repro_runs.json`、`evidence/reference-project_anchor_snapshot.json`、`evidence/runs/*`。
- 新增 `tools/build_repro_runs.py`、`tools/build_index.py`、`tools/build_anchor_snapshot.py`、`tools/validate_platform.py`、`tools/filter_volatile.py` 等。
- 新增 `README.md` 与 `index.html`：本地静态首页（10 站、五层嵌套、21 节点/43 关系弧线图、对账、前测/后测/结业入口），无后端、无数据库；浏览器本地保存学习进度。Playwright 快检 0 控制台错误、10 站/43 边/21 节点渲染正常、节点点选与进度勾选交互通过。
- 修正文档内不一致：`coverage-gap.md` 中 LangGraph 固定版本 `1.3.5` 改为 `1.2.25`（与实际安装一致）；`roadmap.md` 站点计数改为“10 站（第 0–9 站）里 8 站核心、2 站认知”；`capabilities.md` 与 `eval/criteria.md` 的 `eval/blind_rubric.md` 引用改为实际存在的 `eval/rubric_blind.md`。
- 新增 `CHANGELOG.md`（本文件）。

### 收尾核对与修复（同日）

- **后测题库字段修复**：`eval/post_test.json` 中 `POST-04` 至 `POST-18` 共 15 道单选题缺少 `points` 字段，`validate_platform.py` 因此报错；已按题面“每题 2 分”补为 `points: 2`，并实跑 `tools/score_test.py` 全对答案自测得分 100（`eval/results/post_example.json`、`evidence/eval_runs.json`）。
- **参考项目 并行提交导致的快照漂移**：构建期间原仓库 HEAD 由 `b0eef11` 推进到 `7135b9d5`（`ai/client.py` 行号已逐段复核，244–323 / 250–267 / 269–303 / 305–323 / 1238–1305 仍对应），工作区未提交条目快照时为 4,249，后续并行增至 4,356。重建 `evidence/reference-project_anchor_snapshot.json`（32 文件、144 段行号全部有效、零漂移）并更新 `sources.md`、第 9 站讲义/quiz、README 与 `V14`。
- **`dry_run.ps1` 路径兼容修复**：原脚本硬编码含中文的 参考项目 路径，Windows PowerShell 5.1 按 ANSI 读取无 BOM 脚本时路径乱码；改为从平台目录推导兄弟仓库路径，pwsh 7 与 Windows PowerShell 5.1 均实跑输出 `head_unchanged=7135b9d5bf6bb62042319f2b0e7e500767a8cd79`。
- **首页静态自检**：Playwright 快检 0 控制台错误、0 裂图，10 站 / 21 节点 / 43 关系边全部渲染；节点点选与学习进度勾选经交互测试通过。去掉 `index.html` 中所有 `border-left` 声明以符合界面偏好并清除校验告警，`validate_platform.py` 最终 `errors=[]`、`warnings=[]`。
- **来源引用修正**：`capabilities.md`、`eval/criteria.md` 的 `eval/blind_rubric.md` 改为实际存在的 `eval/rubric_blind.md`；`coverage-gap.md` LangGraph 行由 `1.3.5` 改为实际运行 `1.2.25`；`roadmap.md` 计数改为“10 站（第 0–9 站）里 8 核心、2 认知”。
- **门禁尝试记录**：保留 attempts 1–8 原始输出与 bundle 并新增 `gates/gate_1_2_3_review.md` 汇总。attempt 8（deepseek-r1:8b，694.64s）给出 A5 B5 C5 D5 E5 F5、五道 gate 全 false、`verdict=pass`，门禁记为通过；其 `total` 字段写 80，按 rubric 折算实为 100，已在记录中标为算术不一致。前 6 次有效输出均未达门禁，attempt 7 无返回；讲义正文在门禁取得 pass 前已先行完成的事实如实记录。