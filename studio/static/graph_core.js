(function () {
  "use strict";

  const SVGNS = "http://www.w3.org/2000/svg";
  const SANS_FAM = '"Segoe UI Variable Text", "Segoe UI", "MiSans", "Noto Sans SC", "PingFang SC", "Microsoft YaHei UI", "Microsoft YaHei", system-ui, sans-serif';
  const MONO_FAM = '"Cascadia Mono", "SF Mono", "Consolas", "Liberation Mono", monospace';
  let _ctx = null;
  let _lastFont = "";
  const _twCache = new Map();

  function el(tag, attrs, parent) {
    const e = document.createElementNS(SVGNS, tag);
    for (const k in attrs) e.setAttribute(k, attrs[k]);
    if (parent) parent.appendChild(e);
    return e;
  }

  function familyStr(family) {
    return family === "mono" ? MONO_FAM : SANS_FAM;
  }

  function textWidth(str, fontSize = 14, weight = 400, family = "sans", italic = false) {
    str = String(str == null ? "" : str);
    if (!str) return 0;
    const key = `${italic ? 1 : 0}|${weight}|${fontSize}|${family}|${str}`;
    const cached = _twCache.get(key);
    if (cached !== undefined) return cached;
    let out = 0;
    if (typeof document !== "undefined") {
      if (!_ctx) {
        try { _ctx = document.createElement("canvas").getContext("2d"); } catch (e) { _ctx = false; }
      }
      if (_ctx) {
        const font = `${italic ? "italic " : ""}${weight} ${fontSize}px ${familyStr(family)}`;
        if (font !== _lastFont) { _ctx.font = font; _lastFont = font; }
        const w = _ctx.measureText(str).width;
        if (w > 0) out = w * 1.02 + 0.6;
      }
    }
    if (!out) {
      let width = 0;
      for (const ch of str) {
        width += ch.charCodeAt(0) > 127 ? fontSize : fontSize * (family === "mono" ? 0.62 : 0.58);
      }
      out = width * 1.05;
    }
    if (_twCache.size > 20000) _twCache.clear();
    _twCache.set(key, out);
    return out;
  }

  function truncateText(str, maxWidth, fontSize = 14, weight = 400, family = "sans", italic = false) {
    str = String(str == null ? "" : str);
    if (!str || maxWidth <= 8) return "";
    if (textWidth(str, fontSize, weight, family, italic) <= maxWidth) return str;
    let lo = 0, hi = str.length;
    while (lo < hi) {
      const mid = Math.ceil((lo + hi) / 2);
      if (textWidth(str.slice(0, mid) + "…", fontSize, weight, family, italic) <= maxWidth) lo = mid;
      else hi = mid - 1;
    }
    return str.slice(0, lo) + "…";
  }

  function isBreakAfter(ch) {
    return ch === " " || ch === "," || ch === ";" || ch === "+" || ch === "=" ||
      ch === "/" || ch === "→" || ch === "·" || ch === "，" || ch === "、" || ch === "-";
  }

  function wrapText(str, maxWidth, maxLines, fontSize, weight, family, italic = false) {
    str = String(str == null ? "" : str).trim();
    if (!str) return [];
    const lines = [];
    let rest = str;
    while (rest.length && lines.length < maxLines) {
      if (textWidth(rest, fontSize, weight, family, italic) <= maxWidth) {
        lines.push(rest);
        rest = "";
        break;
      }
      let acc = "", cut = 0, lastBreak = -1;
      for (let i = 0; i < rest.length; i++) {
        const next = acc + rest[i];
        if (textWidth(next, fontSize, weight, family, italic) > maxWidth) break;
        acc = next;
        cut = i + 1;
        if (isBreakAfter(rest[i])) lastBreak = i + 1;
      }
      let useCut = cut;
      if (lines.length === maxLines - 1) {
        lines.push(truncateText(rest, maxWidth, fontSize, weight, family, italic));
        return lines;
      }
      if (lastBreak > Math.floor(cut * 0.5)) useCut = lastBreak;
      if (useCut <= 0) useCut = 1;
      lines.push(rest.slice(0, useCut).trimEnd());
      rest = rest.slice(useCut).trimStart();
    }
    return lines;
  }

  function prepareNode(orig, idPrefix) {
    const n = Object.assign({}, orig);
    const compact = orig.w < 110;
    const pad = compact ? 10 : 14;
    const labSize = compact ? 12.5 : 14;
    const enSize = compact ? 10 : 11;
    let w = Math.max(orig.w, compact ? 96 : 168);
    const rawSh = orig.shape == null ? "" : String(orig.shape);
    const rawEn = orig.en == null ? "" : String(orig.en);
    if (!compact && rawSh.length >= 22) w = Math.max(w, 196);
    if (!compact && rawSh.length >= 38) w = Math.max(w, 220);
    n.w = Math.min(w, 256);
    n._pad = pad;
    n._maxW = n.w - pad * 2 - 2;
    n._labSize = labSize;
    n._enSize = enSize;
    n._badgeStr = orig.badge != null && orig.badge !== "" ? String(orig.badge) : "";
    n._label = truncateText(n.label, n._maxW, labSize, 600, "sans");
    n._enLines = wrapText(rawEn, n._maxW, 2, enSize, 400, "sans", true);
    n._shLines = wrapText(rawSh, n._maxW, 3, 10, 500, "mono", false);

    const labelY = n._badgeStr ? 42 : 28;
    let lastBase = labelY;
    if (n._enLines.length) lastBase = labelY + 20 + (n._enLines.length - 1) * 17;
    if (n._shLines.length) lastBase = lastBase + (n._enLines.length ? 20 : 21) + (n._shLines.length - 1) * 14;
    n._labelY = labelY;
    n._needH = lastBase + 16;
    n.h = Math.max(orig.h, n._needH);
    n._clipId = `${idPrefix}-${String(n.id).replace(/[^a-zA-Z0-9_-]/g, "_")}`;
    return n;
  }

  function overlap1D(a0, a1, b0, b1) {
    return Math.min(a1, b1) - Math.max(a0, b0);
  }

  function computeBands(nodes, byOriginalY) {
    const sorted = [...nodes].sort((a, b) => byOriginalY[a.id] - byOriginalY[b.id]);
    const bands = [];
    for (const n of sorted) {
      let band = null;
      for (const b of bands) {
        if (overlap1D(n.y, n.y + n.h, b.y0, b.y1) > -4 || Math.abs((n.y + n.h / 2) - b.cy) < 30) {
          band = b;
          break;
        }
      }
      if (!band) {
        band = { nodes: [n], y0: n.y, y1: n.y + n.h, cy: n.y + n.h / 2, minY: n.y, origCy: n.y + n.h / 2 };
        bands.push(band);
      } else {
        band.nodes.push(n);
        band.y0 = Math.min(band.y0, n.y);
        band.y1 = Math.max(band.y1, n.y + n.h);
        band.minY = Math.min(band.minY, n.y);
        band.cy = (band.cy + n.y + n.h / 2) / 2;
      }
    }
    bands.sort((a, b) => a.origCy - b.origCy);
    return bands;
  }

  function prepareLayout(g, svgId) {
    const nodes = g.nodes.map((orig, i) => prepareNode(orig, `${svgId}-clip-${i}`));
    const origById = {};
    g.nodes.forEach(n => { origById[n.id] = n; });
    const GAP_X = 76;
    const GAP_Y = 76;

    // Pairwise labeled-edge width lookup so horizontal labeled edges always have room for centered pills
    const pairLabelW = new Map();
    const pairKey = (a, b) => a < b ? `${a}|${b}` : `${b}|${a}`;
    (g.edges || []).forEach(e => {
      if (!e.label) return;
      const disp = truncateText(String(e.label), 128, 10.5, 500, "sans");
      const w = textWidth(disp, 10.5, 500, "sans");
      const k = pairKey(e.src, e.dst);
      pairLabelW.set(k, Math.max(pairLabelW.get(k) || 0, w));
    });
    const minGapX = (prev, cur) => {
      if (!prev) return GAP_X;
      const lw = pairLabelW.get(pairKey(prev.id, cur.id)) || 0;
      return lw > 0 ? Math.max(GAP_X, Math.ceil(lw + 44)) : GAP_X;
    };

    const bands = computeBands(nodes, id => origById[id].y + origById[id].h / 2);
    let serpentineDone = false;
    if (bands.length === 1 && bands[0].nodes.length >= 7) {
      const row = [...bands[0].nodes].sort((a, b) => origById[a.id].x - origById[b.id].x);
      const cols = 4;
      const colWs = [];
      for (let c = 0; c < cols; c++) colWs[c] = 0;
      row.forEach((n, i) => { const c = i < 4 ? i : 7 - i; colWs[c] = Math.max(colWs[c], n.w); });
      const row1 = row.slice(0, 4);
      const row2 = row.slice(4);
      // Compute shared column gaps using max labeled-edge width across BOTH rows so turn-around columns align exactly
      const colX = [];
      let cx = 28;
      for (let c = 0; c < cols; c++) {
        colX[c] = cx;
        let gap = Math.max(GAP_X, 76);
        if (c < cols - 1) {
          if (row1[c] && row1[c + 1]) gap = Math.max(gap, minGapX(row1[c], row1[c + 1]));
          const r2Left = row2[3 - c], r2Right = row2[3 - (c + 1)];
          if (r2Left && r2Right) gap = Math.max(gap, minGapX(r2Left, r2Right));
        }
        cx += colWs[c] + gap;
      }
      const r1Y = 48;
      row1.forEach((n, c) => { n.x = colX[c] + (colWs[c] - n.w) / 2; n.y = r1Y; n._band = 0; n._dyOff = 0; });
      const r2Y = r1Y + Math.max(...row1.map(n => n.h)) + 96;
      row2.forEach((n, idx) => {
        const c = 3 - idx;
        n.x = colX[c] + (colWs[c] - n.w) / 2;
        n.y = r2Y;
        n._band = 1;
        n._dyOff = 0;
      });
      serpentineDone = true;
    }

    let workBands;
    if (serpentineDone) {
      workBands = [0, 1].map(bi => {
        const list = nodes.filter(n => n._band === bi).sort((a, b) => a.x - b.x);
        const baseY = Math.min(...list.map(n => n.y));
        list.forEach(n => { n._dyOff = n.y - baseY; });
        return { list, baseY };
      });
    } else {
      const origBands = computeBands(nodes.map(n => Object.assign({}, n, { y: origById[n.id].y, h: origById[n.id].h })), id => origById[id].y + origById[id].h / 2);
      const bandIndexById = {};
      origBands.forEach((b, bi) => b.nodes.forEach(n => { bandIndexById[n.id] = bi; }));
      workBands = origBands.map((b, bi) => {
        const list = nodes.filter(n => bandIndexById[n.id] === bi).sort((a, b2) => origById[a.id].x - origById[b2.id].x || origById[a.id].y - origById[b2.id].y);
        const minOrigY = Math.min(...list.map(n => origById[n.id].y));
        list.forEach(n => { n._dyOff = origById[n.id].y - minOrigY; });
        return { list, baseY: minOrigY };
      });
    }

    if (!serpentineDone) {
      for (const wb of workBands) {
        let prevNode = null;
        wb.list.forEach(n => {
          const x = prevNode ? Math.max(n.x, prevNode.x + prevNode.w + minGapX(prevNode, n)) : n.x;
          n.x = x;
          prevNode = n;
        });
      }
    }

    for (let i = 1; i < workBands.length; i++) {
      const wb = workBands[i];
      let needed = wb.baseY;
      for (let j = 0; j < i; j++) {
        const prev = workBands[j];
        for (const n of wb.list) {
          for (const u of prev.list) {
            if (overlap1D(n.x - 28, n.x + n.w + 28, u.x, u.x + u.w) > 0) {
              needed = Math.max(needed, prev.baseY + u._dyOff + u.h + GAP_Y - n._dyOff);
            }
          }
        }
      }
      wb.baseY = needed;
    }

    for (const wb of workBands) {
      // Vertically center nodes in the same band whose original vertical centers are close
      // (eliminates 2–15px stair-step jogs on horizontal edges in Transformer / ResNet / etc.)
      const centerGroups = [];
      for (const n of wb.list) {
        const orig = origById[n.id];
        const origCy = orig.y + orig.h / 2;
        let grp = centerGroups.find(cg => Math.abs(cg.avgCy - origCy) <= 28);
        if (!grp) {
          grp = { sumCy: origCy, count: 1, avgCy: origCy, nodes: [n] };
          centerGroups.push(grp);
        } else {
          grp.nodes.push(n);
          grp.sumCy += origCy;
          grp.count += 1;
          grp.avgCy = grp.sumCy / grp.count;
        }
      }
      for (const grp of centerGroups) {
        const minDy = Math.min(...grp.nodes.map(n => n._dyOff));
        const maxH = Math.max(...grp.nodes.map(n => n.h));
        const targetCy = wb.baseY + minDy + maxH / 2;
        for (const n of grp.nodes) {
          n.y = Math.round(targetCy - n.h / 2);
        }
      }
    }

    if (!serpentineDone) {
      const colGroups = {};
      const bandOfNode = {};
      workBands.forEach((wb, bi) => wb.list.forEach(n => { bandOfNode[n.id] = bi; }));
      nodes.forEach(n => {
        const bucket = Math.round(origById[n.id].x / 24);
        (colGroups[bucket] = colGroups[bucket] || []).push(n);
      });
      const linkedGroups = Object.values(colGroups).filter(g => new Set(g.map(n => bandOfNode[n.id])).size > 1 && g.length >= 2);
      for (let pass = 0; pass < 3; pass++) {
        for (const g of linkedGroups) {
          // Align vertical columns to the rightmost center so stacked heads (e.g. YOLO P3/P4/P5) stay cleanly aligned
          const maxCx = Math.max(...g.map(n => n.x + n.w / 2));
          g.forEach(n => { n.x = maxCx - n.w / 2; });
        }
        for (const wb of workBands) {
          const sorted = [...wb.list].sort((a, b) => a.x - b.x);
          for (let i = 1; i < sorted.length; i++) {
            const prev = sorted[i - 1], cur = sorted[i];
            const reqGap = minGapX(prev, cur);
            if (cur.x < prev.x + prev.w + reqGap) cur.x = prev.x + prev.w + reqGap;
          }
        }
      }
    }

    for (let pass = 0; pass < 4; pass++) {
      for (let i = 0; i < nodes.length; i++) {
        for (let j = i + 1; j < nodes.length; j++) {
          const a = nodes[i], b = nodes[j];
          const ox = overlap1D(a.x, a.x + a.w, b.x, b.x + b.w);
          const oy = overlap1D(a.y, a.y + a.h, b.y, b.y + b.h);
          if (ox > -24 && oy > -24) {
            const needY = oy + 40;
            if (needY > 0 && (ox <= -24 || needY < (ox + 24))) {
              const bAbove = (origById[a.id].y + origById[a.id].h / 2) < (origById[b.id].y + origById[b.id].h / 2);
              if (bAbove) b.y += needY / 2, a.y -= needY / 2;
              else a.y += needY / 2, b.y -= needY / 2;
            } else if (ox + 40 > 0) {
              const needX = ox + 40;
              const aLeft = (origById[a.id].x + origById[a.id].w / 2) <= (origById[b.id].x + origById[b.id].w / 2);
              if (aLeft) b.x += needX / 2, a.x -= needX / 2;
              else a.x += needX / 2, b.x -= needX / 2;
            }
          }
        }
      }
    }

    const minX = Math.min(...nodes.map(n => n.x));
    const minY = Math.min(...nodes.map(n => n.y));
    const dx = 28 - minX;
    const dy = 48 - minY;
    nodes.forEach(n => { n.x = Math.round(n.x + dx); n.y = Math.round(n.y + dy); });
    return nodes;
  }

  function drawNodeContent(node, n) {
    const pad = n._pad;
    const clip = el("clipPath", { id: n._clipId }, node);
    el("rect", { width: n.w, height: n.h, rx: 10 }, clip);
    const inner = el("g", { "clip-path": `url(#${n._clipId})` }, node);
    el("rect", { width: n.w, height: n.h, rx: 10, class: "node-box" }, inner);

    if (n._badgeStr) {
      const bwFull = textWidth(n._badgeStr, 10, 600, "sans") + 14;
      const bw = Math.max(24, Math.min(bwFull, n.w - 16));
      const bx = n.w - bw - 8;
      el("rect", { x: bx, y: 7, width: bw, height: 17, rx: 8.5, class: "badge-bg" }, inner);
      const b = el("text", { x: bx + bw / 2, y: 19, "text-anchor": "middle", class: "node-badge" }, inner);
      b.textContent = truncateText(n._badgeStr, bw - 10, 10, 600, "sans");
    }

    const lab = el("text", { x: pad, y: n._labelY, class: "node-label" }, inner);
    if (n.w < 130) lab.style.fontSize = n._labSize + "px";
    lab.textContent = n._label;

    if (n._enLines.length) {
      n._enLines.forEach((line, i) => {
        const en = el("text", { x: pad, y: n._labelY + 20 + i * 17, class: "node-en" }, inner);
        if (n.w < 130) en.style.fontSize = n._enSize + "px";
        en.textContent = line;
      });
    }

    if (n._shLines.length) {
      const startY = n._enLines.length
        ? n._labelY + 20 + (n._enLines.length - 1) * 17 + 20
        : n._labelY + 21;
      n._shLines.forEach((line, i) => {
        const sh = el("text", { x: pad, y: startY + i * 14, class: "node-shape" }, inner);
        sh.textContent = line;
      });
    }

    const title = document.createElementNS(SVGNS, "title");
    title.textContent = [n.label, n.en || "", n.shape || ""].filter(Boolean).join(" · ");
    node.appendChild(title);
  }

  function anchorPoint(n, side, frac = 0.5) {
    if (side === "l") return { x: n.x, y: n.y + frac * n.h, nx: -1, ny: 0 };
    if (side === "r") return { x: n.x + n.w, y: n.y + frac * n.h, nx: 1, ny: 0 };
    if (side === "t") return { x: n.x + frac * n.w, y: n.y, nx: 0, ny: -1 };
    return { x: n.x + frac * n.w, y: n.y + n.h, nx: 0, ny: 1 };
  }

  function pointInRects(pt, rects) {
    for (const r of rects) {
      if (pt.x > r.x0 && pt.x < r.x1 && pt.y > r.y0 && pt.y < r.y1) return true;
    }
    return false;
  }

  function round(v) { return Math.round(v * 10) / 10; }

  function segHitsRect(a, b, r) {
    if (Math.abs(a.y - b.y) < 0.01) {
      const y = a.y;
      if (y <= r.y0 || y >= r.y1) return false;
      const x0 = Math.min(a.x, b.x), x1 = Math.max(a.x, b.x);
      return x1 > r.x0 && x0 < r.x1;
    }
    if (Math.abs(a.x - b.x) < 0.01) {
      const x = a.x;
      if (x <= r.x0 || x >= r.x1) return false;
      const y0 = Math.min(a.y, b.y), y1 = Math.max(a.y, b.y);
      return y1 > r.y0 && y0 < r.y1;
    }
    return true;
  }

  function pathValid(pts, obstacles) {
    for (let i = 1; i < pts.length; i++) {
      const a = pts[i - 1], b = pts[i];
      if (Math.hypot(b.x - a.x, b.y - a.y) < 0.5) continue;
      if (Math.abs(a.x - b.x) > 0.5 && Math.abs(a.y - b.y) > 0.5) return false;
      for (const r of obstacles) {
        if (segHitsRect(a, b, r)) return false;
      }
    }
    return true;
  }

  function pointsToD(pts) {
    const raw = [];
    for (let i = 0; i < pts.length; i++) {
      const p = { x: Math.round(pts[i].x * 10) / 10, y: Math.round(pts[i].y * 10) / 10 };
      const last = raw[raw.length - 1];
      if (last) {
        if (Math.abs(p.x - last.x) <= 2) p.x = last.x;
        else if (Math.abs(p.y - last.y) <= 2) p.y = last.y;
      }
      if (!last || Math.hypot(p.x - last.x, p.y - last.y) > 0.5) raw.push(p);
    }
    // Collapse redundant collinear vertices so rounded corners stay crisp
    const clean = [];
    for (let i = 0; i < raw.length; i++) {
      const p = raw[i];
      if (clean.length >= 2) {
        const a = clean[clean.length - 2], b = clean[clean.length - 1];
        const sameX = Math.abs(a.x - b.x) < 0.5 && Math.abs(b.x - p.x) < 0.5;
        const sameY = Math.abs(a.y - b.y) < 0.5 && Math.abs(b.y - p.y) < 0.5;
        if (sameX || sameY) {
          clean[clean.length - 1] = p;
          continue;
        }
      }
      clean.push(p);
    }
    if (clean.length < 2) return { d: "", pts: clean };
    let d = "M" + round(clean[0].x) + "," + round(clean[0].y);
    for (let i = 1; i < clean.length - 1; i++) {
      const prev = clean[i - 1], curr = clean[i], next = clean[i + 1];
      const v1x = curr.x - prev.x, v1y = curr.y - prev.y;
      const v2x = next.x - curr.x, v2y = next.y - curr.y;
      const len1 = Math.hypot(v1x, v1y), len2 = Math.hypot(v2x, v2y);
      const r = Math.min(12, len1 * 0.42, len2 * 0.42);
      if (r < 1.5) {
        d += " L" + round(curr.x) + "," + round(curr.y);
      } else {
        const sx = curr.x - (v1x / len1) * r;
        const sy = curr.y - (v1y / len1) * r;
        const ex = curr.x + (v2x / len2) * r;
        const ey = curr.y + (v2y / len2) * r;
        d += " L" + round(sx) + "," + round(sy) + " Q" + round(curr.x) + "," + round(curr.y) + " " + round(ex) + "," + round(ey);
      }
    }
    const last = clean[clean.length - 1];
    d += " L" + round(last.x) + "," + round(last.y);
    return { d: d, pts: clean };
  }

  function pathStats(pts, avoidPaths) {
    let len = 0, turns = 0;
    const prevDir = [0, 0];
    for (let i = 1; i < pts.length; i++) {
      const dx = pts[i].x - pts[i - 1].x, dy = pts[i].y - pts[i - 1].y;
      len += Math.hypot(dx, dy);
      const d = Math.abs(dx) > 0.5 ? [1, 0] : [0, 1];
      if (i > 1 && (d[0] !== prevDir[0] || d[1] !== prevDir[1])) turns++;
      prevDir[0] = d[0]; prevDir[1] = d[1];
    }
    let crossPen = 0;
    if (avoidPaths && avoidPaths.length) {
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1], b = pts[i];
        const aHoriz = Math.abs(a.y - b.y) < 0.5;
        const aVert = Math.abs(a.x - b.x) < 0.5;
        for (const other of avoidPaths) {
          for (let j = 1; j < other.length; j++) {
            const c = other[j - 1], e = other[j];
            const cHoriz = Math.abs(c.y - e.y) < 0.5;
            const cVert = Math.abs(c.x - e.x) < 0.5;
            // Collinear or near-parallel overlap penalty (strongly prevents overlapping bus lines)
            if (aHoriz && cHoriz) {
              const dy = Math.abs(a.y - c.y);
              if (dy < 12) {
                const ov = Math.min(Math.max(a.x, b.x), Math.max(c.x, e.x)) - Math.max(Math.min(a.x, b.x), Math.min(c.x, e.x));
                if (ov > 6) crossPen += dy < 3 ? 3200 : 480;
              }
            } else if (aVert && cVert) {
              const dx = Math.abs(a.x - c.x);
              if (dx < 12) {
                const ov = Math.min(Math.max(a.y, b.y), Math.max(c.y, e.y)) - Math.max(Math.min(a.y, b.y), Math.min(c.y, e.y));
                if (ov > 6) crossPen += dx < 3 ? 3200 : 480;
              }
            }
            const cross = (o, p, q) => (p.x - o.x) * (q.y - o.y) - (p.y - o.y) * (q.x - o.x);
            const d1 = cross(a, b, c), d2 = cross(a, b, e), d3 = cross(c, e, a), d4 = cross(c, e, b);
            if (((d1 > 0 && d2 < 0) || (d1 < 0 && d2 > 0)) && ((d3 > 0 && d4 < 0) || (d3 < 0 && d4 > 0))) {
              crossPen += 260;
            }
          }
        }
      }
    }
    return len + turns * 32 + crossPen;
  }

  function candidatePairs(s, d, edge) {
    const dx = (d.x + d.w / 2) - (s.x + s.w / 2);
    const dy = (d.y + d.h / 2) - (s.y + s.h / 2);
    const pref = (edge.anchor && edge.anchor.length === 2) ? edge.anchor : null;
    const pairs = [];
    const add = (a, b) => {
      if (!pairs.some(q => q[0] === a && q[1] === b)) pairs.push([a, b]);
    };

    if (pref) add(pref[0], pref[1]);

    if (Math.abs(dx) >= Math.abs(dy)) {
      if (dx >= 0) {
        add("r", "l"); add("b", "t"); add("r", "t"); add("b", "l"); add("t", "l");
      } else {
        add("l", "r"); add("t", "b"); add("l", "b"); add("b", "r"); add("t", "r");
      }
    } else {
      if (dy >= 0) {
        add("b", "t"); add("r", "l"); add("b", "l"); add("b", "r"); add("r", "t"); add("l", "t");
      } else {
        add("t", "b"); add("r", "l"); add("t", "l"); add("t", "r"); add("r", "b"); add("l", "b");
      }
    }

    if (dy > 40 && dx < 0) add("b", "b");
    if (dy < -40 && dx < 0) add("t", "t");
    add("b", "b"); add("t", "t");
    return pairs;
  }

  function buildOrthoCandidates(p1, p2, a0, a1, nodes, srcId, dstId, avoidPaths) {
    const DIRS = { r: [1, 0], l: [-1, 0], b: [0, 1], t: [0, -1] };
    const d1 = DIRS[a0], d2 = DIRS[a1];
    let stub = 22;
    if ((a0 === "r" && a1 === "l" && p2.x > p1.x) || (a0 === "l" && a1 === "r" && p1.x > p2.x)) {
      stub = Math.max(10, Math.min(22, Math.abs(p2.x - p1.x) * 0.32));
    } else if ((a0 === "b" && a1 === "t" && p2.y > p1.y) || (a0 === "t" && a1 === "b" && p1.y > p2.y)) {
      stub = Math.max(10, Math.min(22, Math.abs(p2.y - p1.y) * 0.32));
    }
    const s = { x: p1.x + d1[0] * stub, y: p1.y + d1[1] * stub };
    const e = { x: p2.x + d2[0] * stub, y: p2.y + d2[1] * stub };

    const obstacles = [];
    const allExpandedObstacles = [];
    const srcNode = nodes.find(n => n.id === srcId);
    const dstNode = nodes.find(n => n.id === dstId);
    for (const n of nodes) {
      const exp = { x0: n.x - 8, y0: n.y - 8, x1: n.x + n.w + 8, y1: n.y + n.h + 8 };
      allExpandedObstacles.push(exp);
      if (n.id !== srcId && n.id !== dstId) {
        obstacles.push(exp);
      }
    }
    // Also avoid source and destination interiors for stubs
    if (srcNode) obstacles.push({ x0: srcNode.x + 6, y0: srcNode.y + 6, x1: srcNode.x + srcNode.w - 6, y1: srcNode.y + srcNode.h - 6 });
    if (dstNode) obstacles.push({ x0: dstNode.x + 6, y0: dstNode.y + 6, x1: dstNode.x + dstNode.w - 6, y1: dstNode.y + dstNode.h - 6 });

    const isSegFree = (a, b, strictAll) => {
      if (Math.abs(a.x - b.x) > 0.5 && Math.abs(a.y - b.y) > 0.5) return false;
      const list = strictAll ? allExpandedObstacles : obstacles;
      for (const r of list) {
        if (segHitsRect(a, b, r)) return false;
      }
      return true;
    };

    const midList = [];
    // Direct straight line if nearly aligned (snaps <= 10px offsets cleanly to straight if inside both node spans)
    if (Math.abs(p1.y - p2.y) <= 10 && ((a0 === "r" && a1 === "l" && p2.x > p1.x + 6) || (a0 === "l" && a1 === "r" && p1.x > p2.x + 6))) {
      const sy = Math.round((p1.y + p2.y) / 2);
      const inSrc = !srcNode || (sy >= srcNode.y + 12 && sy <= srcNode.y + srcNode.h - 12);
      const inDst = !dstNode || (sy >= dstNode.y + 12 && sy <= dstNode.y + dstNode.h - 12);
      const sp1 = { x: p1.x, y: sy }, sp2 = { x: p2.x, y: sy };
      if (inSrc && inDst && isSegFree(sp1, sp2, false)) {
        const conv = pointsToD([sp1, sp2]);
        const score = pathStats(conv.pts, avoidPaths);
        return { d: conv.d, pts: conv.pts, score: score, kind: "ortho" };
      }
    }
    if (Math.abs(p1.x - p2.x) <= 10 && ((a0 === "b" && a1 === "t" && p2.y > p1.y + 6) || (a0 === "t" && a1 === "b" && p1.y > p2.y + 6))) {
      const sx = Math.round((p1.x + p2.x) / 2);
      const inSrc = !srcNode || (sx >= srcNode.x + 12 && sx <= srcNode.x + srcNode.w - 12);
      const inDst = !dstNode || (sx >= dstNode.x + 12 && sx <= dstNode.x + dstNode.w - 12);
      const sp1 = { x: sx, y: p1.y }, sp2 = { x: sx, y: p2.y };
      if (inSrc && inDst && isSegFree(sp1, sp2, false)) {
        const conv = pointsToD([sp1, sp2]);
        const score = pathStats(conv.pts, avoidPaths);
        return { d: conv.d, pts: conv.pts, score: score, kind: "ortho" };
      }
    }
    // Same-side U-turn corridors (xyflow rule: corridor must lie strictly beyond BOTH stubs so arrowhead has full landing leg)
    if (a0 === "b" && a1 === "b") {
      const baseY = Math.max(s.y, e.y) + 6;
      for (const off of [0, 14, 28, 42]) {
        midList.push([s, { x: s.x, y: baseY + off }, { x: e.x, y: baseY + off }, e]);
      }
    } else if (a0 === "t" && a1 === "t") {
      const baseY = Math.min(s.y, e.y) - 6;
      for (const off of [0, 14, 28, 42]) {
        midList.push([s, { x: s.x, y: baseY - off }, { x: e.x, y: baseY - off }, e]);
      }
    } else if (a0 === "r" && a1 === "r") {
      const baseX = Math.max(s.x, e.x) + 6;
      for (const off of [0, 14, 28, 42]) {
        midList.push([s, { x: baseX + off, y: s.y }, { x: baseX + off, y: e.y }, e]);
      }
    } else if (a0 === "l" && a1 === "l") {
      const baseX = Math.min(s.x, e.x) - 6;
      for (const off of [0, 14, 28, 42]) {
        midList.push([s, { x: baseX - off, y: s.y }, { x: baseX - off, y: e.y }, e]);
      }
    }
    // Z/U-shape (2 turns) centered in corridor first, with wide parallel lane options
    const midX = (s.x + e.x) / 2, midY = (s.y + e.y) / 2;
    const laneOffsets = [0, -14, 14, -28, 28, -42, 42, -56, 56];
    const facingHoriz = (a0 === "r" && a1 === "l") || (a0 === "l" && a1 === "r");
    const facingVert = (a0 === "b" && a1 === "t") || (a0 === "t" && a1 === "b");
    if (facingVert) {
      for (const off of laneOffsets) {
        midList.push([s, { x: s.x, y: midY + off }, { x: e.x, y: midY + off }, e]);
      }
    }
    if (facingHoriz) {
      for (const off of laneOffsets) {
        midList.push([s, { x: midX + off, y: s.y }, { x: midX + off, y: e.y }, e]);
      }
    }
    // L-shape (1 turn)
    midList.push([s, { x: e.x, y: s.y }, e]);
    midList.push([s, { x: s.x, y: e.y }, e]);
    if (!facingHoriz) {
      for (const off of laneOffsets) {
        midList.push([s, { x: midX + off, y: s.y }, { x: midX + off, y: e.y }, e]);
      }
    }
    if (!facingVert) {
      for (const off of laneOffsets) {
        midList.push([s, { x: s.x, y: midY + off }, { x: e.x, y: midY + off }, e]);
      }
    }
    // Direct stub-to-stub if aligned
    midList.push([s, e]);

    // Outer detours (4 turns) via top/bottom/left/right channels
    const allX = nodes.flatMap(n => [n.x, n.x + n.w]);
    const allY = nodes.flatMap(n => [n.y, n.y + n.h]);
    const channelsX = [Math.min(...allX) - 40, Math.max(...allX) + 40];
    const channelsY = [Math.min(...allY) - 40, Math.max(...allY) + 40];
    for (const cx of channelsX) {
      midList.push([s, { x: cx, y: s.y }, { x: cx, y: e.y }, e]);
    }
    for (const cy of channelsY) {
      midList.push([s, { x: s.x, y: cy }, { x: e.x, y: cy }, e]);
    }

    let best = null;
    for (const mid of midList) {
      const full = [p1, ...mid, p2];
      let ok = true;
      for (let i = 1; i < full.length; i++) {
        const isInterior = i > 1 && i < full.length - 1;
        if (!isSegFree(full[i - 1], full[i], isInterior)) { ok = false; break; }
      }
      if (!ok) continue;

      const conv = pointsToD(full);
      if (conv.pts.length < 2) continue;
      // Enforce clean landing approach into arrowhead (prevents squished/crooked arrowheads on short stubs)
      const lastSegA = conv.pts[conv.pts.length - 2], lastSegB = conv.pts[conv.pts.length - 1];
      const lastLen = Math.hypot(lastSegB.x - lastSegA.x, lastSegB.y - lastSegA.y);
      const approachDot = (lastSegB.x - lastSegA.x) * (-d2[0]) + (lastSegB.y - lastSegA.y) * (-d2[1]);
      if (approachDot <= 0) continue;
      let stubPenalty = lastLen < 16 ? 1200 : 0;
      const firstSegA = conv.pts[0], firstSegB = conv.pts[1];
      const exitDot = (firstSegB.x - firstSegA.x) * d1[0] + (firstSegB.y - firstSegA.y) * d1[1];
      if (exitDot <= 0) continue;

      // extra penalty for going against natural flow direction
      let flowPenalty = 0;
      if (a0 === "r" && a1 === "r") flowPenalty += 60;
      if (a0 === "l" && a1 === "l") flowPenalty += 60;
      if (a0 === "t" && a1 === "t") flowPenalty += 50;
      if (a0 === "b" && a1 === "b") flowPenalty += 30;

      const score = pathStats(conv.pts, avoidPaths) + flowPenalty + stubPenalty;
      if (!best || score < best.score) {
        best = { d: conv.d, pts: conv.pts, score: score, kind: "ortho" };
      }
    }
    return best;
  }

  function routeOrthoBest(s, dNode, pairs, nodes, fracSrc, fracDst, avoidPaths, sideLock, prefAnchor) {
    let best = null, bestPair = null;
    for (let i = 0; i < pairs.length; i++) {
      const p = pairs[i];
      if (sideLock) {
        if (sideLock.a0 && p[0] !== sideLock.a0) continue;
        if (sideLock.a1 && p[1] !== sideLock.a1) continue;
      }
      const p1 = anchorPoint(s, p[0], fracSrc), p2 = anchorPoint(dNode, p[1], fracDst);
      const cand = buildOrthoCandidates(p1, p2, p[0], p[1], nodes, s.id, dNode.id, avoidPaths);
      if (cand) {
        const matchesPref = prefAnchor && p[0] === prefAnchor[0] && p[1] === prefAnchor[1];
        const prefPen = prefAnchor ? (matchesPref ? 0 : 180 + i * 4) : i * 4;
        cand.score += prefPen;
        if (!best || cand.score < best.score) { best = cand; bestPair = p; }
      }
    }
    if (!best && sideLock) {
      return routeOrthoBest(s, dNode, pairs, nodes, fracSrc, fracDst, avoidPaths, null, prefAnchor);
    }
    return { best: best, bestPair: bestPair };
  }

  function boxHitsSegment(box, a, b) {
    const pad = 2;
    const x0 = box.x0 - pad, y0 = box.y0 - pad, x1 = box.x1 + pad, y1 = box.y1 + pad;
    if (Math.abs(a.y - b.y) < 0.5) {
      const y = a.y;
      if (y < y0 || y > y1) return false;
      return Math.max(a.x, b.x) > x0 && Math.min(a.x, b.x) < x1;
    }
    if (Math.abs(a.x - b.x) < 0.5) {
      const x = a.x;
      if (x < x0 || x > x1) return false;
      return Math.max(a.y, b.y) > y0 && Math.min(a.y, b.y) < y1;
    }
    return false;
  }

  function placeEdgeLabels(edgeEntries, nodes, svg, textWidthFn, truncateFn) {
    let labelGroup = svg.querySelector("g.wb-edge-label-layer");
    if (labelGroup) labelGroup.remove();
    labelGroup = el("g", { class: "wb-edge-label-layer" }, svg);

    const nodeBoxes = nodes.map(n => ({ x0: n.x - 4, y0: n.y - 4, x1: n.x + n.w + 4, y1: n.y + n.h + 4 }));
    const placed = [];

    const overlapArea = (a, b) => {
      const w = Math.min(a.x1, b.x1) - Math.max(a.x0, b.x0);
      const h = Math.min(a.y1, b.y1) - Math.max(a.y0, b.y0);
      return w > 0 && h > 0 ? w * h : 0;
    };

    edgeEntries.forEach(function(item, itemIdx) {
      const label = item.label, pts = item.pts;
      if (!label || !pts || pts.length < 2) return;
      const full = String(label);
      const disp = truncateFn(full, 128, 10.5, 500, "sans");
      const bw = Math.ceil(textWidthFn(disp, 10.5, 500, "sans") + 16);
      const bh = 20;
      const endPt = pts[pts.length - 1];
      const startPt = pts[0];

      // Collect candidate positions anchored directly ON segments first, with tiny fallback offsets only
      const segs = [];
      for (let i = 1; i < pts.length; i++) {
        const a = pts[i - 1], b = pts[i];
        const segLen = Math.hypot(b.x - a.x, b.y - a.y);
        segs.push({ a, b, segLen, isHoriz: Math.abs(a.y - b.y) < 0.5 });
      }
      const usableSegs = segs.filter(sg => sg.segLen >= 22);
      const pickSegs = usableSegs.length ? usableSegs : segs;

      const candidates = [];
      for (const sg of pickSegs) {
        const tList = [0.48, 0.52, 0.42, 0.58, 0.34, 0.66, 0.26, 0.74];
        const perpOffsets = [0, -15, 15, -24, 24];
        for (const t of tList) {
          const px = sg.a.x + (sg.b.x - sg.a.x) * t;
          const py = sg.a.y + (sg.b.y - sg.a.y) * t;
          for (const off of perpOffsets) {
            const cx = sg.isHoriz ? px : px + off;
            const cy = sg.isHoriz ? py + off : py;
            candidates.push({ cx, cy, off, segLen: sg.segLen, isHoriz: sg.isHoriz, t });
          }
        }
      }

      let best = null, bestScore = Infinity;
      for (const c of candidates) {
        const box = { x0: c.cx - bw / 2, y0: c.cy - bh / 2, x1: c.cx + bw / 2, y1: c.cy + bh / 2 };
        let score = 0;

        for (const nb of nodeBoxes) {
          const ov = overlapArea(box, nb);
          if (ov > 0) score += 100000 + ov * 120;
        }
        for (const pb of placed) {
          const ov = overlapArea(box, pb);
          if (ov > 0) score += 80000 + ov * 90;
        }
        // Avoid covering the arrowhead tip or start port
        const tipBox = { x0: endPt.x - 10, y0: endPt.y - 10, x1: endPt.x + 10, y1: endPt.y + 10 };
        if (overlapArea(box, tipBox) > 0) score += 9000;
        const srcBox = { x0: startPt.x - 6, y0: startPt.y - 6, x1: startPt.x + 6, y1: startPt.y + 6 };
        if (overlapArea(box, srcBox) > 0) score += 4000;

        // Avoid sitting on OTHER edges' lines
        for (let k = 0; k < edgeEntries.length; k++) {
          if (k === itemIdx) continue;
          const oPts = edgeEntries[k].pts;
          for (let m = 1; m < oPts.length; m++) {
            if (boxHitsSegment(box, oPts[m - 1], oPts[m])) {
              score += 3500;
              break;
            }
          }
        }

        // Strongly prefer sitting directly ON the edge (off === 0)
        score += Math.abs(c.off) * 32;
        // Strongly prefer segments long enough to comfortably host the pill
        if (c.isHoriz && c.segLen >= bw + 14) score -= 140;
        else if (!c.isHoriz && c.segLen >= bh + 18) score -= 70;
        score -= Math.min(240, c.segLen) * 0.45;
        // Prefer centered along the segment (slightly toward source to give arrowhead breathing room)
        score += Math.abs(c.t - 0.48) * 45;

        if (score < bestScore) { bestScore = score; best = { cx: c.cx, cy: c.cy, box: box }; }
      }

      if (!best) return;
      placed.push(best.box);
      const gEl = el("g", { class: "edge-label-item", "data-src": item.sNode.id, "data-dst": item.dNode.id }, labelGroup);
      el("rect", {
        x: round(best.cx - bw / 2), y: round(best.cy - bh / 2),
        width: round(bw), height: bh, rx: bh / 2, class: "edge-label-bg"
      }, gEl);
      const t = el("text", {
        x: round(best.cx), y: round(best.cy),
        "text-anchor": "middle", "dominant-baseline": "central", class: "edge-label"
      }, gEl);
      t.textContent = disp;
      if (disp !== full) {
        const ti = document.createElementNS(SVGNS, "title");
        ti.textContent = full;
        gEl.appendChild(ti);
      }
    });
  }

  function drawGraph(svg, edgesG, nodesG, g, interactive, opts = {}) {
    edgesG.innerHTML = "";
    nodesG.innerHTML = "";
    const oldClips = svg.querySelectorAll("defs clipPath.wb-node-clip");
    oldClips.forEach(c => c.remove());
    let defs = svg.querySelector("defs");
    if (!defs) {
      defs = el("defs", {}, null);
      svg.insertBefore(defs, svg.firstChild);
    }

    const nodes = prepareLayout(g, svg.id || "wb");
    svg._wbNodes = nodes;
    const byId = {};
    nodes.forEach(n => { byId[n.id] = n; });
    const markerId = opts.marker || (svg.id === "stage" ? "arrow" : "subarrow");
    const incomingByDst = {}, outgoingBySrc = {};
    g.edges.forEach(e => {
      if (byId[e.src] && byId[e.dst]) {
        (incomingByDst[e.dst] = incomingByDst[e.dst] || []).push(byId[e.src]);
        (outgoingBySrc[e.src] = outgoingBySrc[e.src] || []).push(byId[e.dst]);
      }
    });
    const dstSideLocks = {}, srcSideLocks = {};
    Object.keys(incomingByDst).forEach(dstId => {
      const list = incomingByDst[dstId];
      if (list.length >= 3) {
        const d = byId[dstId];
        const dcy = d.y + d.h / 2;
        const left = list.filter(n => (n.x + n.w) <= d.x + 12).length;
        const right = list.filter(n => n.x >= (d.x + d.w) - 12).length;
        const above = list.filter(n => (n.y + n.h) <= d.y + 12).length;
        const below = list.filter(n => n.y >= (d.y + d.h) - 12).length;
        if (left >= list.length * 0.75) dstSideLocks[dstId] = "l";
        else if (right >= list.length * 0.75) dstSideLocks[dstId] = "r";
        else if (above >= list.length * 0.6) dstSideLocks[dstId] = "t";
        else if (below >= list.length * 0.6) dstSideLocks[dstId] = "b";
        void dcy;
      }
    });
    Object.keys(outgoingBySrc).forEach(srcId => {
      const list = outgoingBySrc[srcId];
      if (list.length >= 4) {
        const s = byId[srcId];
        const scx = s.x + s.w / 2;
        const right = list.filter(n => (n.x + n.w / 2) > scx + 12).length;
        const left = list.filter(n => (n.x + n.w / 2) < scx - 12).length;
        if (right >= list.length * 0.75) srcSideLocks[srcId] = "r";
        else if (left >= list.length * 0.75) srcSideLocks[srcId] = "l";
      }
    });
    const lockFor = (srcId, dstId, pref) => {
      const l = {};
      if (srcSideLocks[srcId] && !(pref && pref[0])) l.a0 = srcSideLocks[srcId];
      if (dstSideLocks[dstId] && !(pref && pref[1])) l.a1 = dstSideLocks[dstId];
      return (l.a0 || l.a1) ? l : null;
    };

    const plans = [];
    g.edges.forEach(e => {
      const a = byId[e.src], b = byId[e.dst];
      if (!a || !b) return;
      const pref = (e.anchor && e.anchor.length === 2) ? e.anchor : null;
      const lock = lockFor(a.id, b.id, pref);
      const pairs = candidatePairs(a, b, e);
      const init = routeOrthoBest(a, b, pairs, nodes, 0.5, 0.5, [], lock, pref);
      const pair = init.bestPair || pref || ["r", "l"];
      plans.push({ e, a, b, a0: pair[0], a1: pair[1], pref, fracSrc: 0.5, fracDst: 0.5 });
    });

    const groups = new Map();
    const addGroup = (key, plan, kind) => {
      if (!groups.has(key)) groups.set(key, []);
      groups.get(key).push({ plan, kind });
    };
    plans.forEach((pl, idx) => {
      addGroup(`s|${pl.e.src}|${pl.a0}`, pl, "src");
      addGroup(`d|${pl.e.dst}|${pl.a1}`, pl, "dst");
      void idx;
    });
    groups.forEach(list => {
      if (list.length < 2) return;
      const isSrc = list[0].kind === "src";
      const side = isSrc ? list[0].plan.a0 : list[0].plan.a1;
      const sorted = [...list].sort((itemA, itemB) => {
        const otherA = isSrc ? itemA.plan.b : itemA.plan.a;
        const otherB = isSrc ? itemB.plan.b : itemB.plan.a;
        if (side === "t" || side === "b") {
          return (otherA.x + otherA.w / 2) - (otherB.x + otherB.w / 2) || (otherA.y - otherB.y);
        }
        return (otherA.y + otherA.h / 2) - (otherB.y + otherB.h / 2) || (otherA.x - otherB.x);
      });
      sorted.forEach((entry, k) => {
        const frac = Math.max(0.14, Math.min(0.86, (k + 1) / (sorted.length + 1)));
        if (entry.kind === "src") entry.plan.fracSrc = frac;
        else entry.plan.fracDst = frac;
      });
    });

    // Align single-edge ports with their opposite port when straight connection fits inside the node span
    // (eliminates unnecessary S-bends when a 1-port node connects to a multi-port neighbor, e.g. U-Net Bottleneck)
    plans.forEach(pl => {
      const srcCount = (groups.get(`s|${pl.e.src}|${pl.a0}`) || []).length;
      const dstCount = (groups.get(`d|${pl.e.dst}|${pl.a1}`) || []).length;
      const horiz = (pl.a0 === "r" && pl.a1 === "l") || (pl.a0 === "l" && pl.a1 === "r");
      const vert = (pl.a0 === "b" && pl.a1 === "t") || (pl.a0 === "t" && pl.a1 === "b");
      if (horiz) {
        const sy = pl.a.y + pl.fracSrc * pl.a.h;
        const dy = pl.b.y + pl.fracDst * pl.b.h;
        if (dstCount === 1 && sy >= pl.b.y + 16 && sy <= pl.b.y + pl.b.h - 16) {
          pl.fracDst = (sy - pl.b.y) / pl.b.h;
        } else if (srcCount === 1 && dy >= pl.a.y + 16 && dy <= pl.a.y + pl.a.h - 16) {
          pl.fracSrc = (dy - pl.a.y) / pl.a.h;
        }
      } else if (vert) {
        const sx = pl.a.x + pl.fracSrc * pl.a.w;
        const dx = pl.b.x + pl.fracDst * pl.b.w;
        if (dstCount === 1 && sx >= pl.b.x + 16 && sx <= pl.b.x + pl.b.w - 16) {
          pl.fracDst = (sx - pl.b.x) / pl.b.w;
        } else if (srcCount === 1 && dx >= pl.a.x + 16 && dx <= pl.a.x + pl.a.w - 16) {
          pl.fracSrc = (dx - pl.a.x) / pl.a.w;
        }
      }
    });

    const edgeEntries = [];
    const avoidPaths = [];
    for (const pl of plans) {
      const pairs = candidatePairs(pl.a, pl.b, pl.e);
      const routed = routeOrthoBest(pl.a, pl.b, pairs, nodes, pl.fracSrc, pl.fracDst, avoidPaths, lockFor(pl.a.id, pl.b.id, pl.pref), pl.pref);
      if (!routed.best) continue;
      const path = el("path", {
        d: routed.best.d, class: "edge", "data-src": pl.e.src, "data-dst": pl.e.dst,
        "marker-end": "url(#" + markerId + ")"
      }, edgesG);
      if (routed.best.pts && routed.best.pts.length) {
        el("circle", {
          cx: round(routed.best.pts[0].x), cy: round(routed.best.pts[0].y),
          r: 2.8, class: "edge-port", "data-src": pl.e.src, "data-dst": pl.e.dst
        }, edgesG);
      }
      avoidPaths.push(routed.best.pts);
      edgeEntries.push({ path: path, label: pl.e.label, sNode: pl.a, dNode: pl.b, pts: routed.best.pts });
    }
    placeEdgeLabels(edgeEntries, nodes, svg, textWidth, truncateText);

    for (const n of nodes) {
      const node = el("g", {
        class: "node", "data-id": n.id, "data-kind": n.kind || "stage",
        transform: `translate(${n.x},${n.y})`
      }, nodesG);
      drawNodeContent(node, n);
      if (interactive) {
        if (opts.onHover) {
          node.addEventListener("mouseenter", () => opts.onHover(n, node));
          node.addEventListener("mousemove", () => opts.onMoveHover && opts.onMoveHover(node));
          node.addEventListener("mouseleave", () => opts.onLeaveHover && opts.onLeaveHover());
        }
        if (opts.onOpen) node.addEventListener("click", () => opts.onOpen(n.id, n));
      }
    }

    const defsClipTargets = nodesG.querySelectorAll("g.node > clipPath");
    defsClipTargets.forEach(cp => { defs.appendChild(cp); cp.classList.add("wb-node-clip"); });
    return nodes;
  }

  window.WbGraph = { drawGraph, textWidth, truncateText };
})();
