# 第 3 站诊断题

共 5 题。第 4 题是“先预测再运行”题。

## S3-Q1（单选）

模型返回了 `save_job(job_id="J101", idempotency_key="save-J101-001")` 的调用请求。关于“执行”，正确的说法是：

A. 模型已经执行了保存，外部系统只是记录结果
B. 模型只产出工具名与参数请求；校验、授权、执行、重试与审计在外部 Harness
C. 只要工具注解写了 `readOnlyHint=true`，就不需要执行任何校验
D. Function Calling 会自动保证参数一定合法

## S3-Q2（单选）

MCP 在这个体系里的位置最准确的是：

A. 一种向量数据库
B. 一种微调算法，用于让模型记住工具
C. 客户端与工具/资源之间的标准化协议层（JSON-RPC 2.0 等），不是模型或向量库
D. 只用于浏览器渲染的 UI 框架

## S3-Q3（单选）

工具调用超时后，最合理的处理是：

A. 原样无限重试，直到成功为止
B. 所有错误一律重试三次
C. 先按错误类型分类；瞬时故障限次退避重试，写操作带幂等键防重复副作用，权限/参数错误不重试
D. 立刻忽略错误并让模型编一个结果继续

## S3-Q4（先预测再运行）

不运行代码，先预测 `stations/03_tools_interfaces/repro/mini_tool_loop.py` 的 `counters`：

- `validation_errors`、`permission_denied`、`unknown_tool`、`timeout_retries`、`duplicate_cache_hits` 各是多少？
- `save_effects`、`search_calls`、`audit_rows` 与 `terminated_by` 是什么？

先写下预测，再运行：

```powershell
python -X utf8 stations/03_tools_interfaces/repro/mini_tool_loop.py
python -X utf8 stations/03_tools_interfaces/repro/mini_tool_loop.py --selftest
```

与 `repro/expected.txt` 对照，并解释：为什么超时重试了 1 次但 `search_calls` 是 2？为什么重复保存命中缓存但 `save_effects` 仍然是 1？

---

## S3-Q5（单选）

团队准备安装社区分享的 Agent Skill 与 MCP 服务器。下列哪种做法符合“技能与协议都不是信任边界”的原则？

A. Skill 文件以 Markdown 为主，不会执行代码，直接放进 `.claude/skills/` 即可
B. 只要工具 schema 里写了 `readOnlyHint: true` 且项目目录开启了 trust，就可以免审批执行
C. 安装前用静态/语义扫描检查 Skill 包（如 SkillSpector 类工具）并人工审阅脚本与外部请求；服务端自行校验输入、鉴权与最小权限 scope，不信任客户端注解，也不把 token 原样透传给下游
D. 为了省事，把所有 MCP 工具放进同一个长期 OAuth token 下共享全部 scope

---

## 答案与解析

- **S3-Q1：B**。模型只发请求；校验、授权、执行、重试、审计在外部 Harness。对应误区 M07；来源 S19、`REF:ai/tool_audit.py:61-134`。
- **S3-Q2：C**。MCP 是标准化协议层；来源 S20（规范 `2026-07-28`）。
- **S3-Q3：C**。错误要分类；超时/瞬断可限次退避重试，写操作配幂等键；参数/权限错不重试。对应误区 M08；来源 S19、S16。
- **S3-Q4 参考预测**：`validation_errors=1`、`permission_denied=1`、`unknown_tool=1`、`timeout_retries=1`、`duplicate_cache_hits=1`；`save_effects=1`、`search_calls=2`（第一次 search 模拟超时，重试第二次成功）、`audit_rows=7`、`terminated_by="final"`。解析：初始失败的参数校验不进入工具；未确认的写调用被拒不算副作用；成功保存与重复保存共享幂等键，第二次直接回缓存，所以 `save_effects` 仍为 1。来源：`stations/03_tools_interfaces/repro/mini_tool_loop.py`、`REF:ai/hooks.py:288-297`。
- **S3-Q5：C**。MCP 安全规范要求校验所有输入、访问控制与限流、拒绝非本服务签发的 token（禁止 token passthrough）、状态句柄每次校验调用方权限、本地 MCP 预配置同意与最小权限 scope（S120）。Skill 包本身可携带脚本与外部请求（SkillSpector 列出 17 类 71 种风险模式，S121）；Pi 等极简运行时 README 也明示无内置权限沙箱（S123）。对应误区 M21；来源 S120、S121、S123。

---

作者：池鱼cy · 让AI更会用AI
