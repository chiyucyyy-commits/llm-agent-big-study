# -*- coding: utf-8 -*-
# CLIP 工作站 — Radford et al. 2021 "Learning Transferable Visual Models From Natural Language Supervision (arXiv:2103.00020)

META = {
    "name": "CLIP",
    "en": "Contrastive Language-Image Pre-training",
    "paper": "Radford et al. · ICML 2021 · arXiv:2103.00020",
    "theme": "双塔编码 · 对比学习 · 零样本视觉识别",
    "summary_pro": "在 4 亿对互联网图文数据上对比学习：分别用图像编码器（ViT-L/14 或 ResNet-50 等）和文本编码器（Transformer）将成对样本映射到共享嵌入空间并 L2 归一化，最大化 N 对正样本余弦相似度、最小化 N²−N 对负样本相似度（对称 InfoNCE 损失，可学习温度 τ）。",
    "summary_teach": "让图和它的说明文字在派对上相认，跟别人的说明文字保持距离——一个看图、一个读字，各练一双把内容翻译成同一套坐标的眼睛。练成后给它 10 张图 + 10 段描述，它不用额外训练就能自动配对，甚至能认出没专门教过的物体类别。",
}

NODES = [
    {"id": "img", "label": "图像批次 N×图", "en": "Image Batch [I_1..I_N]", "shape": "[N, 3, H, W]，如 N=32,768",
     "x": 20, "y": 55, "w": 155, "h": 100, "color": "#334155", "kind": "io"},
    {"id": "ienc", "label": "图像编码器", "en": "Image Encoder (ViT / ResNet)", "shape": "[N, 3, H, W] → [N, d_f]",
     "x": 230, "y": 45, "w": 210, "h": 120, "color": "#1d4ed8", "kind": "enc"},
    {"id": "iemb", "label": "图像嵌入投影+L2", "en": "Linear Proj + L2 Norm", "shape": "I_e ∈ ℝ^{N×d}，‖I_e[i]‖₂=1",
     "x": 495, "y": 55, "w": 175, "h": 100, "color": "#0369a1", "kind": "mid"},
    {"id": "txt", "label": "文本描述批次 N×句", "en": "Text Batch [T_1..T_N]", "shape": "token IDs [N, 77]",
     "x": 20, "y": 325, "w": 155, "h": 100, "color": "#334155", "kind": "io"},
    {"id": "tenc", "label": "文本编码器", "en": "Text Encoder (Transformer)", "shape": "[N, 77] → [N, d_f]（取 EOS 位）",
     "x": 230, "y": 315, "w": 210, "h": 120, "color": "#0284c7", "kind": "enc"},
    {"id": "temb", "label": "文本嵌入投影+L2", "en": "Linear Proj + L2 Norm", "shape": "T_e ∈ ℝ^{N×d}，‖T_e[j]‖₂=1",
     "x": 495, "y": 325, "w": 175, "h": 100, "color": "#0e7490", "kind": "mid"},
    {"id": "sim", "label": "余弦相似度矩阵", "en": "S = (I_e @ T_e^T) · exp(τ_inv)", "shape": "N×N 矩阵，对角线 N 个正样本",
     "x": 735, "y": 190, "w": 200, "h": 120, "color": "#d97706", "kind": "mid", "badge": "可学习温度"},
    {"id": "closs", "label": "对称对比损失", "en": "Symmetric InfoNCE Loss", "shape": "L = ½ (L_i→t + L_t→i)",
     "x": 1000, "y": 190, "w": 185, "h": 120, "color": "#16a34a", "kind": "dec"},
]

EDGES = [
    {"src": "img", "dst": "ienc", "label": "原始图像", "anchor": ["r", "l"]},
    {"src": "ienc", "dst": "iemb", "label": "视觉特征", "anchor": ["r", "l"]},
    {"src": "txt", "dst": "tenc", "label": "配对文本", "anchor": ["r", "l"]},
    {"src": "tenc", "dst": "temb", "label": "语言特征", "anchor": ["r", "l"]},
    {"src": "iemb", "dst": "sim", "label": "单位向量行", "anchor": ["r", "l"]},
    {"src": "temb", "dst": "sim", "label": "单位向量行", "anchor": ["r", "l"]},
    {"src": "sim", "dst": "closs", "label": "logits 矩阵", "anchor": ["r", "l"]},
]

MODULES = {
    "img": {
        "title": "图像批次", "en": "Training Image Batch (N Images)",
        "shape": "[N, 3, 224, 224]（训练随机裁剪增强后尺寸）",
        "pro": {
            "one": "一个 batch 包含 N 张图像（原论文最大 batch N=32,768），每张图天然对应一段人工写的 alt-text / 网页文本描述。",
            "mech": "CLIP 自建数据集 WIT（WebImageText）包含 4 亿（400M）对图像与文本对，收集自互联网且过滤条件为：图片对应的 alt-text 文本必须包含英文词典（含 Wikipedia 标题、i18n 等扩展）中的词，以压制纯人名/乱码 alt-text 噪声。预训练不做人工类别标注，完全依赖网页原生图文配对。",
            "facts": ["WIT 4 亿图文对", "原生 alt-text 作监督", "大 batch N=32,768", "无人工类别标签"],
            "quote": "互联网上海量的图和它的说明文字，本身就是不要钱的老师。",
        },
        "teach": {
            "one": "一批照片，每张后面都带着网上原本配的那句话。",
            "mech": "以前训练识图模型得雇人对着几千个类别标签一张张点鼠标打标签（像 ImageNet 那样），又贵又死板。CLIP 直接从网上扒了 4 亿组图 + 网页说明文字，比如一张柴犬照片配字我家柴柴今天不想去散步，不用人额外标注。",
            "facts": ["4 亿对网上现成图文", "不用人打标签", "文字更丰富多样"],
            "quote": "把互联网当课本，图和字天然就是一对同桌。",
        },
        "graph": None,
    },
    "ienc": {
        "title": "图像编码器（双塔之一）", "en": "Image Encoder Tower",
        "shape": "支持 ResNet（改进版）或 ViT（ViT-B/32, ViT-B/16, ViT-L/14, ViT-L/14@336px）",
        "pro": {
            "one": "将图像编码为固定长度特征向量 f_i ∈ ℝ^{d_f}；原论文实验了 5 个 ResNet 变体与 3 个 ViT 规模，最终最大 ViT-L/14@336px 表现最佳。",
            "mech": "ResNet 版对 ResNet-50 做了三处修改：使用注意力池化（Attentional Pooling / 基于单层 Transformer decoder 查询全局特征替代全局平均池化）、resnet stem 换为 3 层卷积（类似 ResNet-D）、宽度放大。ViT 版直接沿用 ViT：把图切 Patch 加 [CLS] token 过 Transformer Encoder，取 [CLS] 输出或最后归一化表示。原论文对比发现 ViT 相比 ResNet 同等计算量效率提升约 3 倍。",
            "facts": ["ResNet 与 ViT 两种骨干", "ResNet 用注意力池化替代 GAP", "ViT 取 [CLS] 全局特征", "最大 ViT-L/14 最优"],
            "quote": "图像编码器的唯一任务，是把一张图浓缩成一句『视觉暗号』。",
        },
        "teach": {
            "one": "看图的那位翻译官，把一张花花绿绿的图片压成一串固定长度的数字向量。",
            "mech": "它可以用卷积网络 ResNet（一层层滤出纹理和部件），也可以用 ViT（把图切成小块当词看）。论文比了一圈发现：同样费多少算力，用 ViT 切块看图比传统卷积网络学得更快更好，大约省 3 倍算力。",
            "facts": ["把图片翻译成向量", "ViT 比 ResNet 更高效", "只输出向量不做分类"],
            "quote": "看图高手不写小作文，只给每幅图递一张暗号卡。",
        },
        "graph": {
            "nodes": [
                {"id": "im", "label": "224×224 图像", "en": "RGB", "x": 20, "y": 115, "w": 130, "h": 70, "color": "#334155"},
                {"id": "patch", "label": "切 Patch 16×16", "en": "196 个图像块", "x": 190, "y": 115, "w": 150, "h": 70, "color": "#1d4ed8"},
                {"id": "pemb", "label": "线性投影 + 位置", "en": "Patch Emb + Pos + [CLS]", "x": 385, "y": 115, "w": 175, "h": 70, "color": "#0369a1"},
                {"id": "vit", "label": "Transformer Encoder", "en": "12 / 24 层自注意力", "x": 605, "y": 115, "w": 180, "h": 70, "color": "#0284c7"},
                {"id": "cls", "label": "取 [CLS] 特征", "en": "全局视觉表示 f_i", "x": 830, "y": 115, "w": 155, "h": 70, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "im", "dst": "patch", "anchor": ["r", "l"]},
                {"src": "patch", "dst": "pemb", "anchor": ["r", "l"]},
                {"src": "pemb", "dst": "vit", "anchor": ["r", "l"]},
                {"src": "vit", "dst": "cls", "anchor": ["r", "l"]},
            ],
        },
    },
    "iemb": {
        "title": "图像嵌入线性投影与 L2 归一化", "en": "Multimodal Projection & L2 Normalization",
        "shape": "I_e[i] = W_i f_i / ‖W_i f_i‖₂，I_e ∈ ℝ^{N×d}",
        "pro": {
            "one": "用一个无偏置线性投影矩阵 W_i ∈ ℝ^{d_f×d} 把图像特征从编码器维度映射到跨模态共享维度 d（如 768），再做 L2 归一化成单位向量。",
            "mech": "图像编码器输出的维度 d_f 与文本编码器内部维度不同（例如 ViT-L/14 的 d_f=768，ResNet-50 的 d_f=2048，而共享多模态空间维 d 通过实验设置），线性投影层完成对齐到统一维度 d。L2 归一化使后续内积退化为纯余弦相似度 cos θ ∈ [-1, 1]，消除向量长度差异干扰，只关心方向夹角。线性投影而非非线性 MLP 在实验上与两层 MLP 效果相当或更好。",
            "facts": ["无偏置 Linear 投影", "L2 归一化为单位球面点", "内积 = 余弦相似度", "统一嵌入维度 d"],
            "quote": "先归一化到同一个单位球面上，两个世界的距离才好直接比较。",
        },
        "teach": {
            "one": "把图像暗号压成规定长度的箭头，再把箭头统一拉成一样长（长度都是 1）。",
            "mech": "有的图向量长、有的短，直接算内积会被长短骗到。把每个向量除以它自己的长度（L2 归一化），所有箭头尖端就都落在同一个半径为 1 的大圆球面上，这时候看两个箭头夹角多大，就知道图和话有多配。",
            "facts": ["变换到同一维度", "向量长度统一拉成 1", "只比方向不看长短"],
            "quote": "拉到同一个球场，才能公平比角度。",
        },
        "graph": None,
    },
    "txt": {
        "title": "文本描述批次", "en": "Paired Natural Language Captions",
        "shape": "token IDs [N, 77]，上下文长度 77，以 [SOT] 和 [EOT] 包裹",
        "pro": {
            "one": "与 N 张图像一一配对的原生文本描述，分词后包上 StartOfText / EndOfText 标记，最大上下文长度 77。",
            "mech": "文本侧采用字节对编码（Byte-level BPE），上下文长度限制为 77 个 token（远短于语言模型的 1024/2048，大幅节省显存，因为自注意力开销随长度平方增长）。批次内的配对关系非常重要：只有索引 (i, i) 位置的 (图 i, 文 i) 是正样本对，其它索引组合全部视为负样本（即 batch 内同图异文互斥假设）。",
            "facts": ["上下文窗口 77 tokens", "BPE 分词 + [SOT]/[EOT]", "对角线配对为唯一正例", "批次内互为负样本"],
            "quote": "一个 batch 里只有主对角线上的那对图文是天生一对。",
        },
        "teach": {
            "one": "每张照片旁边那句说明文字，切成词片后最长截到 77 个词片。",
            "mech": "一段说明文字不会太长，77 个词片对一句话绰绰有余，还能省显卡。注意训练时我们把 N 张图和 N 句话摆成两排，第 1 张图只跟第 1 句话是真爱，跟第 2 句话就是假情侣，模型必须学会把真爱排到第一名。",
            "facts": ["一句描述配一张图", "最长 77 个词片", "第 i 句配第 i 张图"],
            "quote": "N 对新人站两排，只有同号的那位才是配对对象。",
        },
        "graph": None,
    },
    "tenc": {
        "title": "文本编码器（双塔之二）", "en": "Text Encoder Tower (Masked Self-Attention Transformer)",
        "shape": "12 层 Transformer，d_model=512（基础文本塔），8 头，宽 63M 参数；大模型版本同步放大",
        "pro": {
            "one": "使用带因果掩码的 Transformer 编码文本序列，取最后一个 [EOT] 位置的隐状态经 LayerNorm 作为句子特征 f_t。",
            "mech": "文本编码器基于 GPT-2 改造的解码器式 Transformer（原论文基础文本塔 12 层、宽度 512、8 注意力头、63M 参数）。由于句末 [EOT] token 可以看到前面所有词（因果掩码允许向左看），它的最后一层隐状态正好汇总了整句语义。L2 归一化前同样经过一个无偏置线性投影映射到共享维度 d。注意：文本塔是单向注意力，但不影响把整句压成一个向量。",
            "facts": ["12 层因果掩码 Transformer", "取 [EOT] 末位置隐状态", "上下文长 77", "单向注意力汇总整句"],
            "quote": "句末的 [EOT] 看完了全句，正好替整句话代言。",
        },
        "teach": {
            "one": "读文字的那位翻译官，读完一整句后把最后一个标点的想法抽出来当句子意思。",
            "mech": "它跟 GPT 很像，只往后看（因果掩码）。句子最后一个结束标记 [EOT] 排在最尾巴，所以它把前面所有词都看了一遍，用它的向量来代表这句话最合适。",
            "facts": ["Transformer 读句子", "最后一个位置总结全句", "输出句子特征向量"],
            "quote": "话都说完了，最后一个字自然最懂整句话。",
        },
        "graph": {
            "nodes": [
                {"id": "ids", "label": "Token IDs [SOT..EOT]", "en": "长度 ≤ 77", "x": 20, "y": 115, "w": 175, "h": 70, "color": "#334155"},
                {"id": "emb", "label": "Token + Pos Emb", "en": "嵌入层", "x": 240, "y": 115, "w": 155, "h": 70, "color": "#0284c7"},
                {"id": "tr", "label": "12× Transformer Block", "en": "Masked Self-Attention", "x": 440, "y": 115, "w": 195, "h": 70, "color": "#1d4ed8"},
                {"id": "ln", "label": "LayerNorm", "en": "取 [EOT] 位置", "x": 680, "y": 115, "w": 130, "h": 70, "color": "#64748b"},
                {"id": "out", "label": "文本特征 f_t", "en": "整句向量", "x": 855, "y": 115, "w": 140, "h": 70, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "ids", "dst": "emb", "anchor": ["r", "l"]},
                {"src": "emb", "dst": "tr", "anchor": ["r", "l"]},
                {"src": "tr", "dst": "ln", "anchor": ["r", "l"]},
                {"src": "ln", "dst": "out", "anchor": ["r", "l"]},
            ],
        },
    },
    "temb": {
        "title": "文本嵌入线性投影与 L2 归一化", "en": "Text Projection & L2 Normalization",
        "shape": "T_e[j] = W_t f_t / ‖W_t f_t‖₂，T_e ∈ ℝ^{N×d}",
        "pro": {
            "one": "文本特征经线性矩阵 W_t 投影到共享维度 d 并 L2 归一化，与图像嵌入处在同一个 d 维单位超球面上。",
            "mech": "W_i 和 W_t 是两个独立的线性投影矩阵，参数互不共享（因为图和文本的原始特征分布不同），但它们的目标空间维度 d 完全一致。经过归一化后，任意图文对的余弦相似度可写为 I_e[i] · T_e[j]^T = cos(θ_{ij})。推理做零样本分类时，正是用图像编码器直接产出 I_e，而用文本编码器离线编码所有候选类别的描述文本生成 T_e。",
            "facts": ["独立投影矩阵 W_t", "同一共享维度 d", "单位超球面上的向量", "与图像嵌入直接点积"],
            "quote": "两位翻译官用两套翻译规则，但最后都翻译成同一种世界语。",
        },
        "teach": {
            "one": "把文字暗号也变成同一个球面上、长度都是 1 的箭头。",
            "mech": "图像那边用图像的变换规则，文字这边用文字自己的变换规则（两个矩阵各学各的），但最后都要翻译成同一个维度、长度都是 1 的向量。这样图箭头指着哪个方向，意思相近的话箭头也就指着那个方向。",
            "facts": ["两个投影矩阵独立", "变换到同一空间", "方向越近意思越像"],
            "quote": "图有图的说法，话有话的说法，到了球面上说的是同一种话。",
        },
        "graph": None,
    },
    "sim": {
        "title": "余弦相似度 logits 矩阵", "en": "Cosine Similarity Logits Matrix with Temperature",
        "shape": "S_{ij} = (I_e[i] · T_e[j]) / τ 或记作 (I_e · T_e^T) × exp(t)",
        "pro": {
            "one": "计算 N×N 余弦相似度矩阵并乘以可学习的缩放因子 exp(t_inv)（原论文代码将 logit_scale 初始化为 ln(1/0.07)≈2.659，即温度 τ≈0.07，并约束不超过 100）。",
            "mech": "矩阵主对角线元素 S_{ii} 是真实配对的图文相似度，其余元素 S_{ij} (i≠j) 是非配对组合。原论文初始 τ=0.07（来自 SimCLR 经验），并设置可学习的 logit scale 参数让模型在训练中自动调整分布锐度：τ 越小，logits 被放大得越大，Softmax 越集中在最高分样本上（硬匹配，梯度聚焦难负例），但太小会导致训练初期不稳定；因此代码中对最大值做了 clamp 限制（logit_scale ≤ 100 即 τ ≥ 0.01）。",
            "facts": ["主对角线 N 个正样本", "其余 N²−N 个负样本", "温度 τ 初始 0.07", "logit_scale 可学习且有上限"],
            "quote": "温度调低，模型就只盯着最像的那几个对手死磕；温度调高，则雨露均沾。",
        },
        "teach": {
            "one": "画一张 N 行 N 列的配对打分表，行是图、列是话，表格对角线上才是正确答案。",
            "mech": "第 3 行第 3 列填的是第 3 张图和第 3 句话有多配，其它格子填第 3 张图配别的话有多像。最后再给整张表乘一个放大镜倍数（温度倒数）：放大镜越厉害，对角线上的正确答案就必须比旁边格子高出一大截才能过关。",
            "facts": ["N×N 打分表格", "对角线是真配对", "放大镜倍数决定要求多严格"],
            "quote": "N 个考生坐一排，模型必须一眼把自己的那位认出来。",
        },
        "graph": None,
    },
    "closs": {
        "title": "对称 InfoNCE 对比损失", "en": "Symmetric Cross-Entropy Loss over Image-to-Text and Text-to-Image",
        "shape": "L = −½ · 1/N [ Σ_i log (exp S_{ii}/Σ_k exp S_{ik}) + Σ_i log (exp S_{ii}/Σ_k exp S_{ki}) ]",
        "pro": {
            "one": "分别沿矩阵行（给图找正确文本）和列（给文本找正确图像）算交叉熵损失，取平均；梯度同时更新两个编码器、两个投影矩阵和温度参数。",
            "mech": "I→T 方向：对每一行 i 做 Softmax，使对角线元素 S_{ii} 概率最大；T→I 方向：对每一列 i 做 Softmax，同样使对角线元素概率最大。对称设计保证了双向检索（以图搜文、以文搜图）都对齐良好。训练 32 个 epoch 后，CLIP 学会了强大的开放词汇视觉表示：推理时给定任意类别名（如 'a photo of a {label}'），离线编码为文本向量集合，在线编码测试图，直接取余弦相似度最高的类别即为预测结果——零样本（Zero-Shot）分类无需在目标数据集上训练一个样本，在 ImageNet 上零样本准确率即达 76.2%，比肩在 ImageNet 128 万张人工标注图上监督训练的 ResNet-50。",
            "facts": ["行交叉熵 + 列交叉熵取均值", "双向检索都能用", "ImageNet Zero-Shot Top-1 76.2%", "提示词模板 'a photo of a {}'"],
            "quote": "最好的分类器，是在 4 亿张图片里学会的『看图识字』本身。",
        },
        "teach": {
            "one": "既考看图找句子又考看句子找图，两场考试的成绩取平均当错题分。",
            "mech": "每场考试都是一道 N 选 1 选择题：N 句话里只有一句配这张图，排错了位置就扣分改参数。练完 4 亿道题后神奇的事情发生了：就算考试给你个从没见过的物体（比如一种冷门动物），你只要把动物名字写成一张 {名字} 的照片让它读一遍，再让它看图找最像的描述，它自己就能蒙对——这就是零样本识别。",
            "facts": ["双向选择题都算分", "不用专门教就能认新类别", "ImageNet 不训练也考 76.2%"],
            "quote": "学的是看图和懂话的本事，不是背那一千个标准答案。",
        },
        "graph": {
            "nodes": [
                {"id": "s", "label": "N×N logits S", "en": "相似度矩阵", "x": 20, "y": 120, "w": 130, "h": 70, "color": "#d97706"},
                {"id": "row", "label": "按行 Softmax", "en": "图 → 文 (I→T)", "x": 210, "y": 30, "w": 170, "h": 70, "color": "#0369a1"},
                {"id": "col", "label": "按列 Softmax", "en": "文 → 图 (T→I)", "x": 210, "y": 210, "w": 170, "h": 70, "color": "#0284c7"},
                {"id": "ce1", "label": "对角线 CrossEntropy", "en": "L_i→t", "x": 435, "y": 30, "w": 180, "h": 70, "color": "#1d4ed8"},
                {"id": "ce2", "label": "对角线 CrossEntropy", "en": "L_t→i", "x": 435, "y": 210, "w": 180, "h": 70, "color": "#1e40af"},
                {"id": "avg", "label": "均值 ½(L1+L2)", "en": "反向传播", "x": 675, "y": 120, "w": 155, "h": 70, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "s", "dst": "row", "anchor": ["r", "l"]},
                {"src": "s", "dst": "col", "anchor": ["r", "l"]},
                {"src": "row", "dst": "ce1", "anchor": ["r", "l"]},
                {"src": "col", "dst": "ce2", "anchor": ["r", "l"]},
                {"src": "ce1", "dst": "avg", "anchor": ["r", "l"]},
                {"src": "ce2", "dst": "avg", "anchor": ["r", "l"]},
            ],
        },
    },
}

FLOW = [
    {"node": "img", "tag": "Step 1a · 图像流", "op": "读取配对图像批次", "dims": "[N, 3, 224, 224]",
     "pro": "从 WIT 取一个 batch 的 N 张图像，做随机缩放裁剪等数据增强。",
     "teach": "拿出 N 张照片，每张都是接下来要认的一对。"},
    {"node": "ienc", "tag": "Step 2a · 视觉编码", "op": "图像编码器提特征", "dims": "→ [N, d_f]",
     "pro": "ViT 或 ResNet 前向计算图像特征，不经分类层（CLIP 没有固定类别分类层）。",
     "teach": "看图翻译官把每张图压成一串视觉特征。"},
    {"node": "iemb", "tag": "Step 3a · 球面投影", "op": "线性投影 + L2 归一化", "dims": "→ [N, d]，‖I_e[i]‖=1",
     "pro": "投影到共享嵌入维度并归一化为单位向量。",
     "teach": "把视觉特征搬到公共圆球上，箭头长度统一。"},
    {"node": "txt", "tag": "Step 1b · 文本流", "op": "读取配对文本批次", "dims": "[N, 77]",
     "pro": "取同一 batch 中每张图对应的 alt-text 描述并分词编码。",
     "teach": "同时拿出这 N 张照片各自对应的说明文字。"},
    {"node": "tenc", "tag": "Step 2b · 文本编码", "op": "文本编码器提取句向量", "dims": "[N, 77] → [N, d_f_t]",
     "pro": "因果掩码 Transformer 编码文本，取 [EOT] 位置经 LayerNorm 的特征。",
     "teach": "读话翻译官读完每句话，取出末尾位置的总结。"},
    {"node": "temb", "tag": "Step 3b · 球面投影", "op": "线性投影 + L2 归一化", "dims": "→ [N, d]，‖T_e[j]‖=1",
     "pro": "文本特征投影到同一共享维度 d 并做 L2 归一化。",
     "teach": "把文字特征也搬到同一个公共圆球上。"},
    {"node": "sim", "tag": "Step 4 · 跨模态配对", "op": "矩阵乘法算 N×N 相似度", "dims": "[N,d]×[d,N] → [N,N]",
     "activeEdges": [["iemb", "sim"], ["temb", "sim"]],
     "pro": "I_e @ T_e^T 一次矩阵乘法同时算出全部 N² 对图文余弦相似度，再乘可学习温度缩放 exp(logit_scale)。",
     "teach": "一次大矩阵乘法，把 N 张图和 N 句话的两两搭配分数全算出来。"},
    {"node": "closs", "tag": "Step 5 · 对比优化", "op": "对称交叉熵损失反传", "dims": "标量 Loss",
     "pro": "行 Softmax 与列 Softmax 的对角线交叉熵均值作为总损失，推动配对向量靠近、非配对远离，支持零样本迁移与图文检索。",
     "teach": "让对角线上的真配对分数越来越高、其它格子越来越低，练成后不改参数也能认新东西！"},
]

PAPER = {
    "title": "CLIP 论文精读：用自然语言监督打开视觉新世界",
    "sections": [
        {"title": "1. 核心动机：摆脱固定类别标签的监督瓶颈",
         "pro": "传统监督视觉模型（如 ResNet 在 ImageNet 上训练）局限于预先定义好的封闭类别集合（1,000 类），要新增一个类别必须收集标注数据重新训练分类层。自然语言天然是开放词汇且表达能力远强于离散标签。同期工作（如 VirTex、ICMLM、ConVIRT）尝试用 Transformer 预测完整图像描述文本，但逐 token 生成目标计算代价高。作者发现：对比学习（只判断图文配不配，不要求逐字生成）的效率比预测式文本生成高出一个数量级以上。",
         "teach": "以前教电脑认东西像给它背一本 1000 页字典，字典上没有的动物它就永远不认识。作者想：既然人看到猫能直接说出猫这个字，为啥不让模型直接学图和文字的关系？而且不比谁写作文写得好（生成描述），只考这两句和这张图是不是一对，批卷快太多了。"},
        {"title": "2. 数据规模与筛选：WIT 4 亿图文对",
         "pro": "现有公开数据如 MS-COCO（约 10 万图）和 Visual Genome（约 10.8 万图）质量高但规模太小；YFCC100M（1 亿图）只有 1400 万图带自然语言描述且过滤严格后剩不多。为此作者构建 WIT（WebImageText）数据集：抓取互联网公开网页中的图像及对应 alt-text 文本，要求 alt-text 的某个词或短语出现在标准词表（或英文 Wikipedia 标题/i18n 名称集合）中，构建 4 亿对图文数据。数据分布更接近真实自然分布，但长尾类别仍少。",
         "teach": "训练要 4 亿对，一般的公开图库只有十几万张，根本塞不饱牙缝。所以 OpenAI 干脆自己从网上扒了 4 亿张图和它们旁边的说明文字，稍微筛掉那些纯乱码没人话的 alt-text 就开始训练。"},
        {"title": "3. 对比目标与训练超参",
         "pro": "给定 batch 内 N 对图文，损失为 InfoNCE 的对称变体（见 sim/closs 模块公式）。温度参数 τ 作为 logit scale（exp(s)，初始 s=ln(1/0.07)，训练中学习且 max s ≤ ln(100)）可学习。训练 32 个 epoch：采用 AdamW 优化器、余弦退火学习率日程与前几千步线性 warmup，配合混合精度训练。最大 batch 达 32,768（ViT-L/14 训练使用 256 张 GPU，ResNet-50 版本用 592 张 V100）；分布式训练中负样本来自全部 GPU 拼接后的嵌入矩阵（跨卡汇总 K/V 向量，梯度无需回传其它卡的嵌入副本）。为在 32,768 大批次下节省显存，还使用了梯度检查点（Gradient Checkpointing）、分片输入嵌入等显存优化手段。",
         "teach": "CLIP 一个秘诀是人多力量大：每一张图不光要跟它同一张显卡上的话比，还要跟全世界几百张显卡上的几万句话一起比（跨卡汇总向量）。对手越多（负样本越多），模型眼神就得越毒，学出来就越准。"},
        {"title": "4. 零样本迁移机制与 Prompt 模板工程",
         "pro": "推理流程：(1) 离线用文本编码器编码 K 个类别提示（如 1000 个 ImageNet 类别），得到 T_1..T_K；(2) 编码待测图像得 I_e；(3) 计算 softmax(cos(I_e, T_k)·exp(s)) 并 argmax 输出类别。作者发现直接用裸类别名（如 'crab'）会有多义性（动物螃蟹还是游戏螃蟹？），采用提示模板 'a photo of a {label}.' 可显著提升 ImageNet 零样本表现；对 80 个手工构造的上下文模板（ensemble prompt templates，如 'a photo of a large {label}.'）做文本嵌入平均（集成）还能再提升约 5 个百分点。",
         "teach": "零样本怎么玩？考螃蟹时，别光写一个螃蟹俩字，而是写一句完整的一张螃蟹的照片，因为训练时网上图旁边的字都是完整句子，不是孤零零一个词！再把它换个 80 种说法（比如一只大螃蟹的照片）一起投票，分数还能再涨 5 个点。"},
        {"title": "5. 核心实验结果与泛化鲁棒性",
         "pro": "最大模型 ViT-L/14@336px 在 ImageNet 零样本 Top-1 达 76.2%（5-shot 线性探针或全监督微调后超 95%），零样本水平追平在完整 ImageNet 上训练的原始 ResNet-50，且在跨数据集分布外泛化（Distribution Shift）上大幅领先：如在 ImageNet-R、ImageNet-Sketch、ObjectNet、ImageNetV2 等测试集上，传统监督 ResNet 性能暴跌，CLIP 下降幅度小得多。在 27 个数据集迁移评测中，零样本 CLIP 在 16 个数据集上超过有监督的 ResNet-50 线性探针，在细粒度任务（如 Flowers102、Stanford Cars）或抽象计数任务上则表现较弱。",
         "teach": "成绩单亮瞎眼：完全没在 ImageNet 上做过一次作业（零样本），考试就跟正规学了 128 万张图的 ResNet-50 打平（76.2%）！更厉害的是换个画风、画成素描或者换背景，老模型立刻晕菜，CLIP 却很淡定。不过让它数图里有几个苹果（细粒度计数），它还是会挠头。"},
        {"title": "6. 局限性与对后续生态的影响",
         "pro": "局限：对抽象推理与精确计数能力有限；文本上下文窗口仅 77 token；负样本仅来自 batch 内，存在假负例（false negatives，不同句子描述相似概念）问题；数据来自互联网存在社会偏见与社会公平性问题；零样本性能远低于监督上限在特定领域（如医学影像、遥感细分类）。影响：CLIP 成为现代多模态基础设施——Stable Diffusion 的文本编码器直接使用冻结的 CLIP ViT-L/14 文本塔；LLaVA 等视觉语言大模型用 CLIP ViT-L 做视觉编码器再接 LLM 投影层；BLIP/BLIP-2、SigLIP（改用 sigmoid 逐对损失去除全局 Softmax 归一化）在其基础上持续演进。",
         "teach": "CLIP 后来的影响力超乎想象：Stable Diffusion 之所以能听懂你说想要什么图，靠的就是 CLIP 的文本理解底座；现在那些能看图聊天的多模态大模型，眼睛也大多是一只冻结的 CLIP 眼睛。可以说它把视觉和语言真正拧成了一股绳。"},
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
