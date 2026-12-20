# 第 1 站诊断题

共 5 题。第 4 题是“先预测再运行”题。

## S1-Q1（单选）

某同学把 Prompt 从 200 字扩到 1200 字，加入二十条规则，结果用于评估的固定题集通过率从 4/5 掉到 2/5。最合理的解释是：

A. 模型上下文窗口太小，装不下 1200 字
B. 规则之间可能冲突、被稀释或缺少输入输出边界，规则多不等于约束稳
C. 只要把规则加粗或加大字号就能恢复
D. 说明固定题集过时，应该换一组建模更喜欢的题

## S1-Q2（单选）

参考项目 的 `build_user_prompt` 在填充模板前统一净化 `jd_text` 等外部字段，并用分隔符包裹外部岗位文本。这样做的主要意图是：

A. 让模型在结构上区分“待分析数据”和“指令”，降低外部文本伪装成指令的风险
B. 把岗位文本压缩成更少 token 以省钱
C. 保证外部文本作者一定无法注入任何内容
D. 替代工具层的权限控制和输出校验

## S1-Q3（单选）

某程序调用模型抽取岗位要求，用 `json.loads` 成功解析出 `{"degree": "本科", "evidence": "不存在的句子"}`。下列判断正确的是：

A. JSON 能解析，说明结构化输出成功，可以直接入库
B. 只要增加 temperature 就会自动校验字段
C. 语法通过不等于语义正确，还要校验必填、取值域、证据是否存在与拒答条件
D. 应该把输出改成自然段，避免 JSON 解析问题

## S1-Q4（先预测再运行）

不运行代码，先预测 `stations/01_prompt/repro/prompt_ab.py` 中三个版本在 5 道题上的通过数：`v1_general`、`v2_contract`、`v3_longer_but_conflicting`。并写出你预测 `v3` 失败的理由。

再运行：

```powershell
<local-python>\Python310\python.exe -X utf8 stations/01_prompt/repro/prompt_ab.py
<local-python>\Python310\python.exe -X utf8 stations/01_prompt/repro/prompt_ab.py --selftest
```

与 `repro/expected.txt` 对照；再回看 `JC:ai/prompts.py:330-389`，说出一个真实 Prompt 契约里“数据区/指令区”的写法。

## S1-Q5（单选）

`prompt_lab/evaluate_prompts.py` 报告 29 条提示词的静态契约分从 7.66 升到 18.48，但 `model_ab` 标注 `not_run`。下列哪种说法最准确？

A. 静态分提高 10.83，说明真实模型下每次都答得更好，可以直接回写 参考项目
B. 静态分只说明输入边界、输出契约、拒答与版本等要素更齐；真实效果仍需同一模型、同参数、同用例重复跑黑盒 A/B 才能判断
C. 只要静态分到 20，就不需要黑盒评测，也不需要人工复核
D. 静态分没用，应该把它删掉，只看一条顺眼的模型输出

---

## 答案与解析

- **S1-Q1：B**。规则可能互相冲突、被稀释并占预算；改 Prompt 必须用同一套题前后对照。对应误区 M02；来源 S16、`JC:ai/prompts.py:359-389`。
- **S1-Q2：A**。净化和分隔符是提示层缓解，不保证绝对防注入，也不能替代权限与校验。来源：`JC:ai/prompts.py:330-389`。
- **S1-Q3：C**。`json.loads` 只过语法；还要做字段、取值域、证据存在性与拒答检查。对应误区 M03；来源：S19。
- **S1-Q4 参考预测**：`v1_general` 0/5，`v2_contract` 5/5，`v3_longer_but_conflicting` 0/5。`v3` 规则更多，但同时要求“自然段输出”与“只输出 JSON”，行为模型命中冲突规则而无法满足契约。解析以 `expected.txt` 为准；`build_user_prompt` 的外部文本处理见 `JC:ai/prompts.py:330-389`（零宽/控制字符清理、指令式行加标记、分隔符包裹、集中净化）。
- **S1-Q5：B**。静态 lint 测契约要素是否齐全，可被模板化写法抬高；真实效果证据要来自预注册黑盒 A/B（至少 3 次、报告 pass@3 与 pass^3）与人工复核。来源：`prompt_lab/rubric.md`、`prompt_lab/benchmarks.md`（S28、S29）。