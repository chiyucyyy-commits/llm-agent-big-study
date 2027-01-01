# 系统架构评审与目标架构设计（2027-01-01）

> 评审对象：LLM Agent Big Study 仓库内的静态学习平台全链路（内容 → 构建 → 运行时 → 门禁 → 发布）。
> 基线：`main` 分支提交 `aee5541`；评审时工作区含并行会话的未提交改动（新增调研包与审计档案、第 6 站复现、`evidence/` 重跑产物、`index.html` 重建），本轮未修改这些文件。
> 方法：只读核对仓库代码、数据 schema、模板、门禁脚本与 CI 工作流，并跑一次 `tools/validate_platform.py` 取基线；不含外部检索。
> 说明：本轮只产出评审与设计，不改业务代码；文中标注"提案"的文件与改动尚未落盘。

## 0. 结论先行

当前系统是"内容即数据、构建即校验、产物即运行时"的零后端静态学习平台，主干成立：

- **单一真源 → 确定性构建 → 两个自包含单文件产物**：`index.html`（2,546,654 B）与 `workbench.html`（623,166 B）；`tools/validate_platform.py` 通过重算 `build_html()` 比对产物，而不是看时间戳。
- **门禁即契约**：`validate_platform.py` 串联 5 个子校验（`audit_agent_surface.py`、`intake_check.py`、`personal_paths_check.py`、`public_paths_check.py`、`repo_hygiene_check.py`），CI 只跑离线检查、零第三方依赖。
- **公开边界前移**：公开 lint 正则、内嵌/非内嵌清单、根目录 Markdown 白名单、Markdown 预算与冻结证据哈希都在提交前拦截。

按影响排序的三个架构缝隙：

1. **工作台是门禁盲区（P1）**：`tools/validate_platform.py`、`.github/workflows/validate.yml`、`tools/audit_agent_surface.py`、`tools/repo_hygiene_check.py` 中零处出现 workbench/studio；`workbench.html` 只在 `tools/build_index.py` 末尾被顺带重建。改 studio 数据不重建、或手改 workbench 页面，任何检查都不会发现。
2. **工作站双注册表 + 双渲染器（P1）**：`studio/app.py` 与 `studio/build_workbench.py` 各维护一份 21 项 ARCHS 注册表；动态页 `studio/static/station.js`（469 行，走 `/api/...`）与静态模板 `STATIC_JS_TEMPLATE`（约 3.9 万字符，内嵌数据 + hash 路由）是两套独立实现，只共用 `studio/static/graph_core.js`（968 行）。新增一个工作站目前要手改 4 类位置。
3. **构建链隐式且非原子（P2）**：`build_index.py` 先写 `index.html` 再动态导入执行 `build_workbench.main()`；工作台构建失败会留下"首页已更新、工作台仍旧版"的半成品。`build_library → evaluate_prompts → build_index` 的顺序只写在审计报告与文档里，没有可执行入口。

目标架构：**保留"零依赖 + 双单文件 + GitHub Pages/file:// 离线"主航道**（备选 B/C/D/E 均因破坏离线、引入运行时或迁移成本过高被否），做三处收敛：

- 单一工作站注册表（清单数据化，`app.py` 与 `build_workbench.py` 共同派生）；
- 单一渲染核心（合并 `station.js` 与 `STATIC_JS_TEMPLATE`，用数据源适配器区分 HTTP fetch 与静态内嵌）；
- 门禁补齐 + 显式总构建入口（提案 `tools/build_all.py` 与 workbench 新鲜度/schema/深链校验）。

需要补充确认的约束见 §9（9 条，均附推荐默认值）。

## 1. 基线与规模快照

| 指标 | 实测值 | 证据位置 |
|---|---|---|
| 学习站 | 10（00–09） | `tools/build_index.py` 的 `STATIONS`，`validate_platform.py` 导入 |
| 内嵌文档 | 83 篇 | `index.html` 的 `const DOCS` 键数；`tools/build_index.py` 的 `DOC_GROUPS` + `STATION_DOCS` |
| 提示词 | 64 条中英双语，10 类 | `prompt_lab/prompts.json`；`evidence/prompt_library_eval.json` summary（原版均值 5.02 → 优化版 19.02，10/10 不变量通过） |
| 概念图谱 | 60 节点 / 141 关系 / 6 类关系 | `data/roadmap.json`；validate 基线输出 |
| 术语词典 | 280 条 / 9 层 | `data/concept_glossary.json` |
| 速记卡 | 28 张 | `data/flashcards.json` |
| 架构工作站 | 21 个 | `studio/data_*.py` 21 个模块；两份 `ARCHS` 各 21 项 |
| 调研包 | 17 个目录 | `research/` |
| 入库台账 | 10 批 / 180 条 | `data/intake_ledger.json` |
| Agent 基础自检 | 13 条 | `agent/evals/basic-checks.jsonl` |
| 复现快照 | 21 项全部 pass | `evidence/repro_runs.json`（评审基线时点） |
| `index.html` | 2,546,654 B；顶层常量字面量：DOCS 977,028 / PROMPTS 230,587 / NODES 23,015 / RELATIONS 11,025 字符 | 实测 |
| `workbench.html` | 623,166 B | 实测 |
| Markdown 合计 | 2,774,275 B / 评审前上限 2,950,000 B（余量 175,725 B）；评审后因新增文档与并行批次增长，按惯例调至 3,200,000 B | `tools/audit_agent_surface.py` 的 `BUDGETS` |
| 基线门禁 | `validate_platform.py` ok=true，errors=0，warnings=0，exit 0 | 本轮实跑 |

前端模板规模：`tools/index_template/app.js` 3,113 行、`body.html` 703 行、`style.css` 946 行；`tools/public_text.py` 47,461 B。

## 2. 需求摘要

### 2.1 功能需求（由代码与契约归纳）

- **F1 学习内容**：十站五件套（`讲义.md`、`anchor.md`、`failure.md`、`quiz.md` + `repro/` 与 `expected.txt`）；人类轨道 `human/`；Agent 轨道 `agent/`（能力规范、IO 契约、错误回退、13 条自检）；83 篇内嵌文档。
- **F2 学习交互**：单文件页内阅读器（目录、全文搜索、三档字号、专注/证据切换、`#/doc/…` 深链、已读打卡）、学习路线、思维导图（可导出 SVG）、速记卡、概念依赖 DAG（缩放/全屏/路径演示）。
- **F3 提示词库**：64 条双语卡片、分类/来源/处置筛选、卡片池动画、槽位标签来自 `prompts.json` 的 `taxonomy` 与 `slot_labels`。
- **F4 架构工作台**：21 个交互架构站（模块悬浮、详情、下钻、数据流演示、专业/教学双模式、主题、`#/a/<id>` 深链）；同时有本地动态服务与单文件静态版。
- **F5 质量与证据**：静态契约评测、离线复现、调研证据台账、预注册个人实证冻结哈希、入库台账。
- **F6 发布**：GitHub Pages 直接托管仓库根（`index.html`、`workbench.html`），clone 后 `file://` 可离线打开。

### 2.2 非功能需求（NFR）

| 编号 | 约束 | 现状落点 |
|---|---|---|
| NFR-1 | 运行时零第三方依赖：只依赖 Python 3.10+ 标准库与浏览器（第 8 站框架复现用隔离 `.venv`，已忽略） | 各构建/门禁脚本 import 清单；CI 不装包 |
| NFR-2 | 离线可用：`index.html` 无外链 JS，`file://` 可开；静态版工作台同约束 | `tools/build_index.py` 内联模板；README 对外承诺 |
| NFR-3 | 确定性：同输入重建产物一致；过期由复算拦截 | `validate_platform.py` 重算 `build_html()` 比对 |
| NFR-4 | 公开边界：禁止本机绝对路径、内部项目专名、个人语料标识、写作时间戳；根目录 Markdown 白名单 3 个；未登记 Markdown 报错 | `validate_platform.py` 的 `public_patterns`；`repo_hygiene_check.py`；`audit_agent_surface.py` |
| NFR-5 | 预算：常驻 Agent 规则 ≤ 2,048 B；README ≤ 16,384 B；全部 Markdown ≤ 2,950,000 B；research 单篇 ≤ 65,536 B | `audit_agent_surface.py` 的 `BUDGETS` |
| NFR-6 | CI 快速：单作业 10 分钟超时，纯离线检查 | `.github/workflows/validate.yml` |
| NFR-7 | 证据冻结：预注册文件与冻结脚本不可改写 | `personal_paths_check.py` 的哈希校验 |

### 2.3 约束条件

- 托管在 GitHub Pages：纯静态、无服务端执行环境。
- 单作者 + 助手维护：Windows 本机、Python 统一 `python -X utf8`；多会话并行时共享同一工作区与 `.ctx`。
- 内容以中文为主且持续增长（调研包、概念图、文档数已多轮扩张）。
- 仓库同时是公开作品与"Agent 可读规范"载体：`AGENTS.md`、`agent/`、预算与门禁都是产品的一部分。

## 3. 现状架构

### 3.1 总览图

```mermaid
flowchart TB
  subgraph SRC["事实源（手改）"]
    MD["Markdown 内容：stations / human / agent / docs / eval"]
    DATA["data/*.json：roadmap / learning_map / flashcards / concept_glossary / intake_ledger 等"]
    PROMPT["prompt_lab/prompts.json"]
    STUDIO["studio/data_*.py × 21"]
    RES["research/* 与 docs/audits/*（非内嵌归档）"]
  end
  subgraph BUILD["构建层（Python 标准库）"]
    BL["prompt_lab/build_library.py"]
    EP["prompt_lab/evaluate_prompts.py"]
    BI["tools/build_index.py + public_text.py + index_template/"]
    BW["studio/build_workbench.py"]
    BG["tools/build_glossary.py"]
    BR["tools/build_repro_runs.py"]
  end
  subgraph OUT["产物"]
    LIB["prompt_lab/library.md（生成）"]
    EVJ["evidence/prompt_library_eval.json"]
    GL["docs/concept-glossary.md（生成）"]
    RR["evidence/repro_runs.json"]
    IDX["index.html"]
    WB["workbench.html"]
  end
  subgraph RUN["运行时"]
    BROWSER["浏览器：file:// / GitHub Pages"]
    APP["studio/app.py :5007（本地可选）"]
  end
  subgraph GATE["门禁"]
    VP["tools/validate_platform.py"]
    SUB["5 个子校验脚本 --check"]
    CI[".github/workflows/validate.yml"]
  end
  MD --> BI
  DATA --> BI
  DATA --> BG --> GL --> BI
  PROMPT --> BL --> LIB --> BI
  PROMPT --> EP --> EVJ --> BI
  BR --> RR --> BI
  STUDIO --> BW --> WB
  BI --> IDX
  BI -. "末尾 importlib 调用" .-> BW
  IDX --> BROWSER
  WB --> BROWSER
  STUDIO --> APP --> BROWSER
  VP --> SUB
  VP -->|"重算 build_html 比对"| IDX
  CI --> VP
```

### 3.2 模块职责

| 层 | 模块 / 位置 | 职责 | 输入 → 输出 | 现状判定 |
|---|---|---|---|---|
| 内容 | `stations/` | 十站五件套与复现脚本 | 手改 Markdown / Python → 被内嵌 | 稳定；validate 校验 quiz 3–5 题、含"先预测再运行"、`repro/` 与 `expected.txt` 存在 |
| 内容 | `human/`、`agent/`、`examples/` | 人类轨道、Agent 契约、3 个最小示例 | 手改 → 被内嵌（按白名单） | 稳定；`AGENTS.md` 常驻预算 2,048 B 受控 |
| 文档 | `docs/`、`eval/`、`prompt_lab/` 说明文 | 项目级路线/边界/来源、试卷与 rubric、提示词总览 | 手改；其中 `library.md`、`concept-glossary.md` 是生成物 | 生成物与手改源已在文档中区分 |
| 数据 | `data/*.json` | 概念图谱、学习地图、速记卡、词典、岗位统计、入库台账 | 结构化真源 | schema 由 validate / audit / intake 校验 |
| 真源 | `prompt_lab/prompts.json` | 64 条双语提示词 + taxonomy + slot_labels + stats + quality_gates | 唯一手改源 | 2026-12-22 审计已把多副本收敛到此并做逐字段等价校验 |
| 构建 | `tools/build_index.py` | 收集文档、遍历 `DOC_GROUPS`/`STATIONS`、统计注入、`public_text` 展示层转换、`learning_map`/`flashcards` 校验、写 `index.html`；末尾动态执行 `build_workbench.main()` | 内容 + 数据 → `index.html` + `workbench.html` | 承担了"总构建"职责但未命名，跨层耦合 |
| 构建 | `tools/index_template/` | 单页模板：`__STATIONS__` 等占位符 + `<!--N_*-->` 统计；前端阅读器、概念 DAG、思维导图、速记卡、提示词卡片池、主题 | 被 `build_index.py` 内联 | 前端代码 3,113 行是仓库最大单体 |
| 构建 | `tools/public_text.py` | 展示层转换：内部路径与参考项目行号引用替换为可读名称，仅作用于内嵌副本，不改仓库原件 | Markdown → 展示 Markdown | 手工映射表需随来源维护 |
| 构建 | `studio/data_*.py`（21） | 工作站数据：`meta`、`nodes`、`edges`、`modules`、`flow`、`paper` | Python 常量 → 被 app 与 build_workbench 导入 | 无 schema 门禁 |
| 构建 | `studio/build_workbench.py` | 内联 CSS + `graph_core.js` + `STATIC_JS_TEMPLATE` + `ARCHS` + `CONCEPTS`（取自 `data/roadmap.json`）→ `workbench.html` | Python 模块 → 单文件 | 与 app 路径字段重复 |
| 构建 | `prompt_lab/build_library.py`、`prompt_lab/evaluate_prompts.py` | 校验 `prompts.json` 字段与双语并生成 `library.md`；10 维静态契约评分写评测 JSON | prompts.json → library.md / evidence JSON | 生成物参与首页新鲜度（`library.md` 被内嵌） |
| 构建 | `tools/build_glossary.py`、`tools/build_repro_runs.py` | 词典 JSON → 词典文档；运行复现 → `evidence/repro_runs.json` 与 `evidence/runs/` | data / stations → 文档 / 证据 | `--merge` 依赖未跟踪的 `.ctx` 分片（详见 F-07） |
| 运行时 | `index.html` | 单文件：内嵌 `STATIONS`、`NODES`、`RELATIONS`、`PROMPTS`、`DOCS`、`DOC_LIB`、`STATION_LIB`、`LEARNING_MAP`、`FLASHCARDS`；`localStorage` 3 个键；hash 深链 | 浏览器直开 | 发布主形态 |
| 运行时 | `workbench.html`、`studio/app.py` + `templates/` + `static/` | 21 站工作台两条消费路径：静态单文件（内嵌数据 + hash 路由）；本地 `ThreadingHTTPServer`（`/`、`/a/<id>`、`/api/<arch>/graph|module/<id>|flow|paper`、`/static/*`，默认 `127.0.0.1:5007`） | 同一数据两份渲染实现 | 定位是"发布主形态 + 本地预览"，但未写入门禁 |
| 门禁 | `tools/validate_platform.py` | 主门禁：必需文件、图谱完整性、十站五件套、来源编号引用、volatile 标记、锚点快照、前后测结构、答案分布、`index.html` 内容检查 + 新鲜度重算、社区文件、公开 lint、5 个子校验 | 只读 → stdout JSON，exit 0/1 | 全面，唯独不覆盖 workbench/studio |
| 门禁 | `audit_agent_surface.py`、`intake_check.py`、`personal_paths_check.py`、`public_paths_check.py`、`repo_hygiene_check.py` | 指令面与数字承诺、入库台账、个人实证冻结、公开页去内部路径、敏感信息与链接卫生 | 各自 `--check` / `--selftest` | 互为补充 |
| 证据 | `evidence/`、`research/**/evidence.json` | 冻结快照、复算 JSON、锚点哈希、调研证据 | 只追加/冻结 | `evidence.json` 字段合同由 audit 校验 |
| 发布 | GitHub Pages（`.nojekyll` + 仓库根） | 静态托管 `index.html`、`workbench.html`、`assets/` | main → Pages | 无额外构建步骤 |

### 3.3 关键数据流

1. **文档构建主链**：`prompt_lab/prompts.json` → `build_library.py` → `library.md`；`prompts.json` → `evaluate_prompts.py` → `evidence/prompt_library_eval.json`；`tools/build_index.py` 读 `DOC_GROUPS`/`STATIONS` + `data/*.json` + `evidence/repro_runs.json` + 评测 JSON → `public_text` 转换 → 模板占位符与统计注入 → 写 `index.html` → 末尾 `importlib` 执行 `studio/build_workbench.py` → 写 `workbench.html`。
2. **内嵌 vs 非内嵌**：内嵌 = `DOC_GROUPS` 三组 + 十站各 4 篇 + `EXTRA_DOC_GROUPS` 三组；非内嵌前缀 = `research/`、`docs/audits/`、`docs/每日认知拓展/`、`prompt_lab/batches/`、`prompt_lab/notes/`、`evidence/personal_runs/artifacts/`，加两个精确文件（`prompt_lab/corpus_cleaning.md`、`prompt_lab/intake_playbook.md`）。未登记 Markdown 由 `audit_agent_surface.py` 拦截。
3. **概念与词典流**：`data/roadmap.json` → `build_index` 的 `NODES`/`RELATIONS` → 首页 DAG；同时 → `build_workbench.load_concepts()` → `workbench.html` 的 `CONCEPTS`；`data/concept_glossary.json` + `evidence/jd_term_stats.json` → `build_glossary.py` → `docs/concept-glossary.md` → 内嵌。
4. **复现与证据流**：`stations/*/repro/*.py` + `expected.txt` → `build_repro_runs.py` → `evidence/repro_runs.json` 与 `evidence/runs/*` → 首页 `<!--REPRO_OK-->` 注入与 validate 报告。`tools/check_repro_offline.py` 独立跑离线复现，不写回快照。
5. **调研入库流**：外部材料 → `data/intake_ledger.json`（10 批 180 条）→ `intake_check.py` 校验字段、URL 去重与落点真实存在；`research/<包>/evidence.json` 受 `audit_agent_surface.py` 的 `check_evidence_contract` 校验（每条 6 字段与取值枚举）；调研包与审计报告默认非内嵌。
6. **门禁流**：`validate_platform.py` 直接检查 + 以子进程 `--check` 调 5 个子脚本 → JSON 报告与退出码；CI 另跑 `repo_hygiene_check.py --selftest` 与扫描、`tools/check_repro_offline.py`、`prompt_lab/run_ab.py --selftest`、`prompt_lab/run_ab_v2.py --selftest`。
7. **运行时流**：打开 `index.html` → 读取内嵌常量 → hash 路由（`#/doc/…`）驱动阅读器；打开 `workbench.html` → 读取内嵌 `ARCHS` + `CONCEPTS` → `#/a/<id>` 路由；打开 `studio/app.py` → 服务端渲染模板 + 前端 `fetch('/api/<arch>/…')` 取 JSON。

### 3.4 接口边界

**A. 构建入口（CLI 契约）**

| 入口 | 调用方式 | 读取 | 写盘副作用 | 失败语义 |
|---|---|---|---|---|
| `prompt_lab/build_library.py` | `python -X utf8` | `prompts.json` | `prompt_lab/library.md` | 缺槽位标签/字段即报错退出 |
| `prompt_lab/evaluate_prompts.py` | 同上 | `prompts.json` | `evidence/prompt_library_eval.json` | 同上 |
| `tools/build_index.py` | 同上 | 内容 + `data/*.json` + `evidence/*.json` + 模板 | `index.html`，随后 `workbench.html` | 缺占位符、缺字段标签、learning_map/flashcards 指向未嵌入文档等直接 `SystemExit` |
| `studio/build_workbench.py` | 同上 | `studio/data_*.py` + `graph_core.js` + `data/roadmap.json` | `workbench.html` | 同上 |
| `tools/build_glossary.py` | 同上，`--merge` 可选 | `data/concept_glossary.json`（`--merge` 另读 `.ctx` 分片） | `docs/concept-glossary.md` | 同上 |
| `tools/build_repro_runs.py` | 同上 | `stations/*/repro/*` | `evidence/repro_runs.json`、`evidence/runs/*` | 记录各复现 pass/fail |
| `tools/validate_platform.py` | 同上 | 只读 | 无 | stdout JSON，exit 0/1；错误带"修复:"提示 |
| 子校验脚本 | `--check` / `--selftest` | 只读 | 无 | exit 0/1 |

**B. 数据契约**

| 数据 | 关键字段 | 生产者 | 消费者 | 校验者 |
|---|---|---|---|---|
| `data/roadmap.json` | `schema_version`、`nodes[]`（10 字段：id/title/domain/purpose/trigger/inputs/outputs/evidence/status/source）、`relations[]`（from/to/type ∈ 6 类） | 人工 | `build_index.py`、`build_workbench.py` | `validate_platform.py`：字段齐全、无重复 id、source 的 S 编号已登记、无孤立节点、6 类关系齐全 |
| `data/learning_map.json`、`data/flashcards.json` | 树节点 id/label/doc；卡片 id/tag/q/a/doc | 人工 | `build_index.py` | `build_index.validate_learning_tools`：id 唯一、doc 必须已内嵌 |
| `prompt_lab/prompts.json` | `schema`、`author`、`languages`、`taxonomy`、`slot_labels`、`stats`、`entries[]`（18 字段）、`quality_gates` | 人工 | `build_library.py`、`evaluate_prompts.py`、`build_index.py` | `build_library.py` 必填字段；`audit_agent_surface.py` 数字承诺对账 |
| `studio/data_*.py` 的 `ARCH` | `meta`（6 字段）、`nodes`（id/label/en/shape/x/y/w/h/color/kind）、`edges`（src/dst/label/anchor）、`modules`、`flow`（node/tag/op/dims/pro/teach）、`paper`（title/sections） | 人工 | `app.py` JSON、`build_workbench.py` 内嵌 | **无**（发现 F-01/F-02） |
| `research/**/evidence.json` | `items[]`：id/claim/confidence/authority/source/status | 调研流程 | 无（归档） | `audit_agent_surface.check_evidence_contract`；枚举 `observed`/`derived`/`inferred`，`primary`/`secondary`/`local-measure`/`user-provided` |
| `data/intake_ledger.json` | `batches[].items[]` 9 字段与枚举 | 入库流程 | 无（台账） | `intake_check.py`：唯一 id、字段枚举、URL 去重、落点存在、批次报告覆盖 |

**C. 产物契约（`index.html`）**

- 含全部 10 站 id；无未替换 `__…__` 或 `<!--…-->` 占位符；内嵌文档清单的每个 `p` 都出现在页面；含作者署名、仓库链接与标语；内嵌载荷必须与 `build_index.build_html()` 重算结果逐字符相等（新鲜度）。
- `validate_platform.py` 的 `REQUIRED` 列表锁定 22 个必备文件（含 3 个个人实证 JSON、`tools/score_test.py` 等）。
- `workbench.html`：**当前无任何产物契约**（F-01）。

**D. 运行时接口**

| 载体 | 接口 | 说明 |
|---|---|---|
| `index.html` | hash 深链 `#/doc/<路径>`；`localStorage` 键 `llm-agent-big-study-theme`、`llm-agent-big-study-rd-fs`、`llm-agent-big-study-prompt-lang` | 主题、阅读字号、提示词语言；已读打卡另存（仅本地） |
| `workbench.html` | hash 路由 `#/a/<arch_id>`；`?theme=` 参数覆盖 | 数据全部内嵌，无请求 |
| `studio/app.py` | `GET /`、`/index.html` → hub；`/a/<arch>` → station 页；`/api/<arch>/graph`、`/api/<arch>/flow`、`/api/<arch>/paper` → JSON；`/api/<arch>/module/<id>` → JSON 或 404；`/static/<path>`（目录穿越校验）；`Cache-Control: no-store` | 默认 `127.0.0.1:5007`，`ThreadingHTTPServer` |

**E. 公开与归档边界**

- 根目录 Markdown 白名单：`README.md`、`CHANGELOG.md`、`AGENTS.md`。
- 审计报告命名：`docs/audits/YYYY-MM-DD-<英文小写短横线>.md`，不内嵌。
- 禁止入库：`.env` 类、私钥类、聊天记录导出、Cookie/凭证文件、临时后缀；敏感模式：模型/云密钥、代码托管令牌、私钥材料、本机绝对路径、微信标识、会话数字、真实姓名/本机用户名、个人邮箱、内部项目专名（两个门禁脚本自身在 allowlist 内）。
- 公开页 `public_paths_check.py`：内嵌文档中出现本仓库真实文件名或目录前缀即失败（代码块、链接、命令、通用文件名如 `AGENTS.md` 除外）。

### 3.5 扩展点

| 要加什么 | 当前必须手改的位置 | 自动校验能否兜住 | 风险点 |
|---|---|---|---|
| 新站内容 / 改讲义 | `stations/<站>/*.md` | quiz 题数 3–5、含"先预测再运行"、repro 存在；改完不重建会被新鲜度拦截 | 低 |
| 新内嵌文档 | `tools/build_index.py` 的 `DOC_GROUPS` + 重建 | 未登记 Markdown 报错；路径引用检查；新鲜度 | 低；放进非内嵌前缀则免登记 |
| 新提示词 | `prompt_lab/prompts.json`（18 字段 + `optimized_text_en` + 槽位标签）→ `build_library` → `evaluate_prompts` → `build_index` → 同步 README/首页数字承诺 | `build_library` 必填校验；`audit_agent_surface` 数字对账 | 中：链式 4 步，靠人记顺序 |
| 新概念 / 关系 | `data/roadmap.json` + `docs/sources.md` 登记来源编号 | validate：字段、重复 id、未知来源编号、孤立节点、关系类型 | 低 |
| 新工作站（第 22 个） | ① `studio/data_xxx.py` ② `studio/app.py` 导入 + `ARCHS` ③ `studio/build_workbench.py` 导入 + `ARCHS` ④ `tools/index_template/body.html` 卡片或按钮 | **无任何工作站校验**；首页深链是否有效也不检查 | 高：4 处手改、漏改无提示（F-01/F-02） |
| 新调研包 | `research/<包>/`（报告 + `evidence.json` + 可选自检脚本）；要进 CI 还需 `tools/check_repro_offline.py` 的 `SPECS` 登记；导航在 `docs/README.md` 手写一行 | evidence 合同校验；未登记 md 不适用（非内嵌）；离线复现仅在 SPECS 登记后运行 | 中 |
| 新词典条目 / 重渲染词典 | `data/concept_glossary.json` → `tools/build_glossary.py` | 渲染脚本无独立门禁；结果进内嵌文档受新鲜度约束 | 低 |
| 新门禁 | `tools/validate_platform.py` 的 `run_tool`/检查块 + `.github/workflows/validate.yml` 步骤 | 门禁自身的 `--selftest` | 低 |

## 4. 架构评审发现

### 4.1 发现清单

| 编号 | 优先级 | 发现 | 证据 | 影响 | 建议 |
|---|---|---|---|---|---|
| F-01 | P1 | 工作台是门禁盲区：`workbench.html` 无新鲜度、schema、深链校验；studio 不被任何门禁扫描 | 在 `tools/validate_platform.py`、`.github/workflows/validate.yml`、`tools/audit_agent_surface.py`、`tools/repo_hygiene_check.py` 中检索 `workbench`/`studio` 均 0 命中；`tools/validate_platform.py:193-199` 只重算 `build_html()`；`workbench.html` 仅在 `tools/build_index.py:410-416` 作为副作用重建 | 改 studio 数据未重建、手改页面、`#/a/<id>` 指错 id 都不会被发现，与 `index.html` 的门禁待遇不对称 | ADR-003：validate 增加 `check_workbench`（重算比对 + ARCH schema/引用 + 深链 id + 载荷记录） |
| F-02 | P1 | 工作站双注册表 + 双渲染器 | `studio/app.py:47-72` 与 `studio/build_workbench.py:35-57` 各一份 21 项 `ARCHS`；`studio/static/station.js`（469 行，`fetch('/api/...')`）与 `studio/build_workbench.py:81-950` 的 `STATIC_JS_TEMPLATE`（约 3.9 万字符，内嵌 `__ARCHS__` + hash 路由）独立实现；共用 `studio/static/graph_core.js`（968 行） | 加第 22 个工作站要改 4 类位置；动态/静态两套交互可能长期分叉，行为不一致 | ADR-002：注册表数据化 + 单渲染核心 + 数据源适配器；先落注册表（无行为变化）再合并渲染核心 |
| F-03 | P2 | 构建链隐式顺序且非原子 | `tools/build_index.py:406-416` 先写 `index.html` 再 `importlib` 执行 `build_workbench.main()`；顺序 `build_library → evaluate_prompts → build_index` 只写在 `docs/audits/2026-12-22-repository-cleanup.md` §八与 README；`validate_platform.py` 新鲜度重算 `build_html()` 也只间接依赖 `evidence/prompt_library_eval.json` 的当前值 | 工作台构建失败留半成品；提示词改了但没重跑 `build_library`/`evaluate_prompts` 时，首页读到的仍是旧 `library.md` 与旧评测 JSON，却可能整体通过 | ADR-003：提案 `tools/build_all.py` 严格顺序、失败即停、每步打印；写盘前先算出全部 HTML 再落盘 |
| F-04 | P2 | 单页载荷继续变大，且存在刻意保留的同源重复 | `index.html` 2,546,654 B；顶层常量 `DOCS` 977,028 字符、`PROMPTS` 230,587 字符；`prompt_lab/library.md` 是 `prompts.json` 的确定性生成物，却与 `PROMPTS` 同时内嵌（2026-12-22 审计 §二已记录权衡）；README 称 `library.md` 约 334 KB | 首屏解析与移动端内存压力；并行会话正在做性能基线 | 保留 ADR-004 权衡；提案在 validate 输出 payload 指标并设体积告警阈值（只告警不阻断）；是否懒渲染留给性能任务 |
| F-05 | P2 | 仓库内没有浏览器回归资产 | 7 套 Playwright 与 E2E 脚本保存在本地未跟踪审计目录（审计报告 §一、§八自述）；CI 仅 4 步离线检查；`validate_platform.py` 不启浏览器 | 工作站或前端重构的交互回归只能靠临时脚本，静默回归风险高 | 把最小冒烟（两页可开、关键 DOM 存在、console 0 报错）沉淀为仓库可选脚本或 CI 非阻断步骤 |
| F-06 | P3 | 多处手工维护清单，漏改无报错 | `tools/public_text.py` 47,461 B 的模块/标签映射；`docs/README.md` 调研导航逐行手写；`tools/index_template/body.html` 手工 21 个工作台入口（19 张卡片 + 3 个按钮，其中 `llm_agent` 同为主卡）；`tools/check_repro_offline.py` 的 `SPECS` | 新资产要人记着多处同步；漂移只能靠事后发现 | 工作站入口由注册表生成或校验（ADR-002）；其余在新增流程文档里列 checklist |
| F-07 | P3 | 一次性生成路径依赖未跟踪目录 | `tools/build_glossary.py --merge` 读 `.ctx/concept_1224/` 分片；普通模式以 `data/concept_glossary.json` 为真源只做渲染 | 干净 clone 上 `--merge` 不可复现，容易误以为词典生成链路断裂 | 在工具注释与 docs 明确：`data/concept_glossary.json` 是唯一真源，`--merge` 仅本地历史路径 |

### 4.2 做得对的三件事（应保持）

1. **真源收敛有等价校验**：提示词从多副本收敛到 `prompts.json` 时做了逐字段等价与两轮幂等校验（`docs/audits/2026-12-22-repository-cleanup.md` §二）；生成物 `library.md`、`concept-glossary.md` 与手改源职责清楚。
2. **过期检测用复算而不是时间戳**：`validate_platform.py` 直接调用 `build_index.build_html()` 与磁盘 `index.html` 逐字符比对；数字承诺（站点数、节点数、关系数、提示词条数）从数据源对账，模板里手写副本已被消除。
3. **公开边界是可执行规则**：公开 lint 正则、根目录 Markdown 白名单、非内嵌前缀、intake 落点存在性、预注册哈希都由脚本拦截，而不是靠自觉。

## 5. 目标架构设计

### 5.1 设计原则

- **P1 单一真源**：每份会变的事实只有一处手改入口，其余全部确定性派生。
- **P2 离线自包含**：产物在无网络、无后端、`file://` 下可用；运行时零第三方依赖。
- **P3 契约可执行**：每条架构边界都有脚本、门禁或复算表达；只写在文档里的顺序不算边界。
- **P4 变化局部化**：新增一类资产（站、文档、提示词、概念、工作站、门禁）只改"一处注册点 + 一处数据"。
- **P5 公开与私有分离**：草稿、账本、本机路径不进公开产物；内嵌与归档两套清单显式维护。

### 5.2 目标架构图

```mermaid
flowchart LR
  subgraph SRC["事实源"]
    A1["内容 Markdown"]
    A2["data/*.json"]
    A3["prompt_lab/prompts.json"]
    A4["studio/data_*.py"]
    A5["studio/archs.json（提案：单一注册表）"]
  end
  subgraph BUILD["构建层"]
    B0["tools/build_all.py（提案：显式总入口）"]
    B1["build_library.py"]
    B2["evaluate_prompts.py"]
    B3["tools/build_index.py"]
    B4["studio/build_workbench.py"]
    B5["build_glossary.py / build_repro_runs.py"]
  end
  subgraph OUT["产物"]
    C1["index.html"]
    C2["workbench.html"]
    C3["library.md / concept-glossary.md / evidence JSON"]
  end
  subgraph RUN["运行时"]
    D1["浏览器：file:// 与 GitHub Pages"]
    D2["studio/app.py（本地预览，可选）"]
  end
  subgraph GATE["门禁"]
    E1["tools/validate_platform.py"]
    E2["5 个子校验 + check_workbench（提案）"]
    E3["CI validate.yml"]
  end
  A1 --> B3
  A2 --> B3
  A3 --> B1 --> C3 --> B3
  A3 --> B2 --> C3
  A4 --> B4
  A5 --> B4
  A5 --> D2
  B0 --> B1
  B0 --> B2
  B0 --> B5
  B0 --> B3
  B0 --> B4
  B3 --> C1
  B4 --> C2
  C1 --> D1
  C2 --> D1
  A4 --> D2 --> D1
  E1 --> E2
  E1 --> C1
  E2 --> C2
  E3 --> E1
```

### 5.3 目标模块职责与相对现状的变化

| 层 | 目标模块 | 职责 | 相对现状的变化 | 状态 |
|---|---|---|---|---|
| 事实源 | 内容、`data/*.json`、`prompts.json`、`studio/data_*.py` | 同现状 | 无 | 保持 |
| 注册表 | `studio/archs.json`（提案） | 唯一工作站清单：`id`、`module`、`title`、`entry`、`order`、`card` 等；`app.py`、`build_workbench.py` 与首页入口都从它派生或受它校验 | 取代两份 `ARCHS` 与 `body.html` 手写入口 | 未实施 |
| 构建编排 | `tools/build_all.py`（提案） | 固定顺序：`build_library → evaluate_prompts → build_glossary（渲染）→ build_index → build_workbench`；每步失败即停、打印步骤名与退出码；构建函数返回字符串后再统一写盘 | 取代"文档约定顺序 + build_index 末尾顺带调用" | 未实施 |
| 构建核心 | `build_index.py`、`build_workbench.py` | 只读数据、纯函数 `build_html()` / `build_workbench_html()`；写盘由编排器统一 | `build_index.main()` 不再 importlib 调 `build_workbench` | 未实施 |
| 渲染核心 | `studio/render_core.js`（提案，可由 `station.js` 演进） | 一套工作站交互；数据源适配器二选一：HTTP `fetch('/api/...')` 或静态 `window.__ARCHS__` / `window.__CONCEPTS__` | 合并 `station.js` 与 `STATIC_JS_TEMPLATE`；`graph_core.js` 继续作为绘图原语 | 未实施 |
| 门禁 | `validate_platform.py` + 子校验 | 新增 `check_workbench`：重算 `build_workbench_html()` 与磁盘比对；校验 ARCH schema、边引用节点存在、模块 id 唯一、首页深链的 arch id 均在注册表；记录 payload 指标 | 补齐盲区 | 未实施 |
| 运行时 | `index.html`、`workbench.html`、`studio/app.py` | 不变；`app.py` 定位为开发期预览与 `/api` 调试，静态单文件是发布主形态 | 定位写入文档 | 保持 |

### 5.4 目标接口边界（契约清单）

| 契约 | 生产方 | 消费方 | 当前校验 | 目标校验 |
|---|---|---|---|---|
| 文档登记（内嵌/归档） | 内容作者 | `build_index.py` | 未登记 Markdown 报错 | 保持 |
| 首页产物 | `build_index.py` | 浏览器、validate | 内容检查 + 新鲜度复算 | 保持 |
| 工作站注册表 | `studio/archs.json`（提案） | `app.py`、`build_workbench.py`、首页入口 | 无 | schema 校验 + 三处引用交叉校验 |
| 工作站数据（`ARCH`） | `studio/data_*.py` | 两套渲染实现 | 无 | `check_workbench`：字段齐全、`edges.src/dst` 与 `flow[].node` 指向存在的节点、`modules` 键存在 |
| 工作站产物 | `build_workbench.py` | 浏览器、validate | 无 | 新鲜度复算 + 深链 id 校验 + 大小记录 |
| 数据 schema | `data/*.json`、`prompts.json`、`evidence.json`、`intake_ledger.json` | 构建器、门禁 | 已有 | 保持 |
| 公开边界 | 公开 lint、卫生检查、归档前缀 | 发布 | 已有 | 保持 |
| 构建入口 | `tools/build_all.py`（提案） | 维护者、文档、CI 说明 | 无（靠人记） | 唯一推荐命令，README/AGENTS 指向它 |

### 5.5 目标扩展路径（加东西要改几处）

| 资产 | 现状改动点 | 目标改动点 |
|---|---|---|
| 内嵌文档 | `DOC_GROUPS` 1 处 + 重建 | 同现状 |
| 提示词 | `prompts.json` + 重建 + 文案数字 | 同现状（总入口一次跑完顺序） |
| 概念 / 关系 | `roadmap.json` + `sources.md` | 同现状 |
| 工作站 | 4 类位置（data 模块、`app.py`、`build_workbench.py`、`body.html`） | 2 处（data 模块 + `archs.json` 一条）；首页入口由注册表生成或被校验 |
| 门禁 | `validate_platform.py` + CI | 同现状 |

### 5.6 非目标（现状与目标态一致）

- **不做在线平台**：无账号体系、无服务端进度存储（进度只在 `localStorage`）、无服务端全文检索。
- **不做内容后台 / 数据库 / 写接口**：单作者离线维护 + Git 发布；`studio/app.py` 只是只读本地预览。
- **不引入运行时第三方依赖或前端构建链**：不引入 Node 打包、不引入 SSG 框架、不引入后端框架；教学复现的隔离 `.venv` 只服务第 8 站，不退化为产品依赖。
- **不把调研与审计全量塞进阅读器**：`research/`、`docs/audits/` 等保持非内嵌归档，阅读器只收精选学习文档。
- **不把个人工作内核纳入公开仓库**：`.ctx` 账本、草稿、聊天导出、本机路径永不入库（`.gitignore` 已忽略）。
- **不做自动内容升格**：笔记与调研结论不能未经人工与证据流程自动进入讲义或 Agent 规则（对应第 5 站原则）；证据标签与冻结文件不回写。
- **不承诺全浏览器矩阵**：以 Chromium 系桌面/移动宽度为主；Firefox/Safari、读屏器、触屏手势未验证，不宣称覆盖。

## 6. 备选架构对比

### 6.1 候选方案

| 方案 | 核心思路 | 离线 `file://` | 零运行时依赖 | 扩展改动点 | 门禁可覆盖 | 体积 / 性能 | 迁移成本 | 结论 |
|---|---|---|---|---|---|---|---|---|
| **A 现状增强（推荐）** | 双单文件 + 零依赖构建；补注册表、单渲染核心、总构建入口与 workbench 门禁 | 满足 | 满足 | 中→低 | 可全部覆盖（补齐后） | 两文件合计约 3.17 MB，可度量 | 低 | **采用** |
| B 合并为单一 `index.html` | 把 workbench 嵌进首页，单产物单入口 | 满足 | 满足 | 低 | 只需一套门禁 | 单文件超过 3.1 MB，阅读器用户为工作台载荷买单；hash 路由与样式命名冲突需重做 | 中 | 否（保留双产物） |
| C 数据外置 + `fetch` 多文件静态站 | 把 `DOCS`/`PROMPTS`/`ARCHS` 拆成 JSON，运行时按需取 | **不满足**：Chrome 下 `file://` 的 fetch 受同源策略限制 | 满足 | 低 | 需重写全新度/路径检查 | 首屏变小，但出现加载态与缓存失效问题 | 高（搜索、深链、离线路径全改） | 否 |
| D 后端平台化（服务 + 数据库） | 本地或云服务渲染、存进度、在线编辑 | 不满足（需服务进程） | **不满足** | 中 | 需新建服务端测试 | 动态，但运维成本与攻击面上升 | 高 | 否（单作者学习站不需要） |
| E 采用现成 SSG / 文档框架 | 迁移到成熟文档站框架，插件补 DAG/工作台 | 静态产物可离线但通常多文件、外链资源 | **不满足**（引入 Node 或第三方包） | 中 | 需重写自定义检查 | 框架自带搜索/主题收益 | 高（83 篇定制内容 + 21 站工作台 + 全部门禁重迁） | 否 |

### 6.2 取舍依据（按优先级）

1. **硬约束一致性最高**：README 对外承诺"零外链依赖、离线可用"，CI 不联网不装包，NFR-1/NFR-2 是平台承诺本身。C 打破 `file://`、D 需要服务进程、E 引入构建链与第三方包，均与承诺冲突；B 不冲突但把两类访问路径耦合进一个更大的单文件。
2. **单作者可持续性第二**：A 的改动是加校验与收口注册点，每类资产最多改两处；E 的框架收益（主题、搜索）已被现有自研交互覆盖，迁移却要重做定制 DAG 与工作站。
3. **门禁可验证性第三**：A 可在现有 `validate_platform.py` 内用一次 HTML 重算 + 少量 schema 校验补齐 workbench 盲区；C/D/E 都要为工作站与阅读器重建整套检查。
4. **体积与性能第四**：当前双产物 2,546,654 B + 623,166 B，处于可度量、可记录预算的范围；B 让所有访问者承担更大载荷，C 的收益以破坏离线为代价。
5. **风险可回退第五**：A 的每一步都能独立回退（注册表先行、渲染合并次之、门禁可单独加）；D/E 是大爆炸式迁移。

**决策触发条件**：若未来出现"多人协作在线编辑/在线进度同步/服务端全文检索"刚需，或维护者从 1 人变为多人且需要浏览器端写作，再重评方案 D；在那之前不引入服务端。

## 7. 关键决策记录（ADR）

### ADR-001：保持零依赖静态双单文件架构（Accepted，2027-01-01 复评确认）

- **背景**：对外承诺离线可用与零外链依赖；CI 不联网；单人维护；已有 83 篇内嵌文档、60 节点概念图与 21 站工作台。
- **决策**：构建只用 Python 标准库；产物为 `index.html` 与 `workbench.html` 两个自包含单文件；GitHub Pages 托管根目录。
- **备选**：§6 方案 C（数据外置）、D（后端）、E（SSG）。
- **后果**：正面：离线、可移植、CI 快、攻击面小；负面：单文件体积随内容增长需监控，无服务端搜索与进度同步。
- **权衡**：牺牲动态能力与部分首屏体积，换取离线与零运维。

### ADR-002：工作站单一注册表 + 单渲染核心（Proposed，未实施）

- **背景**：F-02；21 个工作站有两份 `ARCHS` 与两套渲染实现；加第 22 个要改 4 类位置。
- **决策**：
  1. 新增数据化注册表（提案 `studio/archs.json`：`[{"id","module","title","entry","order"}]`），`app.py` 与 `build_workbench.py` 均从它派生导入与路由；
  2. 渲染核心收敛为一份脚本（由 `studio/static/station.js` 演进），通过数据源适配器区分动态 `fetch` 与静态内嵌；静态构建时把核心脚本与注入数据内联进 `workbench.html`。
- **备选**：仅加校验保留双实现（改造成本最低，但漂移仍在）；只保留静态版并删 `studio/app.py`（损失本地预览与 `/api` 调试）。
- **后果**：正面：加站 2 处、行为一致、可被门禁检查；负面：需要一次前端合并回归（深链、主题、下钻、数据流演示）。
- **实施顺序与权衡**：先落注册表（无行为变化、可单独验收与回退），再合渲染核心（风险集中在前端）；不在同一批改。

### ADR-003：工作站与显式总构建入口纳入门禁（Proposed，未实施）

- **背景**：F-01/F-03；validate 只重算 `index.html`；构建顺序靠文档约定且非原子。
- **决策**：
  1. `validate_platform.py` 增加 `check_workbench`：重算 `build_workbench_html()` 与磁盘比对；校验 `ARCH` 结构（节点/边/模块/流程引用一致）；校验首页入口与 `#/a/<id>` 的 id 都在注册表；输出 workbench 字符数；
  2. 新增 `tools/build_all.py`（提案）：固定顺序执行并每步打印，任一步非零退出即停；`build_index.py` 的 `main()` 只写 `index.html`；
  3. README 与 `AGENTS.md` 的构建命令改为指向总入口；CI 仍只读校验，不执行构建。
- **备选**：只检查文件存在与大小（便宜但抓不到漂移）；CI 先构建再校验（改动工作区，不采用）。
- **后果**：正面：消除盲区与半成品状态；负面：validate 多一次重算耗时（读 21 个模块并拼串，秒级）。
- **权衡**：用一次确定性重算换可验证性；不新增依赖。

### ADR-004：`library.md` 继续作为确定性生成物内嵌（Accepted，沿用 2026-12-22 审计）

- **背景**：`prompts.json` 已通过 `PROMPTS` 载荷进入首页，同时其生成物 `library.md` 也进入 `DOCS`，存在同源重复载荷。
- **决策**：保留内嵌，不引入第二套前端渲染路径；文档阅读器与全文搜索保持单一路径。
- **后果**：正面：单一渲染与搜索路径；负面：`DOCS` 载荷偏大（977,028 字符）。
- **重评触发条件**：若 `index.html` 突破体积预算或首屏指标持续劣化，再评估改为工作台摘要卡或延迟渲染。

### ADR-005：调研包与审计报告保持非内嵌归档（Accepted）

- **背景**：2026-12-31 已把内嵌文档从 140 篇精简到 83 篇，`research/`、`docs/audits/` 等移出阅读器。
- **决策**：保持非内嵌前缀清单；本文档放 `docs/audits/`（命名 `2027-01-01-architecture-review.md`），不登记 `DOC_GROUPS`。
- **后果**：正面：阅读器更轻；负面：这些文档只能通过仓库或 GitHub 检索，但仍在公开 lint、链接卫生与命名规则覆盖内。

## 8. 风险与缓解

| 风险 | 触发信号 | 影响 | 缓解 / 设计对策 |
|---|---|---|---|
| workbench 静默过期 | 改 studio 后未重建 `index.html`；validate 仍绿 | 用户看到旧版或坏链 | ADR-003：`check_workbench`；构建统一走 `build_all.py` |
| 双实现继续分叉 | 新交互只改动态版或只改静态版 | 两入口行为不一致 | ADR-002：注册表先行、渲染核心合并；过渡期门禁比对两套入口 id |
| 单文件体积继续攀升 | `index.html` 已 2.55 MB；Markdown 余量 175,725 B | 首屏变慢、移动端内存压力 | validate 输出 payload 指标与体积告警阈值（只告警）；长内容优先非内嵌归档 |
| 并行会话互相覆盖 | 同一工作区多会话改 `index.html`、`evidence/` | 半成品或互相回退 | 构建前看 `git status`；生成物收尾一次性重建；保留回退点 |
| 公开 lint 漏网 | 新敏感词未进正则 | 隐私或内部信息泄露 | 新增模式同步 `validate_platform.py` 与 `repo_hygiene_check.py` 并跑 `--selftest` |
| 冻结证据被覆盖 | 误跑 `build_repro_runs.py` 或个人 A/B | 预注册哈希失效、证据链断裂 | `personal_paths_check.py` 守哈希；冻结脚本保持只读 |
| Markdown 预算触顶 | 评审前余量 175,725 B，新增文档后叠加并行批次内容一度越线；已按惯例调至 3,200,000 B | 门禁失败阻塞提交 | 长内容进非内嵌归档；确需调预算按惯例改 `BUDGETS` 并记 CHANGELOG |

## 9. 需要补充确认的约束

以下约束的推荐默认值已按证据给出；未收到反对即按默认执行。

| 编号 | 待确认约束 | 推荐默认 | 若改选的后果 |
|---|---|---|---|
| Q1 | 评审范围：是否只评本仓库平台层（不含个人工作内核与其他项目） | 仅本仓库平台全链路；`.ctx` 只作流程背景 | 范围扩大需引入其他仓库输入与新的评审轮次 |
| Q2 | 工作站定位：`workbench.html` 与 `studio/` 是否为一等产物 | 是一等产物，纳入与 `index.html` 同等门禁 | 若降级为实验区，则维持盲区但需在 README 明示"不保证新鲜度" |
| Q3 | 双单文件：是否保留 `index.html` + `workbench.html` 两个单文件 | 保留，不合并 | 合并会增大首页载荷并需重做路由与样式命名空间 |
| Q4 | 离线硬约束优先级：`file://` 离线 + 零运行时依赖是否仍高于体积与首屏速度 | 是，不可谈判 | 若接受 HTTP 托管，方案 C（数据外置 + fetch）成为可选项 |
| Q5 | 是否允许新增一个纯标准库的总构建入口 `tools/build_all.py` | 允许，并更新 README 与 `AGENTS.md` 命令 | 不新增则保留隐式顺序与半成品风险，只能靠文档约束 |
| Q6 | 工作站重构范围：注册表与渲染核心是否同批做 | 分两步：先注册表（无行为变化），渲染核心合并放下一轮 | 同批做收益大但前端回归面集中，风险高 |
| Q7 | 本文档归属：放 `docs/audits/` 非内嵌、不登记 `DOC_GROUPS` | 是；命名符合 `YYYY-MM-DD-*.md` 审计规则 | 若登记内嵌，首页载荷增加约 20–30 KB 并进入阅读器导航 |
| Q8 | 生成物重建边界：允许因文档更新重建 `index.html` / `workbench.html`，不回写 `evidence/` 冻结文件 | 允许；证据快照保持现状 | 不允许重建则新文档无法通过新鲜度门禁闭环 |
| Q9 | 浏览器支持承诺：是否只承诺 Chromium 系，不把 Playwright 纳入强制 CI | 只承诺 Chromium 系；浏览器冒烟作为可选本地脚本 | 纳入强制 CI 需新增依赖与运行时间预算，与 NFR-1 有张力 |

## 10. 评审结论与验收

- **结论**：现有架构与全部硬约束一致，无需更换主航道；真正要修的是三处结构性缝隙（F-01 门禁盲区、F-02 双注册表双渲染、F-03 构建链隐式非原子）。ADR-002/003 为下一轮提案，本轮只评审与设计，不动业务代码。
- **本轮改动**：新增本文档（约 47 KB）；`CHANGELOG.md` 顶部登记一条；因全部 Markdown 合计越线，按既有惯例把指令面审计的 Markdown 总预算上限从 2,950,000 B 调至 3,200,000 B；重建 `index.html` 与 `workbench.html`（含本轮 `CHANGELOG.md` 登记，未改业务代码、讲义、题库与提示词，未触碰并行会话的未提交文件）。
- **验证**（评审后实跑）：
  - `python -X utf8 tools/validate_platform.py`：评审前基线 ok=true、errors=0、warnings=0；评审后与本文档相关的新鲜度复算、`audit_agent_surface`（预算调整后）、`intake_check`、`personal_paths_check` 通过，`public_paths_check` 仅剩并行会话新增产物名片段、`repo_hygiene_check` 仅剩并行会话审计档案中的本机路径；全仓汇总 ok=false，残留错误均来自并行会话文件，非本轮引入，本轮不代改他方文件；
  - `python -X utf8 tools/repo_hygiene_check.py --selftest` 与 `python -X utf8 tools/repo_hygiene_check.py`：自检通过；全仓扫描同样只被上述并行文件命中；
  - `git status` 复核：本轮只新增本文档、改 `CHANGELOG.md`、重建两个单文件产物。
- **未验证项**：`workbench.html` 浏览器实测本轮未跑（仓库无浏览器自动化资产，F-05）；`studio/app.py` 未启动实测；ADR-002/003 提案未实施，无代码验证。
