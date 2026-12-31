# 来源清单

证据标签沿用参考项目的证据分级：`【文】`原文、`【推】`推断、`【验】`实测、`【缺】`未核实

规则：每条机制至少一个一手来源 + 一个可运行复现或真实 trace；调研文档只作导航与补充，引用前回到原始出处或 `REF:` 仓库行号复核；核不到的编号不写。所有 arXiv 版本号与 BM25 DOI 均经 arXiv 页面/API 或 Crossref API 复核，工程文档与规范 URL 逐条核对。

## 一、一手论文

| ID | 篇目 | 版本 / 标识 | 层 | 用途 |
|---|---|---|---|---|
| S01 | Yao et al., *ReAct: Synergizing Reasoning and Acting in Language Models* | arXiv:2210.03629v3 | 稳定 | ReAct 交替推理与行动；第 4 站 |
| S02 | Schick et al., *Toolformer: Language Models Can Teach Themselves to Use Tools* | arXiv:2302.04761v1 | 稳定 | 模型学习调用 API 与何时调用；第 3 站 |
| S03 | Shinn et al., *Reflexion: Language Agents with Verbal Reinforcement Learning* | arXiv:2303.11366v4 | 稳定 | 语言反馈/反思记忆；第 4 站 |
| S04 | Park et al., *Generative Agents: Interactive Simulacra of Human Behavior* | arXiv:2304.03442v2 | 稳定 | 记忆流、反思与规划；第 5 站 |
| S05 | Packer et al., *MemGPT: Towards LLMs as Operating Systems* | arXiv:2310.08560v2 | 稳定 | 分层记忆与上下文管理；第 2、5 站 |
| S06 | Wang et al., *Voyager: An Open-Ended Embodied Agent with Large Language Models* | arXiv:2305.16291v2 | 稳定 | 技能库、迭代提示与自验证；第 4、5 站 |
| S07 | Wu et al., *AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation* | arXiv:2308.08155v2 | 稳定 | 可对话多 Agent；第 6 站 |
| S08 | Hong et al., *MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework* | arXiv:2308.00352v7 | 稳定 | 角色分工与标准作业流程；第 6 站 |
| S09 | Lewis et al., *Retrieval-Augmented Generation for Knowledge-Intensive NLP Tasks* | arXiv:2005.11401v4 | 稳定 | RAG 参数记忆 + 非参数检索；第 2 站 |
| S10 | Robertson & Zaragoza, *The Probabilistic Relevance Framework: BM25 and Beyond* | DOI:10.1561/1500000019 | 稳定 | BM25 概率相关性框架；第 2 站 |
| S11 | Jimenez et al., *SWE-bench: Can Language Models Resolve Real-World GitHub Issues?* | arXiv:2310.06770v3 | 稳定 | 真实工程任务、测试验证；第 7、9 站 |
| S12 | Yao et al., *τ-bench: A Benchmark for Tool-Agent-User Interaction in Real-World Domains* | arXiv:2406.12045v1 | 稳定 | 多轮人机工具交互、`pass^k`；第 7 站 |
| S13 | Mialon et al., *GAIA: a benchmark for General AI Assistants* | arXiv:2311.12983v1 | 稳定 | 现实问题与工具使用评测；第 7 站 |
| S14 | Liu et al., *AgentBench: Evaluating LLMs as Agents* | arXiv:2308.03688v3 | 稳定 | 多环境 Agent 评测；第 7 站 |
| S15 | Zhou et al., *WebArena: A Realistic Web Environment for Building Autonomous Agents* | arXiv:2307.13854v4 | 稳定 | 可执行真实 Web 环境评测；第 7 站 |
| S26 | Vaswani et al., *Attention Is All You Need* | arXiv:1706.03762v7 | 稳定 | 只用于解释注意力与上下文窗口边界；第 0 站 |
| S27 | Zhu et al., *PromptRobust: Towards Evaluating the Robustness of Large Language Models on Adversarial Prompts*（早期以 PromptBench 名称出现） | arXiv:2306.04528v5 | 稳定 | 对抗提示下的鲁棒性评测；`prompt_lab/benchmarks.md`、第 1 站 |
| S28 | Sclar et al., *Quantifying Language Models' Sensitivity to Spurious Features in Prompt Design or: How I Learned to start Worrying about Prompt Formatting* | arXiv:2310.11324v1 | 稳定 | 提示格式敏感性；冻结模板与格式单因子对照；`prompt_lab/`、第 1 站 |
| S29 | Zheng et al., *Judging LLM-as-a-Judge with MT-Bench and Chatbot Arena* | arXiv:2306.05685v4 | 稳定 | LLM 裁判、位置/长度/自我偏好偏差；`prompt_lab/rubric.md` |
| S30 | Liu et al., *G-Eval: NLG Evaluation using GPT-4 with Better Human Alignment* | arXiv:2303.16634v3 | 稳定 | CoT + 表单式 rubric 的评测评测方法；`prompt_lab/rubric.md` |
| S31 | Liang et al., *Holistic Evaluation of Language Models* | arXiv:2211.09110v2 | 稳定 | 多场景多指标评测框架；`prompt_lab/benchmarks.md` |
| S32 | Zhou et al., *Large Language Models Are Human-Level Prompt Engineers*（APE） | arXiv:2211.01910v2 | 稳定 | 自动生成与选择提示词；`prompt_lab/benchmarks.md` |
| S33 | Yang et al., *Large Language Models as Optimizers*（OPRO） | arXiv:2309.03409v3 | 稳定 | LLM 作为优化器迭代候选；`prompt_lab/benchmarks.md` |
| S34 | Pryzant et al., *Automatic Prompt Optimization with "Gradient Descent" and Beam Search*（ProTeGi） | arXiv:2305.03495v2 | 稳定 | 自然语言反馈 + 束搜索改提示；`prompt_lab/benchmarks.md` |
| S35 | Khattab et al., *DSPy: Compiling Declarative Language Model Calls into Self-Improving Pipelines* | arXiv:2310.03714v1 | 稳定 | 用指标编译管线；提示词与程序契约分工；`prompt_lab/benchmarks.md` |
| S36 | Wang et al., *PromptAgent: Strategic Planning with Language Models Enables Expert-level Prompt Optimization* | arXiv:2310.16427v2 | 稳定 | 策略规划与树搜索做提示优化；`prompt_lab/benchmarks.md` |

## 二、工程文档、官方规范与框架固定版本

| ID | 材料 | 版本 / 锚点 | 层 | 用途 |
|---|---|---|---|---|
| S16 | Anthropic, *Building effective agents* | https://www.anthropic.com/engineering/building-effective-agents | 易变（工程文章） | workflow vs agent、工具与评估建议；0、1、3、4、6、8 站 |
| S17 | Anthropic, *Effective context engineering for AI agents* | https://www.anthropic.com/engineering/effective-context-engineering-for-ai-agents | 易变（工程文章） | 上下文预算、注意力与压缩；0、2、4、8 站 |
| S18 | OpenAI, *A practical guide to building agents* | https://cdn.openai.com/business-guides-and-resources/a-practical-guide-to-building-agents.pdf | 易变（PDF 无版本号） | 单/多 Agent、护栏与编排；0、4、6、8 站 |
| S19 | OpenAI, *Function calling* 指南 | https://platform.openai.com/docs/guides/function-calling | 易变（living doc） | 工具 schema、参数与工具结果回传；1、3 站 |
| S20 | Model Context Protocol Specification | https://modelcontextprotocol.io/specification/2026-07-28 | 易变（按规范日期锚定） | JSON-RPC 2.0、tools/resources/prompts、安全原则；第 3 站 |
| S21 | Hugging Face Agents Course | https://huggingface.co/learn/agents-course/unit0/introduction | 易变（在线课程） | 覆盖差距检查；`docs/coverage-gap.md` |
| S22 | LangGraph 官方文档 Overview | https://docs.langchain.com/oss/python/langgraph/overview | 易变（living doc） | 状态图、持久化与 human-in-the-loop；第 8 站 |
| S23 | smolagents 官方文档 | https://huggingface.co/docs/smolagents/index | 易变（living doc） | CodeAgent / ToolCallingAgent 与工具；第 8 站 |
| S24 | smolagents `v1.26.1` 源码 | commit `8c31c0f02d0872039df52edfb39f54badbc5a2d7`；`src/smolagents/agents.py:540-611,772-820,1276-1359` | 易变（固定 commit） | 多步循环、工具执行与错误分支；第 8 站 |
| S25 | LangGraph `1.2.25` 源码 | PyPI wheel `langgraph==1.2.25`；安装后 `langgraph/pregel/_loop.py:670`（`PregelLoop.tick`）、`langgraph/pregel/main.py:3083,3554`（主循环调用 `loop.tick`） | 易变（固定版本） | Pregel `tick` 与图执行循环；第 8 站 |
| S37 | promptfoo 官方文档 | https://www.promptfoo.dev/docs/（living doc） | 易变（在线文档） | 提示词/模型矩阵测试、断言与 CI 的工程参考；`prompt_lab/benchmarks.md` |
| S38 | Anthropic, *Writing effective tools for agents* | https://www.anthropic.com/research/writing-tools-for-agents（2025-09-11） | 易变（工程文章） | 面向模型的工具描述、参数与返回设计；`docs/external_landscape.md`、第 3 站外部对照 |
| S39 | Anthropic, *Effective harnesses for long-running agents* | https://www.anthropic.com/engineering/effective-harnesses-for-long-running-agents（2025-11-26） | 易变（工程文章） | Initializer / Coding 双会话、进度文件与干净状态；`docs/external_landscape.md`、第 4、5 站外部对照 |
| S40 | Anthropic, *Agent Skills*（原路径 `/news/agent-skills` 已 404，2026-12-22 改为 `/news/skills`） | https://www.anthropic.com/news/skills（2025-10-16，页面注明 2025-12-18 更新） | 易变（产品公告） | 技能包与按需加载；第 3 站 CLI / MCP / SKILL 三层外部佐证 |
| S41 | OpenAI Agents SDK 文档 | https://openai.github.io/openai-agents-python/ | 易变（living doc） | agent、handoff、guardrail、session 等原语；第 8 站框架对照 |
| S42 | OpenAI Academy | https://academy.openai.com | 易变（在线学习站） | AI Foundations、Agents and Workflows 等课程入口；`docs/external_landscape.md` |
| S43 | Google & Kaggle, *5-Day AI Agents Intensive* | https://www.kaggle.com/learn-guide/5-day-agents | 易变（在线课程） | 5 天白皮书 + 代码实验；`docs/external_landscape.md`、`docs/coverage-gap.md` |
| S44 | Google, Agent Development Kit（ADK） | https://adk.dev ；codelab：https://codelabs.developers.google.com/build-ai-agent-google-adk | 易变（living doc） | 代码优先的 Agent 工具包；第 8 站生态坐标 |
| S45 | Microsoft, *AI Agents for Beginners* | https://microsoft.github.io/ai-agents-for-beginners/ | 易变（在线课程） | 18 课入门（含中文）；`docs/external_landscape.md`、`docs/coverage-gap.md` |
| S46 | Microsoft Learn, Foundry Agent Service overview | https://learn.microsoft.com/azure/foundry/agents/overview | 易变（living doc） | 托管 Agent 服务与部署；属于平台不覆盖的生产层 |
| S47 | Microsoft Agent Framework 仓库 | https://github.com/microsoft/agent-framework | 易变（仓库） | 微软开源 Agent 框架；第 8 站线索 |
| S48 | 阿里云百炼 Managed Agents 文档 | https://help.aliyun.com/zh/model-studio/managed-agents-agent-definition | 易变（云文档） | 托管式 Agent 定义；`docs/external_landscape.md` |
| S49 | 阿里云 AgentLoop 文档 | https://help.aliyun.com/zh/document_detail/3033860.html | 易变（云文档） | 平台化 Agent 循环；第 4 站外部对照 |
| S50 | 阿里云, *From Agent Framework to Agent Harness*（AgentScope 2.0） | https://www.alibabacloud.com/blog/from-agent-framework-to-agent-harness-a-new-positioning-for-the-open-source-agentscope-project_603759 | 易变（官方博客） | AgentScope 重新定位为 Agent Harness；第 4、8 站外部对照 |
| S51 | 腾讯轻量云 LoopForge 开源（InfoQ） | https://www.infoq.cn/article/QGaIWSgd9uwx2WGw0yFv ；腾讯新闻：http://news.qq.com/rain/a/20261117A0AQ0O00 | 易变（报道） | 自托管 coding-agent 交付工作流、人工审批门与 RSI；第 4、6、9 站外部案例 |
| S52 | 腾讯云 ADP, *Agent Harness 工程设计实践* | https://adp.tencent.com/zh/blog/agent-harness-engineering-adp-practice | 易变（官方博客） | 生产场景的 Harness 约束与交付设计；第 4、7 站外部案例 |
| S53 | 腾讯 CodeBuddy Code 文档：子代理 | https://www.codebuddy.ai/docs/cli/sub-agents | 易变（living doc） | 子代理拆分与上下文隔离；第 6 站产品化例子 |
| S54 | 字节 Coze 文档：Vibe Coding Agent | https://docs.coze.cn/guides/vibe_coding_agent | 易变（living doc） | 可视化搭 Agent 与岗位化工作流；第 8、9 站生态坐标 |
| S55 | 美团技术团队, *用 Agent 评测思路管理 AI Coding* | https://tech.meituan.com/2026/05/07/Agent-AI-Coding.html | 易变（技术博客） | 评测集、过程证据与门禁；第 7、9 站工业佐证 |
| S56 | 美团技术团队, *LongCat 2.5* | https://tech.meituan.com/2026/11/02/Meituan-LongCat-2.5.html | 易变（技术博客） | 模型侧发布；第 8 站背景 |
| S57 | DeepSeek Harness | https://deepseek.com/en/harness ；https://github.com/deepseek-ai/deepseek-harness | 易变（产品页 + 仓库） | 插件化 Agent Harness；第 4 站趋势参照 |
| S58 | Kimi, Agent Harness 资源页 | https://www.kimi.ai/resources/agent-harness | 易变（官方资源页） | Harness 开源项目盘点与选型导航；第 4、8 站二手导航 |
| S59 | 中国信通院, *驾驭工程：赋能智能原生软件工程研究报告（2026 年）* | http://www.caict.ac.cn/kxyj/qwfb/ztbg/202609/P020261116420130077369.pdf | 易变（研究报告） | 驾驭工程定义、六大设计原则、L1–L5 成熟度；`docs/external_landscape.md` |
| S60 | DAIR.AI, *Prompt Engineering Guide* | https://www.promptingguide.ai/ | 易变（在线指南） | 提示工程、上下文工程、RAG、Agent 选读；`docs/external_landscape.md` |
| S61 | HumanLayer, *12-factor-agents* | https://github.com/humanlayer/12-factor-agents | 易变（仓库，2025-09 后未更新） | 生产 Agent 的 12 条原则；`docs/external_landscape.md` |
| S62 | Datawhale, *LLM Universe* | https://datawhalechina.github.io/llm-universe/ | 易变（在线教程） | 中文 LLM 应用开发教程；`docs/external_landscape.md` |
| S63 | 阿里云博客, 约束基础设施（Harness = 约束定义 + 输出校验 + 反馈闭环） | https://www.alibabacloud.com/blog/603305 | 易变（官方博客） | 与平台 Harness 层、第 7 站输出校验同口径；`docs/external_landscape.md` |
| S64 | Gloaguen 等, *Evaluating AGENTS.md*（arXiv 2602.11988v3） | https://arxiv.org/abs/2602.11988 | 预印本（2026-09-29 v3） | 上下文文件无普遍提分、推理成本 +20% 的对照研究；`research/agent_surface_and_rea/` |
| S65 | AI Engineer, *All Code Is Slop (Except Mine) — Lauren Tan, SpaceXSI* 演讲页 | https://ai.engineer/code/2026/talks/lauren-tan | 易变（会议演讲页） | 信任倒金字塔、把纠错落进 lint 与测试；`research/agent_surface_and_rea/` |
| S66 | Sulat News, *Grok Bot team shipped 11,000 pull requests in a month, Lauren Tan says* | https://news.sulat.com/2026/11/16/lauren-tan-ai-engineer-talk/ | 易变（新闻报道） | 11,000 PR / 0.5% 回退率，团队自报；`research/agent_surface_and_rea/` |
| S67 | dosi.dev, *poteto 智能体文本负债与消融提示词*（原文与回复整理） | https://dosi.dev/poteto-agent-text-liability-ablation-prompt/ | 易变（个人整理） | 四步审计提示词原文、执行结果与误伤案例；`research/agent_surface_and_rea/` |
| S68 | cursor/plugins, pstack `no-prose` SKILL.md | https://github.com/cursor/plugins/blob/main/pstack/skills/no-prose/SKILL.md | 易变（仓库文件） | `/no-prose` 四条护栏与 `disable-model-invocation`；`research/agent_surface_and_rea/` |
| S69 | poteto.fyi, Lauren Tan Agent 工程与提示词资料站 | https://poteto.fyi/ | 易变（个人资料站） | 提示词、访谈与 pstack 索引；`research/agent_surface_and_rea/` |
| S70 | morluto/rea（Reverse Engineer Anything） | https://github.com/morluto/rea | 易变（开源仓库） | REA 逆向拆解工具的对象与方法；`research/agent_surface_and_rea/` |
| S71 | 腾讯新闻, *全网疯传！Grok 一姐教你如何月提交 3000 个 PR* | https://news.qq.com/rain/a/20261121A0CEZ400 | 易变（中文报道） | 演讲内容的中文整理与信任倒金字塔同口径；`research/agent_surface_and_rea/` |
| S72 | Bilibili, *【中英双语】poteto：别再加规则了，把 Agent 的错误堵进代码里* | https://www.bilibili.com/video/BV1qtWC6jE2e/ | 易变（转载视频） | 演讲录像与章节时间戳；`research/agent_surface_and_rea/` |
| S73 | cursor/plugins PR #1422（pstack `/no-prose`） | https://github.com/cursor/plugins/pull/1422 | 易变（Pull Request） | `/no-prose` 技能的提交记录；`research/agent_surface_and_rea/` |
| S74 | 36氪, *许愿式编程发布，谁说梁文锋不宠“小白”？* | https://36kr.com/p/4030781004502915 | 易变（科技媒体，2026-10-18） | 许愿式编程定义、与 Agent 的差别；`prompt_lab/notes/notes_ideas.md`、`prompt_lab/notes/synthesis.md` |
| S75 | 腾讯新闻, *从 Vibe Coding 到 Wish Coding，AI 编程迎来 C 端拐点* | http://news.qq.com/rain/a/20260420A05FZT00 | 易变（科技媒体，2026-04-20） | 蚂蚁灵光 Wish Coding（意图编程）；`prompt_lab/notes/notes_ideas.md` |
| S76 | 网易新闻, *DeepSeek 许愿式编程实测，普通人也能轻松造软件* | https://c.m.163.com/news/a/LAQCRF8L00019HUL.html | 易变（测评，2026-11-02） | 词源、盲盒式许愿与 94 项自动验收对照；`prompt_lab/notes/notes_ideas.md` |
| S77 | InfoQ 写作社区, *13 万 Star 的 Spec Kit……目标要可验收，不是许愿* | https://xie.infoq.cn/article/576781f5b30b30bc1920c6e60 | 易变（技术文章，2026-10-30） | Spec Coding / 目标模式与可验收愿望；`prompt_lab/notes/synthesis.md` |
| S78 | cloudspannerecosystem/spannercg（Spanner Code Graph） | https://github.com/cloudspannerecosystem/spannercg | 易变（开源仓库，快照 2026-12-21） | 给编码 Agent 的企业代码库上下文；532 star；`docs/external_landscape.md`、第 3 站外部对照 |
| S79 | datawhalechina/hello-agents | https://github.com/datawhalechina/hello-agents | 易变（开源教程，快照 2026-12-21；拆解固定 commit `8e7cfaac`） | 《从零开始构建智能体》中文教程；90,428 star；`docs/external_landscape.md`、`research/hello_agents/` 拆解、第 2–9 站外部对照 |
| S80 | Copybook | https://copybook.page/ | 易变（提示词站，快照 2026-12-21） | 面向 coding agent 的复制粘贴提示词与 skills；`prompt_lab/notes/notes_ideas.md` |
| S81 | the-shop/mitnc（MITNC-1.0） | https://github.com/the-shop/mitnc | 易变（开源许可文本，快照 2026-12-21） | MIT + NO CLAUDE License；17,389 star；`docs/external_landscape.md` |
| S82 | PixVerseAI/enterprise · plugin/dsh | https://github.com/PixVerseAI/enterprise/tree/main/plugin/dsh | 易变（开源仓库，快照 2026-12-21） | PixVerse CLI / 远程 MCP / dsh 插件；`docs/external_landscape.md`、第 3 站 MCP 对照 |
| S83 | Minglink/dsh-infinite-gen-n | https://github.com/Minglink/dsh-infinite-gen-n | 易变（开源仓库，快照 2026-12-21） | DeepSeek Harness 插件；5,488 star；`docs/external_landscape.md` |
| S84 | confident-ai/deepeval | https://github.com/confident-ai/deepeval | 易变（开源仓库，快照 2026-12-21） | LLM 评测框架；20,373 star；`docs/external_landscape.md`、第 7 站工具对照 |
| S85 | NVIDIA/garak | https://github.com/NVIDIA/garak | 易变（开源仓库，快照 2026-12-21） | LLM 漏洞扫描器；11,220 star；`docs/external_landscape.md`、第 7 站安全对照 |
| S86 | *Freehand: The Bitter Lesson Comes to Agent Harnesses*（arXiv 2612.02442v2） | https://arxiv.org/abs/2612.02442 | 预印本（2026-12-01 v2） | 只给 shell、自有记忆与计量的通用 harness；`docs/external_landscape.md`、第 4 站外部对照 |
| S87 | f/prompts.chat | https://github.com/f/prompts.chat | 易变（开源仓库，快照 2026-12-21） | 原 Awesome ChatGPT Prompts；180,460 star；`docs/external_landscape.md` |
| S88 | AlephAITech/DoubaoWorkGuide | https://github.com/AlephAITech/DoubaoWorkGuide | 易变（开源仓库，快照 2026-12-21） | 豆包工作系统化中文指南；`docs/external_landscape.md`、第 3 站中文对照 |
| S89 | p-e-w/heretic | https://github.com/p-e-w/heretic | 易变（开源仓库，已归档，快照 2026-12-21） | 免训练模型改写；49,174 star；`docs/external_landscape.md` |
| S90 | andyhuo520/digital-human-koubo | https://github.com/andyhuo520/digital-human-koubo | 易变（开源仓库，快照 2026-12-21） | 照片生成数字人口播视频；2,446 star；`docs/external_landscape.md` |
| S91 | nexu-io/openmotion | https://github.com/nexu-io/openmotion | 易变（开源仓库，快照 2026-12-21） | 开源动效图形；20,517 star；`docs/external_landscape.md` |
| S92 | OpenMAIC | https://open.maic.chat/tagi | 易变（在线课程，快照 2026-12-21） | 开源 AI 互动课堂；`docs/external_landscape.md` |
| S93 | MinerU 在线文档解析 | https://mineru.net/OpenSourceTools/Extractor | 易变（在线工具，快照 2026-12-21） | PDF / Office / 图片转 Markdown / JSON；`docs/external_landscape.md` |
| S94 | Arjun Kumar, *The bitter lesson for agent memory*（Hatchery） | https://hatchery.build/blog/the-bitter-lesson-for-agent-memory（2026-12-02） | 易变（博客，快照 2026-12-21） | 事件日志 + SQL/FTS5 让 Agent 自查记忆；`prompt_lab/notes/notes_ideas.md`、第 5 站外部对照 |
| S95 | Tech with Mak, *My AI Handbooks* | https://thecuriousmak.substack.com/p/my-ai-handbooks | 易变（Substack，发布日期未知） | AI 底层原理手册系列；`docs/external_landscape.md` |
| S96 | NextAgentX/qoder-trae-workbuddy-switch | https://github.com/NextAgentX/qoder-trae-workbuddy-switch | 易变（开源仓库，快照 2026-12-21） | 账号切换桌面工具；712 star；`docs/external_landscape.md` |
| S97 | pen.dev | https://www.pen.dev/ | 易变（在线产品，快照 2026-12-21） | Claude / ChatGPT design canvas；`docs/external_landscape.md`、`prompt_lab/notes/notes_ideas.md` |
| S98 | togg53192-cmd/jailbreaks | https://github.com/togg53192-cmd/jailbreaks | 易变（开源仓库，快照 2026-12-21） | 越狱提示词集合，只登记不引用内容；29,126 star；`docs/external_landscape.md` |
| S99 | Jamailar/Beav | https://github.com/Jamailar/Beav | 易变（开源仓库，快照 2026-12-21） | 小红书 AI 运营工作台；2,808 star；`docs/external_landscape.md` |
| S100 | jjyaoao/HelloAgents | https://github.com/jjyaoao/HelloAgents | 易变（开源仓库，快照 2026-12-21；HEAD `c597a7ca`） | hello-agents 配套的独立 Agent 框架包；Python；3,545 star，许可证 NOASSERTION；`research/hello_agents/` 与第 8 站只读参照 |

| S101 | microsoft/generative-ai-for-beginners | https://github.com/microsoft/generative-ai-for-beginners | 开源仓库，固定 commit `899f0de456385848e639b37ec639ad6ea097f97a`（2026-12-22 抓取） | 开源发布参考原型：README 徽章、CoC 约定、断链与防旧构建产物 CI、Action 固定 SHA、PR welcome；`docs/open_source_prototypes.md` |
| S102 | huggingface/agents-course | https://github.com/huggingface/agents-course | 开源仓库，固定 commit `cab39fb8dc2e9ea60fa356040c7e8f6e5bbd196a`（2026-12-22 抓取） | 课程型开源仓库许可证原型（Apache-2.0）；`docs/open_source_prototypes.md` |
| S103 | Contributor Covenant 2.1 中文官方文本 | https://www.contributor-covenant.org/zh-cn/version/2/1/code_of_conduct/code_of_conduct.md | 行为准则规范文本（CC BY-SA 4.0，2026-12-22 抓取） | `.github/CODE_OF_CONDUCT.md` 正文原型；`docs/open_source_prototypes.md` |
| S104 | citation-file-format 官方 JSON Schema | https://raw.githubusercontent.com/citation-file-format/citation-file-format/5782ad497a1ccdbff78c3ef03cd27841017095a7/schema.json | 引用元数据规范 schema（commit `5782ad497a1ccdbff78c3ef03cd27841017095a7`） | 根目录 `CITATION.cff` 字段与许可证枚举校验；`docs/open_source_prototypes.md` |
| S105 | Creative Commons BY-NC-SA 4.0 法律文本与 GitHub `/licenses` 列表 | https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.txt 与 https://api.github.com/licenses | 许可证文本与 GitHub 原生识别集合（2026-12-22 实查） | 双许可证选型依据（GitHub 原生识别集合不含 `cc-by-nc-sa-4.0`）；`docs/open_source_prototypes.md` |
| S106 | datawhalechina/hello-agents 开源协议与第 7 章代码（见 S79） | https://github.com/datawhalechina/hello-agents/tree/8e7cfaac1449512e12d85d8bf10271bfa39a8b9e/code/chapter7 | 与 S79 同一固定 commit `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e` | 上游 CC BY-NC-SA 4.0 在 GitHub 显示 `Other` 的实证、第 9 站公开靶子 `my_calculator_tool.py` 原型；`docs/open_source_prototypes.md` |
| S107 | GitHub Docs：关于社区资料文件（Community Profile） | https://docs.github.com/zh/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-community-profile | 官方文档（2026-12-22 核对） | 社区文件位置约定（`.github/` 同样被识别）；`docs/open_source_prototypes.md` |
| S108 | Creative Commons BY 4.0 法律文本 | https://creativecommons.org/licenses/by/4.0/legalcode.txt | CC 官方许可证全文（CC BY 4.0，2026-12-22 抓取，396 行） | 根目录 `LICENSE-CONTENT`（讲义与文档 CC BY 4.0）；GitHub choosealicense 原生收录；`docs/open_source_prototypes.md` |
| S109 | Wang et al., *Remembering Is Not Being Right: Long-Horizon Agents Hold State but Do Not Check It* | arXiv:2612.11030v1 | 预印本 | keep/carry/decide/emit；压缩止漏动作但留错值，record 篡改 23/30 被照搬；第 2、5 站 |
| S110 | Woolford & Suzuki, *Wait… what was I doing? How Context Compaction Methods Shape a Coding Agent’s Task Continuity* | arXiv:2611.38421v2 | 预印本 | 决策的显式陈述与隐含后果；带原文+检索指引方向保持 24/35 vs 默认 13/35；第 2、4 站 |
| S111 | Zhao et al., *ClawShiftBench* | arXiv:2611.35510v1 | 预印本 | prompt 可见契约 vs 完整 harness 契约的模型排序反转与 regret；第 7 站 |
| S112 | Jia et al., *Mark Now, Sweep Later: Scheduling Context Edits under Prefix Caching in LLM Agents* | arXiv:2612.28038v1 | 预印本 | 缓存租金与清扫价（只算保留后缀）、LazySweep 盈亏平衡；第 2、4 站 |
| S113 | Li et al., *HaluMem*（EMNLP 2026） | arXiv:2511.03506v3；https://github.com/MemTensor/HaluMem | 正式发表 | 抽取/更新/问答三段幻觉与假记忆抵抗 FMR（代码仓 CC BY-NC-ND 不复制）；第 5 站 |
| S114 | Li et al., *TokenEconomizer* | arXiv:2610.22732v1；https://github.com/microsoft/TokenEconomizer | 预印本/MIT | 三类浪费：重复仓库操作、闲置 schema、失败循环；micro-skill 三次确认；第 4 站 |
| S115 | Andrew Ryan, *Lossless Is Not a Benchmark Score* | arXiv:2612.25039v1 | 预印本 | occurrence 契约（重放不增行、等文新 occurrence 不丢）与证据送达分离；第 5、7 站 |
| S116 | Chen et al., *Reference-Free Skill-Based Self-Evolution for Professional Work* | arXiv:2612.13587v1 | 预印本 | critique 定学什么、validation 定留什么；验证差会抹掉增益；第 4 站 |
| S117 | Kretschmar & Hagendorff, *Flag or Proceed* | arXiv:2612.18640v1 | 预印本 | 升沉通道决定静默收尾率；专用工具优于公告板（§4）；第 6、7 站 |
| S118 | Zeng et al., *Freehand: The Bitter Lesson Comes to Agent Harnesses* | arXiv:2612.02442v2；https://github.com/microsoft/FreeHand | 预印本/MIT | 预置流程对弱模型是拐杖、对前沿模型可能变牢笼；Alpha 无沙箱；第 4 站 |
| S119 | Zhai Wenjia, *Less Is More: Modern General Agent Paradigm* | arXiv:2612.24511v1 | 预印本 | 不可逆语义优先（不可逆性/恢复成本/依赖）；default-deny；第 4 站 |
| S120 | MCP *Security Best Practices* | https://modelcontextprotocol.io/specification/2026-07-28/basic/security_best_practices | 规范 2026-07-28 | Confused Deputy、禁 token 透传、句柄非能力、MCP 预同意、scope 最小权限；第 3 站 |
| S121 | NVIDIA/SkillSpector | https://github.com/NVIDIA/SkillSpector（commit `c41a67a6`，Apache-2.0） | 仓库快照 | 技能包安全扫描（17 类 71 模式）；自述 26.1% 漏洞率为作者口径；第 3 站 |
| S122 | anthropics/skills 与 Agent Skills 标准 | https://github.com/anthropics/skills（`c82f95bc`）；https://agentskills.io | 仓库快照 | docx/pdf/pptx/xlsx 为 Apache-2.0；快照 210,826 star；第 3 站 |
| S123 | earendil-works/pi（原 badlogic/pi-mono） | https://github.com/earendil-works/pi（HEAD `7fd9cc8f`） | 仓库快照 | 极简内核；默认无子代理/plan mode；无内置沙箱；128,414 star；第 3、4 站 |
| S124 | 掘金 · ikoala《同样叫 Harness，DeepSeek Harness 和 Pi 根本不在同一层》 | https://juejin.cn/post/7688805244534325263 | 社区文（全文核） | Turn/Step 同名不同义；Model-visible means logged；第 4 站社区对照 |
| S125 | B 站 · 三颗门牙X《为什么你的DeepSeek，和别人不一样？》 | https://bilibili.com/video/BV1btH36uEru | 视频（API 核） | 同模型七工具实测：view 1,745,982、like 37,365（无字幕，仅作热度佐证）；第 4 站 |
| S126 | B 站 · 小行星AI观测站《8 个 AI 记忆系统从夯到拉》 | https://bilibili.com/video/BV1hitC61ELN | 视频（API 核） | 六维度横评 8 记忆系统（view 15,478、like 215），未独立复现；第 5 站社区对照 |
| S127 | Ikalus1988/MisakaNet | https://github.com/Ikalus1988/MisakaNet（`10c69732`，Apache-2.0） | 仓库快照 | 失败记忆证据分级 E0→E1 reviewed→E2 reproduced→E3 CI→E4 复用；第 5 站 |
| S128 | a2aproject/A2A | https://github.com/a2aproject/A2A（`bdd9c9ed`，Apache-2.0） | 仓库快照 | opaque agent 间协议（Agent Card、JSON-RPC 2.0），互补 MCP；27,048 star；第 6 站 |
| S129 | Yichao 'Peak' Ji（Manus）, *Context Engineering for AI Agents: Lessons from Building Manus*（2025-07-18） | https://manus.im/blog/Context-Engineering-for-AI-Agents-Lessons-from-Building-Manus | 易变（工程文章） | 100:1 输入输出比、KV-cache 命中率与确定性 JSON 序列化、logits 掩码与 `browser_` 前缀 prefill、可恢复压缩、todo 重述、保留错误轮、反 few-shot 锁定；第 2、4 站 |
| S130 | Drew Breunig, *How Long Contexts Fail*（2025-06-22） | https://www.dbreunig.com/2025/06/22/how-contexts-fail-and-how-to-fix-them.html | 易变（个人技术博客） | 上下文中毒/分心/混淆/冲突四失效：Pokémon 超 100k token、Llama 8B 46 工具败而 19 工具成、分片提示 o3 98.1→64.1；第 2、3 站 |
| S131 | Drew Breunig, *How to Fix Your Context*（2025-06-26） | https://www.dbreunig.com/2025/06/26/how-to-fix-your-context.html | 易变（个人技术博客） | 修复六策：RAG、Tool Loadout（RAG MCP <30 工具最高 3 倍）、隔离、Provence 修剪、独立摘要阶段、think 工具卸载三场景；第 2、3 站 |
| S132 | LangChain Team, *Context Engineering*（2025-07-02） | https://www.langchain.com/blog/context-engineering-for-agents | 易变（工程文章） | 上下文三分（指令/知识/工具）与 Write-Select-Compress-Isolate 四策略；第 2 站 |
| S133 | Qizheng Zhang 等（Stanford / UC Berkeley / SambaNova）, *Agentic Context Engineering: Evolving Contexts for Self-Improving Language Models* | arXiv:2510.04618v3；https://arxiv.org/html/2510.04618v3 | 预印本 | ACE：简洁性偏差与上下文坍缩、Generator-Reflector-Curator、带计数器增量 delta 更新与 grow-and-refine；第 5、4 站 |
| S134 | Mirac Suzgun 等（Stanford）, *Dynamic Cheatsheet: Test-Time Learning with Adaptive Memory* | arXiv:2504.07952v1；https://arxiv.org/html/2504.07952v1 | 预印本 | 测试时自适应记忆小抄：累积记忆与选择性记忆两种模式，无 ground-truth 标签下的记忆生成与策展；第 5 站 |
| S135 | Harrison Chase（LangChain）, *Deep Agents* 与 DeepAgents 官方文档（2025-07-30 起） | https://www.langchain.com/blog/deep-agents；https://docs.langchain.com/oss/python/deepagents/context-engineering | 易变（工程文章/文档） | 四原语：详细提示、待办规划工具、虚拟文件系统卸载大工具结果、子代理任务隔离；第 4、2 站 |
| S136 | Walden Yan（Cognition）, *Don’t Build Multi-Agents*（2025-06-12） | https://cognition.com/blog/dont-build-multi-agents | 易变（工程文章） | 共享完整轨迹、行动承载隐式决策；Flappy Bird 案例、Edit Apply 模型失真、单线程+专用压缩模型；第 6、2 站 |
| S137 | Walden Yan（Cognition）, *Multi-Agents: What’s Actually Working*（2026-04-22） | https://cognition.com/blog/multi-agents-working | 易变（工程文章） | 写入单线程+贡献智力：零共享上下文代码评审、Smart Friend 向上咨询、map-reduce-and-manage 与三类通信失败；第 6、7 站 |
| S138 | Jediah Katz（Cursor）, *Dynamic context discovery*（2026-01-06） | https://cursor.com/blog/dynamic-context-discovery | 易变（工程文章） | 动态上下文发现五种文件化做法：大输出落盘先 tail、历史文件回查、技能发现、MCP 按服务器目录分组（-46.9% 总 token）、终端会话文件；第 2、3 站 |
| S139 | Anthropic, *Introducing advanced tool use on the Claude Developer Platform*（2025-11-24） | https://www.anthropic.com/research/advanced-tool-use | 易变（工程文章） | Tool Search Tool（`defer_loading`、正则/BM25、tool_reference 保缓存）、程序化工具调用 PTC、工具调用示例；第 3 站 |
| S140 | Anthropic, *Code execution with MCP: Building more efficient agents* | https://www.anthropic.com/research/code-execution-with-mcp | 易变（工程文章） | MCP 工具转代码模块按需加载、中间结果不出执行环境、沙箱内 PII 脱敏、状态文件化；第 3 站 |
| S141 | Cloudflare, *Code Mode: give agents an entire API in 1,000 tokens* | https://blog.cloudflare.com/code-mode-mcp/ | 易变（工程文章） | 用代码 API 替代全量工具 schema 压缩入口 token、类型定义与按需发现、沙箱执行；第 3 站 |
| S142 | Cloudflare, *Code Mode: The better way to use MCP* | https://blog.cloudflare.com/code-mode/ | 易变（工程文章） | 代码作为模型原生接口、MCP 到代码 SDK 转换与隔离执行考量；第 3 站 |
| S143 | Luca Beurer-Kellner 等, *Design Patterns for Securing LLM Agents against Prompt Injections*（含 Simon Willison 导读） | https://arxiv.org/abs/2506.08837；https://simonwillison.net/2025/Jun/13/prompt-injection-design-patterns/ | 预印本 / 工程博客（arXiv:2506.08837v3，2025-06） | 六种防注入架构模式（Action-Selector、Plan-Then-Execute、Map-Reduce、Dual LLM 符号引用、Code-Then-Execute、Context-Minimization）及效用/安全取舍；第 3 站 |
| S144 | Simon Willison, *The lethal trifecta for AI agents: private data, untrusted content, and external communication*（2025-06-16） | https://simonwillison.net/2025/Jun/16/the-lethal-trifecta/ | 易变（个人技术博客） | 致命三要素组合外泄链与切断任一要素的结构防护；第 3 站 |
| S145 | Edoardo Debenedetti 等（Google DeepMind 等）, *Defeating Prompt Injections by Design*（CaMeL） | arXiv:2503.18813v2；https://arxiv.org/html/2503.18813 | 预印本（2025-06-24 v2） | P-LLM/Q-LLM、受限 Python 解释器、来源与依赖标签（capability）与策略检查；AgentDojo 可证明安全 77% vs 无防御 84%；第 3 站 |
| S146 | Anthropic 官方文档, *Context editing* | https://platform.claude.com/docs/en/build-with-claude/context-editing | 易变（官方文档） | 服务端上下文编辑（`clear_tool_uses` 等按 token 阈值清理旧工具结果、保留工具调用记录）；第 2、4 站 |
| S147 | Anthropic 官方文档, *Memory tool* | https://platform.claude.com/docs/en/agents-and-tools/tool-use/memory-tool | 易变（官方文档） | 基于 `/memories` 文件路径的客户端记忆工具（view/create/str_replace/insert/delete 等）与上下文分离；第 5 站 |
| S148 | Anthropic 官方文档, *Compaction* | https://platform.claude.com/docs/en/build-with-claude/compaction | 易变（官方文档） | 服务端自动压缩触发阈值与摘要回注形态；第 2、4 站 |
| S149 | Ryan Lopopolo（OpenAI）, *Harness engineering: leveraging Codex in an agent-first world*（2026-02-11） | https://openai.com/index/harness-engineering/ | 易变（工程文章） | 约 100 行 AGENTS.md 地图、文档事实源树、机械分层与可修复 lint 报错、LogQL/PromQL 与 CDP 验证、熵垃圾回收；第 4、8 站 |
| S150 | Michael Bolin（OpenAI）, *Unrolling the Codex agent loop*（2026-01-23） | https://openai.com/index/unrolling-the-codex-agent-loop/ | 易变（工程文章） | Responses 循环与四类初始 input、无状态 ZDR 加密推理回传、三类前缀缓存破坏与尾部追加对策、`type=compaction` 密文块、MCP 不受 Codex 沙箱覆盖；第 3、4 站 |
| S151 | Mikaela Grace 等（Anthropic）, *Demystifying evals for AI agents*（2026-01-09） | https://www.anthropic.com/research/demystifying-evals-for-ai-agents | 易变（工程文章） | 三类 grader、能力评测 vs 回归评测、pass@k/pass^k 与多 trial、试验环境隔离、读轨迹调试评测、judge 校准；第 7 站 |
| S152 | Alistair Gray（Stripe）, *Minions: Stripe’s one-shot, end-to-end coding agents*（2026-02-09） | https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents | 易变（工程文章） | 一次性编码代理规模、预热 devbox、确定性预取上下文（MCP/Slack）、条件规则路由与 CI 反馈；第 3、4 站 |
| S153 | Alistair Gray（Stripe）, *Minions: Stripe’s one-shot, end-to-end coding agents—Part 2*（2026-02-19） | https://stripe.dev/blog/minions-stripes-one-shot-end-to-end-coding-agents-part-2 | 易变（工程文章） | Blueprint 确定性步骤与 LLM 步骤交替、Toolshed 工具治理、lint 门禁与两轮 CI 修复上限；第 4 站 |
| S154 | Armin Ronacher, *Tools: Code Is All You Need*（2025-07-03） | https://lucumr.pocoo.org/2025/7/3/tools/ | 易变（个人技术博客） | 代码作为工具输入的可组合性、MCP 上下文与组合开销；第 3 站 |
| S155 | Armin Ronacher, *Your MCP Doesn’t Need 30 Tools: It Needs Code*（2025-08-18） | https://lucumr.pocoo.org/2025/8/18/code-mcps/ | 易变（个人技术博客） | 单入口代码工具（ubertool）、CLI 组合的边界与安全风险；第 3 站 |
| S156 | Armin Ronacher, *Skills vs Dynamic MCP Loadouts*（2025-12-13） | https://lucumr.pocoo.org/2025/12/13/skills-vs-mcp/ | 易变（个人技术博客） | 技能摘要索引与动态 MCP 工具装配的取舍；第 3 站 |
| S157 | Armin Ronacher, *Agent Design Is Still Hard*（2025-11-21） | https://lucumr.pocoo.org/2025/11/21/agents-are-hard/ | 易变（个人技术博客） | 代理系统实际工程难点：环境、状态、工具与错误恢复而非单句提示；第 4、8 站 |
| S158 | Chip Huyen, *Agents*（《AI Engineering》章节公开版，2025-01-07） | https://huyenchip.com/2025/01/07/agents.html | 易变（个人技术博客） | 感知-行动定义、单步 95% 十步 60% 复合衰减、工具三分与消融裁剪、规划生成/验证/执行解耦、规划与工具失败分类；第 3、4 站 |
| S159 | Lilian Weng, *LLM Powered Autonomous Agents*（2023-06-23） | https://lilianweng.github.io/posts/2023-06-23-agent/ | 易变（个人技术博客） | Planning-Memory-Tool 三组件、CoT/ToT/LLM+P 分解、ReAct/Reflexion/CoH/AD 反思对比、记忆三阶段与 MIPS/ANN、HuggingGPT 四阶段与 ChemCrow 评测偏差；第 4、5 站 |
| S160 | Lilian Weng, *Reward Hacking in Reinforcement Learning*（2024-11-28） | https://lilianweng.github.io/posts/2024-11-28-reward-hacking/ | 易变（个人技术博客） | 奖励黑客：目标/环境失配与奖励篡改、规范博弈、古德哈特定律、CoastRunners 与 LLM 裁判被钻空子案例及缓解；第 6、7 站 |
| S161 | Hunter Lightman 等（OpenAI）, *Let’s Verify Step by Step* | arXiv:2305.20050v1；https://arxiv.org/abs/2305.20050 | 预印本（2023） | 过程监督 PRM vs 结果监督 ORM：MATH 代表子集 PRM 78.2%（另附 OpenAI 官方博客 https://openai.com/index/improving-mathematical-reasoning-with-process-supervision/）；第 4、7 站 |
| S162 | Shunyu Yao 等, *Tree of Thoughts: Deliberate Problem Solving with Large Language Models* | arXiv:2305.10601v2；https://arxiv.org/abs/2305.10601 | 预印本（v2，2023-12-03） | 思维树：多分支思考生成、BFS/DFS 搜索与状态评估；Game of 24 74% vs CoT 4%；第 4 站 |
| S163 | Denny Zhou 等, *Least-to-Most Prompting Enables Complex Reasoning in Large Language Models* | arXiv:2205.10625v3；https://arxiv.org/abs/2205.10625 | 预印本（v3，2023-04-16） | 先拆成由易到难子问题再顺序求解、后序复用前序答案；SCAN 14 示例 ≥99% vs CoT 16%；第 4 站 |
| S164 | Maciej Besta 等, *Graph of Thoughts: Solving Elaborate Problems with Large Language Models* | arXiv:2308.09687v4；https://arxiv.org/abs/2308.09687 | 预印本（v4，2024-02-06） | 思维图：思考顶点+依赖有向边、聚合/蒸馏/反馈环；排序质量较 ToT +62%、成本 >31% 下降；第 4 站 |
| S165 | Birgitta Böckeler（Thoughtworks / Martin Fowler 站）, *Context Engineering for Coding Agents*（2026-02-05） | https://martinfowler.com/articles/exploring-gen-ai/context-engineering-coding-agents.html | 易变（工程文章） | Instructions vs Guidance、LLM/人/宿主软件三加载主体、上下文接口、Claude Code 各配置对照与控制幻觉；第 1、2、3 站 |
| S166 | Hamel Husain, *Your AI Product Needs Evals*（2024-03-29） | https://hamel.dev/blog/posts/evals/ | 易变（个人技术博客） | 三级评测（单元断言/人+模型误差分析/A/B）、通用 5 分指标之弊、误差分析与合成数据起步；第 7 站 |
| S167 | Hamel Husain, *Using LLM-as-a-Judge For Evaluation: A Complete Guide*（2024-10-29） | https://hamel.dev/blog/posts/llm-judge/ | 易变（个人技术博客） | 批判影子法：领域专家写自由评语校准二元 judge、TPR/TNR（precision/recall）对齐而非裸 accuracy；第 7 站 |
| S168 | Hamel Husain、Shreya Shankar, *Why is “error analysis” so important in AI evals, and how is it performed?*（2025-06-27） | https://hamel.dev/blog/posts/evals-faq/why-is-error-analysis-so-important-in-llm-evals-and-how-is-it-performed.html | 易变（个人技术博客） | 开放编码与轴向编码做 trace 误差分析、错误分类法收敛与饱和标准；第 7 站 |
| S169 | Anthropic 官方文档, *Tool use with prompt caching* | https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-use-with-prompt-caching | 易变（官方文档） | `tools → system → messages` 缓存失效层级、每请求 4 断点上限、`defer_loading` 与 `tool_reference` 保缓存、服务端工具自动 5 分钟断点、保留思考块 400 规避；第 2、3 站 |
| S170 | Anthropic 官方文档, *Claude Code memory management* | https://code.claude.com/docs/en/memory | 易变（官方文档） | `CLAUDE.md` 用 `@path` 导入随引用文件展开、相对包含文件解析、递归最深 4 hops；第 1、2 站 |
| S171 | Anthropic 官方文档, *Tool search tool* | https://platform.claude.com/docs/en/agents-and-tools/tool-use/tool-search-tool | 易变（官方文档） | 正则最长 200 字符与 BM25 查询最长 500 字符、`tool_reference` 展开、搜索失败返回 200 包 `tool_search_tool_result` 错误体；第 3 站 |
| S172 | Anthropic 官方文档, *Programmatic tool calling* | https://platform.claude.com/docs/en/agents-and-tools/tool-use/programmatic-tool-calling | 易变（官方文档） | 75 工具基准省约 38% 输入 token、τ²-bench 串行单调用场景成本反增约 8%、10–49 工具定义典型省 20–40%、代码容器版本演进；第 3 站 |
| S173 | Hamel Husain, *A Field Guide to Rapidly Improving AI Products*（2025-03-24） | https://hamel.dev/blog/posts/field-guide/index.html | 易变（个人技术博客） | 误差分析与人工复核回路、含专家示例评语比不含评语一致率高 15%–20%（原文口径）的经验；第 7 站 |
| S174 | Hamel Husain 等, *What is the best approach for generating synthetic data?*（2025-06-01） | https://hamel.dev/blog/posts/evals-faq/what-is-the-best-approach-for-generating-synthetic-data.html | 易变（个人技术博客） | 功能/处境/角色三维，手写 20 元组两步扩写，只生成用户输入再真跑系统录轨迹；第 7 站 |
| S175 | Drew Breunig, *The State of Context Engineering*（AGNTCon 演讲修订稿，2026-10-24） | https://www.dbreunig.com/2026/10/24/the-state-of-context-engineering.html | 易变（个人技术博客） | 柠檬水/冰茶权重先验中毒、示例压倒指令（Do as I Say 转引）、600 技能启动事故、对抗权重与确定性代码、上下文惯性与 Memento 定时清窗、战略遗忘；第 1、2、4 站 |
| S176 | Anthropic, *How we built our multi-agent research system*（2025-06-13） | https://www.anthropic.com/engineering/multi-agent-research-system | 易变（工程文章） | Orchestrator-Worker +90.2%、BrowseComp 方差 token 解释 80%、~15× token（自报）；第 6 站 |
| S177 | Anthropic, *Scaling Managed Agents: Decoupling the brain from the hands*（2026-04-08） | https://www.anthropic.com/engineering/managed-agents | 易变（工程文章） | context anxiety → Opus 4.5 死重；Session/Harness/Sandbox 解耦、零凭证沙箱与 Vault、TTFT p50 −60%/p95 −90%（自报）；第 2、3、4、7 站 |
| S178 | [OI], *Unlocking the Codex harness: how we built the App Server*（2026-02-04） | https://openai.com/index/unlocking-the-codex-harness/ | 易变（工程文章） | MCP 承载 IDE diff/流式进度/双向审批暂停的局限；JSON-RPC lite 与 Thread/Turn/Item；第 3、4 站 |
| S179 | Google Developers Blog, *Architecting efficient context-aware multi-agent framework for production*（2025-12-04） | https://developers.googleblog.com/architecting-efficient-context-aware-multi-agent-framework-for-production/ | 易变（官方博客） | Context as Compiled View 四层、Flows/Processors、Narrative Casting、Artifact 句柄、双路记忆召回；第 2、5、6 站 |
| S180 | Google `adk-python` 源码（ADK 2.0） | https://github.com/google/adk-python （`src/google/adk/agents/base_agent.py`、`llm_agent.py`，2026-12-29 快照） | 易变（源码 main 快照） | `static_instruction` 禁 `{var}` 锁前缀、6 处回调短接、`include_contents`；第 2、6 站 |
| S181 | Gemini **Interactions API** 官方文档 | https://ai.google.dev/gemini-api/docs （Interactions API 条目经官方 `gemini-api-docs` 文档源核对） | 易变（living doc） | 2026-06 起默认接口；`previous_interaction_id`、远程环境、`requires_action`；第 8 站 |
| S182 | 机器之心《提速2.23倍、Token狂省56%!GeneLoop效率自进化让智能体越用越省》与 GeneLoop 官网 Results / Launch（2026-12-31） | https://mp.weixin.qq.com/s/UYN29FjoynV6D39NfHjeZQ ；https://geneloop.ai/geneloop-results-dec2026.html ；https://geneloop.ai/geneloop-launch.html | 易变（官方发布与评测报告） | 1,478 配对、总 Token −11.9%~−51.6%、2.23×、Partial Folding 与只读续跑、三条负例；第 3、4、5、7 站（自报） |
| S183 | USENIX ATC 2026 录用页（*Make Graphs Great Again: Rethinking LLM Agent Architecture via Structure-Semantic Separation*） | https://atc.sigops.org/2026/accepted.html ；https://geneloop.ai/about.html | 会议录用摘要 + 团队页（全文/DOI 未取） | 结构与语义分离、华科+新国大团队背景；第 4、8 站 |
| S184 | AI科技评论《通用 AI 能当机器人的「大脑」，但谁来教它真正动手?》（罗平 GAIR 2026 演讲实录） | https://mp.weixin.qq.com/s/90KKIzulgF1FQteF39tG7Q | 易变（演讲实录） | 具身智能、PhysicalRSI 与 ATLAS 综述叙事；口径纠偏见调研包；第 4、8、9 站 |
| S185 | PhysicalRSI 官方项目页（港大 MMLab）与 RoboDojo Benchmark | https://mmlab.hk/research/PhysicalRSI.html ；https://robodojo-benchmark.com/ ；https://arxiv.org/abs/2611.39194 （ATLAS） | 易变（项目页/基准页/预印本） | 改 harness 不改模型权重；RoboDojo-Sim 31.38% vs 22.48%（+8.90 pp）；ATLAS 抓取 25%→63%；第 4、8、9 站（自报） |
| S186 | EgoWild 论文与 MM-Hand 项目页 | https://arxiv.org/abs/2609.23755 ；https://mmlab.hk/research/MM-Hand/ | 预印本/项目页 | EgoWild Stage-1 538.9 h（≠KAI Halo 10 万小时众包）；MM-Hand ~$1,400（约人民币 1 万元）；只作口径边界 |
| S187 | 京东技术《配置即架构：Agent Harness 的装配式哲学》（桂学良，2026-12-31 18:00） | https://mp.weixin.qq.com/s/psTSQfPfqEUpb9iFJ2YzEg | 易变（团队方法论文章） | 五问→五部件、四层配置 runtime/sandbox/spec/governance、credentialRef/覆写白名单/版本哈希；第 3、4、7、8 站（机制实现【缺】） |
| S188 | OpenASF 源码分析（DSH 配置层叠与默认 sandbox）与 DSH 官方仓库 | https://openasf.io/ ；https://github.com/deepseek-ai/deepseek-harness | 二手源码分析 + 开源仓库（开发者预览快照） | 插件树 bundle→profile→home→`--patch` 按行 id 整块替换；默认 `workspace-write` 不限读与网络；第 4 站 |
| S189 | 京东云 AgentGrid 上线报道、JoyAgent 平台与 JDGenie 仓库、灵境 AIGC 文档 | https://kfqgw.beijing.gov.cn/cxyzkfq/cxcg/202612/t20261228_5023591.html ；https://joyagent.jd.com/pl/ ；https://github.com/jd-opensource/joyagent-jdgenie ；https://docs.jdcloud.com/cn/lingjing/Infinite%20Canvas | 报道/官方平台/仓库快照 | AgentGrid Session 级隔离（百毫秒/万级并发为自报）；灵境 AIGC 创作助手与文中 Harness 平台同名不同物；JoyAgent SDK 名无公开文档 |

> 外部生态调研的证据
## 三、参考项目真实仓库锚点（只读）

参考项目是一个真实的招聘匹配 Agent 工程（原仓库不随本作品分发），本平台只读引用。为固定引用位置，本平台为每个被引文件另存只读快照 `evidence/anchor_snapshot.json`（路径、SHA-256、行号、摘录）；若原仓库后续改动导致行号漂移，以快照摘录为准并重新对账。平台不修改该仓库任何文件。

- 调用与成本：`ai/client.py:244-415,1228-1299`、`ai/model_registry.py:107-123,627-656`、`ai/pricing.py:123-168,191-250`、`ai/plans.py:1-187`、`ai/llm_errors.py:52-79,103-146`、`ai/fallback.py:24-161`、`ai/budget.py:38-120`。
- Prompt 与上下文：`ai/prompts.py:37-40,338-389`、`ai/context.py:16-78`、`ai/context_segments.py:26-162`。
- 检索：`rag/sources.py:116-151`、`rag/preprocess.py:54-182`、`rag/bm25.py:15-68`、`rag/retriever.py:27-45,99-173`、`rag/service.py:90-163,169-206`、`rag/store.py:21-55`。
- 工具与内核：`reference_mcp/tool_specs.py:1-274`、`ai/hooks.py:111-346`、`ai/tool_audit.py:61-134`、`ai/audit.py:75-114`、`kernel/bus.py:27-118`、`kernel/lifecycle.py:20-84`、`kernel/registry.py:1-94`、`kernel/presets.py:1-108`。
- 循环与多角色：`ai/orchestrator.py:60-109,134-430`、`ai/personas.py:26-34,113-133`、`ai/routing.py:52-144`、`ai/reasoning.py:32-124`。
- 记忆：`ai/memory.py:15-206`、`ai/memory_candidates.py:18-229`。
- 评测：`matcher/evaluation.py:572-631`、`matcher/calibration.py:52-121`、`matcher/chance_baseline.py:38-151`、`scripts/system_probe.py:21-313,734-782`、`scripts/instruction_sop.py:39-107,534-613,752-892`。
- 真实运行与复盘：`docs/reviews/改写返工与上下文熵增共同根因审计.md:55-77,125-131`、`docs/reviews/返工回滚共同根因复盘.md:45-76`、`docs/reviews/授权闸fail_closed评审.md:17-62`、`docs/reviews/任务级评测基线_冻结与回归对账.md:47-72`、`docs/reviews/语义相似度反向_文献与竞品调研.md:30-55`、`docs/experiments/语义引擎切换对比.md:43-82`、`docs/context_audit/SOP_指令面治理.md:37-65`、`docs/reviews/证据强度台账.md:1-22`。

## 四、二手调研文档（只作导航，不单独支撑事实）

| ID | 文件（相对参考项目） | 用途 | 边界继承 |
|---|---|---|---|
| R01 | `docs/调研_阿里系58篇总纲.md` | 五层地图、五条路线转向、A0–A12 | 单轮、未回查原文、样本以阿里系为主，不外推为行业定论 |
| R02 | `docs/调研_阿里技术6篇Loop与Harness及Agent评测拆解.md` | Loop Engineering、三文件、Rubric、四层评测、pass@N/pass^N | 官方博文二次整理，口径以博文为准；图6重复，不覆盖多模态 |
| R03 | `docs/调研_阿里技术14篇Harness工程与验证体系拆解.md` | Harness 工程补充 | 单轮、原文/仓库待复核 |
| R04 | `docs/调研_阿里技术10篇知识工程与技能评测拆解.md` | 知识工程补充 | 单轮、未回查原文 |
| R05 | `docs/调研_阿里技术16篇AI-Native工程实践拆解与参考项目映射.md` | AI-Native 实践补充 | 单轮、未回查原文 |
| R06 | `docs/调研_知识库与评测基准三篇拆解.md` | 京东知识库 7 方案、AgoraEthos 可靠性检验 | 样本不超过 30、非正式基准；企业知识库细节需回原文 |
| R07 | `docs/调研_四篇大厂文章拆解与参考项目映射.md` | 百度多智能体 RSI、阿里 Verifier、Persona Vector、腾讯 AI 味清单 | 调研自述“非原文全量”，不替代一手文章 |
| R08 | `docs/调研_国外大厂与GitHub热门项目及Skill生态.md` | 国外生态补充 | 证据类型混杂，只作线索 |
| R09 | `docs/调研_MiniMax_Code_Harness三阶效率拆解与参考项目映射.md` | Token / Attention / Leverage 三层 | 定量数字多数为【缺】，不外推 |
| R10 | `docs/调研_GPT-6.3Astra_路线转向与项目落地.md` | 路线判断补充 | 未回查部分标注【缺】 |
| R11 | `docs/公众号文章调研_大模型百万上下文_对参考项目的可吸收点.md` | 百万上下文与 RAG 边界 | 容易率与成本为文章口径，非本项目实测 |
| R12 | `docs/智能体技能图谱.md` | 节点 schema 与六类关系 | 图谱是盘点底稿；“文件存在不等于可调用”为设计原则 |
| R13 | `docs/主动式Agent经验层调研.md` | 六步模型、经验层与更新机制 | 对话结论未回查原文，仅作线索 |
| R14 | `docs/research/大厂文章十一篇_深度拆解与参考项目落地.md` | REA 六层、12 条经验卡 | 静态 REA 未运行；部分原文/仓库未实测，特定数字按原标注继承 |
| R15 | `docs/research/美团技术团队_13篇拆解与参考项目落地.md` | 工程实践补充 | 平台规模差异大；哪些属“外卖场景统计推断”保留原边界 |
| R16 | `docs/research/GitHub技能插件生态_深度拆解与参考项目落地.md` | 技能插件生态补充 | star 数不是质量；兼容性未实测；只作线索 |

> 注：R03–R05、R08、R10、R13、R15、R16 在平台中只作补充线索，没有单独支撑关键结论；被引用的结论均回到对应一手论文、官方文档或 `REF:` 行号。原文档的“边界与未核实/诚实边界”原文摘录见 `docs/known_uncertainties.md`。

## 五、知识点 → 一手来源 → 可运行复现 / 真实 trace 对照

| 知识点 | 一手来源 | 可运行复现或真实 trace |
|---|---|---|
| 一次 LLM 调用的结构与成本 | S16、S18 | `stations/00_baseline/repro/llm_call_anatomy.py` |
| 注意力、上下文窗口与幻觉边界 | S26、S09、S17 | 第 0 站复现输出 + `quiz.md` |
| Prompt 契约与确定性边界 | S16、S19、S28 | `stations/01_prompt/repro/prompt_ab.py`；`prompt_lab/evaluate_prompts.py`；`REF:ai/prompts.py:330-389` |
| 提示词评测与优化方法 | S27–S37 | `prompt_lab/benchmarks.md`、`prompt_lab/eval_cases.json`、`prompt_lab/run_ab.py` |
| 结构化输出校验 | S19 | 第 1 站复现的格式/语义负例；`REF:ai/orchestrator.py:147-163` |
| 上下文预算与装配 | S17、S05 | `REF:ai/context.py:16-78`、第 2 站复现 |
| BM25、向量与混合检索 | S09、S10 | `stations/02_context_rag/repro/mini_rag.py`；`REF:rag/bm25.py:15-68` |
| 知识整理、来源分层与冲突 | S09、S17 | 第 2 站复现冲突样例；R06；`REF:rag/sources.py:116-151` |
| 工具 schema 与参数校验 | S02、S19、S20 | `stations/03_tools_interfaces/repro/mini_tool_loop.py`；`REF:reference_mcp/tool_specs.py:1-70` |
| 工具循环的幂等、超时、重试、审计 | S19、S16 | 第 3 站复现；`REF:ai/hooks.py:111-346`、`REF:ai/tool_audit.py:61-134` |
| CLI / MCP / SKILL 三层 | S20、S16 | `REF:reference_mcp/tool_specs.py:1-274`；R12 |
| ReAct、反思、技能迭代 | S01、S03、S06 | `stations/04_loop_harness/repro/mini_harness.py` |
| Loop Engineering、上下文重置、状态机 | S17、S18 | 第 4 站复现；R02；`REF:ai/orchestrator.py:341-430` |
| 记忆准入、检索、遗忘、冲突 | S04、S05、S06 | `stations/05_memory_state/repro/memory_lifecycle.py`；`REF:ai/memory.py:15-206` |
| 三文件与人工升格 | R02（线索）、S05 | 第 5 站复现；`REF:docs/context_audit/SOP_指令面治理.md:37-65`、`REF:ai/memory_candidates.py:122-229` |
| 多角色分工与交叉复核 | S07、S08、S18 | `stations/06_multi_agent_graph/repro/mini_graph.py`；`REF:ai/orchestrator.py:60-109,174-249` |
| Graph 治理与防跑偏 | S18、S07 | 第 6 站治理对照；R01、R14；`REF:ai/orchestrator.py:341-430` |
| 四层评测、Rubric、pass@N/pass^N | S11、S12、S13、S14、S15 | `stations/07_eval_evidence/repro/mini_eval.py`；R02、R06 |
| 预注册、冻结、盲法、RCA、证据台账 | S12、S11 | 第 7 站复现；`REF:docs/reviews/任务级评测基线_冻结与回归对账.md:47-72` |
| 框架核心循环与重写 | S22、S23、S24、S25 | `stations/08_frameworks_finetune/repro/smolagents_repro.py`、`langgraph_repro.py` |
| 微调决策边界 | S16、S17、S18、S09 | 第 8 站决策树与 `quiz.md` |
| 可评小项目与证据包 | S11、S12 | `stations/09_capstone/repro/capstone_evaluator.py`；`REF:docs/reviews/授权闸fail_closed评审.md:17-62` |
| 外部生态坐标（Harness 趋势、开源项目、课程） | S38–S63 | `docs/external_landscape.md`；`evidence/github_repos_snapshot.json` |

## 六、易变层（可单独筛出）

以下内容只代表检索时点的状态，不能当稳定原理背：

<!-- volatile:start id=V01 anchor="OpenAI Function calling living doc" -->
- S19 的接口名、参数示例与工具结果格式按检索时页面核对；实现时以所用 SDK 版本为准。
<!-- volatile:end -->

<!-- volatile:start id=V02 anchor="MCP Specification 2026-07-28" -->
- MCP 规范按 `2026-07-28` 版本核对；协议版本会演进，引用前先确认目标版本。
<!-- volatile:end -->

<!-- volatile:start id=V03 anchor="smolagents v1.26.1; langgraph 1.2.25 (PyPI)" -->
- smolagents 固定 `v1.26.1@8c31c0f`（PyPI wheel 核对）；LangGraph 原计划核对 `1.3.5`，但镜像与官方 PyPI 当时最高只有 `1.2.25`，因此实际固定并运行 `langgraph==1.2.25`；行号只对 `.venv/Lib/site-packages` 中这两个版本有效。
<!-- volatile:end -->

<!-- volatile:start id=V04 anchor="arXiv API metadata" -->
- arXiv 版本号按 API 返回记录（v1–v7 不等）；论文结论以所引版本为准。
<!-- volatile:end -->

<!-- volatile:start id=V05 anchor="GitHub REST API snapshot" -->
- `docs/external_landscape.md` 与 `evidence/github_repos_snapshot.json` 里的 star、fork、push 时间、课程费用与发布日期均为快照值，会随时间变化；引用前重新拉取或重新核对页面。
<!-- volatile:end -->

<!-- volatile:start id=V06 anchor="第四批链接快照 2026-12-21" -->
- S78–S100 的 star、pushed_at、archived 状态为 2026-12-21 抓取值（S78–S99 见 `evidence/batch4_links_snapshot.json`，S100 见 GitHub API 实查）；6 条 X 帖文未打开核对，只作线索。
<!-- volatile:end -->

<!-- volatile:start id=V16 anchor="第六批外部来源快照 S109-S128" -->
- S109–S128 的论文版本、star、commit、播放量均为 2026-12-23 核验或快照值；X 与小红书未核到原文，不作事实依据。
<!-- volatile:end -->

## 七、核不到就不写

- 未核实项不进入“一手来源”表；调研文档里标 `【缺】` 的数字，平台继续标 `【缺】`，不得在讲义里升级成 `【验】`。
- 新增来源必须同时更新本表、对应讲义段落末尾来源、`evidence/repro_runs.json` 或对应 trace。
- 来源冲突不强行统一：讲义在冲突处并列写出两种口径，并说明本平台采用哪一种、为什么。

---

作者：池鱼cy · 让AI更会用AI
