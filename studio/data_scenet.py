# -*- coding: utf-8 -*-
# SCENet — Semantic Consistency-Enhanced Decoding With Cross-Scale Tokens for High-Resolution Remote Sensing Image Segmentation

META = {
    "name": "SCENet",
    "en": "Semantic Consistency-Enhanced Decoding",
    "paper": "SCENet · High-Resolution Remote Sensing Segmentation",
    "theme": "遥感语义分割 · 跨尺度语义一致性",
    "summary_pro": "面向高分辨率遥感影像的语义一致性增强解码网络：结合 MSSA 多尺度空间注意力、SRM（DDSC + GLSR）差异驱动语义恢复、STQCA 跨尺度语义 Token 对齐与 SCR 跨阶段一致性正则化。",
    "summary_teach": "高分遥感图里建筑和阴影容易混淆。SCENet 专门找出『多尺度特征打架的地方』，用高层语义锚点逐级对齐修正，把边界和类别拉齐。",
}

NODES = [
    {"id": "input", "label": "高分遥感输入", "en": "Input Image", "shape": "(3, R, R)",
     "x": 20, "y": 50, "w": 164, "h": 84, "color": "#475569", "kind": "io"},
    {"id": "backbone", "label": "PVT Backbone", "en": "4-Stage Encoder", "shape": "64 / 128 / 320 / 512C",
     "x": 262, "y": 40, "w": 184, "h": 100, "color": "#6d28d9", "kind": "enc"},
    {"id": "mssa", "label": "MSSA", "en": "Multi-scale Spatial Attn", "shape": "(128C, R/16)",
     "x": 20, "y": 220, "w": 164, "h": 104, "color": "#15803d", "kind": "enc", "badge": "多尺度"},
    {"id": "ddsc", "label": "DDSC (SRM-a)", "en": "Discrepancy Consensus", "shape": "F₁, F₂, F₃",
     "x": 262, "y": 220, "w": 184, "h": 104, "color": "#b45309", "kind": "mid", "badge": "差异驱动"},
    {"id": "stqca", "label": "STQCA (Decoder ×3)", "en": "Token Query-Context", "shape": "Query + Context + Anchor",
     "x": 540, "y": 110, "w": 212, "h": 114, "color": "#0284c7", "kind": "stage", "badge": "×3 解码块"},
    {"id": "glsr", "label": "GLSR (SRM-b)", "en": "Global-Local Recovery", "shape": "Local + Global Gate",
     "x": 540, "y": 276, "w": 212, "h": 92, "color": "#c2410c", "kind": "dec"},
    {"id": "scr", "label": "SCR & Align", "en": "Cross-stage Reg", "shape": "Only Train · Proto List",
     "x": 844, "y": 50, "w": 182, "h": 96, "color": "#7c3aed", "kind": "mid", "badge": "仅训练期"},
    {"id": "head", "label": "Final Decoder & Head", "en": "Up → Conv3×3 → 1×1", "shape": "Output Map",
     "x": 844, "y": 250, "w": 182, "h": 96, "color": "#1d4ed8", "kind": "dec"},
    {"id": "output", "label": "分割输出与联合损失", "en": "Output + Combined Loss", "shape": "SCR + Segment Loss",
     "x": 1104, "y": 150, "w": 168, "h": 96, "color": "#9f1239", "kind": "io"},
]

EDGES = [
    {"src": "input", "dst": "backbone", "anchor": ["r", "l"]},
    {"src": "input", "dst": "mssa", "label": "3 通道原图", "anchor": ["b", "t"]},
    {"src": "backbone", "dst": "ddsc", "label": "Skip 特征", "anchor": ["b", "t"]},
    {"src": "mssa", "dst": "ddsc", "label": "A₁–A₃", "anchor": ["r", "l"]},
    {"src": "backbone", "dst": "stqca", "label": "Anchor", "anchor": ["r", "l"]},
    {"src": "ddsc", "dst": "glsr", "label": "F₁–F₃", "anchor": ["r", "l"]},
    {"src": "stqca", "dst": "glsr", "label": "对齐语义", "anchor": ["b", "t"]},
    {"src": "stqca", "dst": "scr", "label": "Proto", "anchor": ["r", "l"]},
    {"src": "glsr", "dst": "head", "anchor": ["r", "l"]},
    {"src": "scr", "dst": "output", "label": "SCR", "anchor": ["r", "t"]},
    {"src": "head", "dst": "output", "label": "Seg Loss", "anchor": ["r", "b"]},
]

MODULES = {
    "input": {
        "title": "高分辨率遥感输入", "en": "High-Resolution Remote Sensing Image",
        "shape": "(3, R, R)",
        "pro": {
            "one": "高分遥感影像同时送入 PVT 主干与轻量 MSSA 空间分支，兼顾高层语义与精细地物边缘。",
            "mech": "遥感场景存在尺度跨度大、类内方差大（屋顶/道路/阴影）与类间相似等问题，单一编码器下采样容易丢失小目标边界。",
            "facts": ["3 通道高分影像", "双路并行输入", "应对尺度跨度大"],
            "quote": "高分遥感分割既要看得全，更不能丢掉屋檐与小车的边缘。",
        },
        "teach": {
            "one": "一张航拍高清图同时走两条路：一条进主干认类别，一条进 MSSA 抓细节边界。",
            "mech": "航拍图里楼房很大、汽车很小，两条路并行可以既认准大目标又不漏小细节。",
            "facts": ["航拍高分图", "双路同时提取"],
            "quote": "一条路认全局，一条路盯细节。",
        },
    },
    "backbone": {
        "title": "PVT 多尺度主干", "en": "Pyramid Vision Transformer Backbone",
        "shape": "64C(R/4) → 128C(R/8) → 320C(R/16) → 512C(R/32)",
        "pro": {
            "one": "提取 4 级金字塔特征：浅中层通过 Skip 送入 DDSC，最深层 512C(R/32) 作为高层 Semantic Anchor 贯穿解码器。",
            "mech": "最深层特征不仅 Reshape 后进入解码器逐级上采样，还直接作为语义锚点（Semantic Anchor）提供稳定高层先验。",
            "facts": ["4 尺度金字塔", "最深层作 Semantic Anchor", "Skip 连接送入 DDSC"],
            "quote": "最深层既是解码起点，也是纠偏用的语义锚点。",
        },
        "teach": {
            "one": "主干网络从细到粗抽出四层特征，最顶层专门留作总参考锚点防止后面解码跑偏。",
            "mech": "就像盖楼留一根基准线，后面每层细化都对照顶层锚点校准方向。",
            "facts": ["四级金字塔", "顶层做语义锚点"],
            "quote": "留好基准锚点，细化不跑偏。",
        },
    },
    "mssa": {
        "title": "MSSA · 多尺度空间注意力", "en": "Multi-scale Spatial Attention",
        "shape": "(3, R, R) → A₁, A₂, A₃ → (128C, R/16)",
        "pro": {
            "one": "直接处理 3 通道输入，利用 3×3 / 5×5 / 7×7 多尺度卷积生成级联空间注意力权重 a_s1, a_s2, a_s3，以极低计算开销补充空间先验。",
            "mech": "三条卷积分支提取不同感受野的空间响应，经池化 + MLP + Sigmoid 生成三个注意力权重并依次级联作用到 3×3 卷积特征上，保持高计算效率。",
            "facts": ["仅处理 3 通道输入", "3×3 / 5×5 / 7×7 卷积", "级联注意力 a_s1→a_s2→a_s3"],
            "quote": "直接从 3 通道原图轻量提炼多尺度空间注意力。",
        },
        "teach": {
            "one": "用大中小三种窗口扫描原图，算出三组空间重点权重，层层加权保留清晰轮廓。",
            "mech": "因为只在 3 通道上做，计算非常轻快，却能给后面的融合补上精准的空间定位。",
            "facts": ["大中小三窗口", "轻量高效", "保留轮廓"],
            "quote": "小代价换来清晰的空间边界。",
        },
        "graph": {
            "nodes": [
                {"id": "c3", "label": "Conv2d (3×3)", "en": "Small Scale", "x": 20, "y": 40, "w": 130, "h": 64, "color": "#15803d"},
                {"id": "c5", "label": "Conv2d (5×5)", "en": "Mid Scale", "x": 180, "y": 40, "w": 130, "h": 64, "color": "#15803d"},
                {"id": "c7", "label": "Conv2d (7×7)", "en": "Large Scale", "x": 340, "y": 40, "w": 130, "h": 64, "color": "#15803d"},
                {"id": "a1", "label": "MLP + Sigmoid (a_s1)", "en": "Stage 1 Weight", "x": 340, "y": 150, "w": 165, "h": 64, "color": "#0284c7"},
                {"id": "a2", "label": "Concat → MLP (a_s2)", "en": "Stage 2 Weight", "x": 165, "y": 150, "w": 155, "h": 64, "color": "#0369a1"},
                {"id": "a3", "label": "Concat → MLP (a_s3)", "en": "Stage 3 Weight", "x": 10, "y": 150, "w": 140, "h": 64, "color": "#1d4ed8"},
                {"id": "cas", "label": "级联逐点加权输出", "en": "Cascaded ×x₁→x₂→x₃", "x": 165, "y": 255, "w": 190, "h": 68, "color": "#b45309"},
            ],
            "edges": [
                {"src": "c7", "dst": "a1", "anchor": ["b", "t"]},
                {"src": "c5", "dst": "a2", "anchor": ["b", "t"]},
                {"src": "c3", "dst": "a3", "anchor": ["b", "t"]},
                {"src": "a1", "dst": "cas", "anchor": ["b", "r"]},
                {"src": "a2", "dst": "cas", "anchor": ["b", "t"]},
                {"src": "a3", "dst": "cas", "anchor": ["b", "l"]},
            ],
        },
    },
    "ddsc": {
        "title": "DDSC · 差异驱动语义共识 (SRM-a)", "en": "Discrepancy-Driven Semantic Consensus",
        "shape": "Input A,B,C,D → Inconsistency Gates → Refined A'..D'",
        "pro": {
            "one": "显式度量不同来源特征之间的语义不一致性（Semantic Inconsistency），通过差异门控加权抑制冲突、强化共识特征。",
            "mech": "将多路输入分别降维对齐（C=1,2,4,8）并拼接，与各分支做差计算语义不一致特征 D_X，生成 Semantic Inconsistency Gates 对特征逐路精炼再融合为 F₁, F₂, F₃。",
            "facts": ["SRM 模块前半部分", "显式计算语义差异", "差异门控精炼特征"],
            "quote": "不是简单相加多尺度特征，而是先找出『哪里不一致』再精准修补。",
        },
        "teach": {
            "one": "把多路特征摆在一起找茬：意见一致的保留，打架的地方用门控重点修正。",
            "mech": "普通跳跃连接直接把浅层和深层硬拼在一起，容易产生语义打架。DDSC 先算差异图，专门修复有分歧的区域。",
            "facts": ["先找茬再融合", "抑制特征冲突"],
            "quote": "专治多尺度特征互相打架。",
        },
        "graph": {
            "nodes": [
                {"id": "in", "label": "多路输入特征 A/B/C/D", "en": "Different Inputs", "x": 20, "y": 40, "w": 190, "h": 68, "color": "#6d28d9"},
                {"id": "inc", "label": "语义不一致特征", "en": "Semantic Inconsistency", "x": 250, "y": 40, "w": 180, "h": 68, "color": "#0284c7"},
                {"id": "gate", "label": "差异门控 (Gates)", "en": "Inconsistency Gates", "x": 250, "y": 150, "w": 180, "h": 68, "color": "#b45309"},
                {"id": "ref", "label": "精炼特征 A'/B'/C'/D'", "en": "Refined & Concat", "x": 470, "y": 100, "w": 180, "h": 72, "color": "#15803d"},
            ],
            "edges": [
                {"src": "in", "dst": "inc", "anchor": ["r", "l"]},
                {"src": "inc", "dst": "gate", "anchor": ["b", "t"]},
                {"src": "gate", "dst": "ref", "anchor": ["r", "l"]},
                {"src": "in", "dst": "ref", "label": "残差融合", "anchor": ["r", "t"]},
            ],
        },
    },
    "stqca": {
        "title": "STQCA · 跨尺度语义 Token 对齐", "en": "Semantic Token-aware Query–Context Alignment",
        "shape": "Query + Context → Token Pooling (K×K) → Diff Attention",
        "pro": {
            "one": "在 3 级解码块中，将低层纹理（Query）与高层语义（Context）压缩为 K×K 语义 Token 序列，经 MLP 与差异驱动注意力实现跨尺度对齐。",
            "mech": "通过 AdaptiveAvgPool2d 做空间压缩得到 (B, K×K, C) Token 序列，经 MLP 映射为 Semantic Embed 后计算语义差异（Subtract），生成 Difference-Driven Attention 加权聚合；训练期额外输出 Prototype 进入 Proto List 参与 SCR 正则化。",
            "facts": ["Decoder Block ×3 核心", "AdaptiveAvgPool2d → K×K Token", "差异驱动注意力", "训练期产出 Prototype"],
            "quote": "用紧凑的 K×K 语义 Token 当桥梁，低成本对齐浅层纹理与深层语义。",
        },
        "teach": {
            "one": "把两张特征图各自浓缩成一小组语义摘要卡片（Token），对比摘要差异后再回头校准细节。",
            "mech": "直接逐像素算交叉注意力太慢。STQCA 先把空间池化成 K×K 个 Token，比出两者的语义差距，再用差距去指导低层纹理向高层语义看齐。",
            "facts": ["Token 摘要提速", "差异驱动校准", "同时保纹理和语义"],
            "quote": "先浓缩成摘要卡片再对齐，又快又准。",
        },
        "graph": {
            "nodes": [
                {"id": "qf", "label": "Query (低层纹理)", "en": "(B, C, H, W)", "x": 20, "y": 40, "w": 156, "h": 68, "color": "#475569"},
                {"id": "cf", "label": "Context (高层语义)", "en": "(B, C, H, W)", "x": 20, "y": 150, "w": 156, "h": 68, "color": "#15803d"},
                {"id": "pool", "label": "Semantic Token Pooling", "en": "AdaptiveAvgPool2d → K×K", "x": 220, "y": 95, "w": 190, "h": 76, "color": "#0284c7"},
                {"id": "mlp", "label": "MLP → 语义差异 (Subtract)", "en": "Semantic Embed Diff", "x": 450, "y": 95, "w": 196, "h": 76, "color": "#7c3aed"},
                {"id": "att", "label": "差异驱动注意力聚合", "en": "Diff-Driven Attn + Concat", "x": 450, "y": 210, "w": 196, "h": 72, "color": "#b45309"},
            ],
            "edges": [
                {"src": "qf", "dst": "pool", "anchor": ["r", "l"]},
                {"src": "cf", "dst": "pool", "anchor": ["r", "l"]},
                {"src": "pool", "dst": "mlp", "anchor": ["r", "l"]},
                {"src": "mlp", "dst": "att", "anchor": ["b", "t"]},
                {"src": "qf", "dst": "att", "label": "纹理融合", "anchor": ["b", "l"]},
            ],
        },
    },
    "glsr": {
        "title": "GLSR · 全局-局部语义恢复 (SRM-b)", "en": "Global-Local Semantic Recovery",
        "shape": "Local (Conv 3×3 + d=2) ⊕ Global (DWConv + d=2)",
        "pro": {
            "one": "用门控权重（Gate Weight）自适应平衡 Local Branch（标准卷积 + 空洞卷积 d=2）与 Global Branch（DWConv + 空洞 d=2），恢复清晰边界与全局一致性。",
            "mech": "由 Conv 1×1 + Sigmoid 生成门控权重 w，按 w 与 (1−w) 分别加权局部与全局分支后残差相加，兼顾小目标局部纹理与大范围地物连贯性。",
            "facts": ["SRM 模块后半部分", "局部/全局双分支", "Sigmoid 互补门控 w 与 1−w"],
            "quote": "一扇互补门控，按像素需求动态分配局部细节与全局上下文。",
        },
        "teach": {
            "one": "左边分支看近处细节，右边分支看远处全局，中间一个智能阀门自动调配两边比例。",
            "mech": "屋顶边缘需要多听左边局部的，大片农田需要多听右边全局的，阀门按需分配权重。",
            "facts": ["左局部 + 右全局", "智能阀门互补加权"],
            "quote": "边缘靠局部，大片靠全局，阀门自动调。",
        },
    },
    "scr": {
        "title": "SCR & Align · 跨阶段一致性正则化", "en": "Cross-stage Semantic Consistency Regularisation",
        "shape": "Proto List (B,16 / 32 / 64) → Align → SCR Loss",
        "pro": {
            "one": "仅在训练期启用：将各级解码器产出的多尺度原型（Proto List）经维度对齐（Align）后，与 Semantic Anchor 施加跨阶段语义一致性约束（SCR Loss）。",
            "mech": "推理阶段完全移除，实现训练期强约束对齐、推理期零额外开销。",
            "facts": ["仅训练期启用（推理零开销）", "多尺度 Proto 维度对齐", "与 Segment Loss 联合优化"],
            "quote": "训练时请教练盯紧每阶段语义一致，考试（推理）时零负担轻装上阵。",
        },
        "teach": {
            "one": "只在训练时上场的语义监督教练：检查三层解码器的理解是不是和顶层锚点保持一致。",
            "mech": "训练完推理时直接拆掉，既提升了分割一致性，又不拖慢一点推理速度。",
            "facts": ["推理零耗时", "约束多层语义对齐"],
            "quote": "训练严要求，推理零负担。",
        },
    },
    "head": {
        "title": "Final Decoder & Head", "en": "Upsample + Segmentation Head",
        "shape": "Up → Conv3×3+BN+ReLU+Dropout+Conv1×1",
        "pro": {
            "one": "经过最终上采样与轻量分割头（Conv3×3+BN+ReLU+Dropout+Conv1×1）输出像素级分割预测。",
            "mech": "承接 3 级 STQCA + GLSR 恢复后的高一致性特征，直接映射至各类遥感地物概率。",
            "facts": ["轻量分割头", "输出像素级预测"],
            "quote": "前面把语义一致性拉齐，最后轻量 Head 即可干净出图。",
        },
        "teach": {
            "one": "最后一步放大并逐像素分类，画出完整的地物分割图。",
            "mech": "标准轻量分类头，干净利落出结果。",
            "facts": ["上采样 + 分类头"],
            "quote": "水到渠成，干净出图。",
        },
    },
    "output": {
        "title": "分割输出与联合损失", "en": "Output & Combined Loss",
        "shape": "Combined Loss = Segment Loss + SCR Loss",
        "pro": {
            "one": "训练时联合优化像素级 Segment Loss 与跨阶段 SCR Loss；推理时直接输出高一致性遥感分割图。",
            "mech": "在 LoveDA / Vaihingen / Potsdam 等高分遥感基准上显著改善地物边界粘连与跨尺度类别漂移。",
            "facts": ["联合损失优化", "减少边界粘连与语义漂移"],
            "quote": "像素准确 + 跨尺度一致，双目标同步达成。",
        },
        "teach": {
            "one": "输出最终航拍分割图，建筑、道路、植被边界分明、不再忽左忽右乱跳类别。",
            "mech": "训练时同时考每个像素对不对和各层理解一不一致。",
            "facts": ["边界清晰", "类别稳定"],
            "quote": "既准又稳。",
        },
    },
}

FLOW = [
    {"node": "input", "tag": "Step 1", "op": "双路输入遥感影像", "dims": "(3, R, R)",
     "pro": "高分影像同步送入 PVT Backbone 与轻量 MSSA 空间分支。",
     "teach": "航拍图同时进入主干网络和空间细节分支。"},
    {"node": "backbone", "tag": "Step 2", "op": "PVT 多尺度编码与语义锚点", "dims": "64→512C",
     "pro": "提取四级金字塔特征，最深层 512C(R/32) 作为 Semantic Anchor。",
     "teach": "主干抽出四层特征，并留出顶层作为总校准锚点。"},
    {"node": "mssa", "tag": "Step 3", "op": "MSSA 多尺度空间注意力", "dims": "A₁, A₂, A₃",
     "activeEdges": [["input", "mssa"]],
     "pro": "3×3/5×5/7×7 卷积级联生成三组空间注意力权重，轻量补充轮廓先验。",
     "teach": "大中小三个窗口快速标出图像里的清晰轮廓。"},
    {"node": "ddsc", "tag": "Step 4", "op": "DDSC 差异驱动共识", "dims": "F₁, F₂, F₃",
     "pro": "度量多路特征间的语义不一致性，经差异门控消除冲突输出融合特征。",
     "teach": "找出多路特征互相打架的地方并门控修补。"},
    {"node": "stqca", "tag": "Step 5", "op": "STQCA 跨尺度 Token 对齐 ×3", "dims": "K×K Tokens",
     "activeEdges": [["backbone", "stqca"]],
     "pro": "空间池化为 K×K 语义 Token，以差异驱动注意力对齐低层纹理与高层语义。",
     "teach": "浓缩成摘要卡片对比差距，把细节和语义对齐。"},
    {"node": "glsr", "tag": "Step 6", "op": "GLSR 全局-局部语义恢复", "dims": "Local ⊕ Global",
     "pro": "互补门控动态平衡局部卷积与全局空洞卷积，恢复地物边界。",
     "teach": "用智能阀门把局部边缘和全局语境揉合好。"},
    {"node": "scr", "tag": "Step 7", "op": "SCR 跨阶段一致性约束（训练期）", "dims": "Proto List → SCR Loss",
     "activeEdges": [["stqca", "scr"]],
     "pro": "对齐多级解码原型并计算 SCR Loss，推理时零开销移除。",
     "teach": "训练期检查每层理解是否与锚点一致，推理时直接卸下。"},
    {"node": "head", "tag": "Step 8", "op": "最终解码输出", "dims": "Output Map",
     "activeEdges": [["glsr", "head"]],
     "pro": "上采样并经分割头输出高一致性遥感语义分割图。",
     "teach": "放大并逐像素分类，输出清晰地物分割结果。"},
]

PAPER = {
    "title": "SCENet 论文核心精读",
    "sections": [
        {"title": "1. 核心问题：跨尺度语义不一致",
         "pro": "高分遥感图像中浅层特征包含清晰纹理但语义模糊，深层特征语义强但边界粗糙；直接跳跃连接会导致严重的跨尺度语义冲突。",
         "teach": "浅层看得清但认不准，深层认得准但看不清，硬拼一起容易互相干扰。"},
        {"title": "2. MSSA + SRM (DDSC & GLSR)",
         "pro": "MSSA 仅对 3 通道原图做多尺度级联空间注意力；SRM 先由 DDSC 显式建模语义不一致性并门控精炼，再由 GLSR 用互补门控融合局部与全局分支。",
         "teach": "先轻量抓轮廓，再找茬修冲突，最后智能调配局部细节与全局视野。"},
        {"title": "3. STQCA 与训练期 SCR 正则化",
         "pro": "STQCA 将特征压缩为 K×K 语义 Token 进行差异驱动对齐；SCR 在训练期利用各级 Prototype 施加跨阶段语义一致性损失，推理阶段零额外计算量。",
         "teach": "用 Token 摘要高效对齐纹理和语义，再用训练期教练把每层拉齐，推理零负担。"},
    ],
}

ARCH = {"meta": META, "nodes": NODES, "edges": EDGES, "modules": MODULES, "flow": FLOW, "paper": PAPER}
