/* Data scenes (ch2 survey sheet first, usable by any channel):
   scatter, groupedbar, dumbbell, slope, dotstrip, compare.
   Shared fields: heading, sub, source, year (data-year tag, top right), highlight (list of
   row/point labels drawn in the highlight colour and labelled), decimals.
   Colours: --bar (main series), --bar-hi (the one thing the narration is about), --context.  */
(function () {
  'use strict';
  const { h, sv, E, seg, clamp, lerp, fit, bgfx, heading, rise, fmtVal, fmtNum, reveal } = Studio;
  const W = 1920;
  const hiSet = sc => new Set((Array.isArray(sc.highlight) ? sc.highlight : sc.highlight != null ? [sc.highlight] : []).map(String));

  /** Heading + sub + year tag + source; returns the plot box below them. */
  function frame(root, sc, o = {}) {
    bgfx(root);
    const hd = heading(root, sc.heading, { size: o.size || 80, width: sc.year ? 1340 : 1728, maxH: 130 });
    let y = hd.bottom + 10;
    let sub = null;
    if (sc.sub) {
      sub = h('div', { class: 'dsub body', text: sc.sub });
      Object.assign(sub.style, { top: y + 'px', width: (sc.year ? 1340 : 1728) + 'px' });
      root.append(sub);
      fit(sub, sc.year ? 1340 : 1728, 100, 22);
      y += sub.offsetHeight + 8;
    }
    const src = h('div', { class: 'src mono', text: sc.source || '' });
    root.append(src);
    if (!sc.source) src.style.display = 'none';
    else fit(src, 1728, 30, 13);
    const box = { x: 96, y: y + 40, w: 1728, h: 1080 - 110 - (y + 40) };
    return {
      box, hd,
      update(t) {
        reveal(hd.spans, t, 0.05, 0.05, 0.6);
        if (sub) rise(sub, t, 0.35);
        src.style.opacity = String(seg(t, 0.9, 0.6));
      },
    };
  }
  function label(root, text, cls, style) {
    const el = h('div', { class: 'dlab ' + (cls || ''), text });
    Object.assign(el.style, style || {});
    root.append(el);
    return el;
  }
  function niceTicks(min, max, n = 5) {
    const span = max - min || 1, raw = span / n, mag = Math.pow(10, Math.floor(Math.log10(raw)));
    const step = [1, 2, 2.5, 5, 10].map(k => k * mag).find(s => span / s <= n) || 10 * mag;
    const out = [];
    for (let v = Math.ceil(min / step) * step; v <= max + 1e-9; v += step) out.push(+v.toFixed(10));
    return out;
  }
  function domain(vals, spec = {}) {
    let lo = spec.min != null ? spec.min : Math.min(...vals), hi = spec.max != null ? spec.max : Math.max(...vals);
    if (spec.min == null) lo = lo > 0 && lo < (hi - lo) * 0.6 ? 0 : lo - (hi - lo) * 0.08;
    if (spec.max == null) hi = hi + (hi - lo) * 0.06;
    return [lo, hi];
  }
  /** Avoid label collisions along one axis: items {pos, el} sorted, pushed apart by gap. */
  function spread(items, gap, lo, hi) {
    items.sort((a, b) => a.pos - b.pos);
    for (let i = 1; i < items.length; i++) if (items[i].pos < items[i - 1].pos + gap) items[i].pos = items[i - 1].pos + gap;
    const over = items.length ? items[items.length - 1].pos - hi : 0;
    if (over > 0) { items.forEach(it => { it.pos -= over; }); for (let i = items.length - 2; i >= 0; i--) if (items[i].pos > items[i + 1].pos - gap) items[i].pos = items[i + 1].pos - gap; }
    items.forEach(it => { it.pos = Math.max(lo, it.pos); });
  }

  // ------------------------------------------------------------------ scatter
  Studio.register('scatter', {
    bg: 'paper',
    build(root, sc, ctx) {
      const F = frame(root, sc);
      const pts = sc.points || [];
      const xs = sc.x || {}, ys = sc.y || {};
      const lg = s => !!s.log;
      const tx = v => (lg(xs) ? Math.log10(v) : v), ty = v => (lg(ys) ? Math.log10(v) : v);
      const [x0, x1] = domain(pts.map(p => tx(p.x)), lg(xs) ? {} : xs), [y0, y1] = domain(pts.map(p => ty(p.y)), lg(ys) ? {} : ys);
      const B = { x: F.box.x + 120, y: F.box.y + 10, w: F.box.w - 170, h: F.box.h - 90 };
      const X = v => B.x + (tx(v) - x0) / (x1 - x0) * B.w, Y = v => B.y + B.h - (ty(v) - y0) / (y1 - y0) * B.h;
      const svg = sv('svg', { class: 'dplot', viewBox: `0 0 ${W} 1080` });
      root.append(svg);
      // axes and ticks (survey-sheet axis frame)
      const axes = sv('path', { d: `M${B.x} ${B.y} V${B.y + B.h} H${B.x + B.w}`, fill: 'none', stroke: 'var(--fg)', 'stroke-width': 4 });
      svg.append(axes);
      const tickEls = [];
      const ticks = (lo, hi, isLog) => (isLog ? niceTicks(Math.pow(10, lo), Math.pow(10, hi), 4) : niceTicks(lo, hi, 5));
      ticks(x0, x1, lg(xs)).forEach(v => { const px = X(v); if (px < B.x - 1 || px > B.x + B.w + 1) return; svg.append(sv('line', { x1: px, x2: px, y1: B.y + B.h, y2: B.y + B.h + 14, stroke: 'var(--fg)', 'stroke-width': 3 })); tickEls.push(label(root, fmtNum(v, xs.decimals || 0), 'tick mono', { left: px + 'px', top: (B.y + B.h + 20) + 'px', transform: 'translateX(-50%)' })); });
      ticks(y0, y1, lg(ys)).forEach(v => { const py = Y(v); if (py < B.y - 1 || py > B.y + B.h + 1) return; svg.append(sv('line', { x1: B.x - 14, x2: B.x, y1: py, y2: py, stroke: 'var(--fg)', 'stroke-width': 3 })); tickEls.push(label(root, fmtNum(v, ys.decimals || 0), 'tick mono', { right: (W - B.x + 22) + 'px', top: (py - 14) + 'px' })); });
      const xl = label(root, (xs.label || '') + (lg(xs) ? ' (log)' : ''), 'axl body', { left: (B.x + B.w) + 'px', top: (B.y + B.h + 52) + 'px', transform: 'translateX(-100%)' });
      const yl = label(root, (ys.label || '') + (lg(ys) ? ' (log)' : ''), 'axl body', { left: (B.x + 20) + 'px', top: (B.y - 8) + 'px' });
      const HI = hiSet(sc);
      // trend line (least squares on plotted scale), only if asked
      let trend = null;
      if (sc.trend && pts.length > 2) {
        const n = pts.length, mx = pts.reduce((a, p) => a + tx(p.x), 0) / n, my = pts.reduce((a, p) => a + ty(p.y), 0) / n;
        const b = pts.reduce((a, p) => a + (tx(p.x) - mx) * (ty(p.y) - my), 0) / pts.reduce((a, p) => a + (tx(p.x) - mx) ** 2, 0);
        const fy = xv => my + b * (xv - mx);
        const xa = x0, xb = x1;
        trend = sv('line', { x1: B.x, y1: B.y + B.h - (fy(xa) - y0) / (y1 - y0) * B.h, x2: B.x + B.w, y2: B.y + B.h - (fy(xb) - y0) / (y1 - y0) * B.h, stroke: 'var(--muted)', 'stroke-width': 3, 'stroke-dasharray': '10 10' });
        svg.append(trend);
      }
      const P = pts.map((p, i) => {
        const hi = HI.has(String(p.label));
        const c = sv('circle', { cx: X(p.x), cy: Y(p.y), r: hi ? 13 : 11, fill: hi ? 'var(--bar-hi)' : 'var(--bar)', 'fill-opacity': hi ? 1 : 0.75 });
        c.style.transformOrigin = `${X(p.x)}px ${Y(p.y)}px`;
        svg.append(c);
        return { p, c, hi, i };
      });
      // highlighted points: ring, dashed projections to both axes, label
      const HL = P.filter(q => q.hi).map((q, k) => {
        const cx = X(q.p.x), cy = Y(q.p.y);
        const ring = sv('circle', { cx, cy, r: 26, fill: 'none', stroke: 'var(--bar-hi)', 'stroke-width': 4 });
        const proj = sv('path', { d: `M${B.x} ${cy} H${cx} V${B.y + B.h}`, fill: 'none', stroke: 'var(--bar-hi)', 'stroke-width': 2.5, 'stroke-dasharray': '8 8' });
        svg.append(proj, ring);
        const right = cx < B.x + B.w * 0.75;
        const txt = q.p.label + (sc.valueLabels ? `  (${fmtVal(q.p.x, xs.decimals || 0)}, ${fmtVal(q.p.y, ys.decimals || 0)})` : '');
        const el = label(root, txt, 'plab body hi', right ? { left: (cx + 36) + 'px', top: (cy - 26) + 'px' } : { right: (W - cx + 36) + 'px', top: (cy - 26) + 'px' });
        return { ring, proj, el, pos: cy - 26 };
      });
      spread(HL, 52, B.y, B.y + B.h - 40);
      HL.forEach(l => { l.el.style.top = l.pos + 'px'; });
      let cap = null;
      if (sc.caption) { cap = label(root, sc.caption, 'dcap body', { right: (W - B.x - B.w) + 'px', top: (B.y + 10) + 'px' }); }
      const tPts = 1.0, span = Math.min(1.6, ctx.dur * 0.25);
      const order = P.slice().sort((a, b) => a.p.x - b.p.x);
      order.forEach((q, k) => { q.at = tPts + span * k / Math.max(1, order.length - 1); });
      const tHi = tPts + span + 0.4;
      return t => {
        F.update(t);
        axes.style.opacity = String(seg(t, 0.3, 0.5));
        tickEls.forEach(e => { e.style.opacity = String(seg(t, 0.5, 0.5)); });
        xl.style.opacity = yl.style.opacity = String(seg(t, 0.6, 0.5));
        P.forEach(q => { const p = seg(t, q.at, 0.45, E.spring); q.c.style.transform = `scale(${p})`; });
        if (trend) trend.style.opacity = String(seg(t, tHi + 0.6, 0.6));
        HL.forEach((l, k) => {
          const p = seg(t, tHi + k * 0.35, 0.6, E.outCubic);
          l.ring.style.opacity = String(p); l.ring.setAttribute('r', String(26 + (1 - p) * 30));
          l.proj.style.opacity = String(p * 0.9);
          rise(l.el, t, tHi + k * 0.35 + 0.15, 0.5, 10);
        });
        if (cap) rise(cap, t, tHi + 0.4 + HL.length * 0.35);
      };
    },
  });

  // ------------------------------------------------------------------ groupedbar (horizontal)
  Studio.register('groupedbar', {
    bg: 'paper',
    build(root, sc, ctx) {
      const F = frame(root, sc);
      const series = sc.series || [{ name: '' }];
      let rows = (sc.rows || []).slice();
      if (typeof sc.sort === 'number') rows.sort((a, b) => b.values[sc.sort] - a.values[sc.sort]);
      const HI = hiSet(sc);
      const dec = sc.decimals || 0;
      // legend
      const leg = h('div', { class: 'dleg body' });
      series.forEach((s, k) => leg.append(h('span', { class: 'sw s' + k }), h('span', { text: s.name })));
      Object.assign(leg.style, { left: F.box.x + 'px', top: (F.box.y - 26) + 'px' });
      root.append(leg);
      const top = F.box.y + 30, avail = F.box.h - 40;
      const rh = Math.min(84, avail / Math.max(1, rows.length));
      const fs = clamp(rh * 0.62, 13, 34);
      const labW = Math.min(420, Math.max(...rows.map(r => String(r.label).length)) * fs * 0.62 + 30);
      const x0 = F.box.x + labW, wMax = F.box.w - labW - 140;
      const max = sc.max || Math.max(...rows.flatMap(r => r.values));
      const showVals = rows.length <= 14;
      const R = rows.map((r, i) => {
        const y = top + i * rh, hi = HI.has(String(r.label));
        const lab = label(root, r.label, 'glab body' + (hi ? ' hi' : ''), { right: (W - x0 + 16) + 'px', top: (y + rh / 2 - fs * 0.7) + 'px', fontSize: fs + 'px' });
        const bh = (rh * 0.82) / series.length;
        const bars = r.values.map((v, k) => {
          const b = h('div', { class: 'gbar s' + k + (hi ? ' hi' : '') });
          Object.assign(b.style, { left: x0 + 'px', top: (y + rh * 0.09 + k * bh) + 'px', height: Math.max(2, bh - 2) + 'px', width: (v / max * wMax) + 'px' });
          root.append(b);
          let val = null;
          if (showVals || hi) { val = label(root, fmtVal(v, dec), 'gval mono' + (hi ? ' hi' : ''), { left: (x0 + v / max * wMax + 10) + 'px', top: (y + rh * 0.09 + k * bh + bh / 2 - Math.max(12, Math.min(bh, 30)) * 0.62) + 'px', fontSize: Math.max(12, Math.min(bh * 0.95, 28)) + 'px' }); }
          return { b, val };
        });
        return { lab, bars, at: 0.9 + Math.min(1.6, ctx.dur * 0.25) * i / Math.max(1, rows.length - 1) };
      });
      return t => {
        F.update(t);
        rise(leg, t, 0.5);
        R.forEach(r => {
          r.lab.style.opacity = String(seg(t, r.at - 0.2, 0.4));
          r.bars.forEach((x, k) => {
            const p = seg(t, r.at + k * 0.12, 0.7, E.outExpo);
            x.b.style.transform = `scaleX(${Math.max(0.0001, p)})`;
            if (x.val) x.val.style.opacity = String(seg(t, r.at + k * 0.12 + 0.45, 0.3));
          });
        });
      };
    },
  });

  // ------------------------------------------------------------------ dumbbell
  Studio.register('dumbbell', {
    bg: 'paper',
    build(root, sc, ctx) {
      const F = frame(root, sc);
      const rows = (sc.rows || []).slice();
      if (sc.sort === 'gap') rows.sort((p, q) => (q.b - q.a) - (p.b - p.a));
      else if (sc.sort === 'a' || sc.sort === 'b') rows.sort((p, q) => q[sc.sort] - p[sc.sort]);
      const HI = hiSet(sc), dec = sc.decimals || 0;
      const names = sc.series || ['A', 'B'];
      const leg = h('div', { class: 'dleg body' }, h('span', { class: 'dot a' }), h('span', { text: names[0] }), h('span', { class: 'dot b' }), h('span', { text: names[1] }));
      Object.assign(leg.style, { left: F.box.x + 'px', top: (F.box.y - 26) + 'px' });
      root.append(leg);
      const top = F.box.y + 40, avail = F.box.h - 90;
      const rh = Math.min(80, avail / Math.max(1, rows.length));
      const fs = clamp(rh * 0.66, 13, 32);
      const labW = Math.min(420, Math.max(...rows.map(r => String(r.label).length)) * fs * 0.62 + 30);
      const [lo, hiV] = domain(rows.flatMap(r => [r.a, r.b]), sc.axis || {});
      const x0 = F.box.x + labW, xw = F.box.w - labW - 60;
      const X = v => x0 + (v - lo) / (hiV - lo) * xw;
      const svg = sv('svg', { class: 'dplot', viewBox: `0 0 ${W} 1080` });
      root.append(svg);
      const axY = top + rows.length * rh + 6;
      svg.append(sv('line', { x1: x0, x2: x0 + xw, y1: axY, y2: axY, stroke: 'var(--fg)', 'stroke-width': 3 }));
      const ticks = niceTicks(lo, hiV, 6).map(v => { svg.append(sv('line', { x1: X(v), x2: X(v), y1: axY, y2: axY + 12, stroke: 'var(--fg)', 'stroke-width': 3 }), sv('line', { x1: X(v), x2: X(v), y1: top, y2: axY, stroke: 'var(--line)', 'stroke-width': 1.5 })); return label(root, fmtNum(v, 0) + (sc.unit || ''), 'tick mono', { left: X(v) + 'px', top: (axY + 16) + 'px', transform: 'translateX(-50%)' }); });
      const R = rows.map((r, i) => {
        const y = top + i * rh + rh / 2, hi = HI.has(String(r.label));
        const lab = label(root, r.label, 'glab body' + (hi ? ' hi' : ''), { right: (W - x0 + 16) + 'px', top: (y - fs * 0.7) + 'px', fontSize: fs + 'px' });
        const ln = sv('line', { x1: X(r.a), x2: X(r.a), y1: y, y2: y, stroke: hi ? 'var(--bar-hi)' : 'var(--context)', 'stroke-width': Math.max(3, rh * 0.18), 'stroke-linecap': 'round' });
        const rr = clamp(rh * 0.24, 5, 14);
        const ca = sv('circle', { cx: X(r.a), cy: y, r: rr, fill: 'var(--context)', stroke: hi ? 'var(--bar-hi)' : 'none', 'stroke-width': 3 });
        const cb = sv('circle', { cx: X(r.b), cy: y, r: rr, fill: hi ? 'var(--bar-hi)' : 'var(--bar)' });
        svg.append(ln, ca, cb);
        let vals = null;
        if (hi || rows.length <= 10) {
          const left = Math.min(r.a, r.b), right = Math.max(r.a, r.b);
          vals = [label(root, fmtVal(left, dec), 'gval mono' + (hi ? ' hi' : ''), { right: (W - X(left) + rr + 10) + 'px', top: (y - fs * 0.62) + 'px', fontSize: Math.min(fs, 26) + 'px' }),
            label(root, fmtVal(right, dec), 'gval mono' + (hi ? ' hi' : ''), { left: (X(right) + rr + 10) + 'px', top: (y - fs * 0.62) + 'px', fontSize: Math.min(fs, 26) + 'px' })];
        }
        return { r, lab, ln, ca, cb, vals, y, at: 0.9 + Math.min(1.8, ctx.dur * 0.25) * i / Math.max(1, rows.length - 1) };
      });
      return t => {
        F.update(t);
        rise(leg, t, 0.5);
        ticks.forEach(e => { e.style.opacity = String(seg(t, 0.5, 0.5)); });
        R.forEach(q => {
          q.lab.style.opacity = String(seg(t, q.at - 0.2, 0.4));
          const pa = seg(t, q.at, 0.3), pb = seg(t, q.at + 0.15, 0.7, E.inOutCubic);
          q.ca.style.opacity = String(pa);
          const xb = lerp(X(q.r.a), X(q.r.b), pb);
          q.ln.setAttribute('x2', xb);
          q.cb.setAttribute('cx', xb); q.cb.style.opacity = String(clamp(pb * 4));
          if (q.vals) q.vals.forEach(v => { v.style.opacity = String(seg(t, q.at + 0.8, 0.4)); });
        });
      };
    },
  });

  // ------------------------------------------------------------------ slope
  Studio.register('slope', {
    bg: 'paper',
    build(root, sc, ctx) {
      const F = frame(root, sc);
      const rows = sc.rows || [];
      const HI = hiSet(sc), dec = sc.decimals || 0;
      const [lo, hiV] = domain(rows.flatMap(r => [r.a, r.b]), sc.axis || {});
      const top = F.box.y + 70, bot = F.box.y + F.box.h - 20;
      const Y = v => bot - (v - lo) / (hiV - lo) * (bot - top);
      const xa = 760, xb = 1160;
      const svg = sv('svg', { class: 'dplot', viewBox: `0 0 ${W} 1080` });
      root.append(svg);
      const cols = (sc.columns || ['', '']).map((c, k) => label(root, c, 'slcol body', { left: (k ? xb : xa) + 'px', top: (F.box.y + 4) + 'px', transform: 'translateX(-50%)' }));
      [xa, xb].forEach(x => svg.append(sv('line', { x1: x, x2: x, y1: top - 10, y2: bot + 10, stroke: 'var(--fg)', 'stroke-width': 3 })));
      const ctxRows = rows.filter(r => !HI.has(String(r.label))), hiRows = rows.filter(r => HI.has(String(r.label)));
      const C = ctxRows.map(r => { const l = sv('line', { x1: xa, y1: Y(r.a), x2: xa, y2: Y(r.a), stroke: 'var(--context)', 'stroke-width': 3 }); svg.append(l); return { r, l }; });
      const fs = 30, gap = fs * 1.45;
      const L = [], Rr = [];
      const H = hiRows.map((r, k) => {
        const l = sv('line', { x1: xa, y1: Y(r.a), x2: xa, y2: Y(r.a), stroke: 'var(--bar-hi)', 'stroke-width': 7, 'stroke-linecap': 'round' });
        const da = sv('circle', { cx: xa, cy: Y(r.a), r: 11, fill: 'var(--bar-hi)' }), db = sv('circle', { cx: xb, cy: Y(r.b), r: 11, fill: 'var(--bar-hi)' });
        svg.append(l, da, db);
        const la = label(root, `${r.label}  ${fmtVal(r.a, dec)}`, 'slab body hi', { right: (W - xa + 26) + 'px', fontSize: fs + 'px' });
        const lb = label(root, `${fmtVal(r.b, dec)}  ${r.label}`, 'slab body hi', { left: (xb + 26) + 'px', fontSize: fs + 'px' });
        L.push({ el: la, pos: Y(r.a) - fs * 0.7 }); Rr.push({ el: lb, pos: Y(r.b) - fs * 0.7 });
        return { r, l, da, db, la, lb, at: 1.0 + Math.min(1.6, ctx.dur * 0.2) + k * Math.min(0.6, Math.max(0.15, (ctx.dur - 2.4 - Math.min(1.6, ctx.dur * 0.2)) / Math.max(1, hiRows.length))) };
      });
      spread(L, gap, top - 30, bot); spread(Rr, gap, top - 30, bot);
      L.concat(Rr).forEach(it => { it.el.style.top = it.pos + 'px'; });
      let nt = null;
      if (sc.note) nt = label(root, sc.note, 'dcap body', { right: '96px', top: (F.box.y + 4) + 'px', maxWidth: '520px', whiteSpace: 'normal' });
      return t => {
        F.update(t);
        cols.forEach(c => rise(c, t, 0.4));
        C.forEach((c, i) => { const p = seg(t, 0.8 + i * 0.02, 0.8, E.inOutCubic); c.l.setAttribute('x2', lerp(xa, xb, p)); c.l.setAttribute('y2', lerp(Y(c.r.a), Y(c.r.b), p)); });
        H.forEach(q => {
          const p = seg(t, q.at, 0.9, E.inOutCubic);
          q.l.setAttribute('x2', lerp(xa, xb, p)); q.l.setAttribute('y2', lerp(Y(q.r.a), Y(q.r.b), p));
          q.da.style.opacity = String(seg(t, q.at - 0.1, 0.2)); q.db.style.opacity = String(seg(t, q.at + 0.8, 0.2));
          rise(q.la, t, q.at - 0.1, 0.4, 8); rise(q.lb, t, q.at + 0.8, 0.4, 8);
        });
        if (nt) rise(nt, t, 0.8);
      };
    },
  });

  // ------------------------------------------------------------------ dotstrip
  Studio.register('dotstrip', {
    bg: 'paper',
    build(root, sc, ctx) {
      const F = frame(root, sc);
      const pts = sc.points || [];
      const HI = hiSet(sc), dec = sc.decimals || 0;
      const [lo, hiV] = domain(pts.map(p => p.value), sc.axis || {});
      const x0 = F.box.x + 40, xw = F.box.w - 80, axY = F.box.y + F.box.h * 0.62;
      const X = v => x0 + (v - lo) / (hiV - lo) * xw;
      const svg = sv('svg', { class: 'dplot', viewBox: `0 0 ${W} 1080` });
      root.append(svg);
      const axis = sv('line', { x1: x0, x2: x0 + xw, y1: axY, y2: axY, stroke: 'var(--fg)', 'stroke-width': 4 });
      svg.append(axis);
      const ticks = niceTicks(lo, hiV, 8).map(v => { svg.append(sv('line', { x1: X(v), x2: X(v), y1: axY, y2: axY + 16, stroke: 'var(--fg)', 'stroke-width': 3 })); return label(root, fmtNum(v, 0) + (sc.unit || ''), 'tick mono', { left: X(v) + 'px', top: (axY + 22) + 'px', transform: 'translateX(-50%)' }); });
      if (sc.axis && sc.axis.label) ticks.push(label(root, sc.axis.label, 'axl body', { left: (x0 + xw) + 'px', top: (axY + 64) + 'px', transform: 'translateX(-100%)' }));
      // simple beeswarm: stack dots that would overlap
      const r = 13, placed = [];
      const D = pts.slice().sort((a, b) => a.value - b.value).map((p, i) => {
        const cx = X(p.value);
        let lvl = 0;
        while (placed.some(q => q.lvl === lvl && Math.abs(q.cx - cx) < 2 * r + 2)) lvl++;
        placed.push({ cx, lvl });
        const cy = axY - 26 - lvl * (2 * r + 3);
        const hi = HI.has(String(p.label));
        const c = sv('circle', { cx, cy, r, fill: hi ? 'var(--bar-hi)' : 'var(--bar)', 'fill-opacity': hi ? 1 : 0.8 });
        c.style.transformOrigin = `${cx}px ${cy}px`;
        svg.append(c);
        return { p, c, cx, cy, hi, at: 0.9 + Math.min(1.6, ctx.dur * 0.25) * i / Math.max(1, pts.length - 1) };
      });
      const maxLvl = Math.max(0, ...placed.map(q => q.lvl));
      const HL = D.filter(d => d.hi).map((d, k) => {
        const ring = sv('circle', { cx: d.cx, cy: d.cy, r: 24, fill: 'none', stroke: 'var(--bar-hi)', 'stroke-width': 4 });
        const ly = axY - 26 - (maxLvl + 1) * (2 * r + 3) - 60 - (k % 3) * 56;
        const lead = sv('line', { x1: d.cx, x2: d.cx, y1: d.cy - 24, y2: ly + 46, stroke: 'var(--bar-hi)', 'stroke-width': 2.5, 'stroke-dasharray': '6 6' });
        svg.append(lead, ring);
        const el = label(root, `${d.p.label} ${fmtVal(d.p.value, dec)}${sc.unit || ''}`, 'plab body hi', { left: d.cx + 'px', top: ly + 'px', transform: 'translateX(-50%)' });
        return { ring, lead, el };
      });
      const tHi = 0.9 + Math.min(1.6, ctx.dur * 0.25) + 0.5;
      return t => {
        F.update(t);
        axis.style.opacity = String(seg(t, 0.3, 0.5));
        ticks.forEach(e => { e.style.opacity = String(seg(t, 0.5, 0.5)); });
        D.forEach(d => { const p = seg(t, d.at, 0.45, E.spring); d.c.style.transform = `scale(${p})`; });
        HL.forEach((l, k) => { const p = seg(t, tHi + k * 0.35, 0.6); l.ring.style.opacity = String(p); l.lead.style.opacity = String(p); rise(l.el, t, tHi + k * 0.35, 0.5, 10); });
      };
    },
  });

  // ------------------------------------------------------------------ compare (two- or three-column card)
  Studio.register('compare', {
    bg: 'paper',
    build(root, sc, ctx) {
      const F = frame(root, sc);
      const cols = sc.columns || [];
      const rows = sc.rows || [];
      const dec = sc.decimals || 0;
      const labW = 640, colW = Math.min(520, (F.box.w - labW) / Math.max(1, cols.length));
      const tbl = h('div', { class: 'cmp' });
      Object.assign(tbl.style, { left: F.box.x + 'px', top: F.box.y + 'px' });
      const head = h('div', { class: 'cmp-row cmp-head' }, h('div', { class: 'cmp-l', style: { width: labW + 'px' } }));
      cols.forEach(c => head.append(h('div', { class: 'cmp-c display', text: c, style: { width: colW + 'px' } })));
      tbl.append(head);
      const rh = Math.min(120, (F.box.h - 120) / Math.max(1, rows.length));
      const R = rows.map((r, i) => {
        const row = h('div', { class: 'cmp-row' + (r.highlight ? ' hi' : '') });
        row.style.height = rh + 'px';
        const l = h('div', { class: 'cmp-l body', style: { width: labW + 'px' } }, h('div', { text: r.label }));
        if (r.note) l.append(h('div', { class: 'cmp-note mono', text: r.note }));
        row.append(l);
        (r.values || []).forEach((v, k) => {
          const cell = h('div', { class: 'cmp-c display' + (r.hi === k ? ' hi' : ''), style: { width: colW + 'px' } });
          cell.append(h('span', { text: fmtVal(v, r.decimals != null ? r.decimals : dec) }));
          if (r.sub && r.sub[k] != null) cell.append(h('small', { class: 'body', text: ' ' + r.sub[k] }));
          row.append(cell);
        });
        tbl.append(row);
        return { row, at: typeof r.at === 'number' ? r.at : 0.9 + i * Math.min(0.8, (ctx.dur * 0.5) / Math.max(1, rows.length)) };
      });
      root.append(tbl);
      tbl.querySelectorAll('.cmp-l > div:first-child').forEach(e => fit(e, labW - 20, rh * 0.62, 18));
      tbl.querySelectorAll('.cmp-c').forEach(e => fit(e, colW + 1, rh * 0.9, 18));
      return t => {
        F.update(t);
        rise(head, t, 0.4);
        R.forEach(r => rise(r.row, t, r.at, 0.55, 16));
      };
    },
  });
})();
