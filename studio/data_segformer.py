# -*- coding: utf-8 -*-
# SegFormer — Xie et al. NeurIPS 2021 "SegFormer: Simple and Efficient Design for Semantic Segmentation with Transformers (arXiv:2105.15203)

META = {
    "name": "SegFormer",
    "en": "Simple & Efficient Semantic Segmentation",
    "paper": "Xie et al. NeurIPS 2021 · arXiv:2105.15203",
    "theme": "语义分割 · MiT + All-MLP",
    "summary_pro": "用无位置编码的分层 Mix Transformer (MiT) 编码器提取 4 尺度特征，配合极简 All-MLP 解码器融合局部细节与全局语义。",
    "summary_teach": "去掉位置编码、用四级金字塔由细到粗看图，再用四个超轻量 MLP 把四层理解拼回一张像素级分割图。",
}

NODES = [
    {"id": "input", "label": "输入图像", "en": "Input Image", "shape": "H × W × 3",
     "x": 20, "y": 110, "w": 134, "h": 92, "color": "#475569", "kind": "io"},
    {"id": "stage1", "label": "Stage 1", "en": "MiT Block ×L₁", "shape": "H/4 × W/4 × C₁",
     "x": 230, "y": 50, "w": 176, "h": 112, "color": "#1d4ed8", "kind": "stage", "badge": "7×7/s4"},
    {"id": "stage2", "label": "Stage 2", "en": "MiT Block ×L₂", "shape": "H/8 × W/8 × C₂",
     "x": 452, "y": 50, "w": 176, "h": 112, "color": "#0e7490", "kind": "stage", "badge": "3×3/s2"},
    {"id": "stage3", "label": "Stage 3", "en": "MiT Block ×L₃", "shape": "H/16 × W/16 × C₃",
     "x": 674, "y": 50, "w": 176, "h": 112, "color": "#6d28d9", "kind": "stage", "badge": "3×3/s2"},
    {"id": "stage4", "label": "Stage 4", "en": "MiT Block ×L₄", "shape": "H/32 × W/32 × C₄",
     "x": 896, "y": 50, "w": 176, "h": 112, "color": "#b91c1c", "kind": "stage", "badge": "3×3/s2"},

    {"id": "mlp_layer", "label": "All-MLP 通道统一", "en": "Unify Channels → C", "shape": "Cᵢ → 256",
     "x": 260, "y": 258, "w": 220, "h": 84, "color": "#b45309", "kind": "dec", "badge": "4 路并行"},
    {"id": "upsample", "label": "上采样 + 拼接", "en": "Upsample 4× & Concat", "shape": "H/4 × W/4 × 4C",
     "x": 546, "y": 258, "w": 192, "h": 84, "color": "#c2410c", "kind": "dec"},
    {"id": "fuse_mlp", "label": "融合与分类 MLP", "en": "Fuse & Predict MLP", "shape": "H/4 × W/4 × N_cls",
     "x": 804, "y": 258, "w": 192, "h": 84, "color": "#15803d", "kind": "dec"},
    {"id": "output", "label": "语义分割图", "en": "Segmentation Map", "shape": "H × W × N_cls",
     "x": 1076, "y": 258, "w": 152, "h": 84, "color": "#9f1239", "kind": "io"},
]

EDGES = [
    {"src": "input", "dst": "stage1", "label": "重叠分块", "anchor": ["r", "l"]},
    {"src": "stage1", "dst": "stage2", "anchor": ["r", "l"]},
    {"src": "stage2", "dst": "stage3", "anchor": ["r", "l"]},
    {"src": "stage3", "dst": "stage4", "anchor": ["r", "l"]},
    {"src": "stage1", "dst": "mlp_layer", "label": "F₁", "anchor": ["b", "t"]},
    {"src": "stage2", "dst": "mlp_layer", "label": "F₂", "anchor": ["b", "t"]},
    {"src": "stage3", "dst": "mlp_layer", "label": "F₃", "anchor": ["b", "t"]},
    {"src": "stage4", "dst": "mlp_layer", "label": "F₄", "anchor": ["b", "t"]},
    {"src": "mlp_layer", "dst": "upsample", "anchor": ["r", "l"]},
    {"src": "upsample", "dst": "fuse_mlp", "anchor": ["r", "l"]},
    {"src": "fuse_mlp", "dst": "output", "label": "双线性 ×4", "anchor": ["r", "l"]},
]

MODULES = {
    "input": {
        "title": "输入图像", "en": "Input Image (Resolution-Agnostic)",
        "shape": "H × W × 3",
        "pro": {
            "one": "任意分辨率 RGB 图像；因编码器不含显式位置编码，测试分辨率变化时无需插值且精度几乎无损。",
            "mech": "传统 ViT 在测试尺寸变化时必须对位置编码做双线性插值导致掉点。SegFormer 通过重叠 Patch 合并保持局部连续性，并靠 Mix-FFN 中的 3×3 深度卷积隐式泄漏位置信息。",
            "facts": ["无显式位置编码", "多尺度推理鲁棒", "ImageNet 标准化"],
            "quote": "去掉位置编码，反而让模型彻底摆脱了分辨率束缚。",
        },
        "teach": {
            "one": "进来一张任意大小的照片，不用因为尺寸变了就重新贴座位号。",
            "mech": "以前的视觉 Transformer 换个大图尺寸就会懵，因为位置编码写死了。SegFormer 改用重叠切块和小卷积自然感知周围位置，照片放大缩小都能稳稳分割。",
            "facts": ["不怕换尺寸", "RGB 三通道输入"],
            "quote": "不靠死记座位号，靠看邻居来认路。",
        },
    },
    "stage1": {
        "title": "Stage 1 · MiT 编码器块", "en": "Hierarchical Mix Transformer (Stage 1)",
        "shape": "H/4 × W/4 × C₁ (C₁=64)",
        "pro": {
            "one": "高分辨率浅层阶段：通过 7×7/s4 重叠分块保留精细边缘，内部由 Efficient Self-Attn 与 Mix-FFN 组成。",
            "mech": "Efficient Self-Attention 对 K、V 施加缩减率 R（Stage 1 中 R=8），把序列长度降为 N/R²，将注意力复杂度从 O(N²) 降至 O(N²/R)；Mix-FFN 在两层 MLP 间插入 3×3 DWConv 提供局部位置感知。",
            "facts": ["重叠分块 7×7 stride=4", "缩减率 R₁ = 8", "Efficient Self-Attn + Mix-FFN"],
            "quote": "Stage 1 负责看清物体的细腻边界，并用缩减率 R 扛住高分辨率算力开销。",
        },
        "teach": {
            "one": "第一级放大镜：把照片缩到 1/4 大小，专门盯住边缘纹理细节。",
            "mech": "高分辨率像素太多，如果两两算注意力会爆显存。SegFormer 先把 K/V 打包压缩再算注意力，既省算力又能看清整张图。",
            "facts": ["高分辨率细节", "K/V 压缩省算力", "3×3 卷积隐式定位"],
            "quote": "既看清头发丝，又不爆显存。",
        },
        "graph": {
            "nodes": [
                {"id": "opm", "label": "重叠分块合并", "en": "Overlap Patch Merging", "x": 20, "y": 100, "w": 170, "h": 76, "color": "#7c3aed"},
                {"id": "esa", "label": "高效自注意力", "en": "Efficient Self-Attn (R)", "x": 230, "y": 100, "w": 180, "h": 76, "color": "#15803d"},
                {"id": "mffn", "label": "Mix-FFN (含 3×3 DWConv)", "en": "MLP → 3×3 Conv → MLP", "x": 450, "y": 100, "w": 200, "h": 76, "color": "#d97706"},
            ],
            "edges": [
                {"src": "opm", "dst": "esa", "anchor": ["r", "l"]},
                {"src": "esa", "dst": "mffn", "anchor": ["r", "l"]},
            ],
        },
    },
    "stage2": {
        "title": "Stage 2 · 中浅层特征", "en": "MiT Stage 2 (1/8 Scale)",
        "shape": "H/8 × W/8 × C₂ (C₂=128)",
        "pro": {
            "one": "3×3/s2 重叠下采样至 1/8 分辨率，通道扩至 128，兼顾局部轮廓与部件级语义。",
            "mech": "缩减率降至 R₂=4，感受野较 Stage 1 明显扩大，为解码器提供中尺度过渡特征 F₂。",
            "facts": ["1/8 分辨率", "缩减率 R₂ = 4", "输出特征 F₂"],
            "quote": "承上启下的 1/8 尺度特征。",
        },
        "teach": {
            "one": "退后一步看图：开始把零散边缘拼成窗户、车轮这类部件。",
            "mech": "尺寸减半、通道翻倍，每个格子管更大的区域。",
            "facts": ["部件级特征", "1/8 尺寸"],
            "quote": "从线条看到部件。",
        },
    },
    "stage3": {
        "title": "Stage 3 · 中高层语义", "en": "MiT Stage 3 (1/16 Scale)",
        "shape": "H/16 × W/16 × C₃ (C₃=320)",
        "pro": {
            "one": "最深的语义主体阶段（块数最多），在 1/16 尺度建立跨物体的长程上下文关系。",
            "mech": "缩减率 R₃=2，堆叠层数最深，承担主要的语义判别与全局上下文建模任务。",
            "facts": ["1/16 分辨率", "缩减率 R₃ = 2", "主力语义提取层"],
            "quote": "Stage 3 是整个编码器最厚实的主力语义层。",
        },
        "teach": {
            "one": "再退一步看全景：认出这是一栋楼、一条马路还是一片草坪。",
            "mech": "这一层堆得最深，负责把整张图的语义关系彻底理顺。",
            "facts": ["主力语义层", "1/16 尺寸"],
            "quote": "认出整块物体是什么。",
        },
    },
    "stage4": {
        "title": "Stage 4 · 全局粗语义", "en": "MiT Stage 4 (1/32 Scale)",
        "shape": "H/32 × W/32 × C₄ (C₄=512)",
        "pro": {
            "one": "最低分辨率 1/32，缩减率 R₄=1（全自注意力），拥有覆盖全图的极大有效感受野（ERF）。",
            "mech": "因序列已足够短，无需压缩 K/V 即可直接做全注意力，输出强全局语义 F₄ 指导解码器消除局部歧义。",
            "facts": ["1/32 分辨率", "R₄ = 1 全注意力", "全局有效感受野"],
            "quote": "全局一眼望穿，决定整体场景类别。",
        },
        "teach": {
            "one": "站得最高看全局：虽然格子很粗，但一眼能看到整张照片的上下文。",
            "mech": "格子很少了，所以可以直接全员互看注意力，把握全局语义。",
            "facts": ["全局视角", "1/32 尺寸"],
            "quote": "站得高、看得全。",
        },
    },
    "mlp_layer": {
        "title": "All-MLP 通道统一层", "en": "Lightweight All-MLP Decoder",
        "shape": "F₁..F₄ (Cᵢ) → 统一通道 C",
        "pro": {
            "one": "抛弃笨重的空洞卷积/金字塔池化，仅用 4 个独立线性 MLP 把 4 个尺度的特征投影到统一通道维 C。",
            "mech": "之所以极简 MLP 就能胜任解码，是因为分层 Transformer 编码器本身已具备远大于 CNN 的有效感受野，解码器只需高效对齐通道并融合局部+全局信息。",
            "facts": ["无复杂卷积解码头", "4 路线性映射", "参数量与计算量极低"],
            "quote": "编码器视野够大，解码器用纯 MLP 就足够强。",
        },
        "teach": {
            "one": "把四张不同厚度的特征图，用四个极简转换器调成一样的通道数。",
            "mech": "因为前面编码器已经看得够广了，解码器不用再堆复杂网络，简单线性映射就能搞定。",
            "facts": ["超轻量纯 MLP", "四路统一规格"],
            "quote": "大道至简：四路 MLP 统一口径。",
        },
        "graph": {
            "nodes": [
                {"id": "f1", "label": "F₁ (H/4, C₁)", "en": "MLP 1", "x": 20, "y": 40, "w": 150, "h": 54, "color": "#1d4ed8"},
                {"id": "f2", "label": "F₂ (H/8, C₂)", "en": "MLP 2", "x": 20, "y": 110, "w": 150, "h": 54, "color": "#0e7490"},
                {"id": "f3", "label": "F₃ (H/16, C₃)", "en": "MLP 3", "x": 20, "y": 180, "w": 150, "h": 54, "color": "#6d28d9"},
                {"id": "f4", "label": "F₄ (H/32, C₄)", "en": "MLP 4", "x": 20, "y": 250, "w": 150, "h": 54, "color": "#b91c1c"},
                {"id": "up", "label": "全部上采样至 H/4 × W/4", "en": "Bilinear Upsample", "x": 230, "y": 135, "w": 200, "h": 72, "color": "#c2410c"},
                {"id": "cat", "label": "Concat → Fuse MLP", "en": "4C → C → N_cls", "x": 480, "y": 135, "w": 180, "h": 72, "color": "#15803d"},
            ],
            "edges": [
                {"src": "f1", "dst": "up", "anchor": ["r", "l"]},
                {"src": "f2", "dst": "up", "anchor": ["r", "l"]},
                {"src": "f3", "dst": "up", "anchor": ["r", "l"]},
                {"src": "f4", "dst": "up", "anchor": ["r", "l"]},
                {"src": "up", "dst": "cat", "anchor": ["r", "l"]},
            ],
        },
    },
    "upsample": {
        "title": "上采样与多尺度拼接", "en": "Upsample to 1/4 & Concatenate",
        "shape": "4 × (H/4 × W/4 × C) → H/4 × W/4 × 4C",
        "pro": {
            "one": "将 F₂/F₃/F₄ 双线性上采样至 H/4×W/4，与 F₁ 沿通道维拼接为 4C 维多尺度特征。",
            "mech": "同时保留 Stage 1 的高分辨率局部注意力与 Stage 4 的全局上下文注意力，实现局部细节与全局语义零损耗汇合。",
            "facts": ["统一到 1/4 尺度", "通道拼接 4C", "局部 + 全局同时保留"],
            "quote": "细节看浅层，类别看深层，在 1/4 尺度握手。",
        },
        "teach": {
            "one": "把四张不同大小的图全部放大到一样大，叠在一起变成一叠厚特征。",
            "mech": "浅层保边缘、深层保语义，叠在一起后每个像素既有细节又懂全局。",
            "facts": ["对齐到 1/4 大小", "四层叠合"],
            "quote": "远看近看叠成一张。",
        },
    },
    "fuse_mlp": {
        "title": "融合与分类 MLP", "en": "Fusion MLP + Classification Head",
        "shape": "4C → C → N_cls",
        "pro": {
            "one": "一层 MLP 将 4C 通道融合压缩回 C，再经一层线性分类头预测每个空间位置的 N_cls 类别 logits。",
            "mech": "配合 BN + ReLU 与 Dropout 正则化，在保持极高推理速度的同时输出精准的 1/4 尺度分割图。",
            "facts": ["Linear 4C→C", "Linear C→N_cls", "极速前向推理"],
            "quote": "两层轻量 MLP 完成多尺度融合与像素分类。",
        },
        "teach": {
            "one": "把叠在一起的四层信息揉匀，直接给每个格子投票选出所属类别。",
            "mech": "一步融合、一步分类，简洁干脆。",
            "facts": ["融合 + 分类两步", "推理速度快"],
            "quote": "揉匀四层信息，逐格投票。",
        },
    },
    "output": {
        "title": "语义分割图", "en": "Final Segmentation Map",
        "shape": "H × W × N_cls",
        "pro": {
            "one": "将 H/4×W/4×N_cls logits 双线性上采样 4 倍还原至原图尺寸，取 argmax 得逐像素类别标签。",
            "mech": "在 ADE20K 上，SegFormer-B5 达到 51.8% mIoU，同时具备极强的抗扰动与跨分辨率泛化能力。",
            "facts": ["4× 双线性上采样", "ADE20K 51.8% mIoU (B5)"],
            "quote": "高精度、低开销、跨分辨率稳健。",
        },
        "teach": {
            "one": "放大回原图大小，每个像素涂上对应的类别颜色。",
            "mech": "一张清晰的像素级语义分割结果就此诞生。",
            "facts": ["原图尺寸输出", "逐像素上色"],
            "quote": "每个像素各归其类。",
        },
    },
}

FLOW = [
    {"node": "input", "tag": "Step 1", "op": "输入图像", "dims": "H × W × 3",
     "pro": "输入任意分辨率 RGB 图像，无需固定尺寸位置编码。",
     "teach": "一张照片进入网络，不挑尺寸。"},
    {"node": "stage1", "tag": "Step 2", "op": "Stage 1 高分辨率特征", "dims": "H/4 × W/4 × C₁",
     "pro": "7×7 重叠分块 + Efficient Self-Attn (R=8) + Mix-FFN 提取精细边缘 F₁。",
     "teach": "先用细粒度放大镜提取边缘和纹理。"},
    {"node": "stage2", "tag": "Step 3", "op": "Stage 2 中浅层特征", "dims": "H/8 × W/8 × C₂",
     "pro": "3×3/s2 下采样并提取部件级中尺度特征 F₂。",
     "teach": "退后一步，看到物体部件。"},
    {"node": "stage3", "tag": "Step 4", "op": "Stage 3 主力语义层", "dims": "H/16 × W/16 × C₃",
     "pro": "最深 MiT 堆叠阶段，建立跨区域语义关联，输出 F₃。",
     "teach": "主力理解层，辨认大块物体的语义。"},
    {"node": "stage4", "tag": "Step 5", "op": "Stage 4 全局语义", "dims": "H/32 × W/32 × C₄",
     "pro": "R=1 全自注意力捕获整图全局上下文，输出 F₄。",
     "teach": "站得最高看全景，把握整张图的场景语境。"},
    {"node": "mlp_layer", "tag": "Step 6", "op": "All-MLP 通道对齐", "dims": "Cᵢ → C",
     "pro": "四路独立 MLP 将 F₁..F₄ 统一投影至相同通道维 C。",
     "teach": "四个轻量转换器把四层特征调成同一规格。"},
    {"node": "upsample", "tag": "Step 7", "op": "上采样与拼接", "dims": "H/4 × W/4 × 4C",
     "pro": "所有尺度上采样至 1/4 分辨率并拼接，融合细节与全局语义。",
     "teach": "把四层放大到同样大小叠在一起。"},
    {"node": "fuse_mlp", "tag": "Step 8", "op": "融合与分类", "dims": "H/4 × W/4 × N_cls",
     "pro": "融合 MLP 压缩 4C→C 后输出逐点类别 logits。",
     "teach": "揉匀信息，给每个位置投票分类。"},
    {"node": "output", "tag": "Step 9", "op": "还原原图分割结果", "dims": "H × W × N_cls",
     "pro": "双线性上采样 4× 得到最终像素级语义分割图。",
     "teach": "放大回原图尺寸，完成分割！"},
]

PAPER = {
    "title": "SegFormer 核心设计精读",
    "sections": [
        {"title": "1. 去掉位置编码的 Mix Transformer (MiT)",
         "pro": "用 3×3 深度卷积嵌入 FFN（Mix-FFN）替代显式位置编码，配合重叠 Patch Merging 保持局部连续性，彻底解决测试分辨率变化时的插值掉点问题。",
         "teach": "用小卷积自然感知相邻像素的位置，换多大尺寸的照片都不用重算位置编码。"},
        {"title": "2. Efficient Self-Attention",
         "pro": "通过空间缩减率 R 将 K、V 序列长度压缩 R² 倍，使自注意力计算复杂度从 O(N²) 降为 O(N²/R)，在高分辨率 Stage 1/2 依然高效。",
         "teach": "把参考资料先摘要压缩再逐项比对，算得又快又省显存。"},
        {"title": "3. 极简 All-MLP 解码器",
         "pro": "仅由通道投影、上采样拼接、融合 MLP 与分类头组成；之所以无需复杂空洞卷积，是因为分层 Transformer 编码器已经提供了足够大的有效感受野。",
         "teach": "前面看得够广，后面解码只需要几层极简 MLP 就能把细节和全局拼得又快又准。"},
    ],
}

ARCH = {"meta": META, "nodes": NODES, "edges": EDGES, "modules": MODULES, "flow": FLOW, "paper": PAPER}
