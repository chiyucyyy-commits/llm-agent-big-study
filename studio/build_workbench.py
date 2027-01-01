#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""将 21 个交互架构工作站打包为纯静态单文件 workbench.html（零后端、file:// 与 GitHub Pages 直接打开）。"""
import json
import os
import sys
from pathlib import Path

STUDIO_DIR = Path(__file__).resolve().parent
ROOT = STUDIO_DIR.parent
if str(STUDIO_DIR) not in sys.path:
    sys.path.insert(0, str(STUDIO_DIR))

import data_agent_harness
import data_autogpt
import data_bert
import data_bigtech_agent
import data_clip
import data_diffusion
import data_eval_governance
import data_gpt
import data_langchain
import data_llama
import data_llm_agent
import data_mixtral
import data_rag
import data_resnet
import data_scenet
import data_segformer
import data_stable_diffusion
import data_transformer
import data_unet
import data_vit
import data_yolo

ARCHS = {
    "llm_agent": data_llm_agent.ARCH,
    "agent_harness": data_agent_harness.ARCH,
    "bigtech_agent": data_bigtech_agent.ARCH,
    "eval_governance": data_eval_governance.ARCH,
    "transformer": data_transformer.ARCH,
    "resnet": data_resnet.ARCH,
    "vit": data_vit.ARCH,
    "segformer": data_segformer.ARCH,
    "scenet": data_scenet.ARCH,
    "bert": data_bert.ARCH,
    "gpt": data_gpt.ARCH,
    "diffusion": data_diffusion.ARCH,
    "clip": data_clip.ARCH,
    "llama": data_llama.ARCH,
    "stable_diffusion": data_stable_diffusion.ARCH,
    "yolo": data_yolo.ARCH,
    "unet": data_unet.ARCH,
    "mixtral": data_mixtral.ARCH,
    "rag": data_rag.ARCH,
    "langchain": data_langchain.ARCH,
    "autogpt": data_autogpt.ARCH,
}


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



STATIC_JS_TEMPLATE = r'''

(() => {
  let __ARCH = null;
  const A = () => __ARCH || (__ARCH = JSON.parse(document.getElementById("archData").textContent));
  let __CONCEPT = null;
  const C = () => __CONCEPT || (__CONCEPT = JSON.parse(document.getElementById("conceptData").textContent));
  const SVG_NS = "http://www.w3.org/2000/svg";
  const $ = id => document.getElementById(id);
  const el = (t, a = {}, p = null) => {
    const e = document.createElementNS(SVG_NS, t);
    for (const [k, v] of Object.entries(a)) e.setAttribute(k, v);
    if (p) p.appendChild(e);
    return e;
  };
  const esc = s => String(s || "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");

  const THEME_KEY = "llm-agent-big-study-theme";
  function applyTheme(theme, save) {
    const next = theme === "night" ? "night" : "light";
    document.documentElement.dataset.theme = next;
    const btn = $("btn-theme");
    if (btn) { btn.setAttribute("aria-pressed", String(next === "night")); btn.title = next === "night" ? "切换到浅色主题" : "切换到深色主题"; }
    if (save) { try { localStorage.setItem(THEME_KEY, next); } catch (e) {} }
  }
  applyTheme(document.documentElement.dataset.theme || "light", false);
  window.addEventListener("storage", e => { if (e.key === THEME_KEY && e.newValue) applyTheme(e.newValue, false); });

  let ARCH = "llm_agent";
  let graph = null, flow = [], currentMode = "pro", currentModule = null;
  let subStack = [];
  const FlowState = { IDLE: "idle", PLAYING: "playing", PAUSED: "paused", STEPPING: "stepping" };
  let FLOW = { state: FlowState.IDLE, step: -1, cursor: 0, speed: 1, token: 0, rafs: new Set(), timers: new Set(), waiters: new Set(), particles: new Set() };
  Object.defineProperty(FLOW, "running", { get() { return this.state !== FlowState.IDLE; } });
  function wait(ms) {
    return new Promise(resolve => {
      const cancel = () => { clearTimeout(timer); FLOW.timers.delete(timer); FLOW.waiters.delete(cancel); resolve(false); };
      const timer = setTimeout(() => { FLOW.timers.delete(timer); FLOW.waiters.delete(cancel); resolve(true); }, ms / FLOW.speed);
      FLOW.timers.add(timer); FLOW.waiters.add(cancel);
    });
  }
  function clearAsync() {
    const w = FLOW.wake; FLOW.wake = null; if (w) w();
    FLOW.waiters.forEach(fn => fn()); FLOW.waiters.clear();
    FLOW.timers.forEach(clearTimeout); FLOW.timers.clear();
    FLOW.rafs.forEach(cancelAnimationFrame); FLOW.rafs.clear();
    FLOW.particles.forEach(p => p.remove()); FLOW.particles.clear();
  }

  /* ---------- 视口自适应 + 鼠标拖拽平移 + 滚轮缩放控制器 ---------- */
  function createPanZoom(viewportEl, worldEl, zoomReadoutEl) {
    const st = { scale: 1, tx: 0, ty: 0, cw: 800, ch: 500, dragging: false, moved: false, sx: 0, sy: 0, stx: 0, sty: 0 };

    function apply() {
      worldEl.style.transform = `translate(${st.tx.toFixed(1)}px, ${st.ty.toFixed(1)}px) scale(${st.scale.toFixed(4)})`;
      if (zoomReadoutEl) zoomReadoutEl.textContent = Math.round(st.scale * 100) + "%";
    }

    function setContentSize(w, h) {
      st.cw = Math.max(100, w);
      st.ch = Math.max(100, h);
    }

    function fitToView(pad = 40) {
      const vw = viewportEl.clientWidth || 800;
      const vh = viewportEl.clientHeight || 500;
      const sx = (vw - pad * 2) / st.cw;
      const sy = (vh - pad * 2 - 28) / st.ch;
      st.scale = Math.max(0.32, Math.min(1.12, Math.min(sx, sy)));
      st.tx = (vw - st.cw * st.scale) / 2;
      st.ty = Math.max(20, (vh - st.ch * st.scale) / 2 - 8);
      apply();
    }

    function zoomAt(factor, clientX, clientY) {
      const rect = viewportEl.getBoundingClientRect();
      const px = clientX !== undefined ? clientX - rect.left : rect.width / 2;
      const py = clientY !== undefined ? clientY - rect.top : rect.height / 2;
      const next = Math.max(0.32, Math.min(2.6, st.scale * factor));
      const ratio = next / st.scale;
      st.tx = px - (px - st.tx) * ratio;
      st.ty = py - (py - st.ty) * ratio;
      st.scale = next;
      apply();
    }

    viewportEl.addEventListener("wheel", ev => {
      ev.preventDefault();
      const clamped = Math.max(-120, Math.min(120, ev.deltaY));
      zoomAt(Math.exp(-clamped * 0.0015), ev.clientX, ev.clientY);
    }, { passive: false });

    viewportEl.addEventListener("pointerdown", ev => {
      if (ev.button !== 0) return;
      if (ev.target.closest("button, a, .zoom-bar, .flow-controls")) return;
      st.dragging = true;
      st.moved = false;
      st.sx = ev.clientX;
      st.sy = ev.clientY;
      st.stx = st.tx;
      st.sty = st.ty;
      viewportEl.classList.add("is-grabbing");
    });

    window.addEventListener("pointermove", ev => {
      if (!st.dragging) return;
      const dx = ev.clientX - st.sx;
      const dy = ev.clientY - st.sy;
      if (!st.moved && Math.hypot(dx, dy) > 5) st.moved = true;
      if (st.moved) {
        st.tx = st.stx + dx;
        st.ty = st.sty + dy;
        apply();
      }
    });

    window.addEventListener("pointerup", () => {
      if (!st.dragging) return;
      st.dragging = false;
      viewportEl.classList.remove("is-grabbing");
      if (st.moved) setTimeout(() => { st.moved = false; }, 60);
    });

    viewportEl.addEventListener("dblclick", ev => {
      if (ev.target.closest("g.node, button, a")) return;
      fitToView();
    });

    return { setContentSize, fitToView, zoomAt, isMoved: () => st.moved };
  }

  const mainPZ = createPanZoom($("main-viewport"), $("main-world"), $("zoom-pct"));
  const subPZ = createPanZoom($("sub-viewport"), $("sub-world"), null);

  const ICO_PLAY = '<svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="6 4 20 12 6 20 6 4"/></svg>';
  const ICO_PAUSE = '<svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/></svg>';
  const ICO_STOP = '<svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="5" width="14" height="14" rx="2"/></svg>';

  let archTabsBuilt = false;
  function renderArchTabs() {
    const bar = $("arch-tabs");
    if (!bar) return;
    if (!archTabsBuilt) {
      const agentIds = ["llm_agent", "agent_harness", "bigtech_agent", "eval_governance"];
      const classicIds = ["transformer", "resnet", "vit", "segformer", "scenet", "bert", "gpt", "diffusion", "clip", "llama", "stable_diffusion", "yolo", "unet", "mixtral"];
      const sysIds = ["rag", "langchain", "autogpt"];
      const mk = id => {
        if (!A()[id]) return "";
        const m = A()[id].meta;
        return `<button type="button" class="arch-tab" data-arch-id="${id}" aria-pressed="false">${esc(m.name)}</button>`;
      };
      bar.innerHTML = `<span class="arch-grp">Agent 工程</span>` + agentIds.map(mk).join("") +
        `<span class="arch-sep" aria-hidden="true"></span><span class="arch-grp">模型与视觉架构</span>` + classicIds.map(mk).join("") +
        `<span class="arch-sep" aria-hidden="true"></span><span class="arch-grp">检索与框架</span>` + sysIds.map(mk).join("");
      bar.addEventListener("click", ev => {
        const btn = ev.target.closest(".arch-tab");
        if (btn && btn.dataset.archId) switchArch(btn.dataset.archId, true);
      });
      archTabsBuilt = true;
    }
    bar.querySelectorAll(".arch-tab").forEach(btn => {
      const on = btn.dataset.archId === ARCH;
      btn.classList.toggle("active", on);
      btn.setAttribute("aria-pressed", on ? "true" : "false");
    });
  }

  function switchArch(id, pushHash) {
    if (!A()[id]) id = "llm_agent";
    stopFlow();
    closeSub();
    $("paper-drawer").classList.remove("open");
    ARCH = id;
    currentModule = null;
    const nextHash = "#/a/" + id;
    if (pushHash && location.hash !== nextHash) {
      try { history.replaceState(null, "", location.search + nextHash); } catch (e) { location.hash = nextHash; }
    }
    const a = A()[ARCH];
    graph = { nodes: a.nodes, edges: a.edges };
    flow = a.flow || [];
    $("brand-name").textContent = a.meta.name;
    $("brand-en").textContent = a.meta.en;
    $("brand-paper").textContent = a.meta.paper;
    $("paper-title").textContent = a.meta.name;
    document.title = a.meta.name + " · 架构交互工作站";
    renderArchTabs();
    $("placeholder").classList.remove("hidden");
    $("detail").classList.add("hidden");
    drawGraph($("stage"), $("edges"), $("nodes"), graph, true);
    const sz = fitSvg($("stage"), graph.nodes);
    mainPZ.setContentSize(sz.w, sz.h);
    buildLegend();
    renderSummary();
    mainPZ.fitToView();
    movePill();
  }

  function renderSummary() {
    const m = A()[ARCH].meta;
    $("arch-summary").textContent = currentMode === "pro" ? m.summary_pro : m.summary_teach;
  }

  function fitSvg(svg, nodes) {
    const list = svg._wbNodes || nodes;
    let mx = 0, my = 0;
    list.forEach(n => { mx = Math.max(mx, n.x + n.w); my = Math.max(my, n.y + n.h); });
    const w = mx + 48, h = my + 48;
    svg.setAttribute("viewBox", `0 0 ${w} ${h}`);
    svg.setAttribute("width", w);
    svg.setAttribute("height", h);
    return { w, h };
  }

  function positionTooltip(tip, anchorEl, wrapEl) {
    if (!anchorEl) return;
    const anchorRect = anchorEl.getBoundingClientRect();
    const wrapRect = wrapEl.getBoundingClientRect();
    const pad = 8;
    const maxW = Math.max(140, Math.min(240, wrapRect.width - pad * 2));
    tip.style.width = maxW + "px";
    tip.style.maxWidth = maxW + "px";
    const tipW = tip.offsetWidth || maxW;
    const tipH = tip.offsetHeight || 90;
    const acx = anchorRect.left + anchorRect.width / 2;
    const acy = anchorRect.top + anchorRect.height / 2;

    const overlapArea = (a, b) => {
      const w = Math.min(a.right, b.right) - Math.max(a.left, b.left);
      const h = Math.min(a.bottom, b.bottom) - Math.max(a.top, b.top);
      return w > 0 && h > 0 ? w * h : 0;
    };
    const nodeRects = [...wrapEl.querySelectorAll("#nodes .node-box")].map(b => {
      const r = b.getBoundingClientRect();
      return { left: r.left - 3, right: r.right + 3, top: r.top - 3, bottom: r.bottom + 3 };
    });
    const minL = wrapRect.left + pad, maxR = wrapRect.right - pad - tipW;
    const minT = wrapRect.top + pad, maxB = wrapRect.bottom - pad - tipH;

    const evalPos = (left, top) => {
      const rect = { left, right: left + tipW, top, bottom: top + tipH };
      let overlap = 0;
      for (const nr of nodeRects) overlap += overlapArea(rect, nr);
      return overlap;
    };

    const cands = [];
    for (const d of [10, 24, 44, 72, 110, 150]) {
      cands.push(
        { left: acx - tipW / 2, top: anchorRect.bottom + d },
        { left: acx - tipW / 2, top: anchorRect.top - tipH - d },
        { left: anchorRect.right + d, top: acy - tipH / 2 },
        { left: anchorRect.left - tipW - d, top: acy - tipH / 2 }
      );
    }
    for (const c of cands) {
      if (c.left >= minL && c.left <= maxR && c.top >= minT && c.top <= maxB && evalPos(c.left, c.top) === 0) {
        tip.style.left = (c.left - wrapRect.left) + "px";
        tip.style.top = (c.top - wrapRect.top) + "px";
        return;
      }
    }

    let best = null, bestD = Infinity;
    const stepX = Math.max(22, Math.round(tipW / 7));
    const stepY = 20;
    for (let top = minT; top <= maxB; top += stepY) {
      for (let left = minL; left <= maxR; left += stepX) {
        if (evalPos(left, top) !== 0) continue;
        const dist = Math.hypot(left + tipW / 2 - acx, top + tipH / 2 - acy);
        if (dist < bestD) { bestD = dist; best = { left, top }; }
      }
    }
    if (!best) {
      best = { left: Math.max(minL, Math.min(acx - tipW / 2, maxR)), top: Math.max(minT, Math.min(anchorRect.bottom + 10, maxB)) };
    }
    tip.style.left = (best.left - wrapRect.left) + "px";
    tip.style.top = (best.top - wrapRect.top) + "px";
  }

  function drawGraph(svg, edgesG, nodesG, g, interactive) {
    return window.WbGraph.drawGraph(svg, edgesG, nodesG, g, interactive, {
      onOpen: (id) => { if (!mainPZ.isMoved()) openDetail(id); }
    });
  }

  function buildLegend() {
    const map = { io: "输入/输出", enc: "编码/检索", stage: "核心阶段", mid: "中间状态", dec: "解码/治理" };
    const seen = new Set();
    graph.nodes.forEach(n => seen.add(n.kind));
    const lg = $("legend"); lg.innerHTML = "";
    seen.forEach(k => {
      const item = document.createElement("span"); item.className = "lg"; item.dataset.kind = k;
      const dot = document.createElement("span"); dot.className = "dot";
      item.appendChild(dot); item.appendChild(document.createTextNode(map[k] || k));
      lg.appendChild(item);
    });
  }
  function setSideOpen(open) {
    const side = document.querySelector(".side");
    if (side) side.classList.toggle("open", open);
    if ($("btn-side")) $("btn-side").setAttribute("aria-expanded", String(open));
  }

  function getMod(id) { return A()[ARCH].modules[id] || null; }

  function showHover(n, nodeEl) {
    if (FLOW.running || mainPZ.isMoved()) return;
    const tip = $("hover-tip");
    const m = getMod(n.id);
    const one = m ? (m[currentMode] || m.pro || {}).one : "";
    tip.innerHTML = `<div class="ht-t">${esc(n.label)}</div>` +
      (one ? `<div>${esc(one)}</div>` : (n.en ? `<div>${esc(n.en)}</div>` : "")) +
      (n.shape ? `<div class="ht-s">${esc(n.shape)}</div>` : "");
    tip.classList.remove("hidden");
    moveHover(nodeEl);
  }
  function moveHover(nodeEl) {
    positionTooltip($("hover-tip"), nodeEl, document.querySelector(".canvas-wrap"));
  }
  function hideHover() { $("hover-tip").classList.add("hidden"); }

  function openDetail(id) {
    const m = getMod(id);
    if (!m) {
      const n = graph.nodes.find(x => x.id === id);
      if (n) renderDetail({ title: n.label, en: n.en || "", shape: n.shape || "",
        pro: { one: "输入/输出端点。", mech: "", facts: [] },
        teach: { one: "数据进入或离开的端点。", mech: "", facts: [] } });
      return;
    }
    currentModule = m;
    renderDetail(m);
  }

  function renderDetail(m) {
    $("placeholder").classList.add("hidden");
    $("detail").classList.remove("hidden");
    const c = m[currentMode] || m.pro || {};
    $("d-title").textContent = m.title || "";
    $("d-en").textContent = m.en || "";
    $("d-shape").textContent = m.shape || "";
    $("d-shape").classList.toggle("hidden", !m.shape);
    $("d-one").textContent = c.one || "";
    $("d-facts").innerHTML = (c.facts || []).map(f => `<span class="fact">${esc(f)}</span>`).join("");
    let secs = "";
    if (c.mech) secs += `<div class="sec"><div class="sec-t">${currentMode === "pro" ? "机理与工程取舍" : "原理解释"}</div><div class="sec-b">${esc(c.mech)}</div></div>`;
    if (c.quote) secs += `<div class="sec"><div class="sec-t">核心要点</div><div class="sec-b quote">${esc(c.quote)}</div></div>`;
    if (m.concepts && m.concepts.length) {
      const items = m.concepts.map(cid => {
        const cn = C()[cid];
        if (!cn) return "";
        return `<a class="d-cref" href="index.html#concepts"><b>${esc(cid)}</b><span>${esc(cn.title)}</span></a>`;
      }).filter(Boolean).join("");
      if (items) secs += `<div class="sec"><div class="sec-t">关联概念（来自主站 60 概念图谱）</div><div class="d-crefs">${items}</div></div>`;
    }
    if (m.docs && m.docs.length) {
      const links = m.docs.map(d =>
        `<a class="d-doclink" href="index.html#/doc/${encodeURIComponent(d.path)}">${esc(d.label)} →</a>`
      ).join("");
      secs += `<div class="sec"><div class="sec-t">站内深度材料</div><div class="d-doclinks">${links}</div></div>`;
    }
    $("d-sections").innerHTML = secs;
    const drill = $("btn-drill");
    if (m.graph) { drill.classList.remove("hidden"); drill.onclick = () => openSub(m); }
    else drill.classList.add("hidden");
  }

  function openSub(m) {
    subStack.push(m);
    $("sub-title").textContent = m.title;
    $("sub-kicker").textContent = subStack.map(x => x.title).join(" › ");
    $("btn-subback").classList.toggle("hidden", subStack.length <= 1);
    drawGraph($("substage"), $("sub-edges"), $("sub-nodes"), m.graph, false);
    const sz = fitSvg($("substage"), m.graph.nodes);
    const hasLink = m.graph.nodes.some(n => n.link);
    $("sub-tip").textContent = hasLink ? "支持拖拽平移与滚轮缩放；单击带下钻的节点可继续深入" : "支持拖拽平移与滚轮缩放；双击空白处复位，按 Esc 关闭";
    m.graph.nodes.forEach(n => {
      if (!n.link) return;
      const g = document.querySelector(`#sub-nodes g.node[data-id="${n.id}"]`);
      if (!g) return;
      g.addEventListener("click", () => {
        if (subPZ.isMoved()) return;
        const sub = getMod(n.link);
        if (sub && sub.graph) openSub(sub);
        else if (sub) { renderDetail(sub); closeSub(); }
      });
    });
    $("submodal").classList.remove("hidden");
    requestAnimationFrame(() => {
      subPZ.setContentSize(sz.w, sz.h);
      subPZ.fitToView(28);
    });
  }
  function closeSub() { subStack = []; $("submodal").classList.add("hidden"); }

  function edgeEl(s, d) { return document.querySelector(`#edges .edge[data-src="${s}"][data-dst="${d}"]`); }
  function setNodeOn(id, on) {
    const n = document.querySelector(`#nodes g.node[data-id="${id}"]`);
    if (n) n.classList.toggle("flow-on", on);
  }
  function setEdgeOn(s, d, on) {
    const e = edgeEl(s, d); if (!e) return;
    e.classList.toggle("active", on);
    e.setAttribute("marker-end", on ? "url(#arrow-active)" : "url(#arrow)");
  }
  function clearAll() {
    document.querySelectorAll("#edges .edge").forEach(e => { e.classList.remove("active"); e.setAttribute("marker-end", "url(#arrow)"); });
    document.querySelectorAll("#nodes g.node.flow-on").forEach(n => n.classList.remove("flow-on"));
    FLOW.particles.forEach(p => p.remove()); FLOW.particles.clear();
    $("particles").innerHTML = "";
  }
  function spawn(s, d) {
    const e = edgeEl(s, d); if (!e) return;
    const len = e.getTotalLength();
    const dot = el("circle", { r: 6, class: "particle" }, $("particles"));
    FLOW.particles.add(dot);
    const t0 = performance.now(), dur = 650 / FLOW.speed;
    function tick(t) {
      FLOW.rafs.delete(rafId);
      if (!FLOW.particles.has(dot)) return;
      const k = Math.min(1, (t - t0) / dur);
      const p = e.getPointAtLength(k * len);
      dot.setAttribute("cx", p.x); dot.setAttribute("cy", p.y);
      if (k < 1 && (FLOW.state === FlowState.PLAYING || FLOW.state === FlowState.STEPPING)) { rafId = requestAnimationFrame(tick); FLOW.rafs.add(rafId); }
      else { dot.remove(); FLOW.particles.delete(dot); }
    }
    let rafId = requestAnimationFrame(tick); FLOW.rafs.add(rafId);
  }
  function cap(i) {
    const s = flow[i]; if (!s) return;
    $("fcap-tag").textContent = s.tag || s.shape || ""; $("fcap-op").textContent = s.op;
    if ($("fcap-dims")) $("fcap-dims").textContent = s.dims || "";
    $("fcap-text").textContent = currentMode === "pro" ? s.pro : s.teach;
    $("flow-caption").classList.add("show");
    $("fc-bar").style.width = ((i + 1) / flow.length * 100) + "%";
    $("fc-stepname").textContent = `${i + 1}/${flow.length} · ${s.op}`;
  }
  function wakeLoop() { const w = FLOW.wake; FLOW.wake = null; if (w) w(); }
  function setFlowState(st) {
    FLOW.state = st;
    document.querySelector(".canvas-wrap").dataset.flowState = st;
    $("fc-play").innerHTML = st === FlowState.PLAYING ? ICO_PAUSE : ICO_PLAY;
    wakeLoop();
  }
  function stepEdges(i) {
    const s = flow[i]; if (!s) return [];
    if (Array.isArray(s.activeEdges) && s.activeEdges.length) return s.activeEdges;
    if (i === 0) return [];
    const prev = flow[i - 1].node;
    return edgeEl(prev, s.node) ? [[prev, s.node]] : [];
  }
  function interruptibleWait(ms) {
    return new Promise(resolve => {
      const finish = completed => {
        clearTimeout(timer); FLOW.timers.delete(timer);
        if (FLOW.wake === onWake) FLOW.wake = null;
        resolve(completed);
      };
      const timer = setTimeout(() => finish(true), ms / FLOW.speed);
      const onWake = () => finish(false);
      FLOW.timers.add(timer); FLOW.wake = onWake;
    });
  }

  async function animateStep(i, single, my) {
    const alive = () => my === FLOW.token && FLOW.state !== FlowState.IDLE;
    for (const [src, dst] of stepEdges(i)) {
      if (!alive()) return "abort";
      if (edgeEl(src, dst)) {
        setEdgeOn(src, dst, true);
        if (!single) spawn(src, dst);
        const full = await interruptibleWait(single ? 220 : 650);
        setEdgeOn(src, dst, false);
        if (!full) {
          FLOW.particles.forEach(p => p.remove()); FLOW.particles.clear();
          return alive() ? "paused" : "abort";
        }
      }
    }
    if (!alive()) return "abort";
    setNodeOn(flow[i].node, true); cap(i); FLOW.step = i;
    if (single) return "done";
    const full = await interruptibleWait(1600);
    if (!alive()) return "abort";
    if (!full) return "paused";
    setNodeOn(flow[i].node, false);
    return "done";
  }
  async function runFlow(initialState) {
    clearAsync(); clearAll();
    const my = ++FLOW.token;
    FLOW.cursor = 0; FLOW.step = -1;
    document.querySelector(".canvas-wrap").classList.add("playing");
    $("flow-controls").classList.remove("hidden");
    $("btn-play").innerHTML = ICO_STOP + "<span>停止播放</span>";
    hideHover();
    setFlowState(initialState || FlowState.PLAYING);
    while (my === FLOW.token && FLOW.state !== FlowState.IDLE) {
      if (FLOW.state === FlowState.PAUSED) {
        await new Promise(r => { FLOW.wake = r; });
        continue;
      }
      if (FLOW.cursor >= flow.length) break;
      const single = FLOW.state === FlowState.STEPPING;
      if (FLOW.step >= 0 && single) setNodeOn(flow[FLOW.step].node, false);
      const i = FLOW.cursor;
      const res = await animateStep(i, single, my);
      if (res === "abort" || my !== FLOW.token || FLOW.state === FlowState.IDLE) return;
      if (res === "done") {
        FLOW.cursor = i + 1;
        if (single) { setFlowState(FlowState.PAUSED); continue; }
      }
    }
    if (my === FLOW.token && FLOW.state !== FlowState.PAUSED) finishFlow();
  }
  function stepNext() {
    if (FLOW.state === FlowState.IDLE) { runFlow(FlowState.STEPPING); return; }
    if (FLOW.state === FlowState.PLAYING || FLOW.state === FlowState.STEPPING) { setFlowState(FlowState.PAUSED); return; }
    if (FLOW.state === FlowState.PAUSED) {
      if (FLOW.cursor >= flow.length) { finishFlow(); return; }
      setFlowState(FlowState.STEPPING);
    }
  }
  function togglePause() {
    if (FLOW.state === FlowState.PLAYING || FLOW.state === FlowState.STEPPING) setFlowState(FlowState.PAUSED);
    else if (FLOW.state === FlowState.PAUSED) {
      if (FLOW.cursor >= flow.length) { FLOW.cursor = 0; FLOW.step = -1; clearAll(); }
      setFlowState(FlowState.PLAYING);
    }
  }
  function finishFlow() {
    clearAsync();
    FLOW.step = -1; FLOW.cursor = 0;
    setFlowState(FlowState.IDLE);
    document.querySelector(".canvas-wrap").classList.remove("playing");
    $("flow-controls").classList.add("hidden");
    $("flow-caption").classList.remove("show");
    $("btn-play").innerHTML = ICO_PLAY + "<span>播放数据流</span>";
    clearAll();
  }
  function stopFlow() { FLOW.token++; finishFlow(); }

  function openPaper() {
    const p = A()[ARCH].paper;
    renderPaper(p);
    $("paper-drawer").classList.add("open");
  }
  function renderPaper(p) {
    const isObj = p && !Array.isArray(p) && typeof p === "object";
    const list = Array.isArray(p) ? p : (isObj && Array.isArray(p.sections) ? p.sections : []);
    if (isObj && p.title && $("paper-title")) $("paper-title").textContent = p.title;
    $("paper-body").innerHTML = list.map(s => {
      const title = s.t || s.title || "";
      const body = currentMode === "pro" ? (s.pro || s.teach || "") : (s.teach || s.pro || "");
      return `<div class="paper-sec"><h4>${esc(title)}</h4><p>${esc(body)}</p></div>`;
    }).join("");
  }

  function setMode(m) {
    currentMode = m;
    document.querySelectorAll(".mode-opt").forEach(b => b.classList.toggle("active", b.dataset.mode === m));
    movePill();
    renderSummary();
    if (currentModule) renderDetail(currentModule);
    if ($("paper-drawer").classList.contains("open")) openPaper();
  }
  function movePill() {
    const act = document.querySelector(".mode-opt.active"); if (!act) return;
    const pill = $("mode-pill");
    pill.style.left = act.offsetLeft + "px"; pill.style.width = act.offsetWidth + "px";
  }

  document.querySelectorAll(".mode-opt").forEach(b => b.addEventListener("click", () => setMode(b.dataset.mode)));
  $("btn-play").addEventListener("click", () => FLOW.running ? stopFlow() : runFlow());
  $("fc-play").addEventListener("click", togglePause);
  $("fc-stop").addEventListener("click", stopFlow);
  $("fc-next").addEventListener("click", stepNext);
  document.querySelectorAll(".spd").forEach(b => b.addEventListener("click", () => {
    document.querySelectorAll(".spd").forEach(x => x.classList.remove("active"));
    b.classList.add("active"); FLOW.speed = +b.dataset.s;
  }));
  $("btn-paper").addEventListener("click", openPaper);
  $("paper-close").addEventListener("click", () => $("paper-drawer").classList.remove("open"));
  $("btn-subclose").addEventListener("click", closeSub);
  $("btn-subback").addEventListener("click", () => { subStack.pop(); if (subStack.length) { const m = subStack.pop(); openSub(m); } else closeSub(); });
  $("zoom-in").addEventListener("click", () => mainPZ.zoomAt(1.2));
  $("zoom-out").addEventListener("click", () => mainPZ.zoomAt(1 / 1.2));
  $("zoom-fit").addEventListener("click", () => mainPZ.fitToView());
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") {
      if (!$("submodal").classList.contains("hidden")) closeSub();
      else if ($("paper-drawer").classList.contains("open")) $("paper-drawer").classList.remove("open");
      else if (FLOW.running) stopFlow();
      setSideOpen(false);
    }
  });
  $("btn-theme").addEventListener("click", () => {
    applyTheme(document.documentElement.dataset.theme === "night" ? "light" : "night", true);
  });
  $("btn-side").addEventListener("click", () => {
    setSideOpen(!document.querySelector(".side").classList.contains("open"));
  });
  function hashArchId() {
    const h = location.hash.replace(/^#/, "");
    return h.startsWith("/a/") ? h.slice(3) : h;
  }
  function syncBackLink() {
    const back = $("wb-back");
    if (!back) return;
    const params = new URLSearchParams(location.search);
    const kept = new URLSearchParams();
    ["from", "source", "theme"].forEach(k => {
      const v = params.get(k);
      if (v) kept.set(k, v);
    });
    const qs = kept.toString();
    back.href = (back.dataset.base || "index.html") + (qs ? "?" + qs : "") + "#architectures";
  }
  window.addEventListener("hashchange", () => {
    const h = hashArchId();
    if (A()[h] && h !== ARCH) switchArch(h, false);
  });
  let resizeT = null;
  window.addEventListener("resize", () => {
    movePill();
    clearTimeout(resizeT);
    resizeT = setTimeout(() => mainPZ.fitToView(), 120);
  });

  syncBackLink();
  const initial = hashArchId();
  switchArch(A()[initial] ? initial : "llm_agent", false);
  setTimeout(movePill, 40);
})();

'''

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
    static_js = core_js + "\n" + STATIC_JS_TEMPLATE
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
