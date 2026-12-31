# 第六批外部生态与概念边界扩展盘点（B6，2026-12-23）

对应台账：`data/intake_ledger.json` 的 `B6` 批次（共 28 项）。详细调研与取舍说明见 `research/agent_ecosystem_2026/外部生态与概念边界扩展调研.md`。

## 一、逐项清单与核验状态

| ID | 材料 | 类型 | 核验状态 | 处置 | 落点 / 说明 |
|---|---|---|---|---|---|
| B6-01 | Remembering Is Not Being Right (状态持有≠核查) | paper | verified | source_registration / filed | `docs/sources.md#S109`、`stations/02_context_rag/讲义.md`、`stations/02_context_rag/repro/state_check.py` |
| B6-02 | Context Compaction 与任务方向保持 | paper | verified | source_registration / filed | `docs/sources.md#S110`、`stations/02_context_rag/讲义.md` |
| B6-03 | ClawShiftBench 跨契约结论可移植性 | paper | verified | source_registration / filed | `docs/sources.md#S111`、`stations/07_eval_evidence/讲义.md`、`stations/07_eval_evidence/repro/eval_contract_portability.py` |
| B6-04 | Mark Now, Sweep Later 前缀缓存延迟清扫 | paper | verified | source_registration / filed | `docs/sources.md#S112`、`stations/02_context_rag/讲义.md`、`stations/02_context_rag/repro/lazy_sweep.py` |
| B6-05 | HaluMem 记忆三段幻觉评测 | paper | verified | source_registration / filed | `docs/sources.md#S113`、`stations/05_memory_state/讲义.md`、`stations/05_memory_state/repro/memory_ops_hallucination.py` |
| B6-06 | HaluMem 官方代码仓库（CC BY-NC-ND 4.0） | repo | verified | source_registration / filed | `docs/sources.md#S113` |
| B6-07 | TokenEconomizer 黑盒成本控制 | paper | verified | source_registration / filed | `docs/sources.md#S114`、`stations/04_loop_harness/讲义.md` |
| B6-08 | TokenEconomizer 代码仓库 | repo | verified | source_registration / filed | `docs/sources.md#S114` |
| B6-09 | Lossless Is Not a Benchmark Score 发生次数契约 | paper | verified | source_registration / filed | `docs/sources.md#S115`、`stations/05_memory_state/讲义.md` |
| B6-10 | Reference-Free Skill-Based Self-Evolution | paper | verified | source_registration / filed | `docs/sources.md#S116`、`prompt_lab/notes/notes_ideas.md` |
| B6-11 | Flag or Proceed 升沉通道与静默收尾 | paper | verified | source_registration / filed | `docs/sources.md#S117`、`stations/06_multi_agent_graph/讲义.md` |
| B6-12 | Freehand 预印本（拐杖到牢笼） | paper | verified | source_registration / filed | `docs/sources.md#S118`、`stations/04_loop_harness/讲义.md` |
| B6-13 | 微软 FreeHand 仓库（Alpha 无沙箱） | repo | verified | source_registration / filed | `docs/sources.md#S118` |
| B6-14 | Less Is More: 不可逆语义优先构建排序 | paper | verified | source_registration / filed | `docs/sources.md#S119`、`stations/04_loop_harness/讲义.md` |
| B6-15 | MCP 2026-07-28 Security Best Practices | site | verified | source_registration / filed | `docs/sources.md#S120`、`stations/03_tools_interfaces/讲义.md` |
| B6-16 | MCP 2026-07-28 Tools 规范（排序/x-mcp-header/句柄/错误分类） | site | verified | source_registration / filed | `stations/03_tools_interfaces/讲义.md` |
| B6-17 | NVIDIA SkillSpector 技能安全扫描 | repo | verified | source_registration / filed | `docs/sources.md#S121`、`stations/03_tools_interfaces/讲义.md` |
| B6-18 | Anthropic 官方 skills 示例仓 | repo | verified | source_registration / filed | `docs/sources.md#S122`、`stations/03_tools_interfaces/讲义.md` |
| B6-19 | Pi 极简可嵌入 Agent 内核（原 badlogic/pi-mono 重定向） | repo | verified | source_registration / filed | `docs/sources.md#S123`、`stations/03_tools_interfaces/讲义.md`、`stations/04_loop_harness/讲义.md` |
| B6-20 | OpenAI Codex Skills Catalog（登记生态坐标） | repo | verified | resource_list / filed | `docs/external_landscape.md` |
| B6-21 | MCP 旧 specification 仓（301 迁移到 modelcontextprotocol/modelcontextprotocol） | repo | verified | resource_list / filed | `docs/external_landscape.md` |
| B6-22 | 掘金 ikoala：DeepSeek Harness 与 Pi 源码对比全文 | article | verified | source_registration / filed | `docs/sources.md#S124`、`stations/04_loop_harness/讲义.md` |
| B6-23 | B 站：同模型七款工具 Harness 同题实测（API 核元数据） | site | verified | source_registration / filed | `docs/sources.md#S125`、`stations/04_loop_harness/讲义.md` |
| B6-24 | B 站：8 个 AI 记忆系统六维横评（API 核元数据） | site | verified | source_registration / filed | `docs/sources.md#S126`、`stations/05_memory_state/讲义.md` |
| B6-25 | MisakaNet 失败记忆库与 E0–E4 证据分级 | repo | verified | source_registration / filed | `docs/sources.md#S127`、`stations/05_memory_state/讲义.md` |
| B6-26 | A2A 官方仓库（opaque agent 互操作） | repo | verified | source_registration / filed | `docs/sources.md#S128`、`stations/06_multi_agent_graph/讲义.md` |
| B6-27 | X 线索：TokenEconomizer 作者发布帖（仓库徽章发现） | x | unreachable | lead_only / deferred | `research/agent_ecosystem_2026/外部生态与概念边界扩展调研.md` |
| B6-28 | None | text | unreachable | lead_only / deferred | `research/agent_ecosystem_2026/外部生态与概念边界扩展调研.md` |

## 二、关键闭环说明

- **提示词库不变**：本批没有改写 `prompt_lab/prompts.json` 的 64 条提示词（B6 只补机制概念、名词与边界，不混入非提示词口号）；因此 `build_library.py` 与静态契约评测不需要重生成。
- **台账状态说明**：B6-27（X 推文链接，由 TokenEconomizer README 徽章发现）与 B6-28（小红书搜索，无具体 note id 可核）因网络超时与登录/工具策略限制标 `lead_only` + `unreachable` + `deferred`，不进讲义事实来源。B6-20、B6-21 标为已核实的生态坐标登记（`resource_list`）。
- **B6-16 与 S20 关系**：B6-16 是 S20 同一规范版本的 `server/tools` 子页，因其 URL 未单独出现在既有台账中且补充了确定性排序/`x-mcp-header`/句柄归属细节，单独成项并指向讲义落点（未给独立新 S 编号，避免与 S20 重复）。
- **派生校验**：`build_repro_runs.py` 已全量实跑 17/17 pass，`check_repro_offline.py` 16/16 pass。

---

作者：池鱼cy · 让AI更会用AI
