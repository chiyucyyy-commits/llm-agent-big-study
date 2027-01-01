(() => {
  const S = window.WBShared;
  let __ARCH = null;
  const A = () => __ARCH || (__ARCH = JSON.parse(document.getElementById("archData").textContent));
  let __CONCEPT = null;
  const C = () => __CONCEPT || (__CONCEPT = JSON.parse(document.getElementById("conceptData").textContent));
  const $ = id => document.getElementById(id);
  const el = S.svgEl;
  const esc = S.esc;
  const THEME_KEY = S.THEME_KEY;
  const applyTheme = S.applyTheme;
  applyTheme(document.documentElement.dataset.theme || "light", false);
  window.addEventListener("storage", e => { if (e.key === THEME_KEY && e.newValue) applyTheme(e.newValue, false); });

  let ARCH = "llm_agent";
  let graph = null, flow = [], currentMode = "pro", currentModule = null;
  let subStack = [];
  const FlowState = S.FlowState;
  let FLOW = S.createFlowState({ cursor: 0 });
  const wait = ms => S.waitMs(FLOW, ms);
  const clearAsync = () => S.clearFlowAsync(FLOW);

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

  const ICO_PLAY = S.ICO_PLAY, ICO_PAUSE = S.ICO_PAUSE, ICO_STOP = S.ICO_STOP;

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

  const fitSvg = S.fitSvg;
  const positionTooltip = S.positionTooltip;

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

