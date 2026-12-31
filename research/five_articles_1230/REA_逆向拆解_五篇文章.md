# REA 逆向拆解：2026-12-30 五篇文章

> 六层：L1 表层（它说了什么）→ L2 结构层（怎么组织）→ L3 机制层（靠什么运转）→ L4 边界层（什么时候失效）→ L5 原理层（跨篇硬不变量）→ L6 迁移层（我们该搬什么）。
> 证据标签同主报告：【验】【文】【推】【缺】。

---

## 一、DataWorks DataAgent 可观测（阿里技术）

### L1 表层
给「数据 Agent 的可观测」定三问（好不好用/快不快/贵不贵）、三要求（能回放/能归因/能算账）；复盘 1.0 日志 → 2.0 指标 → 3.0 trace+log+metric 的演进。

### L2 结构层
- 一条对话 = 一条 trace；一步处理 = 一个 span；子代理 span 嵌套在主代理 span 下面。
- span 类型枚举：模型调用 / 工具执行 / 子代理调用 / 结果合成；父子用 `step id` 显式记录。
- 状态跳变（创建 / 执行 / 失败 / 重试 / 打断）= span 事件，不是新 span。
- 四条原则：可理解（LLM 也能读）· 可定位（traceparent 主键）· 可分析（TTFT/步数/工具数）· 可演进（粒度×生命周期×存储×成本）。
- 四类隔离：链路 / 字段 / 存储 / 消费；三层权限：trace → span → 明细，最细一层只留长度摘要。

### L3 机制层
- **传播**：`traceparent` = `00-<32 hex trace-id>-<16 hex parent-id>-<2 hex flags>`，即 16 B + 8 B + 1 B = 25 B 的二进制 → 55 字符；跨服务原样透传，是「采集 → 处理 → 关联 → 消费」的同一把主键。
- **组织**：span 是邻接表（`span_id`, `parent_step_id`, `step_type`, `status`, `error_code`, `duration_ms`, `ttft_ms`, `input_summary`, `output_summary`, `token_usage`）。
- **归因**：`cost_share(step_type) = Σtokens(step_type) / Σtokens(all)`；必须把 `cache_creation` 与 `cache_read` 分开记，并拆开窗口预填充。
- **脱敏**：`level ≥ L4 ⇒ 只写 len(input)/len(output)`，不写原文。

### L4 边界层
- 前提是「全链路统一结构化日志」——日志不成体系时，trace 树是空中楼阁。
- 没有统一 token 计费标准：只能估算（字数/分词器），所以 **schema 必须标 `estimated: true`**，否则账单不可信。
- 成本归因边界要业务与提示词团队联合校准——单靠 infra 团队分不清「这 800 token 是用户问题还是业务字段」。
- 「LLM 读 trace 摘要」未做评测，天然带 hallucination 风险。
- 只提 traceparent，未提 tracestate（跨厂商的扩展状态没处放）。

### L5 原理层
1. **用户可见单元决定 trace 粒度**：一条对话一条 trace，不然「回放」就断了。
2. **状态机必须可枚举成事件**，否则无法查「在哪一步失败/被谁打断」。
3. **同一份数据三类消费者（人 / LLM / 账单）三种视图**；越往下游越要摘要化——默认拒绝给原文。

### L6 迁移层（→ 用户态 harness / 本站第 4、7 站）
- 可抄：① 给每次会话写一个 uuid 当 trace id；② 每步落 `{span_id, parent, type, status, error, duration, tokens:{in, out, cache_write, cache_read}}`；③ 单价 `estimated` 标记。
- 不抄：三层嵌套子代理数据结构（个人 harness 用不上）；L1–L4 四级权限（过重）。

---

## 二、Kimi for Science（月之暗面）

### L1 表层
开放权重为什么对科研重要（可定制 / 自主可控 / 可审计）＋ 生命科学套件（20 skills、10+ 数据库）＋ 两个后训练案例（Benchling、Periodic Labs）＋ 开源 Infra（MoonEP、Checkpoint Engine、AgentENV、Mooncake）＋ Kimi for Science 计划。

### L2 结构层
- 论题 → 三条理由 → 一个产品（套件）→ 两个案例 → 四件 Infra → 一个计划。
- 案例表：`合作方 | 底座 | 数据 | 基准 | 结果`。

### L3 机制层
- **领域后训练闭环**：真实任务（2,000 个湿实验）→ 细分基准（BenchBench-Protocol：149 题 / 96 协议 / 9 领域，来自科学家对已发表协议的真实修改 diff）→ 两周、100 步后训练 → 46.9% → 71.8%，超 Claude Opus 5.5 11.3pp。
- **材料案例**：K2.6 → Neon（约 1T 参数），FrontierXRD 134 样本 2.7% → 55.3%；数据来源 = 实验室自产合成数据 + 文献；已接入自动化实验室做正反馈（合成 → 测 XRD → 分析 → 下一轮）。
- **skills 套件**：20 个 skill 包 + 10 个以上数据库连接器（PubMed / Open Targets / ClinicalTrials.gov / ChEMBL / RCSB PDB / AlphaFold DB / UniProt）——把「检索→结构→活性→临床」串成工具链，由模型按任务自动调用。
- **开源 Infra 四件**：MoonEP（EP 通信）· Checkpoint Engine（权重热更）· AgentENV（microVM 沙箱，数千万次 rollout，峰值吞吐比 E2B / Cube 高 8.2× / 42.0×）· Mooncake（KVCache 分离式推理，>1,000 亿 token/日）。

### L4 边界层
- 自报告，无第三方复现；无训练 token、GPU 时、成本、超参。
- 基准版本漂移：8 月 45.7% / Opus 5 59.2% → 12 月 46.9% / Opus 5.5 60.5%（官方未解释口径）。
- 套件是「早期版本」，无价格、无 licence、无插件自身的测试结果。
- 官方自己承认：复杂科学推理仍与前沿模型有差距；「科研 Scaling Law」还是问号。
- Neon 的 55.3% 用 LLM-Judge（Opus 5 + GPT-5.6-Sol 合议）打分，与人类专家的一致率为 74.6% vs 77.2%——**分数本身就是个估计量**。

### L5 原理层
1. **领域后训练的收益 ∝ 评测离真实任务的距离**：BenchBench-Protocol 的题是「科学家真实改过的协议 diff」，不是专家出的题。
2. **开放权重 = 可审计的前提**：不给权重，就不可能在私有集群里记录并复核工具调用轨迹。
3. **小团队也能赢窄任务**（约 1,300 张 H200）——因为评测窄、数据私有、反馈快。

### L6 迁移层（→ 本站第 8 站、第 3 站、第 7 站）
- 抄「案例表」四列模板（底座 / 数据 / 基准 / 结果）。
- 抄「benchmark 来自真实修改 diff」的设计思路 → 对本站评测题：题目要来自真实的失败，不要来自编题。
- 抄「skill = 封装 + 自动调用」的描述方式（第 3 站工具体系）。

---

## 三、Agent 成本优化（腾讯云开发者）

### L1 表层
输出砍 44% 账单没动 → 先打印账单（四栏）→ 四漏点 → 前三类怎么改 → 缓存这笔账最容易被算错 → 社区工具实测 → 场景选型表 → 结论。

### L2 结构层
- `账单 = 模型输入 + 调用次数 + 输出 + 计费方式`（四漏点）。
- `输入类：去旧、去重、去远`。
- `成本 = Σ_tokens[type] × price[type]`，price 有 full / hit / write / off-peak 四个面。

### L3 机制层
- **缓存有效价**：`E(h) = 0.1·h + 1.25·(1−h)`（Anthropic 口径，未命中按写入算）；`h=0.9 → 0.215`；`h=0 → 1.25`（比全价还贵 25%）；**没命中就写不划算**。
- **写入回本点**：写溢价 0.25×，读折扣 0.9× → 只要被复用 ≥1 次就回本（0.25 < 0.9）。
- **削减上限定理**：某类 token 削减 `c` 对总账单的最大影响 = `s_type × c`。输出占比 0.3%、砍 44.1% → 最多影响 0.13% 的 token —— 与 LemonCrow 观察到的 +0.06% 总成本同量级。
- **DeepSeek 56.3%**：3,420 / 6,080 = 56.25%。
- **语义缓存假命中**：`sim ≥ 0.78` 命中但结果不同；`0.08` 只是相似 → 阈值不能只看相似度，要有 guard。
- **cost-aware 排序**：稳定块（system prompt / 工具定义）放最前 → 才有前缀缓存；中间改一个字节，后面全 miss。
- **路由**：先判难度再选模型档；**effort**：reasoning effort 四档；**max_tokens**：兜底不是目标。

### L4 边界层
- 「省 token 工具」自报数字与账单不符：JetBrains 测 RTK 低 effort 下每任务中位成本 +7.6%；arXiv 2607.12161 测 RTK 省 1.3% 工具输出 ≈ 0.04% 成本；可访问上下文的成本上限 ≈ 6%。
- 改 prompt 结构（比如动态插工具、插日期）会打断 cache 前缀 → 省了 token 赔了缓存。
- 压缩有质量代价（TokenEconomizer 最大降幅那组 pass@1 −1.0pp）。
- 平台计费口径不统一（usage 字段藏、cache 计价不同、峰谷价）→ 必须先读账单再建模。
- 只适用于「对延迟不敏感、对价格敏感」的场景；latency 也是成本。

### L5 原理层
1. **先量后砍**：没有账单就没有优化。
2. **命中率是状态变量**，不是常数——每改一次前缀缓存就归零。
3. **收益上限 = 该 token 类别的账单占比**；错配杠杆等于白干。
4. **任何压缩都是拿质量换 token**；要报 pass@1。
5. **缓存是一笔金融账**：写是投资（1.25×），读是回报（0.1×），TTL 是到期日。

### L6 迁移层（→ 本站第 2 站、第 4 站、第 7 站）
- 给用户态 harness 加一个 `cost_ledger.jsonl`：每轮 `{tier, tokens_in, cache_read, cache_write, tokens_out, price_table_version, estimated}`。
- 在上下文讲义里加一条「改前缀 = 清缓存」的提醒。
- 做一个「削减上限」心算：先看某类 token 在账单里的占比。

---

## 四、年终盘点（腾讯云开发者）

### L1 表层
35 篇左右 2026 年推文索引，分 6 栏；核心论点：词汇迁徙 Prompt → Context Engineering → Harness Engineering → Skill。

### L2 结构层
- `AI 技术 / 架构经典 / WorkBuddy / 奇怪的知识 / 年度词汇` 五块。
- 高频主题：Harness（多篇）、记忆（TencentDB Agent / WorkBuddy / Agent 记忆系统「相变」）、Code Review（微信团队）。

### L3 机制层
- **词史即边界史**：Prompt（把话说明白）→ Context Engineering（把上下文选对）→ Harness Engineering（把执行环境搭对）→ Skill（把专业能力封装复用）。
- 同页出现的「Harness Engineering 五层结构」是另一篇文章的「五层」，与本站「五层骨架」字同义不同【推】。
- 记忆三层（工作 / 长期 / 组织）在 TencentDB Agent 与 WorkBuddy 两篇里重复出现，说明是团队内部共识词。

### L4 边界层
- 目录页无数据，不能做证据；标题里的数字（如 20–30%）是转述。
- 微信内链会腐（站外不可达），本包只据标题与摘要。

### L5 原理层
- 每一代新词，都是上一代把模型当人用失败之后的工程化修正；命名的变化 = 责任从模型转给外部系统。

### L6 迁移层
- 当阅读索引：优先补读 5 篇（Harness Engineering 五层结构 / DeepSeek Harness 拆解 / 微信 AI code review / Agent 记忆系统「相变」/ TencentDB Agent 长期记忆实践）。
- 在 `00_baseline` 的脉络里加一行「词史」。

---

## 五、AI Infra 与内存墙（腾讯技术工程）

### L1 表层
为什么瓶颈在内存 → 批处理（PagedAttention）→ 压 KV（MLA）→ 稀疏注意力（DSA、CSA / HCA / SWA）→ 线性注意力（KDA）→ 工程 → 存储（MFlashKV）→ phase sensitivity → V4.1-Flash → 工程清单。

### L2 结构层
四层「拆着扛」：**模型结构**（MLA / 稀疏 / 线性）→ **缓存管理**（PagedAttention / IndexCache）→ **存储分层**（MFlashKV / offload）→ **部署**（block size / phase-aware）。

### L3 机制层（可复算的公式）

| 量 | 公式 | 数值 |
|---|---|---|
| Roofline 脊点 | 峰值 FLOPS ÷ 带宽 | H800：989 / 3.35 = **295**；H20：148 / 4.0 = **37**；L40S：362.05 / 0.864 = **419** |
| KV / token（MHA/GQA，FP16） | `2 × L × H_kv × d_head × 2` | Llama-7B 类：2×32×8×128×2 = **131,072 B = 128 KiB** |
| 并发 KV 读量 | KV/token × 序列长 × 并发 | 128 KiB × 4096 × 16 = **8 GiB** |
| MLA KV / token | `(512 + 64) × 2 B` | **1,152 B** |
| DSA 索引器额外 | `128 dim × 2 B` | +256 B → 1,408 B（+16%） |
| 3:1 混合 KV 占比 | `1/4` 的层是 MLA，`3/4` 是固定状态 | KV 约降到 **1/4** |
| MFlashKV 成本降幅 | `1 − 8.38 / 1475.6` | **99.43%**（美元口径 1 − 1.25/220 = 99.43%） |
| Phase 周期 | = 压缩步长 S | V4 = 4，V4.1 = 2 |

- **为什么 decode 是带宽瓶颈**：batch=1 时每 token 只做 ≈1 FLOP/byte 的算术强度，远低于脊点（295 / 419 / 37）→ 读权重是全部时间。
- **PagedAttention 修复的是碎片**：预留 / 内部碎片 / 外部碎片三种浪费 → 20.4–38.2% 有效 → 分页（block=16）按需分配。
- **稀疏注意力修复的是读多少**：DSA 的 lightning indexer（64 头、FP8）+ top-2048 选择，把每层「读全部 KV」变成「读 2048 个」。
- **linear attention 修复的是「有没有 KV」**：KDA 的固定大小状态 → 每层 O(1) 状态，3:1 混比取折中；代价是状态容量有限。
- **MFlashKV 把延迟藏起来**：需要模型配合（trained 2-layer lookahead）才能把 4 KiB 的 SSD 读藏进两层计算窗口。
- **phase sensitivity**：压缩步长引入「相位」坐标 → 同一条信息在不同相位检索率最高差 40.2pp；后训练能压到 6.1pp，但周期仍在。

### L4 边界层
- Roofline 是峰值账（实际 MFU 远低）；稀疏/线性注意力对质量的损失不是零。
- 混合架构的 **state 一致性**难（ReplaySSM、回滚）；MFlashKV **必须重新训练**（未训练时 RULER-32K 81.8% → 70.2%），且独占 NVMe 控制器。
- 索引器自身也要缓存（+16%），且索引 KV 可超过 1.5M token——「稀疏」不等于「免费」。
- 「1M 上下文 380 GB」没给并发假设；L40S 366 TFLOPS 是笔误（应为 362.05）。
- Phase sensitivity 是「平均分」的盲区：任何分块压缩模型都可能中招。

### L5 原理层
1. **内存墙是渐近的**：FLOPS 60,000× vs 带宽 100× —— 20 年没变。
2. **所有 attention 优化都在减少「每 token 要读的字节数」**：MLA 压维度、稀疏压个数、线性压「没有历史」。
3. **没有免费午餐**：省下的每字节，要么换质量（稀疏/量化），要么换状态（线性），要么换工程（offload / 重训）。
4. **Agent 场景让 KV 只增不减**：多轮工具调用会累积历史 → 缓存容量变成一等公民。
5. **评测要按相位**：平均分掩盖系统性弱点。

### L6 迁移层（→ 本站第 2、4、7、8 站）
- 抄三个公式进讲义：Roofline、KV/token、`2×L×H×d×bytes`。
- 抄「四层拆着扛」的图：模型结构 / 缓存管理 / 存储 / 部署。
- 抄 phase sweep 的评测法：同一题平移几个 token 再测一次。
- 抄「四层成本」：应用侧（token 账）↔ infra 侧（KV 账）。

---

## 六、L5 汇总：跨五篇的 10 条硬不变量

1. **先量后砍**：没有账单/度量，不做优化（文3、文1）。
2. **收益上限 = 该类别在总账中的占比**（文3）。
3. **缓存命中率是状态变量**：改前缀即清零（文3、文5 前缀缓存）。
4. **可观测的粒度由用户可见单元决定**：一条对话一条 trace（文1）。
5. **同一事实三类消费者**：人看全、LLM 看摘要、账单看聚合（文1）。
6. **领域后训练的收益 ∝ 评测与真实任务的距离**（文2）。
7. **内存墙是渐近的；所有 attention 优化都在减少每 token 读字节数**（文5）。
8. **没有免费午餐**：节省 = 质量 / 状态 / 工程的置换（文5）。
9. **平均分掩盖相位弱点**（文5 的 phase sensitivity）。
10. **词史即边界史**：命名换了，责任从模型转到外部系统（文4）。

---

## 七、反向清单（「看起来对但别信」）

- ❌「输出压短，账单就降」→ 输出常只占 0.3% 的 token（文3）。
- ❌「工具自报省 60–90% 就是账单省的」→ 反例见 JetBrains 复测与 arXiv 2607.12161。
- ❌「缓存命中率 × 折扣」一刀切 → 忘了 1.25× 写入与写入回本点。
- ❌「稀疏/线性注意力能无损替代」→ 相位敏感、状态有限、需重训。
- ❌「L40S 366 TFLOPS FP16」→ 362.05 dense；366 是 TF32 稀疏。
- ❌「词条一样就是同一件事」→「Harness 五层」与本站「五层骨架」不同义。
- ❌「BenchBench 46.9% 与 8 月 45.7% 矛盾」→ 更像版本重跑，不是造假；官方未说明口径。

---

## 八、最小样板（伪代码）

```text
# 一次 agent 调用的成本账（对齐文1 × 文3）
span = {
  trace_id, span_id, parent_step_id,
  step_type: "llm_call" | "tool_call" | "subagent_call" | "synthesis",
  status, error_code, duration_ms, ttft_ms,
  tokens: {input, cache_read, cache_write, output},
  price_version: "2026-12-30",
  estimated: true,           # 估算即标
  input_digest: sha256[:8], output_len
}

eff_price(h, in, out, cache_read, cache_write):
  return in*(1-h) + cache_read*h + cache_write*(1-h)   # 文3：0.1h + 1.25(1-h)

cost_share(step_type) = sum(tokens_by_type[step_type]) / sum(all_tokens)

# 削减上限
max_effect(cut_ratio, type_share) = cut_ratio * type_share
# 例：0.441 * 0.003 = 0.00132 → 0.13%

# KV 预算（文5）
kv_bytes_per_token = 2 * layers * kv_heads * head_dim * dtype_bytes
kv_total = kv_bytes_per_token * seq_len * concurrency
```
