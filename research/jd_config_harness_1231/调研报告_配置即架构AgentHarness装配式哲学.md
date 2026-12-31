# 2026-12-31 京东技术《配置即架构：Agent Harness 的装配式哲学》全文深读与回源

> 调研日期 2026-12-31。原文 2026-12-31 18:00 发布；回源页面访问日期均为 2026-12-31。作者：池鱼cy。

## 0. 一页结论（10 条）

1. **原文是京东技术公众号 2026-12-31 18:00 的团队方法论文章**（原创，署名「云科技 桂学良」，北京）：讲「灵境 Agent」的第一个设计选择——把 Agent 的形态**配置化**，同一套内核装上不同部件，得到不同形态的 Agent。【验】
2. **五个问题 → 五个可替换部件**：跑在什么框架上 → Harness（支持 DSH、CC、Pi、Codex 等）；在什么环境里执行 → Sandbox（CPU / 内存 / 网络 / 超时）；以什么身份说话 → System Prompt；会哪些成套的做法 → Skill；能调用哪些外部能力 → MCP 与工具（含哪些被允许实际调用）。【验】
3. **配置分四块**：runtime（`runtime.harness`）、sandbox（基础资源声明）、spec（模型 / 提示词 / 工具白名单 / 技能 / MCP）、governance（预算上限 / 钩子 / 请求级覆写边界）。判据一句话：**「改哪块，就变哪块」**。【验】
4. **核心命题两层**：关注点分离（决策性内容易变、实现性内容稳定）+ 声明式表达（描述目标状态而非步骤）；切换 Harness 的链路是「声明变更 → 配置校验 → 自动装配」。【验】
5. **安全三条 + 实施四步**：credentialRef 只写引用、请求级覆写白名单、版本哈希与回滚；单底座跑通 → 配置外部化 → 补齐统一接口 → 多底座路由，原则「先让一份配置跑起来，再谈规模化」。【验】
6. **文中点名的四个 harness 底座都真实存在**：DSH（`deepseek-ai/deepseek-harness`，303,211 stars，MIT，2026-08-13 创建，口号「Everything is a plugin」）；Pi（pi.dev，终端里的 minimal coding agent）；Claude Code；Codex。arXiv:2610.00917 把 DSH、PI、Codex、Claude Code 与 OpenHands、openJiuwen 并列为被测 harness。【验】
7. **配置示例逐字段核过**：`deepseek-v4` 存在（JoyAgent Hub 明列 DeepSeek-V4-pro / V4-Flash）；`context7` 是真实 MCP（upstash/context7，67,196 stars）；示例注释里的「Anthropc」是 Anthropic 的拼写错。【验】
8. **「灵境 Agent」本体查无公开产品页/文档**：公开可查的「灵境Agent」是京东云灵境 AIGC（无限画布）里的创作助手，同名不同物；「JoyAgent SDK」这个 SDK 名也没有公开文档（公开的是 JoyAgent 智能体平台 app_id OpenAPI 与开源 JoyAgent-JDGenie）。→ 本文应按「团队方法论」读，产品细节是自述。【缺】
9. **京东近期公开动作与文章互相印证**：AgentGrid（2026-12-28 上线，百毫秒级启动、万级沙箱并发、Session 级独立可写空间）、JoyAgent 智能体平台（2025-05-16 上线，聚合大模型 / MCP / 知识库 / 插件 / 工作流）、JoyAgent-JDGenie（开源，GAIA Validation 75.15% / Test 65.12%，11,976 stars）、OxyGent（ACL 2026，2,081 stars）。【验】
10. **与 DSH 对照最该记的一点**：DSH 的「配置」是**插件树 + 补丁层叠**（bundle → profile → home → CLI `--patch`，按行 id 整块替换、无深合并）；本文给的是更扁平的**四层声明结构**。两者同构不同实现。另外 DSH 默认 sandbox 是 `workspace-write`、**读与网络并不受限** → 文章里的 `network: restricted` 得靠 Sandbox 层单独兜底，不能指望 harness 自带。【验】【推】

---

## 1. 阅读口径

- **【验】**：回源到一手页面 / 官方文档 / 仓库 API；**【文】**：原文说法（含自报）；**【推】**：本包归纳；**【缺】**：原文未给、也未回源到。
- **采集**：直抓微信公众号正文全文（约 4.4k 字 / 1,890 tokens）；回源约 15 次检索 / 抓取 + GitHub API 4 次（`deepseek-harness`、`context7`、`OxyGent`、`jd-opensource` 组织仓库列表）。
- **原文结构**：引言 + 九节（问题本质 / 核心命题 / 三层结构 / 快速切换 / 安全地改变 / 实施路径 / 生态接入 / 关键术语 / 结语）。
- **边界**：本包只做调研与核验，**未改讲义、题库、提示词与业务代码**。

---

## 2. 全文拆解

### 2.1 引言：五个问题 → 一份配置

原文开篇列出构建一个 Agent 绕不开的五个问题，并逐项对应五个「可替换部件」（同一套内核，换部件就换形态）：

| # | 五个问题 | 可替换部件 | 原文给的字段/选项 |
|---|---|---|---|
| 1 | 跑在什么框架上 | Harness（运行底座） | 支持 DSH、CC、Pi、Codex 等 |
| 2 | 在什么环境里执行 | Sandbox（执行沙箱） | CPU、内存、网络是否放开、单次超时 |
| 3 | 以什么身份说话 | System Prompt | 角色设定、语气、输出规范 |
| 4 | 会哪些成套的做法 | Skill | 按场景挂载，也可随时卸下 |
| 5 | 能调用哪些外部能力 | MCP 与工具 | 连接哪些工具服务，其中哪些被允许实际调用 |

【验】配图副标题：「一份配置文件起一个 Agent Harness 沙箱，一个 SDK 稳定对接所有系统」；图里沙箱上写 `agent.yaml`（沙箱配置 8C 16G / DeepseekHarness / skill / MCP），右边是 `JoyAgent SDK` 对三方系统（App / Web / 数据）「统一接口不用变」「原样接入」。

**最小配置示例（原文）**：

```yaml
runtime:
  harness: DSH
sandbox:
  cpu: 2
  memory: 4Gi
  network: restricted
spec:
  model: deepseek-v4
  prompt: ./prompts/reviewer.md
  skills: [code-review]
  tools: [read, write, bash]
  mcp: [context7]
governance:
  budgets: 120k
  hooks: [audit-log]
```

【验】原文一句总结：「`runtime` 决定底座与沙箱，`spec` 决定模型、系统提示词、技能与工具，`governance` 决定预算与钩子——可以灵活装配」。

### 2.2 第 1–2 节：问题本质与核心命题

- **三组决策**：① 采用何种底座运行；② 装配哪些能力；③ 遵守哪些边界。【验】
- **硬编码的后果**：三组决策被写进启动脚本、初始化代码与权限判断 → 任何变更（换模型、加工具、接新协议、调权限）都要「改代码、重测、重部署」。【验】
- **三重成本**：响应延迟（变更从提出到生效跨完整工程流程）、回归风险（碰运行时代码引入副作用）、知识壁垒（只有熟悉代码结构的人敢改）。原文结论：问题的本质不是「代码难写」，而是**变更被不必要地耦合到了代码工程**。【验】
- **核心命题**：把「底座选择、能力装配、边界治理」从代码中抽离为**声明式配置**，让系统变更从代码工程问题变成配置声明问题。【验】
  - 第一层 **关注点分离**：「使用什么 / 装配什么 / 守住什么」是决策性、易变的内容；「如何执行」是实现性、相对稳定的内容——外置后可独立演进。
  - 第二层 **声明式表达**：配置描述目标状态而非步骤；运行时负责装配、校验与注册。
  - 推论：「改配置」不是权宜之计，而是范式上的必然。

### 2.3 第 3 节：配置的四层结构

| 层 | 核心字段 | 回答什么 | 原文的关键句 |
|---|---|---|---|
| 运行时层 Runtime | `runtime.harness` | 用哪个 Harness | 底座被抽象为可替换的插件，而非固化在代码中的前提 |
| 基础资源声明 Sandbox | CPU / 内存 / 网络 / 超时 | 执行环境的资源约束 | 与业务能力分别管理，可随配置一起被校验与追溯 |
| 装配层 Specification | 模型、提示词、工具白名单、技能挂载、MCP 启用 | 装配什么能力 | 配置中最具动态性的部分 |
| 治理层 Governance | 预算上限、钩子（hook）、请求级覆写边界 | 守住什么边界 | 让「快速变更」不至于变成「无约束变更」 |

【验】原文的判据：「改哪块，就变哪块」——改模型不应影响权限设置，调资源配额不应触及能力装配。四者关系：运行时层定底座，基础资源声明定执行环境，装配层定能力集合，治理层定行为边界。

### 2.4 第 4–5 节：切换链路与安全三条

**快速切换（第 4 节）**：① 声明变更（改底座 / 模型 / 协议开关字段）→ ② 配置校验（合法性检查，字段取值与约束）→ ③ 自动装配（运行时按新声明重新装配、初始化、注册）。原文：「使用者所感知的只是『修改了一行配置』；系统内部完成的是装配流程的重新执行」；并给出一句判断：「解耦既是设计目标，也是评估配置结构是否合理的判据」。【验】

**安全地改变（第 5 节）**：

1. **凭证只写引用**：配置里只放 `credentialRef`，不放明文；真值由密钥服务在运行时注入——配置被完整读走也泄露不了凭证。【验】
2. **覆写只在白名单内**：请求级覆写只能做被允许的事（临时换模型、临时加预算）；关闭已禁用的工具、私自接入新协议一律拒绝。【验】
3. **版本哈希与回滚**：每份配置带版本哈希标定确定状态；校验失败退回上一个有效版本。【验】

【验】原文总结：「变更足够快，但跑不出治理层画的圈」。

### 2.5 第 6–9 节：实施路径、生态接入、术语、结语

- **实施路径四步**：① 单底座跑通（固定一个 Harness，跑通「装配 → 对话」闭环）→ ② 配置外部化（从代码里抽成独立文件）→ ③ 补齐统一接口（不同底座与能力按同一套方式声明、装配）→ ④ 多底座路由（底座选择成为运行时决策）。原则：**先让一份配置跑起来，再谈规模化**；跳过前三步直奔多底座路由，配置结构会在没验证前被过度设计。【验】
- **生态接入**：以 SDK 作为接入层，第三方系统（Web 应用、移动应用、业务数据系统、云端 API）无需了解内部装配细节，只需通过 SDK 调用；一句口号：「对内以配置声明能力，对外以统一接口输出能力」。【验】
- **术语表 6 条**：Agent Harness（承载 Agent 运行的底座，负责模型调用、工具执行与生命周期管理）、配置驱动、MCP（工具连接协议）、credentialRef（凭证引用标识，不含明文）、覆写白名单、版本哈希。【验】
- **结语**：「底座、能力、边界，都写进配置」；成立的前提不是工具足够智能，而是架构上把「可变的部分」与「稳定的部分」正确分离。【验】

### 2.6 配置示例逐字段核验

| 字段 | 示例值 | 核验 | 依据 |
|---|---|---|---|
| `runtime.harness` | DSH | 【验】存在 | deepseek-ai/deepseek-harness：303,211 stars / MIT / 2026-08-13 创建 / 官网「Everything is a plugin」 |
| 备注「支持 DSH、CC、Pi、Codex」 | — | 【验】四者皆存在 | DSH：官网；Pi：pi.dev；Codex / Claude Code：arXiv:2610.00917 把二者列为被测 harness（Codex 只配 GPT、Claude Code 只配 Claude） |
| `sandbox.cpu/memory/network` | 2 / 4Gi / restricted | 【文】设计示例 | 原文；DSH 自己的默认 sandbox 是 workspace-write、网络不受限（openasf.io 源码分析） |
| `spec.model` | deepseek-v4 | 【验】存在 | JoyAgent Hub（joyagent.jd.com）列 DeepSeek-V4-pro / DeepSeek-V4-Flash；MITR：V4-Pro-0813 支持 1M 上下文、384K 输出 |
| `spec.prompt` | ./prompts/reviewer.md | 【文】示意 | 原文 |
| `spec.skills` | [code-review] | 【文】示意 | 原文 |
| `spec.tools` | [read, write, bash] | 【文】示意 | 原文（DSH 工具集里有 shell / 文件编辑等，见官方 Standard mode 描述） |
| `spec.mcp` | [context7] | 【验】存在 | upstash/context7：67,196 stars / MIT / 「Context7 Platform -- Up-to-date docs for AI agents」 |
| `governance.budgets` | 120k | 【文】示意 | 原文（未说清 120k 是 token 还是金额/次数） |
| `governance.hooks` | [audit-log] | 【文】示意 | 原文 |
| 注释「支持Anthropc、OpenAI」 | — | 纠错 | 应为 Anthropic（拼写漏 i） |
| 配图「沙箱配置 8C 16G」 | — | 【缺】口径 | 原文图片示意，未说是 8 核 16G 还是实例规格编号 |

---

## 3. 回源核验总表（33 行）

| # | 原文说法 / 待核点 | 出处 | 结论 | 依据与备注 |
|---|---|---|---|---|
| 1 | 标题、账号、时间、署名：京东技术，2026-12-31 18:00，北京，桂学良（云科技） | 正文头部 | 【验】 | 微信公众号正文全文直抓 |
| 2 | 五个问题 → 五个可替换部件 | 引言 | 【验】 | 原文列表 + 配置块 |
| 3 | Harness 支持 DSH | 引言 | 【验】 | 官网 deepseek.com/harness/en/；GitHub 303,211 stars，MIT，2026-08-13 创建 |
| 4 | Harness 支持 CC（Claude Code） | 引言 | 【验】 | arXiv:2610.00917 将 Claude Code 列为被测 harness（只配 Claude） |
| 5 | Harness 支持 Pi | 引言 | 【验】 | pi.dev：「Pi: the agent harness that's yours」；作者 Mario Zechner；四个核心包（woshipm） |
| 6 | Harness 支持 Codex | 引言 | 【验】 | arXiv:2610.00917：「Codex is evaluated only with GPT」 |
| 7 | Sandbox 管 CPU / 内存 / 网络 / 超时 | 引言 | 【文】 | 设计主张，原文未给约束上限的具体数字 |
| 8 | 配置块四段（runtime / sandbox / spec / governance） | 引言 | 【验】 | 原文配置块，字段可读 |
| 9 | `model: deepseek-v4` | 配置块 | 【验】 | JoyAgent Hub 列 DeepSeek-V4-pro / V4-Flash |
| 10 | `mcp: [context7]` | 配置块 | 【验】 | upstash/context7，67,196 stars，MIT，2025-03-26 创建 |
| 11 | 注释「Anthropc」 | 配置块 | 纠错 | CORR-01：应为 Anthropic |
| 12 | 三组决策被硬编码 → 响应延迟 / 回归风险 / 知识壁垒 | 第 1 节 | 【验】 | 原文 |
| 13 | 核心命题两层（关注点分离 + 声明式表达） | 第 2 节 | 【验】 | 原文 |
| 14 | 配置四层结构（runtime / sandbox / spec / governance） | 第 3 节 | 【验】 | 原文 |
| 15 | 「改哪块，就变哪块」 | 第 3.5 节 | 【验】 | 原文 |
| 16 | 切换三步：声明变更 → 配置校验 → 自动装配 | 第 4 节 | 【验】 | 原文 |
| 17 | 凭证只写 credentialRef，真值运行时注入 | 第 5 节 | 【验·有现实对应】 | DSH 有 `ctx.credentials` 凭据引用接缝，`.credentials.yaml` 只写不读回（openasf.io 源码分析） |
| 18 | 覆写白名单（请求级覆写边界） | 第 5 节 | 【缺】 | 无公开实现或文档佐证（EV-LJ-38） |
| 19 | 版本哈希与回滚（校验失败退回上一有效版本） | 第 5 节 | 【缺】 | 无公开实现佐证（EV-LJ-37）；DSH 侧有 `--dump-config` 与补丁层叠，但不是「版本哈希回滚」 |
| 20 | 实施路径四步 + 「先让一份配置跑起来」 | 第 6 节 | 【验】 | 原文 |
| 21 | SDK 接入层、「对内配置 / 对外统一接口」、「JoyAgent SDK」 | 第 7 节 + 配图 | 【部分】 | JoyAgent 平台 app_id + OpenAPI 存在；「JoyAgent SDK」名称无公开文档（CORR-03） |
| 22 | 术语表 6 条（Harness / 配置驱动 / MCP / credentialRef / 覆写白名单 / 版本哈希） | 第 8 节 | 【验】 | 原文表格 |
| 23 | 配图「agent.yaml / 沙箱配置 8C 16G / DeepseekHarness / skill / MCP」 | 引言配图 | 【缺】 | 图片示意，无外部规格页（EV-LJ-40） |
| 24 | DSH 官方口号「Everything is a plugin」「Agent = Model + Harness」 | 隐含对照 | 【验】 | deepseek.com/harness/en/ |
| 25 | 「可在配置里选/换/扩任何能力，不改源码」 | 隐含对照 | 【验】 | 官网「Compose with configuration」段 |
| 26 | DSH 配置实现：bundle → profile → home → CLI `--patch` 补丁层叠 | 隐含对照 | 【验】 | openasf.io 源码分析（2026-12-29） |
| 27 | DSH 默认 sandbox 是 workspace-write、读/网络/进程不受限 | 隐含对照 | 【验】 | openasf.io 默认姿态一节 |
| 28 | 京东云 AgentGrid 上线（2026-12-28）：百毫秒级启动、万级沙箱并发、Session 级隔离 | 背景 | 【验】 | 北京经开区·亦城时报 2026-12-28 |
| 29 | JoyAgent 智能体平台 2025-05-16 上线，聚合大模型/MCP/知识库/插件/工作流 | 背景 | 【验】 | docs.jdcloud.com 产品简介（页面更新 2026-08-31） |
| 30 | JoyAgent-JDGenie 开源，GAIA 75.15% / 65.12% | 背景 | 【验】 | GitHub 11,976 stars（2025-07-16 创建）；arXiv:2510.00510 |
| 31 | 灵境 AIGC 的「灵境Agent」是创作伙伴（无限画布：剧本、分镜、图、视频） | 背景 | 【验】 | docs.jdcloud.com 灵境-无限画布（2026-08-07）——同名不同物（CORR-02） |
| 32 | OxyGent：京东开源多智能体框架，ACL 2026 | 背景 | 【验】 | jd-opensource/OxyGent，2,081 stars，arXiv:2604.25602 |
| 33 | JoyAgent Hub 用统一 key 调 DeepSeek-V4-pro / V4-Flash，兼容 OpenAI / Anthropic 协议 | 背景 | 【验】 | joyagent.jd.com/pl/ |

---

## 4. 与外部同题对照：配置即架构 vs DeepSeek Harness「一切皆插件」

### 4.1 DSH 的公开形态（逐条对得上文章的哪一句）

| DSH 公开事实 | 与文章的对应 | 出处 |
|---|---|---|
| 「Agent = Model + Harness」；harness 让 Agent 理解环境、用工具、持续干活 | 文章术语表「Agent Harness 承载 Agent 运行的底座，负责模型调用、工具执行与生命周期管理」 | 官网 |
| 「Everything is a plugin」：模型、工具、技能、会话、沙箱、存储、循环、调度、UI 全是插件 | 文章五部件里的 Harness / Sandbox / Skill / MCP 与工具正好是 DSH 的插件类别 | 官网 |
| 「Compose with configuration」：在配置里选择、替换、扩展任何能力，无需改源码 | 文章核心命题「从代码抽离为声明式配置」 | 官网 |
| Cordis 内核管插件挂载/卸载/依赖 | 文章未提内核；只说「运行时负责装配、校验与注册」 | 官网 |
| 配置 = 插件树 + 补丁层叠（bundle → profile → home → CLI `--patch`，按行 id 整块替换、不做深合并）；`dsh --profile web --dump-config` 可打印组装结果 | 文章的「声明 → 校验 → 装配」三步，但文章是「一份文件四层」，DSH 是「多层补丁叠加」 | openasf.io |
| `ctx.credentials` 凭据引用接缝；`.credentials.yaml` 只写不读回，页面只见脱敏描述符 | 文章「凭证只写 credentialRef」（几乎逐字对应） | openasf.io |
| 新会话默认 `workspace-write`：写限制在工作区+临时目录；**读、网络访问、进程可见性不受限**；遥测默认关闭 | 文章把「网络是否放开」当 sandbox 的配置项——DSH 自己不管网络，得外置 Sandbox 兜底 | openasf.io |
| 四种运行模式：Standard / Code / Minimal / Creator；Minimal 只留 shell 与文件编辑 | 文章没提「同一底座内也有模式切换」——模式是 harness 层的第二级可配项 | 官网 |
| append-only session log + Trajectory 视图（system prompt、推理、工具调用与结果、子 agent 调度都可回放） | 文章只给了 `hooks: [audit-log]` 这一个示意字段 | 官网 |
| 仓库 230+ workspace 成员、开发者预览版「core plugins and APIs will continue to evolve」 | 提示「多底座路由」的适配面会很宽，接口还在动 | 36氪、官网 |

### 4.2 同构点与差异点（三条）

1. **同构**：都在「把易变决策从代码里挪到配置」这条线上；DSH 甚至把「没有特权内核可以打补丁」写进架构文档。【验】
2. **差异**：文章是**声明式四层**（单文件、四块，读起来像 k8s 风格），DSH 是**插件树 + 补丁层叠**（更接近「组装」而非「声明」）；文章讲的是平台（灵境 Agent）对外的抽象，DSH 是一个具体的开源 harness 产品。【验】【推】
3. **文章没讲、但落地会撞上的三件事**：
   - **配置本身也是代码**：谁有权限改配置、配置变更走不走评审、配置 schema 的版本兼容怎么定——文章把「改配置」当零风险替代「改代码」，但配置错误一样会回归。【推】
   - **跨 harness 的语义不等价**：DSH 的 skills / tools / MCP 与 Claude Code、Codex、Pi 的对应物不是一一映射（例如 Codex、Claude Code 是产品型 coding agent，评测里只能配自家模型）；文章「补齐统一接口」这四个字背后是整套适配层。【验】【推】
   - **「配置校验」只说了合法性，没说语义**：预算 120k 是 token 还是钱？`network: restricted` 是白名单还是断网？文章没有给 schema，也没说失败是阻断还是告警。【推】

### 4.3 京东侧的公开底座（与文章同期的官方动作）

- **AgentGrid**（2026-12-28 上线）：面向 Agent 的云端基础设施平台——启动时延低至百毫秒级、支持万级沙箱并发、基于 Session 级独立可写空间与沙箱隔离、智能体身份权限最小化配置、全生命周期可观测。【验】
- **JoyAgent 智能体平台**（2025-05-16 上线）：企业级智能体搭建与发布平台（大模型、MCP、知识库、插件、工作流；每个智能体唯一 `app_id`，OpenAPI 接入）。【验】
- **JoyAgent-JDGenie**（开源）：端到端多智能体产品，GAIA Validation 75.15% / Test 65.12%；11,976 stars。【验】
- **OxyGent**（开源，ACL 2026）：多智能体框架，2,081 stars。【验】
- **灵境 AIGC**（内容创作平台，无限画布里的「灵境Agent」是创作助手）——**不是**本文说的「灵境 Agent」，见 CORR-02。【验】

---

## 5. 对账本站：十站 / 五层骨架 / 概念词典 / 用户态 harness

### 5.1 五层骨架定位

本站五层骨架：Prompt（第 1 站）→ Context（第 2、5 站）→ Harness（第 3、4、7 站）→ Loop（第 4、9 站）→ Graph（第 6、7、9 站）。本文讲的是 **Harness 层的「装配面」**：在什么环境里干（Sandbox / harness）、拿什么工具干（tools / MCP）、被什么边界管住（governance）——与第 4 站 §3「Harness：在什么环境里干，干完怎么验」同一层，但没有触及「怎么验」（验证器 / 失败出口 / 停止条件）。【推】

### 5.2 与第 4 站「8 个工作面」的对应

| 第 4 站工作面 | 本文对应物 | 缺口 |
|---|---|---|
| 1 对话与流式 | 无 | 配置层不管流式与取消 |
| 2 工具契约与执行管线 | `spec.tools` 白名单、`spec.mcp` | 只有「允许哪些」，没有参数 schema、审批、超时 |
| 3 Loop、预算与取消 | `governance.budgets` | 只有预算上限，没有轮数上限 / 取消语义 |
| 4 会话事件源与坏轮恢复 | `governance.hooks: [audit-log]` | 只提了钩子，没有事件源 / 恢复 |
| 5 压缩 | 无 | — |
| 6 对外协议 | 第 7 节 SDK 接入层 | 「统一接口」未说协议形态（HTTP / RPC / SDK） |
| 7 MCP 接入 | `spec.mcp` | 与「能调用哪些外部能力」同义 |
| 8 subagent | 无 | — |

【推】结论：文章是一份「装配层」的架构说明，**8 个工作面的第 2/3/7 面能对上，第 1/4/5/8 面没覆盖**。拿它当第 4 站的补充读物可以，当 Harness 全貌会漏掉一半。

### 5.3 对第 3 站（工具接口）与第 7 站（Eval / 证据）

- 第 3 站：文章把「工具白名单」和「MCP 启用状态」放进 spec——对应第 3 站的工具契约与 MCP 两节；但文章的 MCP 只是「开/关」，第 3 站讲的是协议握手、能力协商与超时。【推】
- 第 7 站：文章的「配置校验」「版本哈希」「审计钩子」是评测/证据的入口：配置每一次变更留档，才能追到「哪次改动让指标掉了」。【推】

### 5.4 对账「用户态 harness」（豆包工作内核 v0.5，本机自建 harness 仓库）

用户态 harness 的现成结构逐条能对上文章四层：

| 文章层 | 用户态 harness 的对应物 |
|---|---|
| Runtime（harness 底座） | 内核目录 `harness.py` + `RULES.md`（10 条常驻规则） |
| Sandbox | 工作区限制 / 只读保护区 / 权限模式（完全访问等） |
| Spec | `skills/`（INDEX + SKILL.md）、`tools/`、经验库 `experience/` |
| Governance | 意图单 `intent`、回退点 `backup create`、收尾门禁 `finish`（verify + checkpoint --done）、`exp` 经验条 |

【推】文章三条安全机制在用户态 harness 里的现状：credentialRef 等价于「只记录路径/引用，不写密钥真值」；覆写白名单目前没有显式机制（请求级临时改规则靠 intent `--amend --note` 留痕）；版本哈希与回滚靠 git 回退点（`backup-YYYYMMDD-…`）实现，不是配置哈希。

---

## 6. 可落地改造清单（建议，本包未改讲义与代码）

1. **给用户态 harness 做「四层分账」**：常驻规则（RULES.md）/ 能力（skills、tools）/ 治理（intent、backup、finish）/ 环境（权限、工作区）各归其位；以后改哪层只动那层的文件。
2. **配置示例一律只写引用**：文档、模板、讲义里的凭据位只写 `credentialRef` / 环境变量名，不写真值——和文章第 5 节一致。
3. **把「版本哈希 + 回滚」说清楚**：我们已有 `backup-…` tag，可在经验里补一句「restore 前先校验 backup 存在」。
4. **给请求级覆写开白名单**：明确允许「临时换模型 / 临时加预算」，禁止「私接新协议 / 关闭已禁用工具」。
5. **第 4 站可补一条脚注**：DSH 默认 sandbox 是 workspace-write、网络不受限（openasf.io）→ 「有 sandbox 字段」≠「沙箱有隔离」，隔离要由 Sandbox 层（如 AgentGrid 这类）提供。
6. **多底座路由先不做**：按文章原则「先让一份配置跑起来，再谈规模化」，本站的十站 + 用户态 harness 已经在单底座跑通阶段。

---

## 7. 待核与未解

- 「灵境 Agent」本体的产品页、版本号、配置 schema、校验器实现（JSON Schema？编译期校验？）均未公开。【缺】
- 「JoyAgent SDK」是否存在公开文档 / 下载入口。【缺】
- 文章的「版本哈希」「覆写白名单」「credentialRef」在灵境 Agent 里是否已落地，还是设计草案。【缺】
- `governance.budgets: 120k` 的单位、`sandbox 8C 16G` 的口径。【缺】
- 本文是否在 InfoQ / 51CTO / 掘金等平台有转载或更全版（检索未命中）。【缺】

---

## 8. 参考来源

- 原文：https://mp.weixin.qq.com/s/psTSQfPfqEUpb9iFJ2YzEg
- DeepSeek Harness 官网（英文）：https://www.deepseek.com/harness/en/
- DeepSeek Harness 官网（中文）：https://www.deepseek.com/harness/
- deepseek-ai/deepseek-harness：https://github.com/deepseek-ai/deepseek-harness （GitHub API 数据：https://api.github.com/repos/deepseek-ai/deepseek-harness）
- 麻省理工科技评论：https://www.mittrchina.com/news/detail/16781
- 36氪：https://36kr.com/p/3937964598590855
- openasf.io《DeepSeek Harness 源码分析》：https://openasf.io/
- 腾讯云开发者社区：https://cloud.tencent.com/developer/article/2735296
- Pi：https://pi.dev/ ；阿里云开发者社区：https://developer.aliyun.com/article/1794569 ；人人都是产品经理：https://www.woshipm.com/ai/6435963.html
- arXiv:2610.00917：https://arxiv.org/abs/2610.00917
- Context7：https://github.com/upstash/context7
- JoyAgent Hub：https://joyagent.jd.com/pl/
- 京东云 JoyAgent 智能体平台：https://docs.jdcloud.com/cn/agents/product-introduce ；API 概述：https://docs.jdcloud.com/cn/agents/api-overview
- joyagent-jdgenie：https://github.com/jd-opensource/joyagent-jdgenie/ ；arXiv:2510.00510：https://arxiv.org/abs/2510.00510
- AgentGrid：https://kfqgw.beijing.gov.cn/cxyzkfq/cxcg/202612/t20261228_5023591.html
- 灵境 AIGC 无限画布（灵境Agent）：https://docs.jdcloud.com/cn/lingjing/Infinite%20Canvas
- OxyGent：https://github.com/jd-opensource/OxyGent
