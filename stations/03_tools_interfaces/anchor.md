# 第 3 站锚点：只读工具规范、Hooks、审计与授权闸

核对日期：2026-12-20｜仓库只读快照：`evidence/reference-project_anchor_snapshot.json`

| 机制 | file:line | 做什么 | 为什么这么写 | 取舍 |
|---|---|---|---|---|
| 工具规格表 | `JC:reference-project_mcp/tool_specs.py:1-274` | 定义工具名、描述、输入 schema 与注解；`TOOLS` 从第 7 行起，`TOOL_NAMES` 在 274 行 | 给 MCP 客户端/模型稳定发现面；覆盖总览、目录、文档、运行、体检、数据、巡检、日志、岗位、匹配解释、脱敏画像、统计功效等 | 全部 `readOnlyHint=true` 意味着安全依赖“实现真的只读”；新增写工具时必须改注解并加授权闸 |
| 写入确认闸 | `JC:ai/hooks.py:288-297` | `write_confirmation_gate` 在写入前要求确认 | 有副作用的操作不能仅凭模型请求直接执行 | 确认粒度与交互成本需权衡；自动化场景需要明确的预授权机制 |
| 域名闸 | `JC:ai/hooks.py:311-326` | `browser_domain_gate` 限制浏览器可访问域名 | 工具可能把内部数据带到外部站点，域名是粗粒度但有效的边界 | 白名单需维护；子域/重定向处理要注意 |
| 记忆 PII 闸 | `JC:ai/hooks.py:337-346` | `memory_pii_gate` 阻止敏感个人信息写入记忆 | 记忆会跨会话保留，泄露代价高于当轮日志 | 规则检测有误报/漏报，需与人工确认配合 |
| Hook 注册与执行 | `JC:ai/hooks.py:111-281,383-387` | `HookRegistry` 管理前后置钩子；`run` 在钩子异常时按 FAIL_CLOSED 拒绝 | 安全闸不能因自身错误变成放行 | fail-closed 可能造成可用性下降；只对高风险闸门采用，预算闸仍可 fail-open（见失败样本） |
| 工具审计脱敏 | `JC:ai/tool_audit.py:61-134` | `sanitize` 替换敏感键、URL 去 query、截断；`summarize_result` 只留状态/错误/引用数/数据键名；`record_call` 不向调用方抛异常 | 审计要可追踪，又不能把密钥与整段用户数据落盘 | `record_call` 吞掉自身异常避免阻断主流程，代价是审计失败可能静默，需要另行巡检 |
| 授权闸 | `JC:ai/audit.py:75-115` | `_guard_consent` 在授权表读不到时抛 `ConsentRequired("ai","unavailable")`；转发 chat 前先 guard | 用户关闭 AI 授权后，不能因数据库故障把文本送进模型 | 每次调用多一次查询；对测试 FakeDB 做了显式兼容 |
| 事件总线 | `JC:kernel/bus.py:27-118` | 进程内发布/订阅事件 | 工具、巡检、生命周期解耦 | 进程内总线不跨进程，多实例部署需外部队列 |
| 生命周期上下文 | `JC:kernel/lifecycle.py:20-84` | 管理组件启动/停止与共享上下文 | 统一资源生命周期，避免工具各自建连 | 生命周期顺序成为隐式依赖，需要文档与健康检查 |
| 注册与预设 | `JC:kernel/registry.py:1-94`、`JC:kernel/presets.py:1-108` | 注册组件与预设配置 | 新工具/能力可被目录发现 | 预设可能与实际参数漂移，需要巡检 |

## 取舍说明

- 工具全部只读是降低风险的设计：先让 Agent 在只读数据上证明可用，再开放写工具并配套确认闸、幂等键与审计。学习时手写 tool loop 必须包含写确认与缓存命中，否则只学了“调用”，没学“负责”。
- `tool_audit.record_call` 不抛异常是可用性取舍；对应补偿是把审计失败计数纳入巡检，而不是假设记录一定成功。