/* ADR-002 单渲染核心共享原语：供静态 workbench.html 与本地 studio/app.py 共同调用 */
(function () {
  const SVG_NS = "http://www.w3.org/2000/svg";
  const THEME_KEY = "llm-agent-big-study-theme";
  const FlowState = { IDLE: "idle", PLAYING: "playing", PAUSED: "paused", STEPPING: "stepping" };

  const ICO_PLAY = '<svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><polygon points="6 4 20 12 6 20 6 4"/></svg>';
  const ICO_PAUSE = '<svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="6" y="4" width="4" height="16" rx="1"/><rect x="14" y="4" width="4" height="16" rx="1"/></svg>';
  const ICO_STOP = '<svg class="ico" viewBox="0 0 24 24" width="14" height="14" fill="none" stroke="currentColor" stroke-width="1.9" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><rect x="5" y="5" width="14" height="14" rx="2"/></svg>';

  function svgEl(tag, attrs, parent) {
    const e = document.createElementNS(SVG_NS, tag);
    if (attrs) {
      for (const k in attrs) e.setAttribute(k, attrs[k]);
    }
    if (parent) parent.appendChild(e);
    return e;
  }

  function esc(s) {
    return String(s == null ? "" : s).replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
  }

  function applyTheme(theme, save) {
    const next = theme === "night" ? "night" : "light";
    document.documentElement.dataset.theme = next;
    const btn = document.getElementById("btn-theme");
    if (btn) {
      btn.setAttribute("aria-pressed", String(next === "night"));
      btn.title = next === "night" ? "切换到浅色主题" : "切换到深色主题";
    }
    if (save) { try { localStorage.setItem(THEME_KEY, next); } catch (e) {} }
  }

  function createFlowState(extra) {
    const st = Object.assign(
      { state: FlowState.IDLE, step: -1, speed: 1, token: 0, rafs: new Set(), timers: new Set(), waiters: new Set(), particles: new Set() },
      extra || {}
    );
    Object.defineProperty(st, "running", { get() { return this.state !== FlowState.IDLE; } });
    return st;
  }

  function waitMs(flowState, ms) {
    return new Promise(resolve => {
      const cancel = () => { clearTimeout(timer); flowState.timers.delete(timer); flowState.waiters.delete(cancel); resolve(false); };
      const timer = setTimeout(() => { flowState.timers.delete(timer); flowState.waiters.delete(cancel); resolve(true); }, ms / flowState.speed);
      flowState.timers.add(timer); flowState.waiters.add(cancel);
    });
  }

  function clearFlowAsync(flowState) {
    const w = flowState.wake; flowState.wake = null; if (w) w();
    flowState.waiters.forEach(fn => fn()); flowState.waiters.clear();
    flowState.timers.forEach(clearTimeout); flowState.timers.clear();
    flowState.rafs.forEach(cancelAnimationFrame); flowState.rafs.clear();
    flowState.particles.forEach(p => p.remove()); flowState.particles.clear();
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

  window.WBShared = {
    SVG_NS, THEME_KEY, FlowState, ICO_PLAY, ICO_PAUSE, ICO_STOP,
    svgEl, esc, applyTheme, createFlowState, waitMs, clearFlowAsync, fitSvg, positionTooltip,
  };
})();
