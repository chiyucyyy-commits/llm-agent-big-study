# -*- coding: utf-8 -*-
# GPT 工作站 — Radford et al. 2018 "Improving Language Understanding by Generative Pre-Training (OpenAI) 及 GPT-2/GPT-3 演进

META = {
    "name": "GPT",
    "en": "Generative Pre-Training (Autoregressive Transformer Decoder)",
    "paper": "Radford et al. 2018 (OpenAI) · GPT-2 (2019) / GPT-3 (2020) 演进",
    "theme": "自回归解码器 · 单向注意力 · 生成式预训练",
    "summary_pro": "以纯 Transformer 解码器堆叠（GPT-1：12 层、d_model=768、12 头）配合因果掩码（单向注意力）建模 p(x_t | x_{<t})，先大规模无监督自回归预训练，再判别式微调；GPT-2/3 进一步证明规模扩展与上下文学习（In-Context Learning）的能力。",
    "summary_teach": "只许看前面、不停往下接话——GPT 像玩文字接龙一样，根据已经写下的字预测下一个字，再把新字接回句尾继续预测。读过的书足够多，接话本领就强到不用专门教也能举一反三。",
}

NODES = [
    {"id": "input", "label": "上文 Token 序列", "en": "Context Token IDs", "shape": "[B, T]，T ≤ 512 (GPT-1)",
     "x": 20, "y": 90, "w": 150, "h": 100, "color": "#334155", "kind": "io"},
    {"id": "embed", "label": "词嵌入 + 位置", "en": "Token Emb + Pos Emb", "shape": "[B, T, 768]",
     "x": 205, "y": 90, "w": 175, "h": 100, "color": "#0369a1", "kind": "enc", "badge": "可学习位置"},
    {"id": "block", "label": "Masked Decoder ×12", "en": "Causal Self-Attention", "shape": "[B, T, 768]",
     "x": 415, "y": 80, "w": 200, "h": 120, "color": "#1d4ed8", "kind": "stage", "badge": "单向掩码"},
    {"id": "ln_f", "label": "最终 LayerNorm", "en": "Final LayerNorm", "shape": "[B, T, 768]",
     "x": 650, "y": 90, "w": 135, "h": 100, "color": "#64748b", "kind": "stage"},
    {"id": "lm_head", "label": "词表线性投影", "en": "LM Head (Weight Tying)", "shape": "768 → V (40k BPE)",
     "x": 820, "y": 90, "w": 170, "h": 100, "color": "#d97706", "kind": "dec", "badge": "权重共享"},
    {"id": "prob", "label": "下一词概率", "en": "Softmax p(x_t | x_<t)", "shape": "[B, T, V]",
     "x": 1025, "y": 90, "w": 165, "h": 100, "color": "#16a34a", "kind": "io"},
    {"id": "sample", "label": "解码采样 y_t", "en": "Greedy / Beam / Top-k", "shape": "新 token → [B, 1]",
     "x": 1025, "y": 300, "w": 165, "h": 100, "color": "#9f1239", "kind": "dec"},
]

EDGES = [
    {"src": "input", "dst": "embed", "label": "Token IDs", "anchor": ["r", "l"]},
    {"src": "embed", "dst": "block", "label": "X + Pos", "anchor": ["r", "l"]},
    {"src": "block", "dst": "ln_f", "label": "上下文隐状态", "anchor": ["r", "l"]},
    {"src": "ln_f", "dst": "lm_head", "label": "归一化隐状态", "anchor": ["r", "l"]},
    {"src": "lm_head", "dst": "prob", "label": "logits", "anchor": ["r", "l"]},
    {"src": "prob", "dst": "sample", "label": "概率分布", "anchor": ["b", "t"]},
    {"src": "sample", "dst": "input", "label": "自回归回喂：新 token 拼到上文末尾", "anchor": ["l", "b"]},
]

MODULES = {
    "input": {
        "title": "上文 Token 序列", "en": "Autoregressive Context Sequence",
        "shape": "x_{1..t-1}，Tensor [B, T]（GPT-1 最大上下文长度 n_ctx = 512）",
        "pro": {
            "one": "模型能看到的全部历史 token 序列；训练时整条序列并行输入但靠掩码遮挡未来，推理时逐步增长。",
            "mech": "自回归语言模型将联合概率分解为链式法则连乘：P(x_1...x_T) = ∏_t P(x_t | x_{<t})。训练阶段输入完整目标序列 [x_1, ..., x_T] 并整体右移对齐标签 [x_2, ..., x_{T+1}]，单次前向即可并行计算所有位置的预测损失（Teacher Forcing）；推理阶段没有正确答案，必须把上一步采样出的 token 拼到序列末尾，串行生成直到遇到结束符（如 <|endoftext|>）或达到最大长度。",
            "facts": ["链式法则分解联合概率", "训练并行（Teacher Forcing）", "推理串行逐 token 生成", "GPT-1 窗口 512 / GPT-2 1024"],
            "quote": "训练时一口气做完所有填空题，生成时写完一个字才能写下一个。",
        },
        "teach": {
            "one": "就是模型到目前为止已经看到的所有文字（上文），越长记得越多，但也受窗口大小限制。",
            "mech": "训练的时候，一整段话一次性塞进去，靠遮挡布保证第 3 个位置看不到第 4 个字，这样可以同时练习每一个位置往后接龙，训练很快。等真正聊天生成时，没有现成答案，只能模型说一个字、加进上文，再想下一个字。",
            "facts": ["输入就是上文本身", "训练可以一次并行练完", "聊天生成只能一个字一个字蹦"],
            "quote": "接龙接龙，接上上句才能出下句。",
        },
        "graph": None,
    },
    "embed": {
        "title": "词嵌入与位置编码", "en": "Token Embedding + Learned Positional Embedding",
        "shape": "wte[token_id] + wpe[pos] → [B, T, d_model=768]",
        "pro": {
            "one": "Token 嵌入矩阵 wte 与可学习位置嵌入表 wpe 逐位置相加，注入词义与绝对顺序信息。",
            "mech": "GPT-1 使用字节级 BPE（Byte-level Byte Pair Encoding）词表，大小 40,000（40,478 含特殊符号）；位置嵌入 wpe 为可学习参数矩阵（n_ctx=512 行、d_model 列），与固定正弦编码不同，位置向量由训练数据直接学习。GPT-2 将词表扩至 50,257、上下文窗口扩至 1024；后续 LLaMA 等模型改用旋转位置编码 RoPE 与 RMSNorm（见 Llama 工作站）。",
            "facts": ["字节级 BPE 分词", "可学习绝对位置嵌入 wpe", "d_model = 768（GPT-1）", "后续 RoPE 见 Llama 站"],
            "quote": "单向注意力本身隐含顺序依赖，但显式位置编码让模型精确知道每个词的距离。",
        },
        "teach": {
            "one": "把每个词换成数字坐标，再加上一个第几号位置的坐标向量。",
            "mech": "分词器把文字切成词片编号（比如今天是 1024 号）。查表得到它的词向量后，还要加上对应位置（第 1 个、第 2 个…）的专属向量——因为我打你和你打我字一样、顺序不同，意思完全相反。GPT 的位置向量是训练中学出来的，不是写死的公式。",
            "facts": ["BPE 把文字切词片", "位置向量也是学出来的", "区分我打你和你打我"],
            "quote": "字还是那两个字，座位换了意思就反了。",
        },
        "graph": {
            "nodes": [
                {"id": "ids", "label": "Token IDs", "en": "BPE 索引", "x": 20, "y": 100, "w": 130, "h": 72, "color": "#334155"},
                {"id": "pos", "label": "位置索引 0..T-1", "en": "Position Index", "x": 20, "y": 230, "w": 130, "h": 72, "color": "#475569"},
                {"id": "wte", "label": "wte 词嵌入表", "en": "[V, 768]", "x": 200, "y": 100, "w": 160, "h": 72, "color": "#0369a1"},
                {"id": "wpe", "label": "wpe 位置嵌入表", "en": "[512, 768]", "x": 200, "y": 230, "w": 160, "h": 72, "color": "#0284c7"},
                {"id": "add", "label": "逐元素相加 (+)", "en": "x_t = wte + wpe", "x": 420, "y": 165, "w": 170, "h": 72, "color": "#7c3aed"},
                {"id": "out", "label": "送入第 1 层 Block", "en": "[B, T, 768]", "x": 640, "y": 165, "w": 160, "h": 72, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "ids", "dst": "wte", "anchor": ["r", "l"]},
                {"src": "pos", "dst": "wpe", "anchor": ["r", "l"]},
                {"src": "wte", "dst": "add", "anchor": ["r", "l"]},
                {"src": "wpe", "dst": "add", "anchor": ["r", "l"]},
                {"src": "add", "dst": "out", "anchor": ["r", "l"]},
            ],
        },
    },
    "block": {
        "title": "掩码自注意力解码器块", "en": "Masked Self-Attention Transformer Decoder Block ×12",
        "shape": "Pre/Post-LN 解码器层 ×12：Masked MHA (12 heads) + FFN (4d=3072)",
        "pro": {
            "one": "GPT-1 堆叠 12 层带因果掩码（Causal Mask）的 Transformer Decoder Block，移除原 Transformer 的 Encoder-Decoder 交叉注意力子层。",
            "mech": "每个 Block 仅含两个子层：(1) Masked Multi-Head Self-Attention：在注意力得分矩阵 A = QK^T/√d 上加上上三角掩码 M（t > s 的位置为 -∞，Softmax 后概率为 0），保证位置 i 只能 attend 位置 ≤ i 的 token，杜绝未来信息泄露；(2) 逐位置前馈网络 FFN（Dense 768→3072 → GELU → Dense 3072→768）。GPT-1 子层采用 Post-LN（x + Dropout(SubLayer(x)) 后 LayerNorm），而 GPT-2 起改为更稳训练的 Pre-LN 并在末尾加 final LayerNorm。推理优化核心是 KV Cache：缓存历史 token 的 Key/Value，每步只对最新一个 token 算注意力。",
            "facts": ["因果掩码上三角置 -∞", "无交叉注意力子层", "12 层 / 12 头 / FFN 4d", "推理用 KV Cache 加速"],
            "quote": "在得分矩阵的上三角写满负无穷，模型就永远偷看不到未来。",
        },
        "teach": {
            "one": "12 层加工车间，每层的铁律是：第 i 个词只许回头看它自己和前面的词，不许偷看后面的答案。",
            "mech": "每层先用带眼罩的注意力让当前词汇总前面所有词的要点（上三角掩码把未来位置的概率直接归零），再用小前馈网络消化信息。生成新词时也不用每次从头重算整段话，前面算好的 Key 和 Value 会存进一个叫 KV Cache 的草稿本里反复用。",
            "facts": ["只能看左边和自己", "上三角概率归零", "KV Cache 省下重复计算"],
            "quote": "眼罩一戴，未来不可见；草稿一存，旧账不用重算。",
        },
        "graph": {
            "nodes": [
                {"id": "x", "label": "输入隐状态 x", "en": "[B, T, 768]", "x": 20, "y": 130, "w": 130, "h": 72, "color": "#334155"},
                {"id": "ln1", "label": "LayerNorm (Pre-LN)", "en": "GPT-2 风格", "x": 195, "y": 40, "w": 165, "h": 68, "color": "#64748b"},
                {"id": "qkv", "label": "QKV 投影 + 因果掩码", "en": "Masked Multi-Head Attn", "x": 405, "y": 40, "w": 195, "h": 68, "color": "#1d4ed8"},
                {"id": "ln2", "label": "LayerNorm", "en": "子层前归一化", "x": 195, "y": 230, "w": 165, "h": 68, "color": "#64748b"},
                {"id": "ffn", "label": "FFN: 768→3072→768", "en": "GELU 激活", "x": 405, "y": 230, "w": 195, "h": 68, "color": "#0369a1"},
                {"id": "out", "label": "残差输出", "en": "→ 下一层 Block", "x": 655, "y": 135, "w": 155, "h": 72, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "x", "dst": "ln1", "anchor": ["r", "l"]},
                {"src": "ln1", "dst": "qkv", "anchor": ["r", "l"]},
                {"src": "x", "dst": "ln2", "label": "残差直通", "anchor": ["r", "l"]},
                {"src": "ln2", "dst": "ffn", "anchor": ["r", "l"]},
                {"src": "ffn", "dst": "out", "label": "残差相加后", "anchor": ["r", "l"]},
            ],
        },
    },
    "ln_f": {
        "title": "最终层归一化", "en": "Final Layer Normalization",
        "shape": "y = γ ⊙ (x - μ) / √(σ² + ε) + β",
        "pro": {
            "one": "在 Transformer Block 堆叠出口施加最后一层 LayerNorm（GPT-2 Pre-LN 架构的标配），稳定送入 LM Head 的特征尺度。",
            "mech": "LayerNorm 对单个 token 的 d_model=768 维特征向量求均值 μ 和方差 σ² 进行标准化，再由可学习的缩放 γ 和偏移 β 恢复表达能力。若缺少末端 LayerNorm，Pre-LN 残差流随层数累加会导致隐状态方差随深度增长、logits 尺度过大。GPT-1 原版在 block 内部使用 Post-LN，后续 GPT-2/3 及主流 LLM 均采用 Pre-LN + 末端 LN（或 RMSNorm）组合。",
            "facts": ["对特征维求均值方差", "稳定残差流数值尺度", "Pre-LN 架构必需出口 LN"],
            "quote": "残差流一路做加法，临出口先校准刻度再打分。",
        },
        "teach": {
            "one": "数据流过 12 层累加后，在出门打分前先把数值范围调齐。",
            "mech": "就像称重前先调一下秤的零点，把向量里忽大忽小的数字统一归拢到合适的范围，后面的打分器（词表投影）才不容易打出离谱的分数。",
            "facts": ["归一化向量数值", "防止尺度漂移", "让最后打分更稳"],
            "quote": "上场答题前，先把尺子校准。",
        },
        "graph": None,
    },
    "lm_head": {
        "title": "词表线性投影与权重绑定", "en": "Language Model Head & Weight Tying",
        "shape": "W_e ∈ ℝ^{V×d}，logits = h @ W_e^T（共享输入嵌入矩阵）",
        "pro": {
            "one": "将最终隐状态 h ∈ ℝ^d 乘以词嵌入矩阵的转置 W_e^T，映射为 V 维 logits；输入嵌入与输出投影共享同一矩阵（Weight Tying）。",
            "mech": "输出层不再单独学一套 V×d 矩阵，而是复用输入端词嵌入矩阵 wte。这样每个词的被理解的含义向量和被生成的预测向量在同一个几何空间中对齐：含义相近的词在高维空间彼此接近，与当前语境隐状态点积更大，更容易被预测出来。GPT-1 输出头维度 V=40,000，GPT-2/3 为 V=50,257。",
            "facts": ["复用输入嵌入 wte^T", "减少数千万输出参数", "词义空间与打分空间统一", "输出维度 = 词表大小 V"],
            "quote": "认识一个词和会用这个词，共用同一本词典。",
        },
        "teach": {
            "one": "把脑子里想的向量跟词表里每个词的向量比对一下，看跟哪个词最对味。",
            "mech": "模型最后想的是一串数字坐标，它拿这串坐标去跟词表里 4 万个词的坐标挨个算内积：方向越像的分数越高。而且这本词表就是刚进门查词义用的同一本，不用另外再买一本新词典，省参数又好学。",
            "facts": ["拿坐标和词表比对", "越像分数越高", "进门和出门共用词典"],
            "quote": "进门用它认词，出门用它找词。",
        },
        "graph": None,
    },
    "prob": {
        "title": "Softmax 下一词条件概率", "en": "Next-Token Conditional Distribution",
        "shape": "p_i = exp(z_i - max z) / Σ_j exp(z_j - max z)",
        "pro": {
            "one": "对 V 维 logits 做数值稳定 Softmax，得到词表上的条件概率分布 p(x_t | x_{<t})，训练时以真实下一词计算交叉熵损失。",
            "mech": "预训练目标为最小化负对数似然 L = -Σ_t log P_θ(x_t | x_{<t})。每个训练位置都贡献一个交叉熵损失，整条序列的 loss 取平均；困惑度 PPL = exp(平均 NLL)，直观表示模型对下一个词平均有多纠结。温度系数 τ（p ∝ exp(z/τ)）可缩放分布锐度：τ<1 更尖锐保守，τ>1 更平坦随机。",
            "facts": ["交叉熵 = 负对数似然", "PPL = exp(NLL)", "温度 τ 控制随机性", "每个位置都是训练样本"],
            "quote": "所有宏大叙事的能力，都压缩在这一个简单的交叉熵里。",
        },
        "teach": {
            "one": "给 4 万个候选词各发一个中奖概率，加起来正好 100%。",
            "mech": "比如上文是今天天气真，好的概率可能是 60%，热是 20%，冰箱是 0.0001%。训练时正确答案就是原句里的下一个词，原词中奖概率越低，惩罚越重。温度参数就像骰子的野性：温度低调分高者稳赢，温度高冷门词也有机会。",
            "facts": ["4 万个词分配 100%", "给真答案低概率就重罚", "温度调低更保守"],
            "quote": "下一个词越敢猜，下一句话就越不一样。",
        },
        "graph": None,
    },
    "sample": {
        "title": "解码策略与自回归回喂", "en": "Decoding Strategy & Autoregressive Feedback",
        "shape": "从 P 中选 token y_t → append 到上下文，进入第 t+1 步",
        "pro": {
            "one": "从下一词分布中选取新 token（贪心、Beam Search、Top-k、Top-p 核采样），拼接到输入序列末尾，循环执行下一步预测。",
            "mech": "贪心解码每步取 argmax，快但易陷入重复；Top-k 只在概率最高的 k 个候选里采样；Top-p（核采样）保留累计概率刚超过阈值 p（如 0.9）的最小候选集合，兼顾质量与多样性。每生成一个新 token，序列长度 T 加 1，新 token 的嵌入与位置编码拼接进上文，重新经过 Block 栈（借助 KV Cache 只需计算新位置）。",
            "facts": ["贪心 / Top-k / Top-p", "新 token 追加到末尾", "生成至 EOS 或长度上限", "自回归不可并行跳步"],
            "quote": "生成没有撤销键：前面接错的每一个字，都会成为后面必须面对的现实。",
        },
        "teach": {
            "one": "从概率表里挑一个词（按最高分挑，或者抽签挑），接在句尾，再让模型接着往下看。",
            "mech": "总挑概率第一的词容易把车轱辘话来回说（复读机），所以平时会加点随机抽签（比如 Top-p 只在前 90% 概率的候选里抽）。挑出来的新词马上被拼到句子尾巴上，成为下一轮预测的新上文，如此一圈接一圈直到写完一句话。",
            "facts": ["可以按最高分挑也可以抽签", "新词马上塞进句尾", "前面写歪后面跟着歪"],
            "quote": "出口成章的秘密，就是一句接一句把话头递回给自己。",
        },
        "graph": None,
    },
}

FLOW = [
    {"node": "input", "tag": "Step 1 · 上下文", "op": "读取上文 Token 序列", "dims": "[B, T]，T ≤ 512",
     "pro": "输入已有上下文 x_{<t}；训练时输入完整序列，推理时为已生成的 prompt 与历史输出。",
     "teach": "把目前写下的前半句话摆到桌面上。"},
    {"node": "embed", "tag": "Step 2 · 嵌入编码", "op": "查 wte 与 wpe 并相加", "dims": "[B, T] → [B, T, 768]",
     "pro": "Token ID 查词嵌入表，加上对应绝对位置向量，得到带顺序信息的初始隐藏表示。",
     "teach": "查出每个词的词义坐标，再贴上第几号位置的标签。"},
    {"node": "block", "tag": "Step 3 · 因果注意力", "op": "12 层单向 Masked Attention", "dims": "[B, T, 768] → [B, T, 768]",
     "pro": "上三角 -∞ 掩码屏蔽未来 token，每个位置只能聚合自身及左侧历史信息；FFN 逐位置变换。",
     "teach": "给未来位置蒙上黑布，每个词只看左边已经出现的词做总结。"},
    {"node": "ln_f", "tag": "Step 4 · 归一化", "op": "最终 LayerNorm", "dims": "[B, T, 768]",
     "pro": "对残差流末端输出做层归一化，使特征尺度稳定。",
     "teach": "把最后一层出来的数字校准到统一刻度。"},
    {"node": "lm_head", "tag": "Step 5 · 词表打分", "op": "隐状态乘嵌入矩阵转置", "dims": "768 × V → [B, T, V]",
     "pro": "用共享的词嵌入矩阵将隐状态投影为词表 logits，仅最后位置 logit 用于单步解码。",
     "teach": "拿当前脑子里的向量跟词表所有词比对一遍，算出各自分数。"},
    {"node": "prob", "tag": "Step 6 · 概率化", "op": "Softmax（含温度缩放）", "dims": "logits → Σp_i = 1",
     "pro": "logits 除以温度 τ 后 Softmax，得到归一化条件分布；训练时在此处直接算交叉熵。",
     "teach": "把分数换算成概率百分比，温度决定模型有多大胆。"},
    {"node": "sample", "tag": "Step 7 · 采样输出", "op": "Top-p / 贪心选取 y_t", "dims": "1 个新 token ID",
     "activeEdges": [["prob", "sample"]],
     "pro": "按解码策略从分布中选出下一个 token；若遇到 EOS 或达到最大长度则终止生成。",
     "teach": "按规则挑出一个新词，比如天后面接出了晴。"},
    {"node": "input", "tag": "Step 8 · 自回归闭环", "op": "拼接回上下文，循环下一步", "dims": "[B, T] → [B, T+1]",
     "activeEdges": [["sample", "input"]],
     "pro": "将新 token 追加到上下文末尾并复用 KV Cache，回到 Step 2 继续生成，直至序列结束。",
     "teach": "把刚蹦出来的晴字接在句尾变成天气真晴，继续猜下一个字！"},
]

PAPER = {
    "title": "GPT 论文精读与三代演进脉络",
    "sections": [
        {"title": "1. GPT-1 核心命题：生成式预训练 + 判别式微调",
         "pro": "Radford et al. (2018) 提出两阶段框架：第一阶段在 BooksCorpus（约 7,000 本未出版书籍、超 8 亿词）上进行无监督语言建模预训练；第二阶段针对具体判别任务（文本蕴含、问答、语义相似度、情感分类）做有监督微调。为适配不同任务输入结构，将文本转化为有序 token 序列并加入特殊分隔符（Start、Delim、Extract），同一套模型参数加载后加一个线性分类层即可微调，仅改动少量任务特定参数。",
         "teach": "GPT-1 的思路是先泛读课外书练说话（生成式预训练），再做习题辅导班学考试（判别式微调）。为了防止换任务就要改网络，作者把阅读理解和选择题统统改写成排成一排的文字序列，让 GPT 都能读。"},
        {"title": "2. 模型结构：只保留解码器的 Transformer",
         "pro": "GPT-1 使用 12 层 Transformer Decoder Block（多头自注意力 12 头，d_model=768，d_ff=3072，GELU 激活，最大上下文 512 tokens，Adam 优化器 lr 最大 2.5e-4 带 warmup 2000 步，BPE 词表约 40,000，Dropout 0.1，训练 100 epochs）。相比原始 Encoder-Decoder Transformer，它去掉了交叉注意力（Cross-Attention），通过因果掩码保证位置 i 只依赖 ≤ i 的输入，天然适合语言建模与开放式生成。",
         "teach": "原版 Transformer 有编码器看原文 + 解码器写译文两大部分，还要互相对接。GPT 干脆把编码器砍掉，只留解码器，规定每个字只能看左边，自己接自己的话——结构更简单，天生就是写文章的料。"},
        {"title": "3. 单向注意力的数学本质：因果掩码与 Teacher Forcing",
         "pro": "掩码矩阵 M 满足 M_{i,j}=0 (j≤i)，M_{i,j}=-∞ (j>i)；注意力输出 Softmax(QK^T/√d_k + M)V。设位置 t 的隐状态仅与 x_{≤t} 有关，因此序列上所有位置的预测目标 y_t=x_{t+1} 可同时并行计算，训练复杂度不随序列长度退化为串行。推理时借助 KV Cache，第 t 步增量计算时间开销与已缓存 K/V 数线性相关。",
         "teach": "为什么训练能全句子一起算、生成却一个字一个字蹦？因为训练时作者把正确答案放在桌上，用一块单向挡板挡住右边不许看，所有位置一起算。生成时没有答案，只能真写一个补一个。"},
        {"title": "4. GPT-2：WebText 与零样本能力涌现",
         "pro": "Radford et al. (2019) GPT-2 将架构改为 Pre-LN + final LayerNorm，上下文扩至 1024，词表改为字节级 BPE（50,257），最大模型 1.5B 参数，训练于自建网页数据集 WebText（800 万篇外链文章，约 40GB 文本）。核心发现：大规模语言模型无需微调即可在多项任务上取得有竞争力的零样本表现（Zero-Shot），例如摘要只需在文章后接TL;DR:提示模型续写。",
         "teach": "到了 GPT-2，OpenAI 把模型放大到 15 亿参数，喂更多网页文字，发现一件新鲜事：不给它做专项补习班（不微调），只要在前面给它起个头，比如文章后面写个一句话总结：，它自己就会接着写摘要！"},
        {"title": "5. GPT-3 与上下文学习（In-Context Learning）",
         "pro": "Brown et al. (2020) GPT-3 将参数量扩展至 175B（96 层、d_model=12288、上下文窗口 2048、稀疏注意力局部带状交错全注意力），训练于 300B tokens（Common Crawl 过滤、WebText2、Books1/2、Wikipedia）。提出 Few-Shot Prompting：仅在推理提示词中给出任务描述与若干输入→输出示例，模型通过前向注意力隐式把握任务模式并直接输出答案，全程不更新任何梯度。这直接奠定了后续 Prompt 工程与指令微调的技术起点。",
         "teach": "GPT-3 把参数一下拉到 1750 亿，更神奇的是情境学习：你不用改它脑子里的任何一根神经（不训练），只要在问它问题前先示范两道例题（Few-Shot），它看着例题就明白你要它干什么了——这正是后来提示词工程和 ChatGPT 浪潮的源头。"},
        {"title": "6. 局限与工程要点：幻觉、误差累积与对齐",
         "pro": "纯自回归预训练优化的是文本像不像人写的，不是事实对不对，因此幻觉（Hallucination）是结构性问题而非单纯 bug。误差在自回归链中累积（前序生成偏离后，后续条件分布随之偏移）；上下文窗口有限，长文档必须依赖位置编码外推、滑动窗口或检索。后续 InstructGPT（2022）通过监督微调（SFT）+ 人类反馈强化学习（RLHF）解决生成自然文本 ≠ 遵循人类指令的对齐鸿沟，衍生出 ChatGPT。",
         "teach": "只会接话不代表说的都对——它学的是这话接下来最顺是什么，不是事实是不是这样，所以会一本正经胡说八道（幻觉）。而且它前面写歪一点后面容易越歪越远。后来人类教它别光顾接话，要听人指令（RLHF），才变成了 ChatGPT。"},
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
