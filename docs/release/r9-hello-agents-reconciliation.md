# R9 社区对账稿：hello-agents 第 7 章计算器工具的离线契约评测基线

> 发布位置：优先发到 `datawhalechina/hello-agents` 的 Discussions（Show and tell / 学习交流类分区，按该仓库当期分类为准）；若维护者更希望集中在 Issue 追踪，再按其指引转 Issue。**只发一次，不重复刷帖，不附任何推广话术。**
>
> 发布身份：以学习者身份分享可复现的评测结果与复现步骤，不代表上游项目，也不把上游教学示例当生产代码来要求。
>
> 发布包元数据（不要粘进正文）
>
> - 标题：`[对账分享] 第 7 章计算器工具：一份离线契约评测的基线结果与复现步骤`
> - 摘要：`固定 hello-agents commit 8e7cfaac，用离线契约评测器测第 7 章 my_calculator_tool.py：基线 pass@3=0.30，参考实现 1.0；不复制上游代码，欢迎复跑和指正。`

<!-- 正文开始 -->

大家好，我在学完 hello-agents 第 7 章后，想确认自己是不是真的把“工具契约”想清楚了，于是拿第 7 章的计算器工具做了一个公开靶子，写了一份**离线、无需 API Key 的契约评测器**，把基线结果和复现步骤放出来，供大家复跑、拍砖或用于自测。

## 靶子与边界

- 上游项目：`datawhalechina/hello-agents`
- 固定 commit：`8e7cfaac1449512e12d85d8bf10271bfa39a8b9e`
- 被测文件：`code/chapter7/my_calculator_tool.py`（62 行，基于 AST 的安全数学表达式计算器）
- 评测器：独立仓库 `llm-agent-big-study` 第 9 站的 `stations/09_capstone/repro/calc_bench.py`
- **不复制上游代码**：评测器只读取你本地自行 clone 的上游文件；上游 `LICENSE.txt` 为 CC BY-NC-SA 4.0，相关说明已在评测讲义中注明。

先说明我的视角：第 7 章的计算器首先是教学示例，重点是让读者理解工具定义、调用与错误反馈。这里评测的不是“这门课好不好”，而是把同一个计算器放进一套**更严格的工具契约**里，看看它在正例之外的边界输入、非工具请求和错误码分类上会暴露什么。这些观察对写自己的 Agent 工具契约有帮助，也可以反过来说明为什么工具层需要显式约定错误类型。

## 实测结果（固定版本，可复现）

评测器读取被测文件并自动比对运行前后的被测仓库 HEAD 与 `git status` 快照，本次基线快照显示被测仓库未被改动（`repo_unchanged: true`）。

| 对象 | pass@3 | pass^3 | 正例 | 边界 | 非工具请求 |
|---|---|---|---|---|---|
| 上游第 7 章原文件（基线） | 0.30 | 0.30 | 6/8 | 0/6 | 0/6 |
| 评测器内置参考实现 | 1.00 | 1.00 | 8/8 | 6/6 | 6/6 |

补充两点口径：

1. 这是确定性离线评测，不调用真实 LLM；`pass@3` / `pass^3` 按评测器固定的重复采样协议计算，用来观察同一输入重复运行的一致性。
2. 基线在边界与非工具请求两组全灭，不代表原文件“写错了”，而是原实现面向“合法数学表达式”的教学场景，没有承诺一套统一的工具错误码协议。评测契约额外冻结了这些要求，例如：空串、非计算请求、语法错误、除零、定义域错误、白名单外 AST 节点分别返回统一错误码，且判定顺序会影响分类结果。

## 怎么自己跑

第一步，在一个临时目录拉取上游固定版本文件（不要改动你正在学习的仓库）：

```bash
git clone --no-checkout https://github.com/datawhalechina/hello-agents.git ha_ch7_target
cd ha_ch7_target
git checkout 8e7cfaac1449512e12d85d8bf10271bfa39a8b9e -- code/chapter7/my_calculator_tool.py
cd ..
```

第二步，克隆评测器所在仓库，先跑内置自测确认评测器自身没坏：

```bash
git clone https://github.com/chiyucyyy-commits/llm-agent-big-study.git
cd llm-agent-big-study
python -X utf8 stations/09_capstone/repro/calc_bench.py --selftest
```

第三步，对着你本地的上游文件跑基线（把路径换成你的实际路径）：

```bash
python -X utf8 stations/09_capstone/repro/calc_bench.py --target ../ha_ch7_target/code/chapter7/my_calculator_tool.py --out my_baseline_report.json
```

想对照参考实现，可以跑 `--target reference`。完整五步练习（含统一错误码表、修复后在副本上复跑对照、可选接入 ReAct 调用者的做法）写在：

- 第 9 站讲义 §7：<https://github.com/chiyucyyy-commits/llm-agent-big-study/blob/main/stations/09_capstone/%E8%AE%B2%E4%B9%89.md>
- 课程对照页：<https://github.com/chiyucyyy-commits/llm-agent-big-study/blob/main/docs/course-verification-map.md>

## 想和大家对账的三个问题

1. 你有没有在自己的环境复跑出相同结果？如果数字不同，请贴 Python 版本、命令与输出，我按差异核对评测器是否漏了什么约束。
2. 这套错误码契约里，有没有哪条分类或判定顺序与你的工具设计习惯不同？尤其是“非计算请求”和“非法 AST 节点”的边界，我觉得值得单独讨论。
3. 如果你的学习笔记里也写过第 7 章工具的改造版，欢迎分享你是怎么处理错误反馈的，以及评测集还缺哪些贴近真实调用的用例。

这份评测器和完整仓库都是公开的（代码 MIT，文档 CC BY 4.0）：<https://github.com/chiyucyyy-commits/llm-agent-big-study> 。如果有事实错误或更好的用例，欢迎直接指正；对我自己来说，把它公开出来就是为了被复跑和被挑错。谢谢。

<!-- 正文结束 -->
