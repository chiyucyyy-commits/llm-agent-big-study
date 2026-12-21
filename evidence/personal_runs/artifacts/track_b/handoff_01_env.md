# Handoff 01 · 环境可行性核查（NOTE-31 前置）

核查时间 2026-12-21；方式：只读，未发任何 Ollama 生成请求，未改动项目已有文件。基线 tag `pre-personal-paths-20261221`；Track A 后台跑批中，本核查未争抢模型资源。

## 1. 文件现状与缺口

| 文件 | 现状 | 缺口 / 风险 |
|---|---|---|
| `eval/personal_paths.md` | A/B/C 路径、模板位、通过标准齐全，与校验器口径一致 | 无矛盾；建议顺序 C → B → A |
| `tools/personal_paths_check.py` | selftest 与 `--check` 均通过，0 错误；工作区相对 tag 有未提交改动（放宽 owner 口径、补 operator/review_status 校验） | 改动未入基线，回滚需留意；依赖 `prompt_lab/run_ab.py`（存在，12 用例 E01–E12、52 条提示词） |
| `tools/personal_ab_tally.py` | selftest 通过；`--check` 现 20/72 份输出，缺 52 份 | 未填 model 或未冻结预注册时不统计；缺一份不能置 ready |
| `tools/run_personal_ab.py` | 本地存在，**未入 git**（tag 不含，manifest 同样未跟踪） | 续跑需留存副本；走 OpenAI 兼容端点，自带重试与 manifest 落盘 |
| `track_a_blackbox_ab.json` | `in_progress`；model=`qwen2.5-coder-local:7b`、`access=local`、`endpoint=http://127.0.0.1:11434/v1`、temperature 0、max_tokens 768；`prereg_frozen=true` | results/summary 为空、`passed=null`；代跑身份待用户审阅确认 |
| `track_b_agent_team.json` | `not_started`，team/real_task/checklist/artifacts 全空 | 4 份产物、checklist 六项待填；模板结构与校验器一致 |
| `track_c_hello_agents.json` | `not_started`，`repo.commit` 为空，两章 `done=false` | 仓库未克隆；commit 须精确为 `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e`；依赖待装 |

## 2. 本机环境（只读 /api/version、/api/tags）

| 核查项 | 结果 |
|---|---|
| Ollama | 0.32.5；`127.0.0.1:11434` 监听中（PID 9892） |
| 模型 | `qwen2.5-coder-local:7b` 在位（约 4.47 GB）；另有 `qwen3:4b`、`deepseek-r1:8b`、`minicpm-v:8b` |
| Python | 3.10.2（系统 Python）；requests 2.32.5；openai、python-dotenv 已装；langchain 未装 |
| 网络与仓库 | github.com 可达（200）；项目无 git remote；hello-agents 无本地副本，固定 commit 待拉取 |

## 3. 各路径最易失败点与降级方案

### 路径 A · 黑盒 A/B 实测

1. **格式与断言不稳**：7B 本地模型在对抗/冲突类用例易偏题，768 token 截断会缺关键词。降级：先用 `--only-case` 单格跑通再铺开；截断就上调 max_tokens 并记入 notes；不达标如实留 `pass=false`，不改断言；若换本地模型（备选 qwen3:4b / deepseek-r1:8b），必须先改 model 并重新冻结预注册，不可中途切换。
2. **争抢或端点不可用**：跑批占满资源导致超时；Ollama 退出或端口被占则连接被拒。降级：脚本跳过已存在的非空 run 文件，按 manifest 断点续跑；失败项记 `error` 不阻塞其余用例；端点不通先确认 11434 监听并重启 `ollama serve`，再用 `--only-case` 补齐缺口。

### 路径 B · 亲手搭 agent team

1. **分工失真、无真实产物**：蓝图靠最多 5 个 intake 问题推导，成员职责易重叠；无可检查结果即不通过。降级：先定本月可落地、能产出文件的任务，写清 `title / input / definition_of_done`；先出 3–5 角色分工表再建角色，职责边界写入 team.md；逐行留交接（谁→谁、输入、输出摘要、耗时、是否返工）。
2. **四份产物缺项或留空**：team.md / run_log.md / task_output.md / lessons.md 任一为空即失败。降级：会话、工作台、脚本三选一即可，先建空模板再填；交接当场写 run_log；任务产物落盘后再写验收结论与复盘；checklist 六项必须全真，不允许只声明不落地。

### 路径 C · hello-agents 第 4/7 章

1. **版本与依赖对不上**：仓库未本地克隆，章节脚本可能依赖 langchain 等本机缺失包，Python 版本不一致易踩版本坑。降级：clone 后精确 `git checkout 8e7cfaac`；建独立虚拟环境按仓库 requirements 安装，缺包逐个补；报错原样存入 chapter4_run.txt / chapter7_run.txt 并写入 reflection，不算伪造通过。
2. **模型接入方式**：脚本默认接 OpenAI 或在线 Key，本机无在线 Key；本地 Ollama 需改写脚本 base_url 才能用。降级：先用 Ollama 兼容端点 `qwen2.5-coder-local:7b` 跑通 ReAct / Reflection 最小脚本；硬编码 SDK 时按仓库说明改 base_url 与 key 占位，密钥打码；reflection 对照平台 `reflection_anchor.py` 与第 8 站框架读码写差异。

## 4. 总体结论

环境基本就绪：Ollama 0.32.5 在线，目标模型在位，Python 与 requests/openai/dotenv 可用，GitHub 可达。路径 A 待补 52 份输出，跑批脚本与 manifest 需留存入 git；路径 B 成败取决于真实任务、分工表与四份留痕产物，不依赖外部服务；路径 C 前置缺口是拉取固定 commit 仓库、装齐依赖、把模型端点改为本地 Ollama，langchain 缺失是首个待补项。
