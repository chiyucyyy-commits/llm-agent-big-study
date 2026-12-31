# -*- coding: utf-8 -*-
# Llama 工作站 — Touvron et al. 2023 "LLaMA: Open and Efficient Foundation Language Models (arXiv:2302.13971) & Llama 2 (arXiv:2307.09288)

META = {
    "name": "Llama",
    "en": "LLaMA Open Foundation Language Model (Pre-Norm + RoPE + SwiGLU)",
    "paper": "Touvron et al. 2023 · arXiv:2302.13971 / Llama 2: arXiv:2307.09288",
    "theme": "开源大模型 · RMSNorm · RoPE · SwiGLU",
    "summary_pro": "基于 GPT 式解码器架构但做三项关键现代化改造：Pre-Norm 采用免均值减法的 RMSNorm、在 Query/Key 上施加旋转位置编码 RoPE、前馈层使用带门控的 SwiGLU（隐藏维约为 8d/3 对齐 256 倍数），在公开数据上训练出性能对标闭源模型的开放权重基座。",
    "summary_teach": "把 GPT 的发动机换成三件现代神器——RMSNorm 像更快的稳压器（不算平均分直接调幅度），RoPE 像给词语装指南针（把方向转到对应角度就知道相距多远），SwiGLU 像带开关门的水管（先判断开多大阀门再放水）。LLaMA 开源权重后，整个开源大模型生态从此起飞。",
}

NODES = [
    {"id": "input", "label": "输入嵌入", "en": "Token Embedding (32k vocab)", "shape": "[B, T, 4096]（7B 模型）",
     "x": 20, "y": 95, "w": 140, "h": 100, "color": "#334155", "kind": "io"},
    {"id": "rmsnorm", "label": "RMSNorm 前置", "en": "Pre-Norm (Attention 前)", "shape": "[B, T, 4096]",
     "x": 185, "y": 95, "w": 150, "h": 100, "color": "#0e7490", "kind": "stage"},
    {"id": "attn", "label": "RoPE 自注意力", "en": "RoPE + Multi-Head / GQA", "shape": "32 头 · d_head=128 · 因果掩码",
     "x": 360, "y": 80, "w": 195, "h": 130, "color": "#1d4ed8", "kind": "stage", "badge": "旋转编码"},
    {"id": "rms2", "label": "FFN 前 RMSNorm", "en": "Pre-Norm (FFN 前)", "shape": "[B, T, 4096] + 残差流",
     "x": 580, "y": 95, "w": 150, "h": 100, "color": "#0e7490", "kind": "stage"},
    {"id": "swiglu", "label": "SwiGLU 前馈网络", "en": "SwiGLU Gated FFN", "shape": "4096 → 11008 → 4096",
     "x": 755, "y": 80, "w": 190, "h": 130, "color": "#0284c7", "kind": "stage", "badge": "门控"},
    {"id": "res_stack", "label": "残差堆叠 ×N 层", "en": "Residual Block Stack", "shape": "7B: 32 层｜13B: 40 层｜70B: 80 层",
     "x": 970, "y": 80, "w": 175, "h": 130, "color": "#4338ca", "kind": "stage"},
    {"id": "rms_f", "label": "末端 RMSNorm", "en": "Final RMSNorm", "shape": "[B, T, 4096]",
     "x": 1170, "y": 95, "w": 145, "h": 100, "color": "#64748b", "kind": "stage"},
    {"id": "lm_head", "label": "输出层 Softmax", "en": "Linear to 32k + Softmax", "shape": "4096 → 32,000 logits",
     "x": 1340, "y": 95, "w": 165, "h": 100, "color": "#16a34a", "kind": "io"},
]

EDGES = [
    {"src": "input", "dst": "rmsnorm", "label": "嵌入向量", "anchor": ["r", "l"]},
    {"src": "rmsnorm", "dst": "attn", "label": "归一化隐状态", "anchor": ["r", "l"]},
    {"src": "attn", "dst": "rms2", "label": "注意力输出并入残差流", "anchor": ["r", "l"]},
    {"src": "rms2", "dst": "swiglu", "label": "FFN 输入", "anchor": ["r", "l"]},
    {"src": "swiglu", "dst": "res_stack", "label": "残差累加 + 多层重复", "anchor": ["r", "l"]},
    {"src": "res_stack", "dst": "rms_f", "label": "深层残差流", "anchor": ["r", "l"]},
    {"src": "rms_f", "dst": "lm_head", "label": "最终特征", "anchor": ["r", "l"]},
]

MODULES = {
    "input": {
        "title": "分词与输入嵌入", "en": "SentencePiece Tokenization & Input Embedding",
        "shape": "词表 V=32,000，嵌入矩阵 wte ∈ ℝ^{32000×4096}（不绑定输出层权重）",
        "pro": {
            "one": "使用 SentencePiece 训练的 BPE 分词器（词表 32k，将数字拆为单个数字位、处理未知字节回退 byte-fallback），查表得到 d_model=4096（7B）的初始嵌入。",
            "mech": "与 BERT 不同，Llama 没有 [CLS] / [SEP] 特殊段嵌入，只有词嵌入与 BOS（句首）/ EOS（句尾）特殊标记。Llama 系列将嵌入输出矩阵（lm_head）与输入嵌入矩阵 wte 解绑（Untied weights，即输出投影单独学一套参数），这与早期 GPT-2 权重共享不同；词表 32k 相比 GPT-3 的 50k 更小，但多语言与代码分词效率因训练语料配方做了针对性平衡。",
            "facts": ["SentencePiece BPE 32k 词表", "Byte-fallback 处理生僻字", "lm_head 与 wte 不共享权重", "无 Segment Embedding"],
            "quote": "现代化开源模型第一步：用更干净、覆盖代码与多语言的词表把文字铺开。",
        },
        "teach": {
            "one": "把文字切成词片编号（词表 3.2 万个），每个编号换成一个 4096 维的初始向量。",
            "mech": "用的切词工具叫 SentencePiece，生僻字不认识还能退回单个字节表示，保证永远不会出现无法识别。而且进门查词的词典和出门写词的词表是分开两套参数，各练各的。",
            "facts": ["3.2 万词表", "生僻字退回字节", "进门出门词典分开"],
            "quote": "词表不大不小，认字稳当、切词利落。",
        },
        "graph": None,
    },
    "rmsnorm": {
        "title": "RMSNorm 前置归一化（Pre-Norm）", "en": "Root Mean Square Layer Normalization",
        "shape": "RMSNorm(x) = x / RMS(x) ⊙ g，RMS(x) = √( (1/d)Σ x_i² + ε )",
        "pro": {
            "one": "在每个子层（Attention、FFN）之前做 RMSNorm 归一化，减去均值与偏置 β 参数被移除，仅保留可学习增益向量 g。",
            "mech": "相比 LayerNorm 计算 μ=(1/d)Σx_i 与方差 σ²（需先算均值再算离差平方），RMSNorm 直接去均值中心化，只计算均方根 RMS(x) 做缩放。论文（Zhang & Sennrich, 2019）指出重新中心化（re-centering）对性能贡献很小，而缩放不变性才是关键。RMSNorm 节省约 7%–64% 的归一化计算耗时（视实现与融合算子而定）。Llama 采用 Pre-Norm（先归一化再进子层，残差主干 x 原样流过），比原版 Transformer 的 Post-Norm 深层梯度更稳定，适合几十层深网络堆叠。",
            "facts": ["不减均值、不加偏置 β", "只按均方根缩放 + 增益 g", "Pre-Norm 放子层之前", "计算比 LayerNorm 快"],
            "quote": "校准音量不需要先管平均音量正负偏了多少，把响度拉平就够了。",
        },
        "teach": {
            "one": "一个更省事的音量旋钮：不用算平均音高，直接看整体响度多大，统一调回标准响度。",
            "mech": "普通 LayerNorm 要先算所有数字的平均值再减掉，多一道手续；RMSNorm 偷懒省掉这一步，直接把一串数字按平方平均开根号除一下缩放好。而且放在加工车间门口先做（Pre-Norm），主干道上数据原样直通（残差连接），路通顺了几十层网络才不容易训崩。",
            "facts": ["省掉算平均那一步", "只调大小不改偏移", "放门口先归一化"],
            "quote": "少算一步还能训得更稳，何乐而不为？",
        },
        "graph": None,
    },
    "attn": {
        "title": "RoPE 旋转位置编码自注意力", "en": "Rotary Position Embedding (RoPE) Self-Attention",
        "shape": "q_m = R_{mΘ} W_q x_m，k_n = R_{nΘ} W_k x_n；内积 q_m·k_n 只依赖相对位置 (m−n)",
        "pro": {
            "one": "不对输入隐状态加位置向量，而是把每一对维度视作二维平面坐标，按位置下标 m 旋转角度 mθ_i 后投影到 Q、K 向量上。",
            "mech": "对维度对 (q_{2i-1}, q_{2i}) 旋转矩阵 R_{mθ_i} = [[cos mθ_i, −sin mθ_i],[sin mθ_i, cos mθ_i]]，频率 θ_i = base^{−2i/d}（base 默认 10000，Llama-3 扩大到 500000 支持更长上下文）。由正交矩阵性质 R_{mθ}^T R_{nθ} = R_{(n−m)θ}，旋转后的 Q 与 K 做点积时绝对位置 m、n 自动消去，只保留相对距离 m−n——兼具绝对位置注入形式与相对位置偏置数学性质。注意力只作用于 Q 和 K，不旋转 V；配合因果掩码保证只看左侧。推理可借助 KV Cache 高效计算。",
            "facts": ["旋转 Q/K 二维坐标对", "频率 θ_i = 10000^{-2i/d}", "点积只依赖相对距离 m−n", "不旋转 V / 不改动残差流"],
            "quote": "不在词向量上加位置数字，而是把词向量按座位号拧一个角度——两个向量一碰，就知道彼此隔了多远。",
        },
        "teach": {
            "one": "给每个词的方向箭头按座位号旋转一个固定角度，而不是往上加数字。",
            "mech": "把词向量两两一组当成表针：第 1 号座位转一点角度，第 2 号座位多转一点。两个词互相看一眼（点积）时，表针角度的差值正好等于你俩隔了几个座位！不管整句话从第几个位置开始，只要相对距离一样，它俩的相对感觉就一样——这就是 RoPE 的妙处，对长文本外推也更友好。",
            "facts": ["按座位号拧表针角度", "角度差=距离差", "只拧 Q 和 K，V 不拧"],
            "quote": "不说你在第几排，只转你手腕上的指南针。",
        },
        "graph": {
            "nodes": [
                {"id": "x", "label": "归一化输入 x", "en": "[B, T, 4096]", "x": 20, "y": 120, "w": 140, "h": 72, "color": "#334155"},
                {"id": "qkv", "label": "线性投影 W_q, W_k, W_v", "en": "Q, K, V 矩阵", "x": 205, "y": 120, "w": 185, "h": 72, "color": "#0369a1"},
                {"id": "rope", "label": "对 Q, K 旋转 R(mΘ)", "en": "按位置 m 施加 RoPE", "x": 435, "y": 30, "w": 185, "h": 70, "color": "#7c3aed"},
                {"id": "att", "label": "Causal QK^T/√d + V", "en": "因果掩码注意力加权", "x": 665, "y": 30, "w": 185, "h": 70, "color": "#1d4ed8"},
                {"id": "v_path", "label": "V 不旋转直通", "en": "Value Vectors", "x": 435, "y": 220, "w": 185, "h": 68, "color": "#0284c7"},
                {"id": "wo", "label": "输出投影 W_o + 残差", "en": "x_out = x + W_o·Attn", "x": 895, "y": 120, "w": 185, "h": 72, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "x", "dst": "qkv", "anchor": ["r", "l"]},
                {"src": "qkv", "dst": "rope", "label": "Q, K", "anchor": ["r", "l"]},
                {"src": "qkv", "dst": "v_path", "label": "V", "anchor": ["r", "l"]},
                {"src": "rope", "dst": "att", "label": "旋转后 Q', K'", "anchor": ["r", "l"]},
                {"src": "v_path", "dst": "att", "label": "V", "anchor": ["r", "t"]},
                {"src": "att", "dst": "wo", "anchor": ["r", "l"]},
            ],
        },
    },
    "rms2": {
        "title": "FFN 前 RMSNorm 与残差主干", "en": "Pre-FFN RMSNorm & Residual Stream",
        "shape": "主干：x' = x + Attn(RMSNorm(x))；FFN 支路：u = RMSNorm(x')",
        "pro": {
            "one": "Attention 输出加回原始残差主干 x 后，再次经 RMSNorm 才送入 SwiGLU 前馈层。",
            "mech": "Pre-Norm 的核心特征是残差主干（Residual Stream）始终保持未经非线性扭曲的恒等累加通道：x_{l+1} = x_l + FFN(RMSNorm(x_l + Attn(RMSNorm(x_l))))。任何子层的输出都只是向主干增量写入信息，反向传播时梯度可通过加法支路无损回流到第 1 层，保证 32–80 层超深网络训练的稳定性。",
            "facts": ["双残差累加通道", "主干 x 原样直通", "梯度无损耗直达浅层", "每个子层独立配 RMSNorm"],
            "quote": "主干是一条永不堵车的高速路，每个模块只是中途上下货的匝道。",
        },
        "teach": {
            "one": "主干数据一路直走不拐弯，每次加工前单独擦擦手（归一化），做完把新东西加回主干。",
            "mech": "你可以把残差流想成一条传送带：上面的包裹（信息）一直往前走，旁边的两个加工间（注意力、前馈网络）各自把包裹拿过来擦干净、加工一下，再叠回传送带上。传送带本身永远干干净净、畅通无阻。",
            "facts": ["主干直通不扭曲", "加工前擦干净手", "新结果叠回主干"],
            "quote": "传送带不停，加工在支线，几十层叠起来也不乱。",
        },
        "graph": None,
    },
    "swiglu": {
        "title": "SwiGLU 门控前馈层", "en": "SwiGLU Feed-Forward Network",
        "shape": "FFN_SwiGLU(x) = ( (x W + b_1) ⊙ Swish(x V + b_2) ) W_2，Swish(x)=x·σ(x)",
        "pro": {
            "one": "把传统两矩阵 FFN（升维→ReLU/GELU→降维）改为三矩阵门控结构：一路经 SiLU(Swish) 激活后与另一路线性支路逐元素相乘（门控），最后投影回 d_model。",
            "mech": "标准 FFN 只有一个隐藏矩阵变换接激活函数；GLU（Gated Linear Unit）家族将隐藏层拆成两路：值支路 a = xW，门支路 g = Swish(xV)（σ 为 Sigmoid，Swish = x·σ(x)），输出 (a ⊙ g) W_2。门支路输出接近 0 时抑制该维度信息通过，接近大正值时放行，赋予 FFN 非线性特征选择能力。因为比普通 FFN 多了一个矩阵，为保持参数总量与计算量（FLOPs）可比，中间隐藏维度从 4d 缩小到 (8/3)d 并向上取 256 的倍数——Llama-7B d=4096 对应中间维度 11008（而非 16384）。",
            "facts": ["三矩阵结构 W, V, W_2", "SiLU(xW) 与线性支路逐元素乘", "中间维 8d/3 对齐 256（7B 为 11008）", "参数总量与 4d FFN 基本持平"],
            "quote": "多开一条『阀门管道』，让模型自己决定哪些特征该放大、哪些该关掉。",
        },
        "teach": {
            "one": "把原来的单向水管改成双管合流：一根管装水（内容），一根管装水龙头开关（阀门），两根一拧才出水。",
            "mech": "原来的前馈网络只是一根管子接一个弯管；SwiGLU 设了两根平行管子，下面那根经过 Swish 函数算出开多大阀门，跟上面那根一乘——阀门说放行就放行、说关紧就关紧。虽然多了个零件，但设计师把中间管道做细一点（维度从 4 倍缩到 2.67 倍），总价不变、效果更好。",
            "facts": ["一路装水一路装开关", "乘法控制放行多少", "管子调细一点保持总价不变"],
            "quote": "不再傻乎乎地全都通过，学会按需求开关阀门。",
        },
        "graph": {
            "nodes": [
                {"id": "x", "label": "输入 u", "en": "d = 4096", "x": 20, "y": 120, "w": 110, "h": 70, "color": "#334155"},
                {"id": "val", "label": "值支路 xW₁", "en": "Linear 4096→11008", "x": 175, "y": 30, "w": 185, "h": 70, "color": "#0284c7"},
                {"id": "gate", "label": "门支路 Swish(xW₃)", "en": "SiLU 激活 4096→11008", "x": 175, "y": 215, "w": 185, "h": 70, "color": "#7c3aed"},
                {"id": "mul", "label": "逐元素相乘 ⊙", "en": "门控乘法 (⊙)", "x": 420, "y": 120, "w": 155, "h": 70, "color": "#d97706"},
                {"id": "down", "label": "降维投影 W₂", "en": "Linear 11008→4096", "x": 625, "y": 120, "w": 180, "h": 70, "color": "#0369a1"},
                {"id": "out", "label": "FFN 输出", "en": "加回残差流", "x": 855, "y": 120, "w": 135, "h": 70, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "x", "dst": "val", "anchor": ["r", "l"]},
                {"src": "x", "dst": "gate", "anchor": ["r", "l"]},
                {"src": "val", "dst": "mul", "anchor": ["r", "l"]},
                {"src": "gate", "dst": "mul", "anchor": ["r", "l"]},
                {"src": "mul", "dst": "down", "anchor": ["r", "l"]},
                {"src": "down", "dst": "out", "anchor": ["r", "l"]},
            ],
        },
    },
    "res_stack": {
        "title": "解码器层堆叠与 GQA 演进", "en": "Stacked Decoder Layers & GQA Evolution",
        "shape": "Llama-1：7B(32L,4096) / 13B(40L,5120) / 33B(60L,6656) / 65B(80L,8192)；Llama-2：70B 采用 GQA",
        "pro": {
            "one": "以上RMSNorm → RoPE Attention → 残差加 → RMSNorm → SwiGLU → 残差加为一个标准层，按模型规模堆叠 32 至 80 层。",
            "mech": "Llama-1 各尺寸全部使用标准多头注意力（MHA，Q 与 K/V 头数相等，如 65B 为 64 头 d_head=128）。Llama-2 在 70B 版本引入分组查询注意力 GQA（Grouped-Query Attention，64 个 Q 头共享 8 个 K/V 头组），将推理 KV Cache 显存占用减少 8 倍、显著提升多并发解码吞吐。Llama-1 上下文窗口为 2048 tokens（RoPE base=10000），Llama-2 扩至 4096，后续版本进一步扩展至 32k/128k。",
            "facts": ["32～80 层同构块堆叠", "Llama-2 70B 引入 GQA 8 KV 头", "KV Cache 显存省 8 倍", "上下文 2048（L1）→ 4096（L2）"],
            "quote": "结构大方块不变，靠堆叠深度和 KV 共享把规模与推理效率同时拉满。",
        },
        "teach": {
            "one": "把刚才那个双车间大积木（注意力+SwiGLU）一模一样叠 32 层（小杯）到 80 层（大杯）。",
            "mech": "小杯 7B 叠 32 层，大杯 65B/70B 叠 80 层。后来二代大杯（70B）还学了个省钱技巧叫 GQA：以前每个提问头都要单独配一份记忆草稿，现在好几个提问头合用一本草稿（8 组共享），记笔记的内存一下省了 8 倍，聊天打字速度快多了。",
            "facts": ["32 到 80 层", "大杯 GQA 共享记忆草稿", "推理更快更省显存"],
            "quote": "同一套积木越叠越高，再把共享草稿一加，大块头也能跑得飞快。",
        },
        "graph": {
            "nodes": [
                {"id": "x", "label": "主干残差 x", "en": "[B, T, d]", "x": 20, "y": 120, "w": 120, "h": 70, "color": "#334155"},
                {"id": "b1", "label": "Layer 1 Block", "en": "RMSNorm+Attn+RMSNorm+SwiGLU", "x": 185, "y": 120, "w": 240, "h": 70, "color": "#4338ca"},
                {"id": "dots", "label": "⋯ 重复 N−2 层 ⋯", "en": "Pre-Norm 残差流", "x": 470, "y": 120, "w": 180, "h": 70, "color": "#6366f1"},
                {"id": "bn", "label": "Layer N Block", "en": "顶层 Decoder Layer", "x": 695, "y": 120, "w": 190, "h": 70, "color": "#3730a3"},
                {"id": "out", "label": "深层表示 h", "en": "送往末端 RMSNorm", "x": 935, "y": 120, "w": 160, "h": 70, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "x", "dst": "b1", "anchor": ["r", "l"]},
                {"src": "b1", "dst": "dots", "anchor": ["r", "l"]},
                {"src": "dots", "dst": "bn", "anchor": ["r", "l"]},
                {"src": "bn", "dst": "out", "anchor": ["r", "l"]},
            ],
        },
    },
    "rms_f": {
        "title": "末端 RMSNorm", "en": "Final Output RMSNorm",
        "shape": "h_final = RMSNorm(h_N)，再送入线性分类头",
        "pro": {
            "one": "所有层残差累加完成后，在输出 logits 之前做最后一次 RMSNorm。",
            "mech": "Pre-Norm 网络由于残差主干一路只做加法，层数越深向量模长（L2 范数）会随累加自然增大，若不归一化直接进词表投影，logits 尺度会随层数失控。末端 RMSNorm 将主干最终向量归一到稳定幅度后乘以可学习权重向量，保证输出 logits 数值稳定。",
            "facts": ["残差流累加出口校准", "防止模长随深度膨胀", "对应 Pre-LN 架构末端 LN"],
            "quote": "高速路上跑了八十公里，进收费站前先匀速。",
        },
        "teach": {
            "one": "信息在主干上累加了几十次，出门前再统一调一次音量。",
            "mech": "一路往上叠结果数字越来越大，最后打分前用同一个 RMSNorm 公式把整体幅度拉齐，后面的打分器才好判断。",
            "facts": ["最后一道归一化", "稳住数值尺度"],
            "quote": "临门一脚前，先把脚步站稳。",
        },
        "graph": None,
    },
    "lm_head": {
        "title": "词表输出投影与训练推理", "en": "LM Head Projection & Open Pre-training",
        "shape": "logits = h · W_{lm_head}^T ∈ ℝ^{32000}，独立线性层（不与 wte 共享）",
        "pro": {
            "one": "用独立的 lm_head 线性层将隐藏向量映射到 32,000 词表计算交叉熵；预训练在 1T–1.4T tokens 公开数据上进行（Llama-2 为 2T tokens）。",
            "mech": "预训练数据配方（Llama-1）：CommonCrawl 67%（去重清洗）、C4 15%、GitHub 4.5%、Wikipedia 4.5%、Books 4.5%、ArXiv 2.5%、StackExchange 2%，全程约 1T tokens（33B/65B 为 1.4T tokens）。优化器 AdamW（β1=0.9, β2=0.95），学习率按余弦退火，2,000 步 warmup，梯度裁剪 1.0。训练基础设施大量依赖模型并行与张量并行（Tensor Parallelism）。开放权重（Open Weights）是 LLaMA 最重要的生态贡献：Llama-2 起允许商用，催生 Alpaca、Vicuna 等指令微调模型与整个本地开源大模型生态。",
            "facts": ["独立线性投影层 32k", "1T–1.4T tokens 预训练（L1）", "Llama-2 2T tokens 且可商用", "开放权重引爆开源微调生态"],
            "quote": "Llama 真正的革命不只是架构那三处改动，而是把顶级底座模型交到了所有人手里。",
        },
        "teach": {
            "one": "最后算出 3.2 万个词谁最有可能接在后面；而 Llama 最大的功劳是把它的大脑图纸和成品公开了。",
            "mech": "跟 GPT 一样预测下一个词，训练数据用的都是公开能拿到的书、网页、代码和论文，没靠私有秘密语料。关键是 Meta 把训练好的模型权重直接放出来让大家下载——就像把一台顶级发动机免费送上门，全世界开发者纷纷在上面改装出自己的车（Alpaca、Vicuna 等）。",
            "facts": ["预测下一个词", "公开数据训练 1 万亿词片", "开放权重人人可下载改装"],
            "quote": "一家开源底座，带活整个行业。",
        },
        "graph": None,
    },
}

FLOW = [
    {"node": "input", "tag": "Step 1 · 嵌入查表", "op": "SentencePiece 编码与嵌入", "dims": "Token IDs → [B, T, 4096]",
     "pro": "文本经 32k BPE 分词器切分并索引输入嵌入矩阵 wte，得到初始隐藏状态（无量纲位置相加）。",
     "teach": "把文字切词片，查出每个词片的 4096 维向量。"},
    {"node": "rmsnorm", "tag": "Step 2 · Pre-Norm 1", "op": "Attention 前 RMSNorm", "dims": "[B, T, 4096]",
     "pro": "主干残差 x 保留不变，分支输入按均方根归一化并乘增益 g。",
     "teach": "主干不动，把分支上的数据响度先调平。"},
    {"node": "attn", "tag": "Step 3 · RoPE 注意力", "op": "Q/K 旋转编码 + 因果注意力", "dims": "32 头 × d_head=128",
     "pro": "Q、K 按所在位置旋转对应角度后与 V 做掩码自注意力（因果遮挡未来），输出投影后加回主干残差 x。",
     "teach": "给提问和记忆箭头按位置拧角度，算完注意力把结果加回主干。"},
    {"node": "rms2", "tag": "Step 4 · Pre-Norm 2", "op": "FFN 前 RMSNorm", "dims": "[B, T, 4096]",
     "pro": "对更新后的主干隐状态再次做 RMSNorm，供前馈子层消费。",
     "teach": "第二次把分支输入调平，准备进前馈车间。"},
    {"node": "swiglu", "tag": "Step 5 · 门控前馈", "op": "SwiGLU 三矩阵非线性变换", "dims": "4096 → 11008 → 4096",
     "pro": "Swish(xV) 与 xW 逐元素门控相乘后投影回 d_model，结果加回主干残差流。",
     "teach": "两根管道一乘控制阀门，再压回原宽度加回主干。"},
    {"node": "res_stack", "tag": "Step 6 · 多层堆叠", "op": "重复上述 Block 直至第 N 层", "dims": "×32 / 40 / 80 层",
     "pro": "所有层按同样 Pre-Norm 结构堆叠；大模型（如 70B）注意力可用 GQA 压缩 KV Cache。",
     "teach": "这套双车间流程连续跑 32 到 80 遍，特征越炼越深。"},
    {"node": "rms_f", "tag": "Step 7 · 末端归一化", "op": "最终 RMSNorm", "dims": "[B, T, 4096]",
     "pro": "对最终累加的主干残差向量做 RMSNorm，稳定输出尺度。",
     "teach": "出门前统一调一次响度。"},
    {"node": "lm_head", "tag": "Step 8 · 词表解码", "op": "线性映射 32k + Softmax", "dims": "[B, T, 32000]",
     "pro": "独立 lm_head 权重矩阵投影到 32k 词表，取最后位置 logits 采样下一 token 并自回归循环。",
     "teach": "给 3.2 万个候选词打分，挑一个接在句尾，接着下一轮。"},
]

PAPER = {
    "title": "LLaMA 论文精读：开源权重与高效训练范式",
    "sections": [
        {"title": "1. 核心主张：小参数 + 更多训练 Token 即可超越更大模型",
         "pro": "受 Chinchilla 缩放定律（Hoffmann et al. 2022）启发：给定计算预算，训练 token 数不足会导致模型欠训。LLaMA（Touvron et al. 2023）反证超大模型的参数冗余——LLaMA-13B（1T tokens 训练）在多数基准上超过 GPT-3（175B）；LLaMA-65B 与 Chinchilla-70B、PaLM-540B 竞争，部分任务（MMLU 等）逼近或超越。核心结论是：模型推理成本比训练成本更持久，与其训练一个超大但推理贵的模型，不如训练一个吃得更多（更多 token）、身材适中的模型（7B/13B 可单卡或消费级多卡运行）。",
         "teach": "以前大家比谁块头大（175B、540B），结果发现大个子其实书读少了！LLaMA 说：干脆身材收小点、饭多喂好几倍。结果 13B（130 亿）的中等个子，硬是打赢了 1750 亿的 GPT-3——小个子出门干活（推理）还便宜得多！"},
        {"title": "2. 三项关键架构改造及其来源",
         "pro": "LLaMA 架构在 Transformer 解码器基础上继承了三项已被验证的改进：(1) Pre-Normalization 使用 RMSNorm（源自 Zhang & Sennrich 2019，参考 GPT-3 的 Pre-Norm 布局但替换 LN）；(2) SwiGLU 激活函数替代 ReLU（源自 Shazeer 2020《GLU Variants Improve Transformer》，PaLM 同款），隐藏维设为 2/3·4d 并取整到 256 的倍数；(3) RoPE 旋转位置编码替代可学习绝对位置嵌入（源自 Su et al. 2021 RoFormer），在每一层的 Q、K 上实时施加，去除显式位置嵌入参数表。",
         "teach": "LLaMA 自己发明的新零件几乎没有，它是个顶级的博采众长拼装大师：把 PaLM 用过的 SwiGLU 水管拿来，把 RoFormer 的指南针 RoPE 拿来，把 GPT-3 的 Pre-Norm 布局拿来再把稳压器换成更省电的 RMSNorm。三个好零件凑一起，效果就是比老 GPT 架构好一大截。"},
        {"title": "3. 公开数据配方与训练工程细节",
         "pro": "训练语料 100% 来自公开可用数据集并附完整配比与清洗管线：CommonCrawl（67%，用 CCNet 管线按 Wikipedia 引用进行 perplexity 过滤并去重）、C4（15%，启发式去重与语言/脏词过滤）、GitHub（4.5%，Google BigQuery 开源代码，按许可证过滤并去重）、Wikipedia（4.5%，2022 年 6–8 月 dump，多语言，移除超链接/注释）、Books（4.5%，Gutenberg 与 Books3）、ArXiv（2.5%，LaTeX 源码去 preamble/注释）、StackExchange（2%，数学/编程高票问答）。7B/13B 训练 1T tokens，33B/65B 训练 1.4T tokens。优化：AdamW β1=0.9 β2=0.95，cosine LR decay 至峰值 10%（7B 峰值 lr=3e-4，65B 为 1.5e-4），warmup 2000 步，weight decay 0.1，梯度裁剪 1.0；使用 xFormers 高效因果注意力（不存储注意力矩阵、不为被掩盖位置计算中间分数）减少显存与计算。",
         "teach": "以前大厂训大模型总说我们有一堆神秘私有数据。LLaMA 把底裤都亮了：六成多是公开网页爬虫 CommonCrawl，再加上 C4、GitHub 代码、维基百科、古腾堡书籍、arXiv 论文、StackExchange 问答，连各占百分之几、怎么洗数据全写在论文里！训练时还用了 xFormers 把注意力矩阵里根本用不到的右半边直接跳过不算，省出大把显卡内存。"},
        {"title": "4. 评测结果与涌现行为",
         "pro": "在常识推理（PIQA、SIQA、HellaSwag、WinoGrande、ARC、OpenBookQA）零样本测试中，LLaMA-65B 整体与 Chinchilla-70B、PaLM-540B 相当，PIQA/ARC 等多项超越。代码生成（HumanEval pass@1、MBPP）在无专门代码微调情况下，13B 已超过此前专门在代码上微调的模型。值得注意的是闭卷问答（NaturalQuestions、TriviaQA）小模型与最大模型差距较大，说明事实性知识记忆强依赖参数容量——这正好呼应后续 RAG（检索增强生成）把知识外置到数据库的思路。",
         "teach": "考试结果验证了几件事：常理推理和写代码，小杯大杯都很猛；但闭卷默写历史地理冷知识这种纯靠背书的题，小模型参数少存不下就真答不出来。这也给后人指了条路：脑子记不住的百科知识，给它配个图书馆现查（RAG）不就行了？"},
        {"title": "5. 为什么 RoPE 优于传统位置嵌入",
         "pro": "可学习绝对位置嵌入在训练最大上下文长度 L_max 之外的插值泛化差，且位置表本身占据词向量相加通道导致位置与语义混叠。RoPE 将位置编码为对向量空间的正交旋转，具有远程衰减（Remote Decay）性质：数学分析表明随着相对距离 |m−n| 增大，不同频率分量旋转方向相互抵消使内积期望值整体衰减，符合近处词相关性高、远处词相关性弱的语言直觉。同时旋转位置只作用于注意力打分，不改变 Value 向量语义，不占用残差主干维度容量。",
         "teach": "普通位置编码是直接在词义面团里掺位置面粉，掺多了位置跟词义搅在一起。RoPE 是把你手腕上的表盘转一下角度，词义本身一点不变，只有跟别人对表的时候才知道隔了多远；而且隔得越远，两个指针对上暗号的概率自然越小，符合语言规律。"},
        {"title": "6. 生态影响与局限",
         "pro": "LLaMA-1 以研究许可开放权重（非完全 OSI 开源许可证），发布后立即被斯坦福大学 Alpaca（Self-Instruct 数据微调）、Vicuna（ShareGPT 对话微调）等基于其权重低成本复现类 ChatGPT 能力，证明基座模型 + 几千到几万条指令数据微调的高杠杆路径。局限：LLaMA 基座未经指令对齐直接对话体验差（续写倾向），且早期版本上下文仅 2048、多语言能力偏英语为主、存在幻觉与安全风险。后续 Llama 2 引入 RLHF 聊天版、GQA 与商用许可，Llama 3/3.1/4 持续扩大词表与上下文，成为开源大模型事实标准基座。",
         "teach": "LLaMA 发布就像往池塘扔了颗核弹：斯坦福学生花几百美元拿 5 万条 GPT 问答去微调它，就调出了 Alpaca（羊驼）！大家一看原来不用花几千万美元从头训，站在 Llama 肩膀上微调几千条对话就能做出自己的 ChatGPT，全世界的开源羊驼家族（Alpaca、Vicuna、Koala……）一夜之间全冒出来了。"},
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
