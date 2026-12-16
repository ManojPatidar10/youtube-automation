/* Scene "flow": a node-and-wire diagram. Messages travel along the wires step by step
   while a caption bar says what each hop means.
   Fields: heading,
     nodes: [{ id, label, sub, icon, x, y, big }]        x,y are fractions of the frame (disc centre)
     edges: [[idA, idB], ...]                            wires drawn before anything moves
     steps: [{ text, paths: [[id, id, ...], ...],        each path is a multi-hop trip; paths in one step run together
               badge: { node, text, tone: "debit"|"credit"|"ok" }, check: [id, ...] }]        */
(function () {
  'use strict';
  const { h, sv, E, seg, lerp, clamp, words, reveal, fit, bgfx, icon, W, H } = Studio;

  Studio.register('flow', {
    bg: 'ink',
    build(root, sc, ctx) {
      const fx = bgfx(root);
      const world = h('div', { class: 'world' });
      const wires = sv('svg', { class: 'wires', viewBox: `0 0 ${W} ${H}` });
      world.append(wires);
      const h2 = h('h2', { class: 'display' });
      const hs = words(h2, sc.heading || '');
      root.append(world, h2);
      fit(h2, 1500, 110);

      // ---- nodes ----
      const N = {};
      (sc.nodes || []).forEach((n, i) => {
        const r = n.big ? 98 : 74;
        const px = n.x * W, py = n.y * H;
        const ring = h('div', { class: 'ring' });
        const disc = h('div', { class: 'disc' }, ring, icon(n.icon || 'doc', { color: n.big ? 'var(--ink)' : 'var(--fg)' }));
        const el = h('div', { class: 'node' + (n.big ? ' big' : '') }, disc, h('div', { class: 'nl', text: n.label || '' }));
        if (n.sub) el.append(h('div', { class: 'ns mono', text: n.sub }));
        el.style.left = px + 'px'; el.style.top = (py - r) + 'px';
        el.style.transformOrigin = `50% ${r}px`;
        world.append(el);
        N[n.id] = { ...n, px, py, r, el, disc, ring, hits: [], order: i };
      });
      const need = id => { if (!N[id]) throw new Error(`flow: unknown node "${id}"`); return N[id]; };

      // a wire between two discs, trimmed so it stops short of both
      const hop = (a, b) => {
        const A = need(a), B = need(b);
        const dx = B.px - A.px, dy = B.py - A.py, len = Math.hypot(dx, dy), ux = dx / len, uy = dy / len;
        const g = 16;
        return { x1: A.px + ux * (A.r + g), y1: A.py + uy * (A.r + g), x2: B.px - ux * (B.r + g), y2: B.py - uy * (B.r + g), len: len - A.r - B.r - 2 * g };
      };
      const tracks = (sc.edges || []).map(([a, b]) => {
        const q = hop(a, b);
        const line = sv('line', { x1: q.x1, y1: q.y1, x2: q.x2, y2: q.y2, stroke: 'var(--line)', 'stroke-width': 6, 'stroke-linecap': 'round', 'stroke-dasharray': `${q.len} ${q.len}` });
        wires.append(line);
        return { line, len: q.len };
      });

      // ---- steps ----
      const steps = sc.steps || [];
      const intro = Math.min(1.3, ctx.dur * 0.18), tail = 0.35;
      const slice = (ctx.dur - intro - tail) / Math.max(1, steps.length);
      const travel = Math.min(slice * 0.62, 1.5);
      const panel = h('div', { class: 'panel' });
      const stepbar = h('div', { class: 'stepbar' }, panel);
      root.append(stepbar);
      const S = steps.map((st, si) => {
        const t0 = intro + si * slice;
        const trips = (st.paths || []).map(path => {
          const hops = [];
          const per = travel / Math.max(1, path.length - 1);
          for (let k = 0; k < path.length - 1; k++) {
            const q = hop(path[k], path[k + 1]);
            const lit = sv('line', { x1: q.x1, y1: q.y1, x2: q.x2, y2: q.y2, stroke: 'var(--accent)', 'stroke-width': 8, 'stroke-linecap': 'round', 'stroke-dasharray': `${q.len} ${q.len}`, 'stroke-dashoffset': q.len });
            wires.append(lit);
            hops.push({ ...q, lit, ts: t0 + k * per, te: t0 + (k + 1) * per });
            need(path[k + 1]).hits.push(t0 + (k + 1) * per);
          }
          const halo = sv('circle', { r: 30, fill: 'var(--accent)', opacity: 0.25 });
          const dot = sv('circle', { r: 14, fill: 'var(--paper)', stroke: 'var(--accent)', 'stroke-width': 6 });
          const g = sv('g', {}, halo, dot);
          return { hops, g };
        });
        const arrive = t0 + travel;
        let badge = null;
        if (st.badge) {
          const n = need(st.badge.node);
          badge = h('div', { class: 'badge ' + (st.badge.tone || 'ok'), text: st.badge.text });
          world.append(badge);
          // sit on the outer side of the node, away from the wires that run to the middle
          const side = st.badge.side || (n.px < W / 2 ? 'left' : 'right');
          badge.style.left = (side === 'left' ? n.px - n.r * 0.5 - badge.offsetWidth : n.px + n.r * 0.5) + 'px';
          badge.style.top = (n.py - n.r - 34) + 'px';
          badge.style.transformOrigin = side === 'left' ? '100% 100%' : '0% 100%';
        }
        const ticks = (st.check || []).map(id => {
          const n = need(id);
          const el = h('div', { class: 'tickmark' }, icon('check', { color: '#fff', stroke: 6 }));
          el.style.left = (n.px < W / 2 ? n.px - n.r * 0.42 - 60 : n.px + n.r * 0.42) + 'px'; el.style.top = (n.py - n.r - 8) + 'px';
          world.append(el);
          return el;
        });
        const st_ = h('div', { class: 'st', text: st.text || '' });
        const line = h('div', { class: 'stepline' }, h('div', { class: 'sn mono', text: `${si + 1} / ${steps.length}` }), st_);
        stepbar.append(line);
        let fs = 58; while (st_.offsetWidth + line.firstChild.offsetWidth + 28 > 1640 && fs > 30) { fs -= 2; st_.style.fontSize = fs + 'px'; }
        return { t0, trips, arrive, badge, ticks, line };
      });
      // packets drawn last so they sit above every wire
      S.forEach(s => s.trips.forEach(tr => wires.append(tr.g)));

      // Camera: lean a little toward whatever is moving. The focus point is low-pass
      // filtered once here, frame by frame, so seek() stays a pure lookup.
      const posAt = (tr, t) => {
        for (const hp of tr.hops) if (t >= hp.ts && t < hp.te) {
          const e = E.inOutCubic(clamp((t - hp.ts) / (hp.te - hp.ts)));
          return [lerp(hp.x1, hp.x2, e), lerp(hp.y1, hp.y2, e)];
        }
        return null;
      };
      const camN = Math.ceil((ctx.dur + 2) * ctx.fps), cam = new Float32Array(camN * 2);
      let fx0 = W / 2, fy0 = H / 2, tx = W / 2, ty = H / 2;
      for (let f = 0; f < camN; f++) {
        const t = f / ctx.fps;
        let sx = 0, sy = 0, n = 0;
        S.forEach(s => s.trips.forEach(tr => { const q = posAt(tr, t); if (q) { sx += q[0]; sy += q[1]; n++; } }));
        if (n) { tx = sx / n; ty = sy / n; }
        if (t > ctx.dur - tail) { tx = W / 2; ty = H / 2; }
        fx0 += (tx - fx0) * 0.09; fy0 += (ty - fy0) * 0.09;
        cam[f * 2] = fx0; cam[f * 2 + 1] = fy0;
      }

      return t => {
        fx(t);
        reveal(hs, t, 0.1, 0.06, 0.7);
        { const pp = seg(t, intro - 0.45, 0.6, E.outExpo); panel.style.transform = `scaleX(${0.6 + 0.4 * pp})`; panel.style.opacity = String(pp); }
        tracks.forEach((tr, i) => { tr.line.setAttribute('stroke-dashoffset', String(tr.len * (1 - seg(t, 0.45 + i * 0.08, 0.7, E.inOutCubic)))); });
        S.forEach((s, si) => {
          s.trips.forEach(tr => {
            tr.hops.forEach(hp => {
              const e = E.inOutCubic(clamp((t - hp.ts) / (hp.te - hp.ts)));
              hp.lit.setAttribute('stroke-dashoffset', String(hp.len * (1 - e)));
              // once travelled, a wire stays softly lit
              hp.lit.style.opacity = String(t < hp.ts ? 0 : lerp(1, 0.4, seg(t, hp.te, 0.6)));
            });
            const q = posAt(tr, t);
            tr.g.style.display = q ? '' : 'none';
            if (q) tr.g.setAttribute('transform', `translate(${q[0]} ${q[1]})`);
          });
          if (s.badge) { const p = seg(t, s.arrive + 0.05, 0.6, E.spring); s.badge.style.transform = `scale(${p})`; s.badge.style.opacity = String(clamp(p * 4)); }
          s.ticks.forEach(el => { const p = seg(t, s.arrive + 0.05, 0.6, E.spring); el.style.transform = `scale(${p})`; el.style.opacity = String(clamp(p * 4)); });
          const a = seg(t, s.t0 - 0.05, 0.45, E.outExpo);
          const b = si === S.length - 1 ? 0 : seg(t, s.t0 + slice - 0.2, 0.25, E.inCubic);
          s.line.style.opacity = String(a * (1 - b));
          s.line.style.transform = `translateY(${(1 - a) * 46 - b * 40}px)`;
        });
        Object.values(N).forEach(n => {
          const pop = seg(t, 0.2 + n.order * 0.09, 0.7, E.spring);
          let bump = 0, ring = -1;
          n.hits.forEach(ht => { const d = t - ht; if (d >= 0 && d < 0.7) { bump = Math.max(bump, Math.sin(Math.PI * clamp(d / 0.35)) * 0.09); ring = d / 0.7; } });
          n.el.style.transform = `scale(${pop * (1 + bump)})`;
          n.el.style.opacity = String(clamp(pop * 3));
          // arrival: a soft halo breathes out from the disc (kept translucent so it can pass under labels)
          n.disc.style.boxShadow = ring >= 0 ? `0 0 0 ${(E.outCubic(ring) * 46).toFixed(1)}px color-mix(in srgb, var(--accent) ${Math.round((1 - ring) * 42)}%, transparent)` : '';
          n.ring.style.opacity = ring >= 0 ? String(1 - ring) : '0';
        });
        const f = clamp(Math.round(t * ctx.fps), 0, camN - 1);
        const zoom = 1 + 0.03 * seg(t, intro - 0.3, 1.2, E.inOutSine);
        world.style.transformOrigin = `${W / 2}px ${H / 2}px`;
        world.style.transform = `translate(${(W / 2 - cam[f * 2]) * 0.05}px, ${(H / 2 - cam[f * 2 + 1]) * 0.05}px) scale(${zoom})`;
      };
    },
  });
})();
