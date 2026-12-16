/* Scene "chart": animated bar or line chart with counting value labels.
   Fields: heading, sub, chart: "bar" | "line", data: [{ label, value }],
           decimals, highlight: "last" | index | null, countUp (default false), note ("5.3× in four years"; *stars* = accent),
           source ("Source: ...")  - always give one for real data.                         */
(function () {
  'use strict';
  const { h, sv, E, seg, lerp, clamp, words, reveal, fit, bgfx, fmtNum } = Studio;

  function niceStep(max, lines = 4) {
    const raw = max / lines, mag = Math.pow(10, Math.floor(Math.log10(raw)));
    const n = raw / mag;
    return (n <= 1 ? 1 : n <= 2 ? 2 : n <= 2.5 ? 2.5 : n <= 5 ? 5 : 10) * mag;
  }

  Studio.register('chart', {
    bg: 'paper',
    build(root, sc, ctx) {
      const fx = bgfx(root);
      const data = sc.data || [];
      const kind = sc.chart || 'bar';
      const dec = sc.decimals || 0;
      const h2 = h('h2', { class: 'display' });
      const hs = words(h2, sc.heading || '');
      root.append(h2);
      if (sc.year) h2.style.width = '1340px';
      fit(h2, sc.year ? 1340 : 1700, 130);
      const sub = h('div', { class: 'sub body', text: sc.sub || '' });
      sub.style.top = (128 + h2.offsetHeight + 14) + 'px';
      root.append(sub);
      const plotTop = 128 + h2.offsetHeight + (sc.sub ? 90 : 30) + 30;
      const plotH = 1080 - 150 - plotTop;
      const plot = h('div', { class: 'plot' });
      plot.style.height = plotH + 'px';
      root.append(plot);
      const plotW = 1728;
      const max = Math.max(...data.map(d => d.value));
      // head-room for the value label, and for the note pill when there is one
      let noteH = 0;
      if (sc.note) { const probe = h('div', { class: 'note' }); probe.textContent = String(sc.note).replace(/\*/g, ''); plot.append(probe); noteH = probe.offsetHeight; probe.remove(); }
      const usable = plotH - 96 - (noteH ? noteH + 60 : 0);
      const step = niceStep(max);
      const scale = usable / max;
      const grid = [];
      for (let v = step; v <= max * 1.0001; v += step) {
        const y = v * scale;
        const line = h('div', { class: 'gridline' }); line.style.bottom = y + 'px';
        const lab = h('div', { class: 'gridlabel mono', text: fmtNum(v, 0) }); lab.style.bottom = (y - 30) + 'px';
        plot.append(line, lab);
        grid.push({ line, lab });
      }
      const base = h('div', { class: 'gridline' }); base.style.bottom = '0'; base.style.background = 'var(--fg)'; base.style.height = '4px';
      plot.append(base);

      const left = 190, slot = (plotW - left - 30) / data.length;
      const hiIdx = sc.highlight === 'last' || sc.highlight === undefined ? data.length - 1
        : typeof sc.highlight === 'string' ? data.findIndex(d => d.label === sc.highlight) : sc.highlight;   // index or the bar's label
      const cols = data.map((d, i) => {
        const bw = Math.min(210, slot * 0.58);
        const cx = left + slot * (i + 0.5);
        const col = h('div', { class: 'barcol' });
        Object.assign(col.style, { left: (cx - bw / 2) + 'px', width: bw + 'px', height: plotH + 'px' });
        const bh = d.value * scale;
        const bar = h('div', { class: 'bar' + (i === hiIdx ? ' hi' : '') }); bar.style.height = bh + 'px';
        const val = h('div', { class: 'val display' });
        const xl = h('div', { class: 'xl mono', text: d.label });
        if (kind === 'bar') col.append(bar);
        col.append(val, xl);
        plot.append(col);
        return { d, cx, bh, bar, val, xl, bw };
      });

      // line variant: one path through the tops, dots on it
      let linePath = null, area = null, dots = [], lineLen = 0;
      const over = sv('svg', { class: 'over', viewBox: `0 0 ${plotW} ${plotH}` });
      plot.append(over);
      if (kind === 'line') {
        const pts = cols.map(c => [c.cx, plotH - c.bh]);
        const dLine = pts.map((p, i) => (i ? 'L' : 'M') + p[0] + ' ' + p[1]).join(' ');
        area = sv('path', { d: `${dLine} L${pts[pts.length - 1][0]} ${plotH} L${pts[0][0]} ${plotH} Z`, fill: 'var(--hl)', opacity: 0.14 });
        linePath = sv('path', { d: dLine, fill: 'none', stroke: 'var(--fg)', 'stroke-width': 8, 'stroke-linejoin': 'round', 'stroke-linecap': 'round' });
        over.append(area, linePath);
        lineLen = linePath.getTotalLength();
        linePath.setAttribute('stroke-dasharray', `${lineLen} ${lineLen}`);
        dots = pts.map((p, i) => { const c = sv('circle', { cx: p[0], cy: p[1], r: 15, fill: i === hiIdx ? 'var(--hl)' : 'var(--bg)', stroke: i === hiIdx ? 'var(--hl)' : 'var(--fg)', 'stroke-width': 7 }); c.style.transformOrigin = `${p[0]}px ${p[1]}px`; over.append(c); return c; });
      }

      // growth note: an arc from the first value to the highlighted one, plus a pill
      let arc = null, arcLen = 0, head = null, note = null;
      if (sc.note && cols.length > 1 && cols[hiIdx]) {
        const a = cols[0], b = cols[hiIdx];
        const sx = a.cx, sy = plotH - a.bh - 108;
        const ex = b.cx - b.bw / 2 - 34, ey = plotH - b.bh + 6;
        const cxp = lerp(sx, ex, 0.42), cyp = Math.min(sy, ey) - 150;
        arc = sv('path', { d: `M${sx} ${sy} Q ${cxp} ${cyp} ${ex} ${ey}`, fill: 'none', stroke: 'var(--hl)', 'stroke-width': 6, 'stroke-linecap': 'round', 'stroke-dasharray': '4 16' });
        const mask = sv('path', { d: `M${sx} ${sy} Q ${cxp} ${cyp} ${ex} ${ey}`, fill: 'none', stroke: '#fff', 'stroke-width': 14 });
        const mk = sv('mask', { id: 'arcmask' + ctx.index, maskUnits: 'userSpaceOnUse', x: 0, y: -400, width: plotW, height: plotH + 800 }, mask);
        arc.setAttribute('mask', `url(#arcmask${ctx.index})`);
        head = sv('path', { d: 'M-22 -14 L0 0 L-22 14', fill: 'none', stroke: 'var(--hl)', 'stroke-width': 7, 'stroke-linecap': 'round', 'stroke-linejoin': 'round' });
        over.append(sv('defs', {}, mk), arc, head);
        arcLen = mask.getTotalLength();
        mask.setAttribute('stroke-dasharray', `${arcLen} ${arcLen}`);
        arc._mask = mask;
        note = h('div', { class: 'note' });
        Studio.rich(sc.note).forEach(tok => { if (tok.br) note.append(h('br')); else note.append(tok.em ? h('b', { text: tok.t }) : tok.t, ' '); });
        plot.append(note);
        const mid = mask.getPointAtLength(arcLen * 0.3);
        note.style.left = Math.max(left, mid.x - note.offsetWidth * 0.5 - 40) + 'px';
        note.style.top = Math.max(-20, Math.min(mid.y - note.offsetHeight - 34, plotH - Math.max(...cols.map(c => c.bh)) - 96 - note.offsetHeight - 20)) + 'px';
      }
      const source = h('div', { class: 'source mono', text: sc.source || '' });
      root.append(source);

      const t0 = 0.75, stag = Math.min(0.22, (ctx.dur * 0.35) / data.length), grow = 0.9;
      return t => {
        fx(t);
        reveal(hs, t, 0.1, 0.06, 0.7);
        const sp = seg(t, 0.45, 0.6, E.outExpo);
        sub.style.opacity = String(sp); sub.style.transform = `translateY(${(1 - sp) * 24}px)`;
        base.style.transform = `scaleX(${seg(t, 0.3, 0.8, E.outExpo)})`;
        grid.forEach((g, i) => { const p = seg(t, 0.4 + i * 0.07, 0.8, E.outExpo); g.line.style.transform = `scaleX(${p})`; g.lab.style.opacity = String(p); });
        cols.forEach((c, i) => {
          const p = seg(t, t0 + i * stag, grow, E.outExpo);
          if (kind === 'bar') c.bar.style.transform = `scaleY(${Math.max(0.0001, p)})`;
          // Default: the label lands with the bar and only ever shows the real figure, so a
          // paused frame can never show a number that is not in the data. countUp is opt-in.
          c.val.textContent = fmtNum(sc.countUp ? c.d.value * p : c.d.value, dec);
          c.val.style.bottom = (c.bh * (kind === 'bar' ? p : 1) + (kind === 'bar' ? 4 : 26)) + 'px';
          const vt = t0 + i * stag + (sc.countUp ? 0 : (kind === 'bar' ? 0.42 : 0.2));
          const vp = seg(t, vt, 0.45, E.spring);
          c.val.style.opacity = String(clamp(vp * 3));
          c.val.style.transform = sc.countUp ? '' : `translateY(${(1 - Math.min(1, vp)) * 18}px) scale(${0.8 + 0.2 * vp})`;
          const lp = seg(t, 0.55 + i * 0.06, 0.5, E.outExpo);
          c.xl.style.opacity = String(lp); c.xl.style.transform = `translateY(${(1 - lp) * 16}px)`;
        });
        if (kind === 'line') {
          const p = seg(t, t0, grow + stag * data.length, E.inOutCubic);
          linePath.setAttribute('stroke-dashoffset', String(lineLen * (1 - p)));
          area.style.opacity = String(0.14 * seg(t, t0 + 0.5, 1.2));
          dots.forEach((d, i) => { d.style.transform = `scale(${seg(t, t0 + i * stag + 0.15, 0.5, E.spring)})`; });
        }
        if (arc) {
          const ta = t0 + stag * data.length + 0.55;
          const p = seg(t, ta, 0.9, E.inOutCubic);
          arc._mask.setAttribute('stroke-dashoffset', String(arcLen * (1 - p)));
          arc.setAttribute('stroke-dashoffset', String(-t * 36));   // the dots keep flowing toward the arrow
          const at = arc._mask.getPointAtLength(arcLen * p), prev = arc._mask.getPointAtLength(Math.max(0, arcLen * p - 4));
          head.setAttribute('transform', `translate(${at.x} ${at.y}) rotate(${Math.atan2(at.y - prev.y, at.x - prev.x) * 180 / Math.PI})`);
          head.style.opacity = String(clamp(p * 8));
          const np = seg(t, ta + 0.25, 0.7, E.spring);
          note.style.transform = `scale(${np})`; note.style.opacity = String(clamp(np * 4));
        }
        const so = seg(t, 0.9, 0.6);
        source.style.opacity = String(so);
      };
    },
  });
})();
