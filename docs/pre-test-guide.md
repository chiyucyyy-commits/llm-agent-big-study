# 前测说明与分站诊断画像读法

> 22 题（20 道单选 × 2 分 + 2 道开放情景题 × 30 分 = 100 分），建议限时 45 分钟，零后端离线评分。

## 1. 三步拿到分站诊断画像

1. **打开前测卷**：阅读 [前测卷](../eval/pre_test.md)（结构化题库在 [前测题库](../eval/pre_test.json)）。
2. **填写答题卡**：复制 [示例答题卡](../eval/answer_sheet.example.json) 为 `my_answers.json` 填写单选与开放题作答；开放题对照 [判据与观察点](../eval/criteria.md) 与 [盲评 rubric](../eval/rubric_blind.md) 自评后填入 `my_manual.json`（参考 [示例人工评分](../eval/manual_scores.example.json)）。
3. **运行离线评分脚本**：

```bash
python -X utf8 tools/score_test.py eval/pre_test.json eval/answer_sheet.example.json --manual eval/manual_scores.example.json
```

脚本只按规则计分并汇总人工分，**不猜分、不联网、不上传**。

## 2. 示例诊断输出（实跑样例）

以下命令输出的精简摘要（基于仓库自带示例答题卡与示例人工分，exit 0）：

```json
{
  "test": "pre",
  "learner": "example_learner",
  "total": 76,
  "max": 100,
  "mcq_score": 38,
  "scenario_score": 38,
  "stations": {
    "0": {"score": 4.0, "max": 4.0, "rate": 1.0},
    "1": {"score": 16.0, "max": 21.0, "rate": 0.762},
    "2": {"score": 16.0, "max": 21.0, "rate": 0.762},
    "3": {"score": 6.0, "max": 8.0, "rate": 0.75},
    "4": {"score": 14.0, "max": 18.0, "rate": 0.778},
    "5": {"score": 4.0, "max": 4.0, "rate": 1.0},
    "6": {"score": 8.0, "max": 12.0, "rate": 0.667},
    "7": {"score": 8.0, "max": 12.0, "rate": 0.667}
  },
  "errors": [
    {
      "id": "PRE-09",
      "station": "3",
      "chosen": "C",
      "correct": "A",
      "explanation": "模型只产出工具名与参数请求；执行、权限、重试与审计属于外部 Harness。"
    }
  ],
  "veto_hits": [],
  "verdict": "diagnostic"
}
```

## 3. 怎么读画像与选站

- **`stations.<站号>.rate < 0.75`**：优先补该站五件套（讲义 → 复现 → 锚点 → 失败样本 → 诊断题）。上例中第 6、7 站为 `0.667`，应优先补多智能体治理与评测证据。
- **`errors` 非空**：直接回到对应站的失败样本与 [常见误区清单](./misconceptions.md) 核对心智偏差（如 `PRE-09` 对应第 3 站“模型输出请求 vs Harness 执行”边界）。
- **零基础或首次接触**：不必先拿高分，记录基线后直接从 [第 0 站](../stations/00_baseline/讲义.md) 按顺序推进；通关后做 [后测卷](../eval/post_test.md)（80 分 + 3 条一票否决）验证跃迁。
