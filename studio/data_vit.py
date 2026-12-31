# -*- coding: utf-8 -*-
# ViT — Dosovitskiy et al. 2020 "An Image is Worth 16x16 Words (arXiv:2010.11929)
# 关键数字：ViT-B/16: 12层, d=768, 12头, MLP=3072, patch 16×16, ~86M 参数
# 结论：大数据(JFT-300M)预训练下，纯 Transformer 超越 CNN，且计算更省

META = {
    "name": "ViT", "en": "Vision Transformer",
    "paper": "Dosovitskiy et al. 2020 · arXiv:2010.11929",
    "theme": "纯 Transformer 做视觉",
    "summary_pro": "把图像切成 16×16 patch 当作 token 序列，用标准 Transformer 编码器做分类，大数据预训练下超越 CNN。",
    "summary_teach": "把图片切成 16×16 的小方块当'单词'，用处理句子的 Transformer 直接'读图'——视觉也能像语言一样处理。",
}

# ---- 主架构图（横向：切patch→嵌入→编码器→分类） ----
NODES = [
    {"id": "input", "label": "输入图像", "en": "224×224×3", "shape": "224×224×3",
     "x": 20, "y": 80, "w": 120, "h": 90, "color": "#334155", "kind": "io"},
    {"id": "patch", "label": "切分 Patch", "en": "16×16 网格", "shape": "196 patches",
     "x": 170, "y": 70, "w": 150, "h": 110, "color": "#0e7490", "kind": "stage",
     "badge": "14×14=196"},
    {"id": "embed", "label": "线性嵌入 + 位置编码", "en": "+ [class] token", "shape": "197×768",
     "x": 350, "y": 70, "w": 190, "h": 110, "color": "#0369a1", "kind": "stage",
     "badge": "+1 class token"},
    {"id": "encoder", "label": "Transformer 编码器 ×12", "en": "MSA + MLP", "shape": "197×768",
     "x": 570, "y": 50, "w": 220, "h": 150, "color": "#0284c7", "kind": "stage",
     "badge": "L = 12 层"},
    {"id": "cls", "label": "取 [class] token", "en": "第 0 位", "shape": "768",
     "x": 830, "y": 80, "w": 160, "h": 90, "color": "#7c3aed", "kind": "mid"},
    {"id": "head", "label": "分类头 MLP", "en": "MLP Head", "shape": "1000 类",
     "x": 1020, "y": 80, "w": 150, "h": 90, "color": "#16a34a", "kind": "dec"},
    {"id": "out", "label": "类别概率", "en": "Softmax", "shape": "分类结果",
     "x": 1020, "y": 250, "w": 150, "h": 90, "color": "#9f1239", "kind": "io"},
]

EDGES = [
    {"src": "input", "dst": "patch", "anchor": ["r", "l"]},
    {"src": "patch", "dst": "embed", "anchor": ["r", "l"]},
    {"src": "embed", "dst": "encoder", "anchor": ["r", "l"]},
    {"src": "encoder", "dst": "cls", "anchor": ["r", "l"]},
    {"src": "cls", "dst": "head", "anchor": ["r", "l"]},
    {"src": "head", "dst": "out", "anchor": ["b", "t"]},
]

MODULES = {
    "input": {
        "title": "输入图像", "en": "Input Image (RGB)",
        "shape": "224×224×3",
        "pro": {
            "one": "标准化后的二维 RGB 图像，经 reshape 后切分为固定大小的 16×16 patch 序列。",
            "mech": "输入图像 x∈ℝ^{H×W×3}（标准配置 H=W=224）在进入 ViT 时被重塑为 N 个展平的图像块：N = HW / P² = 224² / 16² = 196，每个 patch 的维度为 P²·3 = 768。随后由共享线性投影层映射到 D=768 的隐空间。",
            "facts": ["形状 [B,3,224,224]", "切分为 196 个 16×16 patch", "每块展平为 768 维"],
            "quote": "把图像变成一串 16×16 像素块，Transformer 就能直接处理。",
        },
        "teach": {
            "one": "一张 224×224 的彩色图片，接下来要被剪成 196 个小纸块。",
            "mech": "这张照片由红绿蓝三色像素组成，大小是 224×224。ViT 不按行按列慢慢看，而是像剪刀裁纸一样，把它整整齐齐剪成 14 行 14 列共 196 个小方块，准备交给后面的步骤。",
            "facts": ["224×224 彩色图", "可剪出 14×14=196 块", "每块都是 16×16 像素"],
            "quote": "先准备好一张图，再把它变成一串方块。",
        },
        "graph": None,
    },
    "patch": {
        "title": "图像切分为 Patch", "en": "Image → Patches",
        "shape": "224×224×3 → 196×(16×16×3)",
        "pro": {
            "one": "把 224×224 图像切成 14×14=196 个不重叠的 16×16 patch，每个展平为 768 维向量。",
            "mech": "借鉴 NLP 把句子切成词：把图像均匀切成 16×16 的小块（196 个），每个小块展平成长度 16×16×3=768 的向量。这样一张图就变成了一个 196 长的'token 序列'，可直接喂给 Transformer。patch 大小是关键超参：越小序列越长、计算越贵但越精细。",
            "facts": ["patch 16×16", "14×14=196 个", "每 patch 展平 768 维", "图→token 序列"],
            "quote": "An Image is Worth 16×16 Words——一张图值得 196 个 16×16 的'词'。",
        },
        "teach": {
            "one": "把照片像切蛋糕一样切成 196 个小方块，每块当作一个'词'。",
            "mech": "Transformer 本来是读句子的，句子是一个个词。那就把图片也切成一个个小方块（16×16 像素），当作'视觉词'。一张 224×224 的图正好切成 14×14=196 块，排成一队，就可以让 Transformer 像读句子一样'读图'了。",
            "facts": ["切成 196 小块", "每块当一个'词'", "图变'句子'"],
            "quote": "标题就是答案：一张图 = 196 个 16×16 的'词'。",
        },
        "graph": None,
    },
    "embed": {
        "title": "线性嵌入 + 位置编码", "en": "Linear Embed + Pos + [class]",
        "shape": "196×768 → 197×768",
        "pro": {
            "one": "每个 patch 经共享线性层投影到 768 维，前加一个可学习的 [class] token，再加位置编码。",
            "mech": "① 一个线性层 E∈ℝ^{768×768} 把所有 patch 向量映射到 d_model=768；② 序列最前拼一个可学习的 [class] token（其最终表示用于分类）；③ 加可学习的 1D 位置编码（作者发现 2D 感知提升不大）。序列长度变为 197。",
            "facts": ["线性投影到 768", "+1 个 [class] token", "可学习 1D 位置编码", "序列长 197"],
            "quote": "[class] token 借鉴 BERT：它的最终表示聚合整图信息，用于分类。",
        },
        "teach": {
            "one": "给每个小方块编号定位，再额外加一个'班长'方块专门汇总全图。",
            "mech": "每个小方块先用一个变换变成标准 768 维'词向量'。然后：① 给每个方块标记它在原图的位置（不然模型不知道谁在哪）；② 在队伍最前面加一个特殊的'班长'块([class] token)，它不对应任何图像区域，专门负责最后汇总整图信息做分类。",
            "facts": ["方块→标准向量", "标记位置", "加个'班长'块"],
            "quote": "",
        },
        "graph": None,
    },
    "encoder": {
        "title": "Transformer 编码器", "en": "Transformer Encoder ×L",
        "shape": "197×768（L=12）",
        "pro": {
            "one": "标准 Transformer Encoder：每层 = 多头自注意力 + MLP，前置 LayerNorm + 残差，共 12 层。",
            "mech": "每层：x→x+MSA(LN(x))，x→x+MLP(LN(x))（Pre-LN 结构）。MSA 让任意两 patch 直接交互建立全局依赖，MLP(768→3072→768) 逐位非线性变换。与 CNN 的局部感受野不同，ViT 从第一层就有全局感受野，靠数据学出'哪里该看哪里'。ViT-B 用 12 层 12 头。",
            "facts": ["L=12 层", "每层 MSA + MLP", "Pre-LN + 残差", "d=768, h=12, MLP=3072"],
            "quote": "ViT 几乎没有视觉归纳偏置，全局感受野全靠注意力自己学。",
        },
        "teach": {
            "one": "12 层'读图'：每层让所有小方块互相对齐注意力 + 各自消化，理解全图。",
            "mech": "和标准 Transformer 一样的编码器，堆 12 层。每层干两件事：① 让所有小方块互相'看'——比如'猫耳朵'块去注意'猫眼'块（多头自注意力）；② 各自'消化'理解(MLP)。不同于 CNN 只能一点点扩大视野，ViT 从第一层就能让任意两个方块直接'对话'，一眼看全图。",
            "facts": ["共 12 层", "互看 + 消化", "一眼看全图"],
            "quote": "CNN 像透过吸管看画，ViT 一眼看全图。",
        },
        "graph": {
            "nodes": [
                {"id": "in", "label": "输入 x", "en": "197×768", "x": 20, "y": 150, "w": 100, "h": 76, "color": "#334155"},
                {"id": "ln1", "label": "LayerNorm", "en": "", "x": 150, "y": 60, "w": 150, "h": 64, "color": "#475569"},
                {"id": "msa", "label": "多头自注意力", "en": "MSA h=12", "x": 150, "y": 160, "w": 150, "h": 84, "color": "#0284c7"},
                {"id": "add1", "label": "+ x", "en": "残差", "x": 150, "y": 280, "w": 150, "h": 64, "color": "#94a3b8"},
                {"id": "ln2", "label": "LayerNorm", "en": "", "x": 340, "y": 60, "w": 150, "h": 64, "color": "#475569"},
                {"id": "mlp", "label": "MLP", "en": "768→3072→768", "x": 340, "y": 160, "w": 150, "h": 84, "color": "#d97706"},
                {"id": "add2", "label": "+ x", "en": "残差", "x": 340, "y": 280, "w": 150, "h": 64, "color": "#94a3b8"},
                {"id": "out", "label": "输出", "en": "197×768", "x": 530, "y": 160, "w": 100, "h": 76, "color": "#16a34a"},
            ],
            "edges": [
                {"src": "in", "dst": "ln1", "anchor": ["r", "l"]},
                {"src": "ln1", "dst": "msa", "anchor": ["b", "t"]},
                {"src": "msa", "dst": "add1", "anchor": ["b", "t"]},
                {"src": "add1", "dst": "ln2", "anchor": ["r", "t"]},
                {"src": "ln2", "dst": "mlp", "anchor": ["b", "t"]},
                {"src": "mlp", "dst": "add2", "anchor": ["b", "t"]},
                {"src": "add2", "dst": "out", "anchor": ["r", "l"]},
            ],
        },
    },
    "cls": {
        "title": "取 [class] token", "en": "Extract [class] Token",
        "shape": "197×768 → 768",
        "pro": {
            "one": "取序列第 0 位的 [class] token 最终表示，作为整图的聚合特征。",
            "mech": "经 12 层注意力后，[class] token 已与所有 patch 充分交互，其表示汇聚了整图信息。只取这一位（768 维）送入分类头，等价于'全局池化'但更可学习。这是 ViT 区别于 CNN 全局平均池化的设计。",
            "facts": ["取第 0 位", "聚合整图信息", "可学习的'池化'"],
            "quote": "",
        },
        "teach": {
            "one": "问'班长'要总结：它看完了所有方块，代表整图发言。",
            "mech": "12 层下来，那个'班长'块([class] token)已经看遍了所有小方块、收集了全图信息。最后只要它'发言'——取它的向量作为整张图的代表，拿去分类。",
            "facts": ["'班长'汇总全图", "取它的向量分类"],
            "quote": "",
        },
        "graph": None,
    },
    "head": {
        "title": "分类头", "en": "MLP Classification Head",
        "shape": "768 → 1000 类",
        "pro": {
            "one": "预训练时用带隐层的 MLP，微调时退化为单线性层，把 768 维映射到类别数。",
            "mech": "分类头把 [class] token 的 768 维表示映射到类别 logits。预训练用两层 MLP（带 tanh），下游微调时换成单线性层。配合 softmax 输出类别概率。",
            "facts": ["768→类别数", "预训练 MLP / 微调线性", "softmax 分类"],
            "quote": "",
        },
        "teach": {
            "one": "把'班长'的总结换算成各类别的分数，挑出最可能的答案。",
            "mech": "拿'班长'的 768 维总结，换算成 1000 个候选类别的分数，分数最高的就是模型认出的类别（比如'金毛犬'）。",
            "facts": ["总结→类别分数"],
            "quote": "",
        },
        "graph": None,
    },
    "out": {
        "title": "类别概率", "en": "Output Probabilities (Softmax)",
        "shape": "1000 logits → 1000 概率",
        "pro": {
            "one": "对分类头输出的 1000 维 logits 施加 Softmax，得到 ImageNet 类别概率分布。",
            "mech": "MLP 分类头产生 K=1000 个类别的未归一化得分 logits，Softmax 将其映射为单纯形上的概率分布。预训练阶段在 JFT-300M 上训练后，在 ImageNet 微调时将分类头替换为 1000 类（论文微调分辨率常提升至 384×384 以获得更细粒度 patch 序列）。",
            "facts": ["Softmax 概率分布", "输出维度 = 类别数 K", "微调时替换分类头类别数"],
            "quote": "取 [class] token 的最终表示经分类头输出预测标签。",
        },
        "teach": {
            "one": "把分类头给出的分数变成概率，挑出概率最高的类别作为这张图的识别结果。",
            "mech": "分类头给每个候选类别打了一个分，Softmax 把分数转成概率——比如金毛犬 92%、拉布拉多 5%。于是模型直接告诉你这张图片最有可能是金毛犬，识别完成。",
            "facts": ["分数变概率", "挑概率最高的类别", "得到最终图片标签"],
            "quote": "读完 196 个方块后，班长给出最终答案。",
        },
        "graph": None,
    },
}

FLOW_SCRIPT = [
    {"node": "input", "op": "输入图像", "pro": "224×224×3 RGB 图像。",
     "teach": "一张照片进来。"},
    {"node": "patch", "op": "切分 16×16", "pro": "切成 196 个 16×16 patch，各展平为 768 维。",
     "teach": "切成 196 个小方块，每个当一个'词'。"},
    {"node": "embed", "op": "嵌入 + 位置编码", "pro": "线性投影 + [class] token + 位置编码，序列 197×768。",
     "teach": "方块变向量、标位置、加个'班长'块。"},
    {"node": "encoder", "op": "编码 ×12", "pro": "12 层 MSA+MLP，全局注意力交互。",
     "teach": "12 层'读图'，方块们互相对齐理解全图。"},
    {"node": "cls", "op": "取 class token", "pro": "取第 0 位 [class] 表示（768 维）。",
     "teach": "问'班长'要全图总结。"},
    {"node": "head", "op": "分类头", "pro": "768 → 1000 类 logits。",
     "teach": "总结换算成 1000 类分数。"},
    {"node": "out", "op": "Softmax", "pro": "输出类别概率。",
     "teach": "认出这是'金毛犬'。"},
]

PAPER = [
    {"t": "核心想法", "pro": "Transformer 在 NLP 已一统天下，但视觉仍靠 CNN。本文证明：把图像切成 patch 序列，**几乎不改**标准 Transformer 就能做视觉，且大规模预训练下超越 CNN。",
     "teach": "Transformer 处理文字很厉害，CNN 处理图片很厉害。这篇论文问：能不能直接用 Transformer 读图？答案：把图切成小方块当'词'就行，而且很强。"},
    {"t": "方法", "pro": "图像切 16×16 patch → 线性嵌入 → 加 [class] token 和位置编码 → 标准 Transformer Encoder(L=12) → 取 [class] 过分类头。几乎没有视觉专用设计。",
     "teach": "切图成块→变向量→加位置标记和'班长'块→12 层 Transformer 读图→'班长'汇总分类。几乎照搬 NLP 的做法。"},
    {"t": "与 CNN 的区别", "pro": "CNN 有强归纳偏置（局部性、平移不变性），ViT 几乎没有，全局感受野靠注意力自学。代价：需要大数据预训练才能发挥；小数据上不如 CNN。",
     "teach": "CNN 天生'假设'图像要看局部、位置可平移；ViT 不做假设、全凭数据学。好处是更灵活，坏处是得喂大量数据才学得会。"},
    {"t": "实验结果", "pro": "JFT-300M 预训练后：ViT-H/14 ImageNet 88.55%、ImageNet-Real 90.72%。超越 ResNet 系 SOTA 且预训练计算更省。ViT-B/16 约 86M 参数。",
     "teach": "用 3 亿张图训练后，ViT 准确率超过最好的 CNN，而且训练还更省资源。证明了这条路可行。"},
    {"t": "何时有效", "pro": "数据量是关键：小数据集上 ViT 不如 ResNet；数据越多 ViT 优势越明显。印证了'缩放定律'——大模型+大数据，注意力胜过手工先验。",
     "teach": "关键看数据：图少了 ViT 不如 CNN，图多了 ViT 反超。就像没经验的新人需要大量练习才能胜过有经验的老师傅。"},
    {"t": "意义影响", "pro": "打通了视觉与语言的架构界限，开启'统一 Transformer'时代。后续 CLIP、DETR、Segmenter、Mask2Former 等视觉 Transformer 均源于此，SegFormer 的编码器也是其变体。",
     "teach": "从此视觉和语言用同一套架构，催生了 CLIP、DETR 等一大批工作。你之前看的 SegFormer，编码器就是 ViT 的改进版。"},
]

ARCH = {
    "meta": META, "nodes": NODES, "edges": EDGES,
    "modules": MODULES, "flow": FLOW_SCRIPT, "paper": PAPER,
}
