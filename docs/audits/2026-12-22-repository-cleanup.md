# 审计与精简报告（2026-12-22）

> 归档说明：本文件为 2026-12-22 当日审计快照，正文路径与“尚未提交”等表述记录当日状态；当前文档已按仓库新布局归入 `docs/` 与 `prompt_lab/` 子目录。

结论先行：这次把“提示词库四重副本”收敛为 `prompt_lab/prompts.json` 单一真源，把首页里手写的统计、站名、契约数字改为构建期从数据注入，删除 4 个无引用或依赖已不存在外部目录的一次性脚本，并修掉前端 6 类补丁层问题的根因。非教学程序源码从 10,648 行降到 6,486 行（−39.1%），按 LF 归一的源码字节从 651,437 B 降到 320,827 B（−50.8%）；剩余代码主要是前端交互、验证门禁与冻结证据脚本，继续砍行数会损失功能或破坏预注册完整性，因此停在“删重复、删死代码、修根因”的边界，没有为凑比例删功能。

## 一、基线与验证方法

- 回退点：git tag `baseline-audit-20261222`（基线提交 `962cfa8`）。本轮改动尚未提交，可用 `git diff` 审阅或回退到该 tag。
- 运行环境：Windows PowerShell 7，Python 固定 `python -X utf8`；页面由 `tools/build_index.py` 生成单文件 `index.html`，无后端、无数据库、无第三方运行时依赖。
- 基线实测（改动前）：非教学程序源码 10,648 行 / 651,437 B（统计口径：`.py/.js/.css/.html`，排除教学 `stations/`、生成物 `index.html`、未跟踪审计目录与虚拟环境目录，LF 归一行尾；下同）；其中提示词数据模块 `entries_*.py` 7 个共 3,542 行 / 301,349 B，`slot_labels.py` 171 行 / 9,269 B，`translations_en.json` 71 行 / 153,168 B。基线 7 套 Playwright 脚本退出码均为 0，但复查 JSON 发现其中 2 套的 `all_pass` 实为 false（后文详述）；平台校验、审计、入库校验、个人路径校验通过，13/13 教学复现通过。
- 自建首次用户跨屏 E2E：1440 桌面完整旅程、1024/768/360 宽度溢出与顶栏、390 移动菜单/面板/阅读器抽屉、reduced-motion、性能三次中位数；脚本位于本地审计目录，本轮新增“叠层 Esc”“全文搜索兜底”“搜索耗时”“主题即时切换”四项回归断言。
- 原始输出、截图、前测/后测哈希与 JSON 结果均保存在本地审计目录，未混入公开文档；关键前后对比见第五节。

## 二、机制逐项审计

| 机制 | 位置 | 判定 | 依据 |
|---|---|---|---|
| 提示词数据层（4 份副本） | `entries_*.py`、`translations_en.json`、`slot_labels.py`、`prompts.json` | **删源，保留唯一源** | 删除前逐字段比对：7 个 entries 模块拼出的 64 条与 `prompts.json` 全字段一致；英文表 64 条与 `optimized_text_en` 一致；157 个槽位标签已内嵌。保留 `prompts.json`，重写 `build_library.py` 只校验并生成 `library.md`；重构后 `library.md`、评测证据 JSON 与基线 git 内容均无 diff，`prompts.json` 第二轮构建后无 diff（幂等）。 |
| 前端全文缓存 | `app.js` `DOC_LC` | **保留** | 首次搜索将 80 篇文档小写缓存到内存；冷启动实测处理 7.2 ms（638 KB 文档，含渲染 40 条结果），比重复转小写更省；无失效问题（文档静态内嵌）。 |
| 前端卡片池 | `app.js` `plPool` + FLIP | **保留** | 复用卡片 DOM 做筛选/语言切换动画，删除会引入重渲染闪烁并改掉既有交互验收；本轮只去掉重复 label/order 定义，未动池化本体。 |
| 搜索防抖队列 | `app.js` 110 ms `setTimeout` | **删除** | 页面内实测全量同步搜索 7.2 ms，110 ms 防抖只增加输入到结果的延迟；基线 E2E `fill` 到可见结果 216 ms，改动后 127 ms（差值含 Playwright 操作开销），输入处理本身 7.2 ms。 |
| 命令面板焦点重试 | `app.js` rAF + 50 ms + 160 ms 三次 focus | **删除，改同步 focus** | 隔离实验发现 reduced-motion 下点击后 0 ms 读到的 `activeElement` 为空、80 ms 后仍为空，但 `visibility` 已是 visible；继续查样式链发现根因是全局 `prefers-reduced-motion` 规则把 `transition-duration` 设为 `.01ms`（非 0），`visibility` 过渡在首帧仍是 hidden，导致 `focus()` 静默失败。把 reduced-motion 下过渡时长与延迟都改为 `0s` 后，同步 `focus()` 立即命中 `paletteInput`，三重重试可删。 |
| 阅读器搜索打开方式 | `openDocSearch` 用 `location.hash` + 140 ms 延时 | **删除定时同步** | 改为同步 `switchDoc("README.md")` + 设值 + `runSearch()` + `focus()`；`historyPushed=false`，返回不污染历史。 |
| 叠层 Esc 处理 | 输入框 keydown 与 document keydown 两处 | **合并为一处** | 基线复现：阅读器打开时 Ctrl+K 打开面板，再按 Esc 会同时关闭面板和阅读器并清空 hash；根因是输入框先 `close()` 移除了 `pal-open`，事件继续冒泡到 document 落入阅读器分支。删除输入框 Esc 分支，由 document 统一按“面板→灯箱→阅读器”顺序消费；回归实测第一次 Esc 后 `pal:false, reader:true, hash 保留`，第二次 Esc 才关闭阅读器。 |
| 主题切换过渡守卫 | `vibeSetSkin` 注入全局禁过渡 style + 双 rAF | **删除，改 CSS 根因** | 根因是 `body` 与 `.topbar` 自带 `background-color/color` 过渡；删除这几条过渡后直接 `setSkin()`，点击 night 后立即读取 `body` 背景已是 `rgb(13,17,23)`，页面内无守卫 style；顺带消除首屏已存 night 主题时的颜色过渡。 |
| 滚动揭示双机制 | `IntersectionObserver` + `scroll/resize` sweep | **删 sweep，只留 IO** | 两套机制同时改 `.rv/rv-in` 状态，且 sweep 每次滚动遍历 `querySelectorAll(".rv:not(.rv-in)")`。删除后全套 UI 与 E2E 验证滚动到底无残留隐藏元素。 |
| 前端动效偏好查询 | `VIBE_RM`、`VIBE_FINE`、`plReduceMotion` 三套 | **合并为一个声明提前的 `reducedMotion()` / `finePointer()`** | 原 `VIBE_RM` 初始化晚于提示词渲染，所以另写 `plReduceMotion` 绕开；统一为脚本顶层常量与函数声明，初始化顺序不再敏感。改造中曾把极性写反，被回归套件与 E2E 立即抓出（正常模式不触发 ripple/reveal、reduced 模式反触发），已修正并复测。 |
| 配置：audit `--check` 写报告 | `tools/audit_agent_surface.py` | **修根因** | `--check` 只读、`--report` 才写 `evidence/agent_surface_report.json`；同时删除用 monkeypatch 拦截 `Path.write_text` 再 importlib 导入 `build_index` 的绕路（`build_index` 导入本无写副作用），改为直接导入取 `DOC_GROUPS`。 |
| 配置：模板/构建器重复数字 | `body.html`、`build_index.py` | **删手写副本** | 文档数、10 站/21 节点/43 关系/13-13 复现/64 提示词/100 来源/19 误区、概念图 aria、来源范围、静态契约句、提示词来源分布、侧栏十站全部由 `build_index.py` 从 `prompts.json`、`roadmap.json`、`sources.md`、`misconceptions.md`、`repro_runs.json`、评测报告与 `DOC_GROUPS` 计算注入；删除 `PROMPT_COUNTS` 与自检正则；`STATIONS` 只保留在 `build_index.py`，校验脚本改为导入。 |
| 配置：提示词标签重复 | `app.js` 五组硬编码标签/顺序 | **下沉到唯一源** | 来源/处置/形态标签与顺序写入 `prompts.json` 的 `taxonomy`，前端直接用 `PROMPT_TAXONOMY` 的 key 顺序；`build_index.py` 同时用它们生成文案与校验枚举。 |
| 配置：`intake_check.py` 死分支 | `--report` 与 `--check` 输出完全相同 | **删除死分支** | 保留 `--check` 兼容参数，有错误始终退出码 1；入库检查输出与基线一致。 |
| 依赖 | 运行时 | **保留零依赖** | 项目运行只依赖 Python 标准库与浏览器；Playwright 仅用于 UI 测试，Ollama 仅用于冻结的个人 A/B 证据脚本；第 8 站 `.venv` 已在 gitignore，不计入产品依赖。 |
| 扩展层：一次性脚本 | `build_anchor_snapshot.py`、`build_known_uncertainties.py`、`local_blind_review.py`、`render_tests.py` | **删除** | 前两者依赖的外部目录 `../参考项目` 在此机器不存在，均为一次性快照/文档生成脚本；`local_blind_review.py` 全仓 0 引用；`render_tests.py` 0 引用且重跑会改写 `eval/pre_test.md`，与 JSON 真源不一致（基线工作区唯一脏改动即由它产生，已恢复并删除）。`known_uncertainties.md` 首行说明同步改为静态快照，不再指向已删脚本。 |
| 冻结证据脚本 | `run_ab.py`、`run_ab_v2.py`、`eval_cases*.json`、`run_personal_ab_ollama.py` | **不合并** | 预注册文件固定了这些文件的 sha256，修改任一字节会让 `personal_paths_check.py` 失败；`run_personal_ab.py` 与 ollama 版本近乎重复，但属于证据完整性约束下的必要保留，明确记录为“不可去重项”。 |
| 教学复现脚本 | `stations/*/repro/` 13 个 py + 1 个 ps1 | **保留** | 它们是课程功能本体（重试、超时、幂等、缓存命中等教学案例故意演示这些机制），不是产品冗余；本轮未改，最后重跑 13/13 通过。 |

## 三、结构性问题与根因修复

1. **单一真源塌缩**：提示词从“entries 源码 + 英文 JSON + 标签表 + prompts.json + library.md 生成物 + 首页内嵌”六层收敛为 `prompts.json`（唯一手改源）→ `build_library.py` 校验并生成 `library.md` → `build_index.py` 生成页面与 `PROMPTS` 载荷。`library.md` 是确定性生成产物，保留内嵌（334 KB）是为了让文档阅读器与全文搜索保持单一路径；删除它会引入第二套前端渲染逻辑，反而增加同步风险，因此明确保留并作为已知体积权衡记录。
2. **构建器/校验器绕路**：数字不再在 `body.html` 手写后靠审计正则兜底，而是构建时单点生成，缺占位符或数据文件缺失直接构建失败；审计只核对输出页面与 README/说明文档里的可见承诺。
3. **前端补丁层清理**：叠层 Esc、焦点三重重试、hash+定时器打开搜索、皮肤禁过渡守卫、揭示双机制、三套动效偏好查询全部按根因处理；删除重复 CSS：`.reader` 两处定义合并为一处，`.stats` 旧基础规则删除，重复的 900/760/560/reduced/print 媒体查询合并为各一份，删除与新卡片设计冲突的 761–900 旧统计分隔规则；`--g-surface/--g-ink/--g-accent` 与通用 token 重复项删除，只保留夜间确有差异的 3 个图专用色。
4. **语义错位**：顶栏按钮写“搜索文档”，实际打开的命令面板只搜章节/文档标题和命令，首次用户输入“上下文”返回 0 条。修复：命令面板在非空查询时始终提供“全文搜索「查询」”兜底动作，回车打开阅读器、预填并执行阅读器全文搜索；按钮/占位符/侧栏提示统一写明“搜索章节、文档、命令或全文”。实测“上下文”命中 40 条并聚焦搜索框。
5. **工作区无副作用**：`audit_agent_surface.py --check` 不再写带日期的报告文件；`render_tests.py` 删除后不再有工具偷改评测文档；构建脚本保持幂等。

## 四、项目指令审计

- 在项目根、上级项目库（深度 2）、上级代码目录（深度 1）均未发现 `AGENTS.md`、`CLAUDE.md`，也没有 `.cursor`、`.claude`、`.qoder` 等 Agent 规则目录。实际生效的指令面是：`README.md`、`prompt_lab/README.md`、`prompt_lab/intake_playbook.md`、`eval/personal_paths.md` 以及本地审计/校验脚本自身。
- 已消除的矛盾/过时指令：
  - `README.md`：旧“英文版见 translations_en.json”改为“中英双语唯一源 prompts.json，library.md 由 build_library.py 生成”；`STATION_DOCS / DOC_GROUPS` 双名单说法改为只登记 `DOC_GROUPS`；同时精简该行措辞把 README 压回 16,384 B 预算内。
  - `prompt_lab/README.md`：删除 entries 模块、translations、slot_labels.py 的描述与操作步骤，改为直接编辑 `prompts.json` 的 `entries`（含 `optimized_text_en`）与 `slot_labels`，运行 `build_library.py` 校验。
  - `prompt_lab/intake_playbook.md`：输出落点从 `entries_*.py` 改为 `prompts.json`；新增条目必须成对维护中英双语与槽位标签；删除“手改首页模板数字”的过时步骤，改为“首页派生数字由 build_index 生成，不手改模板”。
  - 入库台账与 4 个历史分片里的 `entries_notes_batch4.py#NOTE-*` 落点统一迁移为 `prompts.json#NOTE-*`。
- 保留下来的约束都有可执行校验兜底：README 提示词条数/来源分布/节点数/站点数、`prompt_lab/README.md` 与 `library.md` 条目数、文档路径引用存在性、未登记 Markdown、`evidence.json` 证据字段合同、Markdown 预算（既有上限不变）、公开版禁词/本地路径/写作时间戳 lint、预注册哈希完整性、首页嵌入全部文档与无残留占位符。

## 五、隔离实验与前后对比

| 项目 | 改动前（基线实测） | 改动后（复测） | 说明 |
|---|---|---|---|
| 叠层 Esc：阅读器 + 面板 | 面板和阅读器同时关闭，hash 变空 | 第一次 Esc 仅关面板，阅读器与 hash 保留；第二次 Esc 关阅读器 | E2E 回归用例 `escape_layers_close_palette_then_reader` 通过 |
| 命令面板打开即焦点 | reduced-motion 下点击后 `activeElement` 为空，约 80 ms 后仍为空 | `activeElement` 立即为 `paletteInput`（普通与 reduced 均通过） | 根因是 reduced 规则 `.01ms` 过渡时长；改为 `0s` 后同步 focus 成功 |
| 顶栏搜索“上下文” | 命令面板 0 结果 | 首项“全文搜索「上下文」”，回车打开阅读器并命中 40 条 | 新增 E2E 用例通过 |
| 阅读器全文搜索延迟 | `fill` 到结果可见 216 ms（含 110 ms 防抖） | 页面内事件处理 5.2–7.2 ms；`fill` 到结果可见 86–127 ms | 去掉防抖与定时器；外部耗时含 Playwright 操作开销与机器负载波动，非纯搜索耗时 |
| 皮肤切换 | 注入/移除全局禁过渡 style + 双 rAF | 无守卫 style；点击后立即 `body` 背景 `rgb(13,17,23)`，grain 正常 | 更新后的 `skin_switch_immediate_night_grain` 通过 |
| reduced 内容/阅读器 | 基线 24 个动画目标 `.rv` 由 IO 控制；本轮曾因极性写反退化并被测试抓出 | 修正后 reduced 下 `.rv=0`、隐藏元素 0、阅读器 500 ms 内可见 | 失败实验证据保留在本地审计目录 |
| 提示词库构建 | entries + translations + labels 合并 | 只读 prompts.json；library.md 哈希与基线一致；第二次运行 prompts.json 哈希不变 | 词条数 64、双语 64、10 类、来源分布与基线一致 |
| 平台校验 | ok=true | ok=true（新增审计报告后仍通过；公开 lint 0 命中） | 含 audit/intake/personal_paths 三个子校验与 13 个复现脚本结果 |
| UI 回归 7 套 | 脚本退出码均为 0，但复查 JSON 发现 `eval_a_ui`（2 项）与 `eval_r8_ui`（2 项，含硬编码 52 条）`all_pass=false`：历史断言统计 `.pcard` DOM 总数而非可见卡，且 200 ms 采样落在离场动画中 | 修正断言语义（可见卡 `.pcard:not([hidden])`、等动画结束、当前 64 条）后复跑：7 套全部 `all_pass=true`，合计 114 项（34/17/15/8/14/13/13）；真实过滤计数：类别合计 64、平台来源 13、系统契约×参考项目 8 | 基线“全部通过”是退出码假象，属于被误以为已存在的能力；本轮未改产品过滤逻辑 |
| E2E 35 项 | 30/32 通过（另 2 项为脚本选择器 bug 与焦点缺陷） | 35/35 通过（含 reduced 三项、全文兜底、叠层 Esc、主题即时切换、移动菜单/抽屉、四档宽度不溢出、控制台 0 报错） | 新增 5 项检查后共 35 项，最终一轮全部通过 |
| 性能中位数 | DCL 650 ms / load 652 ms / DOM 2758 / outerHTML 1,146,883 字符 | 最终构建复测：DCL 500 ms / load 501 ms / DOM 2759 / outerHTML 约 115.7 万字符（文件本身约 103.8 万字符；未嵌入本报告前一轮为 1,141,455 字符） | 单机噪声存在，测量期间机器另有后台渲染占用；新增报告使页面字符数略高于基线（约 +0.9%），不以体积换功能；只作同机参考，不是受控基准 |
| 源码规模 | 10,648 行 / 651,437 B | 6,486 行 / 320,827 B（−39.1% 行 / −50.8% 字节） | 不含教学 `stations/`、不含生成物 `index.html`、不含未跟踪审计目录与虚拟环境目录；按 LF 归一端到端可比 |
| 删除文件 | — | 删除 13 个文件共 4,062 行（entries 7 个 + slot_labels + translations + 4 个一次性工具）；tracked diff 34 files changed, 518 insertions, 4,780 deletions，另新增本报告 1 个文件 | `prompt_lab` 代码由 12 个文件 / 4,366 行降到 4 个文件 / 589 行；`tools/*.py` 3,273→2,952 行；前端模板 3,009→2,945 行 |

最终复测汇总：E2E 35/35；UI 7 套 114/114 且每套 `all_pass=true`；平台校验 `ok:true`、errors/warnings 均空；13 个教学复现全部 pass；`git status` 仅包含本轮预期改动与新增报告，`pre_test.md`、`library.md`、`evidence/prompt_library_eval.json` 与基线无 diff。原始 JSON 与日志保存在本地未跟踪审计目录，基线可用 git tag `baseline-audit-20261222` 复现。

## 六、首次用户跨屏体验审计

- 覆盖宽度：1440 桌面、1024、768、390 移动（含触屏模拟）、360；所有宽度均无横向溢出（`scrollWidth == innerWidth`），顶栏子元素无重叠，移动阅读器抽屉可开合。
- 主要工作流均实走：首页 → 命令面板/顶栏搜索 → 打开文档 → 阅读器内 `/` 全文搜索 → 回车跳转命中 → 返回首页 → 前测文档 → 提示词库分类/来源/语言/文本搜索 → 概念图节点点选 → 主题切换与刷新持久化 → 侧栏滚动高亮与站点跳转 → 移动菜单与抽屉。
- 已消除的认知摩擦：顶栏搜索的“全文”承诺与实际不符（已补全文兜底并统一文案）；叠层 Esc 误关阅读器；reduced-motion 下焦点丢失；移动菜单测试选择器误判（实际 `body.nav-open` 与 `aria-expanded` 正常，已修测试而非改产品）；`docCount` 原先写死 77 与实际 80 不一致（已改为数据生成，加本报告后为 81）。
- 仍未做/未验证：未在 Firefox/Safari 实跑；未做真实读屏器走查与完整键盘 tab 顺序审计；未测试触摸手势（缩放/滑动）边缘场景；阅读器全文搜索仍是主线程同步扫描（当前 638 KB 文档约 7 ms，但文档继续增大时需要重新测量）；`library.md` 334 KB 内嵌使首屏 HTML 仍约 1.02 M 字符，这是明确的体积取舍。

## 七、按真实影响排序的发现清单

| 优先级 | 发现 | 类型 | 状态 |
|---|---|---|---|
| P0 | 阅读器叠面板按 Esc 同时关两层并清 hash，用户正在看的文档被误关且回退栈异常 | 已证实缺陷 | 已修，有 E2E 回归 |
| P0 | 提示词语料 4 处重复，其中 entries 源码 3,542 行、英文 153 KB、标签 171 行；任何改动要同步多处 | 结构性重复真源 | 已收敛为 prompts.json，有逐字段等价校验 |
| P1 | 顶栏搜索称“搜索文档”，输入中文概念“上下文”0 结果，误导用户以为无内容 | 交互语义错位 | 已修，有 E2E 回归 |
| P1 | reduced-motion 下过渡时长 `.01ms` 导致打开面板首帧仍隐藏、focus 静默失败，原实现用 3 次定时重试掩盖 | 根因缺陷 + 补丁层 | 已根因修复并删除重试 |
| P1 | 首页模板手写 10 处数字/侧栏/统计，docCount 已漂移（77 vs 80），靠审计正则事后拦截 | 重复配置/漂移 | 已改构建期注入 |
| P1 | `audit_agent_surface.py --check` 每次写入带日期报告，只读校验污染工作区；并用 monkeypatch 绕路导入构建器 | 工具副作用/绕路 | 已修 |
| P2 | 搜索防抖 110 ms 对 7 ms 的计算是纯延迟；打开阅读器搜索靠 hash + 140 ms 定时器 | 不必要队列/定时同步 | 已删 |
| P2 | 皮肤切换用全局禁过渡 style + 双 rAF 掩盖 body/topbar 过渡；reveal 同时挂 IO 与滚动 sweep | 补丁层/重复机制 | 已删根因/去重 |
| P2 | CSS `.reader`、`.stats`、5 组媒体查询重复；`--g-*` 6 个变量中 3 个与通用 token 重复 | 重复样式真源 | 已合并/删除 |
| P2 | 4 个一次性脚本（含依赖不存在外部目录、会改写评测 md 的渲染器）无引用或不可运行 | 死代码 | 已删除并更新说明 |
| P2 | 7 套既有 UI 脚本只看退出码会误以为全部通过：其中两套 `all_pass=false`（断言数 DOM 总数而非可见卡、写死旧条数、动画中采样），脚本本身不因失败返回非零 | 失效回归/误判 | 已修断言并复跑全绿，报告明确区分 |
| P2 | 项目指令文本仍描述旧 entries/translations/slot_labels 流程与“手改首页模板数字” | 过时/矛盾指令 | 已更新 README、提示词说明、入库方案与落点引用 |
| P2 | `library.md` 22.6 万字符 / 342 KB 被内嵌进单文件页面，与卡片数据同源重复 | 体积/重复展示权衡 | 明确保留：确定性生成物，避免第二套前端渲染逻辑；已记录边界 |
| P3 | 冻结预注册哈希导致 `run_ab.py`/`run_ab_v2.py`、双份 personal A/B 脚本无法去重 | 证据完整性约束 | 保留并记录，不可删 |
| P3 | 教学复现脚本占约 1,600 行且包含大量故意演示的重试/缓存/超时机制 | 教学功能本体 | 保留，不按产品冗余处理 |
| P3 | 缺少 Firefox/Safari、读屏器与触摸手势验证；性能非受控基准 | 未验证范围 | 在报告与验收结论中明确标注 |

## 八、验收命令与文件位置

- 构建顺序：`prompt_lab/build_library.py` → `prompt_lab/evaluate_prompts.py` → `tools/build_index.py`。
- 校验：`tools/validate_platform.py`（会串联 `tools/audit_agent_surface.py --check`、`tools/intake_check.py --check`、`tools/personal_paths_check.py --check`）；教学复现：`tools/build_repro_runs.py`。
- 页面回归：本地审计目录下的 E2E 脚本与 7 套既有 Playwright 套件；截图与 JSON 原始输出保存在同一审计目录，可逐项复核。
- 本报告已登记到 `tools/build_index.py` 的 `DOC_GROUPS`，会随 `index.html` 一起生成，因此文档阅读器里可直接打开本页；`CHANGELOG.md` 同步新增本轮条目。

---

作者：池鱼cy · 让AI更会用AI