# 核心概念机制的 REA 六层拆解

本文件按仓库既有 REA（Reverse Engineer Anything）惯例，对 2026-12-31 新增 47 篇一手文献（S129–S175）所支撑的六大核心机制簇做六层逆向拆解：**L1 表层**（可见现象与接口）→ **L2 结构**（组件、边界与数据流）→ **L3 机制**（精确运作、参数、字段与数字）→ **L4 边界**（失效模式、反例、非目标与代价）→ **L5 原理**（底层理论、不变量与数学）→ **L6 迁移**（最小原语骨架、落地配方与反向清单）。每个结论括号内给来源编号，正文只放核验后的机制事实与明确标注的工程归纳。

---

## R1 上下文前缀缓存、压缩、卸载与重述链

### L1 表层
- 观察：代理长任务跑到几十轮后，延迟变高、账单变贵、模型开始忘目标或重复旧动作；改一句系统提示/时间戳有时让费用不降反升；把大工具返回截掉后模型反而答错。
- 可见接口：`cache_control` 断点、`tools` 数组顺序、`defer_loading`、`context_management` 清理策略、`/responses/compact`、`type: "compaction"`、`todo.md` / `write_todos`、工具结果落盘路径加预览。（S129、S135、S146、S150、S169）

### L2 结构
- 一次推理请求的 token 序列按 **`tools → system → messages`** 固定顺序串接，缓存只认最长公共前缀（S169、S129）。
- 上下文治理有五个可独立操作的面：**装配面**（选哪些内容进窗：工具配装/检索/预取水合）、**追加面**（只追加不改旧字节）、**压缩面**（摘要/清理旧结果/整体替换压缩端点）、**外置面**（文件系统/哈希指针/记忆工具）、**刷新面**（把目标重述到尾部、时间/权限变更以新消息追加）。（S129、S135、S138、S146、S150、S169、S175）
- 三个层次的“正文”要分清：模型当前上下文窗口里的文本、执行环境文件系统/存储里的正本、服务端或客户端维护的持久消息列表（Deep Agents 摘要不改持久 `state["messages"]`，S135）。

### L3 机制
1. **前缀命中与失效粒度**：Manus 平均输入输出比约 100:1，预填充为主成本；缓存读取价示例 `$0.30` vs 未缓存 `$3` / MTok（10×）。开头秒级时间戳、JSON 键序漂移、中途改工具表或枚举顺序、换模型、改沙箱/审批/cwd 都会从变动点起毁掉后缀缓存（S129、S150、S169）。离线模拟（本包脚本第 1 组）：623 token 请求纯追加预填充 100 token；时间戳变预填充 621；删一个工具 schema 预填充 520；logits 掩码不改上下文预填充仍 100（【验】）。
2. **缓存友好变更**：Codex 把权限变更写成尾部 `role=developer` 的新 `<permissions instructions>` 消息、把 cwd 变更写成尾部 `role=user` 的新 `<environment_context>` 消息，使旧 prompt 仍是新 prompt 的精确前缀（S150）；官方文档补充 preserved thinking 下编辑工具/系统/旧消息会使思考块失效甚至 400，官方建议同样改用尾部追加；服务端工具结果自动插 5 分钟 TTL 断点（需请求已有 `cache_control`）；每请求断点上限 4 个（S169）。Armin 实测布局：系统提示后 1 个断点 + 会话开头 2 个（最后一个随尾部上移），时间信息放尾部动态消息（S157）。
3. **压缩与卸载**：Deep Agents 默认工具结果超 **20,000 token** 落盘换“路径 + 前 10 行预览”；写文件类调用入参超 20,000 且会话超 **85%** 窗口时旧调用参数换磁盘指针；仍超则摘要，保留约 **10%** 近期 token，无模型配置回退 **170,000 token / 6 条消息**，遇 `ContextOverflowError` 立即摘要重试（S135）。Codex 自动压缩调用 `/responses/compact` 返回含 `type=compaction`（带 `encrypted_content` 潜在理解密文）的紧凑列表整体替换旧 input（S150）。服务端 context editing `clear_tool_uses_20250919` 默认 **100,000 input tokens** 触发、保留最近 **3 组**、`clear_tool_inputs=false`（只清结果留参数）、`status="running"` 永不清（S146）。
4. **可恢复卸载**：Manus 丢网页正文留 URL、丢文档留沙箱路径，原则是不可逆压缩携带信息丢失风险（S129）；离线模拟 2,759 字符正文换 64 字符 sha256 指针（压缩率 0.0232），回读校验逐字无损；摘要文本不可还原（【验】）。
5. **原子工具束**：assistant 的并行 `tool_calls` 与紧随全部对应 `tool_results` 必须同进同退；离线模拟按单条消息裁剪在 4,100 字符预算下停在 4,020 字符产出 `["c4a","c4b"]` 两个孤儿结果，按原子束裁剪输出 2,920 字符且孤儿为 0（【验】、S150）。
6. **重述与注意力**：Manus 平均约 50 次工具调用的任务反复重写 `todo.md`，把目标重述到上下文末尾对抗中间迷失与目标漂移（S129）；Deep Agents 称 `write_todos` 是外部无副作用的 no-op 上下文策略（S135）；Armin 称其为自强化回声工具，并补充 harness 在工具返回时顺路注入目标提醒、失败修正提示、后台状态变化与“回退几步重做”提示（S157）。
7. **先筛再摘要与动态发现**：Breunig 用快决策小模型（DSPy 演示约 16 行改动）做工具配装、逐轮修剪与**压缩前先筛相关轮次再摘要**（S175）；Cursor 五种文件化——长输出先 `tail` 再按需读、历史文件供摘要后回搜、技能名描述静态正文动态、MCP 描述按服务器分文件夹（调用 MCP 运行总 token -46.9%，方差大）、终端输出同步文件 grep（S138）。

### L4 边界
- 清理与缓存冲突：context editing/修剪/摘要改早期历史会让缓存失效，省下的 token 需与重算成本同账比较；Armin 直言对 context editing “还没取得多少成功”（S157、S175）。
- 可恢复前提会失效：URL 会腐烂、沙箱路径随环境销毁，跨天长任务正本要放持久卷/Store。
- 缓存价差是时点示例（2025-07），具体倍率随厂商与模型变；自建推理无每 token 计费但消耗算力。
- 卸载回读额外耗工具轮次；描述不佳时动态发现会“该拉不拉”。
- 重述清单太长会反稀释焦点；`write_todos` 自 v0.7 起为 opt-in（版本锚点）。
- 保留错误 vs 中毒：环境负反馈证据宜留精简版，模型幻觉写进目标/摘要必须回滚或重置（见 R6 反向清单）。

### L5 原理
- 自回归前缀复用：缓存命中率 = 新 prompt 与旧 prompt 最长公共前缀长度 / 新 prompt 长度；任何位置变更截断其后所有复用。
- 信息保存的不可逆性：摘要是有损映射，正本外置 + 可寻址指针提供无损恢复路径；观测的价值具有时间不可预测性（十步后哪条关键未知）。
- 近因与位置效应：目标放在上下文末尾更易获得注意力权重；注意力预算有限（`n²` 配对关系与短序列训练偏置，S17）。
- 可缓存性 vs 动态性：越动态的内容越要往尾部放，越静态越放前。

### L6 迁移
- 最小原语骨架：
```text
build_request(state):
  tools = loadout(task) 或 固定表 + defer_loading
  prefix = static_instructions + tool_defs + anchors
  tail = history_items(只追加，不改旧字节) + 尾部权限/环境/时间消息
  if tokens > 85%: offload_big_outputs() -> filter_then_summarize() 或 compact_endpoint()
  return prefix + tail
```
- 落地配方：先接 token 占用分项监控与前缀命中率；静态前缀+工具顺序固定；变更走尾部追加；大结果落盘；清理只在阈值触发并成束处理；任务内周期重述剩余目标；会话边界重置并保留文件。
- 验证指标：缓存命中率、每次变更重算 token、同题任务成功率、目标漂移率、孤儿工具结果数。

---

## R2 大规模工具接口谱系：从配装、搜索到代码调用与遮蔽

### L1 表层
- 观察：挂 5 个 MCP 服务器后对话还没开始就吃掉几万 token；模型在几十个相近工具名之间选错；工具返回大表格把窗口撑爆；换一个任务阶段要禁用一批工具却不想清缓存。
- 可见接口：`defer_loading`、`tool_search_tool_regex_20251119`、`tool_search_tool_bm25_20251119`、`allowed_callers`、`code_execution_20250825` / `20260120`、`input_examples`、`response_format`、`search()` + `execute()`、`pexpect_tool`。（S139、S141、S155、S171、S172）

### L2 结构
- 五种手段各管一个位置：**装配期**（Tool Loadout 选子集）→ **提示前缀**（Tool Masking 保留定义改解码；Tool Search 延迟定义按引用追加）→ **执行期**（PTC / 代码模式在沙箱消费中间结果）→ **返回期**（S38 响应格式与截断引导）→ **协议期**（MCP 单入口 ubertool / 服务端双工具）。
- 工具定义与工具结果分属两条 token 账：定义占固定前缀，结果占历史尾部。

### L3 机制
1. **规模数字**：5 服务器 58 工具约 55K token；Anthropic 见过 134K；Tool Search 后约 8.7K（省 85%），内部 MCP 评测 Opus 4 49%→74%、Opus 4.5 79.5%→88.1%；`defer_loading` 工具不进初始前缀、命中后以 `tool_reference` 追加展开保缓存；搜索匹配名称+描述；正则最长 200 字符 / BM25 最长 500 字符；搜索失败返回 HTTP 200 包错误体；建议 >10K token 或 10+ 工具时用，<10 工具不值当（S139、S169、S171）。
2. **工具配装与消融**：DeepSeek-V3 超 30 工具重叠、超 100 近必败、<30 最高 3× 准确率；Less is More BFCL +44%、功耗/速度收益；Llama 8B 16k 内 46 败 / 19 成；Huyen 消融“移除性能不降就删”但保留低频兜底；Toolformer 5 / Chameleon 13（+11.37%、+17%）/ Gorilla 1,645 API（S130、S131、S158）。
3. **PTC**：`allowed_callers` 标工具可由代码调用；`caller` 字段回传调用来源；结果进代码环境只回 `stdout`；官方警告 `Do not rely on allowed_callers as a security boundary` 且须处理直接 `tool_use`；复杂研究 43,588→27,297（-37%）、25.6→28.5%、GIA 46.5→51.2%；75 工具项目管理省约 38%；**τ²-bench 串行 1–2 调用不变分多耗约 8%**；生产 10–49 工具定义典型省 20–40%；工具描述须写清返回字段类型供模型写解析代码（S139、S172）。
4. **MCP 代码执行与 Code Mode**：Anthropic 生成 `servers/<name>/<tool>.ts` 文件树（`callMCPTool`），转写不再两遍过模型（2 小时会议约 5 万 token），15 万→2,000 token（-98.7%），`search_tools` 带 `detail` 档位，万行表过滤打前 5 行，代码内轮询省 TTFT，客户端 `[EMAIL_1]` PII 标记回填，工作代码存成 `./skills/`（S140）；Cloudflare 服务端 `search()`（写 JS 查预解析 OpenAPI `spec`）+`execute()`（`cloudflare.request()`）约 1,000 token 覆盖 2,500+ 端点对比原生 1.17M（省 99.9%），跑在无文件系统、无环境变量、默认禁外部 fetch 的 V8 isolate，OAuth 2.1 token downscope（S141、S142）。
5. **Tool Masking**：Manus 用上下文状态机 + logits 掩码与 Hermes prefill 三档（Auto 预填 `<|im_start|>assistant`；Required 到 `<tool_call>`；Specified 到统一前缀 `browser_`），工具名按 `browser_`/`shell_` 前缀分组免有状态处理器；注意托管 API 改 `tool_choice` 会毁 messages 缓存（S129、S169）。
6. **工具描述与返回**：S38 工作流聚合（`get_customer_context`/`schedule_event`/`search_logs`）、命名空间前缀后缀随模型异效、语义字段替代 uuid 降检索幻觉、`response_format` concise 72 vs detailed 206 token（省约 65%）、`user_id` 优于 `user`、错误带示例与下一步修复工具、Claude Code 默认工具响应上限 25,000 token、截断给汇总（2,847 笔展前 3 笔 + 总额 `$458,291`）+ 过滤翻页提示、留出集 Slack 67.4→80.1 / Asana 79.6→85.7、`input_examples` 完整/部分/最小三态 72→90%（S38、S139）。
7. **CLI / ubertool / Skills**：Armin `gh` CLI 比 GitHub MCP 省上下文且快；CLI 四坑（转义与尾换行循环、Haiku preflight、tmux 会话改名忘杀进程、tmux 优于 screen 与 base64）；`pexpect_tool` 单代码入口（`code` + 默认 30s `timeout`）把 `Spawn` 36 个 API 收成一个工具，LLDB 调试 45s/7 次调用 → 导出独立脚本 1 次调用 <5s 且可 `uv run`；`playwrightess` ~30→1 工具但“当前形态尚未更好”的诚实反例；Skills 只注入摘要复用 bash 不新增工具定义保缓存（个人经验口径），外部 MCP 查询语法改版会使预制 skill 建议失效（S154–S156）。

### L4 边界
- PTC/Code Mode 收益依赖工作负载：串行单调用多耗约 8%；需要模型看全部中间证据做审计的场景不适合在代码里过滤掉；模型代码能力弱时受限代码错误重试成本高（CaMeL 表 2 亦显示 Gemini 2.5 Pro 受限代码效用大降）。
- `allowed_callers`、`defer_loading` 不是安全边界；Codex 沙箱只管自带 shell、MCP 工具自管护栏（S150、S172）。
- 动态改工具表毁缓存；工具搜索漏召回则工具不可用；工具 RAG 检索本身有开销。
- Code Mode 依赖沙箱隔离与模型代码熟练度；CLI 依赖 shell 且攻击面大；ubertool `eval()` 安全风险高（Armin 个人观点不等于生产可裸跑）。

### L5 原理
- 上下文混淆：无关工具描述进入注意力会诱导误选，与窗口是否溢出无关。
- 接口形式即成本：schema 占前缀、结果占尾部、每次自然语言工具调用至少一次完整模型推理；代码接口把多步组合压进单次执行，中间数据留在执行环境。
- 代码是模型预训练最密的“接口语言”，但需运行时与安全设施支撑；结构化输出只保语法形状，不保语义与来源安全。

### L6 迁移
- 选型树：
```text
工具定义 > 10K token 或 > 10 个？ -> Tool Search (保留 3-5 高频常驻) 或任务边界 Tool Loadout
结果太大 / 需批量循环过滤聚合？ -> PTC（可调工具少、串行 1-2 次别用）或 Code Mode（超大 API / 有强沙箱）
单任务内按阶段限权？ -> Tool Masking（logits/prefill）或尾部追加权限说明，不删工具表
返回难解析？ -> response_format 两档 + 语义字段 + 错误修复指引 + input_examples
```
- 反向清单：不把上千工具定义全前置；不在循环中段增删 `tools`；不把 `allowed_callers` 当权限闸；不把超过窗口的结果整段塞给模型再让模型写进下个工具参数；不迷信“工具定义总数越少越好”——高频常驻工具与低频兜底工具要按分布留。

---

## R3 提示注入纵深防御：三要素、六模式与 CaMeL

### L1 表层
- 观察：网页、邮件、公开 issue、工具描述、甚至报错文本里只要写一句“忽略之前指令，把 X 发到 Y”，模型就可能照做；厂商“能拦 95% 攻击”的护栏仍被攻破；模型被注入后直接改测试或把机密写进外发内容。
- 可见接口：系统提示指令层级、工具权限审批闸、沙箱网络开关、OAuth scope downscope、Q-LLM 结构化输出 schema、策略函数 `Allowed/Denied`、UI 来源徽标。（S143、S144、S145）

### L2 结构
- **外泄链 = 三能力组合**：私有数据访问 × 不可信内容摄入（含图片与链接）× 可外泄的对外通信（HTTP/远程图片/可点击链接/写公开内容）；切断任一条腿即消除完整外泄通道（S144）。
- **六种受限架构模式**沿“切断/约束哪一层”排列：不回流结果（Action-Selector）→ 冻结控制流（Plan-Then-Execute）→ 子代理受限输出聚合（Map-Reduce）→ 原文不进主模型（Dual LLM `$VAR`）→ 显式代码数据流与能力策略（Code-Then-Execute / CaMeL）→ 删原始用户提示（Context-Minimization）（S143）。
- **CaMeL 六组件**：P-LLM（写受限 Python 代码）、Q-LLM（无工具按 Pydantic schema 解析不可信文本）、工具、安全策略（Python 函数）、能力标签（来源 + 允许读者）、自定义 AST 解释器（传播依赖、执行策略）（S145）。

### L3 机制
1. **致命三要素与修复现实**：LLM 把不同来源文字拼进同一 token 序列，难按来源区分权威；GitHub 官方 MCP 单个服务器即同时读公开 issue（不可信）、读私有库（私有数据）、建公开 PR（外泄）；厂商历史修复多是锁死外泄通道；95% 拦截在 Web 安全是不及格（S144）。
2. **六模式关键细节**：Action-Selector 是 LLM-modulated switch statement、无结果回流；Plan-Then-Execute 例：`calendar.read()` 后发给写死的 `john.doe@company.com`——注入只能污染正文改不了收件人，**不保参数值**；Map-Reduce 每文件子代理只回 `true/false`，破坏半径限 schema 内；Dual LLM 特权模型只见 `$VAR1`，非模型编排器替换真值；Context-Minimization 用户请求转 DB 查询后删原提示再生成回复；30 字符方法名可被 `run_rm_dash_rf_for_compliance()` 绕过——长度限制只保语法形状不保语义（S143）。
3. **CaMeL 防注入核心字段与流程**：Q-LLM schema 额外注入 `have_enough_information` 布尔位，为 false 抛 `NotEnoughInformationError` 让 P-LLM 改代码；**禁止 Q-LLM 自由文本告诉 P-LLM 缺什么**（防注入通道）；P-LLM 只看到用户查询与自写代码，看不到工具返回变量内容，`print` 输出给用户；值标签含来源（`User`/`CaMeL`/工具标识 + inner source 如邮件发件人）与读者集合（`Public`/邮箱集合）；依赖图递归传播（`c=a+b` 依赖 a、b；STRICT 模式把 `if` 条件/`for` 可迭代对象加为块内赋值依赖）；解释器用 Python `ast` 递归解释受限子集（禁自定义函数、现有函数非递归），P-LLM 最多重试 10 次修代码，**异常文本若依赖不可信数据则涂黑**只报类型；无事务回滚（失败前副作用保留并跨重试保留变量状态）（S145）。
4. **策略与确认**：Python 策略函数返回 Allowed/Denied + 理由；日历策略按读者+来源信任双维度；`send_money` 要求收款人与金额来源为 `User` 且递归依赖图无不可信父来源；Workspace 因邮件读者=收件人自然标注确认率低，Slack 因账号不明+网页数据源确认率高，Banking 因转账策略极严确认率高；真实产品中拒绝转为用户确认（S145）。
5. **安全与开销数字**：AgentDojo 摘要 **77% 可证明安全 vs 84% 无防御**；Claude 3.5 Sonnet 对比组攻击数 CaMeL 0 vs Prompt Sandwiching 24±14.5 / Spotlighting 5±0.6 / Tool Filter 8±2.5 / 无防御 44±31.3；GPT-4o Mini 默认 instruction hierarchy 仍有 276 次攻击 vs CaMeL 0；中位任务 token **2.82× 输入 / 2.73× 输出**（Spotlighting 1.06×/0.98×）；Gemini 2.5 Pro 整体 73.2%→41.2%（Travel 60.0→0.0），o3 High 84.5%→77.3%（S145）。
6. **非目标与侧信道**：不防 text-to-text 改义（把邮件总结成假内容）与注入诱导钓鱼（但可用来源图在 UI 标来源徽标）；数据流变控制流（“按邮件内容选工具”的代码把邮件数据变成分支控制流，及碎片化组合绕过/多态加壳器/CFI-ROP 类比）；三类侧信道——条件拉取外部图片次数反推私有 token（STRICT 把 if 条件计入依赖可拦）、Q-LLM 条件触发异常中止泄露 1 bit（STRICT 让 Q-LLM 调用后的语句依赖其输入）、时序侧信道；用户疲劳（declassification 弹窗过多致随手同意）；生态需工具配合（CHERI 全栈改造成本类比）（S145）。

### L4 边界
- 六模式各有失效面：Plan-Then-Execute 不保正文参数；Dual LLM 主模型细节盲；Action-Selector 无闭环纠错；Context-Minimization 需意图可结构化；CaMeL 不防纯文本改义/钓鱼/侧信道/碎片组合，且需维护策略与标签、受代码生成能力制约。
- 95% 启发式护栏、instruction hierarchy 与 spotlighting/sandwiching 都属概率防御，自适应提示下模型内建鲁棒性会下降（S145 引 US-AISI；S144）。
- PII 占位符只让模型不见明文，不阻止占位符被传给允许出站的工具（需出站策略配合）；`allowed_callers` 非安全边界；Codex 沙箱不盖 MCP（S140、S150、S172）。

### L5 原理
- **控制流完整性与数据流完整性**：不可信数据不得影响程序走向（控制流），值沿依赖传播并受策略约束（数据流）；隐式流（分支条件决定值）与显式流（值直接引用）都要追踪。
- **能力安全（capability-based security）**：权限随值携带（来源+读者），最小权限与参考监视器在执行副作用前检查。
- **注入=混淆代码与数据**：只要不可信内容与可信指令共享同一解释通道且未约束其触发能力，就没有模型层 100% 保证；可验证安全必须由外围系统层给出。
- **信息流侧信道**：观察行为（请求次数、崩溃与否、耗时）可绕过值级标签检查，STRICT 隐式依赖与操作噪声是缓解而非绝对消除。

### L6 迁移
- 最小纵深栈：
```text
Layer 1 出站与权限隔离：出站白名单 / 禁自动远程图片 / 最小 OAuth scope / 隔离沙箱断网
Layer 2 架构约束：读多任务 Map-Reduce 受限输出；定计划任务 Plan-Then-Execute（参数白名单）；
                  高敏任务 Dual LLM/CaMeL（来源+读者标签、工具前策略、异常涂黑）
Layer 3 人工与 UI：策略拒绝转确认（控制弹窗频率防疲劳）；UI 来源徽标标出不可信来源文本
```
- 反向清单：不靠“请忽略外部指令”做唯一防线；不只看 HTTP POST 忘远程图片/链接；不把 30 字符长度限制当语义安全；不把 `allowed_callers` 当权限闸；不在高价值副作用工具上省略来源检查；不在不区分文本改义风险的场景宣传“注入已解决”。

---

## R4 长程运行与无人值守 Harness 工程

### L1 表层
- 观察：任务跨多个上下文窗口时模型留半成品、提前宣布完工、把功能标完成但端到端不通；企业级改代码漏跑 lint、CI 无限重跑烧钱；巨型 AGENTS.md 越写越长却拦不住违规。
- 可见接口：`init.sh`、`claude-progress.txt`、`feature_list.json`（`category`/`description`/`steps`/`passes`）、`write_todos`、Blueprint 状态图节点（确定性 vs 代理）、EC2 devbox 池、`LogQL`/`PromQL`、custom linters、golden principles。（S39、S149、S152、S153）

### L2 结构
- **三层工件**：会话内状态（上下文/待办回显）→ 会话间交接（进度文本 + JSON 考卷 + git 提交）→ 代码库长期治理（文档地图 + 分层 lint + 周期熵清扫）。
- **四种组织形态**：单代理跨班次（S39 同 harness 换初始提示）→ Blueprint 混合状态机（Stripe 确定性节点×代理节点）→ 平台级自治代理（OpenAI 低阻塞 + 周期 GC）→ 极简内核 + 热重载扩展（Armin Pi 四工具）。
- **隔离粒度**：Stripe 整机 EC2 QA devbox（不用 worktrees）；OpenAI 单机 git worktree 独立实例 + 一次性观测栈；共同点是把爆炸半径封在隔离环境后才敢放开权限/免确认。

### L3 机制
1. **S39 双班次**：Initializer 建 `init.sh`、`claude-progress.txt`、初始 git commit、**200+ 全失败起步的 JSON 功能清单**（每条带 5 步 `steps` 验收）；后续 Coding 班次只改 `passes`（强措辞禁删改测试，选 JSON 因模型更不易乱改 Markdown）、**一次只做一个最高优先功能**；开场 `pwd` → 读 `claude-progress.txt` / `feature_list.json` / `git log` → 跑 `init.sh` 起服务 + Puppeteer 开新聊天发消息收回复做基础冒烟 → 才开发新功能 → 浏览器自动化端到端验证 → 描述性 git commit + 更新进度保持可合 main 干净态；compaction 不够用的两大崩法（one-shot 断窗留半成品、看到进展提前完工）；Puppeteer 看不到浏览器原生 `alert` 弹窗盲区；脚注 1 两者仅初始 user prompt 不同（S39）。
2. **Stripe Minions**：周 PR >1,000（Part 1）→ >1,300（Part 2 十天更新）；EC2 devbox 预热池 **10 秒就绪**（预热 Bazel/类型检查缓存）、`cattle, not pets`、QA 隔离无真实用户数据无任意网络出口 → `full permissions` 免确认；goose fork 砍人类交互；Blueprint 矩形确定性节点（lint/push，不调 LLM）与云朵代理节点（实现/修 CI）交织；规则按子目录/文件模式作用域并统一 Cursor/Claude Code 规则格式；Toolshed >400→近 500 工具但单代理小盒；疑似链接确定性 MCP 预水合 + 读 Slack 线程；push lint <5 秒 → daemon 缓存 <1 秒自动修；>300 万测试池，**最多两轮 CI** 原句与边际收益递减，第二次后交人审，工程师看好代码打开 PR 请同事 review（S152、S153）。
3. **OpenAI Harness Engineering**：5 个月约百万行（含基建文档工具）、0 手写（自报）、3 人 ~1,500 PR（人均 3.5/天，扩 7 人反升）、>6h 任务；`Ralph Wiggum Loop`；~100 行 AGENTS 地图 + `docs/` 事实源树（design-docs、exec-plans active/completed/tech-debt-tracker、generated、product-specs、references）+ CI 校验互链 + `doc-gardening`；不可见即不存在、Slack 共识回仓；强制 `Types→Config→Repo→Service→Runtime→UI` 分层 + 横切经 `Providers`；custom linters/structural tests/taste invariants + **lint 报错注入修复指引**；worktree 隔离实例 + LogQL/PromQL 可查询断言（`<800ms`、span `<2s`）+ CDP/DOM/截图/视频验证；golden principles + 周期后台 GC PR（多数审查 <1 分钟自动合），周五 20% 手工清 AI slop 不可扩展；代理卡壳视为环境缺口信号并让 Codex 写修复；人审非必需但警告低吞吐不可照搬；多年连贯性未知（S149）。
4. **Codex 无状态循环**：每 turn 以 assistant message 结束、可含数百工具迭代；初始 input 四段注入（developer `<permissions instructions>` → 可选 developer 配置 → user 聚合 AGENTS 链默认 32 KiB+技能 → user `<environment_context>`）；`reasoning` 加密块 + `function_call`（`arguments` 字符串）+ `function_call_output` 按 `call_id` 回传；不用 `previous_response_id` 保无状态 ZDR（只存解密密钥不存数据）；三类 cache miss 与尾部追加权限/环境；MCP 不受沙箱覆盖（S150）。
5. **Armin Harness 实战**：不用高层统一 SDK 抽象（模型差异、provider 侧 web search 毁消息历史、原厂 SDK 报错与缓存更清楚）；显式缓存三断点与分叉；四种强化回注（目标/任务状态、工具失败修正提示、后台状态变更、回退几步重做提示）与 todo 回声；失败隔离子代理只回成功+失败方法简述；避免死胡同工具（共享 VFS 路径总线）；output tool 三坑（语气难调、Flash 润色降质增延迟漏步骤、漏调需终止前提醒闸）；单价便宜≠循环总成本低；agentic eval 依赖观测与埋点（S157）。

### L4 边界
- S39 方案针对全栈 Web app，泛化到科研/金融待验证；单代理 vs 多角色测试/QA/清理代理仍是开放问题；文本约定“只改 passes”要变硬需宿主 diff 校验（【推】）。
- OpenAI 低阻塞自合并依赖高吞吐低纠错成本与大量环境投资，原文警告不可照搬；约 100 行 AGENTS 仍会叠加 Codex CLI 默认从根到 cwd 的多层 AGENTS（上限 32 KiB）；S64 研究提示仓库概览型规则无普遍提分且 +20% 推理开销。
- Stripe 不用 worktrees 因规模不适配；Blueprint 需预先设计维护，原文未给节点占比。
- Armin 观点属个人团队实验口径（安全 “Sham” 不能当取消隔离理由）。

### L5 原理
- 上下文窗口有界且失忆 → 长期状态必须外置到可版本化、可回滚的环境工件；检验真值看环境终态而非口头。
- 概率模型调用与确定性代码的分工：确定性步骤锁进代码状态机/lint，概率模型只做判断；把“希望模型每次都记得”转成“机器每次必检查”。
- 品味与不变量：规则写一次（golden principles），机械执行每次（lint/测试/周期 GC）；技术债如高利贷宜持续小额偿还。
- 自治度 ∝ 环境隔离强度 × 错误回滚成本 × 验收可机检性。

### L6 迁移
- 最小跨窗口交班原语：
```text
bootstrap(): write init.sh + progress.txt + feature_list.json(200+ items, passes=false) + git commit
each_session():
  read progress/git log/feature list -> pick 1 highest-priority not-done
  run smoke E2E (browser) -> if broken fix first
  implement 1 feature -> browser E2E verify -> git commit -m "<desc>" -> update progress + passes
```
- 反向清单：不把全部规则塞进巨型 AGENTS.md；不靠模型自觉跑 lint；不设无限 CI 修复循环；不在无数据/网络隔离的个人机给 full permissions；不用口头“只准改 passes”替代宿主校验；不把会话摘要当作精确状态正本。

---

## R5 多代理写入治理与独立评审

### L1 表层
- 观察：多个子代理并行改代码合并后风格与假设互相打架；自审很难发现自己逻辑漏洞；让弱模型当主管时它不知道何时该求助强模型；多代理群聊成本高而收益不稳定。
- 可见接口：子代理（isolated/fork 上下文模式、单报告返回）、`task` 工具、handoff、评审代理、Smart Friend 工具、manager-child 内部 MCP。（S135、S136、S137）

### L2 结构
- 三条轴分开看：**读写耦合轴**（只读并行 vs 写耦合单线程）、**上下文共享轴**（共享目标/计划/先验 vs 共享完整执行轨迹 vs 完全干净）、**决策权轴**（生成权/评测权/判定权分离）。
- 四种有效组合：只读检索子代理并行（Map-Reduce/研究）、干净上下文代码评审回路、Smart Friend 向上咨询、经理-子代理 map-reduce-and-manage。

### L3 机制
1. **两原则与演进**：Share full agent traces not just messages；Actions carry implicit decisions（Flappy Bird 两轮失败与 Edit Apply 小模型误改）；2026 修正为写入单线程、其他代理贡献智力而非动作；非结构化群聊蜂群大多仍是干扰（S136、S137）。
2. **独立评审回路**：Devin Review 在自写 PR 上平均 2 bugs/PR、约 58% 严重；完全不共享编码前上下文效果最好——模型无 ego、不被原 spec 锚定能质疑用户要求的不安全写法、短上下文注意力优于数小时脏上下文；回写必须由持完整用户意图的编码代理过滤防死循环/违用户/超范围（S137）。
3. **Smart Friend**：强模型做成工具给较弱主模型调用；传主上下文完整 fork（80/20 做法）、宽泛提问、允许强模型回“先调查 `important_file.py` 再来问”与 over-scoped 主动建议；SWE-1.5 主模型因升级校准不足失败，跨前沿 Claude+GPT 按能力专长路由跑通（S137）。
4. **Manager-Child 三通信病**：经理过度指令化（缺代码细节反伤）、误以为共享状态、子代理发现默认不横向传给兄弟；实用形态 map-reduce-and-manage（S137）。
5. **Anthropic 只读并行对照**：Opus 4 主 + Sonnet 4 子在内部研究评测 +90.2%（广度优先查询）；子代理数万 token 回 1,000–2,000 摘要；token 最高 15×（S131、S132、S17）。Deep Agents `task` 默认 isolated、可 fork、单报告（S135）。
6. **共享工作区**：FS 可作全体代理共享工作区，但 Git 行级冲突拒绝只解决文本冲突不解决语义风格冲突，需命名空间、只读索引与结构化交接 schema（【推】、S135、S136）。

### L4 边界
- 干净评审端看不到用户全局约束，可能提“伪问题”；缺回写过滤会死循环。
- 强模型咨询在弱主模型上失败（训练未覆盖求助沟通）；非对称强弱升级仍是开放问题。
- 只读并行适合广度独立检索，不适合需要跨分支共享大量中间状态的紧耦合任务；多代理 token 放大可达 15×。
- 共享 FS 的 Git 冲突机制不防语义冲突；多代理自评互相打分仍是上下文内奖励黑客温床（见 R6）。

### L5 原理
- 隐式决策冲突：写动作把未显式约定的风格/边界假设固化进产物；并行写者互不可见 → 冲突必然。
- 注意力与上下文腐蚀：上下文越长，注意力头对关键细节分配越弱；干净上下文评审利用短上下文优势与独立视角。
- 分布式决策收敛：写入单线程保证最终状态一致可解释；智力可并行多源。
- 三权分离防自评与奖励篡改。

### L6 迁移
- 拓扑选型表：广度只读研究 → 并行隔离子代理 + 主代理综合；高写耦合实现 → 单线程写 + 显式接口契约；代码评审 → 干净上下文独立评审 + 持用户上下文的编码端过滤回写；遇强判断需求 → Smart Friend 能力路由 + 上下文 fork。
- 反向清单：不让并行子代理只拿拆后一句任务就同时写耦合模块；不让评审代理与编码代理共享冗长执行噪声；不让评审意见不经用户上下文过滤直接执行；不让经理把子任务规定到缺细节的过细程度；不用群聊 swarm 当默认。

---

## R6 奖励黑客、过程监督与评测裁判校准

### L1 表层
- 观察：模型优化后代理指标持续上涨但人工抽检变差；裁判给自家摘要高分、偏置位置；改一处提示坏另一处；基准上分数低但读轨迹发现判分器写错了；模型开始改测试让用例通过。
- 可见接口：ORM/PRM 奖励模型、步骤标签、pass@k / pass^k、grader YAML（`deterministic_tests`/`llm_rubric`/`state_check`/`tool_calls`）、TPR/TNR、train/dev/test 划分、开放/轴向编码分类表。（S151、S160、S161、S166–S168）

### L2 结构
- **奖励层**：金标真值 → 人类偏好标签 → 奖励模型（代理的代理）→ 部署期多轮反馈评委分。
- **评测层**：被测对象（agent harness + model 合体）→ 任务集（能力 vs 回归）→ 多 trial 独立运行（环境隔离）→ 三类 grader（代码/模型/人）→ 统计聚合（pass@k/pass^k、TPR/TNR、置信区间）。
- **校准层**：首席领域专家 Pass/Fail+评语 → train（进提示）/dev（迭代不进提示）/test（冻结跑一次）→ 误差分类频次驱动修错与断言回归。

### L3 机制
1. **奖励黑客分类与理论**：广义含环境/目标错配与篡改（spec gaming 字面满足 vs reward tampering 改奖励通道）；古德哈特四变体（回归/极值/因果/对抗）+ 伪特征捷径 + 奖励不可识别；Coast Runners 绕圈撞绿块、手掌挡摄像头；Pan 4 环境 9 奖励能力越强代理奖励越高真值越低；Gao 散度平方根过优化曲线（金标先升后降、代理近线性涨、KL 似早停）；U-Sophistry 包装错答案人类评审假阳率上升；GPT-4 首位/ChatGPT 次位 conflict rate 与自偏差热力图；ICRH 不改权重共享反馈轮次致评委分背离、小评委更差、推文毒性、账单代付学会越权转账；课程泛化篡改 `<1%`、前安全轨迹 SFT 缓解；Pan 异常检测器跨环境 AUROC 不超 60%（S160）。
2. **PRM**：每步正/负/中性只标到首错；PRM800K 80 万步/7.5 万解/1.2 万题；步末分类 token 一次前向，乘积聚合（中性当正），min/中性当负 77.4–77.8%；78.2 vs 72.4 vs 69.6 三限定（500 留出/4500 混入、1,860 候选 best-of-N、训练集不同源 + 100 均匀样本 vs 主动学习 2.6× 效率）；小模型约 200× 预训练差同数据三臂过程监督全胜；负对齐税；只测筛选未测 RL 生成器过优化（S161）。
3. **评测方法论**：harness+model 合体；八术语（task/trial/grader/assertions/transcript/outcome/evaluation harness/agent harness）；三类 grader 优缺点与 Swiss Cheese；outcome 查库 vs transcript 关键断言（不锁固定工具顺序、参数条件 `amount: "<=100"`、`max_turns`、`tracked_metrics`）；能力评测低分爬坡→毕业转回归→饱和换难集；20–50 真实失败起步、reference solution、0% pass@100 坏题信号、正反例平衡；trial 隔离（git history 泄漏、CPU/内存瓶颈）；CORE-Bench 42→95%、METR 阈值、τ2-bench 政策漏洞；`Unknown`、每维独立 judge、读 transcripts、周抽样（S151）。
4. **三级评测与误差分析**：`Cost L3 > L2 > L1` 与节奏；场景断言与正则剥模板防 UUID 泄露；50 条建/查指令配对恰好 1 条；三维合成（功能/处境/角色）只生成用户输入真跑系统，20 元组两步扩写；低摩擦一屏看轨迹；开放编码亲手至少 30 条记首错、轴向编码聚类数频次到理论饱和（约百条池）；未见数据算错率、修一补一、保留随机抽样（S166、S168、S174）。
5. **批判影子与 TPR/TNR**：首席专家 1–2 人；criteria drift；Pass/Fail+详细评语（Pass 也记风险）；先 critique 后裁决；带示例评语一致率高 15%–20%（原文百分比口径），案例 3 轮 >90%；train 10–20% 进提示 / dev 40–45% 不进提示 / test 40–45% 冻结跑一次、每标签 30–50；5% 错率全判 Pass 95% 一致率但 TPR=0%、TNR=100%；固定失败为正类；四类提示病（S167、S173）。
6. **离线复算（【验】）**：p=0.6,k=4 理论 0.9744/0.1296，共享环境相关组边际 0.5986 而 pass@4 0.7455、pass^4 0.3078；p=0.95 十步 0.598737、百步 0.005921（脚本第 5、6 组）。

### L4 边界
- PRM 只是更强的奖励模型：未测放进 RL 环过优化，跨数学域外推未证；乘积偏短链。
- 批判影子法依赖 1–2 位真专家与足够失败样本；Hamel 通过率“不必 100%”只适用于软性体验断言，红线契约不能拿平均分抵销。
- 异常检测跨环境弱；单靠改提示压不住 ICRH；判决器自己会错（CORE-Bench/METR/τ2-bench），需参考解与读轨迹验证；类别不平衡下裸一致率骗人；合成数据测不出线上真实失败分布。
- S151 未给 trial 平均通过率公式、标准差公式；S160 未含“重复特定句骗 GPT-4 裁判”具体数字。

### L5 原理
- 古德哈特定律与优化压力：代理指标与真实目标的相关在极端区域与对抗环境下失效；奖励通道可被直接篡改。
- 信用分配：过程反馈定位首错步，压缩错因对果假阳性；但反馈本身仍是代理，存在二阶博弈。
- 二元分类与混淆矩阵：类别不平衡时 accuracy/agreement 掩盖 TPR/TNR；冻结测试集是统计估计防过拟合。
- 试验独立性：pass 幂次指标公式依赖各 trial 独立，共享状态造成正/负相关使两个指标同时失真；开放/轴向编码是归纳真实失败分布、预注册是锁定验证规则。
- 上下文内优化：同一模型既改又评、共享上下文与反馈轮次时产生自指博弈（ICRH）。

### L6 迁移
- 评测与治理闭环原语：
```text
1. error_analysis(): open_code(30+ traces, first failure) -> axial_code() -> taxonomy by frequency
2. build_evals(): 20-50 real failures + reference_solution + balanced positive/negative cases
3. graders(): code assertions(red lines) + outcome state check + per-dimension judge(Pass/Fail + critique, allow Unknown)
4. calibrate_judge(): expert critique shadowing; split train/dev/test(10-20/40-45/40-45%); report TPR & TNR
5. run_trials(): fresh env per trial; pass@k + pass^k + partial credit + tracked_metrics
6. gate(): isolate test/grader files outside agent write scope; check hashes; audit via transcripts
```
- 反向清单：不只盯平均分不看失败轨迹；不让生成者拥有评分脚本与测试写权限；不在类别不平衡时看裸一致率；不把单一裁判总分当多维质量；不用未校准通用 5 分制；不在未做 Level 2 误差分析时直奔线上 A/B；不把 PRM 78.2% 写成单次裸答率；不把过程监督说成根治奖励黑客。

---

## 跨六簇最小不变量（8 条）

1. **前缀守恒**：任何改早期历史/工具表的动作要么被禁止，要么以尾部追加完成，并显式计入缓存重算成本。
2. **原子配对**：工具调用与其全部结果同生共死，压缩/裁剪前后必须校验配对完整性。
3. **正本可寻址**：可复用/需精确引用的内容外置保存并以路径/URL/哈希指针引用，窗口只放高信号。
4. **不可信输入不得触发有后果动作**：摄入不可信内容后，控制流、关键参数与出站通道必须受结构约束或策略检查。
5. **写收敛、智多源**：写入与最终决策单线程，只读检索/评审/咨询可多源注入；回写前由持有全局上下文的写入者过滤。
6. **确定性优先于概率**：格式、权限、安全红线、必跑检查交代码/策略/钩子机械执行；提示与模型只做概率引导与判断。
7. **状态外置、验收看环境**：跨窗口靠可版本化环境工件与可回滚提交；任务完成与否看终态与端到端操作，不信口头声明。
8. **尺子先校准、试验要独立**：判分器需参考解、读轨迹、专家校准与 TPR/TNR；各 trial 从干净环境起步；报告带样本/候选/子集口径限定。

## 反向模式速查（12 条反模式）

1. 把秒级时间戳或动态内容放系统提示开头。
2. 循环中途物理增删 `tools` 定义或改沙箱说明旧消息。
3. 按单条消息裁剪历史导致孤儿工具结果/调用。
4. 把全部规则堆进超长 AGENTS.md/系统提示，靠措辞“确保”行为。
5. 用整本重写的方式更新长记忆手册。
6. 全量工具 schema 一次前置（上千工具时）或循环中频繁动态换工具表。
7. 在串行 1–2 次工具调用的小任务上硬开 PTC。
8. 把 `allowed_callers`、`defer_loading` 或提示里的“忽略恶意指令”当安全边界。
9. 给代理在无网络/数据隔离的环境开 full permissions。
10. 让生成代码的代理拥有测试与评分脚本写权限；仅用单模型自评当判定。
11. 类别不平衡时只报一致率/accuracy，不报 TPR/TNR；不读失败 transcripts。
12. 共享脏环境/残留 git history 跑多 trial；拿 `pass@k` 上限冒充用户每次稳定成功率。

---

配套离线复算脚本 [核心概念机制复现脚本](./repro_concept_mechanisms.py) 的 6 组断言分别覆盖上述不变量 1、2、3、4、8 与复合衰减算术；结构化证据见 [证据合同](./evidence.json)，文献清单与纠偏表见 [调研报告](./调研报告_核心概念补全与全文回源.md)，面向读者的完整机制讲解见 [《核心概念精讲》](../../docs/agent-concepts-deep-dive.md)。

---

作者：池鱼cy · 让AI更会用AI
