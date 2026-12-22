# 开源发布整改的参考原型对照

本文登记本项目开源发布整改（许可证、社区规范、README、网站外链、公开靶子、CI 与引用元数据）每一项对应的**外部参考原型**与取舍。规则：没有原型对照的做法不直接照搬；原型只能证明“成熟项目怎么做”，不能替代本仓库自己的门禁与实测。

所有原型均按固定 commit 或抓取时点快照核对；原文文件不入库，SHA-256（LF 归一）、行数、首尾行摘录登记在 `evidence/opensource_reference_prototypes.json`（schema `opensource_reference_prototypes/v1`）。核对方式：`curl` 拉取对应 commit 的原文件，归一 `\r\n` 为 `\n` 后算 SHA-256。

## 一、原型清单与来源编号

| 来源 ID | 原型 | 固定版本 / 抓取日 | 参考了什么 | 许可证 / 协议归属 |
|---|---|---|---|---|
| S101 | [microsoft/generative-ai-for-beginners](https://github.com/microsoft/generative-ai-for-beginners) | commit `899f0de4`（2026-12-22 API 实查） | README 徽章矩阵、社区求助入口、clone 体积提示、`CODE_OF_CONDUCT.md` 社区文件约定、`validate-markdown.yml` 断链检查、`curriculum-build-validation.yml` “先删旧产物再构建再校验”防过期思路、`stale.yml` 与 `welcome-pr.yml` 社区自动化；Actions 以完整 commit SHA 固定 | MIT（代码）；仓库内容许可按上游文件 |
| S102 | [huggingface/agents-course](https://github.com/huggingface/agents-course) | commit `cab39fb8`（2026-12-22 API 实查） | 课程型开源仓库许可证选型（`LICENSE` 为 Apache-2.0，GitHub 原生识别）与课程入口结构 | Apache-2.0 |
| S103 | [Contributor Covenant 2.1 中文版](https://www.contributor-covenant.org/zh-cn/version/2/1/code_of_conduct/code_of_conduct.md) | 2026-12-22 抓取，87 行 | `.github/CODE_OF_CONDUCT.md` 行为准则正文与四级处理方针；监督联系方式使用 GitHub 私密报告链接（不用私人邮箱） | CC BY-SA 4.0（文本按上游要求保留出处与链接） |
| S104 | [citation-file-format 官方 JSON Schema](https://raw.githubusercontent.com/citation-file-format/citation-file-format/5782ad497a1ccdbff78c3ef03cd27841017095a7/schema.json) | commit `5782ad49` | 根目录 `CITATION.cff` 字段、类型、日期与 `license` 枚举校验 | Apache-2.0（schema 本身） |
| S105 | [Creative Commons BY-NC-SA 4.0 legalcode](https://creativecommons.org/licenses/by-nc-sa/4.0/legalcode.txt) 与 [GitHub 许可证列表](https://api.github.com/licenses) | 2026-12-22 抓取 | 核实 CC BY-NC-SA 4.0 的法律文本，以及 GitHub Licensee 原生识别的许可证集合（不含任何 `cc-by-nc-*`） | CC 官方文本 |
| S108 | [Creative Commons BY 4.0 legalcode](https://creativecommons.org/licenses/by/4.0/legalcode.txt) 与 [GitHub choosealicense 许可证目录](https://github.com/github/choosealicense.com/tree/gh-pages/_licenses) | 2026-12-22 抓取，396 行 | 根目录 `LICENSE-CONTENT`（讲义与文档 CC BY 4.0 全文）；确认 choosealicense 收录 `cc-by-4.0` 而不收录 `cc-by-nc-sa-4.0` | CC BY 4.0 |
| S106 | [datawhalechina/hello-agents](https://github.com/datawhalechina/hello-agents)（`S79`） | commit `8e7cfaac`（与本仓库拆解报告一致） | 开源协议在 GitHub 上的实际显示结果（`LICENSE.txt` 为 CC BY-NC-SA 4.0 → GitHub API 识别为 `Other / NOASSERTION`）；第 7 章 `code/chapter7/` 作为第 9 站公开靶子的原型仓库 | CC BY-NC-SA 4.0 |
| S107 | [GitHub 社区资料文件官方说明](https://docs.github.com/zh/repositories/managing-your-repositorys-settings-and-features/customizing-your-repository/about-community-profile) | 2026-12-22 文档约定 | GitHub 自动识别的社区文件位置（`CODE_OF_CONDUCT.md`、`CONTRIBUTING.md`、`LICENSE`、`README.md`、`SECURITY.md` 在根目录、`docs/` 或 `.github/` 均识别） | GitHub Docs |

## 二、逐项对照：原型怎么做 → 本项目怎么做

| 整改项 | 原型中的具体做法（证据位置） | 本项目的落地 | 不照搬原型的地方与理由 |
|---|---|---|---|
| 代码与讲义双许可证 | `generative-ai-for-beginners` 根目录 `LICENSE` 为标准 MIT 21 行（S101，`LICENSE` 1–21 行），GitHub API 返回 `spdx_id: MIT`；`agents-course` 根目录 `LICENSE` 为 Apache-2.0（S102）。相反，hello-agents 根目录用 `LICENSE.txt` 放 CC BY-NC-SA 4.0（S106），GitHub API 返回 `spdx_id: NOASSERTION` | 根目录 `LICENSE` 放 **MIT** 正文供代码与工具脚本使用；讲义、评测题与说明文档采用 **CC BY 4.0**，全文放 `LICENSE-CONTENT`（避免 `LICENSE` 混入非标准文本导致识别失败）。CFF 用 `license: [MIT, CC-BY-4.0]` 表达双许可 | 不用 `CC BY-NC-SA 4.0` 做整库主协议：一非 GitHub 原生识别，二非商业条款会阻碍企业内训与教材引用；对从 hello-agents 读到的机制只做思想与行号引用并注明上游 CC BY-NC-SA 4.0 |
| 行为准则 CODE_OF_CONDUCT | `generative-ai-for-beginners` 根目录 `CODE_OF_CONDUCT.md` 只有 9 行，直接指向 Microsoft 自家行为准则并留联系邮箱（S101）；Contributor Covenant 2.1 中文官方文本含完整承诺、准则、四级处理方针（S103） | 采用 Contributor Covenant 2.1 中文全文（`.github/CODE_OF_CONDUCT.md`，保留 CC BY-SA 4.0 出处声明），监督渠道用本仓库已有的 Security 私密报告链接（不公开个人邮箱） | 放 `.github/` 而非根目录：遵守本仓库根目录文件白名单门禁，GitHub 同样能自动识别（S107） |
| README 入口与信任信号 | `generative-ai-for-beginners` README 顶部缩略图 + license/contributors/issues/PRs/PRs-welcome/stars 徽章（S101 README `:1-14`）；明确写出前置环境、Fork 指引、提问与求助入口（同文件 Getting Started / Meet Other Learners 小节） | 顶部加在线浏览、License、CI 状态、Python 3.10+ 徽章；补一段简短 English Overview；明确“锚点快照不随仓库分发”边界；补“参与贡献与问题反馈”“引用与致谢”“许可证”三节与 BibTeX | 不堆叠 stars/forks 社交计数徽章刷观感，不引入第三方统计追踪像素；不照搬多语言翻译矩阵（无维护人力） |
| 网站到 GitHub 的闭环 | hello-agents 在线阅读站（docsify）与 GitHub 仓库互链，页面有 GitHub Project 徽章（S106 `README.md` 顶部）；成熟静态手册页顶栏均带源码仓库入口 | 顶栏加 GitHub 按钮，侧栏底部与页脚加仓库 / 提 Issue / Releases 链接；Hero 区补“在 GitHub 查看源码”与仓库徽标；OG / Twitter Card 元信息补齐 | 不接入 Giscus 评论区（需要第三方外部脚本，违反本站“零外链 JS / 离线 file:// 可用”原则） |
| 站点非内嵌文件链接 | 本站原有逻辑：非内嵌相对路径直接 `href="stations/.../repro/"` 跳 GitHub Pages，实测返回 404（本站实测） | 非内嵌 `.md`、`.py`、目录、JSON 等统一映射到 GitHub `blob/main/` 或 `tree/main/`；阅读器元信息栏加“在 GitHub 查看原文与勘误” | 不把 Python 脚本强行塞进单页阅读器执行（离线单文件原则不变） |
| CI 防网页过期与跑复现 | `curriculum-build-validation.yml`（S101，`:29-42`）核心思想：先删除旧构建产物，重新构建，再验证新产物；`validate-markdown.yml`（S101）对 PR 跑 Markdown 断链检查；Actions 固定完整 SHA 并加注释版本 | 在 CI 与 `tools/validate_platform.py` 中：① 比较 `build_index.py` 生成的 HTML 与已提交的 `index.html` 是否一致，不一致直接报错并提示重跑；② 跑全部 11 个不依赖第三方包的复现脚本自测与预期输出比对（第 8 站框架复现另需锁定 venv，不进默认离线 CI）；③ `actions/checkout` 与 `actions/setup-python` 固定已核实的 commit SHA；④ 新增 PR welcome 留言工作流（参考 S101 `welcome-pr.yml`） | 不引入 `stale.yml` 自动关闭长期未动 Issue（本项目冷启动阶段 issue 少，自动关 issue 反而劝退第一批用户）；不引入全量外链 HTTP 扫描作为必过门禁（网络抖动易误报，改用已有本地相对链接门禁） |
| 引用与 Release 元数据 | `hello-agents` README 末尾有 BibTeX 与 `https://github.com/...`（S106 README“引用”小节）；CFF 官方 schema 要求 `authors`/`cff-version`/`message`/`title`（S104） | 根目录 `CITATION.cff`（version `1.0.0`、date-released `2026-12-22`、repository-code、keywords、双 license 数组），README 同步给 BibTeX | 不伪造 DOI 或 Zenodo 记录（未实际归档到 Zenodo 就不写） |
| 第 9 站综合实战靶子 | 原第 9 站要求“参考项目副本”，但参考项目不随仓库分发，外部学习者无副本可用（只有本仓库自带的 50 条合成 fixture 评分器） | 保留原参考项目路径（标注“仅作者本机可跑”），新增**公开靶子路径**：`datawhalechina/hello-agents` 固定 commit `8e7cfaac` 的第 7 章 `code/chapter7/`，重点靶子 `my_calculator_tool.py`。实测在无需任何 API Key 的前提下复现 `-5 + 3`、`10 - -2`、`__import__` 探测等真实失败，并给出如何映射到原选项 A/B 和评分 rubric | 不把 hello-agents 第 7 章代码整体复制进本仓库（避免 CC BY-NC-SA 4.0 代码混入 MIT 代码目录造成许可污染）；给命令让学习者自行 clone 到 `.ctx/` 或仓库外目录 |

## 三、公开靶子实测记录（【验】）

靶子：`datawhalechina/hello-agents` commit `8e7cfaac1449512e12d85d8bf10271bfa39a8b9e`，文件 `code/chapter7/my_calculator_tool.py`（62 行，LF 归一 SHA-256 前 16 位 `e036bf0433f3b7a4`）。

在本地用桩模块替代 `hello_agents.ToolRegistry` 后直接导入原文件运行（不修改原文件），实测输出：

| 输入表达式 | 实际返回 | 问题诊断 |
|---|---|---|
| `2 + 3` | `'5'` | 正例正常 |
| `sqrt(16)` | `'4.0'` | 白名单函数正常 |
| `-5 + 3` | `'计算失败，请检查表达式格式'` | `_eval_node`（`:33-49`）没有处理 `ast.UnaryOp`（`ast.USub` / `ast.UAdd`），`None + 3` 抛异常 |
| `10 - -2` | `'计算失败，请检查表达式格式'` | 同上，负号字面量触发失败 |
| `1 / 0` | `'计算失败，请检查表达式格式'` | 第 `:30` 行裸 `except:` 把除零错误和语法错误混成同一个模糊字符串，模型无法根据错误信息自我纠正 |
| `foo(1)` | `'计算失败，请检查表达式格式'` | `_eval_node` 未命中分支隐式返回 `None`，或节点不存在属性触发 `AttributeError` 后被吞掉 |
| `__import__('os').system('echo hi')` | `'计算失败，请检查表达式格式'` | 本例未执行到危险调用（因 `node.func` 是 `Attribute` 触发 `AttributeError` 被吞）；但 `_eval_node` 对 `ast.Call` 直接访问 `node.func.id`（`:43`），缺少显式节点类型与参数个数校验 |

这组缺陷刚好覆盖第 3 站工具契约、第 4 站错误分类与反馈循环、第 7 站正负例与边界黄金集，且**完全离线、无需 API Key、clone 一个公开仓库即可开始**，适合作为外部学习者的第 9 站统一实战起点。

---

作者：池鱼cy · 让AI更会用AI
