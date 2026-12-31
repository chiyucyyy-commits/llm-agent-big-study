# 第 5 站锚点：正式记忆、候选流程与人工升格

只读快照：`evidence/anchor_snapshot.json`

| 机制 | file:line | 做什么 | 为什么这么写 | 取舍 |
|---|---|---|---|---|
| 正式记忆存储 | `REF:ai/memory.py:15-206` | 集合 `agent_memory`；`MAX_TEXT=500`、`MAX_ITEMS=50`、`PROMPT_MAX_CHARS=1200`；保留 `basis/verbatim_quote/supersedes` 审计字段；`add_memory` 超限或非法抛 `MemoryDenied` | 记忆会跨会话注入，必须有硬上限、来源与替代关系，否则无限膨胀 | 500 字符会截断长经验；50 条上限需要淘汰策略，淘汰会丢信息 |
| 提示注入裁剪 | `REF:ai/memory.py:193-206` | `format_for_prompt` 在 1200 字符预算内格式化记忆 | 控制每轮上下文成本 | 预算小可能挤掉低重要度但相关的内容 |
| 候选状态机 | `REF:ai/memory_candidates.py:18-242` | `pending / confirmed / rejected`；问题候选每轮最多 2 个、单个最多 120 字符 | 把“模型想记”与“已确认记忆”分开，控制打扰与污染 | 候选需要人来确认，交互成本高；批量场景要配置审批流 |
| 提议校验 | `REF:ai/memory_candidates.py:122-171` | 要求 `evidence_msg_id` 对应真实 user 消息，否则 inactive；`model_inferred` 显式标记 | 防止模型把自己的推断或 assistant 的话当作用户事实 | 只校验“引用存在且来自用户”，不证明用户真实意愿；仍需人工确认 |
| 确认再验 | `REF:ai/memory_candidates.py:204-229` | `confirm_candidate` 再验证据后才写 memory | 防候选在队列期间证据被删或失效 | 确认后证据变化不会自动回滚记忆，需要 supersedes/审计追溯 |
| 拒绝出口 | `REF:ai/memory_candidates.py:232-242` | `reject_candidate` 记录拒绝 | 拒绝也是数据，可用于改进候选提取 | 拒绝原因若不结构化，难以统计 |
| 三文件职责 | R02 `:111-134` | AGENTS 主动规则 / MEMORY 被动经验 / USER 判断偏好 | 区分“每次必须遵守”“可检索经验”“用户偏好” | 这是调研二次整理，原博文未全量复核；本平台把它当治理假设并用复现与参考项目代码作旁证 |
| 经验层原则 | R13 `:101-127` | 能机检的经验编译成闸门；不能机检的才留作上下文；警惕“系统自己长出来”的成本被低估 | 事故经验若只写成提醒，下次仍靠回忆 | 原文未回查，仅作设计线索；本平台以复现固化规则 |

## 为什么“升格”必须由人

`memory_candidates.py` 允许模型提议，但确认与写入正式记忆需要人工；从记忆升格为 AGENTS 主动规则会改变此后每一次会话的行为，影响面远大于单条记忆。因此本平台硬性规定：**模型只能提候选，人工确认并留回滚点；生成者不能自任最终判定。**来源：`REF:ai/memory_candidates.py:122-242`；R02 `:111-134`；R13 `:101-127`。

## 取舍

- 复现包含参考项目尚未实现的生产规则（TTL 遗忘、slot 冲突取代、AGENTS 回滚点），用于演示机制；这组差距可作为第 9 站的改进项。

---

作者：池鱼cy · 让AI更会用AI
