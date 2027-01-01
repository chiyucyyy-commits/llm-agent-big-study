const STATIONS = __STATIONS__;
const NODES = __NODES__;
const RELATIONS = __RELATIONS__;
const PROMPTS = __PROMPTS__;
const PROMPT_TAXONOMY = __PROMPT_TAXONOMY__;
const LEARNING_MAP = __LEARNING_MAP__;
const FLASHCARDS = __FLASHCARDS__;

const THEME_KEY = "llm-agent-big-study-theme";
const FS_KEY = "llm-agent-big-study-rd-fs";
const FS_LEVELS = { sm: "14.5px", md: "16px", lg: "18px" };
const REPO_URL = "https://github.com/chiyucyyy-commits/llm-agent-big-study";
function ghRepoHref(relPath) {
  const clean = String(relPath || "").replace(/^\/+/, "");
  const hashIdx = clean.indexOf("#");
  const suffix = hashIdx >= 0 ? clean.slice(hashIdx) : "";
  const p = hashIdx >= 0 ? clean.slice(0, hashIdx) : clean;
  const enc = p.split("/").map(seg => encodeURIComponent(seg)).join("/");
  const isDir = p.endsWith("/") || !/\.[A-Za-z0-9]{1,6}$/.test(p);
  return REPO_URL + (isDir ? "/tree/main/" : "/blob/main/") + enc + suffix;
}
const RM_QUERY = window.matchMedia ? window.matchMedia("(prefers-reduced-motion: reduce)") : null;
const FINE_QUERY = window.matchMedia ? window.matchMedia("(hover: hover) and (pointer: fine)") : null;
let vibeOpenPalette = null;
let vibeTogglePalette = null;
let vibeCloseLightbox = null;
let vibeDetailSig = null;

function reducedMotion() { return !!(RM_QUERY && RM_QUERY.matches); }
function finePointer() { return !!(FINE_QUERY && FINE_QUERY.matches) && !reducedMotion(); }

function escHtml(s) {
  return String(s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
}
function escAttr(s) {
  return escHtml(s).replace(/"/g, "&quot;");
}

/* ---------- 皮肤：Light / Night ---------- */
function setSkin(name, save) {
  const skin = name === "night" ? "night" : "light";
  const prevSkin = document.documentElement.dataset.theme;
  document.documentElement.dataset.theme = skin;
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute("content", skin === "night" ? "#0d1117" : "#ffffff");
  document.querySelectorAll(".skin button").forEach(b => {
    b.setAttribute("aria-pressed", b.dataset.skin === skin ? "true" : "false");
  });
  if (save) { try { localStorage.setItem(THEME_KEY, skin); } catch (e) {} }
  if (skin !== prevSkin && document.getElementById("graph").childNodes.length) refreshGraphTheme();
}
document.querySelectorAll(".skin button").forEach(b => {
  b.addEventListener("click", () => setSkin(b.dataset.skin, true));
});

/* ---------- 01 学习路线 ---------- */
function stationCard(s) {
  const cols = [["读讲义", "讲义.md"], ["看复现", "repro/"], ["锚点", "anchor.md"], ["失败样本", "failure.md"], ["诊断题", "quiz.md"]];
  const links = cols.map(([label, file]) => file.endsWith(".md")
    ? `<a href="stations/${s.id}/${file}" data-doc="stations/${s.id}/${file}">${label}</a>`
    : `<a href="${ghRepoHref(`stations/${s.id}/${file}`)}" target="_blank" rel="noopener noreferrer" title="在 GitHub 打开复现目录">${label} ↗</a>`
  ).join("");
  return `<article class="station" id="s-${s.num}" data-id="${s.id}">
    <div class="station-top">
      <span class="station-num" aria-hidden="true">第 ${s.num} 站</span>
      <span class="station-depth ${s.depth === "核心" ? "is-core" : "is-cog"}">${s.depth}</span>
    </div>
    <h3><a href="stations/${s.id}/讲义.md" data-doc="stations/${s.id}/讲义.md">${s.title}</a></h3>
    <p class="goal">${s.goal}</p>
    <p class="anchors">${s.anchors}</p>
    <nav class="files" aria-label="第 ${s.num} 站材料">${links}</nav>
  </article>`;
}

function renderStations() {
  document.getElementById("stationGrid").innerHTML = STATIONS.map(stationCard).join("");
}

/* ---------- 04 概念依赖（SVG 连线分层工作台 + 链路回放 + 列表视图） ---------- */
const SVGNS = "http://www.w3.org/2000/svg";
const graph = document.getElementById("graph");
const dagWrap = document.getElementById("dagWrap");
const dagView = document.getElementById("dagView");
const dagStage = document.getElementById("dagStage");
const dagCanvas = document.getElementById("dagCanvas");
const dagLanes = document.getElementById("dagLanes");
const cgHoverTip = document.getElementById("cgHoverTip");
const cgFlowBar = document.getElementById("cgFlowBar");
const cgFlowStep = document.getElementById("cgFlowStep");
const cgFlowText = document.getElementById("cgFlowText");
const cgPlayBtn = document.getElementById("cgPlayBtn");
const cgZoomGroup = document.getElementById("cgZoomGroup");
const conceptMatrix = document.getElementById("conceptMatrix");
const detail = document.getElementById("nodeDetail");
const activeGraph = document.getElementById("activeGraph");
const conceptListDialog = document.getElementById("conceptListView");
const listDetail = document.getElementById("listDetail");
const TYPE_LABEL = { depends_on: "依赖", verifies: "验证", produces: "产出", governs: "治理", repairs: "修复", maps_to: "映射" };
const TYPE_ORDER = ["depends_on", "verifies", "produces", "governs", "repairs", "maps_to"];
const EdgeState = { HIDDEN: "hidden", HOVER: "hover", SELECTED: "selected", PATH: "path" };
const DOMAIN_ORDER = ["基线", "Prompt", "Context", "Harness", "Loop", "Graph", "评测", "元能力", "集成"];
const NODE_BY_ID = Object.fromEntries(NODES.map(n => [n.id, n]));
const DAG_POS = {};
let TC = {};
let activeType = null;
let activeNode = null;
let pinned = null;
let cgView = "dag";
let cgQuery = "";
let dagZoom = 1;
let dagTx = 0;
let dagTy = 0;
let dagMoved = false;
let dagBaseW = 1080;
let dagBaseH = 820;
let flowChain = [];
let flowIdx = -1;
let flowTimer = null;

function readThemeColors() {
  const cs = getComputedStyle(document.documentElement);
  const v = n => cs.getPropertyValue(n).trim();
  TC = {
    surface: v("--surface"), ink: v("--ink"), accent: v("--accent"), soft: v("--g-soft"),
    muted: v("--g-muted"), line: v("--g-line"),
    types: {
      depends_on: v("--c-depends_on"), verifies: v("--c-verifies"), produces: v("--c-produces"),
      governs: v("--c-governs"), repairs: v("--c-repairs"), maps_to: v("--c-maps_to")
    }
  };
}
function refreshGraphTheme() {
  readThemeColors();
  buildGraph();
  showNode(pinned);
}

function el(name, attrs) {
  const node = document.createElementNS(SVGNS, name);
  for (const k in attrs) node.setAttribute(k, attrs[k]);
  return node;
}

function applyDagTransform() {
  if (!dagCanvas) return;
  dagCanvas.style.transform = `translate(${dagTx.toFixed(1)}px, ${dagTy.toFixed(1)}px) scale(${dagZoom.toFixed(4)})`;
}

function zoomDagAt(factor, clientX, clientY) {
  if (!dagView) return;
  const rect = dagView.getBoundingClientRect();
  const px = clientX !== undefined ? clientX - rect.left : rect.width / 2;
  const py = clientY !== undefined ? clientY - rect.top : rect.height / 2;
  const next = Math.max(0.4, Math.min(2.2, dagZoom * factor));
  const ratio = next / dagZoom;
  dagTx = px - (px - dagTx) * ratio;
  dagTy = py - (py - dagTy) * ratio;
  dagZoom = next;
  applyDagTransform();
}

function fitDagZoom() {
  if (!dagView) return;
  const layout = dagView.closest(".graph-layout");
  const isFull = layout && layout.classList.contains("is-fullscreen");
  if (!isFull && cgView === "dag") {
    const availW = dagView.clientWidth || 720;
    const maxH = Math.max(460, (window.innerHeight || 900) - 170);
    const minH = availW < 900 ? 440 : 600;
    const fittedH = Math.round((dagBaseH * (availW - 32)) / dagBaseW + 36);
    const h = Math.max(minH, Math.min(maxH, fittedH));
    dagView.style.minHeight = minH + "px";
    dagView.style.height = h + "px";
  } else {
    dagView.style.minHeight = "";
    dagView.style.height = "";
  }
  const vw = dagView.clientWidth || 720;
  const vh = dagView.clientHeight || 520;
  const pad = 16;
  const sx = (vw - pad * 2) / dagBaseW;
  const sy = (vh - pad * 2) / dagBaseH;
  dagZoom = Math.max(0.42, Math.min(1.25, Math.min(sx, sy)));
  dagTx = (vw - dagBaseW * dagZoom) / 2;
  dagTy = (vh - dagBaseH * dagZoom) / 2;
  applyDagTransform();
}

function showHoverTip(id, clientX, clientY) {
  if (!cgHoverTip || !dagWrap || !id) return;
  const n = NODE_BY_ID[id];
  if (!n) return;
  let inC = 0, outC = 0;
  RELATIONS.forEach(r => { if (r.to === id) inC++; if (r.from === id) outC++; });
  cgHoverTip.innerHTML = `<div class="dag-hover-head"><b>${escHtml(n.title)}</b><span>${escHtml(n.id)}</span></div>
    <div>${escHtml(n.purpose)}</div>
    <div class="dag-hover-meta">${escHtml(n.domain)} · ${escHtml(n.status)} · 入边 ${inC} / 出边 ${outC}</div>`;
  cgHoverTip.hidden = false;
  const box = dagWrap.getBoundingClientRect();
  let left = clientX - box.left + 14;
  let top = clientY - box.top + 14;
  const tw = cgHoverTip.offsetWidth || 260;
  const th = cgHoverTip.offsetHeight || 100;
  if (left + tw > box.width - 10) left = Math.max(10, clientX - box.left - tw - 14);
  if (top + th > box.height - 10) top = Math.max(10, clientY - box.top - th - 14);
  cgHoverTip.style.left = `${left}px`;
  cgHoverTip.style.top = `${top}px`;
}
function hideHoverTip() { if (cgHoverTip) cgHoverTip.hidden = true; }

function buildConceptMatrix() {
  if (!conceptMatrix) return;
  const groups = new Map();
  DOMAIN_ORDER.forEach(d => groups.set(d, []));
  NODES.forEach(n => {
    if (!groups.has(n.domain)) groups.set(n.domain, []);
    groups.get(n.domain).push(n);
  });
  let html = "";
  groups.forEach((items, domain) => {
    if (!items.length) return;
    const cards = items.map(n => {
      const hay = `${n.id} ${n.title} ${n.domain} ${n.purpose}`.toLowerCase();
      return `<button type="button" class="cnode list-item" data-id="${escAttr(n.id)}" data-hay="${escAttr(hay)}">
        <span class="cnode-top"><span class="cnode-id">${escHtml(n.id)}</span><span class="cnode-rel"></span></span>
        <span class="cnode-title">${escHtml(n.title)}</span>
        <span class="cnode-purpose">${escHtml(n.purpose)}</span>
      </button>`;
    }).join("");
    html += `<section class="cdomain list-group" data-domain="${escAttr(domain)}">
      <div class="cdomain-head"><span class="cdomain-name">${escHtml(domain)}</span><span class="cdomain-count">${items.length}</span></div>
      <div class="cdomain-grid list-items">${cards}</div>
    </section>`;
  });
  html += `<p class="cmatrix-empty" id="cgEmpty" hidden>没有匹配当前关键词或关系类型的概念。</p>`;
  conceptMatrix.innerHTML = html;

  conceptMatrix.querySelectorAll(".cnode").forEach(btn => {
    const id = btn.dataset.id;
    btn.addEventListener("mouseenter", () => { if (!pinned) showNode(id); });
    btn.addEventListener("mouseleave", () => { if (!pinned) showNode(null); });
    btn.addEventListener("focus", () => { if (!pinned) showNode(id); });
    btn.addEventListener("click", () => { stopFlow(); pinned = pinned === id ? null : id; detailManual = null; showNode(pinned); });
  });
}

function evalQuad(x1, y1, qx, qy, x2, y2, t) {
  const u = 1 - t;
  return {
    x: u * u * x1 + 2 * u * t * qx + t * t * x2,
    y: u * u * y1 + 2 * u * t * qy + t * t * y2,
  };
}

function evalCubic(x1, y1, cx1, cy1, cx2, cy2, x2, y2, t) {
  const u = 1 - t;
  return {
    x: u * u * u * x1 + 3 * u * u * t * cx1 + 3 * u * t * t * cx2 + t * t * t * x2,
    y: u * u * u * y1 + 3 * u * u * t * cy1 + 3 * u * t * t * cy2 + t * t * t * y2,
  };
}

function chooseDagSides(a, b) {
  const dx = b.cx - a.cx;
  const dy = b.cy - a.cy;
  if (Math.abs(dy) < 12) {
    // Non-adjacent same-row cards: arch cleanly above/below row instead of slicing through middle card
    if (Math.abs(dx) > a.w + 30) return { sSide: "t", dSide: "t", mode: "row-hop" };
    return dx >= 0 ? { sSide: "r", dSide: "l", mode: "horiz" } : { sSide: "l", dSide: "r", mode: "horiz" };
  }
  return dy > 0 ? { sSide: "b", dSide: "t", mode: "vert" } : { sSide: "t", dSide: "b", mode: "vert" };
}

function dagAnchor(box, side, frac) {
  if (side === "l") return { x: box.x, y: box.y + box.h * frac };
  if (side === "r") return { x: box.x + box.w, y: box.y + box.h * frac };
  if (side === "t") return { x: box.x + box.w * frac, y: box.y };
  return { x: box.x + box.w * frac, y: box.y + box.h };
}

function computeEdgeGeom(r, idx, opts) {
  const a = DAG_POS[r.from], b = DAG_POS[r.to];
  if (!a || !b) return null;
  const sides = (opts && opts.sides) || chooseDagSides(a, b);
  const fSrc = opts && opts.fSrc != null ? opts.fSrc : 0.5;
  const fDst = opts && opts.fDst != null ? opts.fDst : 0.5;
  const lane = opts && opts.lane != null ? opts.lane : 0;
  const p1 = dagAnchor(a, sides.sSide, fSrc);
  const p2raw = dagAnchor(b, sides.dSide, fDst);
  // Keep arrow tip 1.5px outside card border so active 2px focus ring never clips the arrowhead
  const outN = { l: [-1, 0], r: [1, 0], t: [0, -1], b: [0, 1] }[sides.dSide];
  const x1 = p1.x, y1 = p1.y;
  const x2 = p2raw.x + outN[0] * 1.5, y2 = p2raw.y + outN[1] * 1.5;
  let d, evalPt;

  if (sides.mode === "horiz") {
    const midX = (x1 + x2) / 2;
    const arch = Math.abs(y2 - y1) < 2 && lane === 0 ? 0 : (lane % 2 === 0 ? -1 : 1) * (10 + Math.abs(lane) * 6);
    const qy = (y1 + y2) / 2 + arch;
    if (arch === 0) {
      d = `M ${x1} ${y1} L ${x2} ${y2}`;
      evalPt = t => ({ x: x1 + (x2 - x1) * t, y: y1 + (y2 - y1) * t });
    } else {
      d = `M ${x1} ${y1} Q ${midX} ${qy} ${x2} ${y2}`;
      evalPt = t => evalQuad(x1, y1, midX, qy, x2, y2, t);
    }
  } else if (sides.mode === "row-hop") {
    // Clean rounded bridge arch: exits vertically straight up, glides over middle card, lands vertically straight down
    const lift = 22 + lane * 12;
    const topY = Math.min(y1, y2) - lift;
    const dirX = x2 >= x1 ? 1 : -1;
    const rCorner = Math.min(12, Math.abs(x2 - x1) * 0.25, lift * 0.55);
    const hStart = x1 + dirX * rCorner;
    const hEnd = x2 - dirX * rCorner;
    d = `M ${x1} ${y1} L ${x1} ${topY + rCorner} Q ${x1} ${topY} ${hStart} ${topY} L ${hEnd} ${topY} Q ${x2} ${topY} ${x2} ${topY + rCorner} L ${x2} ${y2}`;
    evalPt = t => ({ x: hStart + (hEnd - hStart) * t, y: topY });
  } else {
    const down = sides.sSide === "b";
    const spanY = Math.abs(y2 - y1);
    const sameColLong = Math.abs(b.cx - a.cx) < 24 && spanY > 75;
    if (sameColLong) {
      // Gently bow long same-column edges outward with vertical landing tangents
      const bowSign = lane % 2 === 0 ? -1 : 1;
      const bow = bowSign * (26 + Math.floor(lane / 2) * 18 + Math.min(28, spanY * 0.06));
      const stub = 10;
      const y2s = down ? y2 - stub : y2 + stub;
      const cy1 = down ? y1 + spanY * 0.34 : y1 - spanY * 0.34;
      const cy2 = down ? y2s - spanY * 0.32 : y2s + spanY * 0.32;
      const cx1 = x1 + bow, cx2 = x2 + bow;
      d = `M ${x1} ${y1} C ${cx1} ${cy1}, ${cx2} ${cy2}, ${x2} ${y2s} L ${x2} ${y2}`;
      evalPt = t => evalCubic(x1, y1, cx1, cy1, cx2, cy2, x2, y2s, t);
    } else if (spanY < 26) {
      // Adjacent vertical rows (e.g. GAP_Y = 10px): never overshoot spanY to avoid curly-cue loops
      const dy = Math.max(3, spanY * 0.45);
      const cy1 = down ? y1 + dy : y1 - dy;
      const cy2 = down ? y2 - dy : y2 + dy;
      d = `M ${x1} ${y1} C ${x1} ${cy1}, ${x2} ${cy2}, ${x2} ${y2}`;
      evalPt = t => evalCubic(x1, y1, x1, cy1, x2, cy2, x2, y2, t);
    } else {
      // Standard vertical S-curve with short straight vertical landing stub so arrowhead is always 100% upright
      const stub = Math.min(10, spanY * 0.22);
      const y2s = down ? y2 - stub : y2 + stub;
      const effSpan = Math.abs(y2s - y1);
      const dy = Math.max(18, Math.min(110, effSpan * 0.55));
      const cy1 = down ? y1 + dy : y1 - dy;
      const cy2 = down ? y2s - dy : y2s + dy;
      d = `M ${x1} ${y1} C ${x1} ${cy1}, ${x2} ${cy2}, ${x2} ${y2s} L ${x2} ${y2}`;
      evalPt = t => evalCubic(x1, y1, x1, cy1, x2, cy2, x2, y2s, t);
    }
  }
  const mid = evalPt(0.5);
  return { d, x1, y1, x2, y2, lx: mid.x, ly: mid.y, evalPt };
}

function renderActiveEdges(id) {
  if (!activeGraph) return;
  const edgeLayer = activeGraph.querySelector(".layer-active-edges");
  const labelLayer = activeGraph.querySelector(".layer-labels");
  if (!edgeLayer || !labelLayer) return;
  edgeLayer.innerHTML = "";
  labelLayer.innerHTML = "";

  const picked = new Map();
  const rank = { [EdgeState.HOVER]: 1, [EdgeState.PATH]: 2, [EdgeState.SELECTED]: 3 };
  const put = (idx, state) => {
    const prev = picked.get(idx);
    if (!prev || rank[state] >= rank[prev]) picked.set(idx, state);
  };

  if (id) {
    RELATIONS.forEach((r, idx) => {
      if (r.from !== id && r.to !== id) return;
      if (activeType && r.type !== activeType) return;
      put(idx, pinned === id ? EdgeState.SELECTED : EdgeState.HOVER);
    });
  } else if (activeType) {
    RELATIONS.forEach((r, idx) => { if (r.type === activeType) put(idx, EdgeState.HOVER); });
  }

  if (flowIdx >= 0 && flowChain.length > 1) {
    for (let k = 0; k < flowChain.length - 1; k++) {
      const a = flowChain[k], b = flowChain[k + 1];
      RELATIONS.forEach((r, idx) => {
        if ((r.from === a && r.to === b) || (r.from === b && r.to === a)) put(idx, EdgeState.PATH);
      });
    }
  }

  const order = [...picked.entries()].sort((a, b) => rank[a[1]] - rank[b[1]]);
  // Distribute anchor ports cleanly along each node side to prevent stacked arrows/arrowheads
  const items = [];
  const sideGroups = new Map();
  const addGrp = (key, entry, kind) => {
    if (!sideGroups.has(key)) sideGroups.set(key, []);
    sideGroups.get(key).push({ entry, kind });
  };
  order.forEach(([idx, state]) => {
    if (state === EdgeState.HIDDEN) return;
    const r = RELATIONS[idx];
    const a = DAG_POS[r.from], b = DAG_POS[r.to];
    if (!a || !b) return;
    const sides = chooseDagSides(a, b);
    const entry = { idx, state, r, a, b, sides, fSrc: 0.5, fDst: 0.5, lane: 0 };
    items.push(entry);
    addGrp(`${r.from}|${sides.sSide}`, entry, "src");
    addGrp(`${r.to}|${sides.dSide}`, entry, "dst");
  });

  sideGroups.forEach(list => {
    if (list.length < 2) return;
    const side = list[0].kind === "src" ? list[0].entry.sides.sSide : list[0].entry.sides.dSide;
    list.sort((u, v) => {
      const oa = u.kind === "src" ? u.entry.b : u.entry.a;
      const ob = v.kind === "src" ? v.entry.b : v.entry.a;
      return (side === "t" || side === "b") ? (oa.cx - ob.cx || oa.cy - ob.cy) : (oa.cy - ob.cy || oa.cx - ob.cx);
    });
    list.forEach((item, k) => {
      const frac = 0.22 + (0.56 * k) / (list.length - 1);
      if (item.kind === "src") item.entry.fSrc = frac;
      else item.entry.fDst = frac;
    });
  });

  // Assign staggered lane indices for same-column long vertical edges & row-hops
  let sameColLane = 0, rowHopLane = 0;
  items.forEach(it => {
    if (it.sides.mode === "row-hop") it.lane = rowHopLane++;
    else if (it.sides.mode === "vert" && Math.abs(it.b.cx - it.a.cx) < 24 && Math.abs(it.b.cy - it.a.cy) > 75) {
      it.lane = sameColLane++;
    }
  });

  const activeNodeIds = new Set();
  items.forEach(it => { activeNodeIds.add(it.r.from); activeNodeIds.add(it.r.to); });
  const allBoxes = Object.entries(DAG_POS).map(([nid, p]) => ({
    id: nid, active: activeNodeIds.has(nid),
    x0: p.x - 3, y0: p.y - 3, x1: p.x + p.w + 3, y1: p.y + p.h + 3
  }));
  const placedLabels = [];
  const ovArea = (u, v) => {
    const w = Math.min(u.x1, v.x1) - Math.max(u.x0, v.x0);
    const h = Math.min(u.y1, v.y1) - Math.max(u.y0, v.y0);
    return w > 0 && h > 0 ? w * h : 0;
  };

  items.forEach(it => {
    const { r, state } = it;
    const geom = computeEdgeGeom(r, it.idx, { sides: it.sides, fSrc: it.fSrc, fDst: it.fDst, lane: it.lane });
    if (!geom) return;
    const color = TC.types[r.type] || TC.accent;
    const markerType = TC.types[r.type] ? r.type : "depends_on";
    const attrs = {
      class: "dag-edge" + (state === EdgeState.SELECTED ? " is-selected" : state === EdgeState.PATH ? " is-path is-flow" : " is-hover-edge"),
      d: geom.d,
      stroke: color,
      "stroke-width": state === EdgeState.SELECTED ? 2.1 : state === EdgeState.PATH ? 2.0 : 1.6,
      "marker-end": `url(#dag-active-arr-${markerType})`,
      "data-state": state,
      "data-from": r.from, "data-to": r.to, "data-type": r.type
    };
    const path = el("path", attrs);
    path.style.setProperty("--ec", color);
    edgeLayer.appendChild(path);
    edgeLayer.appendChild(el("circle", {
      class: "dag-edge-port", cx: geom.x1, cy: geom.y1, r: 2.5,
      stroke: color, opacity: state === EdgeState.SELECTED ? 1 : 0.72
    }));

    // Render crisp collision-free capsule pills; skip only if crowded in large filter views
    if ((state !== EdgeState.PATH || items.length < 28) && items.length <= 18) {
      const txt = TYPE_LABEL[r.type] || r.type;
      const bw = txt.length * 10.5 + 14;
      const bh = 18;
      let best = null, bestScore = Infinity;
      for (const t of [0.5, 0.38, 0.62, 0.28, 0.72, 0.2, 0.8]) {
        const pt = geom.evalPt(t);
        const box = { x0: pt.x - bw / 2, y0: pt.y - bh / 2, x1: pt.x + bw / 2, y1: pt.y + bh / 2 };
        let sc = Math.abs(t - 0.5) * 40;
        for (const nb of allBoxes) {
          const ov = ovArea(box, nb);
          if (ov > 0) sc += nb.active ? (60000 + ov * 100) : (12000 + ov * 20);
        }
        for (const pb of placedLabels) {
          const ov = ovArea(box, pb);
          if (ov > 0) sc += 50000 + ov * 90;
        }
        // Stay away from arrowhead tip
        if (Math.hypot(pt.x - geom.x2, pt.y - geom.y2) < 18) sc += 15000;
        if (sc < bestScore) { bestScore = sc; best = { x: pt.x, y: pt.y, box }; }
      }
      // Only show pill if it doesn't sit directly on top of an active card or another label
      if (best && bestScore < 45000) {
        placedLabels.push(best.box);
        const gPill = el("g", {
          class: "dag-edge-pill", opacity: state === EdgeState.SELECTED ? 1 : 0.9,
          "data-from": r.from, "data-to": r.to, "data-type": r.type
        });
        gPill.appendChild(el("rect", {
          class: "dag-edge-pill-bg",
          x: (best.x - bw / 2).toFixed(1), y: (best.y - bh / 2).toFixed(1),
          width: bw.toFixed(1), height: bh, rx: bh / 2, stroke: color
        }));
        const lbl = el("text", {
          class: "dag-edge-label", x: best.x.toFixed(1), y: best.y.toFixed(1),
          "text-anchor": "middle", "dominant-baseline": "central", fill: color
        });
        lbl.textContent = txt;
        gPill.appendChild(lbl);
        labelLayer.appendChild(gPill);
      }
    }
  });
}

function buildGraph(deferFit) {
  if (!graph || !dagLanes) return;
  const groups = new Map();
  DOMAIN_ORDER.forEach(d => groups.set(d, []));
  NODES.forEach(n => {
    if (!groups.has(n.domain)) groups.set(n.domain, []);
    groups.get(n.domain).push(n);
  });

  // 2 列领域泳道、每道 3 列加宽卡片：依次放入当前最短泳道，卡片内标题最多两行完整显示
  const domainList = [...groups.entries()].filter(([, items]) => items.length > 0);
  const LANE_COLS = 2;
  const INNER_COLS = 3;
  const CARD_W = 200, CARD_H = 48, GAP_X = 12, GAP_Y = 10, LABEL_H = 34, LANE_PAD = 12, LANE_GAP = 16;
  const LANE_W = LANE_PAD * 2 + INNER_COLS * CARD_W + (INNER_COLS - 1) * GAP_X;
  const colHeights = new Array(LANE_COLS).fill(14);
  let laneHtml = "";

  domainList.forEach(([domain, items]) => {
    const rows = Math.ceil(items.length / INNER_COLS);
    const laneH = LABEL_H + rows * CARD_H + (rows - 1) * GAP_Y + LANE_PAD;
    let c = 0;
    for (let i = 1; i < LANE_COLS; i++) if (colHeights[i] < colHeights[c]) c = i;
    const lx = 14 + c * (LANE_W + LANE_GAP);
    const ly = colHeights[c];
    colHeights[c] += laneH + LANE_GAP;

    laneHtml += `<div class="dag-lane" style="left:${lx}px;top:${ly}px;width:${LANE_W}px;height:${laneH}px"><span class="dag-lane-tag">${escHtml(domain)}<b>${items.length}</b></span></div>`;
    items.forEach((n, idx) => {
      const ic = idx % INNER_COLS;
      const ir = Math.floor(idx / INNER_COLS);
      const x = lx + LANE_PAD + ic * (CARD_W + GAP_X);
      const y = ly + LABEL_H + ir * (CARD_H + GAP_Y);
      DAG_POS[n.id] = { x, y, w: CARD_W, h: CARD_H, cx: x + CARD_W / 2, cy: y + CARD_H / 2 };
      const hay = `${n.id} ${n.title} ${n.domain} ${n.purpose}`.toLowerCase();
      laneHtml += `<button type="button" class="dag-node" data-id="${escAttr(n.id)}" data-hay="${escAttr(hay)}" title="${escAttr(n.title)}" style="left:${x}px;top:${y}px;width:${CARD_W}px;height:${CARD_H}px">
        <span class="dag-node-id">${escHtml(n.id)}</span>
        <span class="dag-node-title">${escHtml(n.title)}</span>
        <span class="dag-node-rel"></span>
      </button>`;
    });
  });

  dagBaseW = 14 * 2 + LANE_COLS * LANE_W + (LANE_COLS - 1) * LANE_GAP;
  dagBaseH = Math.max(...colHeights) + 6;
  dagLanes.innerHTML = laneHtml;
  dagCanvas.style.width = `${dagBaseW}px`;
  dagCanvas.style.height = `${dagBaseH}px`;

  graph.innerHTML = "";
  graph.setAttribute("viewBox", `0 0 ${dagBaseW} ${dagBaseH}`);
  graph.setAttribute("width", String(dagBaseW));
  graph.setAttribute("height", String(dagBaseH));

  const edgeLayer = el("g", { class: "layer-edges dag-edge-layer" });
  graph.appendChild(edgeLayer);
  RELATIONS.forEach((r, idx) => {
    const geom = computeEdgeGeom(r, idx);
    if (!geom) return;
    // 默认隐藏：不挂 marker-end，避免 stroke-opacity 管不住箭头标记
    edgeLayer.appendChild(el("path", {
      class: "dag-edge", d: geom.d,
      stroke: TC.types[r.type] || TC.accent, "stroke-width": 1.4, "stroke-opacity": 0,
      "data-from": r.from, "data-to": r.to, "data-type": r.type
    }));
  });

  if (activeGraph) {
    activeGraph.innerHTML = "";
    activeGraph.setAttribute("viewBox", `0 0 ${dagBaseW} ${dagBaseH}`);
    activeGraph.setAttribute("width", String(dagBaseW));
    activeGraph.setAttribute("height", String(dagBaseH));
    const activeDefs = el("defs", {});
    TYPE_ORDER.forEach(t => {
      const marker = el("marker", {
        id: `dag-active-arr-${t}`, viewBox: "0 0 12 12", refX: "9.8", refY: "6",
        markerUnits: "userSpaceOnUse", markerWidth: "8.5", markerHeight: "8.5", orient: "auto-start-reverse"
      });
      marker.appendChild(el("path", { d: "M 2 2.4 L 10.2 6 L 2 9.6 L 4.2 6 Z", fill: TC.types[t] || TC.accent }));
      activeDefs.appendChild(marker);
    });
    activeGraph.appendChild(activeDefs);
    activeGraph.appendChild(el("g", { class: "layer-active-edges" }));
    activeGraph.appendChild(el("g", { class: "layer-labels" }));
  }

  dagLanes.querySelectorAll(".dag-node").forEach(btn => {
    const id = btn.dataset.id;
    btn.addEventListener("mouseenter", ev => {
      showHoverTip(id, ev.clientX, ev.clientY);
      if (!pinned && flowIdx < 0) showNode(id);
    });
    btn.addEventListener("mousemove", ev => showHoverTip(id, ev.clientX, ev.clientY));
    btn.addEventListener("mouseleave", () => {
      hideHoverTip();
      if (!pinned && flowIdx < 0) showNode(null);
    });
    btn.addEventListener("focus", () => { if (!pinned && flowIdx < 0) showNode(id); });
    btn.addEventListener("click", () => {
      if (dagMoved) return;
      stopFlow();
      hideHoverTip();
      pinned = pinned === id ? null : id;
      detailManual = null;
      showNode(pinned);
    });
  });

  if (deferFit) requestAnimationFrame(fitDagZoom); else fitDagZoom();
}

function applyConceptFilters() {
  const q = cgQuery.trim().toLowerCase();
  const typeNodes = activeType ? new Set() : null;
  if (activeType) {
    RELATIONS.forEach(r => {
      if (r.type === activeType) { typeNodes.add(r.from); typeNodes.add(r.to); }
    });
  }
  if (conceptMatrix) {
    let shownTotal = 0;
    conceptMatrix.querySelectorAll(".cdomain").forEach(dom => {
      let shownInDomain = 0;
      dom.querySelectorAll(".cnode").forEach(btn => {
        const okQ = !q || btn.dataset.hay.includes(q);
        const okT = !typeNodes || typeNodes.has(btn.dataset.id);
        const vis = okQ && okT;
        btn.hidden = !vis;
        if (vis) shownInDomain++;
      });
      dom.hidden = shownInDomain === 0;
      const cnt = dom.querySelector(".cdomain-count");
      if (cnt) cnt.textContent = String(shownInDomain);
      shownTotal += shownInDomain;
    });
    const empty = document.getElementById("cgEmpty");
    if (empty) empty.hidden = shownTotal > 0;
  }
  if (dagLanes) {
    dagLanes.querySelectorAll(".dag-node").forEach(btn => {
      const okQ = !q || btn.dataset.hay.includes(q);
      const okT = !typeNodes || typeNodes.has(btn.dataset.id);
      btn.classList.toggle("is-match", !!(q && okQ && okT));
      if (!activeNode) btn.classList.toggle("is-dim", !!((q || typeNodes) && !(okQ && okT)));
    });
  }
  const listCount = document.getElementById("conceptListCount");
  if (listCount && conceptMatrix) {
    const visible = [...conceptMatrix.querySelectorAll(".cnode")].filter(b => !b.hidden).length;
    const domainCount = DOMAIN_ORDER.filter(d => NODES.some(n => n.domain === d)).length;
    listCount.textContent = (q || activeType) ? `显示 ${visible} / ${NODES.length} 个概念` : `${NODES.length} 个概念 · ${domainCount} 个领域`;
  }
  const clearBtn = document.getElementById("cgListClearType");
  if (clearBtn) clearBtn.hidden = !activeType;
}

function syncConceptViewUI() {
  const isList = cgView === "matrix";
  if (dagWrap) dagWrap.hidden = isList;
  if (cgZoomGroup) cgZoomGroup.hidden = isList;
  if (cgPlayBtn) cgPlayBtn.hidden = isList;
  const graphView = document.getElementById("conceptGraphView");
  if (graphView) graphView.dataset.viewMode = cgView;
  if (conceptMatrix) conceptMatrix.hidden = false;
  document.querySelectorAll("[data-cgview]").forEach(b => {
    const on = b.dataset.cgview === cgView;
    b.setAttribute("aria-pressed", on ? "true" : "false");
    b.classList.toggle("active", on);
  });
}

function setConceptView(view) {
  cgView = (view === "matrix" || view === "list") ? "matrix" : "dag";
  syncConceptViewUI();
  if (cgView === "matrix") {
    if (flowIdx >= 0) stopFlow();
    hideHoverTip();
    showNode(pinned);
    const listSearch = document.getElementById("cgListSearch");
    if (listSearch && listSearch.value !== cgQuery) listSearch.value = cgQuery;
    applyConceptFilters();
    if (conceptListDialog && !conceptListDialog.open) conceptListDialog.showModal();
  } else {
    if (conceptListDialog && conceptListDialog.open) conceptListDialog.close();
    requestAnimationFrame(() => { if (cgView === "dag") fitDagZoom(); });
  }
}

function scrollDagToNode(id) {
  if (!dagView || !DAG_POS[id]) return;
  const p = DAG_POS[id];
  const vw = dagView.clientWidth || 720;
  const vh = dagView.clientHeight || 520;
  const sx = p.cx * dagZoom + dagTx;
  const sy = p.cy * dagZoom + dagTy;
  if (sx < 40 || sx > vw - 40 || sy < 40 || sy > vh - 40) {
    dagTx = vw / 2 - p.cx * dagZoom;
    dagTy = vh / 2 - p.cy * dagZoom;
    applyDagTransform();
  }
}

function computeFlowChain() {
  if (pinned && NODE_BY_ID[pinned]) {
    const up = RELATIONS.filter(r => r.to === pinned).map(r => r.from);
    const down = RELATIONS.filter(r => r.from === pinned).map(r => r.to);
    const seq = [...new Set([...up.slice(0, 3), pinned, ...down.slice(0, 4)])];
    if (seq.length >= 2) return seq;
  }
  const core = ["C01", "C03", "C05", "C09", "C12", "C16", "C18", "C21"].filter(id => NODE_BY_ID[id]);
  return core.length ? core : NODES.slice(0, 8).map(n => n.id);
}

function renderFlowStep() {
  if (flowIdx < 0 || flowIdx >= flowChain.length) { stopFlow(); return; }
  const id = flowChain[flowIdx];
  const n = NODE_BY_ID[id];
  pinned = id;
  showNode(id);
  scrollDagToNode(id);
  if (cgFlowBar) cgFlowBar.hidden = false;
  if (cgFlowStep) cgFlowStep.textContent = `${flowIdx + 1} / ${flowChain.length} · ${id}`;
  if (cgFlowText && n) cgFlowText.textContent = `${n.title}：${n.purpose}`;
}

const CG_ICO_PLAY = '<svg class="cg-ico" viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="6 4 20 12 6 20 6 4"/></svg><span>演示链路</span>';
const CG_ICO_STOP = '<svg class="cg-ico" viewBox="0 0 24 24" width="13" height="13" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="5" width="14" height="14" rx="2"/></svg><span>停止演示</span>';

function startFlow() {
  if (cgView !== "dag") setConceptView("dag");
  flowChain = computeFlowChain();
  flowIdx = 0;
  if (cgPlayBtn) { cgPlayBtn.innerHTML = CG_ICO_STOP; cgPlayBtn.classList.add("is-playing"); }
  renderFlowStep();
  clearInterval(flowTimer);
  flowTimer = setInterval(() => {
    if (flowIdx + 1 < flowChain.length) { flowIdx++; renderFlowStep(); }
    else stopFlow();
  }, 3200);
}

function stopFlow() {
  clearInterval(flowTimer);
  flowTimer = null;
  flowIdx = -1;
  if (cgFlowBar) cgFlowBar.hidden = true;
  if (cgPlayBtn) { cgPlayBtn.innerHTML = CG_ICO_PLAY; cgPlayBtn.classList.remove("is-playing"); }
}

function buildLegend() {
  const counts = {};
  RELATIONS.forEach(r => { counts[r.type] = (counts[r.type] || 0) + 1; });
  const box = document.getElementById("legend");
  box.innerHTML = TYPE_ORDER.map(t => `<button type="button" data-type="${t}" style="--c:var(--c-${t})" aria-pressed="false"><i></i>${TYPE_LABEL[t]}<b>${counts[t] || 0}</b></button>`).join("");
  box.querySelectorAll("button").forEach(b => {
    b.addEventListener("click", () => {
      activeType = activeType === b.dataset.type ? null : b.dataset.type;
      box.querySelectorAll("button").forEach(x => { const on = x.dataset.type === activeType; x.classList.toggle("active", on); x.setAttribute("aria-pressed", on ? "true" : "false"); });
      applyConceptFilters();
      showNode(pinned);
    });
  });
  document.querySelectorAll("[data-cgview]").forEach(b => {
    b.addEventListener("click", () => setConceptView(b.dataset.cgview));
  });
  const cgSearch = document.getElementById("cgSearch");
  const cgListSearch = document.getElementById("cgListSearch");
  if (cgSearch) {
    cgSearch.addEventListener("input", () => {
      cgQuery = cgSearch.value;
      if (cgListSearch && cgListSearch.value !== cgQuery) cgListSearch.value = cgQuery;
      applyConceptFilters();
    });
  }
  if (cgListSearch) {
    cgListSearch.addEventListener("input", () => {
      cgQuery = cgListSearch.value;
      if (cgSearch && cgSearch.value !== cgQuery) cgSearch.value = cgQuery;
      applyConceptFilters();
    });
  }
  const cgListClose = document.getElementById("cgListClose");
  if (cgListClose) cgListClose.addEventListener("click", () => setConceptView("dag"));
  if (conceptListDialog) {
    conceptListDialog.addEventListener("close", () => {
      if (cgView !== "dag") {
        cgView = "dag";
        syncConceptViewUI();
        requestAnimationFrame(() => { if (cgView === "dag") fitDagZoom(); });
      }
    });
  }
  const clearTypeBtn = document.getElementById("cgListClearType");
  if (clearTypeBtn) {
    clearTypeBtn.addEventListener("click", () => {
      activeType = null;
      document.querySelectorAll("#legend button").forEach(x => { x.classList.remove("active"); x.setAttribute("aria-pressed", "false"); });
      applyConceptFilters();
      showNode(pinned);
    });
  }
  const zin = document.getElementById("cgZoomIn");
  const zout = document.getElementById("cgZoomOut");
  const zfit = document.getElementById("cgZoomFit");
  const fullBtn = document.getElementById("cgFullBtn");
  const graphLayout = document.querySelector("#concepts .graph-layout");
  if (zin) zin.addEventListener("click", () => zoomDagAt(1.18));
  if (zout) zout.addEventListener("click", () => zoomDagAt(1 / 1.18));
  if (zfit) zfit.addEventListener("click", () => fitDagZoom());
  const detailToggle = document.getElementById("cgDetailToggle");
  if (detailToggle && detail) {
    const layout = detail.closest(".graph-layout");
    syncDetailPanel();
    detailToggle.addEventListener("click", () => {
      const cur = layout ? !layout.classList.contains("detail-collapsed") : lastDetailShown;
      detailManual = !cur;
      syncDetailPanel();
      requestAnimationFrame(() => { if (cgView === "dag") fitDagZoom(); });
    });
  }
  if (fullBtn && graphLayout) {
    fullBtn.addEventListener("click", () => {
      const on = !graphLayout.classList.contains("is-fullscreen");
      graphLayout.classList.toggle("is-fullscreen", on);
      document.body.classList.toggle("cg-full", on);
      fullBtn.setAttribute("aria-pressed", on ? "true" : "false");
      fullBtn.textContent = on ? "退出全屏" : "全屏";
      requestAnimationFrame(() => fitDagZoom());
    });
  }
  if (dagView) {
    let dragging = false, sx = 0, sy = 0, stx = 0, sty = 0;
    dagView.addEventListener("pointerdown", ev => {
      if (ev.button !== 0 || ev.target.closest(".dag-flowbar")) return;
      dragging = true; dagMoved = false; sx = ev.clientX; sy = ev.clientY; stx = dagTx; sty = dagTy;
      dagView.classList.add("is-grabbing");
    });
    window.addEventListener("pointermove", ev => {
      if (!dragging) return;
      const dx = ev.clientX - sx, dy = ev.clientY - sy;
      if (!dagMoved && Math.hypot(dx, dy) > 5) dagMoved = true;
      if (dagMoved) {
        dagTx = stx + dx; dagTy = sty + dy;
        applyDagTransform();
      }
    });
    window.addEventListener("pointerup", () => {
      if (!dragging) return;
      dragging = false;
      dagView.classList.remove("is-grabbing");
      if (dagMoved) setTimeout(() => { dagMoved = false; }, 60);
    });
    dagView.addEventListener("wheel", ev => {
      const isFull = graphLayout && graphLayout.classList.contains("is-fullscreen");
      if (!isFull && !ev.ctrlKey && !ev.metaKey) return;
      ev.preventDefault();
      const clamped = Math.max(-120, Math.min(120, ev.deltaY));
      zoomDagAt(Math.exp(-clamped * 0.0015), ev.clientX, ev.clientY);
    }, { passive: false });
    dagView.addEventListener("dblclick", ev => {
      if (!ev.target.closest(".dag-node")) fitDagZoom();
    });
    let cgResizeT = null;
    window.addEventListener("resize", () => {
      clearTimeout(cgResizeT);
      cgResizeT = setTimeout(() => { if (cgView === "dag") fitDagZoom(); }, 120);
    });
  }
  if (cgPlayBtn) cgPlayBtn.addEventListener("click", () => { if (flowIdx >= 0) stopFlow(); else startFlow(); });
  const fp = document.getElementById("cgFlowPrev");
  const fn = document.getElementById("cgFlowNext");
  const fs = document.getElementById("cgFlowStop");
  if (fp) fp.addEventListener("click", () => { clearInterval(flowTimer); if (flowIdx > 0) { flowIdx--; renderFlowStep(); } });
  if (fn) fn.addEventListener("click", () => { clearInterval(flowTimer); if (flowIdx + 1 < flowChain.length) { flowIdx++; renderFlowStep(); } });
  if (fs) fs.addEventListener("click", () => stopFlow());
}

let detailManual = null;
let lastDetailShown = false;

function syncDetailPanel() {
  if (!detail) return;
  const layout = detail.closest(".graph-layout");
  if (!layout) return;
  const show = detailManual !== null ? detailManual : !!pinned;
  layout.classList.toggle("detail-collapsed", !show);
  const btn = document.getElementById("cgDetailToggle");
  if (btn) btn.setAttribute("aria-pressed", show ? "true" : "false");
  if (show !== lastDetailShown) {
    lastDetailShown = show;
    requestAnimationFrame(() => { if (cgView === "dag") fitDagZoom(); });
  }
}

function showNode(id) {
  activeNode = id;
  syncDetailPanel();
  const neighborMap = new Map();
  if (id) {
    RELATIONS.forEach(r => {
      if (activeType && r.type !== activeType) return;
      if (r.from === id) neighborMap.set(r.to, { type: r.type, dir: "out" });
      else if (r.to === id) neighborMap.set(r.from, { type: r.type, dir: "in" });
    });
  }
  const updateCards = (root, cls, relCls) => {
    if (!root) return;
    root.querySelectorAll(cls).forEach(btn => {
      const nid = btn.dataset.id;
      const isSelf = nid === id;
      const nb = neighborMap.get(nid);
      btn.classList.toggle("is-active", isSelf);
      btn.classList.toggle("is-neighbor", !!nb);
      btn.classList.toggle("is-dim", !!(id && !isSelf && !nb));
      const relEl = btn.querySelector(relCls);
      if (nb) {
        btn.style.setProperty("--rc", `var(--c-${nb.type})`);
        if (relEl) relEl.textContent = (nb.dir === "out" ? "→ " : "← ") + TYPE_LABEL[nb.type];
      } else {
        btn.style.removeProperty("--rc");
        if (relEl) relEl.textContent = "";
      }
    });
  };
  updateCards(conceptMatrix, ".cnode", ".cnode-rel");
  updateCards(dagLanes, ".dag-node", ".dag-node-rel");

  renderActiveEdges(id);
  if (!id) applyConceptFilters();
  renderDetail(id);
  vibeDetailSwap();
}

function renderDetail(id) {
  if (!id) {
    const range = NODES.length ? `${NODES[0].id}–${NODES[NODES.length - 1].id}` : "";
    const html = `<div class="nd-top"><span class="nd-id">${escHtml(range)}</span><span class="nd-domain">${NODES.length} 个概念 · ${RELATIONS.length} 条关系</span></div>
      <h3 class="nd-title">选择一个概念查看详情</h3>
      <p class="nd-purpose">连线默认隐藏，保持画布干净。点选节点锁定并高亮上下游连线与关系标签；点"列表视图"在全屏列表中按领域浏览。</p>
      <div class="nd-row"><span>筛选</span><span>点上方 6 类关系按钮可淡显该类关系，或输入关键词定位概念。</span></div>`;
    detail.innerHTML = html;
    if (listDetail) listDetail.innerHTML = html;
    return;
  }
  const n = NODE_BY_ID[id];
  if (!n) return;
  const matchedRels = RELATIONS.filter(r => (r.from === id || r.to === id) && (!activeType || r.type === activeType));
  const rels = matchedRels.map(r => {
    const outgoing = r.from === id;
    const otherId = outgoing ? r.to : r.from;
    const otherNode = NODE_BY_ID[otherId];
    const dir = outgoing ? `${id} → ${otherId}` : `${otherId} → ${id}`;
    return `<li><button type="button" class="nd-rel-btn" data-jump="${escAttr(otherId)}" style="--rc:var(--c-${r.type})">
      <span class="nd-rel-top"><em>${escHtml(dir)}</em><span class="nd-rel-type">${escHtml(TYPE_LABEL[r.type])}</span></span>
      <span class="nd-rel-target">${escHtml(otherNode ? otherNode.title : otherId)}</span>
      ${r.note ? `<span class="nd-rel-note">${escHtml(r.note)}</span>` : ""}
    </button></li>`;
  }).join("");
  const html = `<div class="nd-top"><span class="nd-id">${escHtml(n.id)}</span><span class="nd-domain">${escHtml(n.domain)} · ${escHtml(n.status)}</span></div>
    <h3 class="nd-title">${escHtml(n.title)}</h3>
    <p class="nd-purpose">${escHtml(n.purpose)}</p>
    <div class="nd-row"><span>触发</span><span>${escHtml(n.trigger)}</span></div>
    <div class="nd-row"><span>输入</span><span>${escHtml(n.inputs.join(" · "))}</span></div>
    <div class="nd-row"><span>产出</span><span>${escHtml(n.outputs.join(" · "))}</span></div>
    ${rels ? `<p class="nd-rel-head">关联概念（点击跳转 · ${matchedRels.length}）</p><ul class="nd-rel">${rels}</ul>` : ""}
    <p class="nd-src">${escHtml(n.source)}<br>${escHtml(n.evidence)}</p>
    ${pinned === id ? `<button type="button" class="nd-unpin" data-unpin>取消固定</button>` : ""}`;
  detail.innerHTML = html;
  if (listDetail) {
    listDetail.innerHTML = html + `<button type="button" class="mm-act nd-show-graph" data-show-in-graph="${escAttr(n.id)}">在连线画布中查看</button>`;
  }
}

/* ---------- 04 提示词库：对齐网格卡片 + 中英切换 + 筛选 ---------- */
const SRC_LABEL = PROMPT_TAXONOMY.source_labels || {};
const ACT_LABEL = PROMPT_TAXONOMY.action_labels || {};
const KIND_LABEL = PROMPT_TAXONOMY.kind_labels || {};
const SRC_ORDER = Object.keys(SRC_LABEL);
const ACT_ORDER = Object.keys(ACT_LABEL);
const PL_LANG_KEY = "llm-agent-big-study-prompt-lang";
const plState = { q: "", category: "all", source: "all", action: "all", lang: "zh", openId: null };

function cleanExcerpt(t) {
  const s = String(t).replace(/\s+/g, " ").trim();
  return s.length > 176 ? s.slice(0, 176) + " …" : s;
}

function plChipHtml(group, value, label, n, active) {
  return `<button type="button" class="chip" data-f="${group}" data-v="${escAttr(value)}" aria-pressed="${active ? "true" : "false"}">${escHtml(label)}<b>${n}</b></button>`;
}

function buildPromptFilters() {
  const counts = { category: {}, source: {}, action: {} };
  PROMPTS.forEach(p => {
    counts.category[p.category] = (counts.category[p.category] || 0) + 1;
    counts.source[p.source_type] = (counts.source[p.source_type] || 0) + 1;
    counts.action[p.action] = (counts.action[p.action] || 0) + 1;
  });
  const catOrder = Object.keys(PROMPT_TAXONOMY.categories || {});
  if (!catOrder.length) {
    PROMPTS.forEach(p => { if (catOrder.indexOf(p.category) < 0) catOrder.push(p.category); });
  }
  let html = plChipHtml("category", "all", "全部", PROMPTS.length, true);
  catOrder.forEach(k => {
    const n = counts.category[k] || 0;
    if (n) html += plChipHtml("category", k, k, n, false);
  });
  document.querySelector('.pl-filter[data-group="category"]').insertAdjacentHTML("beforeend", html);
  const fillSelect = (id, group, order, labels, allLabel) => {
    const sel = document.getElementById(id);
    if (!sel) return;
    let s = `<option value="all">${escHtml(allLabel)}（${PROMPTS.length}）</option>`;
    order.forEach(k => {
      const n = counts[group][k] || 0;
      if (n) s += `<option value="${escAttr(k)}">${escHtml(labels[k] || k)}（${n}）</option>`;
    });
    sel.innerHTML = s;
  };
  fillSelect("plSource", "source", SRC_ORDER, SRC_LABEL, "全部来源");
  fillSelect("plAction", "action", ACT_ORDER, ACT_LABEL, "全部处置");
}

function promptMatches(p) {
  if (plState.category !== "all" && p.category !== plState.category) return false;
  if (plState.source !== "all" && p.source_type !== plState.source) return false;
  if (plState.action !== "all" && p.action !== plState.action) return false;
  if (plState.q) {
    const q = plState.q.toLowerCase();
    const hay = [p.id, p.title, p.task, p.scope, p.source, p.category, (p.tags || []).join(" "), p.text, p.text_en].join(" ").toLowerCase();
    if (hay.indexOf(q) < 0) return false;
  }
  return true;
}

function withSlots(escaped, tokens) {
  let out = escaped;
  (tokens || []).forEach(tok => {
    const safe = escHtml(tok);
    out = out.split(safe).join(`<span class="slot-token">${safe}</span>`);
  });
  return out;
}

function cardInner(p, open) {
  const en = plState.lang === "en";
  const text = en ? p.text_en : p.text;
  const tokens = en ? p.slots_en : p.slots_zh;
  const tags = (p.tags || []).map(t => `<span>#${escHtml(t)}</span>`).join("");
  const body = open
    ? `<p class="pc-full">${withSlots(escHtml(text), tokens)}</p>`
    : `<p class="pc-excerpt">${withSlots(escHtml(cleanExcerpt(text)), tokens)}</p>`;
  return `<div class="pcard-top"><span class="pc-id">${escHtml(p.id)}</span><span class="pc-cat">${escHtml(p.category)}</span></div>
    <h3 class="pc-title">${escHtml(p.title)}</h3>
    <p class="pc-meta"><span>${escHtml(SRC_LABEL[p.source_type] || p.source_type)}</span><span>${escHtml(ACT_LABEL[p.action] || p.action)}</span><span>${escHtml(KIND_LABEL[p.kind] || p.kind)}</span></p>
    <p class="pc-task">${escHtml(p.task)}</p>
    <div class="pc-text">${body}</div>
    ${tags ? `<p class="pc-tags">${tags}</p>` : ""}
    <div class="pc-foot">
      <button type="button" class="pc-btn js-pc-toggle" aria-expanded="${open ? "true" : "false"}">${open ? "收起" : "展开全文"}</button>
      <button type="button" class="pc-btn js-copy-prompt">${en ? "复制英文" : "复制中文"}</button>
      <button type="button" class="pc-link" data-doc="prompt_lab/library.md">文档 ↗</button>
    </div>`;
}

/* ---------- 04a 卡片自动重排：持久 DOM + FLIP + 可中断续接 ---------- */
const PL_PROMPT = new Map(PROMPTS.map(p => [p.id, p]));
const plPool = new Map();
const plGhosts = new Map();
const plTouched = new Set();
let plEmptyEl = null;
let plMounted = false;
let plAnims = [];
const PL_EASE = "cubic-bezier(.2,.8,.22,1)";

function plCenterOf(node) {
  if (!node) return null;
  const r = node.getBoundingClientRect();
  return { x: r.left + r.width / 2, y: r.top + r.height / 2 };
}
function plGridOrigin(grid) {
  const r = grid.getBoundingClientRect();
  return { x: r.left + r.width / 2, y: r.top + Math.min(140, r.height / 2) };
}
function plClearInline(el) {
  el.style.position = ""; el.style.left = ""; el.style.top = ""; el.style.width = ""; el.style.height = "";
  el.style.margin = ""; el.style.pointerEvents = ""; el.style.zIndex = ""; el.style.willChange = "";
  el.style.opacity = ""; el.style.overflow = "";
}
function plStopAnims() {
  plAnims.forEach(a => { try { a.cancel(); } catch (e) {} });
  plAnims = [];
  plTouched.forEach(el => plClearInline(el));
  plTouched.clear();
  plGhosts.forEach(g => plClearInline(g.el));
  plGhosts.clear();
  const grid = document.getElementById("plGrid");
  if (grid) grid.style.height = "";
}
function plTrack(a) {
  plAnims.push(a);
  const drop = () => { const i = plAnims.indexOf(a); if (i > -1) plAnims.splice(i, 1); };
  a.addEventListener("finish", drop);
  a.addEventListener("cancel", drop);
  return a;
}
function plPlay(el, frames, opts, onDone) {
  if (typeof el.animate !== "function") { if (onDone) onDone(); return null; }
  let a;
  try { a = el.animate(frames, opts); } catch (e) { if (onDone) onDone(); return null; }
  plTrack(a);
  if (onDone) {
    a.addEventListener("finish", onDone);
  } else {
    plTouched.add(el);
    a.addEventListener("finish", () => { plTouched.delete(el); plClearInline(el); });
  }
  return a;
}
function plSoft(el, frames, opts) {
  if (!el || typeof el.animate !== "function") return;
  try { plTrack(el.animate(frames, opts)); } catch (e) {}
}

function mountPromptPool(grid) {
  if (plMounted) return;
  PROMPTS.forEach(p => {
    const el = document.createElement("article");
    el.className = "pcard";
    el.dataset.id = p.id;
    el.hidden = true;
    el._plKey = "";
    plPool.set(p.id, el);
    grid.appendChild(el);
  });
  plEmptyEl = document.createElement("div");
  plEmptyEl.className = "pl-empty";
  plEmptyEl.id = "plEmpty";
  plEmptyEl.hidden = true;
  plEmptyEl.innerHTML = `<p>没有匹配的提示词。</p><button type="button" class="pl-clear" id="plReset">清空筛选</button>`;
  grid.appendChild(plEmptyEl);
  plMounted = true;
}

function syncPromptCard(el, p) {
  const open = plState.openId === p.id;
  const key = plState.lang + (open ? "|o" : "|c");
  if (el._plKey === key) return false;
  el.classList.toggle("is-open", open);
  el.innerHTML = cardInner(p, open);
  el._plKey = key;
  return true;
}

function renderPrompts(opts) {
  opts = opts || {};
  const mode = opts.mode || "filter";
  const grid = document.getElementById("plGrid");
  mountPromptPool(grid);

  const list = PROMPTS.filter(promptMatches);
  const nextSet = new Set(list.map(p => p.id));
  if (plState.openId && !nextSet.has(plState.openId)) plState.openId = null;

  if (mode === "init") {
    PROMPTS.forEach(p => { syncPromptCard(plPool.get(p.id), p); });
    plEmptyEl.hidden = list.length > 0;
    PROMPTS.forEach(p => { plPool.get(p.id).hidden = !nextSet.has(p.id); });
    const countEl = document.getElementById("plCount");
    const countTxt = `显示 ${list.length} / ${PROMPTS.length} 条`;
    if (countEl.textContent !== countTxt) countEl.textContent = countTxt;
    const dirty = !!(plState.q || plState.category !== "all" || plState.source !== "all" || plState.action !== "all");
    document.getElementById("plClear").hidden = !dirty;
    return;
  }

  const reduce = reducedMotion();
  const first = new Map();
  const firstOpacity = new Map();
  const ghostBack = new Map();
  const gridRect = grid.getBoundingClientRect();
  const oldH = gridRect.height;
  const origin = opts.origin || plGridOrigin(grid);

  // 1) 记录当前视觉位置（含正在位移或淡出的卡片），用于中断续接
  plPool.forEach((el, id) => {
    if (el.hidden || el.style.position === "absolute") return;
    first.set(id, el.getBoundingClientRect());
    let op = 1;
    try { op = parseFloat(getComputedStyle(el).opacity); } catch (e) {}
    if (!isNaN(op) && op < 0.999) firstOpacity.set(id, op);
  });
  plGhosts.forEach((g, id) => {
    let op = 1;
    try { op = parseFloat(getComputedStyle(g.el).opacity); } catch (e) {}
    ghostBack.set(id, { rect: g.el.getBoundingClientRect(), opacity: isNaN(op) ? 1 : op });
  });

  // 2) 停掉上一轮动画与浮层，清掉内联样式
  plStopAnims();

  // 3) 同步卡片内容（语言 / 展开态）与空态
  let contentChanged = false;
  PROMPTS.forEach(p => { if (syncPromptCard(plPool.get(p.id), p)) contentChanged = true; });
  plEmptyEl.hidden = list.length > 0;

  // 4) 应用可见性：离场卡片先退出文档流，再量新位置
  const exits = [];
  PROMPTS.forEach(p => {
    const id = p.id, el = plPool.get(id);
    if (nextSet.has(id)) {
      if (el.hidden) el.hidden = false;
    } else if (first.has(id)) {
      exits.push({ id, el, f: first.get(id) });
    } else {
      el.hidden = true;
    }
  });

  const last = new Map();
  nextSet.forEach(id => { last.set(id, plPool.get(id).getBoundingClientRect()); });
  const newH = grid.getBoundingClientRect().height;

  // 5) 分成三类：留在场内的位移/变形、新进场、离场
  const moving = [];
  const entering = [];
  PROMPTS.forEach(p => {
    const id = p.id;
    if (!nextSet.has(id)) return;
    const el = plPool.get(id);
    const l = last.get(id);
    const f = first.get(id) || null;
    const g = ghostBack.get(id) || null;
    if (f) {
      const dx = f.left - l.left, dy = f.top - l.top;
      const resized = Math.abs(f.width - l.width) > 2 || Math.abs(f.height - l.height) > 2;
      if (Math.abs(dx) > 0.5 || Math.abs(dy) > 0.5 || resized) {
        moving.push({ id, el, f, l, dx, dy, resized, opacity: firstOpacity.has(id) ? firstOpacity.get(id) : undefined });
      }
    } else if (g) {
      const fr = g.rect;
      const dx = fr.left - l.left, dy = fr.top - l.top;
      const resized = Math.abs(fr.width - l.width) > 2 || Math.abs(fr.height - l.height) > 2;
      moving.push({ id, el, f: fr, l, dx, dy, resized, opacity: g.opacity });
    } else {
      entering.push({ id, el, l });
    }
  });

  const countEl = document.getElementById("plCount");
  const countTxt = `显示 ${list.length} / ${PROMPTS.length} 条`;
  if (countEl.textContent !== countTxt) countEl.textContent = countTxt;
  const dirty = !!(plState.q || plState.category !== "all" || plState.source !== "all" || plState.action !== "all");
  document.getElementById("plClear").hidden = !dirty;

  if (reduce || mode === "init") {
    if (reduce) exits.forEach(x => { x.el.hidden = true; });
    return;
  }

  // 6) 空间错峰：离触发点越近越先动
  const setDist = (arr, useLast) => {
    let max = 1;
    arr.forEach(o => {
      const r = useLast ? o.l : o.f;
      o.dist = Math.hypot(r.left + r.width / 2 - origin.x, r.top + r.height / 2 - origin.y);
      if (o.dist > max) max = o.dist;
    });
    arr.forEach(o => { o.t = o.dist / max; });
  };
  setDist(moving, false);
  setDist(entering, true);
  setDist(exits, false);

  // 7) 位移 / 变形：FLIP，中途轻微抬升形成弧线
  moving.forEach(m => {
    const { el, f, l, dx, dy } = m;
    const dist = Math.hypot(dx, dy);
    const delay = Math.round(m.t * 100);
    const dur = 460 + Math.min(150, Math.round(dist * 0.12));
    el.style.zIndex = m.resized ? "4" : "1";
    el.style.willChange = "transform";
    const frames = m.resized
      ? [
          { width: f.width + "px", height: f.height + "px", transform: `translate3d(${dx}px,${dy}px,0)` },
          { width: l.width + "px", height: l.height + "px", transform: "translate3d(0,0,0)" }
        ]
      : [
          { transform: `translate3d(${dx}px,${dy}px,0) scale(1)` },
          { transform: `translate3d(${dx * 0.5}px,${dy * 0.5 - Math.min(10, dist * 0.035)}px,0) scale(1.018)`, offset: 0.5 },
          { transform: "translate3d(0,0,0) scale(1)" }
        ];
    if (m.opacity !== undefined && m.opacity < 0.999) {
      frames[0].opacity = m.opacity;
      frames[frames.length - 1].opacity = 1;
    }
    if (m.resized) el.style.overflow = "hidden";
    plPlay(el, frames, { duration: dur, delay, easing: PL_EASE, fill: "backwards" });
  });

  // 8) 进入：自下浮起 + 轻微回弹
  entering.forEach(e => {
    const { el, l } = e;
    const delay = Math.round(e.t * 120);
    const dur = 430 + Math.min(90, Math.round(e.dist * 0.08));
    el.style.willChange = "transform, opacity";
    plPlay(el, [
      { opacity: 0, transform: "translate3d(0,18px,0) scale(.94)" },
      { opacity: 1, transform: "translate3d(0,-2px,0) scale(1.008)", offset: 0.62 },
      { opacity: 1, transform: "translate3d(0,0,0) scale(1)" }
    ], { duration: dur, delay, easing: PL_EASE, fill: "backwards" });
  });

  // 9) 离场：转成绝对定位浮层，在原位缩小淡出，后续卡片滑入新位
  exits.forEach(x => {
    const { id, el, f } = x;
    el.style.position = "absolute";
    el.style.left = (f.left - gridRect.left) + "px";
    el.style.top = (f.top - gridRect.top) + "px";
    el.style.width = f.width + "px";
    el.style.height = f.height + "px";
    el.style.margin = "0";
    el.style.pointerEvents = "none";
    el.style.zIndex = "0";
    el.style.willChange = "transform, opacity";
    plTouched.add(el);
    plGhosts.set(id, { el });
    const delay = Math.round(x.t * 60);
    const op0 = firstOpacity.has(id) ? firstOpacity.get(id) : 1;
    plPlay(el, [
      { opacity: op0, transform: "translate3d(0,0,0) scale(1)" },
      { opacity: 0, transform: "translate3d(0,10px,0) scale(.86)" }
    ], { duration: 270, delay, easing: "cubic-bezier(.45,0,.9,.6)", fill: "backwards" }, () => {
      plGhosts.delete(id);
      plTouched.delete(el);
      el.hidden = true;
      plClearInline(el);
    });
  });

  // 10) 容器高度缓动：下方内容平滑跟进，不瞬移
  if (Math.abs(newH - oldH) > 1) {
    const a = grid.animate([{ height: oldH + "px" }, { height: newH + "px" }], { duration: 520, easing: PL_EASE });
    plTrack(a);
    grid.style.height = newH + "px";
    a.addEventListener("finish", () => { grid.style.height = ""; try { a.cancel(); } catch (e) {} });
  }

  // 11) 语言切换：正文轻微润墨；计数变化：轻脉冲
  if (mode === "lang" && contentChanged) {
    nextSet.forEach(id => {
      const t = plPool.get(id).querySelector(".pc-text");
      if (t) plSoft(t, [{ opacity: 0.25 }, { opacity: 1 }], { duration: 240, easing: PL_EASE });
    });
  }
  if (mode !== "toggle") {
    plSoft(countEl, [{ opacity: 0.35, transform: "translateY(2px)" }, { opacity: 1, transform: "translateY(0)" }], { duration: 220, easing: PL_EASE });
  }
}

function resetPlFilters(origin) {
  plState.q = "";
  plState.category = "all";
  plState.source = "all";
  plState.action = "all";
  plState.openId = null;
  document.getElementById("plSearch").value = "";
  document.getElementById("plSource").value = "all";
  document.getElementById("plAction").value = "all";
  document.querySelectorAll(".pl-filter .chip").forEach(c => {
    c.setAttribute("aria-pressed", c.dataset.v === "all" ? "true" : "false");
  });
  renderPrompts({ origin: origin || null, mode: "filter" });
}

function applyPromptLang(lang, origin) {
  plState.lang = lang === "en" ? "en" : "zh";
  document.querySelectorAll("[data-pllang]").forEach(b => {
    b.setAttribute("aria-pressed", b.dataset.pllang === plState.lang ? "true" : "false");
  });
  renderPrompts({ origin: origin || null, mode: "lang" });
}

document.querySelector(".pl-tools").addEventListener("click", e => {
  const t = e.target instanceof Element ? e.target : null;
  if (!t) return;
  const langBtn = t.closest("[data-pllang]");
  if (langBtn) {
    if (langBtn.dataset.pllang === plState.lang) return;
    try { localStorage.setItem(PL_LANG_KEY, langBtn.dataset.pllang === "en" ? "en" : "zh"); } catch (err) {}
    applyPromptLang(langBtn.dataset.pllang, plCenterOf(langBtn));
    return;
  }
  const chip = t.closest(".chip");
  if (!chip) return;
  const g = chip.dataset.f, v = chip.dataset.v;
  if (g === "category") plState.category = v;
  else if (g === "source") plState.source = v;
  else if (g === "action") plState.action = v;
  chip.parentElement.querySelectorAll(".chip").forEach(c => c.setAttribute("aria-pressed", c === chip ? "true" : "false"));
  renderPrompts({ origin: plCenterOf(chip), mode: "filter" });
});
document.querySelector(".pl-tools").addEventListener("change", e => {
  const t = e.target;
  if (!(t instanceof HTMLSelectElement)) return;
  if (t.id === "plSource") plState.source = t.value;
  else if (t.id === "plAction") plState.action = t.value;
  else return;
  renderPrompts({ origin: plCenterOf(t), mode: "filter" });
});
document.getElementById("plSearch").addEventListener("input", e => {
  plState.q = e.target.value.trim();
  renderPrompts({ origin: plCenterOf(document.querySelector(".pl-search")), mode: "search" });
});
document.getElementById("plClear").addEventListener("click", e => {
  resetPlFilters(plCenterOf(e.currentTarget));
});
document.getElementById("plGrid").addEventListener("click", e => {
  const t = e.target instanceof Element ? e.target : null;
  if (!t) return;
  const reset = t.closest("#plReset");
  if (reset) { resetPlFilters(plCenterOf(reset)); return; }
  const toggle = t.closest(".js-pc-toggle");
  if (toggle) {
    const card = toggle.closest(".pcard");
    if (!card) return;
    const id = card.dataset.id;
    const origin = plCenterOf(toggle);
    plState.openId = plState.openId === id ? null : id;
    renderPrompts({ origin, mode: "toggle" });
    const again = document.querySelector(`.pcard[data-id="${escAttr(id)}"] .js-pc-toggle`);
    if (again) { try { again.focus({ preventScroll: true }); } catch (err) { again.focus(); } }
    return;
  }
  const cp = t.closest(".js-copy-prompt");
  if (cp) {
    const card = cp.closest(".pcard");
    const p = PL_PROMPT.get(card.dataset.id);
    if (p) copyText(plState.lang === "en" ? p.text_en : p.text, cp);
  }
});

/* ---------- 文档阅读器 ---------- */
const DOC_LIB = __DOC_LIB__;
const STATION_LIB = __STATION_LIB__;
const DOCS = __DOCS__;
const SIDEBAR_LIB = DOC_LIB.map(g => ({ label: g.label, items: g.items }));
STATION_LIB.forEach(sg => {
  sg.stations.forEach(st => {
    SIDEBAR_LIB.push({
      label: `第 ${st.num} 站 · ${st.title}`,
      items: st.docs.map(d => ({ p: d.p, l: `${st.num} ${d.l}` })),
    });
  });
});
const DOC_AT = {};
const DOC_ORDER = [];
SIDEBAR_LIB.forEach(g => g.items.forEach(it => {
  if (!Object.prototype.hasOwnProperty.call(DOC_AT, it.p)) {
    DOC_AT[it.p] = { g: g.label, l: it.l, i: DOC_ORDER.length };
    DOC_ORDER.push(it.p);
  }
}));
const DOC_COUNT = DOC_ORDER.length;
const HOME_TITLE = document.title;
const readerEl = document.getElementById("reader");
const rdBack = document.getElementById("rdBack");
const rdMenu = document.getElementById("rdMenu");
const rdCrumb = document.getElementById("rdCrumb");
const rdProgress = document.getElementById("rdProgress");
const rdSearch = document.getElementById("rdSearch");
const rdLib = document.getElementById("rdLib");
const rdMain = document.getElementById("rdMain");
const rdDoc = document.getElementById("rdDoc");
const rdTitle = document.getElementById("rdTitle");
const rdMeta = document.getElementById("rdMeta");
const rdContent = document.getElementById("rdContent");
const rdPager = document.getElementById("rdPager");
const rdToc = document.getElementById("rdToc");
const rdLive = document.getElementById("rdLive");
const fsButtons = Array.from(document.querySelectorAll(".rd-fs button"));
const modeButtons = Array.from(document.querySelectorAll(".rd-mode button"));
const MODE_KEY = "llmas_rd_mode";
const READ_KEY = "llmas_rd_done";
const READ_SET = new Set();
try {
  const savedRead = JSON.parse(localStorage.getItem(READ_KEY) || "[]");
  if (Array.isArray(savedRead)) savedRead.forEach(p => { if (typeof p === "string") READ_SET.add(p); });
} catch (e) {}
function saveReadSet() {
  try { localStorage.setItem(READ_KEY, JSON.stringify(Array.from(READ_SET))); } catch (e) {}
}
function setRdMode(mode, save) {
  const m = mode === "focus" ? "focus" : "evidence";
  if (readerEl) readerEl.dataset.rdmode = m;
  modeButtons.forEach(b => b.setAttribute("aria-pressed", b.dataset.rdmode === m ? "true" : "false"));
  if (save) {
    try { localStorage.setItem(MODE_KEY, m); } catch (e) {}
    if (rdLive) rdLive.textContent = m === "focus" ? "已切换为专注阅读模式（隐藏证据标签与来源注释）" : "已切换为完整证据模式";
  }
}
modeButtons.forEach(b => b.addEventListener("click", () => setRdMode(b.dataset.rdmode, true)));
let initMode = "evidence";
try { initMode = localStorage.getItem(MODE_KEY) || "evidence"; } catch (e) {}
setRdMode(initMode, false);
let currentDoc = null;
function setRdFs(level, save) {
  const lv = FS_LEVELS[level] ? level : "md";
  if (rdDoc) rdDoc.style.setProperty("--rd-fs", FS_LEVELS[lv]);
  if (currentDoc && rdContent) applyCvEstimates(rdContent);
  fsButtons.forEach(b => b.setAttribute("aria-pressed", b.dataset.rdfs === lv ? "true" : "false"));
  if (save) { try { localStorage.setItem(FS_KEY, lv); } catch (e) {} }
}
fsButtons.forEach(b => b.addEventListener("click", () => setRdFs(b.dataset.rdfs, true)));
let initFs = "md";
try { initFs = localStorage.getItem(FS_KEY) || "md"; } catch (e) {}
setRdFs(initFs, false);
const topSearchLabel = document.getElementById("topSearchLabel");
if (topSearchLabel) topSearchLabel.textContent = "全文搜索文档";
let historyPushed = false;
let tocLinks = [];
const DOC_LC = {};

function stripTags(html) {
  const d = document.createElement("div");
  d.innerHTML = html;
  return d.textContent || "";
}
function normPath(p) {
  const parts = [];
  p.split("/").forEach(seg => {
    if (!seg || seg === ".") return;
    if (seg === "..") parts.pop(); else parts.push(seg);
  });
  return parts.join("/");
}
function resolveRel(docPath, href) {
  const clean = href.split("#")[0].split("?")[0];
  if (!clean) return docPath;
  const dir = docPath.indexOf("/") > -1 ? docPath.slice(0, docPath.lastIndexOf("/")) : "";
  return normPath((dir ? dir + "/" : "") + clean);
}
function docHash(p) {
  return "#/doc/" + encodeURIComponent(p);
}
function parseDocHash(h) {
  if (!h || h.indexOf("#/doc/") !== 0) return null;
  try { return decodeURIComponent(h.slice(6)); } catch (e) { return null; }
}

function emphasize(s) {
  s = s.replace(/\*\*(?=\S)([\s\S]*?\S)\*\*/g, "<strong>$1</strong>");
  s = s.replace(/(^|[^*])\*(?=[^\s*])([^*\n]*?[^\s*])\*(?!\*)/g, "$1<em>$2</em>");
  s = s.replace(/(^|[^\w])_(?=\S)([^_\n]*?\S)_(?!\w)/g, "$1<em>$2</em>");
  s = s.replace(/~~(?=\S)([\s\S]*?\S)~~/g, "<del>$1</del>");
  return s;
}

function decorateSourceNote(html) {
  html = html.replace(/[（(](<code>REF:[^<]+<\/code>(?:、\s*<code>REF:[^<]+<\/code>)*)[）)]/g, '<span class="ref-note">（$1）</span>');
  const idx = html.lastIndexOf("来源：");
  if (idx < 0) return html;
  const tailHtml = html.slice(idx);
  const tailText = tailHtml.replace(/<[^>]+>/g, "");
  const rest = tailText.slice(3).replace(/[。；;\s]+$/, "");
  if (rest.length < 4 || rest.length > 60 || rest.indexOf("。") >= 0) return html;
  const trimmedHtml = tailHtml.replace(/([。；\s]+)$/, "");
  const punct = tailHtml.slice(trimmedHtml.length);
  return html.slice(0, idx) + '<span class="src-note">' + trimmedHtml + "</span>" + punct;
}

function decorateLegend(root) {
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      return (node.nodeValue || "").indexOf("｜证据标签：") >= 0 ? NodeFilter.FILTER_ACCEPT : NodeFilter.FILTER_SKIP;
    }
  });
  const nodes = [];
  let n;
  while ((n = walker.nextNode())) nodes.push(n);
  nodes.forEach(node => {
    const val = node.nodeValue;
    const idx = val.indexOf("｜证据标签：");
    const frag = document.createDocumentFragment();
    frag.appendChild(document.createTextNode(val.slice(0, idx)));
    const sp = document.createElement("span");
    sp.className = "ev-legend";
    sp.textContent = val.slice(idx);
    frag.appendChild(sp);
    if (node.parentNode) node.parentNode.replaceChild(frag, node);
  });
}

const EV_TAG_RE = /【(文|推|验|缺)】/;
function decorateEvidence(root) {
  if (!root || typeof document.createTreeWalker !== "function") return;
  decorateLegend(root);
  const skipSel = "code,pre,a,td,th,table,.table-wrap,script,style,.src-note,.ref-note,.ev-legend";
  const walker = document.createTreeWalker(root, NodeFilter.SHOW_TEXT, {
    acceptNode(node) {
      const v = node.nodeValue || "";
      if (!EV_TAG_RE.test(v)) return NodeFilter.FILTER_SKIP;
      const el = node.parentElement;
      if (!el || el.closest(skipSel)) return NodeFilter.FILTER_REJECT;
      return NodeFilter.FILTER_ACCEPT;
    }
  });
  const nodes = [];
  let n;
  while ((n = walker.nextNode())) nodes.push(n);
  const splitRe = /(【(?:文|推|验|缺)】)/g;
  nodes.forEach(node => {
    const frag = document.createDocumentFragment();
    node.nodeValue.split(splitRe).forEach(part => {
      if (!part) return;
      if (EV_TAG_RE.test(part)) {
        const sp = document.createElement("span");
        sp.className = "ev-tag";
        sp.textContent = part;
        frag.appendChild(sp);
      } else {
        frag.appendChild(document.createTextNode(part));
      }
    });
    if (node.parentNode) node.parentNode.replaceChild(frag, node);
  });
}

function extractCodeSpans(src, hold) {
  let out = "";
  let i = 0;
  while (i < src.length) {
    const ch = src[i];
    if (ch === "`") {
      let j = i;
      while (j < src.length && src[j] === "`") j++;
      const ticks = j - i;
      let k = j, close = -1;
      while (k < src.length) {
        if (src[k] === "`") {
          let m = k;
          while (m < src.length && src[m] === "`") m++;
          if (m - k === ticks) { close = k; break; }
          k = m;
        } else k++;
      }
      if (close > -1) {
        let code = src.slice(j, close).replace(/\n/g, " ");
        if (code.length > 1 && code[0] === " " && code[code.length - 1] === " " && /[^ ]/.test(code)) code = code.slice(1, -1);
        out += hold("<code>" + escHtml(code) + "</code>");
        i = close + ticks;
        continue;
      }
    }
    out += ch;
    i++;
  }
  return out;
}

function renderLink(ctx, labelHtml, url) {
  if (/^https?:\/\//i.test(url)) return `<a href="${escAttr(url)}" target="_blank" rel="noopener noreferrer">${labelHtml}</a>`;
  if (url.charAt(0) === "#") return `<a href="${escAttr(url)}">${labelHtml}</a>`;
  if (/^(mailto:|file:)/i.test(url)) return `<a href="${escAttr(url)}">${labelHtml}</a>`;
  const path = resolveRel(ctx.docPath, url);
  if (Object.prototype.hasOwnProperty.call(DOCS, path)) {
    return `<a href="${docHash(path)}" data-doc="${escAttr(path)}">${labelHtml}</a>`;
  }
  const rawHash = url.indexOf("#") >= 0 ? url.slice(url.indexOf("#")) : "";
  return `<a href="${escAttr(ghRepoHref(path + rawHash))}" target="_blank" rel="noopener noreferrer" title="在 GitHub 查看该文件">${labelHtml} ↗</a>`;
}

function makeInline(ctx) {
  return function inline(src) {
    const store = [];
    const hold = html => { store.push(html); return "\u0000" + (store.length - 1) + "\u0000"; };
    let s = extractCodeSpans(src, hold);
    s = escHtml(s);
    s = s.replace(/!\[([^\]]*)\]\(([^)\s]+)\)/g, (m, alt, url) => {
      if (/^https?:\/\//i.test(url)) {
        let label = alt;
        try { label = decodeURIComponent(alt); } catch (e) { label = alt; }
        label = String(label || "").replace(/\s+/g, " ").trim() || "外部图片";
        return hold(`<span class="ext-badge">${escHtml(label)}</span>`);
      }
      return hold(`<img src="${escAttr(encodeURI(resolveRel(ctx.docPath, url)))}" alt="${escAttr(alt)}" loading="lazy">`);
    });
    s = s.replace(/\[([^\]]+)\]\(([^)\s]+)(?:\s+"[^"]*")?\)/g, (m, label, url) => hold(renderLink(ctx, emphasize(label), url.replace(/&amp;/g, "&"))));
    s = s.replace(/&lt;((?:https?:\/\/|mailto:)[^\s&]+)&gt;/g, (m, url) => hold(renderLink(ctx, escHtml(url), url)));
    s = s.replace(/https?:\/\/[^\s<>"'`）】，。；、]+/g, url => {
      let tail = "";
      const mm = url.match(/[),.;:!?]+$/);
      if (mm) { tail = mm[0]; url = url.slice(0, -tail.length); }
      return hold(renderLink(ctx, escHtml(url.replace(/&amp;/g, "&")), url.replace(/&amp;/g, "&"))) + tail;
    });
    s = emphasize(s);
    let guard = 0;
    while (s.indexOf("\u0000") > -1 && guard++ < 8) {
      s = s.replace(/\u0000(\d+)\u0000/g, (m, n) => store[+n] != null ? store[+n] : "");
    }
    return s;
  };
}

const LIST_RE = /^(\s*)([-*+]|\d+[.)])\s+(.*)$/;
const FENCE_RE = /^\s{0,3}(```+|~~~+)\s*([^\s`]*)/;
const HEAD_RE = /^(#{1,6})\s+(.*?)\s*#*\s*$/;
const HR_RE = /^\s{0,3}([-*_])(\s*\1){2,}\s*$/;

function splitRow(line) {
  let s = line.trim();
  if (s.charAt(0) === "|") s = s.slice(1);
  if (s.charAt(s.length - 1) === "|") s = s.slice(0, -1);
  const cells = [];
  let cur = "";
  let inCode = false;
  for (let i = 0; i < s.length; i++) {
    const ch = s[i];
    if (ch === "\\" && s[i + 1] === "|") { cur += "|"; i++; continue; }
    if (ch === "`") { inCode = !inCode; cur += ch; continue; }
    if (ch === "|" && !inCode) { cells.push(cur.trim()); cur = ""; continue; }
    cur += ch;
  }
  cells.push(cur.trim());
  return cells;
}

function isTableStart(lines, i) {
  if (i + 1 >= lines.length) return false;
  const a = lines[i], b = lines[i + 1];
  if (a.indexOf("|") < 0 || b.indexOf("|") < 0 || b.indexOf("-") < 0) return false;
  const cells = splitRow(b);
  return cells.length > 0 && cells.every(c => /^:?-{1,}:?$/.test(c));
}

function isBlockStart(lines, i) {
  const ln = lines[i];
  return FENCE_RE.test(ln) || HEAD_RE.test(ln) || HR_RE.test(ln) || /^\s{0,3}>/.test(ln) || /^\s*<!--/.test(ln) || LIST_RE.test(ln) || isTableStart(lines, i);
}

function parseTable(lines, start, ctx) {
  const header = splitRow(lines[start]);
  const align = splitRow(lines[start + 1]).map(c => c.charAt(0) === ":" && c.charAt(c.length - 1) === ":" ? "center" : c.charAt(c.length - 1) === ":" ? "right" : "");
  let j = start + 2;
  const rows = [];
  while (j < lines.length) {
    const ln = lines[j];
    if (!ln.trim() || ln.indexOf("|") < 0) break;
    if (/^\s{0,3}>/.test(ln) || FENCE_RE.test(ln) || HEAD_RE.test(ln) || LIST_RE.test(ln)) break;
    rows.push(splitRow(ln));
    j++;
  }
  const cols = header.length;
  const cell = (tag, txt, k) => {
    const st = align[k] ? ` style="text-align:${align[k]}"` : "";
    return `<${tag}${st}>${txt === undefined ? "" : ctx.inline(txt)}</${tag}>`;
  };
  const thead = "<thead><tr>" + header.map((h, k) => cell("th", h, k)).join("") + "</tr></thead>";
  const tbody = rows.map(r => "<tr>" + Array.from({ length: cols }, (_, k) => cell("td", r[k], k)).join("") + "</tr>").join("");
  return [`<div class="table-wrap" tabindex="0" role="region" aria-label="表格">${`<table>${thead}<tbody>${tbody}</tbody></table>`}</div>`, j];
}

function parseList(lines, start, ctx) {
  const first = lines[start].match(LIST_RE);
  const baseIndent = first[1].length;
  const ordered = /\d/.test(first[2]);
  const startNum = ordered ? parseInt(first[2], 10) : 1;
  const items = [];
  const n = lines.length;
  let i = start;
  while (i < n) {
    const m = lines[i].match(LIST_RE);
    if (!m || m[1].length !== baseIndent || /\d/.test(m[2]) !== ordered) break;
    const contentIndent = baseIndent + m[2].length + 1;
    const itemLines = [m[3]];
    i++;
    while (i < n) {
      const ln = lines[i];
      if (!ln.trim()) {
        let k = i;
        while (k < n && !lines[k].trim()) k++;
        if (k >= n) break;
        const nxt = lines[k];
        const nIndent = nxt.match(/^\s*/)[0].length;
        if (LIST_RE.test(nxt) && nIndent === baseIndent) { i = k; break; }
        if (nIndent > baseIndent) { itemLines.push(""); i = k; continue; }
        break;
      }
      const nm = ln.match(LIST_RE);
      const ind = ln.match(/^\s*/)[0].length;
      if (ind <= baseIndent) break;
      if (nm && ind <= baseIndent) break;
      itemLines.push(ln.slice(Math.min(ind, contentIndent)));
      i++;
    }
    items.push(itemLines);
  }
  const tag = ordered ? "ol" : "ul";
  const attr = ordered && startNum !== 1 ? ` start="${startNum}"` : "";
  const body = items.map(itemLines => {
    let inner = renderBlocks(itemLines, ctx).trim();
    const pm = inner.match(/^<p>([\s\S]*?)<\/p>(\n?)([\s\S]*)$/);
    if (pm && !pm[1].includes("<p>")) inner = pm[1] + (pm[3] ? "\n" + pm[3] : "");
    return `<li>${inner}</li>`;
  }).join("");
  return [`<${tag}${attr}>${body}</${tag}>`, i];
}

function renderBlocks(lines, ctx) {
  const out = [];
  const n = lines.length;
  let i = 0;
  while (i < n) {
    const line = lines[i];
    if (!line.trim()) { i++; continue; }

    if (/^\s*<!--/.test(line)) {
      const vm = line.match(/^\s*<!--\s*volatile:start\b([\s\S]*?)-->\s*$/);
      if (vm) {
        let j = i + 1, end = -1;
        while (j < n) {
          if (/^\s*<!--\s*volatile:end\s*-->\s*$/.test(lines[j])) { end = j; break; }
          j++;
        }
        if (end > -1) {
          const attrs = vm[1];
          const id = (attrs.match(/\bid="?([^\s"]+)"?/) || [])[1] || "";
          const am = attrs.match(/\banchor=(?:"([^"]*)"|([^\s]+))/);
          const anchor = am ? (am[1] !== undefined ? am[1] : am[2]) : "";
          const inner = renderBlocks(lines.slice(i + 1, end), ctx);
          const tag = ["易变", id, anchor].filter(Boolean).join(" · ");
          out.push(`<aside class="vol" data-id="${escAttr(id)}"><p class="vol-tag">${escHtml(tag)}</p>${inner}</aside>`);
          i = end + 1;
          continue;
        }
      }
      let j = i;
      while (j < n && lines[j].indexOf("-->") < 0) j++;
      i = j + 1;
      continue;
    }

    const dm = line.match(/^\s*<details\b[^>]*>\s*$/i);
    if (dm) {
      let j = i + 1, end = -1;
      while (j < n) {
        if (/^\s*<\/details>\s*$/i.test(lines[j])) { end = j; break; }
        j++;
      }
      if (end > -1) {
        let body = lines.slice(i + 1, end).join("\n");
        let summaryText = "展开查看";
        const sm = body.match(/<summary>([\s\S]*?)<\/summary>/i);
        if (sm) {
          summaryText = sm[1].replace(/<[^>]+>/g, "").trim() || summaryText;
          body = body.replace(sm[0], "");
        }
        const inner = renderBlocks(body.replace(/^\n+|\n+$/g, "").split("\n"), ctx);
        out.push(`<details class="md-details"><summary>${ctx.inline(summaryText)}</summary><div class="md-details-body">${inner}</div></details>`);
        i = end + 1;
        continue;
      }
    }

    const fm = line.match(FENCE_RE);
    if (fm) {
      const fc = fm[1].charAt(0);
      const fl = fm[1].length;
      const lang = (fm[2] || "").toLowerCase();
      const closeRe = new RegExp("^\\s{0,3}" + (fc === "`" ? "`" : "~") + "{" + fl + ",}\\s*$");
      let j = i + 1;
      const buf = [];
      while (j < n && !closeRe.test(lines[j])) { buf.push(lines[j]); j++; }
      out.push(`<div class="codeblock" data-lang="${escAttr(lang)}"><div class="code-head"><span>${escHtml(lang || "text")}</span><button type="button" class="copy-btn">复制</button></div><pre tabindex="0" aria-label="代码块"><code>${escHtml(buf.join("\n"))}</code></pre></div>`);
      i = Math.min(j + 1, n);
      continue;
    }

    const hm = line.match(HEAD_RE);
    if (hm) {
      const level = hm[1].length;
      const id = "h" + (ctx.hCount++);
      const inner = ctx.inline(hm[2].trim());
      if (level >= 2 && level <= 3) ctx.toc.push({ level, id, text: stripTags(inner).replace(/\s+/g, " ").trim() });
      out.push(`<h${level} id="${id}">${inner}</h${level}>`);
      i++;
      continue;
    }

    if (HR_RE.test(line)) { out.push("<hr>"); i++; continue; }

    if (/^\s{0,3}>/.test(line)) {
      let j = i;
      const buf = [];
      while (j < n) {
        if (/^\s{0,3}>/.test(lines[j])) { buf.push(lines[j].replace(/^\s{0,3}>\s?/, "")); j++; }
        else if (!lines[j].trim()) {
          let k = j + 1;
          while (k < n && !lines[k].trim()) k++;
          if (k < n && /^\s{0,3}>/.test(lines[k])) { buf.push(""); j++; }
          else break;
        } else break;
      }
      while (buf.length && !buf[buf.length - 1].trim()) buf.pop();
      out.push(`<blockquote>${renderBlocks(buf, ctx)}</blockquote>`);
      i = j;
      continue;
    }

    if (isTableStart(lines, i)) {
      const res = parseTable(lines, i, ctx);
      out.push(res[0]);
      i = res[1];
      continue;
    }

    if (LIST_RE.test(line)) {
      const res = parseList(lines, i, ctx);
      out.push(res[0]);
      i = res[1];
      continue;
    }

    let j = i;
    const buf = [];
    while (j < n) {
      const ln = lines[j];
      if (!ln.trim()) break;
      if (j > i && isBlockStart(lines, j)) break;
      buf.push(decorateSourceNote(ctx.inline(ln.trim())));
      j++;
    }
    out.push(`<p>${buf.join("<br>")}</p>`);
    i = j;
  }
  return out.join("\n");
}

function renderLib() {
  rdLib.innerHTML = SIDEBAR_LIB.map(g =>
    `<div class="rd-group"><p class="rd-group-title">${escHtml(g.label)}</p>` +
    g.items.map(it => `<button type="button" class="rd-item${it.p === currentDoc ? " active" : ""}${READ_SET.has(it.p) ? " is-read" : ""}" data-doc="${escAttr(it.p)}"${it.p === currentDoc ? ' aria-current="page"' : ""}>${escHtml(it.l)}</button>`).join("") +
    `</div>`
  ).join("");
}
function updateActiveSide() {
  rdLib.querySelectorAll(".rd-item").forEach(b => {
    const on = b.dataset.doc === currentDoc;
    b.classList.toggle("active", on);
    b.classList.toggle("is-read", READ_SET.has(b.dataset.doc));
    if (on) b.setAttribute("aria-current", "page");
    else b.removeAttribute("aria-current");
  });
  const act = rdLib.querySelector(".rd-item.active");
  if (!act) return;
  const lr = rdLib.getBoundingClientRect(), ar = act.getBoundingClientRect();
  if (ar.top < lr.top) rdLib.scrollTop -= (lr.top - ar.top) + 36;
  else if (ar.bottom > lr.bottom) rdLib.scrollTop += (ar.bottom - lr.bottom) + 36;
}

function docLower(p) {
  if (DOC_LC[p] == null) DOC_LC[p] = DOCS[p].toLowerCase();
  return DOC_LC[p];
}
function markQuery(text, q) {
  const e = escHtml(text);
  const qe = escHtml(q).replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
  try { return e.replace(new RegExp(qe, "gi"), m => `<mark>${m}</mark>`); } catch (err) { return e; }
}
function snippet(text, pos, len, q) {
  const s = text.lastIndexOf("\n", pos) + 1;
  let e = text.indexOf("\n", pos + len);
  if (e < 0) e = text.length;
  let line = text.slice(s, e);
  if (line.length > 120) {
    const rel = pos - s;
    let a = Math.max(0, rel - 46);
    const b = Math.min(line.length, a + 120);
    if (b - a < 120) a = Math.max(0, b - 120);
    line = (a > 0 ? "…" : "") + line.slice(a, b) + (b < line.length ? "…" : "");
  }
  return markQuery(line, q);
}
function runSearch() {
  const q = rdSearch.value.trim();
  if (!q) { renderLib(); updateActiveSide(); rdLive.textContent = ""; return; }
  rdLib.scrollTop = 0;
  const ql = q.toLowerCase();
  const results = [];
  DOC_ORDER.forEach(p => {
    const text = DOCS[p], low = docLower(p);
    let pos = low.indexOf(ql);
    if (pos < 0) return;
    const at = DOC_AT[p];
    const titleHit = (at.l + " " + at.g + " " + p).toLowerCase().indexOf(ql) > -1;
    const snips = [];
    let count = 0;
    while (pos > -1) {
      count++;
      if (snips.length < 2) snips.push(snippet(text, pos, ql.length, q));
      pos = low.indexOf(ql, pos + ql.length);
    }
    results.push({ p, at, count, snips, score: count + (titleHit ? 1000 : 0) });
  });
  results.sort((a, b) => b.score - a.score);
  if (!results.length) {
    rdLib.innerHTML = `<div class="rd-hits"><p class="rd-hits-sum">没有匹配"${escHtml(q)}"的文档</p></div>`;
    rdLive.textContent = `没有匹配"${q}"的文档`;
    return;
  }
  const total = results.reduce((s, r) => s + r.count, 0);
  const top = results.slice(0, 40);
  rdLive.textContent = `${results.length} 份文档，${total} 处匹配`;
  rdLib.innerHTML = `<div class="rd-hits"><p class="rd-hits-sum">${results.length} 份文档 · ${total} 处匹配</p>` +
    top.map(r => `<button type="button" class="rd-hit" data-doc="${escAttr(r.p)}"><b>${escHtml(r.at.l)}</b><small>${escHtml(r.at.g)}</small>${r.snips.map(s => `<p>${s}</p>`).join("")}</button>`).join("") +
    `</div>`;
}

function cvStats(el) {
  const txt = el.textContent || "";
  let cjk = 0;
  for (let i = 0; i < txt.length; i++) {
    const c = txt.charCodeAt(i);
    if (c >= 0x4e00 && c <= 0x9fff) cjk++;
  }
  return { chars: txt.length, cjk };
}
function applyCvEstimates(root) {
  if (!root || !root.children) return;
  const rc = getComputedStyle(root);
  const fs = parseFloat(rc.fontSize) || 16;
  const lh = parseFloat(rc.lineHeight) || fs * 1.92;
  const W = root.clientWidth || 740;
  for (const el of Array.from(root.children)) {
    const tag = el.tagName;
    let h = 0;
    if (tag === "H2") h = 20 + 1 + fs * 1.3125 * 1.4;
    else if (tag === "H3") h = fs * 1.0625 * 1.5;
    else if (tag === "H4" || tag === "H5" || tag === "H6") h = 15 * 1.92;
    else if (tag === "HR") h = 1;
    else if (tag === "DETAILS") h = el.open ? 120 : 49.9;
    else if (tag === "DIV" && el.classList.contains("codeblock")) {
      h = 52 + ((el.textContent.match(/\n/g) || []).length + 1) * 21.9;
    } else if (tag === "DIV" && el.classList.contains("table-wrap")) {
      const s = cvStats(el);
      const tr = el.querySelectorAll("tr").length || 1;
      h = tr * 46 + Math.ceil((s.cjk * 13 + (s.chars - s.cjk) * 6.5) / W) * 25;
    } else if (tag === "UL" || tag === "OL") {
      const s = cvStats(el);
      const li = Math.max(1, el.querySelectorAll(":scope > li").length);
      const lines = Math.max(1, Math.ceil((s.cjk * fs + (s.chars - s.cjk) * fs * 0.52) / (W - fs * 1.45)));
      h = (lines + li * 0.35) * lh + li * 12 + 18;
    } else if (tag === "BLOCKQUOTE" || tag === "ASIDE") {
      const s = cvStats(el);
      h = 40 + Math.max(1, Math.ceil((s.cjk * fs + (s.chars - s.cjk) * fs * 0.52) / (W - 40))) * lh;
    } else if (tag === "P") {
      const s = cvStats(el);
      h = Math.max(1, Math.ceil((s.cjk * fs + (s.chars - s.cjk) * fs * 0.52) / W)) * lh;
    } else if (tag === "IMG") h = 300;
    else {
      const s = cvStats(el);
      h = Math.max(1, Math.ceil((s.cjk * fs + (s.chars - s.cjk) * fs * 0.52) / W)) * lh + 16;
    }
    el.style.setProperty("--cvh", Math.round(h * 10) / 10 + "px");
  }
}
function scrollToHeading(id) {
  const el = document.getElementById(id);
  if (!el) return;
  rdContent.classList.add("cv-force");
  const y = el.getBoundingClientRect().top - rdMain.getBoundingClientRect().top + rdMain.scrollTop - 26;
  rdMain.scrollTo({ top: Math.max(0, y), behavior: "smooth" });
}
let currentMins = 1;
function updateScrollUi() {
  const max = rdMain.scrollHeight - rdMain.clientHeight;
  const ratio = max > 0 ? Math.min(1, rdMain.scrollTop / max) : 1;
  rdProgress.style.transform = "scaleX(" + ratio.toFixed(4) + ")";
  const remEl = document.getElementById("rdRem");
  if (remEl && currentDoc) {
    if (ratio >= 0.88 || READ_SET.has(currentDoc)) {
      if (!READ_SET.has(currentDoc)) {
        READ_SET.add(currentDoc);
        saveReadSet();
        const sideBtn = rdLib.querySelector(`.rd-item[data-doc="${CSS.escape(currentDoc)}"]`);
        if (sideBtn) sideBtn.classList.add("is-read");
      }
      remEl.textContent = "已读完 ✓";
    } else {
      const left = Math.max(1, Math.ceil(currentMins * (1 - ratio)));
      remEl.textContent = `还剩约 ${left} 分钟`;
    }
  }
  if (!tocLinks.length) return;
  const line = rdMain.getBoundingClientRect().top + 110;
  let act = tocLinks[0];
  tocLinks.forEach(a => {
    const el = document.getElementById(a.dataset.h);
    if (el && el.getBoundingClientRect().top <= line) act = a;
  });
  tocLinks.forEach(a => { const on = a === act; a.classList.toggle("active", on); if (on) a.setAttribute("aria-current", "location"); else a.removeAttribute("aria-current"); });
}

function renderArticle(path) {
  const raw = DOCS[path];
  const at = DOC_AT[path];
  let title = at.l;
  let body = raw;
  const tm = raw.match(/^#\s+(.+?)\s*#*\s*$/m);
  if (tm) {
    title = tm[1].trim();
    body = raw.slice(0, tm.index) + raw.slice(tm.index + tm[0].length);
  }
  const ctx = { docPath: path, hCount: 0, toc: [] };
  ctx.inline = makeInline(ctx);
  const html = renderBlocks(body.replace(/\r\n?/g, "\n").split("\n"), ctx);

  rdCrumb.innerHTML = `<b>${escHtml(at.g)}</b><i>/</i><span>${escHtml(at.l)}</span>`;
  rdTitle.textContent = title;
  const chars = raw.replace(/\s/g, "").length;
  const mins = Math.max(1, Math.round(chars / 450));
  currentMins = mins;
  rdMeta.innerHTML = `<span>${chars} 字</span><span class="rd-rem" id="rdRem">${READ_SET.has(path) ? "已读完 ✓" : "还剩约 " + mins + " 分钟"}</span><span>作者 池鱼cy</span><a class="rd-gh" href="${escAttr(ghRepoHref(path))}" target="_blank" rel="noopener noreferrer">GitHub 原文 ↗</a><a class="rd-gh" href="${REPO_URL}/issues/new?template=content_or_bug.yml" target="_blank" rel="noopener noreferrer">提勘误 ↗</a>`;
  rdContent.classList.remove("cv-force");
  rdContent.innerHTML = html;
  applyCvEstimates(rdContent);
  decorateEvidence(rdContent);

  if (ctx.toc.length) {
    rdDoc.classList.remove("no-toc");
    rdToc.innerHTML = `<p class="rd-toc-title">目录</p>` + ctx.toc.map(t => `<a href="#${t.id}" data-h="${t.id}" class="${t.level === 3 ? "lv3" : "lv2"}">${escHtml(t.text)}</a>`).join("");
  } else {
    rdDoc.classList.add("no-toc");
    rdToc.innerHTML = "";
  }
  tocLinks = Array.from(rdToc.querySelectorAll("a[data-h]"));

  const idx = at.i;
  const prev = DOC_ORDER[(idx - 1 + DOC_COUNT) % DOC_COUNT];
  const next = DOC_ORDER[(idx + 1) % DOC_COUNT];
  rdPager.innerHTML = `<button type="button" class="rd-page prev" data-doc="${escAttr(prev)}"><small>上一份</small><span>${escHtml(DOC_AT[prev].g)} / ${escHtml(DOC_AT[prev].l)}</span></button><button type="button" class="rd-page next" data-doc="${escAttr(next)}"><small>下一份</small><span>${escHtml(DOC_AT[next].g)} / ${escHtml(DOC_AT[next].l)}</span></button>`;

  document.title = title + " · LLM Agent Big Study";
  rdMain.scrollTop = 0;
  updateScrollUi();
}

const pageChrome = () => [document.querySelector(".side"), document.querySelector(".topbar"), document.getElementById("main"), document.querySelector("footer")].filter(Boolean);
let lastFocus = null;

function showDoc(path) {
  if (!Object.prototype.hasOwnProperty.call(DOCS, path)) return;
  if (!readerEl.classList.contains("open")) {
    lastFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    pageChrome().forEach(el => { el.inert = true; });
    document.body.classList.remove("nav-open");
  }
  currentDoc = path;
  document.body.classList.add("reading");
  readerEl.classList.add("open");
  readerEl.classList.remove("side-open");
  rdMenu.setAttribute("aria-expanded", "false");
  renderArticle(path);
  updateActiveSide();
  rdMain.focus({ preventScroll: true });
  updateScrollUi();
}

function hideReader() {
  if (!readerEl.classList.contains("open")) return;
  readerEl.classList.remove("open", "side-open");
  rdMenu.setAttribute("aria-expanded", "false");
  document.body.classList.remove("reading");
  pageChrome().forEach(el => { el.inert = false; });
  currentDoc = null;
  document.title = HOME_TITLE;
  historyPushed = false;
  if (lastFocus && document.contains(lastFocus)) { try { lastFocus.focus({ preventScroll: true }); } catch (e) {} }
  lastFocus = null;
}

function switchDoc(path) {
  if (!Object.prototype.hasOwnProperty.call(DOCS, path)) return;
  try { history.replaceState(null, "", docHash(path)); } catch (e) { location.replace(docHash(path)); return; }
  showDoc(path);
}

function backHome() {
  if (historyPushed) { history.back(); return; }
  try { history.replaceState(null, "", location.pathname + location.search); } catch (e) { try { location.hash = ""; } catch (e2) {} }
  hideReader();
}

function openDocSearch(q) {
  if (!readerEl.classList.contains("open")) {
    historyPushed = false;
    switchDoc("README.md");
  }
  if (typeof q === "string" && q) {
    rdSearch.value = q;
    runSearch();
  } else if (rdSearch.value.trim()) {
    runSearch();
  }
  try { rdSearch.focus({ preventScroll: true }); } catch (e) {}
}

function copyText(text, btn) {
  const orig = btn.dataset.copyOrig || btn.textContent;
  btn.dataset.copyOrig = orig;
  clearTimeout(btn._copyTimer);
  const done = () => {
    btn.textContent = "已复制";
    btn.classList.remove("is-copied");
    void btn.offsetWidth;
    btn.classList.add("is-copied");
    clearTimeout(btn._copyTimer);
    btn._copyTimer = setTimeout(() => { btn.textContent = btn.dataset.copyOrig || orig; btn.classList.remove("is-copied"); }, 1400);
  };
  const fallback = () => {
    const ta = document.createElement("textarea");
    ta.value = text;
    ta.setAttribute("readonly", "");
    ta.style.position = "fixed";
    ta.style.top = "-1000px";
    document.body.appendChild(ta);
    ta.select();
    try { document.execCommand("copy"); done(); } catch (e) {}
    ta.remove();
  };
  if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(text).then(done).catch(fallback);
  else fallback();
}

/* ---------- 移动端目录抽屉 + 桌面侧栏折叠 ---------- */
const menuBtn = document.getElementById("menuBtn");
const sideToggle = document.getElementById("sideToggle");
const sideScrim = document.getElementById("sideScrim");
const SIDE_KEY = "llm-agent-big-study-side";
function setNavOpen(open) {
  document.body.classList.toggle("nav-open", open);
  if (menuBtn) menuBtn.setAttribute("aria-expanded", open ? "true" : "false");
}
function setSideCollapsed(collapsed, save) {
  document.body.classList.toggle("side-collapsed", collapsed);
  if (sideToggle) sideToggle.setAttribute("aria-expanded", collapsed ? "false" : "true");
  if (save) { try { localStorage.setItem(SIDE_KEY, collapsed ? "1" : "0"); } catch (e) {} }
}
if (menuBtn) menuBtn.addEventListener("click", () => setNavOpen(!document.body.classList.contains("nav-open")));
if (sideToggle) sideToggle.addEventListener("click", () => setSideCollapsed(!document.body.classList.contains("side-collapsed"), true));
try { if (localStorage.getItem(SIDE_KEY) === "1") setSideCollapsed(true, false); } catch (e) {}
if (sideScrim) sideScrim.addEventListener("click", () => setNavOpen(false));
document.querySelectorAll(".side a").forEach(a => a.addEventListener("click", () => setNavOpen(false)));

/* ---------- 全局点击与快捷键 ---------- */
document.addEventListener("click", e => {
  const t = e.target instanceof Element ? e.target : null;
  if (!t) return;

  const showGraphBtn = t.closest("[data-show-in-graph]");
  if (showGraphBtn) {
    const targetId = showGraphBtn.dataset.showInGraph;
    setConceptView("dag");
    stopFlow();
    pinned = targetId;
    showNode(targetId);
    requestAnimationFrame(() => { if (targetId && NODE_BY_ID[targetId]) scrollDagToNode(targetId); });
    return;
  }

  const jumpBtn = t.closest("[data-jump]");
  if (jumpBtn) {
    const targetId = jumpBtn.dataset.jump;
    if (targetId && NODE_BY_ID[targetId]) {
      stopFlow();
      pinned = targetId;
      showNode(targetId);
      if (cgView === "dag") scrollDagToNode(targetId);
      else {
        const card = conceptMatrix ? conceptMatrix.querySelector(`.cnode[data-id="${targetId}"]`) : null;
        if (card && !card.hidden) card.scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth", block: "nearest" });
      }
    }
    return;
  }
  if (t.closest("[data-unpin]")) {
    pinned = null;
    showNode(null);
    return;
  }

  const copyBtn = t.closest(".copy-btn");
  if (copyBtn) {
    const code = copyBtn.closest(".codeblock").querySelector("code");
    copyText(code ? code.textContent : "", copyBtn);
    return;
  }
  if (t.closest("#rdBack")) { backHome(); return; }
  if (t.closest("#rdMenu")) { const open = readerEl.classList.toggle("side-open"); rdMenu.setAttribute("aria-expanded", open ? "true" : "false"); return; }
  if (t.closest("#rdScrim")) { readerEl.classList.remove("side-open"); rdMenu.setAttribute("aria-expanded", "false"); return; }
  if (t.closest("#topSearch")) { vibeOpenPalette(); return; }

  const tocA = t.closest("a[data-h]");
  if (tocA) { e.preventDefault(); scrollToHeading(tocA.dataset.h); return; }

  const docEl = t.closest("[data-doc]");
  if (docEl) {
    e.preventDefault();
    const p = docEl.dataset.doc;
    if (rdSearch.value.trim()) { rdSearch.value = ""; renderLib(); }
    switchDoc(p);
    return;
  }

  const a = t.closest("a[href]");
  if (!a) return;
  if (e.metaKey || e.ctrlKey || e.shiftKey || e.altKey || e.button !== 0) return;
  if (a.closest(".rd-bar") || a.classList.contains("top-gh") || a.classList.contains("side-gh") || a.classList.contains("gh-btn")) return;
  const href = a.getAttribute("href") || "";
  if (a.closest("#rdContent")) {
    if (href.charAt(0) === "#") { e.preventDefault(); scrollToHeading(href.slice(1)); }
    return;
  }
  if (/^([a-z][a-z0-9+.-]*:|\/\/|#)/i.test(href)) return;
  const localClean = href.split("#")[0].split("?")[0];
  if (localClean && !/\.md$/i.test(localClean) && !/\.html?$/i.test(localClean)) {
    if (/\.html?$/i.test(localClean)) return;
    e.preventDefault();
    window.open(ghRepoHref(localClean), "_blank", "noopener");
    return;
  }
  const clean = href.split("#")[0].split("?")[0];
  if (!/\.md$/i.test(clean)) return;
  let path;
  try { path = normPath(decodeURIComponent(clean)); } catch (err) { return; }
  if (Object.prototype.hasOwnProperty.call(DOCS, path)) {
    e.preventDefault();
    location.hash = docHash(path);
  }
});

window.addEventListener("hashchange", () => {
  const p = parseDocHash(location.hash);
  if (p && Object.prototype.hasOwnProperty.call(DOCS, p)) {
    if (!readerEl.classList.contains("open")) historyPushed = true;
    showDoc(p);
  } else {
    hideReader();
  }
});

document.addEventListener("keydown", e => {
  const tag = (document.activeElement && document.activeElement.tagName) || "";
  if (conceptListDialog && conceptListDialog.open) {
    if (e.key === "/" && !/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) {
      e.preventDefault();
      const ls = document.getElementById("cgListSearch");
      if (ls) ls.focus();
    }
    return;
  }
  if ((e.ctrlKey || e.metaKey) && !e.altKey && (e.key || "").toLowerCase() === "k") {
    e.preventDefault();
    vibeTogglePalette();
    return;
  }
  if (document.body.classList.contains("pal-open")) {
    if (e.key === "Escape") { e.preventDefault(); vibeTogglePalette(false); }
    return;
  }
  if (document.body.classList.contains("lb-open")) {
    if (e.key === "Escape") { e.preventDefault(); vibeCloseLightbox(); }
    return;
  }
  if (!readerEl.classList.contains("open")) {
    if (e.key === "/" && !/^(INPUT|TEXTAREA|SELECT)$/.test(tag)) {
      e.preventDefault();
      vibeOpenPalette();
    }
    return;
  }
  if (e.key === "Escape") {
    if (document.activeElement === rdSearch && rdSearch.value) { rdSearch.value = ""; runSearch(); }
    else if (readerEl.classList.contains("side-open")) { readerEl.classList.remove("side-open"); rdMenu.setAttribute("aria-expanded", "false"); }
    else backHome();
    return;
  }
  if (e.key === "/" && !/^(INPUT|TEXTAREA)$/.test(tag)) {
    e.preventDefault();
    rdSearch.focus();
  }
});

rdSearch.addEventListener("input", runSearch);
rdSearch.addEventListener("keydown", e => {
  if (e.key === "Enter") {
    const first = rdLib.querySelector(".rd-hit");
    if (first) first.click();
  }
});

let scrollTick = false;
rdMain.addEventListener("scroll", () => {
  if (scrollTick) return;
  scrollTick = true;
  requestAnimationFrame(() => { scrollTick = false; updateScrollUi(); });
});

rdSearch.placeholder = "搜索 " + DOC_COUNT + " 份文档";
renderLib();
(function () {
  const p0 = parseDocHash(location.hash);
  if (p0 && Object.prototype.hasOwnProperty.call(DOCS, p0)) {
    historyPushed = false;
    showDoc(p0);
  }
})();

function renderDocIndex() {
  const box = document.getElementById("docIndex");
  if (!box) return;
  const renderGroup = (g) =>
    `<section class="doc-card">` +
      `<div class="doc-card-head"><h3>${escHtml(g.label)}</h3><span class="doc-card-count">${g.items.length}</span></div>` +
      (g.desc ? `<p class="doc-card-desc">${escHtml(g.desc)}</p>` : "") +
      `<ul class="doc-card-list">` +
        g.items.map(it => `<li><button type="button" data-doc="${escAttr(it.p)}"><span>${escHtml(it.l)}</span><i aria-hidden="true">→</i></button></li>`).join("") +
      `</ul></section>`;
  const firstRow = DOC_LIB.slice(0, 3).map(g => renderGroup(g)).join("");
  const restRows = DOC_LIB.slice(3).map(g => renderGroup(g)).join("");
  const stageHtml = STATION_LIB.map(sg =>
    `<div class="doc-stage-row">` +
      `<div class="doc-stage-label"><b>${escHtml(sg.label)}</b><span>${escHtml(sg.desc)}</span></div>` +
      `<div class="doc-stage-stations">` +
        sg.stations.map(st =>
          `<article class="doc-station-item">` +
            `<button type="button" class="doc-station-main" data-doc="${escAttr(st.docs[0].p)}" title="打开第 ${escAttr(st.num)} 站讲义">` +
              `<span class="num">${escHtml(st.num)}</span><strong>${escHtml(st.title)}</strong><i aria-hidden="true">→</i>` +
            `</button>` +
            `<div class="doc-station-sub">` +
              st.docs.slice(1).map(d => `<button type="button" data-doc="${escAttr(d.p)}">${escHtml(d.l)}</button>`).join("") +
              `<button type="button" data-doc="${escAttr(st.docs[0].p)}" class="doc-station-read">读讲义</button>` +
            `</div>` +
          `</article>`
        ).join("") +
      `</div></div>`
  ).join("");
  box.innerHTML =
    `<div class="doc-index-grid">${firstRow}</div>` +
    `<section class="doc-stations-panel"><div class="doc-stations-panel-head"><h3>十站讲义与配套材料</h3><span>每站含讲义、锚点、失败样本与诊断题</span></div>${stageHtml}</section>` +
    `<div class="doc-index-grid">${restRows}</div>`;
}

/* ---------- 滚动定位（目录高亮 + 顶栏面包屑） ---------- */
function setupScrollSpy() {
  const secItems = [...document.querySelectorAll("#pageToc a[href^='#']")].map(a => {
    const id = a.getAttribute("href").slice(1);
    const el = id && id.charAt(0) !== "/" ? document.getElementById(id) : null;
    return el ? { a, el, id } : null;
  }).filter(Boolean);
  const crumbNow = document.getElementById("crumbNow");
  const docTop = el => {
    let y = 0, n = el;
    while (n) { y += n.offsetTop; n = n.offsetParent; }
    return y;
  };
  let ticking = false;
  let lockId = null, lockTimer = null;
  const clearLock = () => {
    lockId = null;
    if (lockTimer) { clearTimeout(lockTimer); lockTimer = null; }
  };
  const syncHeader = () => {
    const h = document.querySelector(".topbar");
    if (h) document.documentElement.style.setProperty("--header-h", h.offsetHeight + "px");
  };
  const update = () => {
    ticking = false;
    const pad = parseFloat(getComputedStyle(document.documentElement).getPropertyValue("--header-h")) || 56;
    const line = window.scrollY + pad + 60;
    let sec = lockId ? secItems.find(x => x.id === lockId) || null : null;
    if (!sec) {
      secItems.forEach(x => {
        const top = docTop(x.el);
        if (top <= line && (!sec || top >= docTop(sec.el))) sec = x;
      });
    }
    secItems.forEach(x => {
      if (x === sec) x.a.setAttribute("aria-current", "true");
      else x.a.removeAttribute("aria-current");
    });
    if (crumbNow) {
      const label = sec ? (sec.a.dataset.t || sec.a.textContent.trim()) : "学习路线";
      if (crumbNow.textContent !== label) crumbNow.textContent = label;
    }
  };
  const schedule = () => {
    if (lockId) {
      if (lockTimer) clearTimeout(lockTimer);
      lockTimer = setTimeout(() => { lockId = null; lockTimer = null; update(); }, 200);
    }
    if (!ticking) { ticking = true; requestAnimationFrame(update); }
  };
  secItems.forEach(x => {
    x.a.addEventListener("click", () => {
      lockId = x.id;
      if (lockTimer) clearTimeout(lockTimer);
      lockTimer = setTimeout(() => { lockId = null; lockTimer = null; update(); }, 1600);
      update();
    });
  });
  ["wheel", "touchstart"].forEach(ev => window.addEventListener(ev, clearLock, { passive: true }));
  window.addEventListener("scroll", schedule, { passive: true });
  window.addEventListener("resize", () => { syncHeader(); update(); });
  if (document.fonts && document.fonts.ready) document.fonts.ready.then(() => { syncHeader(); update(); });
  requestAnimationFrame(() => { syncHeader(); update(); });
}

/* ---------- 初始化 ---------- */
renderStations();
readThemeColors();
buildConceptMatrix();
buildGraph(true);
buildLegend();
setConceptView("dag");
showNode(null);
setSkin(document.documentElement.dataset.theme || "light", false);
buildPromptFilters();
try {
  if (localStorage.getItem(PL_LANG_KEY) === "en") {
    plState.lang = "en";
    document.querySelectorAll("[data-pllang]").forEach(b => {
      b.setAttribute("aria-pressed", b.dataset.pllang === "en" ? "true" : "false");
    });
  }
} catch (e) {}
renderPrompts({ mode: "init" });
renderDocIndex();
buildLearningTools();
setupScrollSpy();

/* ---------- 视觉与动效（Vibe Coding 85 术语落地 · 克制版） ---------- */
function vibeRaf(fn) {
  let id = 0, lastArgs = null;
  return function () {
    lastArgs = arguments;
    if (id) return;
    id = requestAnimationFrame(function () { id = 0; fn.apply(null, lastArgs); });
  };
}

function vibeDetailSwap() {
  if (!detail || reducedMotion() || typeof detail.animate !== "function") return;
  const idEl = detail.querySelector(".nd-id");
  const sig = detail.innerHTML.length + ":" + (idEl ? idEl.textContent : "");
  if (vibeDetailSig === null) { vibeDetailSig = sig; return; }
  if (sig === vibeDetailSig) return;
  vibeDetailSig = sig;
  try {
    detail.animate([{ opacity: .35, transform: "translate3d(0,4px,0)" }, { opacity: 1, transform: "none" }], { duration: 190, easing: "cubic-bezier(.16,1,.3,1)" });
  } catch (e) {}
}

function vibeCountUp(el) {
  const dt = el.querySelector("dt");
  if (!dt) return;
  const raw = dt.textContent.trim();
  if (!/^\d+$/.test(raw)) return;
  const target = Number(raw);
  if (target < 10) return;
  const t0 = performance.now(), dur = 720;
  dt.textContent = "0";
  const step = function (now) {
    const p = Math.min(1, (now - t0) / dur);
    const e = 1 - Math.pow(1 - p, 4);
    dt.textContent = p < 1 ? String(Math.round(target * e)) : raw;
    if (p < 1) requestAnimationFrame(step);
  };
  requestAnimationFrame(step);
}

function vibeReveal() {
  if (reducedMotion() || !("IntersectionObserver" in window)) return;
  const targets = [];
  const groups = [
    [".stations > .station", 55],
    [".entries > .entry", 70],
    [".steps > .step", 70],
    [".recon-summary > div", 55],
    [".recon > div", 60]
  ];
  const push = function (el, i, step) { el.style.setProperty("--rv-d", Math.min(i * step, 220) + "ms"); targets.push(el); };
  groups.forEach(function (g) {
    document.querySelectorAll(g[0]).forEach(function (el, i) { push(el, i, g[1]); });
  });
  document.querySelectorAll(".stats > div, .sec-head, .layers, .graph-layout, .pl-tools, .pl-res > div, .outside").forEach(function (el) {
    el.style.setProperty("--rv-d", "0ms");
    targets.push(el);
  });
  const io = new IntersectionObserver(function (entries) {
    entries.forEach(function (en) {
      if (!en.isIntersecting) return;
      const el = en.target;
      el.classList.add("rv-in");
      io.unobserve(el);
      if (el.matches && el.matches(".stats > div")) vibeCountUp(el);
    });
  }, { rootMargin: "0px 0px -4% 0px", threshold: 0.04 });
  const batch = [];
  targets.forEach(function (el) {
    if (el.dataset.vibe === "1") return;
    batch.push([el, el.getBoundingClientRect()]);
  });
  batch.forEach(function (item) {
    const el = item[0], r = item[1];
    el.dataset.vibe = "1";
    if (r.top > window.innerHeight * 0.96) {
      el.classList.add("rv");
      io.observe(el);
    }
  });
}

function vibeAtmosphere() {
  const spot = document.getElementById("spotlight");
  if (spot && finePointer()) {
    spot.classList.add("is-on");
    let sx = window.innerWidth * 0.68, sy = window.innerHeight * 0.14, tx = sx, ty = sy, raf = 0;
    const place = function (x, y) { spot.style.transform = "translate3d(" + (x - 320).toFixed(1) + "px," + (y - 320).toFixed(1) + "px,0)"; };
    place(sx, sy);
    const tick = function () {
      raf = 0;
      sx += (tx - sx) * 0.14;
      sy += (ty - sy) * 0.14;
      place(sx, sy);
      if (Math.abs(tx - sx) + Math.abs(ty - sy) > 0.6) raf = requestAnimationFrame(tick);
      else place(tx, ty);
    };
    window.addEventListener("pointermove", function (e) {
      if (!finePointer()) return;
      tx = e.clientX; ty = e.clientY;
      if (!raf) raf = requestAnimationFrame(tick);
    }, { passive: true });
  }
  const glow = document.querySelector(".hero-glow");
  if (glow && !reducedMotion()) {
    const onScroll = vibeRaf(function () {
      const y = Math.min(window.scrollY || 0, 800);
      glow.style.setProperty("--par", (y * 0.14).toFixed(1) + "px");
    });
    window.addEventListener("scroll", onScroll, { passive: true });
  }
}

function vibeMagnetic() {
  if (!finePointer()) return;
  document.querySelectorAll(".hero .btn").forEach(function (el) {
    let raf = 0;
    el.addEventListener("pointermove", function (e) {
      if (!finePointer()) return;
      const r = el.getBoundingClientRect();
      const dx = e.clientX - (r.left + r.width / 2), dy = e.clientY - (r.top + r.height / 2);
      const dist = Math.hypot(dx, dy), R = Math.max(r.width, r.height) * 0.75 + 22;
      const k = dist < R ? (1 - dist / R) * 0.22 : 0;
      const mx = Math.max(-6, Math.min(6, dx * k)), my = Math.max(-4, Math.min(4, dy * k));
      if (!raf) raf = requestAnimationFrame(function () {
        raf = 0;
        el.style.setProperty("--mag-x", mx.toFixed(1) + "px");
        el.style.setProperty("--mag-y", my.toFixed(1) + "px");
      });
    });
    el.addEventListener("pointerleave", function () {
      el.style.setProperty("--mag-x", "0px");
      el.style.setProperty("--mag-y", "0px");
    });
  });
}

function vibeTilt() {
  const fig = document.querySelector(".hero-fig");
  if (!fig || !finePointer()) return;
  const ol = fig.querySelector("ol");
  if (!ol) return;
  let raf = 0, px = 0, py = 0;
  const apply = function () {
    raf = 0;
    ol.style.transform = "rotateX(" + (-py * 4).toFixed(2) + "deg) rotateY(" + (px * 5).toFixed(2) + "deg)";
    fig.style.setProperty("--sx", ((px + 0.5) * 100).toFixed(1) + "%");
    fig.style.setProperty("--sy", ((py + 0.5) * 100).toFixed(1) + "%");
  };
  fig.addEventListener("pointermove", function (e) {
    if (!finePointer()) return;
    const r = fig.getBoundingClientRect();
    if (!r.width || !r.height) return;
    px = Math.max(-0.5, Math.min(0.5, (e.clientX - r.left) / r.width - 0.5));
    py = Math.max(-0.5, Math.min(0.5, (e.clientY - r.top) / r.height - 0.5));
    fig.classList.add("is-tilting");
    if (!raf) raf = requestAnimationFrame(apply);
  });
  fig.addEventListener("pointerleave", function () {
    if (raf) { cancelAnimationFrame(raf); raf = 0; }
    fig.classList.remove("is-tilting");
    ol.style.transform = "";
  });
}

function vibeRipple() {
  const HOSTS = ".btn,.top-docs,.chip,.pc-btn,.rd-back,.rd-menu,.rd-page,.pl-lang button,.legend button,.search-btn,.copy-btn,.pl-clear,.rd-item";
  const spawn = function (t, x, y) {
    if (!t || t.disabled) return;
    const r = t.getBoundingClientRect();
    if (!r.width || !r.height) return;
    const size = Math.max(r.width, r.height) * 2.1;
    const span = document.createElement("span");
    span.className = "ripple";
    span.style.width = span.style.height = size + "px";
    span.style.left = (x - r.left - size / 2) + "px";
    span.style.top = (y - r.top - size / 2) + "px";
    t.appendChild(span);
    span.addEventListener("animationend", function () { span.remove(); }, { once: true });
    setTimeout(function () { if (span.parentNode) span.remove(); }, 900);
  };
  document.addEventListener("pointerdown", function (e) {
    if (reducedMotion() || e.button !== 0) return;
    const t = e.target instanceof Element ? e.target.closest(HOSTS) : null;
    if (t) spawn(t, e.clientX, e.clientY);
  }, { passive: true });
  document.addEventListener("keydown", function (e) {
    if (e.key !== "Enter" && e.key !== " ") return;
    if (e.repeat || reducedMotion() || !(e.target instanceof Element)) return;
    const t = e.target.closest(".btn,.chip,.pc-btn,.rd-page,.pl-lang button,.legend button,.search-btn");
    if (!t) return;
    const r = t.getBoundingClientRect();
    spawn(t, r.left + r.width / 2, r.top + r.height / 2);
  });
}

function vibeScrollChrome() {
  const bar = document.getElementById("pageProgress");
  const header = document.querySelector(".topbar");
  const update = vibeRaf(function () {
    const max = document.documentElement.scrollHeight - window.innerHeight;
    const p = max > 0 ? Math.max(0, Math.min(1, (window.scrollY || 0) / max)) : 0;
    if (bar) bar.style.transform = "scaleX(" + p.toFixed(4) + ")";
    if (header) header.classList.toggle("is-scrolled", (window.scrollY || 0) > 8);
  });
  window.addEventListener("scroll", update, { passive: true });
  window.addEventListener("resize", update);
  update();
}

function vibeLightbox() {
  const box = document.getElementById("lightbox");
  const img = document.getElementById("lightboxImg");
  const closeBtn = document.getElementById("lightboxClose");
  if (!box || !img || !rdContent) return;
  let last = null;
  const open = function (src) {
    last = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    img.src = src;
    img.alt = "";
    box.classList.add("open");
    box.setAttribute("aria-hidden", "false");
    document.body.classList.add("lb-open");
    if (closeBtn) { try { closeBtn.focus({ preventScroll: true }); } catch (e) {} }
  };
  const close = function () {
    if (!box.classList.contains("open")) return;
    box.classList.remove("open");
    box.setAttribute("aria-hidden", "true");
    document.body.classList.remove("lb-open");
    if (last && document.contains(last)) { try { last.focus({ preventScroll: true }); } catch (e) {} }
    last = null;
  };
  vibeCloseLightbox = close;
  rdContent.addEventListener("click", function (e) {
    const im = e.target instanceof Element ? e.target.closest("img") : null;
    if (!im || !readerEl.classList.contains("open")) return;
    e.preventDefault();
    open(im.currentSrc || im.src);
  });
  box.addEventListener("click", function (e) {
    if (e.target === box || (e.target instanceof Element && e.target.closest("#lightboxClose"))) close();
  });
}

function vibePalette() {
  const pal = document.getElementById("palette");
  const input = document.getElementById("paletteInput");
  const list = document.getElementById("paletteList");
  if (!pal || !input || !list) return;
  let isOpen = false, idx = 0, items = [], lastFocus = null;
  const build = function () {
    const sections = [];
    document.querySelectorAll("#pageToc a[href^='#']").forEach(function (a) {
      const id = a.getAttribute("href").slice(1), el = id.charAt(0) !== "/" && document.getElementById(id);
      if (!el) return;
      sections.push({
        kind: "章节",
        label: a.dataset.t || a.textContent.trim(),
        sub: "本页",
        run: function () { close(false); requestAnimationFrame(function () { el.scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth", block: "start" }); }); }
      });
    });
    STATIONS.forEach(function (s) {
      const doc = "stations/" + s.id + "/讲义.md";
      if (!Object.prototype.hasOwnProperty.call(DOCS, doc)) return;
      sections.push({
        kind: "讲义",
        label: s.num + " " + s.title,
        sub: "讲义正文",
        run: function () { close(false); switchDoc(doc); }
      });
    });
    const docs = DOC_ORDER.map(function (p) {
      return { kind: "文档", label: DOC_AT[p].l, sub: DOC_AT[p].g, run: function () { close(false); switchDoc(p); } };
    });
    const actions = [
      { kind: "外观", label: "切换 Light / Night 皮肤", sub: "主题", run: function () { close(false); setSkin(document.documentElement.dataset.theme === "night" ? "light" : "night", true); } },
      { kind: "搜索", label: "全文搜索文档", sub: DOC_COUNT + " 份文档", run: function () { close(false); openDocSearch(); } },
      { kind: "导航", label: "回到页面顶部", sub: "Home", run: function () { close(false); window.scrollTo({ top: 0, behavior: reducedMotion() ? "auto" : "smooth" }); } }
    ];
    return { sections: sections, docs: docs, actions: actions };
  };
  const score = function (c, q) {
    const label = c.label.toLowerCase(), hay = (c.label + " " + (c.sub || "") + " " + c.kind).toLowerCase();
    if (label.indexOf(q) === 0) return 6;
    const pos = hay.indexOf(q);
    if (pos < 0) return 0;
    return 1 + Math.max(0, 1 - pos / 100);
  };
  const render = function () {
    const q = input.value.trim();
    const all = build();
    const actions = q
      ? [{ kind: "全文", label: "全文搜索" + q, sub: DOC_COUNT + " 份文档", run: function () { close(false); openDocSearch(q); } }].concat(all.actions)
      : all.actions;
    const pool = q
      ? all.sections.concat(actions, all.docs).map(function (c) { return { c: c, s: score(c, q.toLowerCase()) }; })
          .filter(function (x) { return x.s > 0; }).sort(function (a, b) { return b.s - a.s; })
          .slice(0, 40).map(function (x) { return x.c; })
      : all.sections.concat(actions, all.docs.slice(0, 8));
    items = pool;
    if (idx >= items.length) idx = Math.max(0, items.length - 1);
    if (!items.length) {
      list.innerHTML = '<li class="pal-empty">没有匹配"' + escHtml(q) + '"的章节、文档或命令</li>';
      input.removeAttribute("aria-activedescendant");
      return;
    }
    list.innerHTML = items.map(function (c, i) {
      return '<li class="pal-item" id="pal-' + i + '" role="option" data-i="' + i + '" aria-selected="' + (i === idx ? "true" : "false") + '">' +
        '<span class="pal-kind">' + escHtml(c.kind) + '</span><span class="pal-label">' + escHtml(c.label) + '</span><span class="pal-sub">' + escHtml(c.sub || "") + '</span></li>';
    }).join("");
    const cur = document.getElementById("pal-" + idx);
    if (cur) {
      input.setAttribute("aria-activedescendant", cur.id);
      try { cur.scrollIntoView({ block: "nearest" }); } catch (e) {}
    }
  };
  const open = function () {
    if (isOpen) return;
    isOpen = true; idx = 0;
    lastFocus = document.activeElement instanceof HTMLElement ? document.activeElement : null;
    pal.classList.add("open");
    pal.setAttribute("aria-hidden", "false");
    pageChrome().forEach(function (el) { el.inert = true; });
    document.body.classList.add("pal-open");
    input.value = "";
    render();
    try { input.focus({ preventScroll: true }); } catch (e) { try { input.focus(); } catch (e2) {} }
  };
  const close = function (restore) {
    if (!isOpen) return;
    isOpen = false;
    pal.classList.remove("open");
    pal.setAttribute("aria-hidden", "true");
    document.body.classList.remove("pal-open");
    if (!readerEl.classList.contains("open")) pageChrome().forEach(function (el) { el.inert = false; });
    if (restore !== false && lastFocus && document.contains(lastFocus)) { try { lastFocus.focus({ preventScroll: true }); } catch (e) {} }
    lastFocus = null;
  };
  const run = function (i) { const c = items[i]; if (c && typeof c.run === "function") c.run(); };
  vibeOpenPalette = open;
  vibeTogglePalette = function (force) { if (force === false) close(); else if (isOpen) close(); else open(); };
  input.addEventListener("input", function () { idx = 0; render(); });
  input.addEventListener("keydown", function (e) {
    if (e.key === "ArrowDown") { e.preventDefault(); if (items.length) { idx = (idx + 1) % items.length; render(); } }
    else if (e.key === "ArrowUp") { e.preventDefault(); if (items.length) { idx = (idx - 1 + items.length) % items.length; render(); } }
    else if (e.key === "Enter") { e.preventDefault(); run(idx); }
  });
  list.addEventListener("pointermove", function (e) {
    const li = e.target instanceof Element ? e.target.closest(".pal-item") : null;
    if (!li) return;
    const i = Number(li.dataset.i);
    if (i === idx) return;
    idx = i;
    list.querySelectorAll(".pal-item").forEach(function (x) { x.setAttribute("aria-selected", x === li ? "true" : "false"); });
    input.setAttribute("aria-activedescendant", li.id);
  });
  list.addEventListener("mousedown", function (e) { e.preventDefault(); });
  list.addEventListener("click", function (e) {
    const li = e.target instanceof Element ? e.target.closest(".pal-item") : null;
    if (li) run(Number(li.dataset.i));
  });
  pal.addEventListener("mousedown", function (e) {
    if (e.target instanceof Element && e.target.closest("[data-pal-close]")) close();
  });
}

function vibeInit() {
  vibeScrollChrome();
  vibeAtmosphere();
  vibeMagnetic();
  vibeTilt();
  vibeRipple();
  vibeReveal();
  vibeLightbox();
  vibePalette();
}

vibeInit();

function buildLearningTools() {
  const tabs = [document.getElementById("ltTabMap"), document.getElementById("ltTabCards")];
  const panels = [document.getElementById("ltPanelMap"), document.getElementById("ltPanelCards")];
  function selectTab(idx, focus) {
    tabs.forEach(function (t, i) {
      if (!t) return;
      const on = i === idx;
      t.setAttribute("aria-selected", on ? "true" : "false");
      t.tabIndex = on ? 0 : -1;
      if (panels[i]) panels[i].hidden = !on;
    });
    if (focus && tabs[idx]) tabs[idx].focus();
  }
  tabs.forEach(function (t, i) {
    if (!t) return;
    t.addEventListener("click", function () { selectTab(i, false); });
    t.addEventListener("keydown", function (e) {
      if (e.key === "ArrowRight" || e.key === "ArrowLeft") {
        e.preventDefault();
        selectTab((i + (e.key === "ArrowRight" ? 1 : tabs.length - 1)) % tabs.length, true);
      } else if (e.key === "Home") {
        e.preventDefault();
        selectTab(0, true);
      } else if (e.key === "End") {
        e.preventDefault();
        selectTab(tabs.length - 1, true);
      }
    });
  });
  setupMindMap();
  setupFlashcards();
}

function setupMindMap() {
  const rootEl = document.getElementById("mmNodes");
  const view = document.getElementById("mmView");
  const stage = document.getElementById("mmStage");
  const canvas = document.getElementById("mmCanvas");
  const linksSvg = document.getElementById("mmLinks");
  const search = document.getElementById("mmSearch");
  const countEl = document.getElementById("mmCount");
  const zoomOutBtn = document.getElementById("mmZoomOut");
  const zoomInBtn = document.getElementById("mmZoomIn");
  const zoomFitBtn = document.getElementById("mmZoomFit");
  const exportBtn = document.getElementById("mmExport");
  if (!rootEl || !view || !stage || !canvas || !linksSvg || !LEARNING_MAP) return;

  const PAD = 10;
  const COL_GAP = 20;
  const GAP_Y = 7;
  const COL_W = [170, 164, 224, 268];
  const ROW_H = [46, 40, 38, 36];
  const COL_X = [PAD];
  for (let d = 1; d < COL_W.length; d++) COL_X.push(COL_X[d - 1] + COL_W[d - 1] + COL_GAP);
  const MAP_W = COL_X[COL_W.length - 1] + COL_W[COL_W.length - 1] + PAD;

  const nodes = [];
  const byId = {};
  (function walk(node, depth, parentId) {
    const n = {
      id: node.id,
      label: node.label,
      summary: node.summary || "",
      doc: node.doc || "",
      depth: depth,
      parent: parentId || null,
      children: []
    };
    byId[n.id] = n;
    nodes.push(n);
    if (parentId) byId[parentId].children.push(n.id);
    (node.children || []).forEach(function (ch) { walk(ch, depth + 1, n.id); });
  })(LEARNING_MAP, 0, null);

  const expanded = new Set();
  expanded.add(LEARNING_MAP.id);
  nodes.forEach(function (n) { if (n.depth === 1 && n.id !== "toolbox") expanded.add(n.id); });
  let query = "";
  let forcedOpen = new Set();
  let hitIds = new Set();
  let scale = 1;
  let totalH = 0;

  function isOpen(id) { return expanded.has(id) || forcedOpen.has(id); }

  function collectVisible() {
    const tokens = query.toLowerCase().split(/\s+/).filter(Boolean);
    hitIds = new Set();
    forcedOpen = new Set();
    if (tokens.length) {
      nodes.forEach(function (n) {
        if (n.depth === 0) return;
        const hay = (n.label + " " + n.summary).toLowerCase();
        if (tokens.every(function (t) { return hay.indexOf(t) >= 0; })) {
          hitIds.add(n.id);
          let p = n.parent;
          while (p) {
            forcedOpen.add(p);
            p = byId[p].parent;
          }
        }
      });
    }
    const vis = [];
    (function collect(id) {
      const n = byId[id];
      vis.push(n);
      if (!n.children.length || !isOpen(id)) return;
      n.children.forEach(collect);
    })(LEARNING_MAP.id);
    return vis;
  }

  function layout(vis) {
    let cursor = PAD;
    (function place(n) {
      const d = Math.min(n.depth, COL_X.length - 1);
      n.x = COL_X[d];
      n.w = COL_W[d];
      n.h = ROW_H[d];
      if (!n.children.length || !isOpen(n.id)) {
        n.y = cursor;
        cursor += n.h + GAP_Y;
        return;
      }
      n.children.forEach(function (cid) { place(byId[cid]); });
      const first = byId[n.children[0]];
      const last = byId[n.children[n.children.length - 1]];
      const center = ((first.y + first.h / 2) + (last.y + last.h / 2)) / 2;
      n.y = Math.max(PAD, center - n.h / 2);
    })(byId[LEARNING_MAP.id]);
    totalH = Math.max(cursor - GAP_Y + PAD, 120);
  }

  function renderMap() {
    const vis = collectVisible();
    layout(vis);
    stage.style.width = (MAP_W * scale) + "px";
    stage.style.height = (totalH * scale) + "px";
    canvas.style.width = MAP_W + "px";
    canvas.style.height = totalH + "px";
    canvas.style.transform = "scale(" + scale + ")";
    linksSvg.setAttribute("viewBox", "0 0 " + MAP_W + " " + totalH);
    const visSet = new Set();
    vis.forEach(function (n) { visSet.add(n.id); });
    const paths = [];
    vis.forEach(function (n) {
      if (!n.parent || !visSet.has(n.parent)) return;
      const p = byId[n.parent];
      const x1 = p.x + p.w, y1 = p.y + p.h / 2, x2 = n.x, y2 = n.y + n.h / 2;
      const mx = x1 + (x2 - x1) / 2;
      const hit = hitIds.has(n.id) || hitIds.has(p.id);
      paths.push('<path d="M' + x1 + ' ' + y1 + ' C' + mx + ' ' + y1 + ' ' + mx + ' ' + y2 + ' ' + x2 + ' ' + y2 + '" class="mm-link' + (hit ? ' is-hit' : '') + '"/>');
    });
    linksSvg.innerHTML = paths.join("");

    const frag = document.createDocumentFragment();
    vis.forEach(function (n) {
      const hit = hitIds.has(n.id);
      const pos = "left:" + n.x + "px;top:" + Math.round(n.y) + "px;width:" + n.w + "px;height:" + n.h + "px";
      if (n.depth === 0) {
        const root = document.createElement("div");
        root.className = "mm-node mm-root" + (hit ? " mm-hit" : "");
        root.style.cssText = pos;
        const label = document.createElement("span");
        label.className = "mm-label";
        label.textContent = n.label;
        root.appendChild(label);
        frag.appendChild(root);
        return;
      }
      if (!n.children.length) {
        const a = document.createElement("a");
        a.className = "mm-node mm-leaf" + (hit ? " mm-hit" : "");
        a.style.cssText = pos;
        a.href = docHash(n.doc);
        a.dataset.doc = n.doc;
        if (n.summary) a.title = n.summary;
        const label = document.createElement("span");
        label.className = "mm-label";
        label.textContent = n.label;
        a.appendChild(label);
        frag.appendChild(a);
        return;
      }
      const kind = n.depth === 1 ? "branch" : n.doc ? "station" : "group";
      const box = document.createElement("div");
      box.className = "mm-node mm-" + kind + (hit ? " mm-hit" : "");
      box.style.cssText = pos;
      const open = isOpen(n.id);
      const btn = document.createElement("button");
      btn.type = "button";
      btn.className = "mm-main";
      btn.dataset.toggle = n.id;
      btn.setAttribute("aria-expanded", open ? "true" : "false");
      if (n.summary) btn.title = n.summary;
      const label = document.createElement("span");
      label.className = "mm-label";
      label.textContent = n.label;
      btn.appendChild(label);
      box.appendChild(btn);
      if (n.doc) {
        const a = document.createElement("a");
        a.className = "mm-open";
        a.href = docHash(n.doc);
        a.dataset.doc = n.doc;
        a.setAttribute("aria-label", "打开 " + n.label + " 讲义");
        a.title = "打开讲义";
        a.textContent = "↗";
        box.appendChild(a);
      }
      frag.appendChild(box);
    });
    rootEl.innerHTML = "";
    rootEl.appendChild(frag);
    if (zoomOutBtn) zoomOutBtn.disabled = scale <= 0.56;
    if (zoomInBtn) zoomInBtn.disabled = scale >= 1.3;
  }

  function updateCount() {
    if (!countEl) return;
    if (query) countEl.textContent = hitIds.size ? "匹配 " + hitIds.size + " 个节点" : "没有匹配的节点";
    else countEl.textContent = nodes.length + " 个节点";
  }

  function refresh(focusId) {
    renderMap();
    updateCount();
    if (focusId) {
      const btn = rootEl.querySelector('[data-toggle="' + focusId + '"]');
      if (btn) btn.focus({ preventScroll: true });
    }
  }

  function setScale(next) {
    const s = Math.max(0.5, Math.min(1.3, Math.round(next * 100) / 100));
    if (s === scale) return;
    const prev = scale;
    const cx = (view.scrollLeft + view.clientWidth / 2) / prev;
    const cy = (view.scrollTop + view.clientHeight / 2) / prev;
    scale = s;
    refresh();
    view.scrollLeft = Math.max(0, cx * s - view.clientWidth / 2);
    view.scrollTop = Math.max(0, cy * s - view.clientHeight / 2);
  }

  function exportSvg() {
    const vis = collectVisible();
    layout(vis);
    const css = getComputedStyle(document.documentElement);
    const tok = function (name, fb) { return (css.getPropertyValue(name) || "").trim() || fb; };
    const paper = tok("--paper", "#ffffff");
    const paper2 = tok("--paper-2", "#f5f5f7");
    const surface = tok("--surface", "#ffffff");
    const ink = tok("--ink", "#1d1d1f");
    const ink2 = tok("--ink-2", "#333336");
    const line = tok("--line", "#d2d2d7");
    const lineStrong = tok("--line-strong", "#b4b4bb");
    const accent = tok("--accent", "#0066cc");
    const sans = "'Segoe UI','MiSans','Noto Sans SC','PingFang SC','Microsoft YaHei',sans-serif";
    const serif = "Georgia,'Noto Serif SC','Songti SC',serif";
    const out = [];
    out.push('<svg xmlns="http://www.w3.org/2000/svg" width="' + MAP_W + '" height="' + totalH + '" viewBox="0 0 ' + MAP_W + ' ' + totalH + '" role="img" aria-label="LLM Agent 学习地图">');
    out.push('<defs><pattern id="mm-dots" width="20" height="20" patternUnits="userSpaceOnUse"><circle cx="1" cy="1" r="1" fill="' + line + '" opacity="0.55"/></pattern></defs>');
    out.push('<rect width="' + MAP_W + '" height="' + totalH + '" fill="' + paper2 + '"/>');
    out.push('<rect width="' + MAP_W + '" height="' + totalH + '" fill="url(#mm-dots)"/>');
    const visSet = new Set(vis.map(function (n) { return n.id; }));
    vis.forEach(function (n) {
      if (!n.parent || !visSet.has(n.parent)) return;
      const p = byId[n.parent];
      const x1 = p.x + p.w, y1 = p.y + p.h / 2, x2 = n.x, y2 = n.y + n.h / 2;
      const mx = x1 + (x2 - x1) / 2;
      out.push('<path d="M' + x1 + ' ' + y1 + ' C' + mx + ' ' + y1 + ' ' + mx + ' ' + y2 + ' ' + x2 + ' ' + y2 + '" fill="none" stroke="' + lineStrong + '" stroke-width="1.4" stroke-linecap="round"/>');
    });
    vis.forEach(function (n) {
      const x = n.x, y = Math.round(n.y), w = n.w, h = n.h, cy = y + h / 2;
      if (n.depth === 0) {
        out.push('<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="12" fill="' + ink + '"/>');
        out.push('<text x="' + (x + 12) + '" y="' + cy + '" fill="' + paper + '" font-family="' + serif + '" font-size="13.5" font-weight="600" dominant-baseline="central">' + escHtml(n.label) + '</text>');
        return;
      }
      if (!n.children.length) {
        out.push('<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="8" fill="' + surface + '" stroke="' + line + '"/>');
        out.push('<text x="' + (x + 12) + '" y="' + cy + '" fill="' + ink2 + '" font-family="' + sans + '" font-size="12.3" dominant-baseline="central">' + escHtml(n.label) + '</text>');
        out.push('<text x="' + (x + w - 11) + '" y="' + cy + '" fill="' + accent + '" font-family="' + sans + '" font-size="11" text-anchor="end" dominant-baseline="central" opacity="0.8">↗</text>');
        return;
      }
      const isBranch = n.depth === 1;
      out.push('<rect x="' + x + '" y="' + y + '" width="' + w + '" height="' + h + '" rx="9" fill="' + surface + '" stroke="' + (isBranch ? lineStrong : line) + '"/>');
      if (isBranch) out.push('<circle cx="' + (x + 17) + '" cy="' + cy + '" r="3" fill="' + accent + '"/>');
      out.push('<text x="' + (isBranch ? x + 30 : x + 12) + '" y="' + cy + '" fill="' + ink + '" font-family="' + sans + '" font-size="' + (isBranch ? 13.5 : 12.8) + '" font-weight="' + ((isBranch || !n.doc) ? 600 : 400) + '" dominant-baseline="central">' + escHtml(n.label) + '</text>');
      if (n.doc) out.push('<text x="' + (x + w - 14) + '" y="' + cy + '" fill="' + accent + '" font-family="' + sans + '" font-size="12" text-anchor="end" dominant-baseline="central">↗</text>');
    });
    out.push('</svg>');
    const blob = new Blob([out.join("")], { type: "image/svg+xml;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = "llm-agent-learning-map.svg";
    document.body.appendChild(a);
    a.click();
    a.remove();
    setTimeout(function () { URL.revokeObjectURL(url); }, 1000);
  }

  rootEl.addEventListener("click", function (e) {
    const target = e.target instanceof Element ? e.target : null;
    if (!target) return;
    const btn = target.closest("[data-toggle]");
    if (!btn) return;
    const id = btn.dataset.toggle;
    if (expanded.has(id)) expanded.delete(id);
    else expanded.add(id);
    refresh(id);
  });

  const expandBtn = document.getElementById("mmExpandAll");
  const collapseBtn = document.getElementById("mmCollapseAll");
  if (expandBtn) expandBtn.addEventListener("click", function () {
    nodes.forEach(function (n) { if (n.children.length) expanded.add(n.id); });
    refresh();
  });
  if (collapseBtn) collapseBtn.addEventListener("click", function () {
    expanded.clear();
    expanded.add(LEARNING_MAP.id);
    refresh();
    view.scrollTo(0, 0);
  });
  if (zoomOutBtn) zoomOutBtn.addEventListener("click", function () { setScale(scale - 0.1); });
  if (zoomInBtn) zoomInBtn.addEventListener("click", function () { setScale(scale + 0.1); });
  if (zoomFitBtn) zoomFitBtn.addEventListener("click", function () {
    if (!view.clientWidth) return;
    setScale(Math.min(1, (view.clientWidth - 4) / MAP_W));
  });
  if (exportBtn) exportBtn.addEventListener("click", exportSvg);
  if (search) {
    search.addEventListener("input", function () {
      query = search.value.trim();
      refresh();
    });
    search.addEventListener("keydown", function (e) {
      if (e.key !== "Enter") return;
      const first = rootEl.querySelector(".mm-hit");
      if (!first) return;
      e.preventDefault();
      first.scrollIntoView({ block: "center", inline: "nearest", behavior: reducedMotion() ? "auto" : "smooth" });
    });
  }
  refresh();
}

function setupFlashcards() {
  const cardEl = document.getElementById("fcCard");
  const tagEl = document.getElementById("fcTag");
  const qEl = document.getElementById("fcQ");
  const aEl = document.getElementById("fcA");
  const posEl = document.getElementById("fcPos");
  const docEl = document.getElementById("fcDoc");
  const liveEl = document.getElementById("fcLive");
  const front = cardEl ? cardEl.querySelector(".fc-front") : null;
  const back = cardEl ? cardEl.querySelector(".fc-back") : null;
  const panel = document.getElementById("ltPanelCards");
  if (!cardEl || !tagEl || !qEl || !aEl || !posEl || !docEl || !FLASHCARDS || !FLASHCARDS.length) return;
  const cards = FLASHCARDS.slice();
  const order = cards.map(function (_, i) { return i; });
  let idx = 0;
  let flipped = false;

  function render(announce) {
    const c = cards[order[idx]];
    tagEl.textContent = c.tag;
    qEl.textContent = c.q;
    aEl.textContent = c.a;
    posEl.textContent = (idx + 1) + " / " + order.length;
    docEl.href = docHash(c.doc);
    docEl.dataset.doc = c.doc;
    docEl.hidden = !flipped;
    cardEl.setAttribute("aria-pressed", flipped ? "true" : "false");
    cardEl.setAttribute("aria-label", flipped ? "答案：" + c.a : "问题：" + c.q);
    if (front) front.setAttribute("aria-hidden", flipped ? "true" : "false");
    if (back) back.setAttribute("aria-hidden", flipped ? "false" : "true");
    if (announce && liveEl) liveEl.textContent = (flipped ? "答案：" : "问题：") + (flipped ? c.a : c.q);
  }

  function step(delta) {
    idx = (idx + delta + order.length) % order.length;
    flipped = false;
    render(true);
  }

  cardEl.addEventListener("click", function () {
    flipped = !flipped;
    render(true);
  });
  const prevBtn = document.getElementById("fcPrev");
  const nextBtn = document.getElementById("fcNext");
  const shuffleBtn = document.getElementById("fcShuffle");
  if (prevBtn) prevBtn.addEventListener("click", function () { step(-1); });
  if (nextBtn) nextBtn.addEventListener("click", function () { step(1); });
  if (shuffleBtn) shuffleBtn.addEventListener("click", function () {
    for (let i = order.length - 1; i > 0; i--) {
      const j = Math.floor(Math.random() * (i + 1));
      const tmp = order[i];
      order[i] = order[j];
      order[j] = tmp;
    }
    idx = 0;
    flipped = false;
    render(true);
  });
  if (panel) panel.addEventListener("keydown", function (e) {
    if (e.target instanceof Element && e.target.closest("input, textarea, select")) return;
    if (e.key === "ArrowLeft") {
      e.preventDefault();
      step(-1);
    } else if (e.key === "ArrowRight") {
      e.preventDefault();
      step(1);
    }
  });
  render(false);
}
