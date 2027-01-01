# 性能优化方案调研：index.html / workbench.html / studio app.py

日期：2027-01-01｜范围：只做定位、方案比较与可行性验证，不改业务代码、不改内容口径。  
复现脚本：`tools/perf/`（`bench_*.py`）；原始读数：`evidence/perf/` 与同批临时输出目录。

---

## 1. 结论

**推荐路线：两段走，先做"不改结构、只改写法"的低风险组，再决定要不要动"拆文件 / 懒加载"。**

1. **第一段（建议直接做，零内容改动）**
   - `studio/app.py`：换成 **固定 8 线程池 + HTTP/1.1 keep-alive + TCP_NODELAY**（方案 A2；只保留 A1 的 keep-alive 也可以，但线程创建开销仍在）。实测把架构站首屏 DCL 从 459 ms 降到 83–126 ms，单接口 14–44 ms 降到 0.7–4.6 ms；并消除 24 并发下 35/192 次连接被拒。
   - `index.html`：改 `tools/index_template/app.js` 初始化的三处**强制同步布局**（renderPrompts 初始化也跑 FLIP 测量、fitDagZoom 写后再读、setupScrollSpy 的 O(n²) 偏移读取）。它们占首屏 665–765 ms 长任务中的自耗时 531–617 ms（profile 实测）。
   - `workbench.html`：`textWidth` 加缓存/构建期预计算、`fitToView` 与 `renderArchTabs` 去掉写后读并改事件委托。
2. **第二段（中等风险，建议做完第一段、复测后再上）**
   - 阅读器大文档：按节包一层 `content-visibility: auto` + 估算高度（PoC 实测布局耗时 766→7.5 ms，但高度估算失真大，必须先解决滚动条长度跳变）。
   - 阅读器滚动：`updateScrollUi` 的逐帧 TOC `getBoundingClientRect` 改为 IntersectionObserver 或预计算偏移。
   - `workbench.html` 的 `ARCHS`（占文件 73%）延迟解析或按架构拆分。
3. **第三段（结构性变更，需用户点头，不建议现在做）**
   - 把文档（`DOCS` 占 index.html 字符 64%）与提示词（15%）拆出内联、按需加载；CSS/JS 外链做长期缓存。这会动到"单文件可 `file://` 离线打开"的承诺和构建门禁，收益主要在网络传输（GitHub Pages 已 gzip：index.html 实测 969,458 B，`max-age=600`），对本地解析/执行的收益有限（ScriptDuration 仅 52–61 ms）。
   - **不推荐**：换 Flask/Waitress 等框架（违背 app.py "零第三方依赖"约束）、单线程 HTTPServer（实测不快，且与 keep-alive 组合有队头阻塞风险）、前端整体重写。

**首要待验证假设**：本次采样时主机 CPU 占用为 100%，Windows 线程创建 10–225 ms 的异常开销有相当部分来自主机负载；需在空闲主机复测（见 §6 H1）。其余关键假设见 §6。

---

## 2. 硬约束与口径

| 约束 | 出处 | 对方案的限制 |
|---|---|---|
| studio 零第三方依赖（Python 3.10+ 标准库） | `studio/app.py` 头部注释 | 排除 Flask/FastAPI/Waitress 等（A4） |
| workbench.html 零后端，`file://` 与 GitHub Pages 直接打开 | `studio/build_workbench.py` 头部注释 | 不能直接把 ARCHS 拆成必须 `fetch` 的外链 JSON（C2 受此限） |
| index.html 为单文件（文档内嵌，离线可读） | `tools/build_index.py` 生成 2.55 MB 单文件；`docs/audits/` 等目录不进内嵌 | B3/B4 属结构性变更，需用户确认 |
| 本轮不改内容口径 | 会话意图单 `.ctx/intent.md` 2027-01-01 00:44 条目 | 所有方案只动加载/渲染/传输方式，不动文档正文、图谱、提示词内容 |
| 公开仓库门禁 | `tools/validate_platform.py`、`docs/audits/` 不内嵌（`build_index.py` 第 141 行） | 本报告放 `docs/audits/`，不影响 `index.html` 与内嵌文档 |

**基线快照**：全部读数对应 2027-01-01 00:45–01:07 之间读取的文件：`index.html` 2,547,134 B（内嵌字符 1,525,811）、`workbench.html` 623,166 B、`tools/index_template/app.js` 139,373 B、`studio/app.py` 5,929 B（172 行）。采样期间同机存在并行会话在改 `index.html`、`README.md` 等文件（01:12 时 `index.html` 已变为 2,551,704 B），复测前请先记录文件大小/哈希，确认比的是同一版本。

**读数环境（重要）**：Windows 11，i7-12700H（6 核 12 线程），采样时 WMI `LoadPercentage=100`，多个前台进程（msedgewebview2、Doubao、nvcontainer 等）占 CPU；全部请求走 127.0.0.1；浏览器为 Playwright 自带 Chromium 无头模式（无 GPU 加速）。  
→ **绝对数值偏大，只用于同机相对比较与定位方向**；跨环境、真机移动端、真实网络的结论都标为未验证（§7）。

---

## 3. 可复现基线

运行方式：在项目根目录执行 `PERF_OUT=<输出目录> python -X utf8 tools/perf/<脚本>.py`（Python 3.10；无头基准需 playwright，HTTP 基准需 psutil）。每个脚本自带服务与清理，读数落到 `PERF_OUT`（缺省为系统临时目录 `llmabs_perf`）。

| 脚本 | 测什么 | 读数文件 |
|---|---|---|
| `analyze_static.py` / `payload_mix.py` | HTML/脚本/数据块构成、内联体量 | 控制台输出 |
| `bench_compression.py` | gzip 体积、GitHub Pages 实际响应头 | `compression.json` |
| `bench_http.py` | studio 各端点顺序延迟、服务端 CPU、16 并发 | `http_baseline.json` |
| `bench_nagle.py` / `bench_breakdown.py` / `bench_thread_spawn.py` / `bench_thread_cost.py` | 连接/线程/分段延迟归因 | `nagle_ab.json` |
| `bench_conn_errs.py` | 24 线程并发错误率 | 控制台输出 |
| `bench_browser2.py` | index/workbench 加载（导航计时、长任务、CDP Profile） | `browser_profile.json` |
| `bench_api_counts.py` | 加载期 `getBoundingClientRect` / `measureText` 调用次数与耗时 | `api_counts.json` |
| `bench_doc_render.py` / `bench_doc_live.py` | 文档渲染逐阶段耗时 | `doc_render_stages.json` / `doc_live_stages.json` |
| `bench_scroll.py` / `bench_glossary_scroll.py` / `bench_glossary_scroll2.py` | 滚动帧耗时与长任务 | `scroll_and_switch.json` / `glossary_scroll_detail.json` / `glossary_scroll_profile.json` |
| `bench_studio_browser.py` | studio 四种服务模型在浏览器里的端到端对比 | `studio_browser_variants.json` |
| `bench_cv_poc.py` | `content-visibility` 运行时注入 PoC | `content_visibility_poc.json` |

### 3.1 studio/app.py（本地架构工作站，`python studio/app.py`）

| 指标 | 实测 |
|---|---|
| 进程启动 | 模块 import 0.90 s；整个进程冷启动约 1.9 s（21 个 data 模块） |
| 响应体量 | 首页 30,051 B；`/a/<id>` 9.5–9.8 KB；`/api/<id>/graph` 1.5–3.4 KB；flow 1.0–3.2 KB；paper 1.0–8.2 KB；最大 module 3.6 KB；`style.css` 20 KB、`station.js` 22 KB、`graph_core.js` 44 KB |
| 服务端处理耗时（`_send` 起止） | 中位 0.55–0.63 ms |
| 客户端顺序请求（原始版本） | `/` 中位 15.7–23.7 ms、p95 133–232 ms、max 262–330 ms；`/api/llm_agent/graph` 中位 14.6–43 ms、p95 190–232 ms；`style.css` 中位 37–45 ms、p95 183–250 ms |
| 响应头 | 全部 `Cache-Control: no-store`；无 `ETag`/`Last-Modified`/`Content-Encoding`；HTTP/1.0 默认（无 keep-alive） |
| 并发 16 线程×10 | `/` 仅 158/160 成功，p95 1081 ms、max 1899 ms；graph API 157/160，p95 1712 ms |
| 并发 24 线程×8 | 157/192 成功，**35 次 `ConnectionRefusedError`（WinError 10061）**；`request_queue_size=5` |

### 3.2 index.html（学习站点主页面）

| 指标 | 实测（2 次冷载） |
|---|---|
| 文件 | 2,547,134 B；gzip 959,283 B（0.377）；GitHub Pages 实际：`Content-Encoding: gzip`、`Content-Length: 969458`、`Cache-Control: max-age=600`、`ETag` |
| 内联数据构成（字符） | `DOCS` 978,927（64%）、`PROMPTS` 230,587（15%）、`NODES` 23,015、`RELATIONS` 11,025、`LEARNING_MAP` 6,393、`FLASHCARDS` 5,058，其余为代码/CSS/HTML |
| 加载（回环、单线程静态服） | `domInteractive` 1433–1855 ms；`load` 1434–1856 ms；长任务 1 个共 **665–765 ms** |
| CDP 指标 | `TaskDuration` 1.43–1.85 s；**`LayoutDuration` 1.04–1.41 s**；`RecalcStyleDuration` 0.12–0.14 s；`ScriptDuration` 0.052–0.061 s；`LayoutCount` 58–59 |
| 加载期强制布局 | `getBoundingClientRect` **110 次共 300.4 ms**；`getComputedStyle` 4 次；`querySelectorAll` 15 次 |
| Profile 自耗时 Top | `renderPrompts` 内循环 282–307 ms；`fitDagZoom` 163–174 ms；`setupScrollSpy` 86–136 ms；`update` 33–37 ms；`renderPrompts` 10–16 ms |
| DOM | 实际元素 3,892 个（含文本节点计数 9,935）；提示词 64 条、概念节点 60 个、文档 83 篇 |

交互（打开文档 → 首次绘制；同机同会话）：

| 文档 | 原始字符 / DOM 节点 / 表格 | 首次 `toPaint` | 热身后 `showDoc` 同步耗时 / `toPaint` |
|---|---|---|---|
| `stations/04_loop_harness/讲义.md` | 15,194 / 415 / 1 | 369 ms（预热后 207 ms） | 87 ms / 135 ms |
| `docs/concept-glossary.md` | 133,778 / 3,635 / 1（291 个 TOC 项） | 554 ms（预热后 371 ms） | 未单测 |
| `docs/agent-concepts-deep-dive.md` | 167,443 / 4,703 / 22 | 1130 ms（预热后 827 ms） | 463 ms / 507 ms |
| `prompt_lab/library.md` | 225,640 / 2,120 / — | 541 ms（预热后 459 ms） | 未单测 |

逐阶段（真实 DOM，预热一次后测）：

| 文档 | `renderBlocks`（JS 解析） | `innerHTML` 解析 | `decorateEvidence` | **布局** | TOC rect 扫描 |
|---|---|---|---|---|---|
| 讲义 | 3.4 ms | 1.9 ms | 2.5 ms | **176 ms** | 10 ms（17 项） |
| 概念词典 | 20.6 ms | 10.3 ms | 21.1 ms | **296 ms** | 43 ms（291 项） |
| 概念精讲 | 24.2 ms | 20.1 ms | 23.9 ms | **696 ms** | 17 ms（53 项） |
| 提示词库 | 27.1 ms | 13.5 ms | 6.4 ms | **342 ms** | 28 ms（76 项） |

其他交互：阅读器搜索（2 字中文）同步 19–20 ms；提示词筛选点击 7.4 ms；提示词搜索输入 21 ms；概念图节点点击 3.9 ms —— 均未构成瓶颈。

滚动（脚本每帧 `scrollTop += 1200`，每份 30 步/12 步）：

| 场景 | 帧中位 | 帧 p95 | 帧最大 | 长任务 |
|---|---|---|---|---|
| 首页滚动 30 步 | 32.3 ms | 37.8 ms | 38.8 ms | 0 |
| 阅读器·讲义 30 步 | 17 ms | 99.8 ms | 121.6 ms | 5 个 / 339 ms |
| 阅读器·概念精讲 30 步 | 95.7 ms | 199.8 ms | 216.8 ms | 17 个 / 2181 ms（热身后 12 步 494 ms） |
| 阅读器·概念词典 30 步 | 17 ms | 5409 ms | 6899 ms | 6 个 / 12649 ms（热身后 12 步 299 ms，单次 6.9 s 异常） |

（`updateScrollUi` 单独连跑 10 次：讲义 1.7 ms、概念精讲 5.7 ms、概念词典 12.9 ms —— JS 本身不慢，滚动卡顿主要在布局/绘制侧，见 §6 H4/H5。）

`content-visibility: auto` 运行时注入 PoC（对 `#rdContent > *`，加 `contain-intrinsic-size: auto 48px`）：

| 文档 | 布局 基线→PoC | `toPaint` 基线→PoC | 文档 `offsetHeight` 基线→PoC |
|---|---|---|---|
| 讲义 | 182.5 → 1.6 ms | 206.5 → 114.9 ms | 11,727 → 6,558 |
| 概念词典 | 317.2 → 14.5 ms | 371.2 → 88.7 ms | 127,293 → 100,834 |
| 概念精讲 | 765.8 → 7.5 ms | 827.1 → 169.6 ms | 107,694 → 39,972 |
| 提示词库 | 422.4 → 4.2 ms | 458.6 → 165.3 ms | 117,419 → 27,695 |

→ 布局收益极大，但占位高度失真导致滚动条/文档高度大幅缩水，这是采用前必须解决的代价。

### 3.3 workbench.html（21 个交互架构工作站，单文件）

| 指标 | 实测（2 次冷载） |
|---|---|
| 文件 | 623,166 B；gzip 229,170 B（0.368）；内联 `ARCHS` 298,169 字符（占脚本数据 73%） |
| 加载 | `domInteractive` 565–580 ms；长任务 1 个 399–424 ms；`ScriptDuration` 205–208 ms；`LayoutDuration` 171–195 ms；`RecalcStyleDuration` 4.8–5.2 ms；TTFB 1.5–2 ms |
| Profile 自耗时 Top | `textWidth` 148–318 ms；`fitToView` 168–190 ms；`renderArchTabs` 145 ms（其中一次）；`segHitsRect` 20 ms；`pathStats` 15.6 ms |
| 加载期 canvas 测量 | `measureText` 55 次共 139 ms（冷）；同环境热身后 1000 次仅 33 ms |
| 切换架构 `toPaint` | agent_harness 97–185 ms；transformer 63–78 ms；unet 89 ms；rag 134–183 ms（rag 触发 332 次 `measureText` 共 52 ms） |
| 节点点击 | 0.7 ms |

---

## 4. 瓶颈定位（现象 → 证据 → 根因）

### P1｜studio：单请求不慢，但"每请求新建 TCP + 每连接新建线程 + 监听队列 5"把延迟放大 10–100 倍
- 证据：服务端处理中位 0.55–0.63 ms，而客户端观测中位 15–44 ms、p95 130–250 ms。分段计时显示 90%+ 时间花在 **accept → 处理线程 `setup()`**（10–186 ms）；`disable_nagle_algorithm=True` 无改善（排除 Nagle/延迟 ACK）。
- 微基准：本机 `threading.Thread().start()` 到目标函数执行中位 77.9 ms、最大 225 ms；预启动线程池中位 0.04 ms。
- 代码：`studio/app.py:96` `StudioHandler(BaseHTTPRequestHandler)` 未设 `protocol_version`（默认 `"HTTP/1.0"`，即每请求断开）；`studio/app.py:161` 用 `ThreadingHTTPServer`（每连接起线程，`request_queue_size=5`）；`studio/app.py:100-106` 每次 `send_header/end_headers/wfile.write` 分两次写并强制 `no-store`；`studio/app.py:75-93` 每次请求读模板文件；`studio/app.py:118-126` 静态文件每次读盘且无缓存头。
- 页面侧：`studio/static/station.js:43-53` 先 `await graph` 再 `await flow`（串行两次网络往返）；`studio/templates/station.html:23,168-169` 三个静态资源独立请求。
- 外部依据：CPython `http/server.py` 中 `protocol_version = "HTTP/1.0"` 并注明 "Set this to HTTP/1.1 to enable automatic keepalive"；Python 文档说明 `ThreadingHTTPServer` 是为浏览器预开连接而设。

### P2｜index.html 首屏：耗时不在解析（Script 52–61 ms），而在初始化阶段的强制同步布局
- 证据：`LayoutDuration` 1.04–1.41 s、`LayoutCount` 58–59；加载期 110 次 `getBoundingClientRect` 共 300 ms；Profile 自耗时集中在 `renderPrompts` 循环、`fitDagZoom`、`setupScrollSpy`。
- 代码：
  - `tools/index_template/app.js:1167-1222` `renderPrompts`：即使 `mode==="init"`（`app.js:2486` 调用）也执行完整 FLIP 流程——对 64 张卡逐张 `getBoundingClientRect()` + `getComputedStyle(el).opacity`（写读交错），再切 `hidden` 后二次批量测量；
  - `app.js:161-186` `fitDagZoom`：先写 `dagView.style.minHeight/height`（171–172），立刻读 `clientWidth/clientHeight`（177–178）→ 强制同步布局；由 `buildGraph`（`app.js:622`）在初始化时调用；
  - `app.js:2403-2466` `setupScrollSpy`：`docTop()` 沿 `offsetTop/offsetParent` 链累加，`update()` 在 `forEach` 里对每个分区重复调用 `docTop(sec.el)`（O(n²) 布局读），并在 `syncHeader` 写 `--header-h` 后立刻读回来。
- 影响：首屏长任务 665–765 ms，其中上述三处自耗时合计 531–617 ms。

### P3｜index.html 打开大文档：JS 解析只占 2–27 ms，**布局**占 176–766 ms
- 证据：逐阶段表见 §3.2。`renderBlocks` 3–27 ms、`innerHTML` 2–20 ms、`decorateEvidence` 2–24 ms，而布局 176–696 ms（冷载更高），`updateScrollUi` 的 TOC 扫描再叠加 10–43 ms，且 `showDoc` 里 `renderArticle` 结尾与 `showDoc` 结尾各调一次（`app.js:2093`、`app.js:2114`）。
- 根因：把一个 2,100–4,700 节点、10 万像素高的子树一次性插进可见 DOM 并全量布局/绘制；没有 `content-visibility` 或分节懒渲染。CSS 侧无 `:has()`、只有 6 处 `backdrop-filter`，不是主因。

### P4｜index.html 阅读器滚动：逐帧扫描 TOC + 超长文档全量布局
- 证据：`updateScrollUi`（`app.js:2025-2052`）每帧读取 `scrollHeight/clientHeight/scrollTop`，然后对每个 TOC 链接 `getElementById` + `getBoundingClientRect`（概念词典 291 项、概念精讲 53 项），再对全部链接 `classList.toggle`。滚动帧中位：讲义 17 ms、概念精讲 95.7 ms；概念词典首次滚动出现 6.9 s 单帧异常。
- 保留：`updateScrollUi` 单独连跑 10 次仅 1.7–12.9 ms，说明主成本更可能在滚动触发的布局/绘制（无头软渲染 + 100% CPU 放大），JS 侧 TOC 扫描是确定存在的可优化项但不是全部。见 §6 H4/H5。

### P5｜index.html 体积：2.55 MB 单文件，gzip 后 969 KB
- 证据：`DOCS` 978,927 字符（83 篇，最大三篇 `library.md` 225,640、`deep-dive` 167,443、`glossary` 133,778，合计超一半）、`PROMPTS` 230,587 字符。GitHub Pages 返回 gzip 969,458 B、`Cache-Control: max-age=600`（回访者 10 分钟内缓存有效，超过即条件请求）。
- 现状影响：本机回环下脚本解析/执行只占 52–61 ms，体积主要影响的是**网络传输、移动端解析与内存**（未在本机实测网络，见 §7）。

### P6｜workbench.html：数据块大（脚本执行 205 ms）+ 冷启动文本测量 + 写后读
- 证据：`ARCHS` 占 73% 字符；`ScriptDuration` 205–208 ms；`LayoutDuration` 171–195 ms；`textWidth`（`workbench.html:699` 一带，调用 `canvas.measureText`）冷载 55 次 139 ms（热身 1000 次仅 33 ms，说明是首次字体解析/回退字体塑形开销）；`fitToView`（`workbench.html:1781`）在 DOM 写入后读 `clientWidth/clientHeight` 触发同步布局 168–190 ms；`renderArchTabs`（`workbench.html:1856`）重建 21 个 tab 并逐个绑监听，单次 145 ms。

---

## 5. 候选方案（适用条件 / 成本 / 风险 / 依据 / 验证）

### 5.1 studio/app.py（服务器模型）

| 编号 | 方案 | 适用条件 | 收益（实测/推算） | 成本 | 风险 | 资料依据 | 验证方式 |
|---|---|---|---|---|---|---|---|
| A1 | `StudioHandler.protocol_version = "HTTP/1.1"` 开启 keep-alive | 任何浏览器访问场景；改动 1 行 | 单连接复用后 `/` 中位 23.7→1.34 ms、p95 232→2.0 ms；浏览器站内静态资源 10–45 ms（原 198–269 ms） | 极低 | 仍每连接 1 线程，并发尖峰时慢连接占用线程 | CPython `http/server.py` 注释；本次 `nagle_ab.json`、`studio_browser_variants.json` | `bench_nagle.py` C 组、`bench_studio_browser.py` B 组前后对比；并发 24×8 复测错误率 |
| A2 | **固定 8 worker 线程池 + HTTP/1.1 + `disable_nagle_algorithm=True`** | 与 A1 相同，且本机线程创建昂贵/需抗并发 | 浏览器架构站首载 `ready` 695→296 ms、`nav_dcl` 459→83 ms；静态资源 TTFB 11–20 ms 稳定（A1 有 238 ms 离群）；无每连接线程创建 | 低（约 25 行：`socketserver.TCPServer` 子类 + 队列 + 预启动线程；`PoolKeepAlive.timeout=8`） | 需设连接超时防慢连接占满 8 个 worker；池大小与业务并发需匹配（单机自用 8 足够） | `bench_studio_browser.py` D 组；Python 文档/CPython 源 | 同上；另加 24 线程并发压测、长连接 8 s 超时回收用例 |
| A3 | 改用单线程 `HTTPServer` | 仅当确认单用户、串行请求 | 实测并不更快：首载 `nav_dcl` 277 ms/127 ms，静态资源 47–203 ms（浏览器并行连接被串行化） | 极低 | 与 keep-alive 组合会因空闲连接阻塞主循环（队头阻塞/挂起）；多标签页会互相卡住 | `http_baseline.json`、`studio_browser_variants.json` C 组；Python 文档 `ThreadingHTTPServer` 条目 | 已在本轮对比中否决，如需复测跑 C 组 |
| A4 | 换 Flask / Waitress / uvicorn 等框架 | 若将来要多路由、模板继承、生产部署 | 未知（未测） | 高（引入第三方依赖、改启动方式） | 违背 `studio/app.py` "零第三方依赖"约束；改动面大 | `studio/app.py:2-9` 头部说明 | 不推荐，仅列出备选 |
| A5 | 启动时把 hub/station/静态文件预渲染进内存 + 静态资源加 `ETag`/`Cache-Control: max-age=3600`（`/api/*` 保留 `no-store`） | 与 A1/A2 叠加 | 每请求省去模板读盘与 `replace`（服务端 0.55 ms 级）；回访/切页免重复下载 CSS/JS（20–44 KB×3） | 低（约 15 行：`lru_cache` 或启动字典 + `If-None-Match`） | 缓存头写错会导致改了模板不生效（开发期需硬刷新或带版本号 query） | `studio/app.py:75-93,100-126` | 改后测服务端单请求耗时、304 命中率；改 `hub.html` 确认刷新可见 |
| A6 | `station.js` 的 `boot()` 用 `Promise.all([fetch graph, fetch flow])` 并行 | 与 A1/A2 叠加；不改协议 | 省 1 个 RTT；本机仅 2–5 ms，但在连接/线程被卡时每个 RTT 可达 10–200 ms | 极低（改 2 行） | 低；需保证两个失败/渲染顺序与现状一致（先 graph 后 draw，两者都到再画） | `studio/static/station.js:43-53` | 断网/慢速限流下对比 first graph paint；`studio_browser_variants.json` station 资源时间线 |

### 5.2 index.html（首屏、阅读器、滚动、传输）

| 编号 | 方案 | 适用条件 | 收益（实测/推算） | 成本 | 风险 | 资料依据 | 验证方式 |
|---|---|---|---|---|---|---|---|
| B1 | **初始化去掉强制同步布局**：① `renderPrompts` 在 `mode==="init"` 走快路径（不测 `getBoundingClientRect`/`getComputedStyle`，不跑 FLIP）；② `fitDagZoom` 先读尺寸再写高度（或延到 rAF）；③ `setupScrollSpy`/`updateScrollUi` 预计算分区偏移，不在滚动帧逐个读 rect | 所有访客首屏；不改内容与交互外观 | 目标消掉首屏 665–765 ms 长任务中的主体（profile 自耗时 531–617 ms、rect 300 ms）；**未实测，属推算** | 中（约 100–150 行 JS，集中在一个模板文件） | FLIP 动效、缩放自适应、滚动高亮/面包屑回归；`mode!=="init"` 的筛选动画必须保持 | `app.js:1167-1222,161-186,2403-2466,2486` | `bench_browser2.py` 前后对比（长任务/`LayoutDuration`/`rect` 次数）；`bench_scroll.py` 前后对比；既有 Playwright 截图回归 |
| B2 | **阅读器按节 `content-visibility: auto` + `contain-intrinsic-size`**（建议按 h2 包 section，高度用字符数估算或首渲记录） | 长文档（概念词典/精讲/提示词库/讲义）打开与滚动 | PoC 实测布局 182–766 ms → 1.6–14.5 ms，`toPaint` 207–827 → 89–170 ms；**代价**：朴素 `auto 48px` 估算使 `offsetHeight` 缩水 29–77%，滚动条长度跳变 | 中（改 `renderArticle` 输出结构 + CSS + 高度估算 + 兼容 `scrollToHeading`） | ① 滚动条/锚点定位跳变；② Ctrl+F、复制、`#id` 锚点：MDN 明确 `auto` 仍可搜索/可聚焦；③ 需重算 `updateScrollUi` 的进度与 TOC | MDN content-visibility / contain-intrinsic-size / web.dev；`content_visibility_poc.json` | `bench_cv_poc.py` 扩展：记录 `scrollHeight` 与估算误差、`scrollToHeading` 定位偏差、页内查找命中；前后对比 `doc_live_stages.json` |
| B3 | 文档与提示词不内联（`DOCS`/`PROMPTS` 拆为外链按需加载，或只拆三篇超大文档） | 在线访问（GitHub Pages）；可接受 `file://` 打开时需联网/退化 | 首屏体积：内联数据占 1.2 M/1.53 M 字符，gzip 969 KB 预计可降至约 200–300 KB 级（**估算，未构建验证**）；本地解析/执行收益有限 | 高（改 `tools/build_index.py` 产物与路由、离线降级） | 破坏"单文件离线可读"承诺；影响 `validate_platform.py` 的 `index_html_chars`、内嵌文档数等检查项；需用户点头 | `payload_mix.py`；`build_index.py`；线上响应头 `compression.json` | 构建 slim 版 PoC 测首屏体积/gzip/`domInteractive`、离线 `file://` 打开行为、门禁复跑 |
| B4 | 资源外链 + 内容哈希长期缓存（CSS/JS 拆出为独立文件） | 在线访问；与 B3 搭配 | 回访者免重下 969 KB（现 `max-age=600`）；首次体积不变 | 高（改构建与部署结构） | 同 B3；且 GitHub Pages 无法自定义响应头（缓存靠文件名哈希 + 默认头） | 线上响应头；`compression.json` | 模拟回访（二次加载）对比请求字节数；CI/门禁复跑 |
| B5 | TOC/滚动定位改造：`updateScrollUi` 用 `IntersectionObserver` 或预计算区间二分，仅在索引变化时改 class；`renderArticle` 末尾与 `showDoc` 末尾的重复 `updateScrollUi` 合并 | 阅读器内长文档滚动 | `updateScrollUi` 从每帧 17–291 次 rect 读取降为 O(log n) 或零测量；对讲义/概念词典滚动帧有直接收益；对长文档主导的布局耗时收益有限 | 低–中（约 60 行） | 高亮切换时序、`rdProgress`/剩余时间文案、读完后写入 `READ_SET` | `app.js:2025-2052,2054-2094,2099-2115`；`glossary_scroll_detail.json` | `bench_scroll.py` 前后 frame p95/长任务；TOC 点击跳转与末尾“已读完”回归 |

### 5.3 workbench.html

| 编号 | 方案 | 适用条件 | 收益（实测/推算） | 成本 | 风险 | 资料依据 | 验证方式 |
|---|---|---|---|---|---|---|---|
| C1 | **`textWidth` 加 Memo 缓存 + 构建期预计算固定标签宽度** | 所有加载与切换 | 冷载 `measureText` 55 次 139 ms（Profile 中 `textWidth` 148–318 ms）；切换 rag 332 次 52 ms → 预计降 80% 以上；**未实测改后** | 低（缓存约 10 行；构建期预计算在 `build_workbench.py`） | 缓存键漏字体参数会错宽；中文字形回退与 `measureText` 结果需一致（以浏览器实测宽度为准，不手算） | `workbench.html:699` 附近 `textWidth`；`api_counts.json`、`bench_scroll.py` 切换计数 | `bench_browser2.py`/`bench_scroll.py` 前后对比 `measureText` 次数与加载长任务；截图比对标签截断/换行 |
| C2 | `ARCHS`（298 k 字符）延迟解析或按架构拆分 | 若接受改 `build_workbench.py` 产物 | 首屏脚本 205 ms 中约 2/3 来自 ARCHS 解析（**估算**）；gzip 229 KB 可降到约 40 KB 初始（若拆分） | 中 | **不能改成必须 `fetch` 外链**（违反 `file://` 直接打开约束）；折中：保留内联文本但改为 `<script type="application/json">` 由 `JSON.parse` 按需解析，需验证是否真省时 | `build_workbench.py` 头部注释；`payload_mix.py`；`browser_profile.json` | 构造两种产物测加载 ScriptDuration 与 `file://` 打开；截图回归 |
| C3 | `fitToView` 合并写后读（先读尺寸后写 transform，或 rAF 后测）；`renderArchTabs` 改事件委托 + 文档片段 | 所有加载 | `fitToView` 自耗时 168–190 ms（首次布局）、`renderArchTabs` 145 ms（单次）→ 预计可明显下降（**未实测**） | 低（约 30 行） | 缩放/居中计算误差、tab 高亮与键盘可达性 | `workbench.html:1781,1856`；`browser_profile.json` | `bench_browser2.py` 前后 `toPaint`/长任务；切架构与点击 tab 回归 |

### 5.4 优先级矩阵（收益/成本）

| 方案 | 收益 | 成本 | 风险 | 建议 |
|---|---|---|---|---|
| A2（+A1） | 高（实测 3–5× 首载改善、消除连接拒绝） | 低 | 低 | **P0 立即做** |
| A5 / A6 | 低–中 | 极低 | 低 | P0 顺手做 |
| B1 | 高（首屏长任务主体） | 中 | 低–中 | **P0 做，必须前后复测** |
| B5 | 中（滚动帧） | 低–中 | 低 | P0/P1 |
| C1 / C3 | 中（workbench 首载） | 低 | 低 | P0 |
| B2 | 高（大文档打开） | 中 | 中（高度/锚点） | P1，先解决高度估算 |
| C2 | 中–高 | 中 | 中（file:// 约束） | P1 |
| B3 / B4 | 网络侧高、本地执行侧低 | 高 | 高（离线承诺/构建门禁） | **P2，等用户决定** |
| A3 / A4 | 无收益/未知 | — | 高 | 否决 |

---

## 6. 推荐路线与待验证假设

### 推荐路线（按顺序）

1. **P0（低风险、可当天落地）**
   - `studio/app.py`：落地 A2（8-worker 池 + HTTP/1.1 keep-alive + TCP_NODELAY + 连接超时），并叠加 A5（响应预渲染/缓存头）与 `station.js` A6 并行取数。
   - `index.html`：落地 B1（`renderPrompts` init 快路径、`fitDagZoom` 先读后写、`setupScrollSpy` 预计算偏移）+ B5（`updateScrollUi` 去逐帧 rect 扫描）。
   - `workbench.html`：落地 C1（`textWidth` memo/预计算）+ C3（`fitToView`、`renderArchTabs`）。
   - 每项改完用同一套 `bench_*.py` 复测，并与改前 JSON 对比。
2. **P1（复测确认 P0 效果后）**
   - B2：按 h2 分节包 `content-visibility: auto`，高度用"字符数 × 系数"或首次渲染缓存估；验收标准：`offsetHeight` 误差 <5%、`scrollToHeading` 定位误差 <1 行、页内搜索可用。
   - C2：先做"`<script type="application/json">` + 懒 `JSON.parse`"小实验判断是否值得，不行再谈拆分。
3. **P2（需要用户确认后才动）**
   - B3/B4：文档按需加载 + 资源外链长期缓存；影响单文件离线承诺，需改 `build_index.py` 与门禁口径。

### 待验证假设

| 编号 | 假设 | 为什么不确定 | 验证实验 | 判定标准 |
|---|---|---|---|---|
| H1 | studio 的 10–225 ms 线程创建开销主要是本机 100% CPU 负载造成的，空闲机/普通用户机器上小得多 | 采样时主机满载；未在空闲机或 Linux 云主机复测（云主机无本项目目录） | 在空闲主机跑 `bench_thread_cost.py` + `bench_http.py` | 空闲机线程创建中位 <1 ms 则 A2 的"消除抖动"收益变小，但 A1（keep-alive）+ A2 仍应保留；若仍 >10 ms 则 A2 为必需 |
| H2 | B1 能把 index.html 首屏长任务从 665–765 ms 压到 300 ms 以内 | 只做了 profile 归因，未改代码实测 | 改 `app.js` 后重跑 `bench_browser2.py` + `bench_api_counts.py` | 长任务 ≤300 ms、`LayoutDuration` ≤0.5 s、rect 次数 <30；首屏视觉无变化 |
| H3 | `content-visibility` 的高度估算可做到误差 <5%，滚动条不跳 | PoC 用固定 48 px 占位，实测高度缩水 29–77% | 按节估算高度（字/行数）后再跑 `bench_cv_poc.py` 变体，记录 `scrollHeight` 误差与锚点偏移 | `offsetHeight` 与真实误差 <5%，`scrollToHeading` 偏移 ≤1 行 |
| H4 | 阅读器滚动卡顿主要来自布局/绘制而非 `updateScrollUi` | `updateScrollUi` 单独仅 1.7–12.9 ms/次；无头软渲染 + 满载放大了绘制成本 | 真机（有 GPU 的 Chrome）录 Performance trace，拆分 Layout / Paint / JS | 若 JS 占比 <20%，B5 仅作卫生项，B2 才是滚动主解 |
| H5 | 概念词典首次滚动 6.9 s 单帧是环境异常而非真实缺陷 | 仅在满载无头环境复现，热身后 12 步仅 299 ms | 空闲机 + 有头 Chrome + 同步骤复测 3 次 | 复测 <500 ms 则记为环境伪影；可复现则升级为 P0 缺陷单独查 |
| H6 | B3 拆分后首屏 gzip 可降到 200–300 KB、`domInteractive` 明显下降 | 未构建 slim 产物实测 | 生成不含 `DOCS`/`PROMPTS` 的临时构建（只测不提交）对比体积与加载 | 体积与 `domInteractive` 收益确认后才与用户讨论是否改构建 |
| H7 | workbench 的 `textWidth` 缓存/预计算能把冷载 `measureText` 139 ms 与切换 52 ms 降到 <30 ms | 只做了调用计数，未做改后实测 | C1 改后重跑 `bench_browser2.py` 与 `bench_scroll.py` | 冷载长任务从 399–424 ms 降到 <250 ms，切换 `toPaint` <80 ms |
| H8 | GitHub Pages 默认压缩/缓存下，B3/B4 对回访者收益有限（`max-age=600`） | 只测了响应头，未测真实 CDN 二次访问 | 线上二次访问抓包对比传输字节 | 若回访仍传输完整 969 KB，则 B4 的价值上升 |

---

## 7. 未验证项与边界

- **环境**：全部读数取自 100% CPU 占用下的 Windows 本机回环；无头 Chromium 为软件渲染。真实用户机器、手机、有 GPU 的浏览器、跨网络（含 GitHub Pages CDN）均未测。
- **未实跑的设计项**：B1、B5、C1、C3、C2 的改后收益均为推算；B3/B4 未构建 PoC；A5/A6 未实测。
- **已实跑但有边界**：A1/A2/A3 仅在临时脚本中以子类方式验证（未改 `studio/app.py` 源文件）；`content-visibility` 为运行时注入 CSS 的 PoC，未验证锚点、Ctrl+F、复制、打印。
- **异常读数**：概念词典首次滚动 6.9 s 单帧、部分静态资源 238 ms 离群、`performance.memory` 读数被浏览器接口封顶（均只在满载无头环境出现）。
- **本轮不改任何业务文件**；实验脚本已迁入 `tools/perf/`，可重复执行。

---

## 8. 外部资料依据

- Python 文档 `http.server`（`ThreadingHTTPServer` 为浏览器预开连接而设、`BaseHTTPRequestHandler` 变量）：<https://docs.python.org/3/library/http.server.html>
- CPython `Lib/http/server.py`（`protocol_version = "HTTP/1.0"`，注释 "Set this to HTTP/1.1 to enable automatic keepalive"）：<https://github.com/python/cpython/blob/main/Lib/http/server.py>
- MDN《使用 CSS 局限》`content-visibility: auto` 与 `hidden` 区别（`auto` 跳过屏外内容但保持可搜索、可聚焦）：<https://developer.mozilla.org/zh-CN/docs/Web/CSS/Guides/Containment/Using>
- MDN `content-visibility`：<https://developer.mozilla.org/en-US/docs/Web/CSS/Reference/Properties/content-visibility>
- MDN `contain-intrinsic-size`（占位尺寸与 `auto` 记忆上次渲染尺寸）：<https://developer.mozilla.org/en-US/docs/Web/CSS/contain-intrinsic-size>
- web.dev《content-visibility：可提升渲染性能的新 CSS 属性》（`contain-intrinsic-size` 作为占位高度）：<https://web.developers.google.cn/articles/content-visibility?hl=zh_cn>
