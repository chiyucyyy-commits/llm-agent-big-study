# 材料入库建设方案

材料入库的长期流水线，配套台账 `data/intake_ledger.json` 与校验器 `tools/intake_check.py`，适用批次材料（链接、截图、X 帖、口述想法混合到达）。

口径：本批（第四批，2026-12-21）新增 6 条提示词（NOTE-26 至 NOTE-31），提示词库 46 条 → 52 条。其余数字以 `prompts.json` 的 stats 为准。

## 一、为什么需要台账与机器校验

批次变大后人工记忆不可靠：材料是否读过、与哪条重复、落点在哪份文件，翻文档核对容易漏，同源变体容易重复建条；派生数字分散在 README、提示词库说明、人读版库与首页，口径错一处要等到对账才暴露。台账把编号、处置、落点、核验状态结构化，校验器自动查编号唯一、URL 去重、落点存在、报告覆盖全部条目；机器能查的不交给记忆，人只做裁决与改写。

## 二、批次流水线

五阶段顺序执行，每阶段含输入、执行者、输出、失败处理。

### 1. 清点编号

- 输入：本批全部原始材料。
- 执行者：主 Agent。
- 输出：台账新增批次（id 如 B4），条目编号 B4-01 起，填 raw、type、title；批次报告 `prompt_lab/batches/notes_batch4.md` 建逐项清单框架。
- 失败处理：材料残缺或 type 无法识别，标 deferred 并在报告写明缺什么；不猜类型、不补内容；编号重复退回重做。

### 2. 联网核验与去重

- 输入：条目 raw 中的链接与题录。
- 执行者：核验子 Agent 并行，主 Agent 裁决。
- 输出：回写 verify；重复条目的 dedupe_of 指向既有条目 id；结论进批次报告。
- 失败处理：打不开、截断、数字无法核对的记 unreachable 或 partial，只当线索引用；重复来源必须写 dedupe_of，否则校验器报错。

### 3. 分流落点

- 输入：核验后条目与归档规则（沿用 `prompt_lab/notes/synthesis.md` 判断口径、`prompt_lab/batches/notes_batch3.md` 处置样例）。
- 执行者：主 Agent 分流，草稿可交条目草稿子 Agent。
- 输出：成条的写入 `prompts.json` 的 `entries`（含 `optimized_text_en`）；思路术语进 `prompt_lab/notes/notes_ideas.md`；外部链接登记 `docs/sources.md`（S 编号）与 `docs/external_landscape.md`；同源变体只登记；个案与平台绑定内容只留索引。
- 失败处理：落点文件或锚点不存在，先补落点再回填 placement；无法归类标 lead_only 或 deferred，不硬塞进提示词库。

### 4. 条目改写与评审

- 输入：prompt_entry 条目原文。
- 执行者：草稿子 Agent 写分区草稿，主 Agent 裁决、去重、合并、定稿。
- 输出：条目字段沿用 `prompts.json` 现有 entry schema（`optimized_text` 与 `optimized_text_en` 成对），每个 `{{var}}` 必须出现在两版正文并在 `slot_labels` 有中英标签；定稿由主 Agent 合并进 `prompts.json`。
- 失败处理：变量缺失、枚举越界、原文与优化版区分不清，退回草稿；草稿子 Agent 不得直接合并到 `prompts.json`。

### 5. 派生数字同步与全量校验

- 输入：定稿条目、台账、批次报告。
- 执行者：主 Agent。
- 输出：依次跑 `build_library.py`、`evaluate_prompts.py`、`tools/build_index.py`、`tools/audit_agent_surface.py --report`、`tools/validate_platform.py`，产物由脚本重新生成。
- 失败处理：任一报错先修错误项再重跑后续；首页统计数字、文档数、提示词条数与静态契约文案由 `build_index.py` 从数据文件生成，不手改模板；仍需手写的 README 数字以 `prompts.json` 为唯一来源同步。

## 三、Agent 团队角色与边界

主 Agent（主编排）持有台账与批次报告，负责编号、去重裁决、分流定稿、合并落库、数字同步与最终校验；子 Agent 草稿由主 Agent 做核对、重复判定与取舍，结论冲突由主 Agent 裁决。

可并行子 Agent：链接核验子 Agent 只回写核验状态与可核对题录；条目草稿子 Agent 按 schema 产分区草稿，不改既有条目文件；文档子 Agent 维护流程文档、归档规则与报告结构。

边界：子代理只产出分区草稿，主 Agent 负责去重、裁决、整合与最终校验；子 Agent 无权合并条目、改数字承诺、改校验规则。绝不外包：编号与去重裁决、条目定稿合并、数字同步、门禁判定、公开版隐私合规检查。

## 四、台账 schema 与校验规则

`data/intake_ledger.json`：`batches[]`，每批含 `id`（B4 形式）、`report`（报告相对路径）、`items[]`。条目字段：

| 字段 | 含义 |
|---|---|
| id | B4-01 形式，与批次前缀匹配，全库唯一 |
| raw | 原始链接、粘贴文本或截图摘要 |
| type | 材料形态，取值枚举见校验器 TYPES |
| title | 暂定标题 |
| disposition | 处置去向，取值枚举见校验器 DISPOSITIONS |
| placement | 落点数组：文件路径（可带 #提示词 id 或 #S 编号）、提示词 id、S 编号 |
| dedupe_of | 重复对象或既有条目 id（可附说明），无则 null |
| verify | 核验状态，取值枚举见校验器 VERIFY |
| status | 归档状态，取值枚举见校验器 STATUS |
| 可选 | resolved_url、urls[]，供 URL 规范化去重 |

`tools/intake_check.py` 检查：id 唯一且前缀匹配；必填字段齐全、枚举合法；URL 规范化（去 `www.`、去尾斜杠、路径归一）后去重，重复须写 dedupe_of；placement 落点存在；filed 须有 placement；lead_only 且 verified 给警告；报告覆盖每个条目 id；NOTE- 条目未入台账列入 info。

新增一批：`batches` 追加批次填台账；写 `prompt_lab/notes_batchN.md` 覆盖全部条目 id；跑 `python -X utf8 tools/intake_check.py --check`，通过后再跑 `python -X utf8 tools/validate_platform.py`；台账与报告随批次提交。

## 五、规模扩展策略

| 触发条件 | 动作 |
|---|---|
| 单批 > 40 条 | 先全量编号，再按类型分簇波次处理；禁止边编号边分流 |
| 出现新类型链接 | 先在校验器 TYPES 登记枚举再入库；未登记报错 |
| 同一来源重复出现 | dedupe_of 指向既有条目；URL 重复且无 dedupe_of 报错 |
| 待联网核验 > 15 条 | 核验分批，每批 ≤ 10；不可达与部分核验单列 |
| 批次间隔 < 1 天 | 上一批未过全量校验不开新批；台账数字冻结后再启 |
| 派生数字改动 > 10 处 | 先跑 `audit_agent_surface.py` 列承诺点集中同步；禁手工散改 |
| 条目数逼近评测器阈值 | 同步 `prompt_lab/prompts.json` 的 `quality_gates` 与 `stats`，不放宽不变量 |

分片：≤ 40 条单波次，主 Agent 顺序走完五阶段；> 40 条优先按 type 分片（同类型路径、落点一致），内部仍超量再按编号区间分片；> 100 条三波次：清点核验 → 分流草稿 → 整合校验，每波次并行 ≤ 4 个子 Agent。

必须串行：编号与去重裁决、条目合并落库、数字同步、全量校验。草稿与核验可并行。

缓存与增量：已核验 URL 结论留在 verify 字段，下一批复查只对未核验或变更项重跑；生成脚本当前全量重生成；历史批次结论不覆盖，去重只引用既有 id。

## 六、质量门禁与防回归

校验器职责见第二节流水线。门禁规则：数字口径唯一来源是 prompts.json stats，其余文档与首页数字由 audit_agent_surface.py 对账，手写口径不一致即失败；未核实项不得升级为已核实，unreachable、partial 保留标注，lead_only 不进提示词库；validate_platform.py 的公开版 lint 扫描本地绝对路径、项目专名、个人语料标识与时间戳，新文件入库前过同一套扫描；回归门槛：evaluate_prompts.py 不变量全过、keep 条目 delta ≥ 0、审计与台账 0 错误，任一不过批次不标记完成。

## 七、已落地与仍待以后

已落地（2026-12-21，助手本机执行，operator=assistant）：

- `evaluate_prompts.py` 的条目数与分数门槛改为读取 `prompt_lab/prompts.json` 的 `quality_gates`（条目 52、类别至少 8、revise delta ≥ 2、keep delta ≥ 0、new delta ≥ 2、优化版非 style 下限 16、style delta ≥ 4）；10 项不变量全过。
- 批处理分片脚本 `tools/shard_batch.py`：已把 `data/intake_ledger.json` 的 48 项切成 4 个 12 项分片，写入 `prompt_lab/shards/`（`intake_manifest.json` + `intake_shard_01..04.json`），并发上限与波次写在 manifest 中。
- 外部链接可达性复查脚本 `tools/check_links.py`：已对 `docs/sources.md` 与 `data/intake_ledger.json` 去重后的 101 个 URL 发起当时探测，78 个返回 2xx/3xx，23 个超时或返回错误；结果写入 `evidence/link_reachability.json`，只记录探测时点状态，不覆盖台账既有 verify 结论。
- 模型黑盒 A/B 已由助手在本机 Ollama 上代跑并接入哈希完整性校验；第二、第三模型与 v2 断言复核单独记录，见 `eval/personal_paths.md`（A3 `qwen3:4b` 原版 0.5000/0.5000、优化版 0.5000/0.4167，69/72 次因推理泄漏截断）。第五轮建第四模型 A4（`deepseek-r1:8b`，`num_predict=2048`）并跑满 72 格（70 份非空 + 2 次空 content），第六轮按「空回答计未通过」口径升为 ready：原版 0.5833/0.2500、优化版 0.7500/0.6667（pass@3/pass^3），口径为实跑后补定，留档在 track 的 `scoring_convention`。
- 截图 OCR 辅助脚本 `tools/ocr_screenshot_intake.py` 已接入本地 `minicpm-v:8b`，输出 JSON 草稿与参考文本对比（含 `--selftest`），不直接改台账。NOTE-31 回归因原始上传截图未留在本机工作区，改用人工转写重建的 1680×1948 长图验证链路：字符相似度 0.9797、词相似度 0.9740、精确行命中 8/19；出现 `<prompts>` 漂移与 `never do` 误读为 `always do` 的语义反转，因此 OCR 只能作草稿辅助，入库前必须人工核对否定词与安全条款。记录见 `evidence/personal_runs/artifacts/ocr/README.md`。
- 首轮 23 个不可达链接已完成复测分类并写入 `evidence/link_recheck.json`：4 个 URL 注释误入路径（去括号注释后可达）、1 个临时超时复测恢复、1 个 403 反爬、1 个真失联/路径变更（Anthropic `/news/agent-skills` 404，现存 `/news/skills`）、5 个网络超时/区域不可达、11 个 X/Twitter 域名握手超时。首轮 `evidence/link_reachability.json` 不改写。
- 二轮复测（2026-12-21 晚，第四轮）：对首轮 5 个网络超时 + 11 个 X/Twitter 握手超时共 16 个 URL 再次探测，1 个恢复可达（`https://modelcontextprotocol.io/specification/2026-07-28`，200），15 个仍超时（4 个网络超时 + 11 个 X/Twitter）；写入 `evidence/link_recheck_round2.json`，不改写首轮两个 JSON。
- 三轮复测与 404 修复（2026-12-22 早，第六轮）：15 个仍超时 URL 第三次探测仍全部失败（4 个网络超时 + 11 个 X/Twitter）；S40 的 Anthropic `/news/agent-skills` 仍 404，替代路径 `https://www.anthropic.com/news/skills` 返回 200（标题 *Introducing Agent Skills*，2025-10-16）并重定向到 `claude.com/resources/articles/skills`，`docs/sources.md` S40 已改；记录写入 `evidence/link_recheck_round3.json`。
- 第五批（2026-12-22）：用户口述两条知识点（B5-01 提示词写明长度/格式、B5-02 精准名词）登记为 `B5` 批次 2 项，`disposition=note_idea`，落入 `prompt_lab/notes/notes_ideas.md` 十四与 `stations/01_prompt/讲义.md` §2，报告 `prompt_lab/batches/notes_batch5.md`；不新建提示词条目，台账批次 4 → 5。

仍待以后：

- 图片 OCR 只到草稿辅助，未接入自动改台账；原始截图缺失时无法量真实扫描准确率。语音转写仍未接入，语音形式的提示词可能漏掉。
- 增量重建未实现，条目变动后产物全量重生成。
- 分片脚本只负责切片与生成 manifest，实际并行调度、失败重试与回写仍由主 Agent 按批次执行。
- 外链复查尚未定时化；已做三轮复测：首轮 23 个不可达分类，二轮 16 个超时项中 1 个恢复，三轮 15 个仍超时（4 个网络超时 + 11 个 X/Twitter，需换网络环境再判）；404 项已在 `docs/sources.md` S40 补替代链接。

## 八、多会话工作区协议（2027-01-01 · L14 / PR-1 / PR-5 / S-2）

同一仓库可能同时有多个会话或子代理在写。共享可变状态（工作树、`.ctx/`、`CHANGELOG.md`、`index.html`、`data/intake_ledger.json`）没有锁，按下面五条执行：

1. **单写者 / 分支隔离**：同一工作树同一时刻只允许一个写者；并行任务各用独立分支或 `git worktree`，合并由主写者串行完成。发现其他会话正在写（`git status` 出现来路不明的改动、`.ctx/intent.md` 刚被改写）先停手核对，不抢写、不代改他人未跟踪文件。
2. **写前 resync**：动手前先跑 `git status --short`，读 `.ctx/intent.md` 与 `.ctx/meta.json` 的最近更新，再跑一次 `tools/validate_platform.py` 确认起点是绿的；把起点状态与错误集合摘要记进自己的任务目录（`.ctx/<task>/`）。
3. **共享账本只追加**：`.ctx/intent.md`、`.ctx/commands.jsonl`、`.ctx/state.md` 只追加，每条带 task 标识（意图单标题或任务目录名）与时间；不改写其他 task 的段落。换目标走 `harness.py intent --amend --note "<用户确认原话>"`，不直接编辑旧内容。
4. **提交前回绿**：任何提交或交付前必须 `tools/validate_platform.py` exit 0；不得以"错误类别未变"当作完成。暂时回不了绿就开 WIP 分支或记 issue，不合入主干；提交前保存前后两份 errors 列表做"错误集合 diff"。
5. **回退点要保护未跟踪文件**：`backup create` 的 git tag 不包含未跟踪文件；存在新增未跟踪文件时，先另做目录快照（复制工作树到仓库外临时目录，排除 `.git`、`.ctx`），再开始改动，收尾时清理不再需要的过程快照。

协议生效前的违约案例与代价见 `docs/audits/2027-01-01-retrospective.md` §5（RC-1）与 §4.1（B09）。
