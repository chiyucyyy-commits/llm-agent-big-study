# 对外发布资产包（v1.2.0）

> 状态：2027-01-01 已执行 GitHub 侧发布与仓库社区建设；R9 两渠道首发主稿按维护者后续指示**暂缓**，未在掘金、知乎、V2EX、即刻发布。
>
> 本目录登记为 `tools/build_index.py` 的非内嵌归档，不进入首页阅读器，也不占内嵌 Markdown 预算。

| 项 | 文件 | 用途 | 当前状态 |
|---|---|---|---|
| R9 | [r9-launch-article.md](./r9-launch-article.md) | 两渠道共用的首发主稿、标题/摘要/标签与渠道适配提示 | 正文就绪；按维护者指示暂缓，不扩平台 |
| R9 | [r9-hello-agents-reconciliation.md](./r9-hello-agents-reconciliation.md) | hello-agents 第 7 章公开靶子复现对账稿（非广告，优先 Discussions） | 已发布 [Discussion #1150](https://github.com/datawhalechina/hello-agents/discussions/1150) |
| R10 | [v1.2.0-release-notes.md](./v1.2.0-release-notes.md) | `v1.2.0` Release Notes 正文（可直接粘贴到 GitHub Release） | 已发布 [Release v1.2.0](https://github.com/chiyucyyy-commits/llm-agent-big-study/releases/tag/v1.2.0) |
| R11 | [r11-community-seeds.md](./r11-community-seeds.md) | 10 条 ≤1 小时 good-first-issue 模板、3 个 Discussions 分类与欢迎帖 | 已创建 Issue #2–#11、3 个分类与欢迎帖 #12 |

## 发布后记录（2027-01-01）

- **推送**：`main` 与标签 `v1.2.0` 已推送到 `origin`，发布提交 `7504f92`；发布提交首个 `validate` run `53151676873` 在 `offline-checks` 失败（见下），修复提交 `ad5f2a3` 推送后 `validate` run `53154790909` 与 `pages build and deployment` run `53154789195` 均 success。
- **R10 Release**：GitHub Release id `506553361`，tag `v1.2.0`，标题「v1.2.0 · 验收层与离线自证」，正文取自 [v1.2.0-release-notes.md](./v1.2.0-release-notes.md)，4290 B，已发布（非草稿、非预发布）。
- **Pages**：`https://chiyucyyy-commits.github.io/llm-agent-big-study/` 返回 HTTP 200，下载片段包含「先做前测」「分站诊断画像」「把仓库交给你的 AI 编程助手」「头部教程对照」「45 分钟离线教学包」「21/21 个复现脚本」「86 篇」；curl 120 s 超时仅取到部分页面（1,672,256 / 2,587,208 B），未完成与本地 `index.html` 的完整字节哈希比对。
- **R11 标签与 Issue**：新建标签 `repro`、`docs`，复用 `good first issue`；创建种子 Issue #2–#11 共 10 条，全部 OPEN，均贴 `good first issue` 与对应 `repro` 或 `docs`。
- **R11 Discussions**：分类只保留 `Show and tell`（说明已更新）、`勘误`、`学习打卡` 3 个；「欢迎来到 LLM Agent Big Study：先跑 60 秒自证，再晒你的学习记录」[Discussion #12](https://github.com/chiyucyyy-commits/llm-agent-big-study/discussions/12) 已创建并置顶到 `Show and tell`。
- **R9 对账帖**：hello-agents `General` 分类发布 [Discussion #1150](https://github.com/datawhalechina/hello-agents/discussions/1150)。
- **R9 主稿**：未发布到任何外部内容平台；检查发现本地 Edge/Chrome 对掘金、知乎、即刻均无登录态，V2EX 停在 Cloudflare 校验，且维护者随后明确暂缓扩平台。
- **远端 CI 换行修复**：`validate` 首跑在 `tools/build_all.py --check` 失败（`input_changed` 250 项）；根因为本地 249 个 `w/crlf` 与 1 个 `w/mixed` 已跟踪文件的内容哈希被写入清单，而 Linux 检出为 LF。已将工作树统一为 LF（`git ls-files --eol` 1051 个文本文件全部 `i/lf w/lf`），并给 `prompt_lab/build_library.py`、`prompt_lab/evaluate_prompts.py` 的写文件补 `newline="\n"`，重建 `evidence/build_manifest.json`（inputs=1055）；`tools/build_all.py` 改用 `git ls-files` 枚举输入，排除未跟踪本地文件。

## 维护者核对清单

- [x] `CITATION.cff` 为 `version: 1.2.0`、`date-released: "2027-01-01"`，既有 `v1.1.0` tag 未改动
- [x] 本地 `v1.2.0` tag 指向发布提交 `7504f92`，`git describe --tags --exact-match` 可核对
- [x] 发布前全量门禁 exit 0，工作树干净（证据与数字见 `docs/audits/2027-01-01-retrospective.md` §14.3）
- [x] 推送发布提交与 `v1.2.0` tag 到 `origin`
- [x] 用 [v1.2.0-release-notes.md](./v1.2.0-release-notes.md) 创建 GitHub Release，并打开 Pages 首页核对（HTTP 200 + 新版关键词；完整字节哈希未验证）
- [ ] R9 两个渠道主稿：按维护者指示暂缓，未发布
- [x] 在 GitHub 页面创建 3 个 Discussions 分类、欢迎帖与 10 条种子 Issue，贴好标签
- [ ] 发布后在 R12 月度复盘中记录渠道链接、traffic referrer 与互动数据
