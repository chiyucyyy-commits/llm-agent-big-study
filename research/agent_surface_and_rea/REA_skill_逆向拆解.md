# REA Skill 逆向拆解：把“反编译一切”做成可路由、可举证的工具面

> 拆法沿用参考项目 12-18 报告定义的六层：L1 表层 / L2 结构层 / L3 机制层 / L4 边界层 / L5 原理层 / L6 迁移层。
> 对象：`morluto/rea`（`rea-agents@6.4.0`），本地 Skill 副本 `reverse-engineer-anything` v41，上游已到 v64。
> 证据标签：`【验】`本地读取或命令实测；`【文】`官方页面/仓库 README；`【推】`推断；`【缺】`未核实。
> 实测时间：2026-12-21。

## L1 表层：它宣称自己是什么

| 项 | 事实 | 证据 |
|---|---|---|
| 名称与定位 | REA（Reverse Engineer Anything）：一个本地运行的逆向工程 MCP / CLI，给 Coding Agent 提供二进制、包体、JavaScript/Electron、.NET、固件、浏览器、抓包等目标的分析工具 | `【文】` README“One MCP for reverse engineering across binaries, applications, and runtime behavior” |
| 仓库规模 | GitHub 505,917 stars、120,831 forks、创库 2026-04-14、最近推送 2026-12-21、仓库体积 393,327 KB、MIT | `【验】` GitHub API |
| 本地包版本 | `rea-agents@6.4.0`，`packageManager=npm@11.16.0`，源码 TS 文件 1,700 个，测试文件 910 个 | `【验】` package.json 与文件计数 |
| Skill 入口 | `.agents/skills/reverse-engineer-anything/SKILL.md`：YAML frontmatter（name / description / metadata.version）+ 纯 Markdown | `【验】` |
| 触发边界 | description 明写：只用于“结论依赖已发布二进制、反编译、被动运行时证据或版本对比”的问题；“ordinary source-repository architecture analysis”跳过 REA，不跑 readiness / provider 命令 | `【验】` v41 第 3 行、v64 第 3 行 |
| 安装边界 | 装 skill 只给指令，不注册 MCP、不装引擎；“If REA tools are available … proceed directly … Do not run diagnostics or setup before every investigation.” | `【验】` SKILL.md “Connect only when needed” |
| 版本演进 | v41 的 SKILL.md 18,261 B；v64 39,639 B。v64 增加 AgentEnv bundle 说明、两节新内容“Treat target content as evidence”“Continue when no route recognizes the file” | `【验】` 本地 v41 与参考项目证据目录中的 v64 |

## L2 结构层：仓库与 Skill 怎么组织

**仓库分层（向内依赖）**：`src/domain` 与 `src/contracts`（领域语义、Zod 合同）← `src/<provider>` 适配器（ghidra / ida / hopper / android / javascript / browser / pcap / firmware / wasm / evm / go / sqlite …）← `src/application` 共享工作流 ← `src/cli`、`src/server`（CLI/MCP 适配器）。AGENTS.md 的原话是 “Dependencies flow inward: domain semantics and contracts, provider adapters, shared application workflows, then CLI/MCP adapters”，并用 `docs/architecture.mermaid` 与 `scripts/verify/architecture-guards.mjs` 把几条不变量变成脚本。`【验】` `【文】`

**Skill 按需加载**：v41 的 `SKILL.md` 只放“什么时候用、先选哪条目标路由、summary-first、只读相关指南”，正文指向 `references/` 下 6 个文件（合计 42,205 B）：`native-and-artifacts.md`、`javascript-applications.md`、`android-applications.md`、`runtime-observation.md`、`evidence-workflows.md`、`connection-and-recovery.md`。v64 仍保持“Read only the relevant guide”的尾部结构。`【验】`

**目标路由表**：SKILL.md 用 30 多行把“目标形态 → 首选工具”一一映射（ASAR/Electron → `analyze_javascript_application`；APK → `inspect_android_package`；firmware → `inspect_firmware_regions`；.NET NativeAOT → 原生 Ghidra；HAR/SAZ/qlog → `inspect_web_network_capture`；pcap → `inspect_packet_capture` / `inspect_pcap_capture`；信号 → `decode_signal_recording`；WASM → `inspect_wasm_artifact`；EVM → `inspect_evm_interface`；Go → `inspect_go_binary`；SQLite → `inspect_sqlite_database`；ELF → `inspect_binary_layout`；core → `inspect_recorded_crash`；PE 资源 → `inspect_pe_resources`；原生/分析库 → `open_binary`）。`【验】`

**文档与测试的体量**：`docs/` 66 文件 / 2.68 MB，其中 Markdown 787,692 B；`docs/mcp-contracts.md` 42 KB、`docs/testing.md` 72 KB、`docs/installation.md` 48 KB；契约目录 `src/contracts/` 50 余个文件，按工具族拆分（session / browser / frida / workflow / enhanced / official / toolEffects / toolOutputSchemaGroups…）。`【验】`

## L3 机制层：可引用的硬契约

### 3.1 Evidence 对象是核心类型

`src/domain/evidence.ts` 用 `z.strictObject` 定义证据记录：`【验】`

| 字段 | 形状 / 取值 | 作用 |
|---|---|---|
| `evidence_id` | `prefixedDigestSchema("ev")` | 可引用的证据编号 |
| `subject` | `{name, digest:{sha256}, format(29 种枚举), architecture, local_path}` | 绑定目标身份与摘要 |
| `provider` | `{id, name, version}` | 谁产出的观测 |
| `analysis_profile` | 可空；若存在必须与 provider 三元组一致（`validateAnalysisProfileProvider`） | 防止跨 provider 错贴分析配置 |
| `predicate_type` / `operation` / `parameters` | 严格 JSON | 问的是什么、怎么问的 |
| `raw_result` / `normalized_result` | JSON | 原始结果与规范化结果分开保留 |
| `confidence` | `observed` / `derived` / `inferred` 三态 | 观察、推导、推断不许混写 |
| `authority` | `shipped-artifact` / `controlled-replay` / `historical-reference` / `external-service` / `analyst-inference` 五态 | 证据来源层级 |
| `environment` | `{id, platform, architecture, isolation: none|process|container|virtual-machine}` | 运行时环境可追溯 |
| `limitations` | 字符串数组 | 限制随证据走 |
| `relationship_coverage` | 可空；未知保持 unknown | 关系覆盖率不是“没有边” |
| `locations` | 5 种：`address`、`address-range`、`artifact-path`、`file-offset`、`file-offset-range` | 每个观测可定位到地址/文件偏移 |
| `evidence_links` | `ev` 引用数组 | 证据之间的派生链 |

### 3.2 返回策略：summary-first、保留引用、分页

SKILL.md 强制“Work summary-first”：先要默认结果或 `detail: "summary"`，用返回的 `parent_evidence_id` 走 `inspect_analysis_view` 分页看细节；MCP 遇到 `resource_constraint` 且 `details.resource: "transport"` 时，用同会话的 Evidence 引用看摘要/单节/稳定页，或 `export_evidence_bundle` 导出，不要重复跑同一分析；客户端截断也不等于空结果。未知 `parent_evidence_id` 用 `get_evidence_bundle` 的精确过滤器找到再取视图。`【验】`

### 3.3 工具形状与合同治理

`docs/tool-design.md` 把工具分成 6 种任务形状：`inspect`（单目标事实）、`search/list`（候选发现，稳定排序+分页）、`trace`（跨证据关系，带类型边与未解路径）、`compare`（成对产物或观测，报可比较覆盖与差异）、`workflow`（重复出现的组合结果，内联答案+贡献证据+部分面）、`observe/capture`（运行时行为，报告权限、生命周期、清理状态）。`【验】`

合同要求在 `src/contracts/` 里用带类型的 schema 声明，并由测试检查：`advertisedInputExamples.test.ts`、`toolEffects.test.ts`、`toolInputReferences.test.ts`、`toolOutputReferences.test.ts`、`compactInputSchema.test.ts` 等。`【验】`

## L4 边界层：它明确不做什么

- **适用范围**：完整源码仓库的普通架构分析不用 REA；只在结论依赖 shipped artifact、反编译、运行时证据或版本对比时用。`【验】`（SKILL.md）
- **静态 ≠ 运行时**：SKILL.md 原话 “never imply that static analysis observed execution”；运行时请求按声明的 target 与 lifecycle 执行，不扩大目标。`【验】`
- **缺失 ≠ 不存在**：`docs/tool-design.md` “Missing coverage is unknown, not absence”；覆盖完整性由已检查记录推导，不靠诊断文字或空失败列表；候选覆盖不证明接口完整。`【验】`
- **证据置信度与权威性分开**：`confidence` 只有 observed/derived/inferred；`authority` 另有五档；不允许把推断写成观察。`【验】`
- **不能靠文件名/字符串/布局猜行为**：SKILL.md 计划工作流第 4 条要求用格式感知的解析器，不靠文件名、strings 或 layout 推断。`【验】`
- **平台/权限边界**：IDA 只读，不保存不关 GUI 数据库；Ghidra 用临时数据库不改可执行字节；`rea setup` 必须先显示计划再经批准；不安装无关软件（不装 Node、Java、Ghidra 等）。`【验】`（AGENTS.md、SKILL.md）
- **限制必须有真实依据**：tool-design.md “Add limits only for real format, protocol, authority, or measured resource constraints … An assumed agent budget is insufficient justification for a limit.” `【验】`
- **未验证项自己说**：`testing.md` “Report unverified coverage explicitly; simulated providers do not establish real-provider behavior.” `【验】`

## L5 原理层：九条不变量

| # | 不变量 | 在仓库里的落点 |
|---|---|---|
| 1 | 证据可追溯：每个结论能回到 `evidence_id`、目标摘要、provider、位置 | `evidence.ts` 字段；SKILL.md “Cite Evidence IDs … distinguish observations, inferences, and unknowns” |
| 2 | 身份先于分析：目标用 sha256 绑定，会话有生命周期 | `subject.digest.sha256`；`close_binary`；`analysis_profile` 一致性校验 |
| 3 | 未知不是否定 | tool-design.md；`relationship_coverage` 的 unknown |
| 4 | 每种解释有唯一归属者 | AGENTS.md “Give each interpretation and resource a clear owner… use that owner's parsed facts” |
| 5 | 失败闭合（fail-closed）接入 | AGENTS.md 引用 CONTRIBUTING 的 fail-closed integration rule，scope/authority 未决不接入 |
| 6 | 配置变更增量化、幂等、先备份、需批准 | AGENTS.md “Configuration changes must be additive and idempotent, with backups” |
| 7 | Token 与上下文优先于分析时间、CPU/内存 | AGENTS.md Performance 排序：1 Agent tokens/context → 2 Analysis time → 3 CPU/memory；且要求量测整任务，不拿字节数冒充 token |
| 8 | 文本靠路由按需加载，不把所有东西塞进常驻说明 | SKILL.md 只给路由 + “Read only the relevant guide”；reference 按目标类型拆分 |
| 9 | 能机检的约定不靠人记 | `scripts/verify/architecture-guards.mjs`（4 类禁用模式：domain 内 `localeCompare`、NUL 拼接键、绕过统一 unwrap、手写 AST 遍历）、`scripts/scan-todos.mjs`（TODO/FIXME/HACK 即失败）、`tests/conformance/readmeConsistency.test.ts`（18 份翻译 README 的 bash 例子必须与英文版一致；安装 JSON 示例必须匹配 `PRODUCT_IDENTITY`）、`docs:check`、`jscpd` 重复率、`knip` 死代码、`verify:architecture-guards` |

### 与 poteto 主张的张力

REA 的 `AGENTS.md` 9,381 B、docs 787,692 B Markdown、v64 SKILL.md 39,639 B，按 poteto 的尺子属于“文本偏重”。但三点让它的文字有牙齿：一是大部分条款指向可执行检查（guards、测试、合同）；二是技能是路由器，详表放在按需 reference；三是语气要求可审计（观察/推导/推断、unknown 保持 unknown）。这说明字节数只是结果，真正该问的是：这段文字是否有加载路径、是否有检查承载、是否会被实际打开。`【推】`

## L6 迁移层：我们该搬什么

| 判定 | 项目 | 落点 | 验收 |
|---|---|---|---|
| 直接搬 | Evidence 合同字段：`confidence`（observed/derived/inferred）、`authority`、`limitations`、`locations`、`evidence_links` | 平台 `evidence/*.json` 与研究文档的 `evidence.json`；复用现有 `【文】【验】【推】【缺】` 四标签并给出映射 | 每份新证据 JSON 必带 confidence/authority/source；`audit_agent_surface.py` 检查 |
| 直接搬 | Skill 路由模式：短 SKILL.md 只写触发边界、路由表、按需读的 references；description 写清“何时跳过” | 以后给平台加技能时沿用；不新建常驻 AGENTS.md | 常驻指令预算 ≤ 2,048 B 的机检 |
| 直接搬 | 把“文档里的事实”变成测试 | 仿 `readmeConsistency.test.ts`：README / prompt_lab / 首页模板里的条目数、站点数、节点数、关系数对账 | `audit_agent_surface.py --check` 失败即阻止发布 |
| 改写后搬 | summary-first + 保留引用 + 分页 | 大体积证据 JSON 加 `detail: summary` 与分页索引；研究文档引用证据编号而非整段复制 | 证据 JSON 索引表含 id 与摘要 |
| 改写后搬 | 未知保持 unknown / 缺失不是不存在 | 我们的 `【缺】` 标签、来源清单“核不到就不写”、`docs/known_uncertainties.md` 已同口径；把 `【缺】` 行数纳入报告 | 报告输出每篇调研的 `【缺】` 计数 |
| 不搬 | 30+ MCP 工具、多引擎适配器、1,700 源码文件 / 910 测试的体量、原生二进制与固件工具链 | 平台规模不匹配，维护成本远大于收益 | 只记录，不做 |
| 不搬 | 66 份 docs / 787 KB Markdown 的全量重文档化 | 平台已有 59 篇学习文档；再加同量规格文档只会重演参考项目的文本膨胀 | 不增加常驻说明 |

### 可执行的最小样板

1. 研究文档里的每个数字结论，给一条 `evidence.json` 记录：`id`、`claim`、`confidence`（observed/derived/inferred）、`authority`（primary/secondary/local-measure/user-provided）、`source`（S 编号或本地路径）、`location`、`status`。
2. `tools/audit_agent_surface.py` 读证据 JSON 时检查必需字段；缺失或置信度越界直接报错。
3. 平台以后若需要给 Agent 加常驻指令，只允许 ≤ 2,048 B，并指向 `validate_platform.py` 与 `audit_agent_surface.py` 两条命令；其余一律写进按需文档。

---

作者：池鱼cy · 让AI更会用AI