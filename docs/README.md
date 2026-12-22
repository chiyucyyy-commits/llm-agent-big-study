# 文档索引与放置规则

本目录集中存放项目级的路线、来源、边界与审计文档。学习正文仍放在各站目录，提示词库说明放在 `prompt_lab/`，避免同一内容在多处维护副本。

## 核心导航

| 文档 | 内容 |
|---|---|
| [能力终点](./capabilities.md) | 学完能做什么（5 条可观察行为）与前测、后测设计 |
| [路线与对账](./roadmap.md) | 10 站定位、外部 9 站基线与参考项目五层地图两次对账 |
| [外部生态调研](./external_landscape.md) | 大厂公开实践、GitHub 高热项目与教学网站对照 |
| [来源清单](./sources.md) | 一手来源编号、固定版本、行号与 `REF:` 定位规则 |
| [误区清单](./misconceptions.md) | 19 条常见误区及对应诊断题 |
| [已知不确定](./known_uncertainties.md) | 继承自参考项目调研的边界与未核实项 |
| [覆盖差距](./coverage-gap.md) | 对外部路线与框架文档的差距检查（G 系列缺口） |
| [开源发布参考原型对照](./open_source_prototypes.md) | 许可证、社区规范、README、网站外链、公开靶子与 CI 整改的原型出处、取舍与实测 |

## 审计与维护记录

- [仓库审计与精简报告（2026-12-22）](./audits/2026-12-22-repository-cleanup.md)：当日代码与前端精简快照；后续审计也放在同一审计目录，按日期与英文短标题命名。
- 历史变更记录见根目录 [CHANGELOG](../CHANGELOG.md)。

## 文件该放哪里

| 类型 | 位置 | 约束 |
|---|---|---|
| 仓库入口与变更记录 | 根目录 `README.md`、`CHANGELOG.md` | 根目录不再新增零散 Markdown |
| 社区规范文件 | `.github/` | 行为准则、贡献指南、安全政策、Issue/PR 模板、工作流；GitHub 自动识别，不进站内阅读器 |
| 许可证与引用元数据 | 根目录 `LICENSE`、`LICENSE-CONTENT`、`CITATION.cff` | `LICENSE` 为代码 MIT 标准全文（供 GitHub 识别）；`LICENSE-CONTENT` 为讲义与文档 CC BY 4.0 全文；非 Markdown 不受根目录白名单限制 |
| 项目级正文与专题文档 | `docs/` | 用中文标题或英文小写短横线文件名，需在 `tools/build_index.py` 的 `DOC_GROUPS` 登记 |
| 时点性审计报告 | 审计专题目录 | 文件名以日期开头、后接英文小写短横线短标题，标注快照性质，不冒充长期结论 |
| 学习站讲义、复现与诊断题 | `stations/<站>/` | 固定五件套，不拆到其他目录 |
| 试卷、rubric 与评分脚本 | `eval/` | 改动判据或观察点须同步写入 `CHANGELOG.md` |
| 提示词正文与双语库 | `prompt_lab/prompts.json` | 唯一手改源；`library.md` 由 `build_library.py` 生成，不手改 |
| 非提示词思路与跨批归纳 | `prompt_lab/notes/` | 放长期可读的归纳文档 |
| 材料批次盘点与闭环过程稿 | `prompt_lab/batches/` | 原始分片放 `prompt_lab/shards/`，台账落点同步改 `data/intake_ledger.json` |
| 调研报告 | `research/` | 标明固定 commit 或访问日期，附证据文件 |
| 运行证据与快照 | `evidence/` | 已冻结的预注册文件、脚本与运行日志不得回写 |
| 本机草稿、备份、聊天记录原始导出 | 本地 `.ctx/`（已忽略） | 不上传；密钥、Cookie、`.env`、微信导出文件禁止入库 |

## 提交前自检

```powershell
python -X utf8 tools/repo_hygiene_check.py --selftest
python -X utf8 tools/repo_hygiene_check.py
python -X utf8 tools/build_index.py
python -X utf8 tools/validate_platform.py
```
