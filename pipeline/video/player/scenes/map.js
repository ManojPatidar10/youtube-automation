/* Scene "map": pins placed by real latitude/longitude (Mercator), animated arcs between
   them, a labelled graticule, and optionally land outlines from a GeoJSON file.
   Fields: heading, sub, bounds: { lon: [w, e], lat: [s, n] }, grid (degrees, default 5),
     pins: [{ id, label, lat, lon, at: "right"|"left"|"top"|"bottom" }]   label is optional
     arcs: [[idA, idB], ...]
     outline: "file.geojson"   optional; path relative to the storyboard. No boundary data
              is bundled: supply a file whose borders are correct for your audience.     */
(function () {
  'use strict';
  const { h, sv, E, seg, lerp, clamp, words, reveal, fit, bgfx } = Studio;
  const merc = lat => Math.log(Math.tan(Math.PI / 4 + (lat * Math.PI / 180) / 2));

  Studio.register('map', {
    bg: 'ink',
    build(root, sc, ctx) {
      const fx = bgfx(root);
      const h2 = h('h2', { class: 'display' });
      const hs = words(h2, sc.heading || '');
      const sub = h('div', { class: 'sub body', text: sc.sub || '' });
      const copy = h('div', { class: 'copy' }, h2, sub);
      root.append(copy);
      fit(h2, 800, 520);

      const box = { x: 960, y: 120, w: 860, h: 850 };
      const b = sc.bounds || { lon: [67, 98], lat: [6, 37] };
      const mx0 = b.lon[0], mx1 = b.lon[1], my0 = merc(b.lat[0]), my1 = merc(b.lat[1]);
      const k = Math.min(box.w / ((mx1 - mx0) * Math.PI / 180), box.h / (my1 - my0));
      const mw = (mx1 - mx0) * Math.PI / 180 * k, mh = (my1 - my0) * k;
      const ox = (box.w - mw) / 2, oy = (box.h - mh) / 2;
      const P = (lat, lon) => [ox + (lon - mx0) * Math.PI / 180 * k, oy + (my1 - merc(lat)) * k];

      const mapbox = h('div', { class: 'mapbox' });
      Object.assign(mapbox.style, { left: box.x + 'px', top: box.y + 'px', width: box.w + 'px', height: box.h + 'px' });
      const svg = sv('svg', { viewBox: `0 0 ${box.w} ${box.h}` });
      mapbox.append(svg);
      root.append(mapbox);

      // graticule
      const g = sc.grid || 5, gl = [];
      for (let lon = Math.ceil(b.lon[0] / g) * g; lon <= b.lon[1]; lon += g) {
        const [x] = P(b.lat[0], lon);
        const ln = sv('line', { x1: x, y1: oy, x2: x, y2: oy + mh, stroke: 'var(--line)', 'stroke-width': 2, opacity: 0.7 });
        const tx = sv('text', { x, y: oy + mh + 30, 'text-anchor': 'middle', class: 'grat' }); tx.textContent = `${lon}°E`;
        svg.append(ln, tx); gl.push(ln, tx);
      }
      for (let lat = Math.ceil(b.lat[0] / g) * g; lat <= b.lat[1]; lat += g) {
        const [, y] = P(lat, b.lon[0]);
        const ln = sv('line', { x1: ox, y1: y, x2: ox + mw, y2: y, stroke: 'var(--line)', 'stroke-width': 2, opacity: 0.7 });
        const tx = sv('text', { x: ox - 14, y: y + 6, 'text-anchor': 'end', class: 'grat' }); tx.textContent = `${lat}°N`;
        svg.append(ln, tx); gl.push(ln, tx);
      }

      // optional land outline (GeoJSON, inlined by the renderer as scene._outline)
      const land = [];
      const rings = [];
      const eat = geo => {
        if (!geo) return;
        if (geo.type === 'FeatureCollection') geo.features.forEach(f => eat(f.geometry));
        else if (geo.type === 'Feature') eat(geo.geometry);
        else if (geo.type === 'Polygon') rings.push(...geo.coordinates);
        else if (geo.type === 'MultiPolygon') geo.coordinates.forEach(p => rings.push(...p));
      };
      eat(sc._outline);
      if (rings.length) {
        const d = rings.map(r => r.map((c, i) => { const [x, y] = P(c[1], c[0]); return (i ? 'L' : 'M') + x.toFixed(1) + ' ' + y.toFixed(1); }).join('') + 'Z').join('');
        const path = sv('path', { d, fill: 'var(--surface)', stroke: 'var(--line)', 'stroke-width': 3, 'stroke-linejoin': 'round', 'fill-rule': 'evenodd' });
        svg.append(path); land.push(path);
      }

      // pins and arcs
      const pins = {};
      const arcG = sv('g', {}); svg.append(arcG);
      (sc.pins || []).forEach((p, i) => {
        const [x, y] = P(p.lat, p.lon);
        const halo = sv('circle', { cx: x, cy: y, r: 12, fill: 'none', stroke: 'var(--accent)', 'stroke-width': 4 });
        const dot = sv('circle', { cx: x, cy: y, r: p.label ? 11 : 8, fill: p.label ? 'var(--accent)' : 'var(--fg)' });
        dot.style.transformOrigin = `${x}px ${y}px`;
        svg.append(halo, dot);
        let lab = null;
        if (p.label) {
          lab = h('div', { class: 'pinlabel mono', text: p.label });
          mapbox.append(lab);
          const lw = lab.offsetWidth, at = p.at || 'right';
          lab.style.left = (at === 'left' ? x - lw - 22 : at === 'right' ? x + 22 : x - lw / 2) + 'px';
          lab.style.top = (at === 'top' ? y - 46 : at === 'bottom' ? y + 20 : y - 14) + 'px';
        }
        pins[p.id] = { x, y, halo, dot, lab, order: i, hits: [] };
      });
      const period = 2.6;
      const arcs = (sc.arcs || []).map(([a, bb], i) => {
        const A = pins[a], B = pins[bb];
        if (!A || !B) throw new Error(`map: unknown pin in arc ${a} -> ${bb}`);
        const dx = B.x - A.x, dy = B.y - A.y, len = Math.hypot(dx, dy);
        const bend = (i % 2 ? -1 : 1) * 0.24;
        const cx = (A.x + B.x) / 2 - dy * bend, cy = (A.y + B.y) / 2 + dx * bend - len * 0.08;
        const d = `M${A.x} ${A.y} Q ${cx} ${cy} ${B.x} ${B.y}`;
        const faint = sv('path', { d, fill: 'none', stroke: 'var(--accent)', 'stroke-width': 3, opacity: 0.5, 'stroke-linecap': 'round' });
        const hot = sv('path', { d, fill: 'none', stroke: 'var(--accent)', 'stroke-width': 6, 'stroke-linecap': 'round' });
        const spark = sv('circle', { r: 9, fill: 'var(--paper)' });
        arcG.append(faint, hot, spark);
        const L = hot.getTotalLength();
        faint.setAttribute('stroke-dasharray', `${L} ${L}`);
        return { A, B, faint, hot, spark, L, t0: 0.9 + i * (period / Math.max(1, (sc.arcs || []).length)) };
      });

      return t => {
        fx(t);
        reveal(hs, t, 0.1, 0.07, 0.75);
        const sp = seg(t, 0.5, 0.6, E.outExpo);
        sub.style.opacity = String(sp); sub.style.transform = `translateY(${(1 - sp) * 26}px)`;
        gl.forEach((el, i) => { el.style.opacity = String(0.7 * seg(t, 0.1 + i * 0.025, 0.6)); });
        land.forEach(el => { el.style.opacity = String(seg(t, 0.2, 0.8)); });
        Object.values(pins).forEach(p => {
          const pop = seg(t, 0.35 + p.order * 0.045, 0.6, E.spring);
          p.dot.style.transform = `scale(${pop})`;
          if (p.lab) p.lab.style.opacity = String(seg(t, 0.55 + p.order * 0.045, 0.5));
          p.ping = -1;
        });
        arcs.forEach(a => {
          const first = seg(t, a.t0, 0.8, E.inOutCubic);
          a.faint.setAttribute('stroke-dashoffset', String(a.L * (1 - first)));
          // a bright dash runs the arc once per period
          const k = t < a.t0 ? -1 : ((t - a.t0) % period) / 0.9;
          const live = k >= 0 && k < 1;
          const e = E.inOutCubic(clamp(k));
          const headAt = a.L * e, tailAt = a.L * E.inOutCubic(clamp(k - 0.22));
          a.hot.style.display = live ? '' : 'none';
          a.spark.style.display = live ? '' : 'none';
          if (live) {
            a.hot.setAttribute('stroke-dasharray', `0 ${tailAt} ${Math.max(0.01, headAt - tailAt)} ${a.L}`);
            const q = a.hot.getPointAtLength(headAt);
            a.spark.setAttribute('cx', q.x); a.spark.setAttribute('cy', q.y);
          }
          const since = t < a.t0 ? -1 : ((t - a.t0) % period) - 0.9;
          if (since >= 0 && since < 0.7) a.B.ping = Math.max(a.B.ping, since / 0.7);
          const sinceA = t < a.t0 ? -1 : ((t - a.t0) % period);
          if (sinceA >= 0 && sinceA < 0.5) a.A.ping = Math.max(a.A.ping, sinceA / 0.5);
        });
        Object.values(pins).forEach(p => {
          p.halo.setAttribute('r', String(12 + (p.ping >= 0 ? E.outCubic(p.ping) * 20 : 0)));
          p.halo.style.opacity = p.ping >= 0 ? String(1 - p.ping) : '0';
        });
        mapbox.style.transform = `scale(${1 + 0.035 * seg(t, 0, ctx.dur + 1, E.linear)})`;
      };
    },
  });
})();
