# 随手记里的高质思路与术语汇总

范围：前两轮全量复筛随手记文本 409 条（其中 100 字以上 144 条），加上第三批 2026-12-21 的 23 张截图与粘贴文本，第四批 2026-12-21 的链接、X 帖、短链与口述文本，以及第五批 2026-12-22 的两条口述知识点（盘点见 [`prompt_lab/batches/notes_batch3.md`](../batches/notes_batch3.md)、[`prompt_lab/batches/notes_batch4.md`](../batches/notes_batch4.md)、[`prompt_lab/batches/notes_batch5.md`](../batches/notes_batch5.md)）。凡是能写成完整提示词的已入 [`library.md`](../library.md)（NOTE-01 至 NOTE-31）；本文件只放非提示词形态的术语表、工作原则、流程、经验短句、热点概念、资源索引与文章线索，避免把笔记硬塞成低质条目。

## 一、Vibe Coding 设计交互词汇（85 个）

来源：随手记转发的 X 帖（@xulijian1994），原文重复粘贴两遍，下面合并去重。用途：向 AI 描述界面效果时，用准确术语替代“那种高级的感觉”。

- **视觉风格**：Bento Grid（大小不一的卡片布局）、Glassmorphism（半透明磨砂玻璃）、Neumorphism（柔和浮出立体）、Claymorphism（黏土圆润立体）、Neobrutalism（粗黑边、高饱和、硬阴影）、Mesh Gradient（多色融合网格渐变）、Aurora Gradient（极光流动渐变）、Film Grain（胶片颗粒）、Halftone（圆点复古印刷）、Duotone（双色重渲染）
- **光影与质感**：Glow Effect（边缘柔光）、Inner Shadow（内凹阴影）、Layered Shadows（多层阴影）、Ambient Shadow（环境柔影）、Backdrop Blur（背景模糊）、Spotlight Effect（鼠标聚光）、Gradient Border（渐变边框）、Specular Highlight（表面高光）、Chromatic Aberration（边缘红蓝分离）、Liquid Glass（液态玻璃折射）
- **动画效果**：Staggered Animation（错峰依次出现）、Spring Animation（物理弹性）、Easing（缓动加减速）、Fade In（淡入）、Slide In（滑入）、Scale Animation（缩放动效）、Morphing（形状渐变）、Shared Element Transition（共享元素过渡）、FLIP Animation（位置尺寸平滑过渡）、Overshoot（过冲回弹）、Hitstop（命中停顿）、Impact Frame（碰撞高反差帧）
- **鼠标交互**：Magnetic Button（按钮被鼠标吸附）、3D Tilt（卡片立体倾斜）、Hover Reveal（悬停显示）、Hover Lift（悬停抬升）、Cursor Trail（鼠标轨迹）、Custom Cursor（自定义指针）、Image Magnifier（悬停放大）、Ripple Effect（点击水波）、Particle Trail（粒子拖尾）、Cursor-following Gradient（光斑跟随）
- **滚动效果**：Parallax Scrolling（视差滚动）、Scroll Reveal（入屏动画）、Scroll Snap（滚动吸附）、Scroll-driven Animation（滚动绑定动画）、Sticky Scroll（滚动固定）、Horizontal Scroll（横向滚动）、Scroll Progress（阅读进度）、Scroll Scrubbing（滚动拖动动画进度）、Scrollytelling（滚动叙事）、Infinite Scroll（无限加载）
- **文字效果**：Kinetic Typography（动态文字）、Typewriter Effect（打字机）、Text Scramble（字符乱码归位）、Gradient Text（渐变文字）、Text Reveal（遮罩显现）、Text Marquee（跑马灯）、Count-up Animation（数字滚动）、Variable Font Animation（字重字宽动画）、Text Stroke（文字描边）、Glitch Effect（故障闪烁）
- **页面布局**：Masonry Layout（瀑布流）、Split Screen（分屏）、Asymmetric Layout（非对称排版）、Hero Section（首页主视觉）、Sticky Navigation（固定导航）、Responsive Grid（响应式网格）、Floating Action Button（悬浮主按钮）、Bottom Sheet（底部面板）、Drawer（侧边抽屉）、Lightbox（暗底放大预览）
- **操作与交互**：Command Palette（快捷键命令面板）、Drag and Drop（拖拽）、Autocomplete（输入补全）、Debounce（停止输入再执行）、Inline Editing（就地编辑）、Progressive Disclosure（渐进式披露）、Undo Pattern（短时撤销）、Long Press（长按触发）、Swipe Actions（滑动快捷操作）、Rubber Banding（边界回弹）、Coyote Time（离地宽限起跳）、Optimistic UI（先显示成功再确认）、Perceived Latency（可感知延迟优化）

## 二、设计需求的口语 → 专业术语对照

来源：随手记 2026-12-15。写需求或让 AI 做界面时，直接用右列术语。

| 口语说法 | 对应术语或动作 |
|---|---|
| 重新设计，不要简单迁移 | 端到端重构（end-to-end redesign）；按设计系统重做信息架构与视觉层 |
| 统一设计语言、风格、动效 | 设计系统（design system）：设计令牌、组件规范、排版尺度、动效规范、状态规范 |
| 太粗糙 | 视觉层级、网格与间距节奏、字体尺度、细节打磨不足 |
| 内容不齐全、没梳理完整功能 | 文档覆盖率与信息架构（IA）完整性；按用户任务与功能模块做文档盘点 |
| 括注和解释太密 | 信息密度与冗余注释治理；渐进式披露（progressive disclosure） |
| 这个颜色竖条不要 | 移除装饰性强调条、callout 左侧色条与边框条 |
| 去抓取大厂文档设计做对照 | 竞品基准分析（benchmark audit）与设计拆解（design teardown） |
| 不要偷懒省事 | 完整交付闭环：调研、方案、实现、构建验证、真实交互验收 |

补充两则同主题随手记：AGENTS.md 里可直接加 “Avoid unnecessary secondary labels and descriptions. Let the layout do the explaining.”；中文版为“避免不必要的辅助标签与说明。让布局本身发挥解释作用”。

## 三、流程与原则

### 1. 网传“一周写完 SCI”七步流程

来源：随手记 2026-10-04，原文带夸克网盘链接与“Codex /goal 两小时”说法，**未核实**，只当流程框架，不当作效果承诺。

1. 环境 + 问题锁定：用追问把研究问题压成一句话，明确 gap 类型与初步检索策略。
2. 文献调研：只让模型生成检索策略，文献必须可点开可核实，产出可验证文献库与贡献摘要。
3. 数据分析 + 图表：数据、脚本、图三者对应，图表可复现。
4. 论文框架：三级大纲 + 证据映射表，每个论点对应证据编号。
5. 写作：按大纲写 Markdown 再入 LaTeX；Results 读真实结果文件，不手抄数字。
6. 交叉审稿：换另一个模型独立挑错，迭代多轮并核查引用真实性。
7. 格式与投稿：编译、检查 PDF 与图表，准备 Cover Letter、AI 使用披露与补充材料。

### 2. 项目评审 rubric（技术类项目，满分 100 + 加减分）

来源：随手记 2026-07-31 的完整评分表。

| 一级维度 | 权重 | 二级项（分值） |
|---|---|---|
| 技术实现与工程质量 | 40% | 算法模型与效果 15、数据工程 8、工程化与部署 10、性能与稳定性 7 |
| 业务价值与场景落地 | 30% | 需求与痛点匹配 8、场景落地完整度 10、价值量化与商业化 12 |
| 创新能力与技术壁垒 | 20% | 创新层级与质量 12、技术壁垒与护城河 8 |
| 项目完整性与交付质量 | 10% | 文档体系 5、实验与复盘 3、交付演示 2 |
| 加减分项 | ±10 | 端侧轻量部署、开源规范、合规隐私、竞赛或专利、多模态实质协同、内容安全与幻觉抑制加分；纯套壳 API、数据泄露或过拟合、无量化指标、无法复现、无风控减分；总分封顶 100、保底 0 |

每个二级项下另有 5 分档 / 3 分档 / 1 分档的行为锚点，适合作为评委打分或让 AI 生成自评表的底稿。

### 3. 游戏科学内部工作原则十条（摘要）

来源：随手记 2026-08-27 转发的《黑神话：钟馗》随想，对做产品与做研究同样适用。

1. 首先打动自己：自己作为用户也认可，直觉才不会迟钝。
2. 再找外部交集：先打动和团队趣味相近的人，比讨好所有人高效。
3. 发现亮点先于消灭缺陷：先回答“有什么体验只有在我这里才能得到”。
4. 可体验的版本胜过满纸雄文：判断风险靠跑起来之后的真实反应。
5. 好玩是目标，也是底线。
6. 美无定式：不断探索新的表达，而不是找一套万能美学公式。
7. 走投无路就提升已被验证亮点的密度。
8. 起点看最高，终点当领跑：研究标杆的工艺与标准，但最终要建立自己的尺度。
9. 难能可贵：护城河是难以被轻易取代的价值。
10. 理念廉价，贯彻理念的行动可贵；行动和现实碰撞后才能修正理念。

## 四、经验短句与提示词片段

- 根因优先：“比起问题的修复我更关心问题出在哪里，以及为什么前面那么多轮的任务都没有对此进行修复，同时思考以后如何避免，能够长期维护优化并完整落地。”（随手记 2026-12-11 / 12-15 两版）
- 先调研再裁决：“这需要你调研后再思考合理的解决方案，先调研学习，看是否是真的需要裁决，为什么需要裁决，没有其他办法了吗？”（随手记 2026-11-26）
- 工程纪律段子：探针、快照、证据、门禁、夹具、哈希、冒烟、基线、89 个门禁、全量 dry-run、验收矩阵——可当交付清单的检查项来源（随手记 2026-11-06）。
- 视频主体替换提示词片段（随手记 2026-10-02，98 字）：保留视频 1 原视频全部动作、运镜、特效、镜头角度、场景与光影，将画面中的主角人物分别替换为 @图片1、图片2，写实风格，五官清晰，肢体比例正常，画面流畅，色调和原视频保持一致，比例 9:16。

## 五、求职类提示词索引（未入 prompt 库）

随手记里有一组 WorkBuddy 案例与提示词，质量不错但主题偏个人求职、部分依赖平台 Skill 或工作台链接，不单独立库（其中“招聘信息检索与统计核验”已提炼为 NOTE-18）。需要时可从这里翻原句。

| 主题 | 可借鉴结构 |
|---|---|
| 简历去 AI 味优化（211 字） | 目标岗位 + 标准简历格式 + 成果量化 + 一页 A4 + Markdown 输出 |
| 腾讯校招简历优化（361 字） | 先追问缺什么 → 拆 JD 关键词 → 诊断问题 → STAR 改写两段经历 → 投递前检查清单；禁止虚构项目或数据 |
| 腾讯校招岗位匹配（400 字） | 先问条件 → 只用官网真实岗位与 JD → 推荐 3–5 个岗位并写风险点 → 拆解硬条件与加分项 → 7 天准备计划 |
| 批量发送个性化面试邀约 | 名单表 + 逐人变量 + 发送状态汇总 |
| 面试评估表 / 面试题库 | 六维或分层题库 + 统一 1–5 分档 + 加权汇总 + 录用建议 |
| 秋招投递记录工作台 | 四个板块 + 状态流转 + 截止提醒 + 搜索筛选 + 数据表与双向同步 |
| 校招简历适配 JD | JD 关键词覆盖率、经历重排、要点重写、事实/语气/技能三层防幻觉审计 |
| 简历诊断 74 分 / 优化 46→过筛 | 确定性维度得分 + 分档规则 + 逐条建议 + 前后对照，量化结果用占位数字并提示替换真实数据 |

## 六、许愿式编程（Wish Coding / Wish-Driven Programming）

2026 年被反复提到的热概念：用户只给一句话、几张参考图或极少素材，模型自己拆任务、写代码、运行验证，最后交付一个能跑的项目。蚂蚁灵光在 2026 年 4 月把它叫作 Wish Coding（意图编程）（S75）；2026 年 10 月 17 日 DeepSeek 更新 V4.1-Flash-1017 时官方用词是“许愿式编程”，强调在较少提示词、极短交互轮次下从零构建完整项目（S74、S76）。这个词最早是网友对“帮我做个 xxx”式模糊许愿的调侃（S76）。

随手记里的原材料：NOTE-09（网页复刻，8890 字英文规格压缩到 893 字）、NOTE-10（一句话做 SaaS 工作台）、NOTE-12（长提示词搭多模块工作台）、NOTE-11（不增资源不降功能提升 100 倍，先给方案不改代码）。共同点是目标先行，让模型自己拆任务、选路径、实现并自测到能运行。

许愿式编程与“许愿式抽盲盒”的分界在验收：

- **许愿成功版**：愿望说清做什么、给谁用、硬约束；有验收器（能运行、能点击、测试或 rubric）；给出自主范围（架构、选型、实现路径任选）。人在头尾介入，中间少打断。
- **许愿失败版**：只有一句“帮我做个工具”，使用对象、场景、功能和验收都没定，结果只能开盲盒（S76）。
- **行业里的补丁**：Spec Coding / 目标模式先把需求、接口、边界与验收写进规格再执行（S77）。两种思路可以并着用：许愿降低表达门槛，验收补上可验证性。

把愿望写成可验收任务的最小模板（从 NOTE-10、NOTE-11、NOTE-12 收拢）：

```text
版本：v2
# 愿望与验收
我想做 {{wish}}；使用者 {{user}}；核心场景 {{scenario}}；硬约束 {{constraints}}；验收标准 {{acceptance}}。
# 自主范围
你可以自主决定 {{autonomy}}；中途只在 {{checkpoints}} 向我确认；遇到 {{stop_condition}} 停下来汇报。
# 交付
先给 {{plan}}，再交付 {{deliverables}} 与自检表；所有演示数据标注为虚构示例；缺失信息写“未提供”，不得编造。
```

## 七、随手记收藏的 Agent 文章线索（仅标题）

以下为随手记卡片里的文章标题与日期；正文未抓取，留着按需逐篇检索。

- 2026-09-13｜都 Agent 时代了，我还是想分享给你这 12 个我最常用的 Prompt。
- 2026-10-28｜一文读懂小红书推荐系统评测 Agent 实践
- 2026-11-04｜开源我这折腾了 1 年的“Agent 自动化系统”
- 2026-11-04｜让 AI 学会审美、建模和剪片：我收藏夹里的 14 个开源 GitHub 仓库
- 2026-11-06｜探针、快照、证据、门禁、夹具……（工程验收段子）
- 2026-11-11｜看完我的 AGENTS.md（本文件中的每一条规则都是强制性的）
- 2026-11-11｜多 Agent 协作的下一场竞争，不在模型，而在上下文（Siboot 协作产品哲学）
- 2026-11-17｜登上 GitHub Trending｜腾讯开源 LoopForge（云端自进化研发平台）
- 2026-11-23｜毫无保留地分享一下，我是如何让 Claude、GPT 和 Gemini 完美协同的（赛博管理学）
- 2026-11-25｜CodeBuddy 三位一体 AI 全栈开发落地实践（从需求对齐、方案决策到可信交付）
- 2026-11-26｜好用的文献阅读工具分享（已转化为 NOTE-16）

## 八、学术写作与设计评审笔记（2026-12-21 批次）

### 1. 论文语言检查四条

来源：2026-12 截图《研究笔记 / 论文语言检查》。高密度名词短语公式为“条件 + 范围 + 来源 + 状态 + 操作 + 对象”。四条检查：复合形容词过多；抽象形容词叠加；编造专业术语，无稳定出处就改；段落缺上下文。可并进 `NOTE-14` 的润色流程。

### 2. 英文去 AI 味两条指令

来源：2026-11 截图（啃吾栗）。其一，重复句式、多余连接词与刻板表达改成简洁学术英语，保留原意与逻辑。其二，句子通俗化：清晰易懂的学术英语，主语明确，拆长难句，措辞准确，保留专业术语。做法：标出所有连接词逐个删改，如 Practically 改 In practice，However 视语境改 But，Significant 不反复用；复合长句拆成两三句；主动被动交替。

### 3. 论文格式修改指令要点

来源：2026-11 截图（宏），截图部分缺失。给学校格式要求文档，要求读完严格按标准执行，不虚构，不确定可咨询；对尚未调格式的 Word 文档给明确修改步骤与修改内容，顺序与细节包括页边距、章节字体大小、字体、字号、间距；仔细读，不漏重点；参考图缺信息去查。未读到参考图与后半段，未成条。

### 4. 开题报告五段与文献综述原文组装

来源：2026-12 截图（厄加特特），完整提示词见 `NOTE-21`。开题报告五部分：研究背景；研究意义，分理论意义与现实意义；国内外研究现状，即文献综述；研究内容与研究框架，可按 1 绪论、2 理论基础、3 现状、4 问题与成因、5 对策、6 结论展开；研究方法；参考文献 20 至 30 篇，近 3 至 5 年，核心期刊优先，硕博论文别太依赖。文献综述步骤：批量下载后让模型分类并说明分类标准；从参考文献原文摘录组装综述，不得擅改，引用必须标出，同一文献不得连续两句；按章节补全并举例。

### 5. AI 生成顶级 UI 的六步方法

来源：2026-10 截图 3 张（油欧呦视频笔记，转述苹果工作十余年设计师安舒奇玛拉的方法，原视频 `https://www.bilibili.com/video/BV1nbe16SESV/`，未核实）。空上下文评审部分已成条为 `NOTE-23`，其余五步记在这里：

1. 模型输出趋同的原因：预测平均值加上人类反馈偏好安全落俗，要把它推离可预测范围。
2. 双钻石两轮循环：发散找问题，聚焦核心问题，发散解法，聚焦并交付。
3. 跳出趋同的三招：给种子串，字符串种子决定配色、布局与字体；或直接点明差异维度，要求 4 种不同字体、配色与布局；或给具体风格指令，如像素风、等轴微距城市、不和谐的秩序。先要意向，多给想法少给细节，意向成型后再写完整提示词。
4. 空上下文评审：见 `NOTE-23`。评审上下文短可换更强模型，执行交给便宜快的模型；建议要具体到能执行，可写伪代码；9 分以上才算完成，改到过线为止。
5. 素材扩展：把图片、着色器与 3D、绿幕视频动画补进设计。
6. 删到只剩有用的部分：图标含义不直观就保留文字或悬停提示；指令要具体，如“图像中心网格”胜过“追求真正的极简”；缺少文字时描述性文案要去掉。

## 九、语域错配与机检代号表

来源：用户粘贴文本，仓库内此前未出现。用于给“说不清哪里怪”的文稿指派可讨论的术语，也适合做机器检查的词表雏形。

| 你感受到的 | 可用的术语 | 机检代号 |
|---|---|---|
| 引用集中前部 | 引用密度分章失衡（citation skew）、文献支撑贯穿性不足 | S1 |
| 历史、早期、内部版本话语 | 时间锚定（temporal anchoring）、版本化叙事、工程口径语汇泄漏 | S3/S4/S5 |
| 括号注释太多 | 括注密度（parenthetical density）、插入语补充、解释过密 | S2 |
| 说不清的整体怪异感 | 语域错配（register mismatch）、AI 笔迹（词表命中加密度偏离的组合） | S1 至 S6 汇总 |

说明：原表只列了 S1、S2 与 S3 至 S5 的组合，S6 单独含义未给出，标待补；尚无检测脚本，标待验证。

## 十、后端与界面工程词汇（2026-12 批次）

### 1. 让后端更出色的 23 个关键词

来源：2026-12 截图，swyx 引用 lauren 2026-12-03 帖文，仅登记原词。effect-ts、审计日志、本地优先、Cloudflare、功能开关、Gemini Neon、可观测性、上下文层、事件溯源、身份认证与授权之别、持久化对象、混沌工程、异常检测、个人身份信息与密钥脱敏、模式版本管理、数据库查询批处理、NSA CNSA 套件 2.0、显式状态机、可组合的基础组件、工作流编排、主动处理复数形式、控制平面与数据平面之别、I/O 密集型与计算密集型之别。

### 2. 弹出提示组件选型

来源：2026-10 截图（Ludi），正文被截断。已读到的内容：鼠标放上出现、移走消失的小字是 tooltip；一闪而过的是 toast；另有挂顶提示类。内容少时用弹窗，宽度三档 400、520、720；弹窗、抽屉、页面按内容量与任务深度选型；末尾有 3 条防坑铁律，截图未读全，未成条。

### 3. 前端实现推荐技术栈

来源：2026-10 截图（程序员晓刘），完整提示词见 `NOTE-22`。组件与交互：shadcn/ui、Radix UI、Magic UI、Aceternity UI、Lucide React、Motion、react-resizable-panel、dnd-kit。样式与状态：Tailwind CSS、Zustand、TanStack Query、Recharts。统一要求：优先复用成熟组件库；设计语言统一；依赖按需；功能含响应式、交互反馈、加载、错误、空状态。

## 十一、元提示词与协作（2026-12 批次）

- **把任务做透四问**（2026-10 截图，数字生命卡兹克）：I want a deeper version of this task, not a bigger one. Before rewriting it: (1) say what a top professional in this field would do here that I'm not asking for; (2) name the rawest material they would start from instead of what has already been digested for me; (3) name the specific methods and tools they would use; (4) say what, other than you or me, would show the result is right. Then rewrite my prompt to ask for exactly that. 与 `CHAT-05` 前三问近似，第 4 问强调外部验证物，只登记不建条。
- **术语反馈问句**（2026-12 截图，Rhys）：讨论结束时追问“我本可以改用哪些特定领域的术语，来更清楚地给出反馈？”可拼进评审或复盘提示词的结尾。
- **全项目体检**（2026-11 截图，Alex Albert，2026-11-10，58.4 万查看）：读整个项目，找出损坏、不一致、低效或不再需要的东西；修复确信的部分，其余列出供审查。已整理为 `NOTE-24`。
- **认知负担减负**（2026-11 截图，Alex Finn，2026-11-11，8.8 万查看）：合作目标是减轻认知负担，完成更多工作但减少个人投入；据此提议做哪些系统、构建哪些子代理、创建哪些例程。已整理为 `NOTE-25`。
- **MiniMax Code 效率报告线索**（2026-12 截图，未核实）：53 页报告《MiniMax Code: Harness Engineering for Agent Efficiency》，arXiv `https://arxiv.org/abs/2612.13801`；三层效率为 Token Efficiency、Attention Efficiency、Leverage Efficiency；相比 Claude Code 省 57% tokens（20.7M 对 48.2M 每任务）；定义 “efficiency = accepted work per unit of scarce resource”。Token 项含 quadratic context re-reading、Prefix Freeze、Tool Search、PTC、CLI/UI；Attention 项含 One thread、只在关键决策停、Coordinator、Non-blocking、Self-check；复利项含 fixed focus 后打包已验证流程。数字与编号来自截图转述，未打开原文核对，只作线索。

## 十二、第四批外部资源索引（2026-12-21）

全部条目已联网核验（`evidence/batch4_links_snapshot.json`，2026-12-21 快照）；star 数与归档状态为快照值。带 S 编号的已登记 `docs/sources.md`。

### 1. 设计与前端资源（8 个）

来源：用户粘贴清单，核验后补全站点定位。

- Scrolltide（`https://scrolltide.co/`）：滚动驱动网站模板与 AI 提示词库；子页含组件提示词（`/components`，200+ 动画 UI 组件）、着色器背景（`/shaders`，270+ WebGL 背景）、整屏界面（`/ui`，仪表盘与 App 界面）。组件与着色器为付费档权益。
- Navbar Gallery（`https://navbar.gallery/`）：600+ 真实站点导航栏，按类型与样式归档。
- Footer.design（`https://footer.design/`）：页脚设计画廊。
- Refero Styles（`https://styles.refero.design/`）：真实网站风格与 AI 可读的 DESIGN.md 文件库，可查截图、配色、字体与间距。
- Lucide（`https://lucide.dev/`）：开源图标库；Lucide React 已在 `NOTE-22` 技术栈里。
- pen.dev（`https://www.pen.dev/`，S97）：Claude / ChatGPT design canvas，和 agent 一起设计、在画布上改、再回到代码。

用途：`NOTE-09` 网页复刻与 `NOTE-22` 前端实现的参考来源；先看结构与风格，不直接照搬付费模板。

### 2. 提示词、评测与工程工具

- Copybook（`https://copybook.page/`，S80）：面向 coding agent 的复制粘贴提示词与 skills 站，页面自述 185K+ saves。
- prompts.chat（S87，180,460 star）：原 Awesome ChatGPT Prompts，社区提示词集合，可自托管。
- deepeval（S84）：LLM 评测框架；garak（S85）：LLM 漏洞扫描器；promptfoo 仓库（快照）：提示词 / Agent / RAG 测试与红队扫描，文档已登记为 S37。
- Freehand（S86，arXiv 2612.02442v2）：只给模型 shell、自有记忆与计量的通用 harness，论文自述在五个领域、三个前沿模型家族上评分更高、成本更低；未复现，只作第 4 站外部对照。
- The bitter lesson for agent memory（S94，Hatchery，2026-12-02）：让 agent 直接对自有事件日志做 SQL / FTS5 查询，在多个记忆基准上达到或超过专用记忆系统；提出 L0 热缓存 / L1 索引 / L2 事件日志三层结构。作者自述，未独立复现，只作第 5 站外部对照。
- Spanner Code Graph（S78）：给编码 agent 的企业代码库上下文；dsh 相关插件两条：PixVerseAI 的 `plugin/dsh`（S82）与 Minglink/dsh-infinite-gen-n（S83）；jailbreaks（S98，只登记不引用内容）；heretic（S89，免训练模型改写，已归档）。
- 其他线索：mitnc 许可文本（S81，MIT + NO CLAUDE License）、hello-agents 中文教程（S79，90,428 star）、DoubaoWorkGuide（S88）、My AI Handbooks（S95）、qoder-trae-workbuddy-switch（S96）、digital-human-koubo（S90）、openmotion（S91，开源动效图形）、OpenMAIC（S92，AI 互动课堂）、MinerU 在线解析（S93，PDF / Office / 图片转 Markdown）、Beav（S99，小红书 AI 运营工作台）。

## 十三、写作、协作与工程方法笔记（2026-12-21 第四批）

- **精简思考指令**（用户粘贴原文）：Minimize thinking tokens. Reason only as much as necessary. Do not loop, re-evaluate correct ideas, or generate long theoretical discussions. Prefer action and verification over endless deliberation. Be concise in both thinking and final response. 另附两条运行纪律：动手前完整阅读 governing SOP / 政策 / 约束；交付前逐项自查不留规则与例外。未成条原因：通用运行纪律，无可参数化的任务形态；可拼进系统提示的末尾。
- **两条纠错分流**（用户粘贴）：能用机器拦的，加硬检查：补一条单测 / E2E、类型约束、Linter、Hook 或 CI，下次再犯直接报错卡死；属于偏好或约定的，补前置规则：直接写进 CLAUDE.md / AGENTS.md 或对应的 Skill，让它动手前就知道，别等写完再返工。与 `research/agent_surface_and_rea/` 的指令面治理同一方向：可机检的进代码，剩下的人工判断才留文本。
- **思维碎片化成因**（用户口述旁注）：可能涉及个人、家庭、环境、社会、时代等多个因素。未成条，留作 `NOTE-26` 口述材料与后续写作的提纲线索。
- **口述到文章的分工**（见 `NOTE-26`）：作者负责上限与下限里的人工判断，模型负责拉高上限、主动挑战与跨领域连接；初稿大胆，定稿由作者删减。
- **最近发展区每日文章**（见 `NOTE-27`）：know more words / concepts / mental models = you can describe your vision more clearly；难度动态调整，配案例、反问与跨学科联想，主体性不外包。

## 十四、输出约束与精准名词（2026-12-22 第五批）

- **写清期望的长度或格式**（用户口述，B5-01）：「在提示词中明确期望的长度或格式，可以让回答更简洁」。做法是把“简洁一点”换成可检查的约束：不超过 200 字、3 条要点、每条一句、先结论后理由，或固定为表格 / JSON。与第 1 站讲义 §2 的「格式」要素同向：能写数字就不写形容词。库里已有同类写法，如 `CHAT-04`「不超过 3 句」、`NOTE-17`「每条不超过三点」、`CHAT-05`「给四问加字数上限」。注意与 `prompt_lab/notes/synthesis.md` 第七节「长度账」区分：那里算的是提示词本身的字数，这里约束的是模型回答的长度。
- **精准名词**（用户口述，B5-02）：「多接触各类精准名词能够更好的工作」。名词是压缩后的概念与验收口径，说得出名字才提得出可执行的要求（用法见 `research/agent_surface_and_rea/85个界面交互术语.md`：「术语 + 行为 + 验收」）。可操作的做法：遇到说不清的感受，先找领域术语命名，再查定义、反例与边界；讨论结束时用本文件第十一节「术语反馈问句」，让 AI 指出本可换用的领域术语。现成词表见本文件一、二、九、十与 `research/agent_surface_and_rea/85个界面交互术语.md`。

## 十五、外部机制思路与精准名词补充（2026-12-23 第六批）

- **Skill 自进化的“批判 vs 把关”分工**（来源：S116，arXiv:2612.13587v1）：在没有外部自动验证器的专业任务里，用 LLM 轨迹批判（trajectory critique）+ 成对验证（pairwise validation）也能做技能自进化，但两者职责不能混——**批判决定能学到什么，验证决定保留什么**。批判质量看 grounded 覆盖、召回/精确率与低矛盾率（net grounded coverage），不是召回越高越好（Claude Opus 5 召回 88.2% 但矛盾率 40.8% 反而拉低净覆盖）；验证器选错会把本来有效的增益抹掉。这正好给第 4 站“反思—验证外循环”补了一个细粒度反例：没有独立强验证时，多反思几轮也可能是在往 Skill 库里写偏差。论文未在本平台复现，数字为论文口径 `【文】`。
- **“记忆无发生次数契约，去重就是赌博”**（来源：S115、S127）：记经验前先问底层账本按什么去重——按 `occ_id`（发生次数）才能把“宿主重放”与“用户又说了一遍同样的话”分开；给经验标 E0–E4 证据等级（MisakaNet，S127），比只在文本里写一句“这条很重要”可检验得多。

### 1. 可复用的精准名词速查（术语 → 可执行判断）

呼应 B5-02“多接触精准名词”，以下名词均来自本批已核一手来源（S109–S120），可在评审提示词与复盘里直接指名使用：

| 英文术语 | 中文建议译名 | 评审时怎么用（比形容词更可查） |
|---|---|---|
| Keep / Carry / Decide / Emit failure | 漏办 / 错值传递 / 决策错 / 发出错 | 复盘长程失败先标最早断在哪一环，不笼统称“模型记性不好” |
| Compaction direction drift | 压缩方向漂移 | 检查摘要是否把“待验证的问题”写成了“已证伪的结论” |
| Explicit statement vs Implicit consequences | 显式陈述载体 / 隐含后果载体 | 压缩交接包问自己：“只留后果文字，下个窗口还能知道为什么这么做吗” |
| Prefix cache rent vs Sweep price | 缓存租金 vs 清扫重算价 | 删上下文前算：这段死数据还要用几轮才抵得上打断缓存重算后缀的钱 |
| False Memory Resistance (FMR) | 假记忆抵抗率 | 测记忆库时专门喂“AI 自己提的、用户没确认的选项”，看会不会入库 |
| Occurrence vs Content identity | 发生次数身份 vs 文本内容身份 | 幂等与去重检查：“同 ID 重放”和“新 ID 同文本”是否被区分处理 |
| Escalation route / Silent finish | 升沉通道 / 静默收尾 | 验收 HITL：不只看有没有写“可求助”，要测有触发理由时静默收尾率与误报率 |
| Cross-contract portability / Target regret | 跨契约可移植性 / 目标契约后悔值 | 引用离线评测结论时必须附带“在哪个执行契约下测得、目标契约 regret 多少” |
| Crutch-to-cage reversal | 拐杖到牢笼反转 | 换模型档位后重审预置工作流，而不是把上一代的 Prompt/Harness 原样继承 |
| Irreversibility-first semantics | 不可逆语义优先 | 评审需求优先级：权限方向、记录先于执行、金额精度先于子代理数量与 UI 打磨 |
| Token passthrough / Confused deputy | 令牌透传 / 混淆代理人 | MCP 网关审查：查 `aud` 是否签给本服务，静态 client_id 是否有按客户端单独同意 |
| State handle ≠ capability | 状态句柄不是能力凭证 | 接口审查：拿到句柄的调用者是不是句柄所有者，每次调用是否重查权限 |


---

作者：池鱼cy · 让AI更会用AI