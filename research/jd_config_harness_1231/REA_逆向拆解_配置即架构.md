# REA 逆向拆解：京东技术《配置即架构：Agent Harness 的装配式哲学》（2026-12-31）

REA 六层：L1 表层（说了什么）→ L2 结构层（怎么组织）→ L3 机制层（为什么成立）→ L4 边界层（哪不成立 / 没说）→ L5 原理层（硬不变量）→ L6 迁移层（怎么用）。

原文：京东技术公众号，2026-12-31 18:00，桂学良（云科技），《配置即架构：Agent Harness 的装配式哲学》。一句话：**把 Agent 的底座、能力、边界从代码里抽到一份声明式配置上；改哪块，就变哪块。**

---

## 一、原文六层拆解

### L1 表层

- 提问：构建一个 Agent 绕不开五个问题（框架 / 环境 / 身份 / 套路 / 外部能力）→ 五个可替换部件（Harness / Sandbox / System Prompt / Skill / MCP 与工具）。
- 诊断：三组决策（底座、能力、边界）被硬编码进启动脚本、初始化代码、权限判断 → 每次变更「改代码、重测、重部署」→ 响应延迟、回归风险、知识壁垒。
- 命题：把三组决策外置为声明式配置；关注点分离 + 声明式表达。
- 方案：四层配置（runtime / sandbox / spec / governance）；切换三步（声明变更 → 配置校验 → 自动装配）；安全三条（credentialRef、覆写白名单、版本哈希与回滚）；实施四步（单底座跑通 → 配置外部化 → 补齐统一接口 → 多底座路由）；生态接入（SDK 为接入层，对内配置、对外统一接口）。
- 金句：「改哪块，就变哪块」「先让一份配置跑起来，再谈规模化」「对内以配置声明能力，对外以统一接口输出能力」「底座、能力、边界，都写进配置」。

### L2 结构层

全文是「问题 → 成本 → 命题 → 结构 → 机制 → 治理 → 路径 → 生态」的漏斗，每节只回答一个问题：

| 节 | 回答的问题 | 产出的概念 |
|---|---|---|
| 引言 | 一个 Agent 由哪几块拼起来 | 五问题 → 五部件；示例 `agent.yaml` |
| 1 | 为什么现在的写法不行 | 三组决策、三重成本 |
| 2 | 换成什么思路 | 关注点分离 + 声明式表达 |
| 3 | 配置长什么样 | 四层：runtime / sandbox / spec / governance |
| 4 | 换底座为什么只需改一行 | 校验 → 装配链路 |
| 5 | 放权后怎么不失控 | 三条安全机制 |
| 6 | 怎么从零走到多底座 | 四步路径 |
| 7 | 外部系统怎么接 | SDK 接入层 |
| 8 | 名词对齐 | 术语表 6 条 |
| 9 | 结论 | 可变 / 稳定分离 |

四层结构与五部件的交叉映射（【推】，原文未画成表）：

| 层 | harness | sandbox | prompt | skill | mcp/tools |
|---|---|---|---|---|---|
| runtime | ● 选哪个 | — | — | — | — |
| sandbox | — | ● 资源/网络/超时 | — | — | — |
| spec | — | — | ● | ● | ● |
| governance | — | 预算可覆盖? | — | — | 覆写白名单 |

### L3 机制层

- **为什么「改一行配置」就够**：把「决策」（易变）与「实现」（稳定）放进不同的仓——运行时对配置做「校验 → 装配 → 注册」，于是切换的代价从「一次代码发布」降为「一次声明变更」。
- **为什么要有四层而不是一层**：用「改哪块，就变哪块」做单一归属判据——每类变更只能落在一层里，避免改一个字段牵动别的层（原文：改模型不影响权限，调配额不触及能力装配）。
- **为什么凭证只写引用**：配置会外流（被读、被抄、被日志打印）；引用的语义是「密钥服务在运行时注入真值」，从而把泄露面缩到引用名。
- **为什么要有版本哈希**：配置驱动让「变」变便宜了，就必须给「变」配一个回滚把手——否则一次错配比一次错误代码发布更无声。
- **对外接口的机制**：「对内以配置声明能力，对外以统一接口输出能力」——SDK 把「装配细节」与「调用方」隔开。

### L4 边界层

文章是一篇**团队方法论**，不是规范，以下几处没有回答（落地会撞上）：

1. **配置的 schema 与校验语义没给**：`governance.budgets: 120k` 是 token 还是钱、`network: restricted` 是断网还是白名单、`8C 16G` 是规格还是编号——都没有定义；「配置校验」只说了合法性，没说失败是阻断还是告警。
2. **配置本身也是代码**：谁有权改配置、改配置走不走评审、配置的 RBAC / GitOps / 审计——文章没提。把权限从代码挪进配置，等于把「谁能部署」的问题挪成了「谁能改配置」。
3. **「改了配置能跑」≠「跑得好」**：文章只到「装配完成」，没有验证器 / 停止条件 / 评测回归（那是第 4、7 站的事）。
4. **跨 harness 的语义不等价**：DSH 的 skills / tools / MCP 与 Claude Code、Codex、Pi 的对应物不是一一映射；Codex 与 Claude Code 是产品型 coding agent（arXiv:2610.00917 里 Codex 只配 GPT、Claude Code 只配 Claude），DSH 与 Pi 是开源可配置框架——「补齐统一接口」四字背后是一整套适配层。
5. **sandbox 不能指望 harness 自带**：DSH 默认 `workspace-write`、读与网络并不受限（openasf.io 源码分析）；文章的 `network: restricted` 要靠外置 Sandbox 层（如京东云 AgentGrid 的 Session 级隔离）兜底。
6. **「多底座路由」需要能力抽象层**：文章把第 4 步留到前三步之后，但没有说路由的判据（按成本、按能力、按可用性？）。
7. **对外披露口径**：灵境 Agent 本体没有公开产品页或文档；公开可查的「灵境Agent」是京东云灵境 AIGC 的创作助手（同名不同物）；「JoyAgent SDK」名称无公开文档（公开的是 JoyAgent 平台 `app_id` OpenAPI 与开源 JoyAgent-JDGenie）。

### L5 原理层（文章隐含的硬不变量）

1. **易变 / 稳定分界**：决策放配置、实现留代码；不确定的东西不进实现层。
2. **单一归属**：每类变更只有一个层——「改哪块，就变哪块」。
3. **声明目标状态**：配置写「要什么」，运行时负责「怎么做」（校验、装配、注册）。
4. **凭证不入配置**：配置只写引用（credentialRef），真值运行时注入。
5. **变更可回滚**：每次配置有版本哈希，校验失败退回上一有效版本。
6. **覆写有界**：请求级覆写只在白名单内（允许临时换模型 / 加预算，拒绝私接协议 / 关禁用工具）。
7. **内部能力 / 外部接口分离**：对内用配置声明能力，对外用统一 SDK 输出能力。
8. **先单底座跑通**：没有跑通「一份配置」之前，不做多底座路由。

### L6 迁移层（→ 本站十站与用户态 harness）

| 迁到哪 | 可以拿走的 | 提醒 |
|---|---|---|
| 第 4 站（Loop 与 Harness） | 「Harness 装配面」的四层速查表 | 只覆盖 8 个工作面的第 2/3/7 面；缺验证器、停止条件、恢复、压缩、subagent |
| 第 3 站（工具接口） | `tools` 白名单 + `mcp` 启用开关的写法 | 文章没有协议握手 / 超时 / 审批语义 |
| 第 7 站（Eval / 证据） | 配置校验、版本哈希、audit-log 钩子 | 「配置对了 ≠ 结果好」，还要评测回归 |
| 第 8 站（框架 / 微调） | 「配置驱动」作为框架选型的一个维度 | 框架是否支持可配置的 harness 替换，看 DSH / Pi 这两类 |
| 第 9 站（Capstone） | 多底座路由的取舍 | 先单底座跑通，再谈规模化 |
| 用户态 harness（v0.5） | Runtime=内核+RULES、Spec=skills+tools、Governance=intent/backup/finish、Sandbox=权限与工作区 | 见调研报告 §5.4；「覆写白名单」尚未显式化 |

---

## 二、跨源硬不变量（对照 DSH 官方与 openasf 源码分析）

| # | 不变量 | 文章 | 外部对照 |
|---|---|---|---|
| 1 | 一切皆可配置装配 | 「可替换部件」 | DSH「Everything is a plugin」；「Compose with configuration … without changing source」 |
| 2 | 配置即接口 | 「改哪块就变哪块」 | DSH：bundle → profile → home → CLI `--patch` 四层补丁，按行 id 整块替换 |
| 3 | 凭证只写引用 | credentialRef | DSH：`ctx.credentials` 接缝；`.credentials.yaml` 只写不读回，页面拿脱敏描述符 |
| 4 | 环境隔离要单独兜底 | sandbox 层 | DSH 默认 `workspace-write`、网络不受限；AgentGrid 以 Session 级独立可写空间兜底 |
| 5 | 变更必须可追溯 | 版本哈希、audit-log 钩子 | DSH：append-only session log + 全量回放 |
| 6 | 先单底座，再多底座 | 实施路径第 1、4 步 | DSH 为开发者预览版，API 仍在演化（官网） |
| 7 | 对外只说接口 | SDK 接入层 | JoyAgent 平台：app_id + OpenAPI；JoyAgent-JDGenie 开源 |

---

## 三、反向清单（「看起来对，别信」）

- **「配置驱动 = 不用改代码」**：配置是另一种代码，同样要评审、测试、版本兼容；文章只给了「校验失败就回滚」，没给「谁能改」。
- **「有 sandbox 字段就有隔离」**：DSH 默认 `workspace-write`、读与网络不受限——隔离是 Sandbox 层的责任。
- **「四个 harness 能同一套配置互换」**：DSH / Pi 是框架，Claude Code / Codex 是产品（绑定自家模型）——接口语义不等价。
- **「DSH 的配置就是一份 yaml」**：真实实现是插件树 + 4 层补丁（无深合并），`--dump-config` 才能看到最终组装结果。
- **「灵境 Agent 是京东云某个公开产品」**：公开可查的「灵境Agent」是灵境 AIGC 的创作助手；本文的灵境 Agent 没有公开产品页。
- **「五个问题就是 Agent 全貌」**：缺「怎么验证完成」（停止条件 / 验证器）、「记忆 / 状态」与「多 agent 治理」。
- **「hook: audit-log 一行就有审计」**：真正能回放的是事件日志（DSH 是 append-only session log），钩子只是一个挂点。

---

## 四、最小样板（伪代码，非可运行）

### A. 四层配置的装载：校验、装配

```python
def load_agent_config(raw, schema, registry):
    cfg = schema.validate(raw)
    harness = registry.harness(cfg["runtime"]["harness"])
    profile = harness.compose(
        model=cfg["spec"]["model"],
        prompt=cfg["spec"]["prompt"],
        skills=cfg["spec"]["skills"],
        tools=cfg["spec"]["tools"],
        mcp=cfg["spec"]["mcp"],
        sandbox=cfg["sandbox"],
        budgets=cfg["governance"]["budgets"],
    )
    return profile
```

### B. 请求级覆写白名单

```python
ALLOWED_OVERRIDES = {"model", "budget"}

def apply_override(cfg, patch):
    unknown = set(patch) - ALLOWED_OVERRIDES
    if unknown:
        raise PermissionError(f"override not allowed: {sorted(unknown)}")
    merged = dict(cfg)
    for key, value in patch.items():
        merged[key] = value
    return merged
```

### C. 版本哈希与回滚

```python
import hashlib, json

def config_hash(cfg):
    body = json.dumps(cfg, ensure_ascii=False, sort_keys=True).encode("utf-8")
    return hashlib.sha256(body).hexdigest()

def swap_config(current, candidate, validate):
    if not validate(candidate):
        return current
    return candidate
```
