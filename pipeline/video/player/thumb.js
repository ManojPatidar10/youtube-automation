/* Thumbnail builder (1280x720). Same fonts, colours and icons as the video, so a channel's
   thumbnails and videos read as one identity.
   Spec: { kicker, lines: ["How UPI", "moves your", "*money*"], lang, theme,
           art: { type: "route", icons: [from, to] } | { type: "icon", icon } | null }       */
(function () {
  'use strict';
  const { h, sv, rich, icon } = Studio;

  function disc(svg, x, y, r, name, fill, stroke, ink) {
    svg.append(sv('circle', { cx: x, cy: y, r, fill, stroke, 'stroke-width': 10 }));
    const ic = icon(name, { color: ink, stroke: 3.4 });
    const s = r * 1.12;
    ic.setAttribute('x', x - s / 2); ic.setAttribute('y', y - s / 2); ic.setAttribute('width', s); ic.setAttribute('height', s);
    svg.append(ic);
  }

  const ART = {
    route(svg, spec) {
      const [a, b] = spec.icons || ['phone', 'bank'];
      const A = [190, 545], B = [415, 178];
      svg.append(sv('path', { d: `M${A} Q 240 330 ${B}`, fill: 'none', stroke: 'var(--accent)', 'stroke-width': 14, 'stroke-linecap': 'round', 'stroke-dasharray': '2 34' }));
      disc(svg, A[0], A[1], 118, a, 'var(--paper)', 'var(--paper)', 'var(--ink)');
      disc(svg, B[0], B[1], 118, b, 'var(--accent)', 'var(--accent)', 'var(--ink)');
      const cx = 271, cy = 346;   // the coin, mid-flight
      svg.append(sv('circle', { cx, cy, r: 62, fill: 'var(--accent-2)', stroke: 'var(--ink)', 'stroke-width': 10 }));
      const ru = icon('rupee', { color: '#fff', stroke: 4.6 });
      ru.setAttribute('x', cx - 37); ru.setAttribute('y', cy - 37); ru.setAttribute('width', 74); ru.setAttribute('height', 74);
      svg.append(ru);
    },
    icon(svg, spec) {
      disc(svg, 290, 360, 210, spec.icon || 'bolt', 'var(--accent)', 'var(--accent)', 'var(--ink)');
    },
  };

  Studio.thumb = async function (spec) {
    const rootEl = document.documentElement;
    rootEl.lang = spec.lang || 'en';
    rootEl.classList.toggle('nolatin', !/^en\b/.test(rootEl.lang));
    for (const k in (spec.theme || {})) rootEl.style.setProperty('--' + k, spec.theme[k]);
    const sample = JSON.stringify(spec) + ' 0123456789₹';
    await Promise.all([document.fonts.load('800 40px Anek', sample), document.fonts.load('600 20px JBMono', sample)]);
    await document.fonts.ready;

    const root = document.getElementById('thumb');
    root.innerHTML = '';
    const hasArt = !!spec.art;
    root.append(h('div', { class: 'dots' }));
    if (hasArt) root.append(h('div', { class: 'slab' }));
    if (spec.kicker) root.append(h('div', { class: 'kick mono' }, h('i'), h('span', { text: spec.kicker })));
    const title = h('div', { class: 'title display' });
    const maxW = hasArt ? 700 : 1160;
    title.style.width = maxW + 'px';
    const lines = (spec.lines || []).map(text => {
      const line = h('div', { class: 'line' });
      rich(text).forEach(tok => { if (tok.br) return; line.append(tok.em ? h('span', { class: 'box', text: tok.t }) : h('span', { text: tok.t }), ' '); });
      title.append(line);
      return line;
    });
    root.append(title);
    // biggest type that fits both the width and the height
    let fs = 190;
    const fits = () => lines.every(l => { l.style.width = 'max-content'; const ok = l.offsetWidth <= maxW; l.style.width = ''; return ok; }) && lines.reduce((n, l) => n + l.offsetHeight, 0) <= (spec.kicker ? 560 : 640);
    lines.forEach(l => { l.style.fontSize = fs + 'px'; });
    while (!fits() && fs > 60) { fs -= 4; lines.forEach(l => { l.style.fontSize = fs + 'px'; }); }
    if (spec.kicker) title.style.paddingTop = '40px';
    if (hasArt) {
      const svg = sv('svg', { class: 'art', viewBox: '0 0 560 720' });
      (ART[spec.art.type] || ART.icon)(svg, spec.art);
      root.append(svg);
    }
    return { fontSize: fs, lines: lines.length };
  };
})();
