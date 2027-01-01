/* 多架构通用工作站前端：渲染 / 悬浮 / 详情 / 下钻 / 数据流 / 论文抽屉 / 双模式 */
(function () {
  const $ = id => document.getElementById(id);
  const ARCH = document.body.dataset.arch;
  const SVGNS = "http://www.w3.org/2000/svg";
  const el = (tag, attrs, parent) => {
    const e = document.createElementNS(SVGNS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  };

  const THEME_KEY = "llm-agent-big-study-theme";
  let graph = null, flow = [], currentMode = "pro", currentModule = null;
  const FlowState = { IDLE: "idle", PLAYING: "playing", PAUSED: "paused", STEPPING: "stepping" };
  let FLOW = { state: FlowState.IDLE, step: -1, speed: 1, token: 0, rafs: new Set(), timers: new Set(), waiters: new Set(), particles: new Set() };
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

  const ICO_PLAY = '<svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="6 4 20 12 6 20 6 4"/></svg>';
  const ICO_STOP = '<svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="5" width="14" height="14" rx="2"/></svg>';
  const ICO_PAUSE = '<svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/></svg>';

  const MODE_DESC = {
    pro: "专业版：严格术语、公式与论文数字，面向自学与教研。",
    teach: "教学版：用类比和直觉讲清原理，降低门槛，面向科普与入门。",
  };

  /* ---------- 拉数据 ---------- */
  async function boot() {
    initTheme();
    const [gRes, fRes] = await Promise.all([fetch(`/api/${ARCH}/graph`), fetch(`/api/${ARCH}/flow`)]);
    graph = await gRes.json();
    flow = await fRes.json();
    drawGraph($("stage"), $("edges"), $("nodes"), graph, true);
    fit($("stage"), graph.nodes);
    buildLegend();
    if ($("mode-desc")) $("mode-desc").textContent = MODE_DESC.pro;
    renderSummary();
    movePill();
  }
  function renderSummary() {
    $("arch-summary").textContent = document.querySelector(`meta[name=sum-${currentMode}]`)?.content || "";
  }

  function applyTheme(theme, save) {
    const next = theme === "night" ? "night" : "light";
    document.documentElement.dataset.theme = next;
    const btn = $("btn-theme");
    if (btn) {
      btn.setAttribute("aria-pressed", String(next === "night"));
      btn.title = next === "night" ? "切换到浅色主题" : "切换到深色主题";
    }
    if (save) { try { localStorage.setItem(THEME_KEY, next); } catch (e) {} }
  }
  function initTheme() {
    let saved = null;
    try { saved = localStorage.getItem(THEME_KEY); } catch (e) {}
    applyTheme(saved || document.documentElement.dataset.theme || "light", false);
  }

  function fit(svg, nodes) {
    const list = svg._wbNodes || nodes;
    const W = Math.max(...list.map(n => n.x + n.w)) + 48;
    const H = Math.max(...list.map(n => n.y + n.h)) + 48;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);
    svg.setAttribute("width", W);
    svg.setAttribute("height", H);
  }

  /* ---------- 绘图 ---------- */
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
      marker: svg === $("stage") ? "arrow" : "subarrow",
      onHover: (n, node) => showHover(n, node),
      onMoveHover: (node) => moveHover(node),
      onLeaveHover: () => hideHover(),
      onOpen: (id) => openDetail(id)
    });
  }

  function buildLegend() {
    const kinds = [["stage", "处理/编码"], ["dec", "解码/输出"], ["io", "输入/输出"], ["mid", "中间表示"], ["enc", "编码"], ["block", "子结构"]];
    const seen = {};
    const lg = $("legend"); lg.innerHTML = "";
    graph.nodes.forEach(n => { if (!seen[n.kind]) seen[n.kind] = n.color; });
    Object.keys(seen).forEach(k => {
      const name = (kinds.find(x => x[0] === k) || [k, k])[1];
      const d = document.createElement("div"); d.className = "lg"; d.dataset.kind = k;
      const dot = document.createElement("span"); dot.className = "dot";
      d.appendChild(dot); d.appendChild(document.createTextNode(name));
      lg.appendChild(d);
    });
  }

  /* ---------- 悬浮 ---------- */
  let hoverNode = null, hoverToken = 0;
  const hoverCache = new Map();
  function escHtml(s) { return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;"); }
  function hoverHtml(n, one) {
    return `<div class="ht-t">${escHtml(n.label)}</div>` +
      (one ? `<div>${escHtml(one)}</div>` : (n.en ? `<div>${escHtml(n.en)}</div>` : "")) +
      (n.shape ? `<div class="ht-s">${escHtml(n.shape)}</div>` : "");
  }
  async function showHover(n, nodeEl) {
    hoverNode = n;
    const tok = ++hoverToken;
    const tip = $("hover-tip");
    tip.innerHTML = hoverHtml(n, hoverCache.get(n.id) || "");
    tip.classList.remove("hidden");
    moveHover(nodeEl);
    if (hoverCache.has(n.id)) return;
    try {
      const m = await (await fetch(`/api/${ARCH}/module/${n.id}`)).json();
      const one = (m[currentMode] || m.pro || {}).one || "";
      hoverCache.set(n.id, one);
      if (tok === hoverToken && hoverNode === n && !tip.classList.contains("hidden")) {
        tip.innerHTML = hoverHtml(n, one);
        moveHover(nodeEl);
      }
    } catch (e) {}
  }
  function moveHover(nodeEl) {
    const tip = $("hover-tip"), wrapEl = document.querySelector(".canvas-wrap");
    positionTooltip(tip, nodeEl, wrapEl);
  }
  function hideHover() { hoverToken++; $("hover-tip").classList.add("hidden"); hoverNode = null; }

  /* ---------- 详情 ---------- */
  async function openDetail(id) {
    const m = await (await fetch(`/api/${ARCH}/module/${id}`)).json();
    if (m.error) return;
    currentModule = m; currentModule._id = id;
    renderDetail(m);
    if (window.innerWidth <= 1024) setSideOpen(true);
  }
  function setSideOpen(open) {
    const side = document.querySelector(".side");
    if (side) side.classList.toggle("open", open);
    if ($("btn-side")) $("btn-side").setAttribute("aria-expanded", String(open));
  }
  function renderDetail(m) {
    const c = m[currentMode];
    $("placeholder").classList.add("hidden");
    $("detail").classList.remove("hidden");
    if ($("d-kicker")) $("d-kicker").textContent = currentMode === "pro" ? "TECHNICAL DETAIL" : "INTUITION FIRST";
    $("d-title").textContent = m.title;
    $("d-en").textContent = m.en || "";
    $("d-shape").textContent = m.shape || "";
    $("d-one").textContent = c.one;
    $("d-facts").innerHTML = (c.facts || []).map(f => `<span class="fact">${f}</span>`).join("");
    let secs = `<div class="sec"><div class="sec-t">机理</div><div class="sec-b">${c.mech}</div></div>`;
    if (c.quote) secs += `<div class="sec"><div class="sec-t">要点</div><div class="sec-b quote">${c.quote}</div></div>`;
    $("d-sections").innerHTML = secs;
    const drill = $("btn-drill");
    if (m.graph) { drill.classList.remove("hidden"); drill.onclick = () => openSub(m); }
    else drill.classList.add("hidden");
  }

  /* ---------- 下钻 ---------- */
  let subStack = [];
  function openSub(m) {
    subStack.push(m);
    $("submodal").classList.remove("hidden");
    $("sub-title").textContent = m.title;
    $("sub-kicker").textContent = "内部结构";
    const c = m[currentMode];
    $("sub-tip").textContent = c ? c.mech : "";
    const g = m.graph;
    const se = $("sub-edges"), sn = $("sub-nodes");
    se.innerHTML = ""; sn.innerHTML = "";
    drawGraph($("substage"), se, sn, g, false);
    // 子图内可继续下钻的节点
    g.nodes.forEach(n => {
      if (!n.link) return;
      const nodeEl = sn.querySelector(`g.node[data-id="${n.id}"]`);
      if (!nodeEl) return;
      nodeEl.addEventListener("click", async ev => {
        ev.stopPropagation();
        const mm = await (await fetch(`/api/${ARCH}/module/${n.link}`)).json();
        if (mm.graph) openSub(mm); else renderDetailIntoSub(mm);
      });
    });
    fit($("substage"), g.nodes);
    updateSubBack();
  }
  function renderDetailIntoSub(m) {
    $("sub-tip").innerHTML = `<b>${m.title}</b>：${m[currentMode].mech}`;
  }
  function updateSubBack() { $("btn-subback").classList.toggle("hidden", subStack.length <= 1); }
  function closeSub() { $("submodal").classList.add("hidden"); subStack = []; }

  /* ---------- 数据流 ---------- */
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
    document.querySelectorAll("#edges .edge.active").forEach(e => setEdgeOn(e.dataset.src, e.dataset.dst, false));
    document.querySelectorAll("#nodes g.node.flow-on").forEach(n => n.classList.remove("flow-on"));
    FLOW.particles.forEach(p => p.remove()); FLOW.particles.clear();
    $("particles").innerHTML = "";
  }
  function spawn(s, d) {
    const e = edgeEl(s, d); if (!e) return;
    const len = e.getTotalLength();
    const c = el("circle", { r: 4.5, class: "particle", opacity: .9 }, $("particles"));
    FLOW.particles.add(c);
    let st = null; const dur = 650;
    function step(ts) {
      FLOW.rafs.delete(myRaf);
      if (!FLOW.particles.has(c)) return;
      if (!st) st = ts;
      const p = Math.min((ts - st) / (dur / FLOW.speed), 1);
      const pt = e.getPointAtLength(p * len);
      c.setAttribute("cx", pt.x); c.setAttribute("cy", pt.y);
      if (p < 1 && FLOW.state === FlowState.PLAYING) myRaf = requestAnimationFrame(step), FLOW.rafs.add(myRaf);
      else { c.remove(); FLOW.particles.delete(c); }
    }
    let myRaf = requestAnimationFrame(step); FLOW.rafs.add(myRaf);
  }
  function cap(i) {
    const s = flow[i];
    $("fcap-tag").textContent = s.tag || (graph.nodes.find(n => n.id === s.node) || {}).shape || "";
    $("fcap-op").textContent = s.op;
    if ($("fcap-dims")) $("fcap-dims").textContent = s.dims || "";
    $("fcap-text").innerHTML = currentMode === "pro" ? s.pro : s.teach;
    $("flow-caption").classList.add("show");
    $("fc-bar").style.width = (100 * (i + 1) / flow.length) + "%";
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

  function openFlowUI() {
    clearAsync(); clearAll();
    document.querySelector(".canvas-wrap").classList.add("playing");
    $("flow-controls").classList.remove("hidden");
    setBtnPlayStop(true); hideHover();
  }

  async function runFlow(initialState) {
    clearAsync(); clearAll();
    const my = ++FLOW.token;
    FLOW.cursor = 0; FLOW.step = -1;
    openFlowUI();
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
    if (FLOW.state === FlowState.PLAYING || FLOW.state === FlowState.STEPPING) {
      setFlowState(FlowState.PAUSED);
      return;
    }
    if (FLOW.state === FlowState.PAUSED) {
      if (FLOW.cursor >= flow.length) { finishFlow(); return; }
      setFlowState(FlowState.STEPPING);
    }
  }
  function togglePause() {
    if (FLOW.state === FlowState.PLAYING || FLOW.state === FlowState.STEPPING) {
      setFlowState(FlowState.PAUSED);
    } else if (FLOW.state === FlowState.PAUSED) {
      if (FLOW.cursor >= flow.length) { FLOW.cursor = 0; FLOW.step = -1; clearAll(); }
      setFlowState(FlowState.PLAYING);
    }
  }
  function setBtnPlayStop(playing) {
    const btn = $("btn-play"); if (!btn) return;
    btn.innerHTML = playing ? ICO_STOP + "<span>停止播放</span>" : ICO_PLAY + "<span>播放数据流</span>";
  }
  function finishFlow() {
    clearAsync();
    FLOW.step = -1; FLOW.cursor = 0;
    setFlowState(FlowState.IDLE);
    document.querySelector(".canvas-wrap").classList.remove("playing");
    $("flow-controls").classList.add("hidden");
    $("flow-caption").classList.remove("show");
    setBtnPlayStop(false);
    clearAll();
  }
  function stopFlow() { FLOW.token++; finishFlow(); }

  /* ---------- 论文抽屉 ---------- */
  let paperData = null;
  async function openPaper() {
    if (!paperData) paperData = await (await fetch(`/api/${ARCH}/paper`)).json();
    renderPaper(paperData);
    $("paper-drawer").classList.add("open");
  }
  function renderPaper(p) {
    const isObj = p && !Array.isArray(p) && typeof p === "object";
    const list = Array.isArray(p) ? p : (isObj && Array.isArray(p.sections) ? p.sections : []);
    if (isObj && p.title && $("paper-title")) $("paper-title").textContent = p.title;
    $("paper-body").innerHTML = list.map(s => {
      const title = s.t || s.title || "";
      const body = currentMode === "pro" ? (s.pro || s.teach || "") : (s.teach || s.pro || "");
      return `<div class="paper-sec"><h4>${title}</h4><p>${body}</p></div>`;
    }).join("");
  }

  /* ---------- 双模式 ---------- */
  function setMode(m) {
    currentMode = m;
    document.querySelectorAll(".mode-opt").forEach(b => b.classList.toggle("active", b.dataset.mode === m));
    movePill();
    if ($("mode-desc")) $("mode-desc").textContent = MODE_DESC[m];
    renderSummary();
    if (currentModule) renderDetail(currentModule);
    if ($("paper-drawer").classList.contains("open")) openPaper();
  }
  function movePill() {
    const act = document.querySelector(".mode-opt.active"); if (!act) return;
    const pill = $("mode-pill");
    pill.style.left = act.offsetLeft + "px"; pill.style.width = act.offsetWidth + "px";
  }

  /* ---------- 事件 ---------- */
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
  $("btn-subback").addEventListener("click", () => { subStack.pop(); if (subStack.length) { const m = subStack[subStack.length - 1]; subStack.pop(); openSub(m); } else closeSub(); });
  if ($("btn-theme")) $("btn-theme").addEventListener("click", () => {
    applyTheme(document.documentElement.dataset.theme === "night" ? "light" : "night", true);
  });
  if ($("btn-side")) $("btn-side").addEventListener("click", () => {
    setSideOpen(!document.querySelector(".side").classList.contains("open"));
  });
  window.addEventListener("storage", e => { if (e.key === THEME_KEY && e.newValue) applyTheme(e.newValue, false); });
  document.addEventListener("keydown", e => { if (e.key === "Escape") { closeSub(); $("paper-drawer").classList.remove("open"); setSideOpen(false); if (FLOW.running) stopFlow(); } });
  window.addEventListener("resize", movePill);

  boot();
})();
