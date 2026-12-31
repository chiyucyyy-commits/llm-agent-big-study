# 外部生态调研：大厂公开实践、GitHub 高热项目、现成教学网站

方法：公开网页检索（官方博客 / 官方文档 / 官方仓库优先）+ GitHub REST API 快照（`evidence/github_repos_snapshot.json`，60 个仓库、6 个 topic 榜单）+ 继承参考项目既有调研文档 R08、R14、R15、R16 的线索｜全部数字与链接只代表快照时点状态

## 结论先说

- **2026 下半年大厂公开口径的中心词是 Harness / 驾驭工程**：Anthropic 连续写上下文工程、长程任务 harness、工具设计；阿里把 AgentScope 重新定位为 Agent Harness；腾讯开源 LoopForge 并写 ADP 的 harness 工程实践；DeepSeek 放出 deepseek-harness；Kimi 做了 Agent Harness 资源页；信通院 9 月发布《驾驭工程：赋能智能原生软件工程研究报告（2026 年）》。这与平台五层骨架里 Harness 层的定位一致，但外部文章多是产品/工程视角，**不替代**站内可运行复现。
- **GitHub 高热分四簇**：通用工作台与低代码（n8n、dify、langchain）、Coding Agent / CLI（codex、gemini-cli、opencode、OpenHands、cline、goose、aider、SWE-agent，以及新秀 deepseek-harness、hermes-agent、LoopForge）、Agent 框架（langgraph、crewAI、agno、dspy、agentscope、openai-agents-python、smolagents、adk-python、pydantic-ai、mastra 等）、课程/书/清单（generative-ai-for-beginners、ai-agents-for-beginners、Prompt-Engineering-Guide、agents-course、ai-agent-book 等）。**star 多不等于适合入门**；archived 仓库不选。
- **现成教学网站分三条线**：厂商官方学院（OpenAI Academy、Anthropic Academy、Microsoft AI Agents for Beginners / Learn、Google 的 Kaggle 5-Day 与 ADK codelab）、框架社区（Hugging Face Agents Course、LangChain Academy、DeepLearning.AI 短课）、开源中文教程（Datawhale LLM Universe / Happy-LLM、李博杰《深入理解 AI Agent》开源书、InternLM Tutorial）。它们比本平台多的主要是托管平台集成、多模态与社区答疑；少的是失败样本、预注册评测与治理。
- **平台怎么用这些材料**：只做“生态坐标 + 对照锚点”，不新增站点、不照搬平台教程。每条材料的落点写在下面各表“对应站”一列。
- **诚实边界**：star、发布日期、课程费用均为快照时点数值；本次没有逐个 clone 或运行外部仓库，也没有购买或完整学完任何付费课程；部分大厂动态只有二手报道（已逐条标【缺】或只列线索）。

## 一、大厂公开内容

### 1.1 海外

| 公司 | 公开材料 | 说了什么（按原文/官方摘要） | 对应站 | 平台怎么用 |
|---|---|---|---|---|
| Anthropic | *Building effective agents*（S16） | 最简方案优先；workflow 与 agent 区分；prompt chaining、routing、parallelization、orchestrator-workers、evaluator-optimizer | 3、4、6、7 | 已作第 4、6 站对照；不新增框架 |
| Anthropic | *Effective context engineering for AI agents*（S17） | 上下文是有限资源；系统提示、工具结果、压缩、子 Agent 与按需检索 | 2、4 | 已作第 2 站复现边界 |
| Anthropic | *Writing effective tools for agents*（S38，2025-09-11） | 给 Agent 写工具不是给 API 写封装：工具描述、参数、返回与可评测性要面向模型 | 3 | 第 3 站 `anchor.md` 的工具契约对照；不复制其全部示例 |
| Anthropic | *Agent Skills*（S40） | 以技能包形式给 Agent 增加可复用能力，强调按需加载 | 3、8 | 作为 CLI / MCP / SKILL 三层分工的外部佐证 |
| Anthropic | *Effective harnesses for long-running agents*（S39，2025-11-26） | 长程任务用 Initializer agent 建环境（`init.sh`、进度文件、初始 git 提交），后续 Coding agent 每次只推进一小步并留下干净状态；关键是新窗口能快速恢复任务状态 | 4、5 | 第 4 站“上下文重置与交接”与第 5 站“状态外置到文件”的外部对照；本平台用确定性复现，不复刻 Claude Agent SDK |
| OpenAI | OpenAI Agents SDK 文档（S41） | 轻量多 Agent 工作流原语：agent、handoff、guardrail、session、tracing 等（以文档页为准） | 6、8 | 第 8 站只作“框架替你做了什么”的对照，不展开 API 教程 |
| OpenAI | *A practical guide to building agents*（S18） | 单 Agent 优先、工具与指令、护栏、停止条件、manager / decentralized 多 Agent | 4、6 | 已在 `docs/coverage-gap.md` 对账 |
| OpenAI | OpenAI Academy（S42） | 官方学习站；检索结果显示 2026-06 起有 AI Foundations、Applied AI Foundations、Agents and Workflows 等课程 | 8、9 | 仅作选学入口，平台不依赖 |
| Google | Kaggle *5-Day AI Agents Intensive*（S43） | Google 与 Kaggle 的 5 天 Agent 课程（白皮书 + 代码实验），可自定进度；2026-06 有 Vibe Coding 版本 | 3、4、8 | 与 HF Agents Course 一样只作覆盖差距对照 |
| Google | Agent Development Kit（ADK，S44） | 代码优先的 Python 工具包：构建、评测、部署 Agent；官方 codelab 给出从零到部署的实操 | 8 | 作为“代码优先框架”的生态坐标，平台不引入第三个框架依赖 |
| Microsoft | *AI Agents for Beginners*（S45） | 18 课入门（仓库 `microsoft/ai-agents-for-beginners`，快照 83,606 star），含中文版；2026 年改为以 Microsoft Agent Framework 与 Azure Foundry 为主线 | 3–8 | 与 HF Agents Course 同级对照，不照搬 |
| Microsoft | Foundry Agent Service 概览（S46）与 Agent Framework 仓库（S47） | 托管 Agent 服务与开源 Agent 框架（Python / .NET 多 Agent 工作流） | 8、9 | 属于生产平台与托管层，平台明确不覆盖（`docs/coverage-gap.md` G3） |

### 1.2 国内

| 公司 | 公开材料 | 说了什么（按原文/官方摘要） | 对应站 | 平台怎么用 |
|---|---|---|---|---|
| 阿里 | 阿里云百炼 Managed Agents 文档（S48） | 托管式 Agent 定义与运行（页面摘要提到 Agent 定义托管） | 8、9 | 托管平台坐标；不接入 |
| 阿里 | 阿里云 AgentLoop 文档（S49） | 把 Agent 的循环执行做成平台能力 | 4 | 与第 4 站手写循环对照：框架/平台替你做的是循环控制 |
| 阿里 | AgentScope：从 Agent Framework 到 Agent Harness（S50）；阿里云博客“约束基础设施”（S63） | 把开源 AgentScope 重新定位为 Agent Harness；另一篇把 Harness 拆成约束定义 + 输出校验 + 反馈闭环 | 4、7 | 平台 Harness 层与第 7 站“输出校验 + 反馈”的外部同口径来源 |
| 腾讯 | LoopForge 开源（S51，InfoQ 2026-11-06，腾讯新闻 2026-11-17；仓库 `Tencent/LoopForge`） | 自托管团队级 AI 研发工作台：给 CodeBuddy、Codex、Claude Code 等 CLI 加沙箱、多角色共享会话、SOP 流水线、人工审批门与工程级 RSI；报道称内部 20+ 业务、月均自动交付 200+ 需求（**报道口径，未独立复核**）；2026-12-20 快照 6,967 star | 4、6、9 | 第 4 站 Loop 外循环与第 9 站交付门禁的工业案例；不 clone、不纳入复现 |
| 腾讯 | 腾讯云 ADP：Agent Harness 工程设计实践（S52） | 从生产实践讲 Agent Harness 的约束、工具与交付设计 | 4、7 | 外部工程案例 |
| 腾讯 | CodeBuddy Code 子代理文档（S53） | 子代理拆分、上下文隔离与主从调度 | 6 | 第 6 站“角色拆分让错误可归因”的产品化例子 |
| 字节 | 扣子 Coze 文档：Vibe Coding Agent（S54）；开源仓库 `coze-dev/coze-studio`（21,865 star） | 可视化搭 Agent，并按岗位（Vibe Coding）组织能力与工作流 | 8、9 | 低代码平台坐标；不做产品导览 |
| 百度 | 千帆 / 文心智能体平台（线索，**未拿到一手链接，【缺】**） | 检索只得到二手报道（称千帆 130w+ 智能体、150+ 模型），未回官方页核对 | — | 只在“生态存在”层面提及，不作为依据 |
| 美团 | 美团技术团队：用 Agent 评测思路管理 AI Coding（S55，2026-05-07） | 把 AI Coding 产出当作被测对象：评测集、过程证据与门禁；文中提到 31 万行重构背景 | 7、9 | 第 7 站“评测先于生成”的工业佐证（数字为原文口径，未实测） |
| 美团 | 美团技术团队：LongCat 2.5（S56，2026-11-02） | 模型侧发布与工程实践 | 8 | 仅作模型选型背景 |
| 美团 | AIDE 数据研发 Agent、CatPaw、本体搜索运营 Agent（线索，【缺】） | 检索来自二手技术社区，未回美团技术团队原文核对 | 9 | 只登记，不写进讲义 |
| 小红书 | RedRSI、AgoraEthos、Persona Vector 等（R10、R06） | 见既有参考项目调研文档 | 4、6、7 | 本次未重新核验，引用时仍以 R 文档标注为线索 |
| DeepSeek | DeepSeek Harness（S57，`deepseek.com/en/harness`，仓库 `deepseek-ai/deepseek-harness`，MIT） | “Everything is a Plugin.” 用插件化方式做 Agent 运行框架；快照 297,866 star；信通院报告称其 2026 年 8 月开源 | 4、8 | 作为 Harness 开源化趋势的典型；本次未安装运行 |
| 月之暗面 Kimi | Agent Harness 资源页（S58，2026-12-14） | 给出 Agent Harness 的开源项目盘点，列出 deepseek-harness、Hermes Agent、OpenHands、SWE-agent、Aider、Inspect AI 等，并提到 Anthropic 的 meta-harness 思路 | 4、8 | 作为“怎么选 harness”的二手导航；引用具体项目仍回各自仓库 |
| 信通院 | 《驾驭工程：赋能智能原生软件工程研究报告（2026 年）》（S59，2026-09） | 定义驾驭工程为“为智能体构建完整运行环境、约束规则与反馈闭环的系统工程方法”；梳理国内外格局、六大设计原则、L1–L5 能力成熟度模型；称 2026 年下半年进入开源基础设施爆发期（OpenAI 开源 Codex Harness、DeepSeek 发布 Harness 框架等均为报告口径） | 4、7、9 | 作为“Harness 已是行业术语”的权威出处；报告中的产业数字不搬进讲义 |

### 1.3 大厂公开内容的三条共性

1. **从“写提示词”转向“设计运行环境”**：Anthropic 的上下文工程与 harness、阿里的“约束定义 + 输出校验 + 反馈闭环”、信通院的“运行环境 + 约束规则 + 反馈闭环”是同一件事的三种说法，对应平台 Harness 层（第 3、4、7 站）。
2. **长程任务靠状态外置，不靠无限上下文**：Anthropic 的 Initializer / Coding 双会话、LoopForge 的共享工作区与 SOP、平台第 5 站的三文件与人工升格，结论一致。
3. **评测与门禁被写进交付流程**：美团把 AI Coding 当被测对象、LoopForge 把人工审批门做成流程节点、平台第 7 站把预注册/冻结/盲法做成硬规则。**没有一家把“静态分数”当效果证明**，这也是本平台坚持黑盒 A/B 未跑就不写“提升”的原因。

## 二、GitHub 高热实践项目

数据来自 GitHub REST API 快照；完整字段（forks、open_issues、license、created_at、pushed_at、topics）见 `evidence/github_repos_snapshot.json`。star 为快照值，会变；下列“类别”是平台按用途粗分，不是 GitHub 官方分类。

### 2.1 通用平台、工作台与低代码

| 仓库 | star | 语言 / 许可 | 最近 push | 一句话 | 对应站 |
|---|---:|---|---|---|---|
| `n8n-io/n8n` | 214,755 | TypeScript / NOASSERTION（fair-code） | 2026-12-20 | 原生 AI 能力的工作流自动化平台，400+ 集成 | 边界外（产品导览） |
| `langgenius/dify` | 163,392 | Python / NOASSERTION | 2026-12-20 | Agentic workflow + RAG 协作工作台 | 边界外；第 2 站对照 RAG 产品形态 |
| `langchain-ai/langchain` | 150,989 | Python / MIT | 2026-12-20 | “The agent engineering platform.” | 第 8 站对照（不引入依赖） |
| `FlowiseAI/Flowise` | 55,626 | TypeScript / NOASSERTION | 2026-08-13（**archived**） | 可视化搭 Agent | 不选：已归档 |
| `coze-dev/coze-studio` | 21,865 | TypeScript / Apache-2.0 | 2026-07-29 | Coze 开源版，一体化可视化 Agent 开发平台 | 边界外；字节 Coze 的仓库锚点 |

### 2.2 Coding Agent、CLI 与 Harness

| 仓库 | star | 语言 / 许可 | 最近 push | 一句话 | 对应站 |
|---|---:|---|---|---|---|
| `morluto/rea` | 505,355 | TypeScript / MIT | 2026-12-20 | 逆向工程工具（topic `mcp` 第 1）；**与 LLM Agent 学习无直接关系** | 只登记，不选 |
| `deepseek-ai/deepseek-harness` | 297,866 | TypeScript / MIT | 2026-12-17 | 插件化 Harness（“Everything is a Plugin”） | 第 4 站趋势参照 |
| `NousResearch/hermes-agent` | 274,758 | Python / NOASSERTION | 2026-12-20 | “The agent that grows with you” | 只登记，待读源码后再定性 |
| `anomalyco/opencode` | 234,702 | Rust / MIT | 2026-12-20 | 开源编码 Agent（终端） | 第 3、4 站选读 |
| `openai/codex` | 139,308 | Rust / Apache-2.0 | 2026-12-20 | 终端里的编码 Agent | 第 4 站对照 |
| `google-gemini/gemini-cli` | 110,133 | TypeScript / Apache-2.0 | 2026-12-20 | 把 Gemini 带进终端的开源 Agent | 第 3 站对照 |
| `OpenHands/OpenHands` | 95,931 | TypeScript / MIT | 2026-12-20 | AI 驱动开发平台（原 All-Hands-AI） | 第 9 站对照 |
| `shareAI-lab/learn-claude-code` | 81,844 | Python / MIT | 2026-11-15 | “Bash is all you need”：从 0 到 1 的纳米级 agent harness | 第 3、4 站**首选选读** |
| `cline/cline` | 72,260 | TypeScript / Apache-2.0 | 2026-12-18 | SDK / IDE 插件 / CLI 形态的自主编码 Agent | 第 3 站对照 |
| `aaif-goose/goose` | 57,929 | Rust / Apache-2.0 | 2026-12-19 | 可扩展的开源 AI Agent（执行、编辑、测试） | 第 4 站对照 |
| `Aider-AI/aider` | 50,547 | Python / Apache-2.0 | 2026-05-22 | 终端 AI 结对编程 | 第 3 站对照 |
| `SWE-agent/SWE-agent` | 21,004 | Python / MIT | 2026-12-14 | 把 GitHub issue 变成修复尝试（SWE-bench 系） | 第 7、9 站评测思路 |
| `Tencent/LoopForge` | 6,967 | Go / NOASSERTION | 2026-12-20 | 自托管 coding-agent 交付工作流，带人工审批门 | 第 4、6、9 站 |

### 2.3 Agent 框架、编排与评测

| 仓库 | star | 语言 / 许可 | 最近 push | 一句话 | 对应站 |
|---|---:|---|---|---|---|
| `FoundationAgents/MetaGPT` | 71,822 | Python / MIT | 2026-01-21 | 多 Agent 软件公司框架（SOP 分工） | 第 6 站对照（S08 的工程实现） |
| `microsoft/autogen` | 62,008 | Python / CC-BY-4.0 | 2026-11-12（**archived**） | 多 Agent 编程框架 | 不选：已归档；概念仍看 S07 |
| `crewAIInc/crewAI` | 62,079 | Python / MIT | 2026-12-20 | 角色扮演式多 Agent 编排 | 第 6 站对照 |
| `langchain-ai/langgraph` | 46,547 | Python / MIT | 2026-12-20 | 有状态图编排 | 第 8 站**已固定版本读源码** |
| `agno-agi/agno` | 43,559 | Python / Apache-2.0 | 2026-12-20 | 主动式 Agent 平台 | 只登记 |
| `stanfordnlp/dspy` | 39,593 | Python / MIT | 2026-12-19 | “programming—not prompting”语言模型 | 第 1 站评测/优化对照（S35） |
| `agentscope-ai/agentscope` | 37,788 | Python / Apache-2.0 | 2026-12-18 | 可观察、可理解、可信任的 Agent 框架 | 第 4、8 站（阿里系对照） |
| `openai/openai-agents-python` | 31,406 | Python / MIT | 2026-12-20 | 轻量多 Agent 工作流框架 | 第 6、8 站对照 |
| `huggingface/smolagents` | 30,910 | Python / Apache-2.0 | 2026-12-20 | 以代码思考的最小 Agent 库 | 第 8 站**已固定版本读源码** |
| `mastra-ai/mastra` | 30,300 | TypeScript / NOASSERTION | 2026-12-20 | TypeScript Agent 框架 | 只登记 |
| `microsoft/semantic-kernel` | 28,897 | C# / MIT | 2026-12-18 | 微软语义内核（多语言 SDK） | 只登记 |
| `google/adk-python` | 22,746 | Python / Apache-2.0 | 2026-12-19 | Google 代码优先 Agent 工具包 | 第 8 站生态坐标 |
| `pydantic/pydantic-ai` | 21,812 | Python / MIT | 2026-12-20 | 类型化 Agent 框架 | 只登记 |
| `camel-ai/camel` | 18,145 | Python / Apache-2.0 | 2026-12-16 | 早期多 Agent 框架 | 只登记 |
| `microsoft/agent-framework` | 438 | Python / MIT | 2026-12-20 | 微软 Agent Framework（Python / .NET） | 第 8 站线索；star 少，说明新仓库不等于成熟 |

### 2.4 记忆、检索、工具协议与浏览器

| 仓库 | star | 语言 / 许可 | 最近 push | 一句话 | 对应站 |
|---|---:|---|---|---|---|
| `microsoft/graphrag` | 37,153 | Python / MIT | 2026-12-14 | 模块化图式 RAG | 第 2 站对照（不做复现） |
| `mem0ai/mem0` | 70,749 | Python / Apache-2.0 | 2026-12-16 | 给 Agent 的记忆层 | 第 5 站对照 |
| `TencentCloud/TencentDB-Agent-Memory` | 31,559 | TypeScript / NOASSERTION | 2026-12-20 | 团队级 Agent 记忆中枢（Chat Memory / Skill / LLM Wiki 等四类资产） | 第 5 站对照 |
| `letta-ai/letta` | 25,782 | Python / Apache-2.0 | 2026-10-18 | 有状态 Agent 平台（长期记忆、自我改进） | 第 5 站对照 |
| `modelcontextprotocol/servers` | 93,029 | TypeScript / NOASSERTION | 2026-12-20 | MCP 参考服务器集合 | 第 3 站 MCP 对照（S20） |
| `modelcontextprotocol/python-sdk` | 25,204 | Python / MIT | 2026-12-20 | MCP 官方 Python SDK | 第 3 站对照 |
| `microsoft/playwright-mcp` | 41,265 | TypeScript / Apache-2.0 | 2026-12-17 | Playwright 的 MCP 服务器 | 第 3 站“工具协议”案例 |
| `browser-use/browser-use` | 123,962 | Python / MIT | 2026-12-16 | 给 AI Agent 用的浏览器自动化 | 第 3 站选读（平台不装浏览器依赖） |
| `firecrawl/firecrawl` | 222,213 | —（topic 榜单数据） | — | 给 Agent 的网页抓取/知识基础设施 | 只登记 |

### 2.5 教程、课程、书与清单类仓库

| 仓库 | star | 最近 push | 是什么 | 对应站 |
|---|---:|---|---|---|
| `Shubhamsaboo/awesome-llm-apps` | 148,654 | 2026-12-20 | 100+ Agent / Skill / RAG 应用合集 | 选学灵感库，不照搬 |
| `microsoft/generative-ai-for-beginners` | 125,701 | 2026-12-20 | 21 课生成式 AI 入门 | 第 0 站选学 |
| `microsoft/ai-agents-for-beginners` | 83,606 | 2026-12-19 | 18 课 Agent 入门（含中文） | 第 3–8 站对照（S45） |
| `dair-ai/Prompt-Engineering-Guide` | 80,936 | 2026-03-11 | 提示工程 / 上下文工程 / RAG / Agent 指南 | 第 1 站选读（S60） |
| `openai/openai-cookbook` | 78,544 | 2026-12-19 | OpenAI API 示例与指南 | 第 3 站 API 选读 |
| `bojieli/ai-agent-book` | 61,822 | 2026-12-16 | 李博杰《深入理解 AI Agent：设计原理与工程实践》开源正文 + PDF + 代码 | 第 3–7 站中文参考书 |
| `anthropics/claude-cookbooks` | 56,545 | 2026-12-15 | Claude 用法 notebook | 选学 |
| `huggingface/agents-course` | 36,804 | 2026-12-01 | HF Agents Course 仓库（S21） | 覆盖差距对照 |
| `datawhalechina/happy-llm` | 35,379 | 2026-12-15 | 从零构建大模型（偏预训练/微调） | 第 0、8 站背景（平台不做训练） |
| `e2b-dev/awesome-ai-agents` | 31,410 | 2026-12-05 | 自主 Agent 清单 | 导航 |
| `anthropics/courses` | 23,800 | 2026-08-28（**archived**） | Anthropic 旧课程仓库 | 不选：已归档，去 Anthropic Academy |
| `anthropics/claude-quickstarts` | 22,787 | 2026-12-17 | 可部署 Claude 应用快速起步 | 选学 |
| `NirDiamant/agents-towards-production` | 22,115 | 2026-11-15 | 端到端生产级 Agent 教程（notebook） | 第 9 站选读 |
| `google-gemini/cookbook` | 18,287 | 2026-12-18 | Gemini API 示例 | 选学 |
| `datawhalechina/llm-universe` | 14,409 | 2026-11-25 | 面向小白的 LLM 应用开发教程（中文，可在线阅读） | 第 1–2 站中文选读（S62） |
| `humanlayer/12-factor-agents` | 27,755 | 2025-09-21 | 生产可用 LLM 软件的 12 条原则（2025-09 后未更新） | 第 4、7 站原则对照（S61） |
| `InternLM/Tutorial` | 1,985 | 2026-04-22 | 书生 LLM / VLM 教程 | 只登记 |

### 2.6 topic 榜单里值得知道的非仓库型高热项

- `ai-agents` topic 前 15 里还有：`affaan-m/ECC`（325,537，Agent harness 性能优化：技能、本能、记忆、安全）、`firecrawl/firecrawl`（222,213）、`Graphify-Labs/graphify`（163,064）、`thedotmack/claude-mem`（123,546，跨会话持久记忆）、`paperclipai/paperclip`（123,235，管理工作中 Agent 的应用）。
- `agent-framework` topic 里：`HKUDS/nanobot`（50,888，轻量个人 Agent）、`esengine/DeepSeek-Reasonix`（35,918）、`deepset-ai/haystack`（27,287）、`strands-agents/harness-sdk`（9,539）。
- `llm-agent` topic 里：`HKUDS/DeepCode`（16,939）、`The-Pocket/PocketFlow`（11,439，100 行 LLM 框架）、`lsdefine/GenericAgent`（14,588）。
- **读法**：topic 榜前几名经常是营销型或工具型仓库（如 `morluto/rea`、`ECC`），与本平台“理解 Agent 核心机制”的目标弱相关；选读顺序应服从“先原理、再源码、后产品”。

## 三、现成教学网站与课程

| 名称 | 提供方 | 链接 | 形式 / 费用（以页面为准） | 主要内容 | 与本平台的关系 |
|---|---|---|---|---|---|
| Hugging Face Agents Course（S21） | Hugging Face | https://huggingface.co/learn/agents-course | 免费在线，单元 + 综合实战项目 + 证书 | Agent 基础、框架（smolagents / LangGraph / LlamaIndex）、Agentic RAG、综合实战项目 | 已作 `docs/coverage-gap.md` 主对照；比平台多社区、多框架、多游戏环境；少失败样本与治理 |
| DeepLearning.AI 短课 | DeepLearning.AI | https://www.deeplearning.ai/short-courses/ | 短课，多为免费旁听，证书/部分课程收费 | Agentic AI、AI Agents in LangGraph、Multi AI Agent Systems with crewAI 等 | 选学；平台不依赖 |
| LangChain Academy | LangChain | https://academy.langchain.com | 免费课程 | Introduction to LangChain / LangGraph 等 | 第 8 站 LangGraph 选学 |
| Anthropic Academy | Anthropic | https://www.anthropic.com/learn （入口；课程含 Claude Code 101 等，带徽章） | 免费 | Claude / Claude Code / Agent 技能 | 第 3、4 站选学；旧仓库 `anthropics/courses` 已归档 |
| OpenAI Academy（S42） | OpenAI | https://academy.openai.com | 免费 | AI Foundations、Applied AI Foundations、Agents and Workflows 等 | 第 8、9 站选学 |
| Microsoft AI Agents for Beginners（S45） | Microsoft | https://microsoft.github.io/ai-agents-for-beginners/ | 免费，开源（含中文） | 18 课，从 Agent 概念到多 Agent、记忆、安全与评估 | 对照；课程主线绑 Microsoft Agent Framework / Foundry |
| Microsoft Learn：开发 Azure AI Agents | Microsoft | https://learn.microsoft.com/azure/foundry/agents/overview | 免费文档与学习路径 | Foundry Agent Service、工具、评测与部署 | 属生产托管层，平台不覆盖 |
| Kaggle 5-Day AI Agents Intensive（S43） | Google + Kaggle | https://www.kaggle.com/learn-guide/5-day-agents | 免费，自定进度 | 5 天白皮书 + 代码实验，ADK 实操 | 对照；偏动手与 Google 生态 |
| Agent Development Kit 文档与 codelab（S44） | Google | https://adk.dev ；https://codelabs.developers.google.com/build-ai-agent-google-adk | 免费 | 代码优先搭 Agent、工具、评测与部署 | 第 8 站生态坐标 |
| Model Context Protocol 文档（S20） | MCP 社区 | https://modelcontextprotocol.io | 免费 | 规范、SDK、quickstart、参考服务器 | 第 3 站 MCP 的一手规范 |
| Prompt Engineering Guide（S60） | DAIR.AI | https://www.promptingguide.ai/ | 免费开源 | 提示工程、上下文工程、RAG、Agent 指南 | 第 1 站选读 |
| 12-factor-agents（S61） | HumanLayer | https://github.com/humanlayer/12-factor-agents | 免费开源 | 12 条生产 Agent 原则 | 第 4、7 站原则对照；2025-09 后未更新 |
| LLM Universe（S62） | Datawhale | https://datawhalechina.github.io/llm-universe/ | 免费开源 | 中文 LLM 应用开发教程 | 第 1–2 站中文选读 |
| Happy-LLM | Datawhale | https://github.com/datawhalechina/happy-llm | 免费开源 | 从零构建大模型 | 背景阅读，平台不做预训练 |
| 《深入理解 AI Agent》开源书 | 李博杰 | https://github.com/bojieli/ai-agent-book | 免费开源 | 设计原理与工程实践，正文 + PDF + 代码 | 第 3–7 站中文参考书 |
| agents-towards-production | NirDiamant | https://github.com/NirDiamant/agents-towards-production | 免费开源 | 生产级 Agent 端到端教程 | 第 9 站选读 |
| InternLM Tutorial | 上海 AI Lab | https://github.com/InternLM/Tutorial | 免费开源 | LLM / VLM 教程 | 只登记 |

**选学建议（不占本站学时）**：第 0–1 站后可翻 Prompt Engineering Guide 与 Datawhale LLM Universe；第 3–4 站后看 MCP 规范、12-factor-agents、`learn-claude-code` 与 Anthropic 两篇 harness 文章；第 5 站后看 mem0 / letta / TencentDB-Agent-Memory 的设计文档；第 8 站后用 HF Agents Course、LangChain Academy 或 DeepLearning.AI 短课补框架手感；第 9 站前看 `agents-towards-production` 与 SWE-agent。

## 四、对平台的落点汇总

| 平台位置 | 这次调研补了什么 | 要不要改站内内容 |
|---|---|---|
| 第 1 站 Prompt | Prompt Engineering Guide、DSPy、OpenAI cookbook | 不改讲义；`docs/coverage-gap.md` 已登记 |
| 第 2 站 Context / RAG | Anthropic 上下文工程（S17）、graphrag、dify、ragflow 类产品 | 不改讲义 |
| 第 3 站 工具与接口 | Anthropic *Writing effective tools for agents*（S38）、Agent Skills（S40）、MCP 仓库群、playwright-mcp | `anchor.md` 可加一条外部对照（本次只写在本文件，不改站内） |
| 第 4 站 Loop / Harness | Anthropic *Effective harnesses for long-running agents*（S39）、AgentScope Harness（S50）、LoopForge（S51）、DeepSeek Harness（S57）、Kimi 资源页（S58）、信通院报告（S59） | 不改讲义；本文件作为外部佐证 |
| 第 5 站 Memory | mem0、letta、TencentDB-Agent-Memory、claude-mem（topic 榜） | 不改讲义 |
| 第 6 站 Multi-Agent / Graph | CrewAI、MetaGPT（S08 工程实现）、openai-agents-python、CodeBuddy 子代理（S53） | 不改讲义 |
| 第 7 站 评测与证据 | 美团 AI Coding 评测文章（S55）、SWE-agent、信通院报告 | 不改讲义 |
| 第 8 站 框架与微调 | ADK（S44）、Microsoft Agent Framework（S47）、OpenAI Agents SDK（S41）、HF Agents Course、DeepLearning.AI | 不改讲义；平台仍只固定 smolagents 与 LangGraph |
| 第 9 站 综合实战 | OpenHands、LoopForge、agents-towards-production、SWE-agent | 不改综合实战要求 |

结论：**外部生态调研只新增本文件与 `evidence/github_repos_snapshot.json`，不改 10 站讲义、复现与判据**；`docs/coverage-gap.md` 追加一节说明本次补充。

## 五、核验边界与待核清单

- star / fork / push 时间均为 GitHub REST API 快照返回值；GitHub 页面显示的 star 可能因缓存与 API 略有差异。`deepseek-ai/deepseek-harness` 的 star 在 topic 榜单与仓库接口中分别为 297,866 与 296,497，本文件统一采用仓库接口值 297,866。
- 本次**没有** clone、安装或运行任何外部仓库；关于仓库“做什么”的描述来自仓库 description 字段与官方文档，不代表已核对其实现质量。
- 大厂文章中出现的内部规模数字（如 LoopForge“20+ 业务、月均 200+ 需求”、美团“31 万行重构”、信通院报告里的开源时间线）均为原文口径，标【缺】独立复核。
- 待补一手链接：百度千帆 / 文心智能体平台官方页、美团 AIDE / CatPaw / 本体搜索运营 Agent 的美团技术团队原文、小红书 RedRSI / AgoraEthos / Persona Vector 本次未重新核验（仍以 R06、R10 为线索）。
- 课程费用与证书规则会变，本文件只写“以页面为准”，不写死价格。
- 提示词库随手记来源的筛选口径与隐私边界见 `prompt_lab/corpus_cleaning.md`，不在本文件重复。

## 六、增补：Agent 指令面治理与 REA skill

- **演讲与做法**：Lauren Tan（SpaceXSI / Grok Bot）在 AI Engineer Code Summit 讲《All Code Is Slop (Except Mine)》，团队自报单月约 11,000 PR、撤回率约 0.5%，核心做法是把每次纠偏写进设计、lint 或测试（S65、S66、S71）。
- **一手对照**：arXiv 2602.11988v3 在两类任务上发现上下文文件普遍不提分、推理成本平均 +20%，指令被遵循但仓库概览无帮助（S64）。
- **提示词与反证**：12-03 的四步审计提示词要求先盘点、再机械化、再预注册精简规则、最后盲法消融；五小时后补发的 `/no-prose` 技能加了四条护栏（先让新检查在真实违规上失败、保留运营安全规则、无幸存文本即停、判断性内容放按需技能），并记录了误删配置与设计记录的案例（S67、S68、S73）。
- **REA skill**：`morluto/rea`（`rea-agents@6.4.0`，MIT）把结论写成 Evidence 合同：`confidence` 三态（observed / derived / inferred）、`authority` 五档、`locations` 五种与 `evidence_links`；用 `architecture-guards`、`scan-todos`、`readmeConsistency` 等检查把文档事实变成可执行约束；Skill 本体做路由，详表按需读（S70）。
- **落点**：新增 `research/agent_surface_and_rea/` 调研包与 `tools/audit_agent_surface.py`，并把数字承诺对账、未登记文档检查、路径引用检查接入 `validate_platform.py`；不新建常驻 AGENTS.md。详见 `research/agent_surface_and_rea/调研报告_指令面治理.md`、`research/agent_surface_and_rea/REA_skill_逆向拆解.md`、`research/agent_surface_and_rea/85个界面交互术语.md`。

## 七、增补：第四批链接（2026-12-21）

本批 32 个链接已联网核验（`evidence/batch4_links_snapshot.json`，2026-12-21 快照），6 条 X 帖文只返回登录墙，未打开核对，只作线索。star 与归档状态为快照值，引用前重拉。

### 7.1 仓库、工具与站点

| 项目 | 来源 | 快照（star / 状态） | 定位 | 落点 |
|---|---|---|---|---|
| datawhalechina/hello-agents | S79 | 90,428 | 《从零开始构建智能体》中文教程 | 第 2–9 站外部对照；深度拆解见 `research/hello_agents/拆解报告.md` |
| jjyaoao/HelloAgents | S100 | 3,545 | hello-agents 配套独立框架包（Python） | 第 8 站选读线索，未安装运行 |
| cloudspannerecosystem/spannercg | S78 | 532 | 企业代码库图谱，给编码 Agent 上下文 | 只登记（生态坐标，不进十站） |
| f/prompts.chat | S87 | 180,460 | 社区提示词集合（原 Awesome ChatGPT Prompts） | 提示词库外部参照 |
| confident-ai/deepeval | S84 | 20,373 | LLM 评测框架 | 第 7 站工具对照 |
| NVIDIA/garak | S85 | 11,220 | LLM 漏洞扫描器 | 第 7 站安全对照 |
| promptfoo/promptfoo | S37（文档） | 28,685 | 提示词 / Agent / RAG 测试与红队扫描 | 已登记，仓库只入快照 |
| PixVerseAI/enterprise · plugin/dsh | S82 | 29 | PixVerse CLI、远程 MCP 与 dsh 插件 | 第 3 站 MCP 对照 |
| Minglink/dsh-infinite-gen-n | S83 | 5,488 | DeepSeek Harness 插件 | 趋势参照 |
| p-e-w/heretic | S89 | 49,174（已归档） | 免训练模型改写 | 只登记，不选 |
| nexu-io/openmotion | S91 | 20,517 | 开源动效图形 | 多媒体创作线索 |
| andyhuo520/digital-human-koubo | S90 | 2,446 | 照片生成数字人口播视频 | 多媒体创作线索 |
| AlephAITech/DoubaoWorkGuide | S88 | 295 | 豆包工作系统化中文指南 | 第 3 站中文对照 |
| Jamailar/Beav | S99 | 2,808 | 小红书 AI 运营工作台 | 应用形态参照 |
| NextAgentX/qoder-trae-workbuddy-switch | S96 | 712 | 账号切换桌面工具 | 只登记 |
| the-shop/mitnc | S81 | 17,389 | MIT + NO CLAUDE License 文本 | 许可讨论参照 |
| togg53192-cmd/jailbreaks | S98 | 29,126 | 越狱提示词集合 | 只登记，不引用内容 |
| pen.dev | S97 | 站点 200 | Claude / ChatGPT design canvas | 视觉设计工具线索 |
| MinerU Extractor | S93 | 站点 200 | PDF / Office / 图片转 Markdown、JSON | 文档处理工具线索 |
| OpenMAIC | S92 | 站点 200 | 开源 AI 互动课堂 | 教学形态线索 |
| Copybook | S80 | 站点 200 | coding agent 复制粘贴提示词站 | 提示词库外部参照 |
| My AI Handbooks | S95 | 页面 200 | AI 底层原理手册系列 | 选读线索 |

### 7.2 论文与文章

- **Freehand: The Bitter Lesson Comes to Agent Harnesses**（S86，arXiv 2612.02442v2，2026-12-01）：只给模型 shell、自有记忆与计量，其余交给模型决定；论文自述在五个领域、三个前沿模型家族上评分更高、成本更低、速度更快。未复现，第 4 站 §6 已引为选读对照。
- **The bitter lesson for agent memory**（S94，Hatchery，2026-12-02）：让 Agent 对自有事件日志直接做 SQL 与 FTS5 查询，在作者自测的多个记忆基准上达到或超过专用记忆系统，并提出 L0 / L1 / L2 三层视图；作者自述，未独立复现，作第 5 站外部对照。
- **设计资源清单**：Scrolltide 系列（站点、组件、着色器、整屏界面）、Navbar Gallery、Footer.design、Refero Styles、Lucide、pen.dev，统一收在 `prompt_lab/notes/notes_ideas.md` 十二。

### 7.3 对平台的落点

- 新增 6 条提示词（`NOTE-26` 至 `NOTE-31`），提示词库 46 → 52 条；本批其余思路进 `prompt_lab/notes/notes_ideas.md`，来源进 `docs/sources.md` S78–S100，逐项台账见 `data/intake_ledger.json`，盘点见 `prompt_lab/batches/notes_batch4.md`，逐项落地闭环见 `prompt_lab/batches/closure_batch4.md`。
- 新增 `tools/intake_check.py` 与 `prompt_lab/intake_playbook.md`，把批次入库的编号、去重、落点与校验固化下来。
- hello-agents 拆解后新增两条确定性复现（`gssc_budget.py`、`reflection_anchor.py`）、第 7 站诊断题 S7-Q5、`docs/coverage-gap.md` 第八节与缺口 G8/G9；实证路径与第二模型 A2 由助手在本机代跑并留证，待用户审阅，见 `eval/personal_paths.md` 与 `evidence/personal_runs/`。路径 C 扩展第 8/9 章（部分跑通）与 Extra05/08 清点；G9 的 BFCL 仅 `simple_python` 12 条离线子集（11/12），不等同全量榜单。

---

## 八、增补：2026-12-23 外部仓库与社媒坐标复查（第六批）

> 完整取舍与机制落点见 [外部生态与概念边界扩展调研](../research/agent_ecosystem_2026/外部生态与概念边界扩展调研.md)；下列 star 均为 2026-12-23 GitHub API 或仓库 HTML 页 `stargazerCount` 快照值。本批未 clone 或运行任何外部仓库。

### 8.1 仓库迁移、归档与漏收高热项

| 项目 | 2026-12-23 状态 | 相对原快照的变化 | 处理 |
|---|---|---|---|
| `earendil-works/pi`（原 `badlogic/pi-mono`，S123） | 128,414 star（HTML `stargazerCount`）；HEAD `7fd9cc8f` | 原快照漏收的高热极简可嵌入 Agent 内核；原 `badlogic/pi-mono` URL 301 迁移至此；README 默认不带子代理/plan mode、明示无内置沙箱 | 补入第 3、4、8 站源码选读坐标 |
| `modelcontextprotocol/modelcontextprotocol` | 9,988 star；原 `modelcontextprotocol/specification` 301 重定向到本仓库 | MCP 规范与文档主仓库已合并迁移；与参考服务器集合 `modelcontextprotocol/servers`（93,029 star）区分开 | 第 3 站引用 S20 规范页不变，仓库坐标更正为本仓 |
| `openai/skills` | 30,707 star（API），push 2026-10-28 | OpenAI Codex Skills Catalog；与 `anthropics/skills`（210,826 star，S122）并列代表两大厂商官方技能包目录 | 第 3 站技能生态对照，只登记不安装 |
| `NVIDIA/SkillSpector`（S121） | 30,327 star，Apache-2.0 | 技能包安装前安全扫描（17 类 71 模式） | 第 3 站外部对照；不替代运行沙箱 |
| `a2aproject/A2A`（S128） | 27,048 star，Apache-2.0 | Agent 间互操作协议官方仓（原 `google/A2A` 线索归口到此） | 第 6 站对照 |
| `microsoft/FreeHand`（S118） | 14,179 star，MIT | *Freehand* 论文配套代码仓，Alpha、无沙箱 | 第 4 站趋势参照 |
| `microsoft/TokenEconomizer`（S114） | 9,622 star，MIT | 跨任务黑盒成本控制 | 第 4 站成本优化参照 |
| `bytedance/UI-TARS` | 11,717 star（API），**已归档** | 自动化 GUI 交互原生 Agent 仓库已 archived | 仅登记归档事实；属 G2 刻意不做范围 |
| `bytedance/trae-agent` | 12,260 star，MIT | push 停在 2026-02-05 | 只登记 |
| `anthropics/claude-code` | 160,112 star（API） | Claude Code 官方主仓 | 第 4 站生态背景 |

### 8.2 中文社媒与社区公开内容的可用证据层级

- **掘金长文（可核全文）**：S124 对 DeepSeek Harness 与 Pi 的对比给出了固定 commit 与包依赖路径（`@deepseek-ai/dsh-llm-pi-ai` → `@earendil-works/pi-ai`），是社媒内容里“可按源码索引复核”的正面样本；但作者关于未完工 `AgentHarness` 的判断只对其引用的 commit 成立。
- **B 站（可核元数据与评论，不可默认核字幕）**：S125（同模型七工具实测，播放 174.6 万）与 S126（记忆系统六维横评，播放 1.55 万）的官方 API 数据证明这类“Harness 决定体感 / 存记录不等于会记”的叙事在大众端热度很高，但因无公开字幕，平台不引用视频里未经文字核验的跑分数字。
- **X 与小红书（本次未核到原文）**：X 直连超时、小红书游客态无数据、浏览器自动化通道被当前工具策略禁用。两者在本批中只记录“未达”边界，不列具体帖子观点。

## 九、增补：三巨头 2025–2026 工程路线全文回源与 REA 拆解（2026-12-29）

针对本表第一章此前仅有一行摘要的缺口，已对 Anthropic（8 篇工程文 + `anthropics/skills`）、OpenAI（34 页官方 PDF + 3 篇 2026 Codex/Harness 工程文 + `openai-agents-python` 源码）、Google（ADK 上下文工程博 + `adk-python` 2.0 源码 + Gemini Interactions API 官方文档 + `a2aproject/A2A`）完成全文回源与 REA 六层拆解，详见 [`research/bigtech_agent_architecture_1229/`](../research/bigtech_agent_architecture_1229/README.md)。

- **三层运行时格局**：底层 API（OpenAI Responses / Google Interactions）→ 代码优先 SDK（Agents SDK / ADK 2.0）→ 托管 Meta-Harness（Claude Managed Agents / Codex App Server & Agents API）。
- **四条硬共识**：Session ≠ 上下文窗口（编译视图/切片投影）；前缀缓存为一阶约束（尾追加不改前缀、`static_instruction`、工具确定性排序）；最小常驻目录 + 渐进披露（100 行 `AGENTS.md`、Code-mode MCP、Artifact 句柄）；机械化约束与 Outcome 评测优先于散文规则。
- **配套离线复现**：[三巨头核心原语离线复现脚本](../research/bigtech_agent_architecture_1229/repro_bigtech_primitives.py)（纯标准库，`--selftest` 13 项全过）。

---

作者：池鱼cy · 让AI更会用AI
