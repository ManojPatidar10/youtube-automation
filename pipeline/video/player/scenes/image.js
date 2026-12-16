/* Scene "image": a full-bleed picture you made or own, with a slow push-in and a caption.
   Fields: src (path relative to the storyboard), heading, sub, credit,
           zoom: [from, to] or a single number = end zoom from 1 (default [1.04, 1.14]), focus: "50% 50%"
           A missing src (warned at load) draws the channel texture with a small 'image missing' line.                       */
(function () {
  'use strict';
  const { h, E, seg, lerp, words, reveal, fit } = Studio;
  Studio.register('image', {
    bg: 'ink',
    build(root, sc, ctx) {
      const pic = h('div', { class: 'pic' });
      if (sc._missing) { pic.classList.add('missing'); Studio.bgfx(pic); } else pic.style.backgroundImage = `url("${ctx.base}${sc.src}")`;
      if (sc.focus) { pic.style.backgroundPosition = sc.focus; pic.style.transformOrigin = sc.focus; }
      const h2 = h('h2', { class: 'display' });
      const hs = words(h2, sc.heading || '');
      const sub = h('div', { class: 'sub body', text: sc.sub || '' });
      const card = h('div', { class: 'card' }, h2, sub);
      const host = root.classList.contains('fit') ? root.parentElement : root;   // picture stays full-bleed
      host.prepend(pic, h('div', { class: 'shade' }));
      root.append(card, h('div', { class: 'credit mono', text: (sc._missing ? `image missing: ${sc.src} · ` : '') + (sc.credit || '') }));
      fit(h2, 1400, 330);
      const z = typeof sc.zoom === 'number' ? [1, sc.zoom] : Array.isArray(sc.zoom) && sc.zoom.length === 2 ? sc.zoom : [1.04, 1.14];
      return t => {
        pic.style.transform = `scale(${lerp(z[0], z[1], t / (ctx.dur + 1))})`;
        reveal(hs, t, 0.25, 0.07, 0.75);
        const p = seg(t, 0.7, 0.6, E.outExpo);
        sub.style.opacity = String(p); sub.style.transform = `translateY(${(1 - p) * 24}px)`;
      };
    },
  });
})();
