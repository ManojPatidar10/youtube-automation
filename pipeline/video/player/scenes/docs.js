/* Document scenes.
   ch1 ledger:      ledger (line-by-line sheet closed with a double rule), citation (re-typeset
                    excerpt with an underlined line and a page stamp).
   ch4 notebook:    terminal (raw output typed and streamed, highlight bars), clause (spec clause
                    with highlighted phrases, optional measured result), bitgrid (cells lit
                    region by region), measure (ruler with a spec band and readings).          */
(function () {
  'use strict';
  const { h, sv, E, seg, clamp, lerp, fit, bgfx, heading, rise, writeOn, fmtVal, fmtNum, reveal, words, beat } = Studio;
  const num = (v, d) => (typeof v === 'number' ? v : d);
  function source(root, text) {
    const el = h('div', { class: 'src mono', text: text || '' });
    root.append(el);
    if (!text) el.style.display = 'none'; else fit(el, 1728, 30, 13);
    return el;
  }

  // ------------------------------------------------------------------ ledger
  /* rows: [{ label, value, kind: "add"|"less"|"total"|"note", note, page, at }], unit, decimals.
     Values are printed as given (numbers formatted, strings such as "?" kept). "less" rows get a
     minus sign; the "total" row comes after a double rule. Margin notes sit in the left column. */
  Studio.register('ledger', {
    bg: 'paper',
    build(root, sc, ctx) {
      bgfx(root);
      const SX = 560, SW = 1824 - SX;                       // the sheet; x < 520 is the margin column
      ctx.margin = { x: 110, y: 330, w: 400 };
      ctx.stampPos = { right: 110, bottom: 120 };
      const hd = heading(root, sc.heading, { left: SX, width: SW - (sc.year ? 300 : 0), size: 76 });
      let y = hd.bottom + 20;
      if (sc.unit) { const u = h('div', { class: 'lg-unit mono', text: sc.unit }); Object.assign(u.style, { left: SX + 'px', top: y + 'px', width: SW + 'px' }); root.append(u); y += 50; }
      const rows = sc.rows || [];
      const dec = sc.decimals || 0;
      const rh = Math.min(124, (1080 - 170 - y) / Math.max(1, rows.length + 0.6));
      const R = rows.map((r, i) => {
        const isTotal = r.kind === 'total';
        const top = y + i * rh + (isTotal ? rh * 0.3 : 0);
        const row = h('div', { class: 'lg-row' + (isTotal ? ' total' : '') + (r.kind === 'note' ? ' noterow' : '') });
        Object.assign(row.style, { left: SX + 'px', top: top + 'px', width: SW + 'px', height: rh + 'px' });
        const lab = h('div', { class: 'lg-l body' }, h('span', { text: r.label || '' }));
        if (r.page) lab.append(h('span', { class: 'lg-pg mono', text: r.page }));
        const sign = r.kind === 'less' ? '− ' : '';
        const val = h('div', { class: 'lg-v num' + (isTotal ? ' display' : ''), text: r.value == null ? '' : sign + fmtVal(r.value, dec) });
        const lead = h('div', { class: 'lg-lead' });
        row.append(lab, lead, val);
        root.append(row);
        fit(lab, SW - 360, rh * 0.8, 20);
        const rule = h('div', { class: 'lg-rule' + (isTotal ? ' double' : '') });
        Object.assign(rule.style, { left: SX + 'px', width: SW + 'px', top: (isTotal ? top - 10 : top + rh - 3) + 'px' });
        root.append(rule);
        return { row, lab, val, rule, isTotal, at: beat(r, i, rows.length, 0.9, Math.max(1.2, ctx.dur - 2.2)) };
      });
      const src = source(root, sc.source);
      src.style.left = SX + 'px';
      return t => {
        reveal(hd.spans, t, 0.05, 0.05, 0.6);
        R.forEach(r => {
          writeOn(r.lab, seg(t, r.at, 0.6, E.inOutSine));
          r.val.style.opacity = String(seg(t, r.at + 0.45, 0.35));
          r.val.style.transform = `translateY(${(1 - seg(t, r.at + 0.45, 0.5, E.outExpo)) * 14}px)`;
          r.rule.style.transform = `scaleX(${seg(t, r.isTotal ? r.at - 0.4 : r.at + 0.3, 0.6, E.outExpo)})`;
        });
        src.style.opacity = String(seg(t, 0.9, 0.6));
      };
    },
  });

  // ------------------------------------------------------------------ citation
  /* doc, page, lines: ["...", "..."] re-typeset (never a screenshot), underline: index or [indexes]
     (the line the narration reads), kicker. The page stamp is drawn from doc + page unless
     "stamp" is given. Works on bg ink ("held to the light") or paper.                          */
  Studio.register('citation', {
    bg: 'ink',
    build(root, sc, ctx) {
      bgfx(root);
      const page = h('div', { class: 'ct-page' });
      const meta = h('div', { class: 'ct-meta mono', text: [sc.doc, sc.page].filter(Boolean).join(' · ') });
      page.append(meta);
      const U = new Set([].concat(sc.underline == null ? [] : sc.underline));
      const L = (sc.lines || []).map((ln, i) => {
        const el = h('div', { class: 'ct-line body' + (U.has(i) ? ' u' : '') });
        el.append(h('span', { class: 'ct-n mono', text: String(sc.firstLine ? sc.firstLine + i : i + 1) }), h('span', { class: 'ct-t', text: ln }));
        page.append(el);
        return el;
      });
      root.append(page);
      L.forEach(el => fit(el.lastChild, 1180, 70, 22));
      page.style.top = Math.max(140, (1080 - page.offsetHeight) / 2 - 10) + 'px';
      const marks = L.filter(el => el.classList.contains('u')).map(el => { const m = h('i', { class: 'ct-mark' }); el.lastChild.append(m); return m; });
      if (sc.kicker) { const k = h('div', { class: 'ct-kick mono', text: sc.kicker }); root.append(k); marks.kick = k; }
      if (sc.stamp === undefined && (sc.doc || sc.page)) {
        sc.stamp = { text: (sc.stampPrefix || (/^en\b/.test(document.documentElement.lang) ? 'Source: ' : 'स्रोत: ')) + [sc.doc, sc.page].filter(Boolean).join(', '), at: num(sc.stampAt, 1.4 + L.length * 0.25 + 0.6), right: 300, y: parseFloat(page.style.top) + page.offsetHeight + 40 };
      }
      const src = source(root, sc.source);
      return t => {
        const p = seg(t, 0.05, 0.8, E.outExpo);
        page.style.opacity = String(p); page.style.transform = `translateY(${(1 - p) * 50}px) rotate(${-0.8 + 0.4 * p}deg)`;
        L.forEach((el, i) => { el.style.opacity = String(seg(t, 0.4 + i * 0.12, 0.5)); });
        const ua = 1.4 + L.length * 0.12;
        marks.forEach((m, i) => { m.style.transform = `scaleX(${seg(t, ua + i * 0.5, 0.7, E.inOutCubic)})`; });
        L.forEach(el => { if (!el.classList.contains('u')) el.style.opacity = String(seg(t, 0.4, 0.5) * (1 - 0.45 * seg(t, ua, 0.6))); });
        if (marks.kick) rise(marks.kick, t, 0.3);
        src.style.opacity = String(seg(t, 0.9, 0.6));
      };
    },
  });

  // ------------------------------------------------------------------ terminal
  /* title (window label), lines: [ "text" | { text, kind: "cmd"|"out"|"comment"|"ok"|"fail", hi, at } ],
     highlight: [line indexes] (bars behind them), cps (typing speed for commands, default 28),
     heading (optional, above the window). Lines are shown verbatim, never edited.               */
  Studio.register('terminal', {
    bg: 'ink',
    build(root, sc, ctx) {
      bgfx(root);
      let top = 110;
      let hd = null;
      if (sc.heading) { hd = heading(root, sc.heading, { size: 66, width: sc.year ? 1340 : 1728, maxH: 100, top: 96 }); top = hd.bottom + 34; }
      const win = h('div', { class: 'term' });
      const bar = h('div', { class: 'term-bar mono' }, h('i'), h('i'), h('i'), h('span', { text: sc.title || '' }));
      const body = h('div', { class: 'term-body' });
      win.append(bar, body);
      Object.assign(win.style, { top: top + 'px', height: (1080 - top - (sc.source ? 100 : 70)) + 'px' });
      root.append(win);
      const raw = (sc.lines || []).map(l => (typeof l === 'string' ? { text: l } : l));
      const HI = new Set(sc.highlight || []);
      raw.forEach((l, i) => { if (l.hi) HI.add(i); });
      const kindOf = l => l.kind || (/^\s*\$ /.test(l.text) ? 'cmd' : /^\s*(\/\/|#)/.test(l.text) ? 'comment' : /\[(MATCH|OK|PASS)\]|\bidentical\b|: same\b/.test(l.text) ? 'ok' : /\b(MISMATCH|FAIL|REJECTED|ERROR)\b/.test(l.text) ? 'fail' : 'out');
      // size: the longest line must fit the window width; never below 18 px
      const inner = 1728 - 2 * 36;
      const longest = Math.max(...raw.map(l => l.text.length), 20);
      const fs = clamp(inner / (longest * 0.6), 18, 40);
      const lh = Math.round(fs * 1.5);
      const maxVisible = Math.floor((parseFloat(win.style.height) - 90) / lh);
      body.style.fontSize = fs + 'px';
      const cps = sc.cps || 28;
      // timing: commands type out, output lines stream
      let t = 0.6;
      const L = raw.map((l, i) => {
        const kind = kindOf(l);
        const el = h('div', { class: 'tl ' + kind + (HI.has(i) ? ' hi' : '') });
        const txt = h('span', { class: 'tt', text: l.text });
        el.append(h('b', { class: 'hb' }), txt);
        el.style.height = lh + 'px'; el.style.lineHeight = lh + 'px';
        body.append(el);
        const at = typeof l.at === 'number' ? l.at : t;
        const dur = kind === 'cmd' ? l.text.length / cps : 0.08;
        t = at + dur + (kind === 'cmd' ? 0.35 : Math.min(0.22, Math.max(0.05, (ctx.dur * 0.55) / raw.length)));
        return { el, txt, kind, at, dur, n: l.text.length, full: l.text, hi: HI.has(i), i };
      });
      // the window is only as tall as its output needs (it still scrolls when the output is longer)
      const need = 52 + 32 + Math.min(raw.length, maxVisible) * lh + 10;
      if (need < parseFloat(win.style.height)) win.style.height = need + 'px';
      const cursor = h('span', { class: 'cursor' });
      const end = t;
      const hiAt = Math.min(ctx.dur - 1.2, end + 0.3);
      let src = source(root, sc.source);
      return tt => {
        if (hd) reveal(hd.spans, tt, 0.05, 0.05, 0.6);
        rise(win, tt, 0.05, 0.5, 30);
        let last = -1;
        L.forEach(l => {
          const on = tt >= l.at;
          l.el.style.display = on ? '' : 'none';
          if (on) last = l.i;
          if (l.kind === 'cmd') {
            const k = clamp((tt - l.at) / Math.max(0.01, l.dur));
            l.txt.textContent = l.full.slice(0, Math.round(k * l.n));
          }
          const hp = l.hi ? seg(tt, hiAt + 0.15 * [...HI].indexOf(l.i), 0.5, E.outCubic) : 0;
          l.el.style.setProperty('--hp', String(hp));
        });
        // keep the newest line in view
        const shown = last + 1;
        body.style.transform = shown > maxVisible ? `translateY(${-(shown - maxVisible) * lh}px)` : '';
        // when highlighting, scroll so the first highlighted line is visible
        if (HI.size && tt > hiAt) {
          const first = Math.min(...HI);
          const off = Math.max(0, Math.min(first - 1, shown - maxVisible));
          body.style.transform = shown > maxVisible ? `translateY(${-off * lh}px)` : '';
        }
        const lastEl = L[last];
        if (lastEl && cursor.parentNode !== lastEl.el) lastEl.el.append(cursor);
        cursor.style.opacity = Math.floor(tt * 2.2) % 2 ? '0' : '1';
        src.style.opacity = String(seg(tt, 0.9, 0.6));
      };
    },
  });

  // ------------------------------------------------------------------ clause
  /* ref ("RFC 6238 §3"), title, quote (with *stars* on the phrases to highlight), source,
     result: { text, ok: true|false, at } (spec vs measured).                                   */
  Studio.register('clause', {
    bg: 'paper',
    build(root, sc, ctx) {
      bgfx(root);
      const ref = h('div', { class: 'cl-ref mono', text: sc.ref || '' });
      root.append(ref);
      const title = h('div', { class: 'cl-title display', text: sc.title || '' });
      root.append(title);
      fit(title, 1600, 120, 30);
      const q = h('blockquote', { class: 'cl-quote body' });
      const marks = [];
      Studio.rich(sc.quote || '').forEach(tok => {
        if (tok.br) { q.append(h('br')); return; }
        if (tok.glue && q.lastChild && q.lastChild.nodeType === 3) { if (q.lastChild.nodeValue === ' ') q.lastChild.remove(); else q.lastChild.nodeValue = q.lastChild.nodeValue.replace(/ $/, ''); }
        if (tok.em) { const s = h('span', { class: 'cl-em', text: tok.t }); const m = h('i', { class: 'cl-mk' }); s.prepend(m); marks.push(m); q.append(s, ' '); } else q.append(tok.t + ' ');
      });
      root.append(q);
      fit(q, 1610, 460, 26);
      const y0 = 300 + title.offsetHeight;
      q.style.top = y0 + 'px';
      title.style.top = '220px';
      const src = h('div', { class: 'cl-src mono', text: sc.source || '' });
      src.style.top = (y0 + q.offsetHeight + 34) + 'px';
      root.append(src);
      fit(src, 1600, 40, 14);
      let res = null;
      if (sc.result) {
        const r = typeof sc.result === 'string' ? { text: sc.result, ok: true } : sc.result;
        res = { el: h('div', { class: 'cl-res mono ' + (r.ok === false ? 'fail' : 'ok') }, h('b', { text: r.ok === false ? '✗' : '✓' }), h('span', { text: r.text })), at: num(r.at, ctx.dur * 0.6) };
        res.el.style.top = (parseFloat(src.style.top) + 70) + 'px';
        root.append(res.el);
        fit(res.el, 1600, 80, 18);
      }
      return t => {
        rise(ref, t, 0.05); rise(title, t, 0.2);
        writeOn(q, seg(t, 0.5, Math.min(2.2, ctx.dur * 0.35), E.inOutSine));
        const ma = 0.5 + Math.min(2.2, ctx.dur * 0.35) + 0.2;
        marks.forEach((m, i) => { m.style.transform = `scaleX(${seg(t, ma + i * 0.35, 0.5, E.inOutCubic)})`; });
        rise(src, t, ma);
        if (res) rise(res.el, t, res.at);
      };
    },
  });

  // ------------------------------------------------------------------ bitgrid
  /* rows, cols, cells: ["0110...", ...] or a flat string, or labels: ["48","65",...] (one per cell),
     regions: [{ label, cells: [[r0,c0,r1,c1], ...], tone: "hi"|"fail"|"muted", at }], heading.  */
  Studio.register('bitgrid', {
    bg: 'ink',
    build(root, sc, ctx) {
      bgfx(root);
      const hd = heading(root, sc.heading, { size: 70, width: sc.year ? 1340 : 1728, maxH: 110 });
      const rows = sc.rows || (Array.isArray(sc.cells) ? sc.cells.length : 1);
      const flat = Array.isArray(sc.cells) ? sc.cells.join('') : (sc.cells || '');
      const labels = sc.labels || null;
      const cols = sc.cols || (labels ? Math.ceil(labels.length / rows) : Math.ceil(flat.length / rows));
      const legendW = (sc.regions || []).length ? 520 : 0;
      const top = hd.bottom + 50, availH = 1080 - top - 120, availW = 1728 - legendW - 40;
      const cs = Math.floor(Math.min(availW / cols, availH / rows, 120));
      const gx = 96, gy = top;
      const grid = h('div', { class: 'bg-grid' });
      Object.assign(grid.style, { left: gx + 'px', top: gy + 'px', width: cols * cs + 'px', height: rows * cs + 'px' });
      root.append(grid);
      const C = [];
      for (let r = 0; r < rows; r++) for (let c = 0; c < cols; c++) {
        const i = r * cols + c;
        const on = labels ? true : flat[i] === '1';
        const el = h('div', { class: 'bg-cell' + (on ? ' on' : '') + (labels ? ' lab mono' : ''), text: labels ? (labels[i] == null ? '' : String(labels[i])) : '' });
        Object.assign(el.style, { left: c * cs + 'px', top: r * cs + 'px', width: (cs - 3) + 'px', height: (cs - 3) + 'px', fontSize: Math.max(12, cs * 0.36) + 'px', lineHeight: (cs - 3) + 'px' });
        grid.append(el);
        C.push({ el, r, c, i, at: 0.6 + Math.min(1.4, ctx.dur * 0.25) * (r * cols + c) / (rows * cols) });
      }
      const regs = (sc.regions || []).map((rg, k) => {
        const set = new Set();
        (rg.cells || []).forEach(([r0, c0, r1, c1]) => { for (let r = r0; r <= (r1 == null ? r0 : r1); r++) for (let c = c0; c <= (c1 == null ? c0 : c1); c++) set.add(r * cols + c); });
        const item = h('div', { class: 'bg-leg body tone-' + (rg.tone || 'hi') }, h('i'), h('span', { text: rg.label || '' }));
        Object.assign(item.style, { left: (gx + cols * cs + 60) + 'px', top: (gy + k * 84) + 'px', width: (legendW - 20) + 'px' });
        root.append(item);
        fit(item.lastChild, legendW - 80, 80, 18);
        return { set, item, tone: rg.tone || 'hi', at: num(rg.at, 2.2 + k * Math.max(0.8, (ctx.dur - 3) / Math.max(1, (sc.regions || []).length))) };
      });
      const src = source(root, sc.source);
      return t => {
        reveal(hd.spans, t, 0.05, 0.05, 0.6);
        C.forEach(c => { c.el.style.opacity = String(seg(t, c.at, 0.25)); });
        // the latest region that has started is lit; earlier ones keep a softer tint
        let cur = -1;
        regs.forEach((g, k) => { if (t >= g.at) cur = k; rise(g.item, t, g.at, 0.4, 10); g.item.classList.toggle('now', t >= g.at && k === cur); });
        C.forEach(c => {
          let cls = '';
          regs.forEach((g, k) => { if (t >= g.at && g.set.has(c.i)) cls = (k === cur ? 'lit ' : 'was ') + 'tone-' + g.tone; });
          if (c.el.dataset.k !== cls) { c.el.dataset.k = cls; c.el.classList.remove('lit', 'was', 'tone-hi', 'tone-fail', 'tone-muted'); cls.split(' ').filter(Boolean).forEach(x => c.el.classList.add(x)); }
        });
        src.style.opacity = String(seg(t, 0.9, 0.6));
      };
    },
  });

  // ------------------------------------------------------------------ measure
  /* A ruler on the measurement grid. axis: { min, max, unit, label, step }, spec: { from, to, label },
     readings: [{ label, value, ok, at }]. Each reading drops a pointer on the ruler; ok:false is
     drawn in the fail colour.                                                                     */
  Studio.register('measure', {
    bg: 'ink',
    build(root, sc, ctx) {
      bgfx(root);
      const hd = heading(root, sc.heading, { size: 70, width: sc.year ? 1340 : 1728, maxH: 110 });
      const ax = sc.axis || { min: 0, max: 100 };
      const x0 = 160, xw = 1600, ry = Math.max(hd.bottom + 300, 560);
      const X = v => x0 + (v - ax.min) / (ax.max - ax.min) * xw;
      const svg = sv('svg', { class: 'dplot', viewBox: '0 0 1920 1080' });
      root.append(svg);
      const ruler = sv('rect', { x: x0 - 20, y: ry, width: xw + 40, height: 90, rx: 6, fill: 'var(--surface)', stroke: 'var(--line)', 'stroke-width': 2 });
      svg.append(ruler);
      const step = ax.step || (ax.max - ax.min) / 10;
      const minor = step / 5;
      const tickG = sv('g', {});
      const labs = [];
      for (let v = ax.min, k = 0; v <= ax.max + 1e-9; v += minor, k++) {
        const major = k % 5 === 0;
        tickG.append(sv('line', { x1: X(v), x2: X(v), y1: ry, y2: ry + (major ? 40 : 20), stroke: 'var(--fg)', 'stroke-width': major ? 3 : 1.5 }));
        if (major) labs.push(h('div', { class: 'dlab tick mono', text: fmtNum(v, ax.decimals || 0) + (ax.unit || ''), style: { left: X(v) + 'px', top: (ry + 48) + 'px', transform: 'translateX(-50%)' } }));
      }
      svg.append(tickG);
      labs.forEach(l => root.append(l));
      let band = null, bandLab = null;
      if (sc.spec) {
        band = sv('rect', { x: X(sc.spec.from), y: ry - 60, width: X(sc.spec.to) - X(sc.spec.from), height: 56, fill: 'color-mix(in srgb, var(--hl) 22%, transparent)', stroke: 'var(--hl)', 'stroke-width': 3 });
        svg.append(band);
        bandLab = h('div', { class: 'dlab ms-band mono', text: sc.spec.label || '', style: { left: X(sc.spec.from) + 'px', top: (ry - 108) + 'px' } });
        root.append(bandLab);
      }
      const rds = (sc.readings || []).map((r, k) => {
        const x = X(r.value), tone = r.ok === false ? 'fail' : 'ok';
        const pin = sv('path', { d: `M${x} ${ry + 92} l-16 34 h32 Z`, fill: r.ok === false ? 'var(--fail)' : 'var(--hl)' });
        svg.append(pin);
        const lab = h('div', { class: 'dlab ms-read body ' + tone, text: r.label + (r.showValue === false ? '' : '  ' + fmtVal(r.value, ax.decimals || 0) + (ax.unit || '')) });
        Object.assign(lab.style, { left: x + 'px', top: (ry + 140 + (k % 3) * 58) + 'px', transform: 'translateX(-50%)' });
        root.append(lab);
        return { pin, lab, x, at: num(r.at, 1.6 + k * Math.max(0.6, (ctx.dur - 2.5) / Math.max(1, (sc.readings || []).length))) };
      });
      const src = source(root, sc.source);
      if (sc.axis && sc.axis.label) { const al = h('div', { class: 'dlab axl body', text: sc.axis.label, style: { left: x0 + 'px', top: (ry + 100 + 3 * 58 + 60) + 'px' } }); root.append(al); labs.push(al); }
      return t => {
        reveal(hd.spans, t, 0.05, 0.05, 0.6);
        ruler.style.opacity = String(seg(t, 0.2, 0.4));
        tickG.style.opacity = String(seg(t, 0.3, 0.5));
        labs.forEach(l => { l.style.opacity = String(seg(t, 0.5, 0.5)); });
        if (band) { const p = seg(t, 0.9, 0.6, E.outExpo); band.style.opacity = String(p); rise(bandLab, t, 1.0); }
        rds.forEach(r => { const p = seg(t, r.at, 0.5, E.outBack); r.pin.style.opacity = String(clamp(p * 2)); r.pin.setAttribute('transform', `translate(0 ${(1 - p) * 40})`); rise(r.lab, t, r.at + 0.15, 0.4, 10); });
        src.style.opacity = String(seg(t, 0.9, 0.6));
      };
    },
  });
})();
