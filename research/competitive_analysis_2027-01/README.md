# 2027-01-01 LLM Agent 学习资源竞品分析与差异化行动包

本包用竞品分析技能对本站（LLM Agent Big Study）的 5 个直接竞品做五维对比，并给出定位空位、差异化机会与 30 天行动建议。

| 项 | 内容 |
|---|---|
| 快照日 | 2027-01-01（UTC+8） |
| 直接竞品 | hello-agents（Datawhale）· Microsoft AI Agents for Beginners · Hugging Face Agents Course · 李博杰《深入理解 AI Agent》· 极客时间《AI Agent 智能体实战课》 |
| 观察名单 | `shareAI-lab/learn-claude-code`、DeepLearning.AI Pro、Kaggle 5-Day、OpenAI / Anthropic Academy、低代码平台教程 |
| 数据来源 | GitHub REST API（star / fork / issues / created / pushed / license）、竞品 `main` 分支 README 与官方课程页；全部来源编号与 URL 见报告第十节 |

| 文件 | 内容 |
|---|---|
| [竞品分析报告](竞品分析报告.md) | 结论先说 → 范围与方法 → 竞品速览 → 五维对比（定位 / 目标用户 / 核心功能 / 定价与宣传话术 / 市场影响力）→ 内容缺口 → 3 个差异化机会 → 30 天行动建议（P0/P1/P2 + 负面清单）→ 竞争应答卡（Battlecard）→ 证据边界 → 来源清单 |
| `evidence.json` | 结构化证据台账（30 条：API / 页面 / README 原文、派生计算、推断与建议分级） |

## 基准数字（2027-01-01）

| 项目 | Star | Fork | 许可 | 日增均值 |
|---|---:|---:|---|---:|
| hello-agents | 89,930 | 11,232 | CC BY-NC-SA 4.0 | ≈187 |
| 微软 AI Agents for Beginners | 82,878 | 27,111 | MIT | ≈108 |
| 李博杰《深入理解 AI Agent》 | 61,329 | 7,229 | Apache-2.0 | ≈128 |
| HF Agents Course | 36,274 | 2,618 | Apache-2.0 | ≈51 |
| 极客时间《AI Agent 智能体实战课》 | —（182 人已学） | — | 版权课，到手价 ¥98 | — |
| 本站 | 0 | 0 | MIT + CC BY 4.0 | 0 |

## 证据口径与边界

- 证据标签沿用全站口径：**【文】** 页面/仓库原文、**【验】** 接口或本仓实测、**【推】** 本包推断、**【缺】** 未核实。
- 本轮未 clone、安装或运行竞品代码；竞品质量判断基于公开页面与本站既有拆解记录（`research/hello_agents/拆解报告.md`）。
- 极客时间未购买课程；DeepLearning.AI 价格来自会员页搜索摘要，支付页未登录核对（【缺】）。
- star、排名、价格均为 2027-01-01 快照值，会变化；建议每季度用报告第十节的 API / 页面地址复拉。
- 本包只做分析与建议，未改讲义、题库、提示词与业务代码。

## 复查方式

1. 重拉 5 个竞品仓库：`https://api.github.com/repos/<owner>/<repo>`（owner/repo 见报告来源清单 S1、S3、S5、S8、S12、S14）。
2. 打开 HF 课程单元 0 页与极客时间目录页核对认证与价格文案。
3. 用 `python -X utf8 tools/audit_agent_surface.py --check` 检查本包 `evidence.json` 合约与证据编号。

---

作者：池鱼cy · 让AI更会用AI
