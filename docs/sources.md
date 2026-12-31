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
