# Architecture Workbench 设计优化方案

> 基于 Bencho.dev 微交互理念 + Skill Library 设计规范 + 项目现状分析

## 一、设计灵感来源

### 1.1 Bencho.dev 核心设计理念

从 [Bencho.dev](https://bencho.dev) 提取的可应用于 Architecture Workbench 的交互模式：

| 组件类型 | Bencho 示例 | Workbench 应用场景 |
|---------|------------|-------------------|
| **Metro map** | 地铁线路图交互 | LLM Agent 五层架构的层级导航 |
| **Sankey diagram** | 桑基图数据流 | 数据流可视化（Context → Loop → Graph） |
| **Network graph** | 网络关系图 | Multi-Agent 治理结构展示 |
| **Tree view** | 树形展开/折叠 | 架构下钻与层级浏览 |
| **Hub diagram** | 中心辐射图 | Transformer 注意力机制展示 |
| **Step player** | 步骤播放器 | 数据流步骤控制（播放/暂停/单步） |
| **Progress tracker** | 进度追踪器 | 学习路线进度可视化 |
| **Resizable panels** | 可拖拽面板 | 画布与侧栏布局调整 |
| **Command bar** | 命令面板 | 快速跳转模块（Ctrl+K） |
| **Toast stack** | 消息堆栈 | 操作反馈与错误提示 |

### 1.2 微交互细节参考

**按压反馈（Press Scale）**
- 所有可点击节点：`scale(0.96)` + `150ms` + `ease-out`
- 按钮组件：`0.96` 精确值，禁用状态不缩放

**悬浮提示（Hover States）**
- 延迟 `80ms` 显示意图识别
- 进入：`opacity 0→1` + `translateY(4px→0)` + `180ms`
- 退出：`opacity 1→0` + `150ms`

**拖拽交互（Drag Gestures）**
- 画布平移：惯性阻尼 `0.05`
- 面板调整：吸附阈值 `50%` 距离
- 节点拖拽：弹性边界 `dragElastic: 0.05`

## 二、动效规范（基于 better-motion）

### 2.1 全局动效 Token

```css
:root {
  /* 时长 - 遵循元素大小原则 */
  --dur-instant: 120ms;    /* 按钮、图标切换 */
  --dur-fast: 150ms;       /* Tooltip、小元素 */
  --dur-normal: 250ms;     /* Dropdown、菜单 */
  --dur-slow: 350ms;       /* Modal、抽屉、面板 */
  --dur-slower: 450ms;     /* 大型面板、全屏过渡 */
  
  /* 缓动函数 */
  --ease-out: cubic-bezier(0.16, 1, 0.3, 1);      /* 进入、位移 */
  --ease-soft: cubic-bezier(0.2, 0, 0, 1);        /* 弹簧替代、返回 */
  --ease-inout: cubic-bezier(0.65, 0, 0.35, 1);   /* 对称过渡 */
  
  /* 距离 - 只移动到能表达方向 */
  --dist-xs: 4px;          /* 文本交换 */
  --dist-sm: 8px;          /* 页面过渡 */
  --dist-md: 12px;         /* 标准进入 */
  --dist-lg: 24px;         /* 下钻转场 */
  --dist-xl: 32px;         /* 大型元素 */
  
  /* 缩放 */
  --scale-press: 0.96;     /* 按压 */
  --scale-enter-sm: 0.96;  /* 小元素进入 */
  --scale-enter-lg: 0.98;  /* 大元素进入 */
  --scale-exit-lg: 0.99;   /* 大元素退出 */
  
  /* 错峰 */
  --stagger: 100ms;        /* 语义分组错峰 */
}
```

### 2.2 场景动效规范

#### 页面加载（首屏编排）
```css
/* 仅执行一次，表达层级关系 */
.page-enter {
  animation: pageEnter 480ms var(--ease-out) both;
}

@keyframes pageEnter {
  from {
    opacity: 0;
    transform: translateY(var(--dist-md));
    filter: blur(4px);
  }
  to {
    opacity: 1;
    transform: translateY(0);
    filter: blur(0);
  }
}

/* 语义分组错峰 */
.topbar { animation-delay: 0ms; }
.canvas { animation-delay: 40ms; }
.sidebar { animation-delay: 80ms; }
```

#### 节点进入/退出
```css
/* 进入：缩放 + 淡入 + 上移 */
.node-enter {
  animation: nodeEnter 320ms var(--ease-out) both;
}

@keyframes nodeEnter {
  from {
    opacity: 0;
    transform: scale(var(--scale-enter-sm)) translateY(var(--dist-md));
  }
  to {
    opacity: 1;
    transform: scale(1) translateY(0);
  }
}

/* 退出：更短、更小 */
.node-exit {
  animation: nodeExit 150ms var(--ease-out) both;
}

@keyframes nodeExit {
  to {
    opacity: 0;
    transform: scale(var(--scale-exit-lg)) translateY(calc(-1 * var(--dist-md)));
    filter: blur(4px);
  }
}
```

#### 数据流动画
```css
/* 粒子沿路径运动 - 线性物理流动 */
.particle-flow {
  animation: particleFlow var(--flow-duration, 600ms) linear both;
}

/* 激活边高亮 */
.edge-active {
  stroke: var(--accent);
  stroke-width: 2.4;
  transition: stroke 160ms var(--ease-out),
              stroke-width 160ms var(--ease-out);
}

/* 节点脉冲（单次，非循环） */
@keyframes nodePulse {
  0%, 100% { filter: drop-shadow(0 0 0 rgba(42, 111, 219, 0)); }
  50% { filter: drop-shadow(0 0 9px rgba(42, 111, 219, 0.55)); }
}

.node-pulse {
  animation: nodePulse 600ms var(--ease-out) 1;
}
```

#### 模式切换（Pro/Teach）
```css
/* 胶囊指示器 - 弹簧感 */
.mode-pill {
  transition: left 240ms var(--ease-soft),
              width 240ms var(--ease-soft);
}

/* 文本交叉淡化 */
.mode-text-enter {
  animation: textCrossFade 300ms var(--ease-out) both;
}

@keyframes textCrossFade {
  0% { opacity: 0; transform: translateY(var(--dist-xs)); }
  100% { opacity: 1; transform: translateY(0); }
}
```

#### 下钻转场（View Transitions API）
```css
/* 前进：左出右进 */
::view-transition-old(workbench-stage):only-child {
  animation: stageOutLeft 320ms var(--ease-out) both;
}

::view-transition-new(workbench-stage):only-child {
  animation: stageInRight 320ms var(--ease-out) both;
}

/* 返回：右出左进 */
html:active-view-transition-type(drill-back)::view-transition-old(workbench-stage) {
  animation: stageOutRight 280ms var(--ease-soft) both;
}

html:active-view-transition-type(drill-back)::view-transition-new(workbench-stage) {
  animation: stageInLeft 280ms var(--ease-soft) both;
}

@keyframes stageOutLeft {
  to { transform: translateX(calc(-1 * var(--dist-lg))); opacity: 0.25; }
}

@keyframes stageInRight {
  from { transform: translateX(var(--dist-lg)); opacity: 0.25; }
}
```

### 2.3 减弱动效（Reduced Motion）

```css
/* 默认启用完整动效 */
@media (prefers-reduced-motion: no-preference) {
  /* 所有位移动画写在这里 */
}

/* 减弱动效：只保留透明度变化 */
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
  
  /* 保留必要的透明度过渡 */
  .fade-only {
    transition: opacity 150ms ease-out !important;
  }
}
```

## 三、UI 细节规范（基于 better-ui）

### 3.1 圆角系统

```css
:root {
  /* 外圆角 = 内圆角 + 内边距 + 边框 */
  --radius-sm: 6px;    /* 小按钮、徽章 */
  --radius-md: 8px;    /* 卡片、输入框 */
  --radius-lg: 10px;   /* 面板、模态 */
  --radius-xl: 12px;   /* 大型容器 */
  --radius-full: 999px; /* 胶囊、圆形按钮 */
}

/* 嵌套规则示例 */
.card {
  border-radius: var(--radius-lg);
  padding: 16px;
}

.card-inner {
  border-radius: calc(var(--radius-lg) - 16px - 1px); /* 外圆角 - 内边距 - 边框 */
}
```

### 3.2 阴影与边框

```css
:root {
  /* 阴影用于层级，边框用于结构 */
  --shadow-sm: 0 1px 2px rgba(16, 24, 40, 0.05);
  --shadow-md: 0 4px 14px rgba(16, 24, 40, 0.08);
  --shadow-lg: 0 12px 34px rgba(16, 24, 40, 0.12);
  
  /* 边框保留给分隔线、选中态、输入框 */
  --border-color: var(--line);
  --border-width: 1px;
}

/* 强制颜色模式兼容 */
.surface {
  border: 1px solid transparent;
  box-shadow: var(--shadow-md);
}
```

### 3.3 图标规范

```css
/* 图标笔画匹配文字字重 */
.icon {
  stroke-width: 1.5px;  /* 400 字重 */
}

.font-semibold .icon {
  stroke-width: 2px;    /* 600 字重 */
}

.font-bold .icon {
  stroke-width: 2.5px;  /* 700 字重 */
}

/* 单一 SVG，currentColor 重着色 */
.icon {
  fill: none;
  stroke: currentColor;
}

/* 激活态用填充 */
.icon-active {
  fill: currentColor;
}
```

### 3.4 悬浮门控

```css
/* 只在支持悬浮的设备上启用 hover */
@media (hover: hover) {
  .node:hover {
    filter: brightness(1.07);
  }
  
  .button:hover {
    background: var(--accent-soft);
  }
}

/* 触摸设备移除点击高亮 */
* {
  -webkit-tap-highlight-color: transparent;
}
```

## 四、组件设计方案

### 4.1 架构导航器（Architecture Navigator）

**灵感来源**：Bencho.dev 的 Metro map + Tree view

```
┌─────────────────────────────────────────┐
│  LLM Agent 五层架构                      │
│  ├─ Prompt (第 0-1 站)                  │
│  ├─ Context (第 2 站) [可下钻]          │
│  │  ├─ BM25 词面召回                    │
│  │  ├─ 向量语义召回                    │
│  │  └─ 融合排序                        │
│  ├─ Loop (第 3-4 站) [核心循环]         │
│  ├─ Memory (第 5 站)                   │
│  └─ Graph (第 6 站) [可下钻]            │
└─────────────────────────────────────────┘
```

**交互特性**：
- 点击展开/折叠：`250ms` 高度动画
- 当前节点高亮：左侧 `3px` 强调色条
- 键盘导航：`↑↓` 移动，`Enter` 选中，`→` 展开，`←` 折叠

### 4.2 数据流控制器（Flow Controller）

**灵感来源**：Bencho.dev 的 Step player + Progress tracker

```
┌─────────────────────────────────────────┐
│  ◀◀  ▶/⏸  ▶▶  ⏹  │  1× 2× 0.5×  │  ────────○────  │  Step 3/7  │
└─────────────────────────────────────────┘
```

**状态机**：
```javascript
const FlowState = {
  IDLE: 'idle',       // 初始静止
  PLAYING: 'playing', // 播放中
  PAUSED: 'paused',   // 已暂停
  STEPPING: 'stepping' // 单步执行
};
```

**动效参数**：
- 播放/暂停切换：`150ms` 图标交叉淡化
- 进度条更新：`transform: scaleX()` 逐帧
- 步骤跳转：`300ms` 平滑过渡
- 速度切换：`120ms` 背景色变化

### 4.3 智能悬浮卡（Smart Hover Card）

**灵感来源**：Bencho.dev 的 Liquid tooltip + Profile hover card

```
┌─────────────────────────┐
│  Context 装配与检索      │
│  Budget + Hybrid RAG    │
│  ─────────────────────  │
│  在有限上下文窗口内按    │
│  优先级装配锚点...       │
│                         │
│  [B,C,H,W] 第 2 站      │
└─────────────────────────┘
```

**定位逻辑**：
- 默认右下方偏移 `(18px, 18px)`
- 边界检测：距右边缘 `< 320px` 时改为左侧
- 变换原点：`transform-origin: top left`（从触发点生长）

### 4.4 命令面板（Command Palette）

**灵感来源**：Bencho.dev 的 Command bar

```
┌─────────────────────────────────────────┐
│  🔍 搜索模块、架构或操作...              │
├─────────────────────────────────────────┤
│  📊 切换到 Transformer 架构              │
│  🎯 跳转到 Context 装配模块              │
│  ▶️  播放数据流                          │
│  🌙 切换夜间模式                         │
└─────────────────────────────────────────┘
```

**快捷键**：
- `Ctrl/⌘ + K`：打开/关闭
- `↑↓`：导航
- `Enter`：执行
- `Esc`：关闭

### 4.5 缩略导航图（Minimap）

**灵感来源**：Bencho.dev 的 Split view + Resizable panels

```
┌─────────────┐
│  ┌───┐      │  ← 当前视口框
│  │   │      │
│  └───┘      │
│             │
│  [完整架构]  │
└─────────────┘
```

**交互**：
- 点击定位：`300ms` 平滑滚动
- 拖拽视口框：实时更新主画布
- 缩放指示：显示当前缩放级别

## 五、交叉比对报告

### 5.1 主站点 vs Studio 工作站

| 维度 | 主站点 | Studio 现状 | 优化方案 |
|-----|--------|------------|---------|
| **设计目标** | 长文阅读、低干扰 | 交互探索、高信息密度 | 保持差异，统一 Token |
| **字体系统** | Georgia + Segoe UI | Source Serif 4 + Source Sans 3 | 统一中文回退栈 |
| **主题支持** | Light/Night 完整 | 仅 Light | 同步 Night 色板 |
| **动效语言** | `--ease-out`、按压缩放 | 不统一、无规范 | 复用主站 Token |
| **组件状态** | `.is-active`、`.is-neighbor` | 内联样式、无状态类 | 统一状态命名 |
| **可访问性** | 完整键盘支持 | 仅鼠标交互 | 补齐 ARIA + 键盘 |

### 5.2 与参考产品的对比

| 特性 | Distill.pub | Claude Docs | Bencho.dev | Workbench 目标 |
|-----|------------|-------------|-----------|---------------|
| **图文联动** | ✅ 强耦合 | ⚠️ 弱 | ❌ 无 | ✅ 公式/图联动 |
| **交互复杂度** | 高（学术） | 低（文档） | 中（组件） | 中（探索） |
| **动效克制** | ✅ 服务理解 | ✅ 极简 | ⚠️ 展示性 | ✅ 功能优先 |
| **离线可用** | ✅ 是 | ✅ 是 | ❌ 需网络 | ✅ 必须 |
| **移动端** | ⚠️ 部分 | ✅ 完整 | ✅ 完整 | ✅ 响应式 |

### 5.3 不同架构展示策略

| 架构类型 | 核心特征 | 推荐视图 | 关键交互 |
|---------|---------|---------|---------|
| **LLM Agent** | 五层嵌套、循环回流 | 流程图 + 嵌套容器 | 回环计数、门禁高亮 |
| **Transformer** | 双栈注意力 | 注意力矩阵 + 流程图 | Q/K/V 来源追踪 |
| **ResNet** | 残差旁路 | 层级图 + 旁路弧线 | 阶段缩放、捷径高亮 |
| **ViT** | Patch 序列 | 网格图 + 序列流 | Patch 动画、CLS 追踪 |
| **SegFormer** | 多尺度金字塔 | 泳道图 + 汇流 | 并行分支、汇合等待 |
| **SCENet** | 双分支对齐 | 双轨图 + 训练/推理切换 | 分支对比、阶段切换 |

## 六、实施路线图

### Phase 0: 紧急修复（P0）
- [ ] 修复论文抽屉报错（3 个架构）
- [ ] 补齐缺失模块详情（8 个节点）
- [ ] 修复数据流跳步问题（7 处非直连）
- [ ] 实现真正的单步/暂停控制
- [ ] 移除 Google Fonts 外链

### Phase 1: 设计系统统一（P1）
- [ ] 建立全局动效 Token
- [ ] 统一 Light/Night 主题
- [ ] 清理重复 CSS 规则
- [ ] 移除 JS 内联样式
- [ ] 实现响应式布局

### Phase 2: 核心交互升级（P2）
- [ ] 实现原位下钻（View Transitions）
- [ ] 添加命令面板（Ctrl+K）
- [ ] 实现智能悬浮卡
- [ ] 添加缩略导航图
- [ ] 完善键盘导航

### Phase 3: 特色视图开发（P3）
- [ ] Transformer 注意力矩阵视图
- [ ] ResNet 残差层级视图
- [ ] SegFormer 多尺度泳道视图
- [ ] LLM Agent 嵌套容器视图

### Phase 4: 主站集成（P4）
- [ ] 主站添加入口卡片
- [ ] 实现主题同步
- [ ] 添加返回导航
- [ ] 浏览器兼容性测试

## 七、验收清单

### 功能验收
- [ ] 6 个架构全部可正常浏览
- [ ] 所有 51 个主节点可点击查看详情
- [ ] 数据流播放/暂停/单步/停止正常
- [ ] 下钻/返回动画流畅
- [ ] Pro/Teach 模式切换同步更新

### 视觉验收
- [ ] Light/Night 主题切换无闪烁
- [ ] 所有文字对比度 ≥ 4.5:1
- [ ] 动画时长符合规范（150-450ms）
- [ ] 按压反馈统一（scale 0.96）
- [ ] 圆角/阴影/边框符合规范

### 可访问性验收
- [ ] 键盘可访问所有交互元素
- [ ] 屏幕阅读器可识别节点
- [ ] 减弱动效模式下功能正常
- [ ] 焦点管理正确（下钻后焦点位置）
- [ ] ARIA 标签完整

### 性能验收
- [ ] 首屏加载 < 2s
- [ ] 动画帧率 ≥ 60fps
- [ ] 离线环境下功能完整
- [ ] 移动端响应式正常

## 八、参考资源

- [Bencho.dev](https://bencho.dev) - 微交互组件库
- [Distill.pub](https://distill.pub) - 学术可视化最佳实践
- [Claude Docs](https://code.claude.com/docs) - 文档设计规范
- Skill Library: `better-motion`, `better-ui`, `better-accessibility`
- React Bits: 223 个动效组件（设计理念参考）
