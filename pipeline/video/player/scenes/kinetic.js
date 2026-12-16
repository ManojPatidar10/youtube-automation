/* Scene "kinetic": words hit the screen one per beat, then lock up as a row of chips
   above a tagline.
   Fields: words: ["Scan.", "Route.", ...], tagline (use *stars* for emphasis), foot      */
(function () {
  'use strict';
  const { h, sv, E, seg, lerp, clamp, words, reveal, fit, bgfx, icon } = Studio;

  Studio.register('kinetic', {
    bg: 'accent',
    build(root, sc, ctx) {
      const fx = bgfx(root);
      const list = sc.words || [];
      const blob = h('div', { class: 'blob' });
      root.append(blob);
      const bigs = list.map(w => { const el = h('div', { class: 'big display', text: w }); root.append(el); return el; });
      // one size for all, set by the widest word
      let fs = 400;
      const widest = () => Math.max(...bigs.map(b => { b.style.width = 'max-content'; const w = b.offsetWidth; b.style.width = ''; return w; }));
      while (bigs.length && widest() > 1640 && fs > 120) { fs -= 12; bigs.forEach(b => { b.style.fontSize = fs + 'px'; b.style.marginTop = (-fs * 0.54) + 'px'; }); }

      const row = h('div', { class: 'row' });
      const chips = [];
      list.forEach((w, i) => {
        if (i) { const ar = icon('arrow', { stroke: 4.5 }); row.append(ar); chips.push({ el: ar, arrow: true }); }
        const c = h('div', { class: 'chip mono' + (i === list.length - 1 ? ' last' : ''), text: w.replace(/[.!]+$/, '') });
        row.append(c); chips.push({ el: c });
      });
      const tag = h('div', { class: 'tagline display' });
      const ts = words(tag, sc.tagline || '');
      root.append(row, tag);
      fit(tag, 1728, 400);
      let rowFs = 30;
      while (row.scrollWidth > 1728 && rowFs > 16) { rowFs -= 2; chips.forEach(c => { if (!c.arrow) c.el.style.fontSize = rowFs + 'px'; }); }
      tag.style.top = Math.round((1080 - tag.offsetHeight) / 2 + 70) + 'px';
      row.style.top = (parseFloat(tag.style.top) - 150) + 'px';
      const under = Studio.underline(root, root, ts, tag);
      const foot = h('div', { class: 'foot mono', text: sc.foot || '' });
      root.append(foot);

      const n = Math.max(1, list.length);
      const beat = Math.min(0.55, (ctx.dur * 0.52) / n);
      const t0 = 0.15, tLock = t0 + n * beat;
      return t => {
        fx(t);
        bigs.forEach((el, i) => {
          const ta = t0 + i * beat;
          // slot machine: the word leaving and the word arriving ride the same curve,
          // one text-height apart, so they can never sit on top of each other
          const a = seg(t, ta, 0.4, E.outExpo);
          const b = seg(t, ta + beat, 0.4, E.outExpo);
          el.style.opacity = String(t < ta ? 0 : 1 - seg(t, ta + beat, 0.16));
          el.style.transform = `translateY(${((1 - a) - b) * fs * 1.25}px) scale(${lerp(1.1, 1, a)})`;
        });
        // the disc breathes on every beat, then floods the frame for the lock-up
        const bi = clamp(Math.floor((t - t0) / beat), 0, n - 1);
        const bp = seg(t, t0 + bi * beat, 0.4, E.spring);
        const flood = seg(t, tLock - 0.05, 0.7, E.inOutCubic);
        blob.style.transform = `scale(${(0.72 + 0.1 * bp + (bi % 2) * 0.05) * (1 - flood) + flood * 3.2})`;
        blob.style.opacity = String(seg(t, 0, 0.3));
        chips.forEach((c, i) => {
          const p = seg(t, tLock + 0.1 + i * 0.045, 0.6, E.spring);
          c.el.style.transform = `scale(${p})`; c.el.style.opacity = String(clamp(p * 4));
        });
        reveal(ts, t, tLock + 0.3, 0.07, 0.75);
        if (under) under.style.transform = `scaleX(${seg(t, tLock + 0.3 + ts.length * 0.07 + 0.15, 0.5, E.outExpo)})`;
        foot.style.opacity = String(seg(t, tLock + 0.8, 0.5));
      };
    },
  });
})();
