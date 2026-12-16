/* Scene "title": kicker, big headline revealed word by word, optional sub line, and a
   small animated motif on the right.
   Fields: kicker, title (use *stars* for the emphasised words), sub,
           motif: { type: "route", icons: [a, b, c] } | { type: "rings" } | null            */
(function () {
  'use strict';
  const { h, sv, E, seg, lerp, clamp, words, reveal, fit, bgfx, icon } = Studio;

  function routeMotif(root, spec) {
    const svg = sv('svg', { class: 'motif', viewBox: '0 0 760 860' });
    const pts = [[150, 690], [400, 300], [640, 610]];
    const d = `M${pts[0]} C 150 470, 250 300, ${pts[1]} S 640 420, ${pts[2]}`;
    const track = sv('path', { d, fill: 'none', stroke: 'var(--line)', 'stroke-width': 6, 'stroke-dasharray': '2 20', 'stroke-linecap': 'round' });
    const lit = sv('path', { d, fill: 'none', stroke: 'var(--accent)', 'stroke-width': 8, 'stroke-linecap': 'round' });
    svg.append(track, lit);
    const names = (spec.icons || ['phone', 'hub', 'bank']);
    const discs = pts.map((p, i) => {
      const g = sv('g', {});
      const r = i === 1 ? 104 : 84;
      const ring = sv('circle', { cx: p[0], cy: p[1], r, fill: 'none', stroke: 'var(--accent)', 'stroke-width': 5 });
      const c = sv('circle', { cx: p[0], cy: p[1], r, fill: i === 1 ? 'var(--accent)' : 'var(--surface)', stroke: i === 1 ? 'var(--accent)' : 'var(--line)', 'stroke-width': 5 });
      const ic = icon(names[i], { color: i === 1 ? 'var(--ink)' : 'var(--fg)' });
      const s = r * 1.08;
      ic.setAttribute('x', p[0] - s / 2); ic.setAttribute('y', p[1] - s / 2); ic.setAttribute('width', s); ic.setAttribute('height', s);
      g.append(ring, c, ic);
      g.style.transformOrigin = `${p[0]}px ${p[1]}px`;
      svg.append(g);
      return { g, ring, p, r };
    });
    const coin = sv('g', {});
    coin.append(sv('circle', { r: 34, fill: 'var(--paper)', stroke: 'var(--ink)', 'stroke-width': 5 }));
    const ru = icon('rupee', { color: 'var(--ink)', stroke: 4.2 });
    ru.setAttribute('x', -21); ru.setAttribute('y', -21); ru.setAttribute('width', 42); ru.setAttribute('height', 42);
    coin.append(ru);
    svg.append(coin);
    root.append(svg);
    const len = lit.getTotalLength();
    lit.setAttribute('stroke-dasharray', `${len} ${len}`);
    // where along the path the middle disc sits (for the pulse)
    let midAt = 0.5, best = 1e9;
    for (let i = 0; i <= 100; i++) { const q = lit.getPointAtLength(len * i / 100); const dd = Math.hypot(q.x - pts[1][0], q.y - pts[1][1]); if (dd < best) { best = dd; midAt = i / 100; } }
    return t => {
      discs.forEach((dsc, i) => {
        const p = seg(t, 0.25 + i * 0.16, 0.7, E.spring);
        dsc.g.style.transform = `scale(${p})`;
        dsc.g.style.opacity = String(clamp(p * 3));
      });
      track.style.opacity = String(seg(t, 0.5, 0.5));
      // the coin runs phone -> hub -> bank again and again
      const period = 2.2, t0 = 1.0;
      const k = t < t0 ? 0 : ((t - t0) % period) / period;
      const run = E.inOutCubic(clamp(k / 0.78));
      const pos = lit.getPointAtLength(len * run);
      lit.setAttribute('stroke-dashoffset', String(len * (1 - run)));
      lit.style.opacity = String(t < t0 ? 0 : 1 - seg(k, 0.8, 0.18, E.linear));
      const pop = t < t0 ? 0 : seg(k, 0, 0.1, E.outBack) * (1 - seg(k, 0.8, 0.12, E.inCubic));
      coin.setAttribute('transform', `translate(${pos.x} ${pos.y}) scale(${pop})`);
      // rings ping as the coin passes each stop
      [0, midAt, 1].forEach((at, i) => {
        const hit = at * 0.78;
        const q = t < t0 ? 0 : clamp((k - hit) / 0.22);
        const live = t >= t0 && k >= hit && q < 1;
        discs[i].ring.setAttribute('r', String(discs[i].r + (live ? E.outCubic(q) * 46 : 0)));
        discs[i].ring.style.opacity = live ? String(1 - q) : '0';
      });
    };
  }

  function ringsMotif(root) {
    const svg = sv('svg', { class: 'motif', viewBox: '0 0 760 860' });
    const rings = [0, 1, 2, 3].map(() => sv('circle', { cx: 400, cy: 430, r: 10, fill: 'none', stroke: 'var(--accent)', 'stroke-width': 6 }));
    svg.append(...rings, sv('circle', { cx: 400, cy: 430, r: 46, fill: 'var(--accent)' }));
    root.append(svg);
    return t => rings.forEach((r, i) => {
      const k = ((t * 0.45 + i / rings.length) % 1);
      r.setAttribute('r', String(46 + k * 330)); r.style.opacity = String((1 - k) * seg(t, 0.2, 0.6));
    });
  }

  Studio.register('title', {
    bg: 'ink',
    build(root, sc) {
      const fx = bgfx(root);
      const hasMotif = sc.motif !== null && sc.motif !== false;
      const motif = !hasMotif ? null : ((sc.motif && sc.motif.type) === 'rings' ? ringsMotif(root) : routeMotif(root, sc.motif || {}));
      const kLine = h('i');
      const kText = h('span', { text: sc.kicker || '' });
      const kicker = h('div', { class: 'kicker mono' }, kLine, kText);
      const h1 = h('h1', { class: 'display' });
      if (!hasMotif) h1.style.width = '1700px';
      const spans = words(h1, sc.title || '');
      const block = h('div', { style: 'position:absolute;inset:0;will-change:transform' });
      block.append(kicker, h1);
      root.append(block);
      if (!sc.kicker) kicker.style.display = 'none';
      fit(h1, hasMotif ? 1080 : 1700, sc.sub ? 520 : 620);
      // centre the block vertically
      const subH = sc.sub ? 110 : 0;
      const top = Math.round((1080 - h1.offsetHeight - subH) / 2) + 10;
      h1.style.top = top + 'px';
      kicker.style.top = (top - 78) + 'px';
      const under = Studio.underline(root, block, spans, h1);
      let sub = null;
      if (sc.sub) {
        sub = h('p', { class: 'sub body', text: sc.sub });
        sub.style.top = (top + h1.offsetHeight + (under ? 52 : 34)) + 'px';
        block.append(sub);
      }
      return t => {
        fx(t);
        kLine.style.transform = `scaleX(${seg(t, 0.05, 0.6, E.outExpo)})`;
        kText.style.opacity = String(seg(t, 0.2, 0.5));
        kText.style.transform = `translateX(${(1 - seg(t, 0.2, 0.6, E.outExpo)) * -24}px)`;
        reveal(spans, t, 0.25, 0.075, 0.8);
        const tEnd = 0.25 + spans.length * 0.075;
        if (under) under.style.transform = `scaleX(${seg(t, tEnd + 0.1, 0.55, E.outExpo)})`;
        if (sub) { const p = seg(t, tEnd + 0.2, 0.6, E.outExpo); sub.style.opacity = String(p); sub.style.transform = `translateY(${(1 - p) * 30}px)`; }
        // slow push so the held frame is never still
        block.style.transform = `translateX(${t * 5}px)`;
        if (motif) motif(t);
      };
    },
  });
})();
