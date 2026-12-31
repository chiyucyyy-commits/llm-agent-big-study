# -*- coding: utf-8 -*-
# Mixtral 工作站 — Jiang et al. 2024 "Mixtral of Experts (arXiv:2401.04088)，Sparse Mixture-of-Experts 稀疏专家混合架构

META = {
    "name": "Mixtral",
    "en": "Mixtral 8x7B · Sparse Mixture of Experts (SMoE)",
    "paper": "Jiang et al. · Jan 2024 · arXiv:2401.04088",
    "theme": "稀疏混合专家 · Top-2 门控路由 · 共享注意力",
    "summary_pro": "在 Llama 架构基础上将部分 Transformer Block 的稠密 FFN 替换为稀疏专家混合层（MoE 层）：每个 token 独立经过 Top-2 门控路由器从 8 个专家 FFN 中仅选 2 个计算并按门控概率加权求和。Mixtral 8x7B 总参数约 46.7B（常称 47B），单 token 激活参数仅约 12.9B，采用共享注意力与滑窗注意力（SWA，窗口 4096），支持 32k 上下文。",
    "summary_teach": "一个 8 人专家委员会，但每道题只叫其中 2 位专家来算，其余 6 位喝茶休息——模型名义上有 8 份脑子的知识储量（约 47B 参数全得装进显存），但每处理一个词只动用 2 份的计算力（约 13B 参数的算力开销）。注意：省的是算力不是显存，8 位专家得同时在场待命！",
}

NODES = [
    {"id": "tok", "label": "Token 嵌入输入", "en": "Token Embedding", "shape": "[N_tokens, 4096] · d=4096",
     "x": 20, "y": 155, "w": 140, "h": 95, "color": "#334155", "kind": "io"},
    {"id": "attn", "label": "共享 GQA 自注意力", "en": "Shared GQA + RoPE + SWA", "shape": "8 KV 头 / 32 Q 头 · 滑窗 W=4096",
     "x": 200, "y": 145, "w": 185, "h": 115, "color": "#1d4ed8", "kind": "stage", "badge": "所有专家共享"},
    {"id": "router", "label": "Top-2 门控路由器", "en": "Gating Router W_g ∈ ℝ^{d×8}", "shape": "8 个得分 → Softmax → 取 Top-2 重归一",
     "x": 435, "y": 145, "w": 185, "h": 115, "color": "#d97706", "kind": "stage", "badge": "逐 token 独立选路"},
    {"id": "e_sel", "label": "选中的 2 位专家", "en": "Selected Experts (e.g. E1, E4)", "shape": "2 个独立 SwiGLU FFN 被激活",
     "x": 680, "y": 25, "w": 200, "h": 100, "color": "#16a34a", "kind": "stage", "badge": "本次真算 ×2"},
    {"id": "e_skip", "label": "未选中的 6 位专家", "en": "Skipped Experts (remaining 6)", "shape": "路由概率置 0 · 本次前向完全跳过计算",
     "x": 680, "y": 155, "w": 200, "h": 100, "color": "#94a3b8", "kind": "mid", "badge": "零 FLOPs"},
    {"id": "e_pool", "label": "8 位专家池总参数", "en": "8× SwiGLU FFN (共享主干)", "shape": "每层 8 个专家 · MoE 层替代部分稠密层",
     "x": 680, "y": 285, "w": 200, "h": 95, "color": "#64748b", "kind": "stage"},
    {"id": "combine", "label": "门控加权求和", "en": "Weighted Sum Σ g_i·E_i(x)", "shape": "y = g_{i1}·E_{i1}(x) + g_{i2}·E_{i2}(x)",
     "x": 945, "y": 105, "w": 200, "h": 115, "color": "#c2410c", "kind": "dec"},
    {"id": "stack", "label": "残差 + 堆叠与输出", "en": "Residual + 32 Layers → LM Head", "shape": "MoE 层穿插在稠密层中（如每 2 层 1 次 MoE）",
     "x": 1205, "y": 105, "w": 185, "h": 115, "color": "#4338ca", "kind": "stage"},
]

EDGES = [
    {"src": "tok", "dst": "attn", "label": "隐状态 x", "anchor": ["r", "l"]},
    {"src": "attn", "dst": "router", "label": "注意力后残差特征", "anchor": ["r", "l"]},
    {"src": "router", "dst": "e_sel", "label": "Top-2 专家索引与权重", "anchor": ["r", "l"]},
    {"src": "router", "dst": "e_skip", "label": "未选中权重为 0（不执行）", "anchor": ["r", "l"]},
    {"src": "router", "dst": "e_pool", "label": "路由仅分发 Top-2 其余在池中待命", "anchor": ["r", "l"]},
    {"src": "e_sel", "dst": "combine", "label": "两路专家输出 g_1·y_1, g_2·y_2", "anchor": ["r", "l"]},
    {"src": "combine", "dst": "stack", "label": "MoE 输出加回残差流", "anchor": ["r", "l"]},
]

MODULES = {
    "tok": {
        "title": "Token 嵌入输入", "en": "Token Embedding Input",
        "shape": "序列长度 T 展开为 token 列表 [N, d_model=4096] 供专家层逐 token 路由",
        "pro": {
            "one": "MoE 层接收的是单个 token 的隐藏向量序列，路由决策以 token 为粒度独立进行，而非整句统一走同一个专家。",
            "mech": "理解 MoE 的关键前提：一句话里第 1 个 token 可能被派给专家 1 和专家 6，第 2 个 token 可能被派给专家 3 和专家 8。每个 token 在经过共享自注意力后携带了上下文信息，然后各自独立地去路由器算一次 8 维分类得分。Mixtral 8x7B 隐藏维度 d_model=4096、32 层 Transformer Block，词表与 Llama 类似（32k SentencePiece）。",
            "facts": ["以单个 token 为路由单位", "d_model = 4096", "上下文信息已在注意力阶段混入", "同一句话不同位置可去不同专家"],
            "quote": "不是整句话交给一位专家，而是每个字各自选两位师傅。",
        },
        "teach": {
            "one": "每个词片（token）独立排队挂号，各自决定该看哪两位专家医生。",
            "mech": "别以为我喜欢苹果这整句话会一起被送到同一个专家那儿——实际上苹果这个词片去找 1 号和 5 号专家，而喜欢这个词片可能去找 2 号和 7 号专家。每个词自己算自己的挂号单，互不捆绑。",
            "facts": ["每个词片自己挂号", "互不捆绑看专家", "专家之间按词分流"],
            "quote": "一句话里各有各的去处。",
        },
        "graph": None,
    },
    "attn": {
        "title": "共享 GQA 自注意力与滑窗注意力", "en": "Shared GQA Attention with Sliding Window Attention",
        "shape": "32 个 Q 头 / 8 个 KV 头（GQA），RoPE 编码，SWA 窗口 W=4096，32k 上下文",
        "pro": {
            "one": "所有 token 在进入专家层前共享同一个稠密注意力模块（专家只替换 FFN，不复制 Attention），注意力采用 GQA 与 RoPE。",
            "mech": "Mixtral 与 Switch Transformer 等稀疏 MoE 设计一致：MoE 只稀疏化参数最大、计算占比高的前馈网络 FFN，而注意力模块在所有 token 间保持共享（稠密计算）。注意力层使用 GQA（分组查询注意力，8 个 KV 头给 32 个 Q 头共享）降低 KV Cache 占用。Mixtral 采用滑窗注意力 SWA（每个 token 只 attend 最近 W=4096 个 token，Attention Mask 仅保留带状窗口而非全因果方阵），其理论上跨层信息传递可达 r·L（感受野随层数线性累积），配合 Rolling Buffer KV Cache（循环缓存队列只保留最近 4096 个 key/value 槽位）使 32k 长上下文显存占用可控。",
            "facts": ["专家只替换 FFN 不替换 Attention", "GQA：32 Q 头共享 8 KV 头", "滑窗注意力窗口 W=4096", "Rolling Buffer Cache 省 KV 显存"],
            "quote": "每个 token 只在最近 4096 个词里左顾右盼，但叠 32 层后信息照样能传很远。",
        },
        "teach": {
            "one": "进专家门诊之前，先过一个大家公用的上下文交流会（注意力），只有后面的专属工作室（FFN）分专家。",
            "mech": "注意力层是所有词共用的，不按专家拆开，这样不同专家分工处理的词已经提前交流过上下文了。而且为了支持 32k 这么长的上下文，它只准每个词看离自己最近 4096 个词（滑窗注意力），再远的靠一层层接力传话，缓存草稿也只留最近 4096 页滚动擦写。",
            "facts": ["注意力大家共用不复制", "只回看最近 4096 个词", "草稿本滚动循环用"],
            "quote": "先看近处聊透，再靠接力传远话。",
        },
        "graph": {
            "nodes": [
                {"id": "x", "label": "输入隐状态", "en": "[N, 4096]", "x": 20, "y": 110, "w": 130, "h": 68, "color": "#334155"},
                {"id": "qkv", "label": "GQA Q/K/V 投影 + RoPE", "en": "Q 32 头 · K/V 8 头", "x": 195, "y": 110, "w": 195, "h": 68, "color": "#1d4ed8"},
                {"id": "swa", "label": "Sliding Window Mask", "en": "仅最近 W=4096 可见", "x": 435, "y": 110, "w": 175, "h": 68, "color": "#7c3aed"},
                {"id": "kvbuf", "label": "Rolling KV Cache", "en": "定长 4096 循环缓冲区", "x": 435, "y": 230, "w": 175, "h": 68, "color": "#64748b"},
                {"id": "out", "label": "共享输出 W_o", "en": "加回残差流", "x": 665, "y": 110, "w": 145, "h": 68, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "x", "dst": "qkv", "anchor": ["r", "l"]},
                {"src": "qkv", "dst": "swa", "anchor": ["r", "l"]},
                {"src": "swa", "dst": "kvbuf", "anchor": ["b", "t"]},
                {"src": "swa", "dst": "out", "anchor": ["r", "l"]},
            ],
        },
    },
    "router": {
        "title": "Top-2 稀疏门控路由器", "en": "Noisy / Learned Top-K Gating Router (K=2)",
        "shape": "logits = W_g · h（8 维）→ Softmax → 选 Top-2 重新归一化 g_1, g_2（g_1 + g_2 = 1）",
        "pro": {
            "one": "一个小型线性分类层 W_g ∈ ℝ^{d×8} 计算当前 token 对 8 个专家的亲和度 logits，取分数最高的 2 个专家，仅在这 2 个专家之间做 Softmax 归一化得到组合权重。",
            "mech": "标准 MoE 层公式：y = Σ_{i∈TopK(H(x), K)} G(x)_i · E_i(x)。Mixtral 取 K=2：先算 h 的 8 个原始 logit，选出最大的两个下标，只对这两个 logit 做 Softmax 使两个门控权重和为 1（未选中的 6 个门控权重恒为 0）。这样反向传播只流经被选中的 2 个专家矩阵与路由器对应两行权重，完全可微且前向 FLOPs 固定（与总专家数无关，只与 K 有关）。负载均衡问题：若所有 token 都挤到少数热门专家，其余专家训不到、显存带宽却照样占，需要负载均衡损失（如 Switch 式 P_j·f_j 辅助损失）鼓励专家利用率均匀。",
            "facts": ["线性层 W_g 输出 8 个 logit", "Top-2 内部 Softmax 重归一化", "权重和 g_1+g_2=1，其余为 0", "路由器本身参数量极小"],
            "quote": "调度员本身只有一张小小的打分表，却决定了几百亿参数谁上谁歇。",
        },
        "teach": {
            "one": "一个特别小的分诊台：给 8 位专家各打一个匹配分，只挑分最高的前两位，再把他俩的权重归一化成加起来等于 1。",
            "mech": "比如选出来 1 号专家得分权重 0.65、4 号专家 0.35，剩下的 2、3、5、6、7、8 号专家权重全是 0。最后病人结果 = 0.65 × 1号专家的看法 + 0.35 × 4号专家的看法。那 6 位没选中的专家根本不用打开电脑，直接跳过了。",
            "facts": ["8 选 2 打分", "挑出的两个权重加起来是 1", "没选中的 6 个权重为 0 直接跳过"],
            "quote": "八位候选只请两位上场，没请的不开机、不算账。",
        },
        "graph": {
            "nodes": [
                {"id": "h", "label": "Token 向量 h", "en": "4096 维", "x": 20, "y": 115, "w": 130, "h": 68, "color": "#334155"},
                {"id": "wg", "label": "线性打分 h·W_g", "en": "8 维 logits", "x": 195, "y": 115, "w": 165, "h": 68, "color": "#d97706"},
                {"id": "topk", "label": "Top-2 筛选下标", "en": "例如选中 (E1, E4)", "x": 405, "y": 30, "w": 170, "h": 68, "color": "#c2410c"},
                {"id": "rest", "label": "其余 6 个置零", "en": "G_i = 0（屏蔽计算）", "x": 405, "y": 200, "w": 170, "h": 68, "color": "#94a3b8"},
                {"id": "sm", "label": "Top-2 内 Softmax", "en": "归一化为 g₁, g₂", "x": 625, "y": 30, "w": 170, "h": 68, "color": "#7c3aed"},
                {"id": "out", "label": "分发至 E1 与 E4", "en": "仅 2 路前向计算", "x": 845, "y": 115, "w": 165, "h": 68, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "h", "dst": "wg", "anchor": ["r", "l"]},
                {"src": "wg", "dst": "topk", "anchor": ["r", "l"]},
                {"src": "wg", "dst": "rest", "anchor": ["r", "l"]},
                {"src": "topk", "dst": "sm", "anchor": ["r", "l"]},
                {"src": "sm", "dst": "out", "label": "g₁, g₂", "anchor": ["r", "l"]},
            ],
        },
    },
    "e_sel": {
        "title": "被选中的专家（Top-2）", "en": "Selected Expert FFNs (2 of 8 Activated per Token)",
        "shape": "每个专家 E_i 是一个独立参数的 SwiGLU FFN（与稠密 FFN 结构相同）",
        "pro": {
            "one": "每个专家拥有独立的 W₁、W₃（升维门控）与 W₂（降维）权重矩阵，互不共享；一个 token 只通过被选中那 2 个专家。",
            "mech": "一个专家 FFN 结构与 Llama 的 SwiGLU FFN 完全一致：E_i(x) = (Swish(xW^{(i)}₁) ⊙ xW^{(i)}₃) W^{(i)}₂，中间维度 14336（8x7B 中间维），输出维度 4096。在一个 token 通过时只读取内存中这两位专家的权重做矩阵乘（Memory Bandwidth bound 推理时每个 token 仅从 HBM 显存搬运 K=2 个专家的参数权重），因此单 token 计算量与读取参数量只相当于约 2 位专家 + 共享部分，而非全部 8 位。",
            "facts": ["每专家一套独立 SwiGLU 权重", "专家间参数完全不共享", "每 token 仅做 2 个专家矩阵乘", "中间维度 14336"],
            "quote": "8 套厨房灶具都摆在那儿，但炒这一盘菜只点其中两个灶开火。",
        },
        "teach": {
            "one": "8 间装修一样的专家工作室，刚才被点名的 2 间开始干活，各自出一套加工结果。",
            "mech": "每间工作室都是一套独立的 SwiGLU 前馈网络（里面权重各学各的，不一样）。点名的这两间分别把输入向量加工一遍，得到两个输出向量，等着后面按挂号权重混起来。",
            "facts": ["8 间独立工作室", "被点的 2 间开工", "各出一个加工结果"],
            "quote": "灶很多，但每盘菜只烧两灶的火。",
        },
        "graph": None,
    },
    "e_skip": {
        "title": "未选中的专家（本 token 跳过）", "en": "Unselected Experts (Zero Compute for This Token)",
        "shape": "G_i(x) = 0 → 该 token 不进入这 6 个专家的前向图",
        "pro": {
            "one": "对当前 token 而言其余 6 个专家的门控权重为 0，实现上直接不调度计算（Conditionial Computation / 条件计算），不执行矩阵乘也不消耗该专家的推理 FLOPs。",
            "mech": "这正是『稀疏』（Sparse）二字的含义：模型总参数量很大（dense 参数 + 全部专家参数），但每次前向激活的计算子图很小。工程实现上使用分组分发（Permutation / Dispatch）：把 batch 内所有 token 按被分配到的专家编号排序分组（Grouped GEMM / Expert Parallelism），同一专家的 token 拼成一个矩阵块一次性高效跑专家 FFN，算完再逆向 Scatter 回原 token 位置。没有被分到 token 的专家在这一批里整块跳过。",
            "facts": ["权重为 0 且跳过计算", "Conditional Computation 条件计算", "按专家分组 Permute 后 Grouped GEMM", "激活稀疏而非参数稀疏"],
            "quote": "稀疏的精髓不是『乘个零』，而是『干脆不算这一笔』。",
        },
        "teach": {
            "one": "剩下那 6 间工作室这一单根本不用接——不是算完了乘个 0，而是直接关门歇业省下电费。",
            "mech": "如果写代码先让 8 个专家全算一遍再把没选中的乘 0，那叫假稀疏，显卡照样跑得满头大汗！真 MoE 是把大家手里那些选中了 1 号的词全归堆给 1 号，选中了 4 号的归堆给 4 号，各专家只批量处理分给自己的那一小撮词。",
            "facts": ["直接跳过不计算", "按选中的专家分堆干活", "真稀疏省算力"],
            "quote": "乘零和不算，省下来的电费可是天壤之别。",
        },
        "graph": None,
    },
    "e_pool": {
        "title": "专家池总容量与 MoE 层排布", "en": "Expert Capacity, Total Parameters vs Active Parameters",
        "shape": "8x7B：总参数 46.7B，单 token 激活参数 12.9B；MoE 层与稠密层按比例交错",
        "pro": {
            "one": "8x7B 并非字面 8×7=56B 精确相加，因共享注意力与嵌入层，实际总参数为 46.7B；每层 8 专家独立，MoE 层在 32 层网络中按固定间隔替换 FFN（Mixtral 8x7B 每层均为 MoE 层，注意论文设定）。",
            "mech": "严谨区分 Mixtral 结构细节：Mixtral 8x7B 的 32 层每一层 FFN 都是 MoE 层（共 32 个 MoE 层 × 8 专家 = 256 个专家 FFN 矩阵组），Attention 和 LayerNorm 全部共享，因此总参数约 46.7B 而非 8×7B=56B（56B 只是模型命名代号，来自原 7B Llama 尺寸外推命名习惯）。在推理内存上，46.7B 参数以 bfloat16（每参数 2 字节）存储需约 93.4GB 显存，必须用多卡张量/专家并行或 4bit 量化才能装进消费级显卡。专家分工分析：论文通过路由可视化发现专家并未按人类直觉的语言或学科领域（如法语专家、数学专家）形成明显专精，而更偏向句法/标点/位置等浅层模式。",
            "facts": ["实际总参数 46.7B ≠ 56B", "激活参数约 12.9B", "32 层每层 FFN 均为 8 专家 MoE", "BF16 权重需约 93GB 显存才能全装下"],
            "quote": "算力开销是 13B，显存房租却是 47B——这就是 MoE 最现实的一笔账。",
        },
        "teach": {
            "one": "别被名字8x7B骗了：它不是 56B，实际总共约 467 亿参数，每个词只用其中约 129 亿参数的计算量。",
            "mech": "因为大家共用了同一个注意力大脑和词表，只有后面的工作室各配 8 套。重点记一句口诀：省算力不省显存——虽然每次只用两位专家的脑子，但 8 位专家都得同时在显卡里坐着待命，所以 47B 的模型想用普通显卡跑，得压缩精度（量化）或多张显卡一起扛。",
            "facts": ["总参数约 46.7B", "单次只用约 12.9B 算力", "所有专家都得装进显卡显存"],
            "quote": "开工只请两位，但八位的工位租金一个子儿都不能少。",
        },
        "graph": None,
    },
    "combine": {
        "title": "专家输出加权组合", "en": "Gated Combination of Selected Expert Outputs",
        "shape": "y = g_1 · E_{i1}(x) + g_2 · E_{i2}(x)，其中 g_1 + g_2 = 1",
        "pro": {
            "one": "将 Top-2 专家各自的输出向量按路由器给出的归一化权重做线性凸组合，输出一个与输入维度相同的向量 y。",
            "mech": "组合发生在专家输出之后而非输入之前：先把 token 送进两位专家各自独立变换（两个非线性 FFN 各自映射），再将结果加权平均。这种凸组合（convex combination，权重非负且和为 1）保证了输出向量尺度不会因专家数增加而膨胀，数值分布与原稠密 FFN 输出尺度大体兼容。加回残差主干（x_out = x + y）后流向下一层。",
            "facts": ["先分别变换再加权混合", "g₁+g₂=1 凸组合尺度稳定", "输出维度 = 输入维度 4096", "加回主干残差流"],
            "quote": "两位专家各开一张药方，调度员按比例兑成一剂喝下去。",
        },
        "teach": {
            "one": "把刚才两位被选中的专家给出的答案按权重掺在一起（比如 0.65 份 1 号的 + 0.35 份 4 号的）。",
            "mech": "权重和正好是 1，所以掺出来的结果分量不大不小，尺寸跟输入一模一样，再直接加回到主干高速路上，送去下一层楼继续处理。",
            "facts": ["按比例兑两份答案", "尺寸不变", "加回主干去下一层"],
            "quote": "两位意见按权重折中，合成一份新方案。",
        },
        "graph": None,
    },
    "stack": {
        "title": "多层 MoE 堆叠与性能定位", "en": "32-Layer MoE Stack & Performance Benchmark",
        "shape": "32 层 ×（共享 Attention + 8 专家 MoE FFN），输出到 32k 词表 LM Head",
        "pro": {
            "one": "32 层 MoE Block 堆叠后经 RMSNorm 与输出头预测下一 token；Mixtral 8x7B 在多项基准上超越 Llama 2 70B 与 GPT-3.5 早期版本，而推理速度更快。",
            "mech": "性能亮点：尽管单 token 激活参数只有约 13B，Mixtral 8x7B Instruct 在 MT-Bench 上取得 8.3 分（当时开源模型最高），MMLU 约 70.6%、GSM8K（8-shot）约 74.4%、HumanEval pass@1 约 40.2%（Instruct 版本），整体匹配或超越 Llama 2 70B 与 Claude Instant 等闭源模型，数学与代码能力尤其突出。挑战：微调难度较高（MoE 微调对超参与负载均衡敏感）、显存门槛高、多卡专家并行存在跨卡通信开销（All-to-All Dispatch/Combine）。后续衍生 Mixtral 8x22B（总参数 141B、激活 39B）。",
            "facts": ["32 层 MoE 堆叠", "MMLU ~70.6% 超 Llama2-70B", "MT-Bench 8.3（当时开源第一）", "All-to-All 跨卡通信是推理瓶颈之一"],
            "quote": "用中等模型的推理速度，跑出大模型的智力分数。",
        },
        "teach": {
            "one": "这样的8 选 2积木叠 32 层，最后用一个小一点的身子跑出大块头的智商。",
            "mech": "实测成绩非常亮眼：MMLU 考 70 多分，超过了 700 亿参数的 Llama-2 大杯，推理起来却快得多。不过代价也很实在：它不好微调（8 个专家得协调均衡），而且家里显卡内存不够大照样放不下它全部参数。",
            "facts": ["32 层叠起来", "激活小但成绩比 70B 还大", "微调难、显存门槛高"],
            "quote": "花小杯的钱，喝大杯的味道——前提是你家放得下整台咖啡机。",
        },
        "graph": None,
    },
}

FLOW = [
    {"node": "tok", "tag": "Step 1 · 输入", "op": "Token 嵌入成向量序列", "dims": "N 个 token × 4096 维",
     "pro": "将输入序列嵌入为 N 个独立隐藏向量，逐 token 进入 Transformer 层。",
     "teach": "把一句话拆成一个个词片向量，各自排队往前走。"},
    {"node": "attn", "tag": "Step 2 · 共享注意力", "op": "GQA + RoPE + SWA 上下文交换", "dims": "滑窗 4096 · KV Cache 滚动",
     "pro": "所有 token 共享注意力模块进行上下文信息交换（不区分专家）。",
     "teach": "先过大家公用的交流会，让词与词之间通个气。"},
    {"node": "router", "tag": "Step 3 · 门控路由", "op": "计算 8 维亲和度并选 Top-2", "dims": "8 logits → 2 个非零权重 (和为 1)",
     "pro": "路由器线性层计算 8 个得分，仅保留分数最高的 2 个索引与 Softmax 权重。",
     "teach": "分诊台给 8 位专家打分，挑出前两名并算好他俩的分成比例。"},
    {"node": "e_sel", "tag": "Step 4a · 激活专家", "op": "只运行 Top-2 专家 FFN", "dims": "2 个 SwiGLU FFN 前向",
     "activeEdges": [["router", "e_sel"]],
     "pro": "将 token 分发至被选中的两位专家，计算各自独立的 SwiGLU FFN 输出。",
     "teach": "被点名的两间工作室分别加工这个词片。"},
    {"node": "e_skip", "tag": "Step 4b · 稀疏跳过", "op": "其余 6 位专家不参与计算", "dims": "G_i = 0 · 0 FLOPs",
     "activeEdges": [["router", "e_skip"]],
     "pro": "未选中专家门控权重为 0，在前向计算图中直接跳过，节省 3/4 专家计算量。",
     "teach": "剩下六位这单不接、不开机，直接省下 3/4 的工作室开销！"},
    {"node": "combine", "tag": "Step 5 · 加权合成", "op": "两路专家输出按门控权重相加", "dims": "y = g₁y₁ + g₂y₂",
     "activeEdges": [["e_sel", "combine"]],
     "pro": "按 g₁、g₂ 对专家输出做凸组合，并加回残差主干。",
     "teach": "把两间工作室出的结果按比例兑在一起，加回主干。"},
    {"node": "stack", "tag": "Step 6 · 多层输出", "op": "逐层重复至第 32 层并解码", "dims": "32 层 × 8 专家池 → 词表概率",
     "pro": "不同层、不同 token 会动态选择不同专家组合；最终经末端 RMSNorm 与 LM Head 预测下一 token。",
     "teach": "每一层楼每位专家组合都可能重新洗牌，叠满 32 层后输出下一个词。"},
]

PAPER = {
    "title": "Mixtral of Experts 论文精读：稀疏激活的高效扩展路线",
    "sections": [
        {"title": "1. MoE 的历史与 Mixtral 定位",
         "pro": "稀疏混合专家（MoE）思想可追溯至 Jacobs et al. (1991) Adaptive Mixtures of Local Experts，现代深度 MoE 由 Shazeer et al. (2017) Outrageously Large Neural Networks（137B 参数，LSTM 上引入 MoE）复兴，后续 Switch Transformer（Fedus et al. 2022，Top-1 路由简化）、GLaM、ST-MoE 与开源界 Mixtral（Mistral AI，2024 年 1 月，Apache 2.0 协议开放权重）将其推向主流。Mixtral 8x7B 直接在 Mistral 7B 架构上将 FFN 层替换为 8 专家 MoE，以约 13B 激活参数的规模成为当时最强开放权重模型之一。",
         "teach": "混合专家这想法 1991 年就有了：遇到不同问题找不同专家。2017 年 Google 把它搬进深度网络，2022 年 Switch Transformer 把它简化成每次只找 1 个专家。Mistral AI 在 2024 年用 Top-2（每次找 2 个专家）做成 Mixtral 开源出来，一下子成了开源 MoE 的明星。"},
        {"title": "2. 稀疏 MoE 层数学形式与参数核算",
         "pro": "设输入 token 隐藏态为 x ∈ ℝ^d，路由网络 G(x) = Softmax(TopK(W_g x))，其中 TopK 将非前 K 的 logit 置为 -∞（K=2 时仅前两位参与 Softmax）。专家输出 E_i(x) 为独立 FFN：y = Σ_{i=1}^{8} G(x)_i E_i(x)（非零项仅 2 个）。参数量精确核算：共享部分（词嵌入 32k×4096≈131M、注意力 W_q/W_k/W_v/W_o 每层、RMSNorm、lm_head）加上 32 层 × 8 个 SwiGLU FFN（每个专家 3 个 4096×14336 矩阵 ≈ 176M 参数），合计 256 个专家 × 176M ≈ 45.1B 专家参数 + 约 1.6B 共享参数 ≈ 46.7B；激活参数则为全部共享参数 + 每层仅 2 个专家（约 1/4 的专家 FFN 参数）≈ 12.9B。",
         "teach": "来算笔明白账：每个专家里面就是一个大前馈网络（3 块矩阵，约 1.76 亿参数），8 个专家一层就是 14 亿参数，32 层乘起来约 450 亿，再加上大家共用的注意力约 16 亿，总共 467 亿。可每来一个字，每层只用其中 2 个专家，所以真正干活的参数只有约 129 亿。"},
        {"title": "3. 高效注意力：GQA、滑窗 SWA 与 Rolling Buffer Cache",
         "pro": "Mixtral 支持 32,768 tokens 上下文窗口。若用标准全因果注意力，位置 t 需 attend 所有前序 t 个位置，计算 O(T²) 且 KV Cache 线性膨胀。Mixtral 采用滑窗注意力（SWA，窗口 W=4096）：位置 t 只 attend [t−W+1, t] 内的 token。由于信息经过多层 Transformer 逐层向外扩散，第 L 层一个位置的感受野理论上可达 W×L（感受野约为 4096×32 ≈ 131,072，覆盖 32k 绰绰有余）。推理时用 Rolling Buffer KV Cache：只分配固定 W=4096 个槽位的缓存数组，新 token 写入索引 t mod W 覆盖最老的 K/V，注意力掩码保证当前 token 只查询窗口内合法的 K/V，使 KV Cache 显存从与序列长度成正比降为与窗口 W 成正比常数。",
         "teach": "32k 上下文那么长，要是把前面 3 万个词的草稿全留在桌上，桌子早堆满了。Mixtral 用滑窗 + 滚筒两招：第一，每个词只准往回看最近 4096 个词；第二，草稿纸固定只有 4096 格，写满第 4097 格就把第 1 格的老草稿擦掉接着用（循环缓存）。虽然近处才看全，但叠 32 层一层传一层，远处的意思照样能接力传过来。"},
        {"title": "4. 专家专精与负载均衡实验发现",
         "pro": "论文专门用可视化方法分析了8 个专家到底各学会了什么：对训练/测试 token 按领域（Python 代码、英语、法语、德语、意大利语、数学）和句法角色（名词、动词、标点、代词、介词）统计路由分配频率。结果发现专家并没有按人类学科或语言分工——比如法语 token 在各专家上的分布与英语高度相似，并没有法语专家。相反，专家路由与 token 位置、标点符号、代码缩进/关键字等结构性模式有一定相关性（例如部分专家偏好代码缩进 token、逗号等）。训练稳定性依靠足够的数据量与路由初始化，推理时分发到各专家的 token 数天然存在波动（稀疏但不绝对均匀）。",
         "teach": "大家本来以为 8 个专家里会有一个专门懂法语、一个专门懂数学、一个专门写代码——结果作者一统计路由记录，失望了！专家根本没按学科分家，法语词也是平均摊给这 8 个专家。它们反而有点像处理逗号多的处理代码缩进的处理句子开头的这种按文字表面结构分工的专家！"},
        {"title": "5. 基准性能与推理吞吐实测",
         "pro": "Mixtral 8x7B（Base）在 MMLU（5-shot）达 70.6%，超过 Llama 2 70B（69.8%）与 Llama 1 65B（63.1%）；数学 GSM8K（8-shot）达 74.4%，数学 MATH 明显优于 Llama 2；代码 HumanEval 与 MBPP 也大幅领先 Llama 2。推理吞吐测试（相同硬件、batch 与 token 长度下）表明 Mixtral 8x7B 的每秒处理 token 数显著高于 Llama 2 70B（接近 13B–20B 级别稠密模型的吞吐区间，而总知识容量达 47B）。Apache 2.0 许可同时开放 Base 与 Instruct（后者经 SFT + DPO 对齐），商用友好。",
         "teach": "成绩单：70 亿参数小模型干活的算力消耗（实际 129 亿激活），跑出 700 亿大模型的分数，跑起来每秒蹦字的速度比 70B 稠密模型快好几倍！而且用的是 Apache 2.0 最宽松的商用许可证，公司拿去赚钱都不用给授权费，直接把开源大模型卷上了新台阶。"},
        {"title": "6. MoE 工程落地挑战与后续发展",
         "pro": "工程挑战四大痛点：(1) 显存容量门槛高——46.7B 权重需约 94GB 显存（BF16），消费级单卡需 INT4/INT8 量化到约 24–26GB；(2) 推理显存带宽敏感——小 batch 解码时瓶颈在从显存加载激活专家的权重矩阵，专家分散在多卡时需张量并行（TP）切分专家内部矩阵；(3) 分布式通信——专家并行（EP）需要 All-to-All 跨卡交换 token（Dispatch 送去专家所在卡、Combine 收回来），通信延迟抵消部分算力收益，常用 EP+TP 混合并行与共享专家（如 DeepSeekMoE 引入共享专家加细粒度专家）缓解；(4) 微调困难——全参数微调专家易过拟合小数据集，通常需结合 LoRA 只微调注意力或专家部分低秩矩阵。后续 Mixtral 8x22B、Qwen-MoE、DeepSeek-V2/V3（细粒度专家+共享专家）继续沿稀疏化路线扩展。",
         "teach": "想在家跑 Mixtral？记住三件事：第一，房子（显存）得够大，8 位专家谁都走不了，压缩精度（量化）能省地方；第二，多卡之间传话（All-to-All 把词送去对应专家那张显卡）很花时间；第三，想微调它让它学你的专业活不容易，直接用 LoRA 轻调最稳妥。后来 DeepSeek 这些国产模型把专家切得更碎、再加几位常驻全科专家保底，就是沿着这条路线继续卷的。"},
    ],
}

ARCH = {
    "meta": META,
    "nodes": NODES,
    "edges": EDGES,
    "modules": MODULES,
    "flow": FLOW,
    "paper": PAPER,
}
