# R9 首发主稿：零依赖、离线、带门禁：10 站把 LLM Agent 基本功练到能验收

> 发布包元数据（不要粘进正文）
>
> - 标题：`零依赖、离线、带门禁：10 站把 LLM Agent 基本功练到能验收`
> - 备选标题：`学完 Agent 教程，怎么确认自己是真会？我整理了 10 站离线验收路线`
> - 摘要：`一套零第三方依赖、可离线运行的中文 LLM Agent 学习平台：10 站五层骨架、21 个复现脚本、64 条双语提示词，以及从“看懂了”到“能验收”的前测、课程对照与教学包。`
> - 标签建议：`LLM`、`AI Agent`、`Prompt`、`工程实践`、`开源`
> - 渠道：同一篇主稿发布到两个中文渠道（掘金 + 知乎，或 V2EX + 即刻）；渠道选择与发布时间由维护者确认。正文内链接保持同一组，不按渠道改写事实与数字。
> - 渠道提示（不属于正文）：掘金可直接用 Markdown 全文；知乎编辑器若丢失表格，可用文末“十站速览”代码块替代；V2EX 发“分享创造”节点时保留标题与开头两段即可，即刻发布 300 字摘要 + 仓库链接与在线站点链接。

<!-- 正文开始 -->

很多人学完一门 Agent 教程后，会有一个不太踏实的时刻：ReAct、RAG、Tool Calling、多智能体都能讲出定义，但让你从空文件写一个带停止条件、超时、重试和证据校验的最小循环，或者判断一个工具调用失败到底是契约问题还是模型问题，心里就没底了。

“看懂了”和“能稳定做出来”之间，差一层可运行的验收。

我把自己学 LLM Agent 时用的材料整理成了一个开源项目：**LLM Agent Big Study**。它不替代任何头部课程，定位是**打完基础或学完别家课程之后的“第二关验收层”**：每个结论尽量有离线脚本、失败样本、诊断题和门禁能对上。

- 仓库：<https://github.com/chiyucyyy-commits/llm-agent-big-study>
- 在线阅读：<https://chiyucyyy-commits.github.io/llm-agent-big-study/>
- 克隆后双击 `index.html` 也能离线读；只需要 Python 3.10+ 标准库，不需要 API Key、不需要联网、没有第三方依赖。

## 为什么是 10 站、五层骨架

Agent 的知识点很容易学成一堆并列名词：Prompt、RAG、Tool、Memory、Multi-Agent、Eval、Framework。这个项目把它们收进五层**嵌套**关系：

| 层 | 回答的问题 | 对应站点 |
|---|---|---|
| Prompt | 这一次怎么说清楚 | 第 1 站 |
| Context | 模型知道什么、不知道什么 | 第 2、5 站 |
| Harness | 在什么环境里干、干完怎么验 | 第 3、4、7 站 |
| Loop | 系统怎么自己发现改进点、跑一轮、验一次 | 第 4、9 站 |
| Graph | 用什么治理结构防止 Loop 跑偏 | 第 6、7、9 站 |

外层不替代内层：没有好的 Context，Harness 只是空壳；没有好的 Harness，Loop 只会放大错误；没有 Graph 约束，Loop 容易只讨好评测集。

十站路线是：

```text
00 基线（认知）
01 Prompt 契约
02 Context / RAG
03 工具与三层接口
04 Loop 与 Harness
05 记忆与三文件
06 多智能体与 Graph
07 评测与证据（贯穿）
08 框架与微调决策（认知）
09 综合实战
```

## 一站五件套：不只给讲义

每一站尽量配齐五件东西：**讲义、离线复现、锚点、失败样本、诊断题**。讲义讲清机制与边界，复现脚本用标准库跑出可对照的数字，锚点给出关键判断依据，失败样本展示常见翻车方式，诊断题检验能不能举一反三。

跑通最快闭环只要一条命令：

```bash
git clone https://github.com/chiyucyyy-commits/llm-agent-big-study.git
cd llm-agent-big-study
python -X utf8 examples/01-hello-agent/hello_agent.py --selftest
```

输出：

```json
{"selftest": "ok", "checks": 7, "answer": "还有 3 条待办没完成，第一条是：寄出三方协议。"}
```

项目当前有 21 个复现脚本，2027-01-01 快照实测 21/21 一致；另外收了一套 64 条中英双语提示词库（带静态契约评测），以及 86 篇内嵌讲义，全部离线可读。

首页 `index.html` 是零外链单文件阅读器，包含 60 个概念节点、141 条关系、280 条术语和 28 张速记卡，支持目录、全文检索、深链和 Light/Night 皮肤。我自己的使用场景是：把它丢进离线机房或断网笔记本，照样能学、能跑。

## “带门禁”是什么意思

开源学习项目很容易出现两个问题：文档里的数字越写越大，但没人能复现；或者示例代码为了跑通删掉了异常分支，读者照抄后一遇到边界就崩。

所以这个项目把“数字和结论可核对”当成一等需求：

- **数字有单一事实源**：README 里的复现通过数、内嵌讲义数、概念节点与关系数、提示词条数，由校验脚本与真实数据对账，不靠手改宣传语。
- **改动有构建清单**：输入输出文件记录哈希，`tools/build_all.py --check` 检查生成物是否与源文件一致。
- **发布前跑全量门禁**：平台校验、Agent 面审计、仓库卫生与相对链接检查、公开路径/个人路径检查、离线复现脚本、红线门禁自检都要求 exit 0；坏样本必须被拦住，否则门禁本身不算通过。
- **离线优先**：核心复现不依赖付费 API；涉及第三方框架的站点单独说明环境，不混进零依赖承诺。

这不是说项目已经完美。它更像一份公开的工程台账：哪里验证过、证据在哪、哪些还待补，都写在仓库里，欢迎照着证据挑错。

## 三个可以直接用的入口

### 1. 先做前测，拿分站诊断画像

不知道从哪站开始时，先做前测，再用示例答题卡试跑评分：

```bash
python -X utf8 tools/score_test.py eval/pre_test.json eval/answer_sheet.example.json --manual eval/manual_scores.example.json
```

换成自己的答题卡时，把第二个参数替换成你的作答文件即可。评分会给出总分与分站诊断画像，说明哪几站是薄弱项、先补哪一篇讲义。读法见：<https://github.com/chiyucyyy-commits/llm-agent-big-study/blob/main/docs/pre-test-guide.md>

### 2. 学完头部教程，来这做第二关验收

如果你已经读过 hello-agents、Microsoft AI Agents for Beginners、Hugging Face Agents Course 或李博杰《深入理解 AI Agent》，可以看这张 12 项对照表：每项映射到本站站次、核心检验点与诊断题入口。

一个具体的公开靶子：hello-agents 第 7 章有一个 62 行的 AST 安全计算器工具。本站第 9 站为它做了离线契约评测器，固定上游 commit，不复制上游代码。实测上游原文件基线为 `pass@3 = 0.30`、`pass^3 = 0.30`（正例 6/8、边界 0/6、非工具请求 0/6），按冻结契约修复后的参考实现为 `1.0`（8/8、6/6、6/6）。这不是说原教程写得不好——课程示例本来侧重教学直觉——而是说明“能算对几道题”和“面对边界、越界请求、错误码时能否稳定分类”是两件可以分别度量的事。

对照表：<https://github.com/chiyucyyy-commits/llm-agent-big-study/blob/main/docs/course-verification-map.md>

### 3. 45 分钟离线教学包

如果你是老师、助教或学习小组组织者，仓库里有一份 45 分钟教案：第 0 站 + 第 1 站 + 1 道现场诊断题，配可打印前测/后测、答案卡、Rubric 和无网自检命令。机房没网也能上完。

教学包：<https://github.com/chiyucyyy-commits/llm-agent-big-study/blob/main/docs/teaching-pack-45min.md>

## 它也适合交给 AI 编程助手

README 里有一段可以直接复制给 Claude Code、Codex、Cursor 等 AI 编程助手的提示词：先按根目录 `AGENTS.md` 的读取顺序确认能力边界和契约，再运行 `python -X utf8 agent/evals/run_checks.py --selftest`，然后带着你精读第 0 站并出 3 道诊断题。对想用 Agent 学 Agent 的读者，这是一个很小的起步实验。

## 适合谁，不适合谁

**适合**：零基础但愿意动手的自学者；学完头部教程想确认“真会还是看懂了”的开发者；需要离线机房材料的教师和助教；想用 AI 编程助手带读的读者。

**不适合**：想直接学低代码平台搭产品、专攻 Agentic RL 训练，或需要视频课与证书的读者。这些需求有更合适的头部课程，README 里给了直达链接，不必在这个仓库绕路。

## 最后

项目采用双许可：代码 MIT，讲义与文档 CC BY 4.0。所有材料都还在持续打磨，尤其欢迎三类反馈：讲义或来源勘误、某站离线复现对账、`REF:` 行号与固定版本复核。仓库提供了 Issue 模板与贡献指南，哪怕只是贴一份“我跑通了、环境与输出如下”的对账记录，也会被收进后续修订。

如果你也在从“学完教程”往“能交付”走，欢迎拿它当第二关：

- GitHub：<https://github.com/chiyucyyy-commits/llm-agent-big-study>
- 在线站点：<https://chiyucyyy-commits.github.io/llm-agent-big-study/>

<!-- 正文结束 -->
