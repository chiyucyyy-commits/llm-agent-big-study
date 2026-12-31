# 2026-12-31 京东技术《配置即架构：Agent Harness 的装配式哲学》全文深读与回源

本调研包对 **2026-12-31 18:00 京东技术公众号发布的《配置即架构：Agent Harness 的装配式哲学》**（原创，署名「云科技 桂学良」）做全文深读、关键名词与背景回源核验，并与本站十站（00–09）、五层骨架与用户态 harness 对账。

| 项 | 内容 |
|---|---|
| 篇 | 京东技术《配置即架构：Agent Harness 的装配式哲学》 |
| 账号 / 时间 | 京东技术 · 2026-12-31 18:00 · 北京 |
| 链接 | https://mp.weixin.qq.com/s/psTSQfPfqEUpb9iFJ2YzEg |
| 体裁 | 团队方法论（「灵境 Agent」的配置驱动设计） |

| 文件 | 内容 |
|---|---|
| `调研报告_配置即架构AgentHarness装配式哲学.md` | 一页结论（10 条）、全文拆解（五问题→五部件、四层配置、切换链路、安全三条、实施四步、配置示例逐字段核验）、33 行回源核验总表、与 DSH「一切皆插件」对照、十站/五层骨架/用户态 harness 对账、可落地改造清单、待核清单 |
| `REA_逆向拆解_配置即架构.md` | L1 表层 → L2 结构 → L3 机制 → L4 边界 → L5 原理 → L6 迁移六层拆解；跨源硬不变量 7 条、反向清单 7 条、最小样板 3 段伪代码 |
| `evidence.json` | 结构化证据台账（40 条：34 条已回源 / 1 条部分回源 / 5 条仅原文或未回源；含 4 条纠偏与口径差） |
| [离线复算脚本](repro_config_harness_check.py) | 纯标准库离线复算：5→5 映射、四层 11 个字段、33 行总表编号、证据计数 40/34/1/5/4、GAIA 75.15−65.12=10.03 pp、DSH÷context7 stars=4.51、JDGenie÷OxyGent=5.75；`--selftest` 断言通过 |

## 证据口径与边界

- **【验】**：回源到一手页面 / 官方文档 / 仓库 API；**【文】**：原文说法（含自报）；**【推】**：本包归纳；**【缺】**：原文未给、也未回源到。
- **采集**：直抓微信公众号正文全文（约 4.4k 字 / 1,890 tokens）；回源约 15 次检索 / 抓取 + GitHub API 4 次（`deepseek-harness`、`context7`、`OxyGent`、`jd-opensource` 仓库列表）。
- **发现的 4 处需要纠偏或标注口径差的点**：
  1. 配置示例注释里的「Anthropc」是 **Anthropic** 的拼写错（漏 i）。
  2. **同名不同物**：公开可查的「灵境Agent」是京东云灵境 AIGC（无限画布）里生成剧本 / 分镜的创作助手；本文的「灵境 Agent」是配置化 Agent Harness 平台，本体没有公开产品页 / 文档，引用时要标明出自本文。
  3. **「JoyAgent SDK」** 未检索到同名公开 SDK；公开可查的是 JoyAgent 智能体平台（`app_id` + OpenAPI）与开源 JoyAgent-JDGenie。
  4. **「支持 DSH、CC、Pi、Codex 等」是宽口径**：DSH、Pi 是开源可配置 harness 框架，Claude Code、Codex 是产品化 coding agent（评测里 Codex 只配 GPT、Claude Code 只配 Claude），接入时要分别定义适配面。
- **与 DSH 的对照**：DSH 的配置不是「一份 yaml」，而是插件树 + 补丁层叠（bundle → profile → home → CLI `--patch`，按行 id 整块替换、无深合并）；DSH 默认 sandbox 是 `workspace-write`、读与网络不受限 —— 文章里 `network: restricted` 要靠 Sandbox 层单独兜底。
- **边界**：本包只做调研与核验建议，**未改讲义、题库、提示词与业务代码**；「灵境 Agent」的配置 schema、校验器、版本哈希 / 覆写白名单 / credentialRef 的实现均未公开，标【缺】。

---

作者：池鱼cy · 让AI更会用AI
