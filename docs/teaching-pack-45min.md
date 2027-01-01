# 1 课时离线教学包（45 分钟 · 零网络依赖）

> 面向教师、助教与学习小组组织者：整堂课只需 Python 3.10+ 标准库与浏览器，**零 API Key、零外网、零第三方包**。
> 状态说明：全部命令行脚本已通过离线自检覆盖；**非作者教师真人试讲记录：待补**。

## 1. 课前无网准备（3 分钟）

1. 将仓库打包或拷入机房电脑（或直接分发单文件阅读器与工作台页面，双击 `file://` 打开）。
2. 在机房终端执行离线环境自检（均被仓库离线自检套件覆盖）：

```bash
python -X utf8 examples/01-hello-agent/hello_agent.py --selftest
python -X utf8 stations/00_baseline/repro/llm_call_anatomy.py --selftest
python -X utf8 tools/check_repro_offline.py
```

全部返回 exit 0 即确认机房环境就绪。

## 2. 45 分钟教案（第 0 站 + 第 1 站 + 1 道现场诊断题）

| 时段 | 时长 | 环节 | 教学动作与学生产出 |
|---|---|---|---|
| 00–05 min | 5 分钟 | **60 秒自证破冰** | 学生本机运行 `hello_agent.py --selftest`，看到 `checks: 7` 与自然语言回答，建立「模型决策 + 代码执行」直觉 |
| 05–18 min | 13 分钟 | **第 0 站：解剖一次 LLM 调用** | 领读 [第 0 站讲义](../stations/00_baseline/讲义.md)，现场跑 `stations/00_baseline/repro/llm_call_anatomy.py`，拆解 `messages` / `system` / 采样 / 窗口 / 计费 |
| 18–33 min | 15 分钟 | **第 1 站：把 Prompt 写成可检验契约** | 领读 [第 1 站讲义](../stations/01_prompt/讲义.md) 与 [失败样本](../stations/01_prompt/failure.md)，对比“口号式提示词”与“输入/输出/拒答契约” |
| 33–40 min | 7 分钟 | **1 道现场诊断题 + 互评** | 现场完成 [第 1 站诊断题](../stations/01_prompt/quiz.md) 第 1 题或 [前测卷](../eval/pre_test.md) `PRE-09`，同桌核对并解释理由 |
| 40–45 min | 5 分钟 | **课后任务与画像闭环** | 布置课后完成前测并用 `tools/score_test.py` 生成个人分站诊断画像 |

## 3. 配套打印与评分资产清单

- **前测 / 后测卷（可直接浏览器打印）**：[前测卷](../eval/pre_test.md) · [后测卷](../eval/post_test.md)
- **前测说明与评分脚本**：[前测说明与画像读法](./pre-test-guide.md)（命令行 `python -X utf8 tools/score_test.py eval/pre_test.json eval/answer_sheet.example.json --manual eval/manual_scores.example.json`）
- **答案卡与人工评分模板**：[示例答题卡](../eval/answer_sheet.example.json) · [示例人工评分](../eval/manual_scores.example.json)
- **评分尺（Rubric）**：[判据与观察点](../eval/criteria.md) · [盲评 rubric](../eval/rubric_blind.md) · [综合实战评分尺](../eval/rubric_capstone.md)
- **课堂防坑参考**：[常见误区清单](./misconceptions.md) · [学习路线图](../human/00-roadmap.md)
