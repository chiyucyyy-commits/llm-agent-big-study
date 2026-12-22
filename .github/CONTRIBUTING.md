# 贡献指南

感谢参与。本项目聚焦 LLM Agent 的可验证学习与工程实证：五层骨架（Prompt、Context、Harness、Loop、Graph）、第 0–9 站路线和提示词库。通用编程教学、框架全景横向对比和工具推广不在范围内。

## 仓库地图

| 目录或文件 | 职责 |
|---|---|
| `README.md`、`index.html` | 项目入口与单文件静态阅读器 |
| `docs/` | 项目级路线、来源、边界、误区与审计报告，索引见 `docs/README.md` |
| `stations/` | 第 0–9 站讲义、复现、锚点、失败样本与诊断题 |
| `eval/` | 前后测、判据、盲评 rubric 与评分脚本 |
| `prompt_lab/` | 提示词唯一源 `prompts.json`、评测脚本、`notes/` 归纳与 `batches/` 过程稿 |
| `data/` | 路线图数据与材料入库台账 |
| `research/` | 固定版本的外部项目拆解与指令面调研 |
| `evidence/` | 实跑快照、哈希链与证据报告（冻结文件不改） |
| `tools/` | 构建、评分与离线校验脚本 |
| `.github/` | 社区规范文件、Issue/PR 模板与持续集成 |

## 环境与常用命令

项目离线校验与大部分复现只依赖 Python 3.10+ 标准库。在仓库根目录执行：

```bash
python -X utf8 tools/build_index.py
python -X utf8 prompt_lab/build_library.py
python -X utf8 tools/validate_platform.py
python -X utf8 tools/repo_hygiene_check.py --selftest
python -X utf8 prompt_lab/run_ab.py --selftest
python -X utf8 prompt_lab/run_ab_v2.py --selftest
```

页面或 Markdown 变更后必须重跑 `tools/build_index.py`：新增或改名的非 `.github` 文档需要登记到 `tools/build_index.py` 的 `DOC_GROUPS`，否则构建会失败。提示词改动只编辑 `prompt_lab/prompts.json`，再运行 `prompt_lab/build_library.py`，不要手改生成的 `prompt_lab/library.md`。

## 文档与文件放置规则

- 根目录只保留入口、变更记录、许可证相关文件和构建配置；项目级 Markdown 放 `docs/`，一次性审计放 `docs/audits/` 并按 `YYYY-MM-DD-<英文短标题>.md` 命名。
- 提示词批次盘点与闭环过程稿放 `prompt_lab/batches/`，跨批次思路归纳放 `prompt_lab/notes/`；移动文件用 `git mv` 并同步 `data/intake_ledger.json` 和站内链接。
- 相对链接必须指向真实存在的仓库文件；代码块和正文中写仓库相对路径时，以仓库根目录为基准。
- 已冻结的预注册文件、评分脚本、运行日志和哈希链受 `tools/personal_paths_check.py` 保护，不得回写；需要修订时新建带版本的新文件并写明关系。
- 修改 `eval/` 中的判据、观察点或评分口径，必须在 `CHANGELOG.md` 记录变更原因与影响。

## 隐私与本地文件红线

- 禁止提交本机绝对路径（如 `<系统盘>:\Users\...` 这类个人目录）、本机用户名、真实姓名、会话数字 ID、`wxid_...`、微信聊天记录原始导出、Cookie、Token、API Key、私钥和 `.env` 文件。
- 公开署名统一为 `池鱼cy`；不在提交说明或文档里写内部旧项目代号或私有目录名。
- 本地草稿、历史备份 bundle、临时审计产物放在已忽略的 `.ctx/` 或其他仓库外目录；`git add` 前先看 `git status`。
- 推送前运行 `python -X utf8 tools/repo_hygiene_check.py` 与 `python -X utf8 tools/validate_platform.py`。门禁有遗漏时，先补规则再提交内容。
- 禁止把本地备份分支、`backup-*` 标签或包含未清洗历史的镜像强推到公开远端。

## 提交与 Pull Request

1. 一个 PR 只做一件逻辑上独立的事，说明动机、改动范围与验证证据。
2. 提交信息使用简短中文或英文摘要，说明改了什么、为什么改；不夹带私人目录、会话号或个人信息。
3. 同步更新受影响的链接、`DOC_GROUPS`、入库台账和 `CHANGELOG.md`（若涉及契约或口径变化）。
4. 在本地跑通上述离线命令，并在 PR 描述中勾选自检项；CI 未通过时先修根因，不要跳过检查。

## 社区行为与许可证

- 参与社区讨论、Issue、PR 即表示同意遵守《[行为准则](./CODE_OF_CONDUCT.md)》（Contributor Covenant 2.1）；辱骂、骚扰或泄露他人隐私的行为可通过安全政策中的私密入口报告。
- 提交 Pull Request 即表示你同意：你贡献的代码（Python / JS / CSS / 工作流等）按仓库根目录 [MIT 许可证](../LICENSE) 授权，文档与讲义内容按 [CC BY 4.0](../LICENSE-CONTENT) 授权。请不要粘贴许可证不兼容的第三方大段原文；引用外部项目机制时写清来源编号、固定 commit 与行号。
- 如果你从 `research/hello_agents/` 或上游 CC BY-NC-SA 4.0 材料中转引内容，需单独注明上游许可证，不能默认并入本仓库 CC BY 4.0 素材。

## 参考规范

本指南参考 GitHub 社区资料文件位置约定，以及高热开源项目的贡献实践：

- [GitHub Docs · Community profile 与社区健康文件](https://docs.github.com/en/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-community-profile)
- [datawhalechina/hello-agents](https://github.com/datawhalechina/hello-agents)
- [microsoft/generative-ai-for-beginners · CONTRIBUTING.md](https://raw.githubusercontent.com/microsoft/generative-ai-for-beginners/main/CONTRIBUTING.md)
