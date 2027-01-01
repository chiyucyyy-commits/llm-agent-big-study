# 性能基线、瓶颈定位与首轮优化（index.html / workbench.html / studio）

日期：2027-01-01｜范围：定位首屏与本地服务端的耗时点，建立可复现基线，实施低风险改写并做同会话交替 A/B。
复现工具：`tools/perf_bench.py`；原始读数：`evidence/perf/`。

---

## 1. 结论（裁决先行）

| 候选 | 机制 | 关键实测（同会话交替） | 裁决 |
|---|---|---|---|
| **A. studio 服务模型**：8 worker 线程池 + HTTP/1.1 keep-alive（空闲 8s 超时）+ TCP_NODELAY + ETag/304 + 静态 `max-age=600` + 模板/静态文件按 mtime 缓存 + `station.js` 并行取数 | 消除“每连接新建线程 + 每请求短连接 + 无缓存协商” | keep-alive 单请求中位 **1.03→0.50 ms**（`/`）、**0.74→0.19 ms**（graph）；9 条路由 keep-alive 合计 10.13→5.81 ms（**−44%**）；24 线程×8 并发 p95 **515.7→9.0 ms**、max **1509.6→10.1 ms**；页面/静态二次请求 200→**304** | **采纳（收益已闭合）** |
| **B. index.html 首屏去强制布局**：`renderPrompts` 初始化快路径、`fitDagZoom` 延到 rAF、`setupScrollSpy` 首帧延到 rAF、`setSkin` 仅换肤时重建图、`vibeReveal` 批量测量 | 减少初始化期强制同步布局与重复建图 | LayoutCount **71→32**；Nodes **9935→9094**（−841，重复建图 DOM 消除）；`getBoundingClientRect` **110 次/108.3 ms → 43 次/3.9 ms**；4× CPU 节流 trace：EvaluateScript 1394.7→1297.9 ms、RunTask 合计 4633.7→4455.3 ms、Layout 合计 2070.7→2003.9 ms；**但墙钟/DCL 中位 466.8→460.7 ms（−1.3%，8 对）**、LayoutDuration 0.36→0.36 s、首屏长任务 228.5→226.5 ms | **部分采纳**：结构性指标成立、DOM 指纹一致；端到端墙钟无统计显著收益，未达预登记目标（`getBoundingClientRect` 43 次 > 30） |
| **C. workbench.html**：`textWidth` 记忆化 + `font` 赋值守卫；`renderArchTabs` 只建一次 + 事件委托；`switchArch` 先写 legend/summary 再 `fitToView`、`movePill` 后移 | 去掉重复 `measureText`/重建 21 个 tab/二次强制布局 | `measureText` **55→30 次**、`font=` 赋值 **55→23 次**，但测量耗时 51.6→51.1 ms（剩余成本是首次字体塑形）；轻载 8 对墙钟 153.9→154.6 ms（+0.8 ms，噪声）；**4× 节流 4 对：820.7→790.8 ms（−3.6%）**、长任务 744.0→714.5 ms | **部分采纳**：轻载无差异，慢机条件有小幅一致收益 |

**一句话**：最稳、最大的收益在 `studio/app.py` 的服务器模型（并发尾部从 0.5–1.5 s 降到约 10 ms）；`index.html` / `workbench.html` 的耗时主体是**一次整页布局的固有成本**（轻载 0.36 s，4× 节流约 2.0–2.4 s），P0 改写只改变了“何时布局”和“重复劳动”，没有减少布局总量，因此首屏墙钟没有可感知变化。下一步真正能降首屏/文档打开时间的是 P1 的按节 `content-visibility` 与按需解析（见 §8）。

---

## 2. 范围、口径与回退点

- 不改内容口径：不动讲义、题库、提示词、图谱数据；只改加载/渲染/传输写法。
- 基线快照（改动前由 `tools/build_index.py` 复算一致）：`index.html` sha1 `77a689564203`（2,552,815 B）、`workbench.html` sha1 `024153dc5b7f`（623,166 B）、`studio/app.py` sha1 `277f5b371074`（5,929 B）、`studio/static/station.js` `2d7691e1b47e`、`studio/static/graph_core.js` `8035de537fe6`。
- 改后（A/B 测量用构建）：`index.html` `d59a6d099766`（2,553,700 B / 1,529,654 chars）、`workbench.html` `308c79079c24`（623,883 B / 408,131 chars）、`studio/app.py` `b5a2cddd5c9d`、`station.js` `0dd1b5a17e59`、`graph_core.js` `9dc84a07f3c7`。定稿重建后 `index.html` 为 `927ebdb0cc19`（2,556,455 B / 1,531,163 chars），与测量用构建的差异仅为内嵌的 `CHANGELOG.md` 条目文字（脚本与样式未变）。
- 回退点：git tag `backup-20270101-004435-perf-opt-20270101-before`（工作区另有并行会话的未提交改动，回退只针对本轮 8 个文件）。
- 本轮改动文件：`studio/app.py`、`studio/static/station.js`、`studio/static/graph_core.js`、`studio/build_workbench.py`、`tools/index_template/app.js`、重建的 `index.html` / `workbench.html`、新增 `tools/perf_bench.py`、`evidence/perf/*`、本报告、`CHANGELOG.md`。

---

## 3. 测量环境与噪声

| 项 | 事实 |
|---|---|
| 主机 | Windows 11，i7-12700H（6P+4E 核），Playwright 自带 Chromium 无头（软件渲染），`file://` 打开单文件、`127.0.0.1` 回环访问 studio |
| 负载条件 | 本日 00:45–01:07 的调研时段 `LoadPercentage≈100`（并行会话满载）；本轮 01:2x–01:4x 复测时段 `LoadPercentage≈22`。**两段时段的绝对毫秒数不可混用** |
| 对照方式 | 同一浏览器会话内逐对交替（base/cand 顺序逐对反转），先各预热 1 次；studio 为 3 轮交替（base/after/after/base/…），每轮独立起服务进程 |
| 慢机条件 | CDP `Emulation.setCPUThrottlingRate(4)` 模拟约 4 倍 CPU 变慢（只代表“慢设备”，不等于真机） |
| 原始读数 | `evidence/perf/index_ab_pairs8.json`、`index_ab_throttle4_pairs4.json`、`workbench_ab_pairs8.json`、`workbench_ab_throttle4_pairs4.json`、`studio_base_rounds.json`、`studio_after_rounds.json`、`api_counts.json`、`oracle_mutant_index.json`、`oracle_mutant_wb.json` |

---

## 4. 基线（改动前，本轮实测）

### 4.1 studio/app.py（`python -X utf8 studio/app.py`）

| 指标 | 基线 |
|---|---|
| 响应头 | 全部 `HTTP/1.0`、`Cache-Control: no-store`、无 ETag；每请求断开 |
| keep-alive 单请求中位（9 条路由） | 页面 1.00–1.03 ms；API 0.73–0.74 ms；静态 1.67–1.69 ms |
| 新建连接单请求中位 | 页面 0.98–1.07 ms；API 0.74–0.78 ms；静态 1.65–1.70 ms（偶发 11–22 ms p95 毛刺） |
| 并发 24 线程×8：`/` | 中位 3.24 ms，**p95 515.67 ms，max 1509.61 ms**，错误 0 |
| 并发 24 线程×8：`/api/llm_agent/graph` | 中位 2.09 ms，p95 515.03 ms，max 1034.42 ms |
| 并发 16 线程×10：`/` | 中位 3.16 ms，p95 504.85 ms，max 519.89 ms |
| 浏览器打开 `/a/llm_agent`（3 次中位） | wall 79.2 ms、DCL 77.0 ms、FCP 88 ms、长任务 64 ms、节点 7 / 边 8 |
| 浏览器打开 `/`（hub） | wall 11.5 ms、DCL 8.5 ms |

> 00:45 调研时段（满载）基线供参照：单请求中位 15–44 ms、24×8 出现 35/192 次 `ConnectionRefusedError`、架构站浏览器 DCL 459 ms。本轮轻载下基线已是 1 ms 级，但并发尾部（p95 ≈0.5 s、max 1.0–1.5 s）仍稳定复现。

### 4.2 index.html（轻载，8 对中位 / 冷上下文）

| 指标 | 基线（sha1 77a6…） |
|---|---|
| load / DCL | 466.8 / 463.9 ms |
| FCP | 248 ms |
| 首屏长任务 | 1 个，228.5 ms |
| CDP `LayoutDuration` / `LayoutCount` | 0.36 s / 71 |
| CDP `ScriptDuration` / `TaskDuration` | 0.02 s / 0.53 s |
| DOM 节点数（CDP `Nodes`） | 9935 |
| 初始化期 API 计数 | `getBoundingClientRect` 110 次 / 108.3 ms；`getComputedStyle` 4 次 |
| 4× 节流（4 对中位） | wall 2977 ms、长任务 1660.5 ms、LayoutDuration 2.31 s、LayoutCount 70 |

### 4.3 workbench.html（轻载，8 对中位）

| 指标 | 基线（sha1 0241…） |
|---|---|
| load / DCL / FCP | 153.9 / 151.2 / 170.0 ms |
| 首屏长任务 | 140.0 ms |
| ScriptDuration / LayoutDuration / LayoutCount | 0.07 s / 0.06 s / 4 |
| 节点数 | 556 |
| 首屏 canvas 测量 | `measureText` 55 次 / 51.6 ms；`font=` 赋值 55 次 |
| 4× 节流（4 对中位） | wall 820.7 ms、长任务 744.0 ms、ScriptDuration 0.36 s、LayoutDuration 0.34 s |

---

## 5. 瓶颈机制（现象 → 证据 → 根因）

**P1｜studio：并发尾部秒级延迟来自线程创建与短连接，而不是处理逻辑。**
证据：服务端处理本身 <1 ms；基线 24×8 并发 p95 515 ms / max 1509 ms；调研时段 16/24 并发下线程 `start()` 到执行中位 77.9 ms，24×8 出现 `ConnectionRefusedError`（`request_queue_size=5`）。
根因：`ThreadingHTTPServer` 每连接新建线程；`BaseHTTPRequestHandler` 默认 `HTTP/1.0` 每请求断开；无 ETag/Cache-Control，模板和静态文件每次读盘并整包回传。
处置（已做）：固定 8 worker 从队列取连接、`protocol_version="HTTP/1.1"`（空闲 8s 超时回收）、`disable_nagle_algorithm=True`、ETag + 条件请求 304、静态 `public, max-age=600`、模板/静态按 mtime+size 缓存且模板沿用通用换行归一（响应字节与基线逐字节一致：`/` 30,051 B、`/a/llm_agent` 9,692 B）、`station.js` 用 `Promise.all` 并行取 graph 与 flow。

**P2｜index 首屏：耗时是一次整页布局，不是 JS 解析或数据解析。**
证据（4× 节流 trace，单次冷载）：Layout 合计 2070.7 ms / 73 次，其中初始静态内容整页布局 943.1 ms（脚本执行前），脚本内三次强制定位 280.7 / 573.9 / 168.6 ms，其余为小幅增量；轻载下 `LayoutDuration` 0.36 s、`ScriptDuration` 0.02 s。
其中真实可删的重复劳动：① `renderPrompts` 初始化也跑完整 FLIP（逐卡 `getBoundingClientRect` + `getComputedStyle`）；② `buildGraph` 初始化被 `buildGraph()` 与 `setSkin()` 各调一次，第二次留下 841 个多余 live DOM 节点（Nodes 9935 vs 9094）；③ `fitDagZoom` 写高度后立刻读回尺寸，`setupScrollSpy` 写 `--header-h` 后立刻读 `offsetTop`；④ `vibeReveal` 读矩形与写 `dataset`/`classList` 交错。
处置（已做）：`renderPrompts` 增加 `mode==="init"` 快路径（不测不写动画）；`buildGraph(true)` 把 `fitDagZoom` 放到 rAF；`setSkin` 只在主题真的变化时 `refreshGraphTheme()`；`setupScrollSpy` 的首次 `syncHeader/update` 放到 rAF；`vibeReveal` 先批量读矩形再写。
**边界**：这些改动减少 39 次布局和 841 个节点，但整页仍需布局一次——trace 显示节流下三次强制布局合计 1023 ms 与候选 rAF 里的单次 1020.7 ms 几乎相等，所以总 `LayoutDuration` 不变，墙钟只降约 1%。

**P3｜workbench：首屏成本是冷启动字体塑形 + 一次布局；`textWidth` 的记忆化只能省“重复调用”。**
证据：基线 `measureText` 55 次 / 51.6 ms；逐次打点显示成本集中在每种新字体配置的首次调用（20–35 ms），同字体后续 0–4 ms。记忆化后剩余 30 次仍占 51.1 ms。
处置（已做）：`textWidth` 加记忆化与 `font` 赋值守卫（调用数 −45%，耗时基本不变）；`renderArchTabs` 只建一次 DOM 并改事件委托（切换不再重建 21 个 tab 与 21 个监听）；`switchArch` 把 `buildLegend/renderSummary` 移到 `fitToView` 之前、`movePill` 移到其后，切换只保留一次强制布局。
未能用代码消除的：剩余冷字体塑形约 51 ms；若要继续降，只能构建期预计算宽度或减少字体配置（未验证，见 §8）。

**P4｜（未实施）index 阅读器打开大文档：布局 176–766 ms，JS 解析 2–27 ms。**
证据来自同日调研（`tools/perf/`，较早条件）：讲义 / 概念词典 / 概念精讲 / 提示词库布局 176 / 296 / 696 / 342 ms；运行时注入 `content-visibility:auto` PoC 后布局降到 1.6 / 14.5 / 7.5 / 4.2 ms、`toPaint` 207→115、371→89、827→170、459→165 ms，但固定 48 px 占位让文档高度缩水 29–77%，因此未改代码。

**P5｜体积不是本机首屏瓶颈。**
`index.html` 2.55 MB（gzip 约 959 KB，GitHub Pages 实测 969,458 B、`max-age=600`）、内嵌 `DOCS` 占 64%、`ARCHS` 占 workbench 脚本数据 73%；本机轻载 `ScriptDuration` 仅 0.02 s / 0.07 s（4× 节流 0.10 s / 0.36 s）。体积影响在网络传输与移动端，未在本机证明。

---

## 6. 改动清单（逐条，可单独回退）

| 编号 | 文件 | 改动 | 预期机制 |
|---|---|---|---|
| S1 | `studio/app.py` | 新增 `StudioServer`（8 worker 队列消费连接、`request_queue_size=64`）；`StudioHandler` 设 `protocol_version="HTTP/1.1"`、`disable_nagle_algorithm=True`、`timeout=8.0`；`main()` 增加 `--workers` | 去掉每连接建线程与短连接 |
| S2 | `studio/app.py` | `_file_bytes`（mtime+size 缓存）、`_etag`、`_send_page`（`If-None-Match`→304）；`/`、`/a/*` 用 `no-cache`+ETag，`/static/*` 用 `public, max-age=600`+ETag，`/api/*` 保持 `no-store`；模板读取沿用通用换行归一 | 304 免回传、静态免重复下载、模板免读盘 |
| S3 | `studio/static/station.js` | `boot()` 改为 `Promise.all([fetch graph, fetch flow])` 后再解析 | 省 1 个 RTT |
| I1 | `tools/index_template/app.js` | `renderPrompts` 增加 `mode==="init"` 快路径：只同步卡片内容/空态/可见性/计数/清除按钮，不测 FLIP | 去掉初始化 64 卡片的读写交错 |
| I2 | `tools/index_template/app.js` | `setupScrollSpy` 末尾的 `syncHeader(); update();` 改为 rAF 内执行 | 避免初始化末尾强制布局 |
| I3 | `tools/index_template/app.js` | `buildGraph(deferFit)`；初始化用 `buildGraph(true)`（rAF 里 `fitDagZoom`）；`setSkin` 记录 `prevSkin`，仅主题变化且已有图时 `refreshGraphTheme()` | 去掉一次重复建图 + 一次同步布局 |
| I4 | `tools/index_template/app.js` | `vibeReveal` 先收集矩形再统一写 `dataset/classList/observe` | 去掉写后读交错 |
| W1 | `studio/static/graph_core.js` | `textWidth` 加 `Map` 记忆化（上限 2 万条清空）+ `_lastFont` 守卫，避免重复 `font=` 赋值 | 复用相同文本宽度，减少 canvas 测量 |
| W2 | `studio/build_workbench.py` | `renderArchTabs` 首次构建后只更新 `active/aria-pressed` 并把点击委托到容器；`switchArch` 顺序调整为 `drawGraph→fitSvg→setContentSize→buildLegend→renderSummary→fitToView→movePill` | 切换不重建 21 个 tab、只保留一次强制布局 |
| — | `index.html`、`workbench.html` | 由 `tools/build_index.py` 重建 | 构建产物与模板一致 |

---

## 7. 前后对比（同会话交替测量）

### 7.1 studio（3 轮交替；每轮 15 次新建连接 / 30 次同连接 / 并发 24×8、16×10 / 浏览器 3 次）

| 指标 | 基线 | 改后 | 变化 |
|---|---|---|---|
| 响应头 `/`、`/a/llm_agent` | HTTP/1.0，`no-store`，无 ETag | HTTP/1.1，`no-cache` + ETag（`"f894661a1179088e"` / `"6fdfd8ec994da6fc"`），字节数不变 30,051 / 9,692 | 支持持久连接与 304 |
| `/static/style.css` 头 | `no-store`，无 ETag | `public, max-age=600` + ETag `"73883e9d7c95dbfd"` | 回访免重下 |
| 二次请求（带 `If-None-Match`） | 静态 200/20059、页面 200/9692 | 静态 **304/0**、页面 **304/0**；API 保持 200/1975 | 304 生效 |
| keep-alive 中位（ms） `/`、`/a/llm_agent`、`/a/agent_harness` | 1.03 / 1.02 / 1.00 | **0.50 / 0.48 / 0.48** | −52% |
| keep-alive 中位（ms） graph / flow / paper | 0.74 / 0.73 / 0.74 | **0.19 / 0.17 / 0.17** | −74% |
| keep-alive 中位（ms） style.css / station.js / graph_core.js | 1.69 / 1.67 / 1.67 | 1.26 / 1.27 / 1.27 | −24% |
| 9 条路由 keep-alive 合计（3 轮） | 10.13 / 10.28 / 10.62 ms | 5.81 / 5.80 / 5.76 ms | **−44%** |
| 9 条路由新建连接合计（3 轮） | 10.50 / 10.78 / 10.64 ms | 9.78 / 9.62 / 9.43 ms | −9% |
| 新建连接中位（ms） `/`、graph | 1.07 / 0.78 | 0.90 / 0.56 | −10% ~ −28%（p95 仍有 11–22 ms 毛刺，两边都有） |
| 并发 `/` ×24×8 p95 / max | 515.67 / 1509.61 ms | **9.01 / 10.12 ms** | p95 −98% |
| 并发 graph ×24×8 p95 / max | 515.03 / 1034.42 ms | **6.68 / 11.77 ms** | p95 −99% |
| 并发 `/` ×16×10 p95 / max | 504.85 / 519.89 ms | **6.38 / 6.93 ms** | p95 −99% |
| 并发错误数（3 轮 × 3 场景） | 0 | 0 | 轻载均无错误；满载基线曾有 35/192 连接被拒（未在本轮条件下复现） |
| 浏览器 `/a/llm_agent`（3 次中位） | wall 79.2、DCL 77.0、FCP 88、长任务 64 ms | wall 77.3、DCL 75.1、FCP 80、长任务 64 ms | −1.9 ms（噪声级） |
| 浏览器 `/`（hub） | wall 11.5、DCL 8.5 ms | wall 11.1、DCL 8.1 ms | 持平 |

> 并发中位从 3.2 ms 升到 7.8 ms 是“8 个 worker 满载时全队列等长”的表现，换来的是尾部从 0.5–1.5 s 压到 ≤10 ms。

### 7.2 index.html（交替 A/B）

| 指标 | 基线 | 改后 | 变化 |
|---|---|---|---|
| **轻载 8 对中位**：load / DCL | 466.8 / 463.9 ms | 460.7 / 457.6 ms | **−6.1 / −6.2 ms（−1.3%）** |
| FCP / 长任务 | 248.0 / 228.5 ms | 246.0 / 226.5 ms | −2.0 ms |
| `TaskDuration` / `ScriptDuration` | 0.53 / 0.02 s | 0.52 / 0.01 s | Script −0.01 s |
| `LayoutDuration` / `LayoutCount` | 0.36 s / 71 | 0.36 s / 32 | **次数 −55%，时长不变** |
| `Nodes` | 9935 | **9094** | −841 |
| 初始化 API（冷浏览器单次） | `getBoundingClientRect` 110 次 / 108.3 ms | **43 次 / 3.9 ms** | 时间 −96% |
| **4× 节流 4 对中位**：wall / DCL | 2977.1 / 2971.6 ms | 3092.9 / 3087.2 ms | +115.8 ms（+3.9%，两组范围重叠） |
| 长任务合计 / 单次最大 | 1660.5 / 1546.0 ms | 1729.5 / 1598.0 ms | +69 ms（范围重叠） |
| `LayoutDuration` / `LayoutCount` | 2.31 s / 70 | 2.42 s / 30 | +0.11 s / −40 |
| `ScriptDuration` | 0.13 s | 0.10 s | −23% |
| **4× 节流 trace（单次）**：EvaluateScript | 1394.7 ms | 1297.9 ms | −96.8 ms |
| RunTask 合计（主线程任务总和） | 4633.7 ms | 4455.3 ms | −178.4 ms |
| Layout 合计 / 次数 | 2070.7 ms / 73 | 2003.9 ms / 35 | −66.8 ms / −38 |
| 大布局时间线（ms 相对首个布局） | 943.1 → 280.7 → 573.9 → 168.6 → 小量 | 931.9 → 10.2 → 1020.7 → 3.1 | 三次强制布局合并为 rAF 内一次 |

**解读**：候选确实把强制布局与重复建图去掉了（次数、节点数、rect 计数、脚本时长、RunTask 总和都降），但同等的整页布局工作量被推迟到渲染阶段，总 `LayoutDuration` 不变；轻载墙钟 −1.3% 在噪声边缘，4× 节流下 +3.9% 与 trace 的 RunTask 下降方向相反，属于测量抖动（4 对样本、范围重叠）。**结论：机制成立、无退化、墙钟收益未达“可宣称”的程度。**

### 7.3 workbench.html（交替 A/B）

| 指标 | 基线 | 改后 | 变化 |
|---|---|---|---|
| **轻载 8 对中位**：load / DCL | 153.9 / 151.2 ms | 154.6 / 152.0 ms | +0.8 ms（噪声） |
| 长任务 / `ScriptDuration` / `LayoutDuration` | 140.0 ms / 0.07 s / 0.06 s | 140.5 ms / 0.07 s / 0.06 s | 持平 |
| 首屏 canvas 测量 | `measureText` 55 次 / 51.6 ms，`font=` 55 次 | **30 次 / 51.1 ms**，`font=` **23 次** | 调用 −45% / −58%，耗时持平（冷字体塑形） |
| **4× 节流 4 对中位**：wall | 820.7 ms | **790.8 ms** | **−29.9 ms（−3.6%）**，4 对同向 |
| 长任务 / `ScriptDuration` / `LayoutDuration` | 744.0 ms / 0.36 s / 0.34 s | 714.5 ms / 0.34 s / 0.32 s | −29.5 ms / −0.02 s / −0.02 s |
| 交互：切到 `#/a/rag`（单次） | 56.9 ms | 58.2 ms | 噪声级（轻载）；4× 节流 64.2 → 66.5 ms 同为噪声级 |

### 7.4 语义等价与回归守卫

| 检查 | 结果 |
|---|---|
| DOM 指纹（去 `<script>` 后 `body.innerHTML` 的 sha1，各 8 次运行） | index：基线 = 改后 = `e9ade3864a0941c5`；workbench：基线 = 改后 = `6a29c726c9cb0848` |
| 功能计数（两侧一致） | index：stations 10、dag 节点 60、dag 泳道 9、`显示 64 / 64 条`、侧栏文档 83、打开《术语与概念词典》标题/目录 291 项；workbench：21 tab、节点 7 / 边 8、legend 5、品牌名、`#/a/rag` 切换 10 节点、pill 87px；两侧 `pageerror` 均 0 |
| oracle 敏感性（有意 mutant） | 把 init 快路径的 `plEmptyEl.hidden` 改错 → index 指纹变为 `6763ed69e2e894ba`；把 `textWidth` 缓存返回值 +40 → workbench 指纹变为 `0f917c7ebbfa7e1e`。指纹能抓住行为差异 |
| 等价副本 | 改后与基线指纹相同（见上）→ 通过 |
| 减动效探针（`.ctx/audit/reduced_probe.py`） | 通过：命令面板焦点/可见性正常、`rv` 隐藏 0 个、阅读器可打开、`errors=[]` |
| 旧 e2e 探针（已归档为 `.ctx` 下 `.archived`，2026-12-22） | **已过期，基线同样失败**：仍查 `#graph .gnode`（现为 `#dagLanes .dag-node`）与 `#docIndex .doc-group`（基线为 0），与本次改动无关；已由 `tools/smoke_reader.py` 取代（纯标准库 DOM 计数/钩子/指纹/减动效钩子，`--selftest` exit 0） |
| studio 烟测 | `/`、`/a/llm_agent`、`/static/style.css`、`/api/*/graph` 200；`If-None-Match` → 304；`/nope`、`/static/../app.py` → 404；单连接 50 次 graph 请求 11.2 ms |
| 仓库门禁 | `repo_hygiene_check.py` ok（983 文件、0 错误）；`public_paths_check` 通过（公开站点去路径）；`validate_platform.py` 除 `agent_surface_audit_exit=1` 外全部通过（`index_html_chars` 1,531,163、embedded_docs 83、`public_lint_hits` []）；该审计失败来自并行会话未跟踪的 `qa-results/…QA测试方案与报告.md` 未登记非内嵌，**非本轮引入**，本轮未触碰该文件 |

---

## 8. 按收益优先级的建议

| 优先级 | 项 | 收益证据 | 成本 / 风险 | 状态 |
|---|---|---|---|---|
| **P0** | studio 服务模型（S1–S3） | 并发 p95 515→9 ms；keep-alive 单请求 −44%~−74%；静态/页面 304 | 低（仅 `studio/app.py`、`station.js`；标准库） | **已完成** |
| **P0** | index 首屏去强制布局（I1–I4） | LayoutCount 71→32、Nodes −841、rect 108.3→3.9 ms、Script −23%（4× 节流）；墙钟 −1.3%（不显著） | 低（单文件 JS，DOM 指纹一致） | **已完成**；墙钟收益不宣称 |
| **P0** | workbench 去重复测量与重复建 tab（W1–W2） | 4× 节流 wall −3.6%、长任务 −29.5 ms；轻载持平 | 低 | **已完成** |
| **P1** | 阅读器按节 `content-visibility:auto` + 按字符数估算高度（`renderArticle` 包 section） | 调研 PoC：布局 766→7.5 ms、`toPaint` 827→170 ms（概念精讲） | 中：占位高度缩水 29–77% 必须先解决；需回归锚点跳转、`scrollToHeading`、页内查找、打印 | **未做（下一步首选）**，验收线：`offsetHeight` 误差 <5%、锚点偏移 ≤1 行 |
| **P1** | workbench 冷字体塑形 51 ms：构建期用无头浏览器预计算固定标签宽度，或合并字体配置；`ARCHS`（298 k 字符，占脚本数据 73%）改 `<script type="application/json">` 惰性解析或拆分 | 仅估算：`measureText` 51 ms 与首屏脚本 0.07 s（4× 节流 0.36 s）是候选池 | 中：缓存键与字体一致性、`file://` 约束下不能改外链 fetch；先做小实验再决定 | 未做 |
| **P1** | index 阅读器 `updateScrollUi` 每帧对 TOC 逐项 `getBoundingClientRect`（概念词典 291 项）改 IntersectionObserver 或预计算区间 | `updateScrollUi` 单跑 1.7–12.9 ms；滚动帧耗时主要在布局/绘制（无头软件渲染），JS 占比未证实 | 低–中（约 60 行），需回归高亮时序与进度文案 | 未做（证据不足以定优先级，先测真机滚动 trace） |
| **P2** | 拆 `DOCS`/`PROMPTS` 外链、资源内容哈希长期缓存 | 在线 gzip 约 959 KB → 预计 200–300 KB（估算，未构建） | 高：破坏单文件离线打开承诺，需改构建与门禁，**需用户点头** | 未做 |
| — | 否决项 | 换 Flask/Waitress（违背零依赖）；单线程 `HTTPServer`（调研已实测不快且队头阻塞） | — | 不做 |

---

## 9. 未验证项与边界

- **环境**：全部读数来自 Windows 本机、回环、Playwright 无头 Chromium 软件渲染、轻载时段（`LoadPercentage≈22`）；真机有 GPU 的 Chrome、手机、真实网络与 GitHub Pages CDN 均未测。
- **满载复测缺失**：上午 100% 负载下的对照（index 墙钟 1104.8→1046.1 ms、并发 35/192 连接被拒、架构站 DCL 459→83–126 ms）来自调研脚本与上一轮会话，本轮未复现满载条件，不能与轻载数字相加比较。
- **4× CPU 节流**是 CDP 模拟，只说明趋势，不等于低端真机；4 对样本量小，index 的 +3.9% 与 workbench 的 −3.6% 都在噪声敏感区。
- **未达预登记目标**：调研假设 H2 的判据（长任务 ≤300 ms、LayoutDuration ≤0.5 s、`getBoundingClientRect` <30 次）在轻载下基线与候选都满足前两条（228.5 → 226.5 ms、0.36 s），第三条候选 43 次 > 30 → 不能把前两条归因于候选，记为“部分采纳”。
- **交互单次样本**（打开概念词典 213–236 ms、切架构 57–66 ms）波动大（无头软件渲染），不作为结论。
- **未实跑的设计项**：P1 的 `content-visibility` 高度估算、workbench 构建期预计算宽度、`ARCHS` 惰性解析、`updateScrollUi` 改造、P2 拆分方案；`station.js` 并行取数在本地 1 ms 延迟下不可观测（只保证语义不变）。
- **旧端到端探针过期**：旧探针已归档且不再纳入门禁，由 `tools/smoke_reader.py` 覆盖 DOM 计数/钩子/指纹/减动效钩子；本轮回归依据仍含 DOM 指纹、功能计数、减动效探针与 studio 烟测。
- **无独立复核**：本次未启用第二独立上下文做多角色复核。
- **门禁例外**：`tools/validate_platform.py` 当前因并行会话未跟踪的 `qa-results/…QA测试方案与报告.md` 未登记非内嵌而报 `agent_surface_audit_exit=1`，与性能改动无关，本轮未处理。

---

## 10. 复现命令

在仓库根目录、Python 3.10、已装 Playwright 的条件下（`<BASE>` 为改动前快照路径：`index.html` sha1 `77a689564203`、`workbench.html` `024153dc5b7f`；单侧绝对测量可省略 `--base`）：

```bash
python -X utf8 tools/perf_bench.py page --kind index --base <BASE>/index.html --cand index.html --pairs 8 --out evidence/perf/index_ab_pairs8.json
python -X utf8 tools/perf_bench.py page --kind index --base <BASE>/index.html --cand index.html --pairs 4 --throttle 4 --out evidence/perf/index_ab_throttle4_pairs4.json
python -X utf8 tools/perf_bench.py page --kind workbench --base <BASE>/workbench.html --cand workbench.html --pairs 8 --out evidence/perf/workbench_ab_pairs8.json
python -X utf8 tools/perf_bench.py page --kind workbench --base <BASE>/workbench.html --cand workbench.html --pairs 4 --throttle 4 --out evidence/perf/workbench_ab_throttle4_pairs4.json
python -X utf8 tools/perf_bench.py studio --app-dir <BASE>/studio --out evidence/perf/studio_base_r1.json
python -X utf8 tools/perf_bench.py studio --app-dir studio --out evidence/perf/studio_after_r1.json
python -X utf8 tools/perf_bench.py counts --files <BASE>/index.html index.html <BASE>/workbench.html workbench.html --out evidence/perf/api_counts.json
```

`--pairs` 为交替对数，`--throttle 4` 为 4× CPU 节流；studio 每轮独立起服务进程，本报告用 3 轮交替（`studio_base_rounds.json` / `studio_after_rounds.json` 为合并后的原始记录）。本报告数字对应 `evidence/perf/` 下同名 JSON。
