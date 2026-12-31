# REA 逆向拆解：2026-12-31 两篇文章（GeneLoop 效率自进化 / 罗平 GAIR 2026 演讲）

> REA = Reverse Engineering Analysis。逐篇按 L1 表层 → L2 结构 → L3 机制 → L4 边界 → L5 原理 → L6 迁移六层拆；最后给跨篇硬不变量、反向清单与最小样板。
> 编号与 `evidence.json` 的 EV-GL-xx / EV-LP-xx 一一对应。作者：池鱼cy。

---

## 一、GeneLoop：结构与语义分离的效率自进化（机器之心）

### L1 表层

- **一句话**：把大模型「想出来」的成功执行路径固化成可复用的结构（图 / 程序），下次直接跑结构，只在需要判断的地方回到大模型；越用越快、越用越省。
- **最抓眼的数字**：2.23×（201.7 → 90.6 s）、输出 Token −56%、8 项 Token −11.9%–51.6%、验收指标 +1.8–15.6 pp、1,478 组配对。
- **身份标签**：华中科技大学 + 新加坡国立大学；有一个平台（geneloop.ai）、一个桌面客户端、一个 DeepSeek Harness 插件、一个共享基因池（GenePool）。

### L2 结构层

- **角色**：System 2（慢，语义推理）/ System 1（快，结构执行）；验证器（本地认证）；GenePool（基因池 = 跨任务共享的结构库）；「鱼」（fork 出的下一代 agent）。
- **数据流**：
  1. 任务进来 → 先查有没有可复用的结构（基因）；
  2. 有 → 直接跑结构（0 token 的 fast step）；遇到结构覆盖不到的判断点 → 交回模型；
  3. 没有 → 模型正常做，成功轨迹留下来；
  4. 离线：从成功轨迹蒸馏结构（Partial Folding 抽代码；Transparent Tool Continuation 抽只读依赖图）→ 本地认证 → 入库；
  5. 认证过的结构可 fork / 继承，进入下一代。
- **两个运行时**：
  - `Partial Folding`：代码 / 文件 / 视频任务，从已完成 run 抽可复用代码，验证后在新输入上直接跑，再交回模型做任务特化。
  - `Transparent Tool Continuation`：原生 JSON 工具调用，不加新 schema；只读调用沿无环依赖图自动补全，把合并结果交回。

### L3 机制层

- **为什么省**：把「每次都要重新推理的那一段」从 token 生成变成确定性执行。
- **为什么不会太脆**：
  - 每个结构要过本地认证（certification），认证成本计入总账（τ² 20.5 s、AgenticVBench 231.1 s、AppWorld 1,070.6 s、InfoOrgBench 53.62 min）。
  - 只对「只读 / 可验证」的步骤自动续跑；写操作与策略判断交回模型。
- **为什么是图**：ATC 2026 论文 MotifAgent 的命题就是「Structure-Semantic Separation」——语义交给 LLM，结构交给图。
- **可复算的账**（脚本断言）：
  - 201.7 ÷ 90.6 = 2.226 → 2.23×；输出 Token −56.1%。
  - ChartMimic：(11.0 − 5.32) ÷ 11.0 = 51.6%。
  - AppWorld：(81.77 − 64.04) ÷ 81.77 = 21.68%。
  - 8 项验收增幅 1.82 – 15.56 pp；请求降幅 −9.4% ~ −43.3%。

### L4 边界层

- **子域会翻车**：AgenticVBench Repair 严格判分 1 → 0 / 18；Repurpose Token +7.7%、请求 +6.2%；τ² Airline 25/50、Token 2.26M → 2.75M。
- **不同底模幅度不同**：4 模型 90 题消融 −14.4% ~ −29.8%。
- **留出集增益很小**：ChartMimic 冻结库后 72 题可读 68 → 69（+1），Token −32.5%。
- **「执行阶段 Token」是转述口径**：报告给的是总 Token；文章多加了「执行阶段」限定。
- **两组视频案例**：首页四镜头 208.8 → 67.9 s（−67.5%）；Results `video-02-06` 201.7 → 90.6 s（2.23×）。不能混引。
- **自报成分**：「1,018 次只读查询 0 误写」「$0 离线模型费」都是官网自报；离线模型费为 0 ≠ 验证时间也为 0。

### L5 原理层

- **经验的两层**：语义（模型权重里的知识）与结构（可复用的执行拓扑）。LLM 每次都在重推结构 → 浪费；把结构外置、验证后复用 → 省。
- **效率自进化**：不改权重、不改 benchmark，只改「运行时用不用结构」。它更接近 **program synthesis + memoization** 的工程化，而不是模型训练。
- **验证成本必须计入**：否则「越用越省」是拿未来成本换现在的漂亮账（报告把 cert 时间写进总时间，是这一版最诚实的部分）。

### L6 迁移层（→ 用户态 harness / 本站第 2、3、4、7 站）

1. **只读链路自动续跑**：任何「只读查询 → 汇总」的 DAG 都可以做成 Transparent Tool Continuation 的简化版；写操作永远回到人 / 模型确认。
2. **经验固化成代码**：把重复成功的步骤写成脚本（本仓库的 `repro_*.py --selftest` 就是一种 Partial Folding）。
3. **配对账本**：同快照、同任务、冷启动 vs 复用，四列并报（验收 / Token / 请求 / 墙钟）。
4. **负例单列**：像 Results 一样把翻车子域单列，防「主指标全升」的错觉。

---

## 二、罗平 GAIR 2026：从视觉智能到物理智能（AI科技评论）

### L1 表层

- **一句话**：视觉智能（CNN → 3D → 生成 → 世界模型）之后，下一站是物理智能；物理智能的瓶颈不在「大脑」一个词，而在「身、手、脑、眼」四件事，以及把人类经验变成机器人技能的 harness。
- **最抓眼的数字**：10 万小时 Ego、350 g / 21 DoF / 四位数成本的灵巧手、PhysicalRSI 31.38% vs 22.48%、ATLAS 25% → 63%、SMASH 银牌、LocoMan 121 任务。
- **身份标签**：港大 MMLab 2019 起做具身；罗平 = 港大计算与数据科学学院教授 / 副院长 + 超维动力联合创始人；演讲是 GAIR 2026「空间智能与多模态」论坛（12-19）。

### L2 结构层

四件套 **身 / 手 / 脑 / 眼**：

| 层 | 问题 | 代表工作 |
|---|---|---|
| 身（本体）| 高自由度、拟人、可负担 | KAI / KaiBot 115 DoF、单手 36 DoF；KAI Halo 头环（8 摄 → 4 摄）|
| 手（灵巧操作）| 成本、可维修、触觉、遥操作 | MM-Hand（21 DoF、~350 g、~$1,400、15 路触觉）；MMGlove（缺）；ContactGlove（缺）|
| 脑（模型 / 智能）| 多模态理解、规划、少幻觉 | EmbodiedGPT → RoboCodeX → MM-ACT → RxBrain → GroundingPI → CodingDINO |
| 眼（视觉）| 定位 / 分割 + 生成 / 世界模型 | SANA-Video 2.0；StreamRender-H3；DexTouch-WM |
| **harness（桥）** | 把人类经验 / 视频变成可执行、可验证、可回滚的技能 | PhysicalRSI、ATLAS、RoboTwin 2.0、RoboDojo、SMASH、LocoMan、PickMan（缺）|

### L3 机制层

- **PhysicalRSI（Recursive Self-Harness）**：底模参数不动，改的是**技能代码 + 经验 + 探索策略**；有效的修改要独立验证后才保留，成为下一轮的基础。RoboDojo-Sim 36.27 分 / 31.38% SR（GPT-6 Astra 参考 agent 22.48%，+8.90 pp，相对 +39.6%）；叠衣服 27.5% → 60%（五轮）。
- **ATLAS（Agentic Harness for Whole-Body Intelligence from Human Video）**：一个人类视频 + 一个 prompt → 把动作切成导航 / 交互两段 → 按 affordance 与几何把交互段对齐到目标物体 → 冻结的全身 tracker 跟踪 → 在线 model-based RL 补跟踪差 → slow system 用机器人观测校核 harness 的接地。真实地面抓取 25% → 63%；SIMPLE 三项 29 / 28 / 30 of 30。
- **数据侧**：KAI Halo 众包 10 万小时（超维动力）；EgoWild 538.9 h（HKU 论文公开）。
- **评测侧**：RoboDojo 42 sim + 18 real、五维（Generalization / Memory / Long-Horizon / Precision / Open）；RoboDojo 入选 Claude Fable 5.2 系统卡（2026-11-11）；SMASH 用同一本体（智元远征 A3）比算法，11 分制、全自主。

### L4 边界层

- **数字并口径**：10 万小时（KAI Halo）≠ EgoWild 538.9 h / 1,282 类物体。
- **成本口径**：MM-Hand ~$1,400 ≈ ¥1 万（四 / 五位边界），文章写「四位数人民币」。
- **仿真到真机仍远**：LocoMan 纯仿真训练，G1 四项平均约 47.5%；8 项未见任务最好 22.5%、换物体 40%、换技能组合 5%。
- **未回源**：PickMan、MMGlove、ContactGlove 指尖 100+ 接触点、「28 企业 / 8 高校 / 3 机构 / 66 模型」、LocoMan 细分数。
- **「类人竞技级复杂运动仍需专门技术积累」**：eefocus 报道原话——通用 AI 当「遥控器」能移动 / 取放，但竞技类仍需专项。

### L5 原理层

- **具身的三重离散**：语言 token ↔ 物理动作（幻觉）、人类手 ↔ 机器人手（具身差）、仿真 ↔ 真机（分布差）。
- **Physical RSI 的回答**：不改参数，把「改 harness 代码」当成可进化的对象——「机器人自己改代码」；成功的修改要能被验证、保留、复用。
- **数据—模型—本体—harness 闭环**：数据决定泛化，模型暴露问题，问题回流到数采与硬件。
- **同构**：System 2（慢思考）→ System 1（快执行）是数字域；slow system → harness 代码 → 冻结 tracker 是物理域。

### L6 迁移层（→ 本站第 4、7、8、9 站）

1. **harness 是可进化对象**：不只是写循环，而是「记录 → 改代码 → 验证 → 保留」。
2. **「不改参数」的路线**：对做毕设 / 个人项目的成本结构友好（不用训练）。
3. **评测要同本体**：SMASH 用统一本体消除硬件差、只剩算法差——这是干净对照的设计。
4. **数字的第一反应**：查一手 dataset release（hours / objects / episodes）。

---

## 三、L5 汇总：跨两篇的 8 条硬不变量

1. **慢推理要被固化**：不固化就会随轮数 / 任务量重复付费（GeneLoop 的 token 曲线；PhysicalRSI 的 5 轮迭代）。
2. **可固化的最小单元是可执行结构 / 代码**，不是自然语言经验。
3. **验证是固化的前提**（本地认证 / 独立验证 / 严格 judge）。
4. **验证成本要计入总账**（cert 时间 / 1% 成本 / 叠衣服 5 轮）。
5. **只读可以自动，写入必须回人 / 回模型**（Transparent Tool Continuation 的 DAG 只走只读）。
6. **复用有边界**：Repair 1→0/18、Airline 持平、LocoMan 未见任务 5%——在要改既有成果 / 高度不确定的分支上会失灵。
7. **数据 / 经验的口径必须查一手**：10 万 h vs 538.9 h。
8. **同构**：数字域 System 2 → System 1 与物理域 slow system → harness 代码是同一件事。

## 四、反向清单（「看起来对但别信」）

- ❌「GeneLoop 8 项全部提升，没有回归」→ 主验收指标全升，但 Repair / Repurpose / Airline 有反例。
- ❌「−11.9%–51.6% 是执行阶段 Token」→ 报告口径是总 Token。
- ❌「2.23× 与 −67.5% 是同一个视频」→ 不是同一组记录（201.7→90.6 vs 208.8→67.9）。
- ❌「$0 学习成本 → 零成本」→ 认证 / 验证时间照算。
- ❌「HKU 实验室采集 10 万小时 Ego」→ 10 万 h 是超维动力 KAI Halo 众包；HKU 论文 EgoWild 538.9 h。
- ❌「MM-Hand 四位数人民币」→ 官网 ~$1,400 ≈ ¥1 万。
- ❌「仿真训练在真机平均一半成功」→ 47.5% 是文章说法，摘要未核到；即便为真，未见任务只有 22.5% / 40% / 5%。
- ❌「RoboDojo 有 66 个模型 / 28 企业」→ 官网没有汇总数。

## 五、最小样板（伪代码，非可运行代码）

```
# A. 只读 DAG 自动续跑（Transparent Tool Continuation 的简化版）
res = tool_call(request)                       # 返回 live IDs
if res.readonly and dependency_graph_acyclic(res):
    chained = run_followups(res, only_readonly=True)
    hand_back(merge(res, chained))             # 把合并结果交回模型
else:
    hand_back(res)                             # 写操作 / 有环 → 交回模型

# B. 结构固化（Partial Folding 的简化版）
traj = record_successful_run(task)             # 记录成功轨迹
code = extract_reusable_snippet(traj)          # 蒸馏出可复用代码
assert certify(code)                           # 本地认证（时间计入总账）
pool.add(code, task_signature)

# C. Physical RSI 的一轮（简化版）
score = evaluate(harness)
candidate = edit_skill_code(harness, failure_log)
if validate(candidate) and evaluate(candidate) > score:
    harness = candidate                        # 有效修改才保留
```

---

作者：池鱼cy · 让AI更会用AI
