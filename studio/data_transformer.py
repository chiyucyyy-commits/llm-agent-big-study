# -*- coding: utf-8 -*-
# Transformer — Vaswani et al. 2017 "Attention Is All You Need (arXiv:1706.03762)
# 关键数字（严格按论文）：d_model=512, h=8, d_k=d_v=64, d_ff=2048, N=6
# 训练：Adam(β1=0.9,β2=0.98,ε=1e-9), warmup=4000, dropout=0.1, label_smoothing=0.1
# BLEU: 28.4 (EN-DE base), 41.8 (EN-DE big); 训练成本 3.5天×8×P100 (base)

META = {
    "name": "Transformer", "en": "Attention Is All You Need",
    "paper": "Vaswani et al. 2017 · arXiv:1706.03762",
    "theme": "Encoder→Decoder · Self-Attention",
    "summary_pro": "第一个完全依赖注意力、无需循环/卷积的序列转导模型。核心公式 Attention(Q,K,V)=Softmax(QKᵀ/√d_k)V。",
    "summary_teach": "不靠顺序、不靠窗口，靠'互相对齐注意力'直接建立任意两词的联系——第一次把'看关系'做成了全部。",
}

# ---- 主架构图（Encoder 上、Decoder 下，自左向右） ----
NODES = [
    {"id": "src", "label": "源序列", "en": "Source Tokens", "shape": "[B, N]",
     "x": 20, "y": 60, "w": 120, "h": 84, "color": "#334155", "kind": "io"},
    {"id": "src_emb", "label": "源词嵌入 + 位置编码", "en": "Embed + PE", "shape": "[B, N, 512]",
     "x": 170, "y": 50, "w": 170, "h": 100, "color": "#0369a1", "kind": "enc"},
    {"id": "enc_stack", "label": "编码器 ×6", "en": "Encoder Stack", "shape": "[B, N, 512]",
     "x": 380, "y": 30, "w": 210, "h": 130, "color": "#0284c7", "kind": "stage",
     "badge": "N = 6 层"},
    {"id": "memory", "label": "记忆 K/V", "en": "Memory (enc out)", "shape": "[B, N, 512]",
     "x": 640, "y": 60, "w": 130, "h": 84, "color": "#7c3aed", "kind": "mid"},

    {"id": "tgt", "label": "目标序列（右移）", "en": "Target (shifted)", "shape": "[B, M]",
     "x": 20, "y": 340, "w": 120, "h": 84, "color": "#334155", "kind": "io"},
    {"id": "tgt_emb", "label": "目标嵌入 + 位置编码", "en": "Embed + PE", "shape": "[B, M, 512]",
     "x": 170, "y": 330, "w": 170, "h": 100, "color": "#c2410c", "kind": "dec"},
    {"id": "dec_stack", "label": "解码器 ×6", "en": "Decoder Stack", "shape": "[B, M, 512]",
     "x": 380, "y": 310, "w": 210, "h": 130, "color": "#ea580c", "kind": "stage",
     "badge": "N = 6 层"},
    {"id": "linear", "label": "线性层", "en": "Linear", "shape": "[B, M, V]",
     "x": 640, "y": 330, "w": 130, "h": 84, "color": "#16a34a", "kind": "dec"},
    {"id": "softmax", "label": "Softmax", "en": "Softmax", "shape": "P(next)",
     "x": 640, "y": 470, "w": 130, "h": 84, "color": "#15803d", "kind": "dec"},
    {"id": "out", "label": "输出概率", "en": "Output Prob", "shape": "逐词生成",
     "x": 640, "y": 600, "w": 130, "h": 84, "color": "#9f1239", "kind": "io"},
]

EDGES = [
    {"src": "src", "dst": "src_emb", "anchor": ["r", "l"]},
    {"src": "src_emb", "dst": "enc_stack", "anchor": ["r", "l"]},
    {"src": "enc_stack", "dst": "memory", "anchor": ["r", "l"]},
    {"src": "tgt", "dst": "tgt_emb", "anchor": ["r", "l"]},
    {"src": "tgt_emb", "dst": "dec_stack", "anchor": ["r", "l"]},
    {"src": "memory", "dst": "dec_stack", "label": "K,V（cross）", "anchor": ["b", "t"]},
    {"src": "dec_stack", "dst": "linear", "anchor": ["r", "l"]},
    {"src": "linear", "dst": "softmax", "anchor": ["b", "t"]},
    {"src": "softmax", "dst": "out", "anchor": ["b", "t"]},
]

# ---- 模块详情 + 子图 ----
MODULES = {
    "src": {
        "title": "源序列", "en": "Source Tokens",
        "shape": "[B, N]",
        "pro": {
            "one": "源语言句子的词元索引序列，如英文句I love NLP经分词后得到整数 id 序列。",
            "mech": "输入文本经 BPE/SentencePiece 等子词分词器切分为 token，再映射为词表中的整数索引，组成形状 [B, N] 的整数张量（B 为批大小，N 为源序列长度，不足处用 <pad> 填充并配合 src_key_padding_mask 屏蔽）。模型本身不直接处理字符串，这一步把离散符号转换为后续 Embedding 可查表的索引。",
            "facts": ["形状 [B, N]", "元素为词表整数 id", "含 <pad> 等控制符号", "下一步进入源词嵌入"],
            "quote": "源序列是模型的起点：把离散文本转成可索引的词元序列。",
        },
        "teach": {
            "one": "要翻译的原句被拆成一个个小词块，每个词块换成词典里的编号。",
            "mech": "计算机不认识汉字或英文单词，只认识数字。所以先给原句分词，再查字典把每个词换成编号，比如I love NLP变成 [101, 2054, 8998] 这样的数字队伍。队伍长短不一也没关系，短的后面补空位对齐。",
            "facts": ["原句切成词块", "词块换成编号", "空位补齐成整齐队列"],
            "quote": "先把话翻译成数字，机器才能开始读。",
        },
        "graph": None,
    },
    "tgt": {
        "title": "目标序列（右移）", "en": "Target Tokens (Shifted Right)",
        "shape": "[B, M]",
        "pro": {
            "one": "目标语言序列整体右移一位、开头补起始符 <sos>，作为解码器在位置 t 的输入。",
            "mech": "训练时解码器预测第 t 个目标词只能看到第 1…t−1 个词：将真值目标序列 [y₁, y₂, …] 右移并在最前拼接起始符 <sos>，得到 [<sos>, y₁, y₂, …]，配合解码器掩码自注意力的下三角 mask（上三角置 −∞）严格防止偷看未来位置。推理时则把已生成的序列（初值为 <sos>）作为输入。",
            "facts": ["形状 [B, M]", "首位补 <sos>", "右移实现 teacher forcing", "与因果掩码配合防泄漏"],
            "quote": "右移 + 掩码自注意力保证位置 t 的输入只含前 t−1 个目标词。",
        },
        "teach": {
            "one": "开始写译文前，先在开头放一个开始写吧标记，让解码器照着前面的词往后写。",
            "mech": "训练时虽然已经有标准译文，但不能让模型直接抄答案。把答案整体往后挪一格，最前面塞一个起始符 <sos>：想猜第 1 个词只能看 <sos>，想猜第 2 个词能看 <sos> 和第 1 个词。就像做填空题，每次只露出已经写好的前半句。",
            "facts": ["开头放 <sos> 起始符", "整体右移一格", "只露出前面已写的词"],
            "quote": "先给起笔信号，再看前文写下一个词。",
        },
        "graph": None,
    },
    "tgt_emb": {
        "title": "目标嵌入 + 位置编码", "en": "Target Embedding + Positional Encoding",
        "shape": "[B, M] → [B, M, 512]",
        "pro": {
            "one": "右移后的目标词 id 映射为 512 维向量并叠加位置编码；与源嵌入共享查表权重及输出投影权重。",
            "mech": "目标嵌入与源嵌入使用同一权重矩阵（weight tying，词表大小共享）查表并乘以 √d_model，再加上与位置相关的正弦编码。得到的目标表示 [B, M, 512] 送入解码器堆叠，在掩码自注意力中充当 Q/K/V，同时携带词义与位置信息。",
            "facts": ["输出 [B, M, 512]", "与源嵌入共享权重", "同样乘以 √d_model", "叠加正弦位置编码"],
            "quote": "解码器输入嵌入同样乘以 √d_model 并加上正弦位置编码。",
        },
        "teach": {
            "one": "把译文的编号也换成 512 维向量并盖上位置章，交给解码器当草稿。",
            "mech": "解码器拿到的也是一串数字编号，必须先翻译成它能看懂的 512 维向量，再标上第几个位置。为了省参数，目标词表和源词表共用同一本向量字典，查完字典后同样叠加位置编码，接下来才能交给 6 层解码器去逐词加工。",
            "facts": ["编号→512 维向量", "与源词共用向量字典", "加位置标记后送解码器"],
            "quote": "先给草稿词配上身份证和座位号，解码器才能开工。",
        },
        "graph": None,
    },
    "src_emb": {
        "title": "源词嵌入 + 位置编码", "en": "Input Embedding + Positional Encoding",
        "shape": "[B, N] → [B, N, 512]",
        "pro": {
            "one": "把词 id 映射为 512 维向量，再叠加正弦位置编码，让模型感知词序。",
            "mech": "Embedding 查表得到 token 向量并乘以 √d_model（≈22.6，平衡与 PE 的量级），再按位置加上 PE(pos,2i)=sin(pos/10000^{2i/512})、PE(pos,2i+1)=cos(pos/10000^{2i/512})。因为无循环/卷积，位置信息只能靠注入，正弦编码的线性组合性质让模型易于外推到更长序列。",
            "facts": ["d_model = 512", "嵌入 × √d_model", "正弦位置编码（可外推）", "嵌入权重与输出层共享"],
            "quote": "Transformer 没有任何循环与卷积，位置信息完全依赖注入的位置编码。",
        },
        "teach": {
            "one": "给每个词一个 512 维的'身份证'，再盖个'座位号'，模型就知道谁在第几位。",
            "mech": "注意力本身不分先后——我打你和你打我对它一样。所以给每个词叠加一段'正弦波指纹'作为位置标记：不同位置对应不同频率的波形，第 3 位和第 5 位的关系能从波形差里读出来。就像给每个词发个带编号的座位。",
            "facts": ["512 维词向量", "加一段'波形'作位置", "不用学，公式直接算"],
            "quote": "注意力不分先后，所以要给词'盖个座位章'。",
        },
        "graph": {
            "nodes": [
                {"id": "ids", "label": "词 id", "en": "[B, N]", "x": 20, "y": 60, "w": 110, "h": 76, "color": "#334155"},
                {"id": "emb", "label": "词嵌入 ×√d", "en": "[B, N, 512]", "x": 160, "y": 60, "w": 150, "h": 76, "color": "#0369a1"},
                {"id": "pe", "label": "位置编码", "en": "sin/cos", "x": 160, "y": 190, "w": 150, "h": 76, "color": "#7c3aed"},
                {"id": "add", "label": "+", "en": "相加", "x": 340, "y": 60, "w": 64, "h": 76, "color": "#94a3b8"},
                {"id": "outp", "label": "输出", "en": "[B, N, 512]", "x": 440, "y": 60, "w": 110, "h": 76, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "ids", "dst": "emb", "anchor": ["r", "l"]},
                {"src": "emb", "dst": "add", "anchor": ["r", "l"]},
                {"src": "pe", "dst": "add", "anchor": ["r", "b"]},
                {"src": "add", "dst": "outp", "anchor": ["r", "l"]},
            ],
        },
    },
    "enc_stack": {
        "title": "编码器层 ×6", "en": "Encoder Layer ×N",
        "shape": "[B, N, 512] → [B, N, 512]",
        "pro": {
            "one": "每层 = 多头自注意力 + 逐位前馈，两个子层各带残差与 LayerNorm，共堆叠 6 层。",
            "mech": "单 Encoder 层：x → Add&Norm(MultiHeadSelfAttn(x)) → Add&Norm(FFN(·))。注意力让任意两词直接交互（O(1) 路径），FFN 提供非线性变换。6 层堆叠逐步抽象，词表示不断吸收上下文，最终得到整句的记忆表示。",
            "facts": ["N = 6 层", "每层 2 子层（MHA + FFN）", "残差 + LayerNorm", "d_model 恒定 512"],
            "quote": "Self-attention 让任意两词一步相连，把'距离'从 O(N) 降到 O(1)。",
        },
        "teach": {
            "one": "把句子'读懂'的机器：每层做一次'词与词互相对齐'+ 一次'消化吸收'，共 6 层。",
            "mech": "每层干两件事：先让句中每个词都去'看'其他所有词、挑出和自己最相关的（自注意力），再各自用一个'消化器'（FFN）把看到的信息提炼。词理解越来越深。比如读到bank，靠注意力看到旁边的river，就知道是'河岸'不是'银行'。",
            "facts": ["共 6 层", "每层：互看 + 消化", "越到高层理解越抽象"],
            "quote": "'bank' 看到 'river'，才确定是河岸。",
        },
        "graph": {
            "nodes": [
                {"id": "in", "label": "输入 x", "en": "[B,N,512]", "x": 20, "y": 130, "w": 100, "h": 76, "color": "#334155"},
                {"id": "mha", "label": "多头自注意力", "en": "Multi-Head Self-Attn", "x": 160, "y": 60, "w": 190, "h": 84, "color": "#0284c7", "link": "mha"},
                {"id": "an1", "label": "Add & Norm", "en": "x + Sub(x) → LN", "x": 160, "y": 190, "w": 190, "h": 70, "color": "#475569"},
                {"id": "ffn", "label": "前馈网络", "en": "FFN 512→2048→512", "x": 160, "y": 300, "w": 190, "h": 84, "color": "#d97706", "link": "ffn"},
                {"id": "an2", "label": "Add & Norm", "en": "x + Sub(x) → LN", "x": 160, "y": 430, "w": 190, "h": 70, "color": "#475569"},
                {"id": "out", "label": "输出", "en": "[B,N,512]", "x": 380, "y": 250, "w": 100, "h": 76, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "in", "dst": "mha", "anchor": ["r", "l"]},
                {"src": "mha", "dst": "an1", "anchor": ["b", "t"]},
                {"src": "an1", "dst": "ffn", "anchor": ["b", "t"]},
                {"src": "ffn", "dst": "an2", "anchor": ["b", "t"]},
                {"src": "an2", "dst": "out", "anchor": ["r", "l"]},
            ],
        },
    },
    "dec_stack": {
        "title": "解码器层 ×6", "en": "Decoder Layer ×N",
        "shape": "[B, M, 512] → [B, M, 512]",
        "pro": {
            "one": "每层 = 掩码自注意力 + 编码-解码注意力 + FFN，三个子层各带残差与 LayerNorm，共 6 层。",
            "mech": "比 Encoder 多一个编码-解码注意力：Q 来自解码器自身，K/V 来自编码器输出记忆，让生成时对齐源句。掩码自注意力保证第 t 个词只能看 ≤ t 的词（防止偷看未来），训练时并行、推理时逐词自回归生成。",
            "facts": ["N = 6 层", "每层 3 子层", "掩码防偷看未来", "cross-attn 读编码记忆"],
            "quote": "掩码注意力保证自回归性：预测第 t 个词只用前 t−1 个。",
        },
        "teach": {
            "one": "逐词'写答案'的机器：既回看已写的词，又回头'查'源句，一次写一个词。",
            "mech": "解码器像逐字翻译的译员：写下一个词前，先看自己刚写了什么（掩码自注意力，不能偷看后面的答案），再回头对照源句找对应信息（cross-attention），最后消化吸收。三层叠加、共 6 层，逐词把整句译出来。",
            "facts": ["共 6 层", "每层 3 步：回看 + 查源 + 消化", "掩码=不许看未来"],
            "quote": "译员写下一个词前，先看自己写过的，再对照原文。",
        },
        "graph": {
            "nodes": [
                {"id": "in", "label": "输入 y", "en": "[B,M,512]", "x": 20, "y": 170, "w": 100, "h": 76, "color": "#334155"},
                {"id": "mmha", "label": "掩码自注意力", "en": "Masked Self-Attn", "x": 160, "y": 60, "w": 190, "h": 84, "color": "#c2410c", "link": "mha"},
                {"id": "an1", "label": "Add & Norm", "en": "", "x": 160, "y": 180, "w": 190, "h": 64, "color": "#475569"},
                {"id": "cmha", "label": "编码-解码注意力", "en": "Cross-Attn (K,V=记忆)", "x": 160, "y": 280, "w": 190, "h": 84, "color": "#ea580c", "link": "cross_attn"},
                {"id": "an2", "label": "Add & Norm", "en": "", "x": 160, "y": 400, "w": 190, "h": 64, "color": "#475569"},
                {"id": "ffn", "label": "前馈网络", "en": "FFN", "x": 160, "y": 500, "w": 190, "h": 76, "color": "#d97706", "link": "ffn"},
                {"id": "an3", "label": "Add & Norm", "en": "", "x": 160, "y": 610, "w": 190, "h": 64, "color": "#475569"},
                {"id": "out", "label": "输出", "en": "[B,M,512]", "x": 380, "y": 330, "w": 100, "h": 76, "color": "#16a34a"},
                {"id": "mem", "label": "记忆 K/V", "en": "来自编码器", "x": 380, "y": 130, "w": 100, "h": 76, "color": "#7c3aed"},
            ],
            "edges": [
                {"src": "in", "dst": "mmha", "anchor": ["r", "l"]},
                {"src": "mmha", "dst": "an1", "anchor": ["b", "t"]},
                {"src": "an1", "dst": "cmha", "anchor": ["b", "t"]},
                {"src": "mem", "dst": "cmha", "anchor": ["l", "r"]},
                {"src": "cmha", "dst": "an2", "anchor": ["b", "t"]},
                {"src": "an2", "dst": "ffn", "anchor": ["b", "t"]},
                {"src": "ffn", "dst": "an3", "anchor": ["b", "t"]},
                {"src": "an3", "dst": "out", "anchor": ["r", "l"]},
            ],
        },
    },
    "mha": {
        "title": "多头注意力", "en": "Multi-Head Attention",
        "shape": "[B,·,512] → [B,·,512]",
        "pro": {
            "one": "把 Q/K/V 分成 8 个头并行做缩放点积注意力，拼接后线性映射，让模型在多个子空间同时关注。",
            "mech": "MultiHead(Q,K,V)=Concat(head₁..head₈)Wᴼ，headᵢ=Attention(QWᵢQ, KWᵢK, VWᵢV)。缩放点积注意力 Attention=Softmax(QKᵀ/√d_k)V，除以 √64=8 防止 softmax 饱和。8 个头在不同子空间学不同关系（语法、指代、语义），d_k=d_v=64，总维度仍为 512。",
            "facts": ["h = 8 头", "d_k = d_v = 64", "÷ √d_k 防梯度消失", "Attention=Softmax(QKᵀ/√d_k)V"],
            "quote": "多头让模型同时从 8 个'视角'看句子，各学不同的依赖关系。",
        },
        "teach": {
            "one": "派 8 个'小侦探'同时给词与词的关系打分，各看一个角度，最后汇总。",
            "mech": "一个词和哪个词最相关？一个侦探可能看不全。派 8 个侦探，各自负责一种关系（主谓、指代、时态…），分别打分这个词该多关注谁，再把 8 份意见拼起来综合。打分方式：把每个词变成'问题'(Q)和'答案'(K)，问题碰答案算出匹配分，分数高的多抄它的内容(V)。",
            "facts": ["8 个'侦探'（头）", "打分=问题×答案", "汇总各角度"],
            "quote": "8 个侦探各盯一种关系，合起来看得最全。",
        },
        "graph": {
            "nodes": [
                {"id": "q", "label": "Q 投影", "en": "×WᵢQ", "x": 20, "y": 40, "w": 130, "h": 70, "color": "#0284c7"},
                {"id": "k", "label": "K 投影", "en": "×WᵢK", "x": 20, "y": 150, "w": 130, "h": 70, "color": "#7c3aed"},
                {"id": "v", "label": "V 投影", "en": "×WᵢV", "x": 20, "y": 260, "w": 130, "h": 70, "color": "#d97706"},
                {"id": "h", "label": "8 个头并行", "en": "SDPA ×8", "x": 190, "y": 130, "w": 150, "h": 100, "color": "#0e7490", "link": "sdpa"},
                {"id": "cat", "label": "拼接", "en": "Concat", "x": 380, "y": 130, "w": 100, "h": 76, "color": "#475569"},
                {"id": "wo", "label": "×Wᴼ", "en": "输出投影", "x": 510, "y": 130, "w": 100, "h": 76, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "q", "dst": "h", "anchor": ["r", "l"]},
                {"src": "k", "dst": "h", "anchor": ["r", "l"]},
                {"src": "v", "dst": "h", "anchor": ["r", "l"]},
                {"src": "h", "dst": "cat", "anchor": ["r", "l"]},
                {"src": "cat", "dst": "wo", "anchor": ["r", "l"]},
            ],
        },
    },
    "sdpa": {
        "title": "缩放点积注意力", "en": "Scaled Dot-Product Attention",
        "shape": "Attention=Softmax(QKᵀ/√d_k)V",
        "pro": {
            "one": "Q 与 K 点积得匹配分，÷√d_k 缩放，softmax 归一化后对 V 加权求和。",
            "mech": "第一步 QKᵀ 得到 [N×N] 匹配矩阵（每词对每个词的相关度）；除以 √64=8 避免点积过大导致 softmax 饱和、梯度消失；softmax 把每行变成和为 1 的权重分布；乘 V 把相关信息加权汇总。可选加掩码（Decoder 用）屏蔽未来位置。",
            "facts": ["QKᵀ 得相关矩阵", "÷√d_k=8 缩放", "Softmax 归一", "对 V 加权求和"],
            "quote": "除以 √d_k 是关键——否则点积过大，softmax 会饱和、梯度消失。",
        },
        "teach": {
            "one": "词与词算'匹配分'，分越高抄对方越多，最后按比例混合出新的理解。",
            "mech": "每个词带一个'问题'(Q)，其他词带'答案'(K)。问题碰答案算出分数（点积），除以 8 让分数别太极端；softmax 把分数变成百分比；最后按百分比把各词的'内容'(V)混合——相关的多抄、无关的少抄。一个词的新含义 = 全句相关词的加权融合。",
            "facts": ["问题×答案=分数", "÷8 防极端", "按比例混合内容"],
            "quote": "相关多抄、无关少抄，一个词的新义=全句加权融合。",
        },
        "graph": {
            "nodes": [
                {"id": "q", "label": "Q", "en": "[N,64]", "x": 20, "y": 60, "w": 90, "h": 64, "color": "#0284c7"},
                {"id": "k", "label": "K", "en": "[N,64]", "x": 20, "y": 190, "w": 90, "h": 64, "color": "#7c3aed"},
                {"id": "dot", "label": "Q·Kᵀ/√64", "en": "[N,N]", "x": 150, "y": 120, "w": 140, "h": 76, "color": "#0e7490"},
                {"id": "sm", "label": "Softmax", "en": "权重", "x": 320, "y": 120, "w": 110, "h": 76, "color": "#d97706"},
                {"id": "v", "label": "V", "en": "[N,64]", "x": 320, "y": 250, "w": 110, "h": 64, "color": "#b45309"},
                {"id": "mul", "label": "×V", "en": "加权", "x": 460, "y": 160, "w": 90, "h": 76, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "q", "dst": "dot", "anchor": ["r", "l"]},
                {"src": "k", "dst": "dot", "anchor": ["r", "l"]},
                {"src": "dot", "dst": "sm", "anchor": ["r", "l"]},
                {"src": "v", "dst": "mul", "anchor": ["r", "b"]},
                {"src": "sm", "dst": "mul", "anchor": ["r", "l"]},
            ],
        },
    },
    "cross_attn": {
        "title": "编码-解码注意力", "en": "Encoder-Decoder (Cross) Attention",
        "shape": "Q←解码器, K,V←编码记忆",
        "pro": {
            "one": "Q 来自解码器，K/V 来自编码器输出，让生成的每个词对齐源句对应位置。",
            "mech": "结构同多头注意力，但 Q 取解码器当前表示、K 和 V 取编码器最终记忆。这样解码器每生成一个词，都能在源句所有位置上算注意力、检索最相关的源信息。这是 Encoder 与 Decoder 唯一的接口，实现对齐。",
            "facts": ["Q=解码器, K/V=编码记忆", "实现源-目标对齐", "唯一跨模块接口"],
            "quote": "生成每个目标词时，回头在源句里'找对应'——这就是 cross-attention。",
        },
        "teach": {
            "one": "生成每个译词时，回头看源句哪部分最相关，对照着写。",
            "mech": "译员写译文的每个词时，会回头瞄一眼原文：当前要表达的意思（Q）去原文（K/V）里找最匹配的片段。比如要译到河岸，就在源句里找到river bank的位置重点参考。这是原文和译文之间的'对照线'。",
            "facts": ["拿译文的意思去查原文", "实现对照/对齐", "逐词参考源句"],
            "quote": "写译文时回头瞄原文找对应——对照线。",
        },
        "graph": None,
    },
    "ffn": {
        "title": "逐位前馈网络", "en": "Position-wise Feed-Forward Network",
        "shape": "FFN(x)=max(0,xW₁+b₁)W₂+b₂",
        "pro": {
            "one": "对每个位置独立做 512→2048→512 的两层全连接，提供非线性变换与信息提炼。",
            "mech": "FFN(x)=ReLU(xW₁+b₁)W₂+b₂，W₁∈ℝ^{512×2048}、W₂∈ℝ^{2048×512}。对每个词位置独立同参数地作用（'逐位'），先把维度升到 2048 做充分非线性变换、再压回 512。注意力负责'词间混合'，FFN 负责'词内加工'，两者互补。",
            "facts": ["d_ff = 2048（4×d_model）", "512→2048→512", "逐位独立同参数", "提供非线性"],
            "quote": "注意力管'词间混合'，FFN 管'词内加工'，缺一不可。",
        },
        "teach": {
            "one": "给每个词单独过一道'消化器'：先把含义放大到 2048 维充分搅拌，再浓缩回 512。",
            "mech": "注意力让词们'互相参考'后，每个词还要自己'消化'。FFN 像一个独立小作坊：先把 512 维含义拉宽到 2048 维（看得更细）、用 ReLU 做非线性提炼，再压回 512。每个词都过同一台机器，但各自独立处理。",
            "facts": ["放大 2048 再压回", "每个词独立过", "负责'消化吸收'"],
            "quote": "互相参考完，还得自己消化——FFN 就是消化器。",
        },
        "graph": None,
    },
    "memory": {
        "title": "编码记忆", "en": "Encoder Output Memory",
        "shape": "[B, N, 512]",
        "pro": {
            "one": "编码器最终输出，作为 K/V 供解码器 cross-attention 查询，承载整句上下文。",
            "mech": "经 6 层编码后，每个源位置都融合了整句信息，形成上下文相关表示。这组向量作为解码器的外部记忆，在 cross-attention 中充当 K 和 V，是源句信息流入解码器的唯一通道。",
            "facts": ["6 层编码的结果", "作 K/V 供查询", "源句信息唯一出口"],
            "quote": "",
        },
        "teach": {
            "one": "读完整句后形成的'理解笔记'，供生成译文时随时查阅。",
            "mech": "编码器读完源句，把理解浓缩成一份'笔记'（每个词一个 512 维向量）。解码器写译文时，靠这份笔记对照原文。它是原文信息流向译文的唯一通道。",
            "facts": ["整句理解的浓缩", "供解码器查阅"],
            "quote": "",
        },
        "graph": None,
    },
    "linear": {
        "title": "输出线性层", "en": "Output Linear",
        "shape": "512 → 词表 V",
        "pro": {
            "one": "把解码器 512 维表示映射到词表大小的 logits，与输入嵌入共享权重。",
            "mech": "线性变换把每个位置的 512 维向量投影到 |V| 维（词表大小），得到每个候选词的得分。论文中该投影矩阵与两个嵌入层共享同一权重矩阵（减少参数、提升泛化），只是输出层再除以 √d_model。",
            "facts": ["512 → |V|", "与嵌入共享权重", "输出词得分"],
            "quote": "",
        },
        "teach": {
            "one": "把 512 维'意思'翻译成'每个候选词的可能性分数'。",
            "mech": "解码器理解了当前该说什么，这一层把 512 维的理解转成词表里每个词的得分——分数越高越可能被选中。",
            "facts": ["理解→候选词得分"],
            "quote": "",
        },
        "graph": None,
    },
    "softmax": {
        "title": "Softmax", "en": "Softmax",
        "shape": "logits → P(next token)",
        "pro": {
            "one": "把 logits 转为概率分布，训练配 label smoothing 0.1，推理取 argmax/beam search。",
            "mech": "Softmax 把词表上的得分归一化为概率。训练时用 label smoothing ε=0.1 防止过自信、提升 BLEU；推理时取最大概率词（贪心）或 beam search 保留多条候选，逐词生成直至 <eos>。",
            "facts": ["得分→概率", "label_smoothing = 0.1", "逐词自回归生成"],
            "quote": "",
        },
        "teach": {
            "one": "把得分变成概率，挑最可能的词写出来，再回头写下一个。",
            "mech": "得分变成概率后，选最可能的一个词作为这一步的输出。写出的词再喂回解码器，作为生成下一个词的输入——如此逐词进行，直到生成结束符。",
            "facts": ["选最可能的词", "写出的词喂回去生成下一个"],
            "quote": "",
        },
        "graph": None,
    },
    "out": {
        "title": "输出概率", "en": "Output Probability / Generated Sequence",
        "shape": "[B, V] → token / 自回归序列",
        "pro": {
            "one": "Softmax 归一化后的下一个词概率分布；经解码策略选出词元并反馈回解码器，直至生成 <eos>。",
            "mech": "解码器每个位置输出词表大小的概率分布 P(y_t | y_{<t}, x)（V 为词表大小）。训练时与右移真值序列计算交叉熵并配合 label_smoothing=0.1；推理时逐步执行 argmax（贪心）或 beam search 选词，将选中 token 拼回目标序列末端并重新送入解码器，遇到 <eos> 或达到最大长度时停止。",
            "facts": ["维度为词表大小 V", "自回归逐词生成", "以 <eos> 为终止信号", "支持贪心 / beam search"],
            "quote": "自回归解码：每生成一个词，就把它作为下一步输入的一部分。",
        },
        "teach": {
            "one": "从候选词概率里挑出当前最该写的一个词，写出来后再接着写下一个，直到句号结束符。",
            "mech": "Softmax 给出一张下一个词候选排行榜，比如I后面 80% 是love。解码策略从榜上挑一个词写下，然后把刚写的词塞回输入队列尾部，让解码器重新算下一个词的概率。一直重复到模型写出 <eos>（结束标记），一句话就翻完了。",
            "facts": ["每次只定下一个词", "新词塞回输入接着写", "遇到 <eos> 就收工"],
            "quote": "一个词一个词往前写，直到写出结束符。",
        },
        "graph": None,
    },
}

# ---- 数据流脚本（token 之旅） ----
FLOW_SCRIPT = [
    {"node": "src", "op": "输入源序列",
     "pro": "读入源语言词 id 序列 [B, N]，如英文句I love NLP。",
     "teach": "一句要翻译的话进来了，先拆成一个个词。"},
    {"node": "src_emb", "op": "嵌入 + 位置编码",
     "pro": "词 id → 512 维向量，×√d_model 后加正弦位置编码。",
     "teach": "给每个词发'身份证'(512维)并盖'座位号'(位置)。"},
    {"node": "enc_stack", "op": "编码 ×6",
     "pro": "6 层 Encoder 逐层提炼，得到上下文相关的记忆表示。",
     "teach": "6 层'阅读理解'，把整句读懂、记成笔记。"},
    {"node": "memory", "op": "生成记忆",
     "pro": "编码器输出 [B,N,512]，作为解码器的 K/V 外部记忆。",
     "teach": "读懂了，浓缩成一份'理解笔记'供后面查阅。"},
    {"node": "tgt_emb", "op": "目标嵌入",
     "activeEdges": [["tgt", "tgt_emb"]],
     "pro": "目标序列右移（开头加 <sos>），同样嵌入 + 位置编码。",
     "teach": "译文开头放个'起始符'，开始逐词写。"},
    {"node": "dec_stack", "op": "解码 ×6",
     "pro": "6 层 Decoder：掩码自注意力 + cross-attention + FFN，逐词生成。",
     "teach": "6 层'写作'：回看已写的 + 对照笔记，逐词写译文。"},
    {"node": "linear", "op": "线性映射",
     "pro": "512 → |V|，得到每个候选词的得分。",
     "teach": "把'理解'翻译成'每个候选词的分数'。"},
    {"node": "softmax", "op": "Softmax",
     "pro": "得分→概率，label_smoothing=0.1，选词生成。",
     "teach": "分数变概率，挑最可能的词。"},
    {"node": "out", "op": "逐词输出",
     "pro": "自回归逐词生成，直至 <eos>，得到目标序列。",
     "teach": "一个词一个词写出来，直到写完整个句子。"},
]

# ---- 论文精读（6 节，双模式） ----
PAPER = [
    {"t": "引言动机", "pro": "RNN 顺序计算难以并行，长距离依赖路径长；已有工作用注意力辅助 RNN，但本文证明**只靠注意力**即可达到 SOTA。Transformer 完全摒弃循环与卷积，训练并行度高、长程依赖路径 O(1)。",
     "teach": "以前的模型（RNN）像逐字朗读，必须等上一个词处理完才能处理下一个，慢且容易忘前面。Transformer 提出：能不能让每个词**同时**看所有词？答案是可以，而且效果更好。"},
    {"t": "总体结构", "pro": "Encoder-Decoder 架构：Encoder 6 层（自注意力+FFN），Decoder 6 层（掩码自注意力+cross-attention+FFN），均带残差与 LayerNorm，d_model=512。",
     "teach": "两台机器接力：**编码器**把源句读懂成笔记，**解码器**对照笔记逐词写出译文。每台机器 6 层。"},
    {"t": "自注意力机制", "pro": "核心是缩放点积注意力 Attention=Softmax(QKᵀ/√d_k)V。Q 是查询、K 是键、V 是值；QKᵀ 算相关度，÷√d_k 防饱和，softmax 后对 V 加权。多头 h=8 让模型并行关注多种关系。",
     "teach": "每个词带个'问题'(Q)去碰别人的'答案'(K)，算出匹配分，分高就多抄对方'内容'(V)。8 个'侦探'(头)各看一种关系，汇总起来。这是全文的心脏。"},
    {"t": "为什么有效", "pro": "① 任意两词一步相连，长程依赖路径 O(1)（RNN 是 O(N)）；② 全并行，训练快；③ 每层计算量 O(N²·d)，当 N<d 时比 RNN 的 O(N·d²) 更省。",
     "teach": "三个好处：① 任意两词直接'对话'，不怕隔得远；② 所有词同时处理，不用排队；③ 句子不太长时算得还更省。"},
    {"t": "实验结果", "pro": "WMT14 英德 28.4 BLEU（base）/ 41.8（big），超当时最佳 2+ BLEU；英法 38.1/41.0。base 模型仅用 8×P100 训练 3.5 天，性价比极高。",
     "teach": "翻译质量超过当时所有模型，而且训练只用了几天、几块显卡——又快又好。"},
    {"t": "结论影响", "pro": "证明纯注意力足以建模序列，开启了 Transformer 时代。后续 BERT、GPT、ViT 等全部建立在其上，成为现代深度学习的统一架构。",
     "teach": "这篇 2017 年的论文几乎定义了之后整个 AI：BERT、GPT、各种大模型，全都是它的'后代'。"},
]

ARCH = {
    "meta": META, "nodes": NODES, "edges": EDGES,
    "modules": MODULES, "flow": FLOW_SCRIPT, "paper": PAPER,
}
