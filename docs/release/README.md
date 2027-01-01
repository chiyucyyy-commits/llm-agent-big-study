# 对外发布资产包（v1.2.0）

> 状态：仓库侧文案与版本元数据已备齐，**尚未对外发布**。R9 的渠道选择（掘金 + 知乎 / V2EX + 即刻）与发布时间由维护者确认；R10 的远端 tag、GitHub Release 页面与 Pages 验收，以及 R11 的仓库页面创建，均在对外发布窗口执行。
>
> 本目录登记为 `tools/build_index.py` 的非内嵌归档，不进入首页阅读器，也不占内嵌 Markdown 预算。

| 项 | 文件 | 用途 | 当前状态 |
|---|---|---|---|
| R9 | [r9-launch-article.md](./r9-launch-article.md) | 两渠道共用的首发主稿、标题/摘要/标签与渠道适配提示 | 正文就绪，待渠道拍板 |
| R9 | [r9-hello-agents-reconciliation.md](./r9-hello-agents-reconciliation.md) | hello-agents 第 7 章公开靶子复现对账稿（非广告，优先 Discussions） | 正文就绪，待发布 |
| R10 | [v1.2.0-release-notes.md](./v1.2.0-release-notes.md) | `v1.2.0` Release Notes 正文（可直接粘贴到 GitHub Release） | 正文就绪；`CITATION.cff` 与本地 tag 已对齐 |
| R11 | [r11-community-seeds.md](./r11-community-seeds.md) | 10 条 ≤1 小时 good-first-issue 模板、3 个 Discussions 分类与欢迎帖 | 模板就绪，待仓库页面创建 |

## 维护者发布前核对

- [x] `CITATION.cff` 为 `version: 1.2.0`、`date-released: "2027-01-01"`，既有 `v1.1.0` tag 未改动
- [x] 本地 `v1.2.0` tag 指向发布提交，`git describe --tags --exact-match` 可核对
- [x] 全量门禁 exit 0，工作树干净（证据与数字见 `docs/audits/2027-01-01-retrospective.md` §14.3）
- [ ] 推送发布提交与 `v1.2.0` tag 到 `origin`（对外动作，需维护者确认）
- [ ] 用 [v1.2.0-release-notes.md](./v1.2.0-release-notes.md) 创建 GitHub Release，并打开 Pages 首页核对
- [ ] 选定 R9 两个渠道，按 [r9-launch-article.md](./r9-launch-article.md) 发布同一篇主稿；在 hello-agents Discussions 发布对账稿
- [ ] 在 GitHub 页面创建 3 个 Discussions 分类与 10 条种子 Issue，贴好 `good first issue` 标签
- [ ] 发布后在 R12 月度复盘中记录渠道链接、traffic referrer 与互动数据
