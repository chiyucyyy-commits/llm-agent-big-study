#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""将 21 个交互架构工作站打包为纯静态单文件 workbench.html（零后端、file:// 与 GitHub Pages 直接打开）。"""
import importlib
import json
import os
import sys
from pathlib import Path

STUDIO_DIR = Path(__file__).resolve().parent
ROOT = STUDIO_DIR.parent
if str(STUDIO_DIR) not in sys.path:
    sys.path.insert(0, str(STUDIO_DIR))


def load_archs() -> dict:
    entries = json.loads((STUDIO_DIR / "archs.json").read_text(encoding="utf-8"))
    entries.sort(key=lambda item: item["order"])
    return {item["id"]: importlib.import_module(item["module"]).ARCH for item in entries}


ARCHS = load_archs()


def load_concepts() -> dict:
    p = ROOT / "data" / "roadmap.json"
    if not p.exists():
        return {}
    raw = json.loads(p.read_text(encoding="utf-8"))
    return {
        n["id"]: {"title": n["title"], "domain": n["domain"], "purpose": n["purpose"]}
        for n in raw.get("nodes", [])
    }


def js_json(obj) -> str:
    return (
        json.dumps(obj, ensure_ascii=False, separators=(",", ":"))
        .replace("</", "<\\/")
        .replace("\u2028", "\u2028")
        .replace("\u2029", "\u2029")
    )




EXTRA_CSS = r'''/* 静态单文件工作站顶部切站栏 + 平移缩放视口 + 知识关联 */
.arch-bar{
  flex:0 0 auto;display:flex;align-items:center;gap:6px;padding:8px 18px;
  background:var(--paper-2);border-bottom:1px solid var(--line);overflow-x:auto;scrollbar-width:thin;
}
.arch-grp{flex:none;font-size:11px;font-weight:600;color:var(--faint);padding:0 4px;white-space:nowrap}
.arch-sep{flex:none;width:1px;height:18px;background:var(--line);margin:0 4px}
.arch-tab{
  flex:none;padding:5px 12px;border:1px solid var(--line);border-radius:7px;
  background:var(--surface);color:var(--muted);font:500 12.5px var(--sans);cursor:pointer;
  transition:border-color var(--dur-fast) var(--ease-out),color var(--dur-fast) var(--ease-out),background-color var(--dur-fast) var(--ease-out);white-space:nowrap;
}
.arch-tab:hover{border-color:var(--accent);color:var(--accent)}
.arch-tab.active{background:var(--ink);border-color:var(--ink);color:var(--paper);font-weight:600}
.layout{height:auto;flex:1;min-height:0}
.pz-viewport{
  position:relative;width:100%;height:100%;overflow:hidden;cursor:grab;user-select:none;
  background-color:var(--paper-2);
  background-image:radial-gradient(var(--line) 1px,transparent 1px);background-size:20px 20px;
}
.pz-viewport.is-grabbing{cursor:grabbing}
.pz-world{position:absolute;left:0;top:0;transform-origin:0 0;will-change:transform}
.submodal-canvas{flex:1 1 auto;padding:0;overflow:hidden;height:520px;min-height:320px;max-height:66vh}
.zoom-bar{
  position:absolute;right:18px;bottom:16px;z-index:15;display:inline-flex;align-items:center;
  background:var(--surface);border:1px solid var(--line);border-radius:8px;overflow:hidden;
  box-shadow:var(--shadow-sm);
}
.zoom-bar button{
  height:30px;min-width:32px;padding:0 9px;border:0;border-right:1px solid var(--line);
  background:transparent;color:var(--ink-2);font:600 12px var(--sans);cursor:pointer;
}
.zoom-bar button:last-child{border-right:0}
.zoom-bar button:hover{background:var(--tint);color:var(--ink)}
.zoom-pct{padding:0 9px;font:500 11.5px var(--mono);color:var(--muted);border-right:1px solid var(--line);user-select:none}
.pz-hint{
  position:absolute;left:18px;top:12px;z-index:5;font-size:11.5px;color:var(--faint);
  pointer-events:none;background:var(--surface);padding:3px 9px;border-radius:6px;border:1px solid var(--line);
}
.d-crefs{display:flex;flex-wrap:wrap;gap:6px;margin-top:6px}
.d-cref{
  display:inline-flex;align-items:center;gap:5px;padding:4px 9px;border:1px solid var(--line);
  border-radius:6px;background:var(--paper-2);text-decoration:none;font-size:12px;color:var(--ink-2);
  transition:border-color var(--dur-fast) var(--ease-out),color var(--dur-fast) var(--ease-out);
}
.d-cref b{font-family:var(--mono);font-size:11px;color:var(--accent)}
.d-cref:hover{border-color:var(--accent);color:var(--ink)}
.d-doclinks{display:flex;flex-direction:column;gap:5px;margin-top:6px}
.d-doclink{
  display:block;padding:7px 10px;border:1px solid var(--line);border-radius:7px;
  background:var(--paper-2);color:var(--accent-2);text-decoration:none;font-size:12.5px;font-weight:500;
  transition:border-color var(--dur-fast) var(--ease-out),background-color var(--dur-fast) var(--ease-out);
}
.d-doclink:hover{border-color:var(--accent);background:var(--accent-soft)}
@media (max-width: 640px){
  .pz-hint{display:none}
  .zoom-bar{right:10px;bottom:10px}
}'''

HTML_TEMPLATE = r'''<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>架构交互工作站 · LLM Agent Big Study</title>
<script>
(function(){
  try {
    // 优先级：URL 参数 > localStorage > 系统偏好
    const urlTheme = new URLSearchParams(location.search).get('theme');
    const storedTheme = localStorage.getItem("llm-agent-big-study-theme");
    const systemTheme = window.matchMedia("(prefers-color-scheme: dark)").matches ? "night" : "light";
    const theme = urlTheme || storedTheme || systemTheme;
    document.documentElement.dataset.theme = theme;
  } catch(e) {
    document.documentElement.dataset.theme = "light";
  }
})();
</script>
<style>
__CSS__
__EXTRA_CSS__
</style>
</head>
<body>

<header class="topbar">
  <div class="brand">
    <a href="__BACK_BASE__#architectures" data-base="__BACK_BASE__" class="back" id="wb-back" title="返回学习手册">← 返回学习手册</a>
    <div class="brand-txt">
      <div class="brand-name"><span id="brand-name"></span> <span class="brand-en" id="brand-en"></span></div>
      <div class="brand-paper" id="brand-paper"></div>
    </div>
  </div>

  <div class="mode-switch" id="mode-switch" title="切换专业版 / 教学版">
    <div class="mode-pill" id="mode-pill"></div>
    <button class="mode-opt active" data-mode="pro"><svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M9 3h6M10 3v5.5L5.2 17a2 2 0 0 0 1.7 3h10.2a2 2 0 0 0 1.7-3L14 8.5V3"/></svg><span>专业版</span></button>
    <button class="mode-opt" data-mode="teach"><svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M2 5.5A2.5 2.5 0 0 1 4.5 3H11v18H4.5A2.5 2.5 0 0 0 2 22V5.5ZM22 5.5A2.5 2.5 0 0 0 19.5 3H13v18h6.5a2.5 2.5 0 0 1 2.5 1V5.5Z"/></svg><span>教学版</span></button>
  </div>

  <div class="top-actions">
    <button id="btn-paper" class="tbtn" title="打开整篇导读抽屉"><svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8Z"/><path d="M14 2v6h6M8 13h8M8 17h5"/></svg><span>全文导读</span></button>
    <button id="btn-play" class="tbtn primary" title="按顺序高亮各模块执行过程"><svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="6 4 20 12 6 20 6 4"/></svg><span>播放数据流</span></button>
    <button id="btn-side" class="tbtn" title="展开/收起详情侧栏" aria-label="展开或收起详情侧栏" aria-expanded="false">详情</button>
    <button id="btn-theme" class="tbtn" title="切换深色主题" aria-label="切换 Light / Night 主题" aria-pressed="false">主题</button>
  </div>
</header>

<nav class="arch-bar" id="arch-tabs" aria-label="切换架构工作站"></nav>

<div class="layout">
  <main class="canvas-wrap">
    <div class="pz-viewport" id="main-viewport">
      <div class="pz-world" id="main-world">
        <svg id="stage" xmlns="http://www.w3.org/2000/svg">
          <defs>
            <marker id="arrow" viewBox="0 0 12 12" markerUnits="userSpaceOnUse" refX="9.6" refY="6" markerWidth="9" markerHeight="9" orient="auto">
              <path d="M1.8,2.2 L10.2,6 L1.8,9.8 L4.0,6 Z" class="arrow-fill"></path>
            </marker>
            <marker id="arrow-active" viewBox="0 0 12 12" markerUnits="userSpaceOnUse" refX="9.6" refY="6" markerWidth="10" markerHeight="10" orient="auto">
              <path d="M1.8,2.2 L10.2,6 L1.8,9.8 L4.0,6 Z" class="arrow-fill-active"></path>
            </marker>
          </defs>
          <g id="edges"></g>
          <g id="particles"></g>
          <g id="nodes"></g>
        </svg>
      </div>
    </div>

    <div class="pz-hint">拖拽画布平移 · 滚轮缩放 · 双击空白复位</div>
    <div class="legend" id="legend"></div>

    <div class="zoom-bar" role="group" aria-label="画布缩放控制">
      <button type="button" id="zoom-out" title="缩小">−</button>
      <span class="zoom-pct" id="zoom-pct">100%</span>
      <button type="button" id="zoom-in" title="放大">＋</button>
      <button type="button" id="zoom-fit" title="自动适应屏幕">适应</button>
    </div>

    <div class="flow-controls hidden" id="flow-controls">
      <button id="fc-play" title="暂停或继续" aria-label="暂停或继续"><svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/></svg></button>
      <button id="fc-next" title="单步前进" aria-label="单步前进"><svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="5 4 15 12 5 20 5 4"/><line x1="19" y1="5" x2="19" y2="19"/></svg></button>
      <div class="fc-speed">
        <button class="spd active" data-s="1">1×</button>
        <button class="spd" data-s="2">2×</button>
        <button class="spd" data-s="0.5">0.5×</button>
      </div>
      <div class="fc-track"><div class="fc-bar" id="fc-bar"></div></div>
      <span class="fc-stepname" id="fc-stepname"></span>
      <button id="fc-stop" title="停止播放" aria-label="停止播放"><svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg></button>
    </div>

    <div class="flow-caption" id="flow-caption">
      <div class="fcap-head">
        <span class="fcap-tag" id="fcap-tag"></span>
        <span class="fcap-op" id="fcap-op"></span>
        <span class="fcap-dims" id="fcap-dims"></span>
      </div>
      <div class="fcap-text" id="fcap-text"></div>
    </div>

    <div class="hover-tip hidden" id="hover-tip"></div>
  </main>

  <aside class="side">
    <div class="side-scroll">
      <div class="placeholder" id="placeholder">
        <div class="ph-icon" aria-hidden="true"><svg viewBox="0 0 40 40" width="38" height="38" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="20" cy="20" r="16" stroke="#cbd5e1"/><polygon points="24.5 15.5 21.8 21.8 15.5 24.5 18.2 18.2 24.5 15.5" fill="#eaf1fd" stroke="#2a6fdb"/><circle cx="20" cy="20" r="1.6" fill="#2a6fdb" stroke="none"/></svg></div>
        <p>悬停模块看摘要，点击查看机理与站内关联材料<br>点击带徽章的模块可展开内部结构</p>
      </div>

      <div class="detail hidden" id="detail">
        <h2 id="d-title"></h2>
        <div class="d-en" id="d-en"></div>
        <div class="d-shape" id="d-shape"></div>
        <div class="d-one" id="d-one"></div>
        <div id="d-facts" class="facts"></div>
        <div id="d-sections"></div>
        <button class="drill hidden" id="btn-drill">展开内部结构</button>
      </div>

      <div class="arch-sum" id="arch-sum">
        <h3>架构一句话</h3>
        <p id="arch-summary"></p>
      </div>
    </div>
  </aside>
</div>

<div class="submodal hidden" id="submodal">
  <div class="submodal-box">
    <div class="submodal-head">
      <div>
        <div class="submodal-kicker" id="sub-kicker">内部结构</div>
        <h3 id="sub-title"></h3>
      </div>
      <div class="submodal-actions">
        <button id="btn-subback" class="tbtn hidden">← 返回</button>
        <button id="btn-subclose" class="tbtn"><svg class="ico" viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg><span>关闭</span></button>
      </div>
    </div>
    <div class="submodal-canvas">
      <div class="pz-viewport" id="sub-viewport">
        <div class="pz-world" id="sub-world">
          <svg id="substage" xmlns="http://www.w3.org/2000/svg">
            <defs>
              <marker id="subarrow" viewBox="0 0 12 12" markerUnits="userSpaceOnUse" refX="9.6" refY="6" markerWidth="8.5" markerHeight="8.5" orient="auto">
                <path d="M1.8,2.2 L10.2,6 L1.8,9.8 L4.0,6 Z" class="arrow-fill"></path>
              </marker>
            </defs>
            <g id="sub-edges"></g>
            <g id="sub-nodes"></g>
          </svg>
        </div>
      </div>
    </div>
    <div class="submodal-tip" id="sub-tip"></div>
  </div>
</div>

<div class="paper-drawer" id="paper-drawer">
  <div class="paper-head">
    <div>
      <div class="paper-kicker">全文导读</div>
      <h2 id="paper-title"></h2>
    </div>
    <button id="paper-close" class="tbtn"><svg class="ico" viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/></svg><span>关闭</span></button>
  </div>
  <div class="paper-body" id="paper-body"></div>
</div>

<script type="application/json" id="archData">__ARCHS__</script>
<script type="application/json" id="conceptData">__CONCEPTS__</script>
<script>
__STATIC_JS__
</script>
</body>
</html>
'''


def build_workbench_html() -> str:
    css = (STUDIO_DIR / "static" / "style.css").read_text(encoding="utf-8")
    back_base = "index.html"
    concepts = load_concepts()
    core_js = (STUDIO_DIR / "static" / "graph_core.js").read_text(encoding="utf-8")
    shared_js = (STUDIO_DIR / "static" / "workbench_shared.js").read_text(encoding="utf-8")
    wb_js = (STUDIO_DIR / "static" / "workbench_core.js").read_text(encoding="utf-8")
    static_js = core_js + "\n" + shared_js + "\n" + wb_js
    return (
        HTML_TEMPLATE
        .replace("__CSS__", css)
        .replace("__EXTRA_CSS__", EXTRA_CSS)
        .replace("__BACK_BASE__", back_base)
        .replace("__ARCHS__", js_json(ARCHS))
        .replace("__CONCEPTS__", js_json(concepts))
        .replace("__STATIC_JS__", static_js)
    )


def main():
    out = build_workbench_html()
    target = ROOT / "workbench.html"
    tmp = target.with_name(target.name + ".tmp")
    tmp.write_bytes(out.encode("utf-8"))
    os.replace(tmp, target)
    print(f"workbench.html written: {len(out)} chars, {len(ARCHS)} stations embedded")


if __name__ == "__main__":
    main()
