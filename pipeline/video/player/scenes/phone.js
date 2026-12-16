/* Scene "phone": a drawn phone walks through app screens while numbered steps light up.
   Fields: heading, steps: [{ screen: "scan"|"amount"|"pin"|"done", label, ... }]
     scan   : hint
     amount : value ("₹120"), payee ("Shop")
     pin    : digits (4 or 6), hint
     done   : title ("Paid"), value                                                        */
(function () {
  'use strict';
  const { h, sv, E, seg, lerp, clamp, words, reveal, fit, bgfx, icon, rng } = Studio;

  function fakeQR(seed) {
    // Looks like a QR code, decodes to nothing: finder squares plus seeded noise.
    const n = 25, svg = sv('svg', { viewBox: `-2 -2 ${n + 4} ${n + 4}`, 'shape-rendering': 'crispEdges' });
    const r = rng(seed);
    const finder = (x, y) => x < 8 && y < 8 || x >= n - 8 && y < 8 || x < 8 && y >= n - 8;
    let d = '';
    for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) if (!finder(x, y) && r() < 0.48) d += `M${x} ${y}h1v1h-1z`;
    svg.append(sv('path', { d, fill: 'var(--ink)' }));
    [[0, 0], [n - 7, 0], [0, n - 7]].forEach(([x, y]) => {
      svg.append(sv('rect', { x: x + 0.5, y: y + 0.5, width: 6, height: 6, fill: 'none', stroke: 'var(--ink)', 'stroke-width': 1 }),
        sv('rect', { x: x + 2, y: y + 2, width: 3, height: 3, fill: 'var(--ink)' }));
    });
    return svg;
  }

  const KEYS = ['1', '2', '3', '4', '5', '6', '7', '8', '9', '', '0', '⌫'];
  function keypad() {
    const grid = h('div', { class: 'keys' });
    const keys = KEYS.map(k => { const b = h('b', { text: k }); if (!k) b.style.visibility = 'hidden'; grid.append(b); return b; });
    return { grid, press(ch, amt) { const b = keys[KEYS.indexOf(ch)]; if (b) b.style.background = amt > 0.02 ? `color-mix(in srgb, var(--accent) ${Math.round(amt * 100)}%, var(--paper-2))` : ''; }, clear() { keys.forEach(b => { b.style.background = ''; }); } };
  }

  const SCREENS = {
    scan(step) {
      const el = h('div', { class: 'screen scan' }, h('div', { class: 'sh', text: step.header || 'Scan to pay' }));
      const beam = h('div', { class: 'beam' });
      const box = h('div', { class: 'qrbox' }, fakeQR(step.seed || 7), h('div', { class: 'corner c1' }), h('div', { class: 'corner c2' }), h('div', { class: 'corner c3' }), h('div', { class: 'corner c4' }), beam);
      el.append(box, h('div', { class: 'scanhint', text: step.hint || 'Point at any UPI QR' }));
      return { el, update(t, d) {
        const k = (t * 0.9) % 1;
        beam.style.transform = `translateY(${lerp(10, 274, E.inOutSine(k < 0.5 ? k * 2 : 2 - k * 2))}px)`;
        const lock = seg(t, d * 0.72, 0.3, E.outBack);
        box.style.transform = `scale(${1 + 0.06 * lock})`;
        beam.style.opacity = String(1 - seg(t, d * 0.72, 0.2));
      } };
    },
    amount(step) {
      const value = String(step.value || '₹120');
      const el = h('div', { class: 'screen amount-s' }, h('div', { class: 'sh', text: step.header || 'Paying' }));
      const shopIc = icon('shop', { color: 'var(--ink)' });
      el.append(h('div', { class: 'payee' }, h('i', null, shopIc), h('span', { text: step.payee || 'Shop' })));
      const txt = h('span'), caret = h('span', { class: 'caret' });
      el.append(h('div', { class: 'amount display' }, txt, caret));
      const pad = keypad();
      el.append(pad.grid);
      const digits = value.replace(/^[^0-9]+/, '');
      const prefix = value.slice(0, value.length - digits.length);
      return { el, update(t, d) {
        const t0 = 0.45, each = Math.min(0.32, (d * 0.8 - t0) / digits.length);
        const n = clamp(Math.floor((t - t0) / each) + 1, 0, digits.length);
        txt.textContent = prefix + digits.slice(0, n);
        caret.style.opacity = (Math.floor(t * 2.5) % 2 === 0) ? '1' : '0.15';
        pad.clear();
        for (let i = 0; i < digits.length; i++) { const dt = t - (t0 + i * each); if (dt >= 0 && dt < 0.3) pad.press(digits[i], 1 - dt / 0.3); }
      } };
    },
    pin(step) {
      const count = step.digits || 4;
      const el = h('div', { class: 'screen pin-s' }, h('div', { class: 'sh', text: step.header || 'UPI PIN' }));
      el.append(h('div', { class: 'lock' }, icon('lock', { color: 'var(--ink)' })));
      const dots = Array.from({ length: count }, () => h('i'));
      el.append(h('div', { class: 'pinrow' }, dots), h('div', { class: 'pinlabel', text: step.hint || 'Enter your UPI PIN' }));
      const pad = keypad();
      el.append(pad.grid);
      const fakeKeys = ['4', '8', '1', '6', '2', '9'];
      return { el, update(t, d) {
        const t0 = 0.4, each = Math.min(0.28, (d * 0.8 - t0) / count);
        pad.clear();
        dots.forEach((dot, i) => {
          const dt = t - (t0 + i * each);
          const p = seg(dt, 0, 0.25, E.outBack);
          dot.style.background = dt >= 0 ? 'var(--ink)' : 'transparent';
          dot.style.transform = `scale(${dt >= 0 ? 0.7 + 0.3 * p : 1})`;
          if (dt >= 0 && dt < 0.3) pad.press(fakeKeys[i % fakeKeys.length], 1 - dt / 0.3);
        });
      } };
    },
    done(step) {
      const el = h('div', { class: 'screen done' });
      const tick = h('div', { class: 'tick' }, icon('check', { color: 'var(--ok)', stroke: 5 }));
      const path = tick.querySelector('path');
      el.append(tick, h('div', { class: 'dl display', text: step.title || 'Paid' }));
      if (step.value) el.append(h('div', { class: 'dv', text: step.value }));
      return { el, update(t) {
        tick.style.transform = `scale(${seg(t, 0.15, 0.6, E.spring)})`;
        path.style.strokeDasharray = '60'; path.style.strokeDashoffset = String(60 * (1 - seg(t, 0.35, 0.4)));
      } };
    },
  };

  Studio.register('phone', {
    bg: 'paper',
    build(root, sc, ctx) {
      const fx = bgfx(root);
      const steps = sc.steps || [];
      const wrap = h('div', { class: 'screenwrap' }, h('div', { class: 'notch' }));
      const device = h('div', { class: 'device' }, wrap);
      const screens = steps.map(st => { const s = (SCREENS[st.screen] || SCREENS.done)(st); wrap.append(s.el); return s; });
      const h2 = h('h2', { class: 'display' });
      const hs = words(h2, sc.heading || '');
      const copy = h('div', { class: 'copy' }, h2);
      const rows = steps.map((st, i) => {
        const plate = h('div', { class: 'plate' });
        const num = h('div', { class: 'num mono' }, h('div', { class: 'ring' }), plate, String(i + 1).padStart(2, '0'));
        const lbl = h('div', { class: 'lbl', text: st.label || '' });
        const row = h('div', { class: 'steprow' }, num, lbl);
        copy.append(row);
        return { row, plate, lbl, num };
      });
      root.append(device, copy);
      fit(h2, 1000, 260);
      rows.forEach(r => { let fs = 64; while (r.lbl.scrollWidth > 830 && fs > 34) { fs -= 2; r.lbl.style.fontSize = fs + 'px'; } });
      // time budget: intro, then equal slices per step
      const intro = 0.7, tail = 0.25;
      const slice = (ctx.dur - intro - tail) / Math.max(1, steps.length);
      return t => {
        fx(t);
        const inP = seg(t, 0.05, 0.9, E.outExpo);
        device.style.transform = `translateY(${(1 - inP) * 900 + Math.sin(t * 1.3) * 8}px) rotate(${-5 + (1 - inP) * -10 + Math.sin(t * 0.9) * 0.6}deg)`;
        reveal(hs, t, 0.15, 0.07, 0.75);
        const pos = (t - intro) / slice;            // which step we are in, fractional
        const cur = clamp(Math.floor(pos), 0, steps.length - 1);
        screens.forEach((s, i) => {
          // screen i slides in from the right at its start, out to the left when i+1 starts
          const a = i === 0 ? 1 : seg(t, intro + i * slice - 0.12, 0.5, E.inOutCubic);
          const b = i === steps.length - 1 ? 0 : seg(t, intro + (i + 1) * slice - 0.12, 0.5, E.inOutCubic);
          s.el.style.transform = `translateX(${(1 - a) * 100 - b * 100}%)`;
          s.el.style.visibility = (a <= 0 || b >= 1) ? 'hidden' : 'visible';
          if ((a > 0 && a < 1) || (b > 0 && b < 1)) s.el.dataset.lint = 'skip'; else delete s.el.dataset.lint;   // sliding: clipped on purpose
          s.update(Math.max(0, t - (intro + i * slice)), slice);
        });
        rows.forEach((r, i) => {
          const appear = seg(t, 0.45 + i * 0.1, 0.6, E.outExpo);
          const on = seg(t, intro + i * slice - 0.05, 0.4, E.outExpo);
          const off = i === steps.length - 1 ? 0 : seg(t, intro + (i + 1) * slice - 0.05, 0.4, E.outCubic);
          r.row.style.opacity = String(appear * lerp(0.38, 1, on));
          r.row.style.transform = `translateX(${(1 - appear) * 60 + (on - off) * 18}px)`;
          r.plate.style.transform = `scaleX(${on})`;
          r.plate.style.background = off > 0 ? `color-mix(in srgb, var(--accent) ${Math.round((1 - off) * 100)}%, var(--ok))` : '';
          r.num.style.color = off > 0.5 ? '#fff' : '';
        });
      };
    },
  });
})();
