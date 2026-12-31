# 11 篇大厂 Agent 工程实践调研包（2026-12-23，批次 B7）

本目录是 2026-12-22 至 12-23 公众号批次（编号 W01–W11，台账批次 B7）的落盘：11 篇读完全文，引用的一手论文、仓库与榜单逐项回源核对，随后按 REA skill（reverse-engineer-anything 的 L1–L6 分层）做逆向拆解，并给出对三个项目的机制映射。

| 文件 | 内容 |
|---|---|
| `调研报告_Agent工程实践11篇.md` | 逐篇深读、五条大厂路线、文章间张力、术语与用语规范、认知边界、三项目对账、落地清单 |
| `REA_逆向拆解_11篇系统.md` | 五组系统 × L1–L6 的分层拆解、10 条跨系统不变量、反向清单 |
| `evidence.json` | 32 条结构化证据（claim / confidence / authority / source / location / status） |
| `README.md` | 本说明 |

## 来源编号 W01–W11

| 编号 | 文章（简称） | 发布方 · 日期 | 链接 |
|---|---|---|---|
| W01 | 个人长尾信息订阅：论文编辑部 | 腾讯 WorkBuddy · 12-23 | https://mp.weixin.qq.com/s/Qs0qyN_NxHJmXeLVp72TeQ |
| W02 | 从 Prompt 到 Agent Runtime：WeClaw | 腾讯技术工程 · 12-22 | https://mp.weixin.qq.com/s/rSJepGBkJR1Pj8udg6CydA |
| W03 | 小红书推荐系统 Agent 实践：潮汐计算 | 小红书技术 REDtech · 12-22 | https://mp.weixin.qq.com/s/BeN6Oql2l9CWH57R5fsSFQ |
| W04 | RednoteMT：文化有效性 | 小红书技术 REDtech · 12-21 | https://mp.weixin.qq.com/s/eGGRVHxVaTiL4eXiOIz3Kg |
| W05 | MiniMax 的 EDA Agent | MiniMax 稀宇科技 · 12-22 | https://mp.weixin.qq.com/s/L3OVsCe4ocYAH7yqVM5isg |
| W06 | 淘宝闪购语义平台 | 阿里技术 · 12-22 | https://mp.weixin.qq.com/s/qahfqDC96lr-x8vJ5MG_Zg |
| W07 | 百度 APP Skill 自进化实践 | 百度 Geek 说 · 12-22 | https://mp.weixin.qq.com/s/4AlWvYFsR0OmYAUN2xFHkw |
| W08 | 一个 Agent 差点删掉整个代码库 | 腾讯云开发者 · 12-23 | https://mp.weixin.qq.com/s/nuqNgdZVF0CwrDGJhBnxug |
| W09 | 微信 Harness 实践：动态 MLP 视角 | 腾讯云开发者 · 12-23 | https://mp.weixin.qq.com/s/X3ffworj072ps_7BRdKEwQ |
| W10 | systop：单文件持续性能剖析 | 腾讯云开发者 · 12-22 | https://mp.weixin.qq.com/s/7g70a-KepyISIyGF6Ua_rQ |
| W11 | OpenViking SuperAgent | 字节跳动技术团队 · 12-22 | https://mp.weixin.qq.com/s/25k4S6CC-0iqdHD-vdD4Rg |

## 读法与边界

- 4 篇长文（W02、W06、W07、W08）单次返回被截断，按偏移分页读到尾；公众号插图不可渲染（防盗链），正文文字完整，未用图片做任何论据。
- 一手回源 8 项：arXiv:2612.06874、2507.19457、2605.23904、2602.01219、2611.07554、2609.33356；chipfirstexam.ai 榜单；GitHub（OpenViking、apache/ossie、systop 文档、SuperAgent 文档）。
- 公开版用代称：**主工程** = 求职方向的数据与问答平台，**场景工程** = 3D 历史沉浸式场景项目。两边的具体施工单与文件名只在各自仓库内落盘，不进入公开站。
- 本包不复制公众号全文，不新增来源编号（来源清单预算已近上限），来源用 W01–W11 编号在包内互引。

机检命令（在仓库根目录）：

```bash
python -X utf8 tools/validate_platform.py
python -X utf8 tools/audit_agent_surface.py --check
python -X utf8 tools/intake_check.py
python -X utf8 tools/public_paths_check.py
```

---

作者：池鱼cy · 让AI更会用AI