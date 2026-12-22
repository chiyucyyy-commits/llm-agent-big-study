# 第 8 站锚点：框架固定版本与源码行号

隔离环境：`stations/08_frameworks_finetune/.venv`｜依赖锁：`repro/requirements.lock.txt`

## 一、版本与安装事实

| 框架 | 实际固定版本 | 安装来源 | 核对结果 |
|---|---|---|---|
| smolagents | `1.26.1` | PyPI 镜像 wheel `smolagents-1.26.1-py3-none-any.whl` | 安装成功；源码 commit 记录为 `8c31c0f02d0872039df52edfb39f54badbc5a2d7`（S24） |
| LangGraph | `1.2.25` | PyPI 镜像 wheel `langgraph-1.2.25` | 原计划 `1.3.5` 在镜像与官方 PyPI 均不存在（最高 `1.2.25`），实际运行 `1.2.25` |

## 二、smolagents 源码行号（安装件 `.venv/Lib/site-packages/smolagents/agents.py`）

| 方法 | 行号 | 作用 | 与第 3/4 站手写实现的对应 |
|---|---|---|---|
| `MultiStepAgent._run_stream` | `540-611` | 按 `max_steps` 循环；调用 `_step_stream`；捕获 `AgentError` 记入 `ActionStep.error`；结束时产出 `FinalAnswerStep` | 对应 `mini_tool_loop.py` 的外层循环与 `max_steps` 停止条件 |
| `MultiStepAgent._step_stream` | `772-820` | CodeAgent 路径的步骤生成（规划/代码动作/观察） | 第 4 站状态机 EXECUTE 段 |
| `ToolCallingAgent._step_stream` | `1276-1359` | 调 `model.generate(...)` 取 `ChatMessage`；解析 `tool_calls`；执行；返回 `ActionOutput` | 对应手写循环“请求模型→解析→执行→写回观察” |
| `process_tool_calls` | `1361+` | 把 `ChatMessageToolCall` 转 `ToolCall`，调用 `execute_tool_call`，把结果作为 `ToolOutput` 写回记忆 | 对应工具路由与观察回填 |
| `execute_tool_call` | `1453+` | 实际执行工具并处理错误分支 | 对应 schema 校验后的工具执行；不替你做业务幂等与授权策略 |
| 模型契约 | `models.py:94-190,452-482` | `ChatMessageToolCallFunction / ChatMessageToolCall / ChatMessage / Model.generate` | 复现的 `ScriptedModel` 实现该契约；`TokenUsage` 字段为 `input_tokens/output_tokens` |

## 三、LangGraph 源码行号（安装件 `.venv/Lib/site-packages/langgraph/pregel/`）

| 方法 | 行号 | 作用 | 与手写实现的对应 |
|---|---|---|---|
| `PregelLoop.tick` | `_loop.py:670` | 准备待执行任务、执行、更新状态与 checkpoint 的一步 | 对应第 4 站状态机的一次转移与状态保存 |
| 主循环调用 | `main.py:3083,3554` | `while loop.tick():` 驱动图执行 | 对应 `mini_harness.py` 的外循环；停止由 `recursion_limit` 等条件控制 |

## 四、为什么只选这两个

- 二者代表两种不同控制流风格：`smolagents` 是“多步 Agent 循环封装”，`LangGraph` 是“显式状态图 + checkpoint”。固定版本读源码，可以对照第 3、4 站手写实现，说清框架代做与额外成本。
- 不做 Dify、LangChain、OpenAI Agents SDK 的横向对比，不评分排名；这是平台明确的边界外。

## 五、未做与边界

- 未接真实 LLM，两个复现用确定性脚本模型验证控制流；因此不能据此评价框架在真实模型下的效果。
- 未做微调训练；第 8 站只给决策顺序。
- `langgraph==1.2.25` 的 wheel 无上游 commit 映射到行号，因此来源记录以固定版本号 + 安装件行号为准；`docs/sources.md` S25 与 `V03` 已同步修订。

---

作者：池鱼cy · 让AI更会用AI
