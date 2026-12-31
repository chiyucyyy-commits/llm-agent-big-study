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
  document.documentElement.dataset.theme = skin;
  const meta = document.querySelector('meta[name="theme-color"]');
  if (meta) meta.setAttribute("content", skin === "night" ? "#0d1117" : "#ffffff");
  document.querySelectorAll(".skin button").forEach(b => {
    b.setAttribute("aria-pressed", b.dataset.skin === skin ? "true" : "false");
  });
  if (save) { try { localStorage.setItem(THEME_KEY, skin); } catch (e) {} }
  if (document.getElementById("graph").childNodes.length) refreshGraphTheme();
}
document.querySelectorAll(".skin button").forEach(b => {
  b.addEventListener("click", () => setSkin(b.dataset.skin, true));
});

/* ---------- 01 学习路线 ---------- */
function stationCard(s) {
  const cols = [["读讲义", "讲义.md"], ["看复现", "repro/"], ["锚点", "anchor.md"], ["失败样本", "failure.md"], ["诊断题", "quiz.md"]];
  const links = cols.map(([label, file]) => file.endsWith(".md")
    ? `<a href="stations/${s.id}/${file}" data-doc="stations/${s.id}/${file}">${label}</a>`
    : `<a href="${ghRepoHref(`stations/${s.id}/${file}`)}" target="_blank" rel="noopener noreferrer" title="在 GitHub 查看该站复现脚本（新标签页）">${label} ↗</a>`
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

/* ---------- 04 概念依赖（分层矩阵 + 弧线总览） ---------- */
const SVGNS = "http://www.w3.org/2000/svg";
const graph = document.getElementById("graph");
const graphScroll = document.getElementById("graphScroll");
const conceptMatrix = document.getElementById("conceptMatrix");
const detail = document.getElementById("nodeDetail");
const TYPE_LABEL = { depends_on: "依赖", verifies: "验证", produces: "产出", governs: "治理", repairs: "修复", maps_to: "映射" };
const TYPE_ORDER = ["depends_on", "verifies", "produces", "governs", "repairs", "maps_to"];
const DOMAIN_ORDER = ["基线", "Prompt", "Context", "Harness", "Loop", "Graph", "评测", "元能力", "集成"];
const NODE_BY_ID = Object.fromEntries(NODES.map(n => [n.id, n]));
let TC = {};
let activeType = null;
let activeNode = null;
let pinned = null;
let cgView = "matrix";
let cgQuery = "";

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

const X0 = 44;
const DX = 47.6;
const BASE = 265;

function xOf(id) { return X0 + (Number(id.slice(1)) - 1) * DX; }
function el(name, attrs) {
  const node = document.createElementNS(SVGNS, name);
  for (const k in attrs) node.setAttribute(k, attrs[k]);
  return node;
}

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
      return `<button type="button" class="cnode" data-id="${escAttr(n.id)}" data-hay="${escAttr(hay)}">
        <span class="cnode-top"><span class="cnode-id">${escHtml(n.id)}</span><span class="cnode-rel"></span></span>
        <span class="cnode-title">${escHtml(n.title)}</span>
      </button>`;
    }).join("");
    html += `<div class="cdomain" data-domain="${escAttr(domain)}">
      <div class="cdomain-head"><span class="cdomain-name">${escHtml(domain)}</span><span class="cdomain-count">${items.length}</span></div>
      <div class="cdomain-grid">${cards}</div>
    </div>`;
  });
  html += `<p class="cmatrix-empty" id="cgEmpty" hidden>没有匹配当前关键词或关系类型的概念。</p>`;
  conceptMatrix.innerHTML = html;

  conceptMatrix.querySelectorAll(".cnode").forEach(btn => {
    const id = btn.dataset.id;
    btn.addEventListener("mouseenter", () => { if (!pinned) showNode(id); });
    btn.addEventListener("mouseleave", () => { if (!pinned) showNode(null); });
    btn.addEventListener("focus", () => { if (!pinned) showNode(id); });
    btn.addEventListener("click", () => { pinned = pinned === id ? null : id; showNode(pinned); });
  });
}

function applyConceptFilters() {
  if (!conceptMatrix) return;
  const q = cgQuery.trim().toLowerCase();
  const typeNodes = activeType ? new Set() : null;
  if (activeType) {
    RELATIONS.forEach(r => {
      if (r.type === activeType) { typeNodes.add(r.from); typeNodes.add(r.to); }
    });
  }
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

function setConceptView(view) {
  cgView = view === "arc" ? "arc" : "matrix";
  if (conceptMatrix) conceptMatrix.hidden = cgView !== "matrix";
  if (graphScroll) graphScroll.hidden = cgView !== "arc";
  document.querySelectorAll("[data-cgview]").forEach(b => {
    b.setAttribute("aria-pressed", b.dataset.cgview === cgView ? "true" : "false");
  });
}

function buildGraph() {
  graph.innerHTML = "";
  const width = Math.max(1040, Math.ceil(X0 + (NODES.length - 1) * DX + 44));
  graph.setAttribute("viewBox", `0 0 ${width} 340`);
  graph.setAttribute("width", String(width));
  graph.setAttribute("height", "340");
  const edgesLayer = el("g", {});
  const nodesLayer = el("g", {});
  graph.appendChild(edgesLayer);
  graph.appendChild(nodesLayer);
  RELATIONS.forEach((r, i) => {
    const x1 = xOf(r.from);
    const x2 = xOf(r.to);
    const span = Math.abs(Number(r.to.slice(1)) - Number(r.from.slice(1)));
    const h = Math.min(230, 22 + span * 9.5 + (i % 4) * 4);
    const path = el("path", {
      d: `M ${x1} ${BASE} C ${x1} ${BASE - h}, ${x2} ${BASE - h}, ${x2} ${BASE}`,
      fill: "none",
      stroke: TC.types[r.type],
      "stroke-width": 1.2,
      "stroke-opacity": .3,
      "data-from": r.from,
      "data-to": r.to,
      "data-type": r.type
    });
    const tip = el("title", {});
    tip.textContent = `${r.from} ${TYPE_LABEL[r.type]} ${r.to}：${r.note || ""}`;
    path.appendChild(tip);
    edgesLayer.appendChild(path);
  });
  graph.appendChild(el("line", { x1: 20, y1: BASE, x2: width - 20, y2: BASE, stroke: TC.line, "stroke-width": 1 }));
  NODES.forEach(n => {
    const x = xOf(n.id);
    const g = el("g", { class: "gnode", "data-id": n.id, tabindex: 0 });
    const hit = el("rect", { x: x - 18, y: BASE - 16, width: 36, height: 68, fill: "transparent", style: "cursor:pointer" });
    const dot = el("circle", { cx: x, cy: BASE, r: 5, fill: TC.surface, stroke: TC.ink, "stroke-width": 1.4 });
    const label = el("text", { x: x, y: BASE + 28, "text-anchor": "middle", "font-size": 11, "font-family": "ui-monospace,Consolas,monospace", fill: TC.muted });
    label.textContent = n.id;
    g.appendChild(hit);
    g.appendChild(dot);
    g.appendChild(label);
    g.addEventListener("mouseenter", () => { if (!pinned) showNode(n.id); });
    g.addEventListener("mouseleave", () => { if (!pinned) showNode(null); });
    g.addEventListener("focus", () => { if (!pinned) showNode(n.id); });
    g.addEventListener("click", () => { pinned = pinned === n.id ? null : n.id; showNode(pinned); });
    g.addEventListener("keydown", (ev) => { if (ev.key === "Enter" || ev.key === " ") { ev.preventDefault(); pinned = pinned === n.id ? null : n.id; showNode(pinned); } });
    nodesLayer.appendChild(g);
  });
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
  if (cgSearch) {
    cgSearch.addEventListener("input", () => {
      cgQuery = cgSearch.value;
      applyConceptFilters();
    });
  }
}

function showNode(id) {
  activeNode = id;
  const neighborMap = new Map();
  if (id) {
    RELATIONS.forEach(r => {
      if (activeType && r.type !== activeType) return;
      if (r.from === id) neighborMap.set(r.to, { type: r.type, dir: "out" });
      else if (r.to === id) neighborMap.set(r.from, { type: r.type, dir: "in" });
    });
  }
  if (conceptMatrix) {
    conceptMatrix.querySelectorAll(".cnode").forEach(btn => {
      const nid = btn.dataset.id;
      const isSelf = nid === id;
      const nb = neighborMap.get(nid);
      btn.classList.toggle("is-active", isSelf);
      btn.classList.toggle("is-neighbor", !!nb);
      btn.classList.toggle("is-dim", !!(id && !isSelf && !nb));
      const relEl = btn.querySelector(".cnode-rel");
      if (nb) {
        btn.style.setProperty("--rc", `var(--c-${nb.type})`);
        if (relEl) relEl.textContent = (nb.dir === "out" ? "→ " : "← ") + TYPE_LABEL[nb.type];
      } else {
        btn.style.removeProperty("--rc");
        if (relEl) relEl.textContent = "";
      }
    });
  }
  graph.querySelectorAll("path").forEach(p => {
    const touches = id && (p.dataset.from === id || p.dataset.to === id);
    const typeOk = !activeType || p.dataset.type === activeType;
    let opacity = .3;
    if (activeType) opacity = p.dataset.type === activeType ? .85 : .07;
    if (id) opacity = touches && typeOk ? 1 : (activeType && p.dataset.type === activeType ? .1 : .06);
    p.setAttribute("stroke-opacity", opacity);
    p.setAttribute("stroke-width", touches && typeOk ? 2 : 1.2);
    p.classList.toggle("flow", !!(touches && typeOk));
  });
  graph.querySelectorAll(".gnode").forEach(g => {
    const nid = g.dataset.id;
    const on = nid === id || neighborMap.has(nid);
    const dot = g.querySelector("circle");
    dot.setAttribute("fill", nid === id ? TC.accent : (on ? TC.soft : TC.surface));
    dot.setAttribute("stroke", nid === id ? TC.accent : TC.ink);
    dot.setAttribute("r", nid === id ? 6.5 : 5);
    g.querySelector("text").setAttribute("fill", nid === id ? TC.ink : TC.muted);
    g.setAttribute("opacity", id && !on ? .42 : 1);
  });
  renderDetail(id);
  vibeDetailSwap();
}

function renderDetail(id) {
  if (!id) {
    const range = NODES.length ? `${NODES[0].id}–${NODES[NODES.length - 1].id}` : "";
    detail.innerHTML = `<div class="nd-top"><span class="nd-id">${escHtml(range)}</span><span class="nd-domain">${NODES.length} 个概念 · ${RELATIONS.length} 条关系</span></div>
      <h3 class="nd-title">选择一个概念查看详情</h3>
      <p class="nd-purpose">左侧按 9 个领域分组列出了全部概念。悬停可快速预览，点击锁定后可查看它的触发条件、输入产出与上下游依赖，并直接点击跳转。</p>
      <div class="nd-row"><span>筛选</span><span>点上方 6 类关系按钮，或输入关键词缩小范围。</span></div>`;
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
  detail.innerHTML = `<div class="nd-top"><span class="nd-id">${escHtml(n.id)}</span><span class="nd-domain">${escHtml(n.domain)} · ${escHtml(n.status)}</span></div>
    <h3 class="nd-title">${escHtml(n.title)}</h3>
    <p class="nd-purpose">${escHtml(n.purpose)}</p>
    <div class="nd-row"><span>触发</span><span>${escHtml(n.trigger)}</span></div>
    <div class="nd-row"><span>输入</span><span>${escHtml(n.inputs.join(" · "))}</span></div>
    <div class="nd-row"><span>产出</span><span>${escHtml(n.outputs.join(" · "))}</span></div>
    ${rels ? `<p class="nd-rel-head">关联概念（点击跳转 · ${matchedRels.length}）</p><ul class="nd-rel">${rels}</ul>` : ""}
    <p class="nd-src">${escHtml(n.source)}<br>${escHtml(n.evidence)}</p>
    ${pinned === id ? `<button type="button" class="nd-unpin" data-unpin>取消固定</button>` : ""}`;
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
function setRdFs(level, save) {
  const lv = FS_LEVELS[level] ? level : "md";
  if (rdDoc) rdDoc.style.setProperty("--rd-fs", FS_LEVELS[lv]);
  fsButtons.forEach(b => b.setAttribute("aria-pressed", b.dataset.rdfs === lv ? "true" : "false"));
  if (save) { try { localStorage.setItem(FS_KEY, lv); } catch (e) {} }
}
fsButtons.forEach(b => b.addEventListener("click", () => setRdFs(b.dataset.rdfs, true)));
let initFs = "md";
try { initFs = localStorage.getItem(FS_KEY) || "md"; } catch (e) {}
setRdFs(initFs, false);
const topSearchLabel = document.getElementById("topSearchLabel");
if (topSearchLabel) topSearchLabel.textContent = "搜索文档与全文";
let currentDoc = null;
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
  return `<a href="${escAttr(ghRepoHref(path + rawHash))}" target="_blank" rel="noopener noreferrer" title="在 GitHub 查看该文件（未内嵌到单页阅读器）">${labelHtml} ↗</a>`;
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
    rdLib.innerHTML = `<div class="rd-hits"><p class="rd-hits-sum">没有匹配「${escHtml(q)}」的文档</p></div>`;
    rdLive.textContent = `没有匹配「${q}」的文档`;
    return;
  }
  const total = results.reduce((s, r) => s + r.count, 0);
  const top = results.slice(0, 40);
  rdLive.textContent = `${results.length} 份文档，${total} 处匹配`;
  rdLib.innerHTML = `<div class="rd-hits"><p class="rd-hits-sum">${results.length} 份文档 · ${total} 处匹配</p>` +
    top.map(r => `<button type="button" class="rd-hit" data-doc="${escAttr(r.p)}"><b>${escHtml(r.at.l)}</b><small>${escHtml(r.at.g)}</small>${r.snips.map(s => `<p>${s}</p>`).join("")}</button>`).join("") +
    `</div>`;
}

function scrollToHeading(id) {
  const el = document.getElementById(id);
  if (!el) return;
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
  rdMeta.innerHTML = `<span>${chars} 字</span><span>约 ${mins} 分钟</span><span class="rd-rem" id="rdRem">${READ_SET.has(path) ? "已读完 ✓" : "还剩约 " + mins + " 分钟"}</span><span>作者 池鱼cy</span><a class="rd-gh" href="${escAttr(ghRepoHref(path))}" target="_blank" rel="noopener noreferrer">GitHub 原文 ↗</a><a class="rd-gh" href="${REPO_URL}/issues/new?template=content_or_bug.yml" target="_blank" rel="noopener noreferrer">提勘误 ↗</a>`;
  rdContent.innerHTML = html;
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

  const jumpBtn = t.closest("[data-jump]");
  if (jumpBtn) {
    const targetId = jumpBtn.dataset.jump;
    if (targetId && NODE_BY_ID[targetId]) {
      pinned = targetId;
      showNode(targetId);
      const card = conceptMatrix ? conceptMatrix.querySelector(`.cnode[data-id="${targetId}"]`) : null;
      if (card && !card.hidden) card.scrollIntoView({ behavior: reducedMotion() ? "auto" : "smooth", block: "nearest" });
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
  if (localClean && !/\.md$/i.test(localClean)) {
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
    `<section class="doc-stations-panel"><div class="doc-stations-panel-head"><h3>十站讲义与配套材料</h3><span>点站名或「读讲义」进入正文，右侧直达锚点、失败样本与诊断题</span></div>${stageHtml}</section>` +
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
  syncHeader();
  update();
}

/* ---------- 初始化 ---------- */
renderStations();
readThemeColors();
buildConceptMatrix();
buildGraph();
buildLegend();
setConceptView("matrix");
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
  document.querySelectorAll(".stats > div, .sec-head, .layers, .graph-layout, .pl-tools, .pl-res > div, .footnote, .outside").forEach(function (el) {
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
  targets.forEach(function (el) {
    if (el.dataset.vibe === "1") return;
    el.dataset.vibe = "1";
    const r = el.getBoundingClientRect();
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
      { kind: "搜索", label: "在文档阅读器里全文搜索", sub: DOC_COUNT + " 份文档", run: function () { close(false); openDocSearch(); } },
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
      ? [{ kind: "全文", label: "全文搜索「" + q + "」", sub: DOC_COUNT + " 份文档", run: function () { close(false); openDocSearch(q); } }].concat(all.actions)
      : all.actions;
    const pool = q
      ? all.sections.concat(actions, all.docs).map(function (c) { return { c: c, s: score(c, q.toLowerCase()) }; })
          .filter(function (x) { return x.s > 0; }).sort(function (a, b) { return b.s - a.s; })
          .slice(0, 40).map(function (x) { return x.c; })
      : all.sections.concat(actions, all.docs.slice(0, 8));
    items = pool;
    if (idx >= items.length) idx = Math.max(0, items.length - 1);
    if (!items.length) {
      list.innerHTML = '<li class="pal-empty">没有匹配「' + escHtml(q) + '」的章节、文档或命令</li>';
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
        a.setAttribute("aria-label", "打开「" + n.label + "」讲义");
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
