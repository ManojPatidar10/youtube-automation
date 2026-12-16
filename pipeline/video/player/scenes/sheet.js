/* ch3 "answer sheet" scenes: answersheet, refcard, sectiontable, stripstack, quote, slips.
   Field names follow 03-channels/ch3/ep001/storyboard.json. All "at" values are seconds from
   the scene start (or "s<N>" sentence anchors, resolved before the page sees them).
   Rule from the fact pack: mark entries are never drawn beside a working line; they appear
   only in the separate ms_strip, in printed order.                                         */
(function () {
  'use strict';
  const { h, E, seg, clamp, words, reveal, fit, bgfx, heading, rise, writeOn } = Studio;
  const num = (v, d) => (typeof v === 'number' ? v : d);
  const note = (o) => (o == null ? null : typeof o === 'string' ? { text: o } : o);

  /** Row of circled examiner marks: ["1½", "1", "½"]. */
  function markRow(entries, sum) {
    const row = h('div', { class: 'mkrow' });
    const marks = (entries || []).map(e => { const m = h('span', { class: 'mk hand', text: e }); row.append(m); return m; });
    let s = null;
    if (sum) { s = h('span', { class: 'mksum hand', text: sum }); row.append(s); }
    return { row, marks, sum: s };
  }
  function popMarks(mr, t, t0, gap = 0.35) {
    mr.marks.forEach((m, i) => { const p = seg(t, t0 + i * gap, 0.45, E.spring); m.style.transform = `scale(${p})`; m.style.opacity = String(clamp(p * 3)); });
    if (mr.sum) rise(mr.sum, t, t0 + mr.marks.length * gap, 0.5, 10);
  }
  function source(root, text) {
    const el = h('div', { class: 'src mono', text: text || '' });
    root.append(el);
    if (!text) el.style.display = 'none';
    return el;
  }

  // ------------------------------------------------------------------ answersheet
  Studio.register('answersheet', {
    bg: 'paper',
    build(root, sc, ctx) {
      bgfx(root, { margin: false });
      root.classList.add('sheet');
      const MX = 236;                                     // the red double margin
      root.append(h('div', { class: 'margin2', style: { left: MX + 'px' } }));
      const hd = heading(root, sc.heading, { left: MX + 48, width: 1920 - MX - 48 - 300, size: 76, maxH: 110, top: 100 });
      const ref = h('div', { class: 'aref mono', text: sc.ref || '' });
      root.append(ref);
      if (!sc.ref) ref.style.display = 'none';
      let y = Math.max(hd.bottom + 26, 200);
      // printed question
      const q = [];
      if (sc.given || sc.to_prove) {
        const qb = h('div', { class: 'aq body' });
        if (sc.given) qb.append(h('div', { text: sc.given }));
        if (sc.to_prove) qb.append(h('div', { text: sc.to_prove }));
        qb.style.left = (MX + 48) + 'px'; qb.style.top = y + 'px'; qb.style.width = (1920 - MX - 140) + 'px';
        root.append(qb); fit(qb, 1920 - MX - 140, 150, 26);
        q.push(qb);
        y += qb.offsetHeight + 24;
      }
      // working lines, on 64 px ruling that this scene draws itself
      const pitch = 66;
      const lines = sc.lines || [];
      const hasStrip = !!sc.ms_strip, hasFinal = !!sc.final_box;
      const reserve = hasStrip ? 250 : (sc.end_card ? 150 : 90);
      const avail = 1080 - reserve - y;
      const pitchUse = lines.length ? Math.min(pitch * 1.35, Math.max(52, avail / Math.max(lines.length, 3))) : pitch;
      const rules = h('div', { class: 'rules' });
      Object.assign(rules.style, { top: y + 'px', height: (1080 - y) + 'px', backgroundSize: `100% ${pitchUse}px` });
      root.prepend(rules);
      const L = lines.map((ln, i) => {
        const el = h('div', { class: 'wl hand', text: typeof ln === 'string' ? ln : ln.text });
        const top = y + i * pitchUse + pitchUse - 62;
        Object.assign(el.style, { left: (MX + 48) + 'px', top: top + 'px', maxWidth: (1920 - MX - 140) + 'px' });
        root.append(el);
        fit(el, 1920 - MX - 140, 80, 26);
        return { el, at: num(ln.at, 0.4 + i * 1.2), top };
      });
      // write-on speed: each line takes up to 1.3 s, never past the next line's start
      L.forEach((l, i) => { const next = L[i + 1] ? L[i + 1].at : ctx.dur; l.d = clamp(next - l.at - 0.1, 0.35, 1.3); });
      const workEnd = y + Math.max(lines.length, 0) * pitchUse;
      // empty mark boxes in the margin column (hook): no marks, only placeholders
      const boxes = [];
      for (let i = 0; i < (sc.margin_boxes || 0); i++) {
        const b = h('div', { class: 'mbox hand', text: sc.margin_boxes_label || '' });
        b.style.left = (MX - 150) + 'px'; b.style.top = (y + 20 + i * 120) + 'px';
        root.append(b); boxes.push(b);
      }
      // final answer box
      let fb = null;
      if (hasFinal) {
        const f = note(sc.final_box);
        fb = { el: h('div', { class: 'finalbox hand' + (f.tone === 'ok' ? ' ok' : ''), text: f.text }), at: num(f.at, L.length ? L[L.length - 1].at + 1 : 1) };
        fb.el.style.left = (MX + 48) + 'px'; fb.el.style.top = (workEnd + 10) + 'px';
        root.append(fb.el);
      }
      // separate marking-scheme strip, under the working
      let strip = null;
      if (hasStrip) {
        const m = sc.ms_strip;
        const box = h('div', { class: 'msstrip' });
        const lab = h('div', { class: 'ms-label body', text: m.label || '' });
        const mr = markRow(m.entries, m.sum);
        const nt = h('div', { class: 'ms-note body', text: m.note || '' });
        if (!m.note) nt.style.display = 'none';
        box.append(lab, mr.row, nt);
        box.style.left = (MX + 48) + 'px'; box.style.width = (1920 - MX - 48 - 96) + 'px';
        root.append(box);
        const top = Math.min(1080 - 70 - box.offsetHeight, Math.max(workEnd + (hasFinal ? 110 : 26), 1080 - 70 - box.offsetHeight - 40));
        box.style.top = top + 'px';
        fit(nt, 1920 - MX - 200, 60, 20);
        strip = { box, lab, mr, nt, at: num(m.at, 1), noteAt: num(sc.note_at, num(m.at, 1) + 0.4 * (m.entries || []).length + 0.8) };
      }
      // Kalam notes in red: kalam_note (right of the working), end_note, callout, end_card
      const notes = [];
      const addNote = (o, cls, pos) => {
        o = note(o); if (!o || !o.text) return;
        const el = h('div', { class: cls, text: o.text });
        Object.assign(el.style, pos);
        root.append(el);
        notes.push({ el, at: num(o.at, ctx.dur * 0.6), cls });
      };
      const sideTop = hasStrip ? Math.max(y, (strip ? parseFloat(strip.box.style.top) : 900) - 90) : Math.min(workEnd + 18, 1080 - 170);
      addNote(sc.kalam_note, 'knote hand', { right: '96px', top: (lines.length ? sideTop : y + 40) + 'px', maxWidth: '880px' });
      addNote(sc.end_note, 'knote hand', { right: '96px', top: Math.min(workEnd + 18 + (sc.kalam_note ? 76 : 0), 1080 - 150) + 'px', maxWidth: '1100px' });
      addNote(sc.callout, 'callout hand', { right: '120px', top: Math.max(y, (strip ? parseFloat(strip.box.style.top) : 800) - 96) + 'px' });
      addNote(sc.end_card, 'endcard body', { left: (MX + 48) + 'px', bottom: '110px' });
      notes.forEach(n => { if (n.cls.startsWith('knote') || n.cls.startsWith('callout')) fit(n.el, 900, 120, 22); });
      const src = source(root, sc.source);
      src.style.left = (MX + 48) + 'px';

      return t => {
        reveal(hd.spans, t, 0.05, 0.05, 0.6);
        rise(ref, t, 0.2);
        q.forEach(qb => rise(qb, t, 0.35));
        rules.style.opacity = String(seg(t, 0, 0.5));
        L.forEach(l => {
          writeOn(l.el, seg(t, l.at, l.d, E.inOutSine));
          l.el.style.opacity = sc.lines_dimmed && strip && t >= strip.at ? String(1 - 0.55 * seg(t, strip.at, 0.6)) : '';
        });
        boxes.forEach((b, i) => { const p = seg(t, 1.0 + i * 0.25, 0.5, E.spring); b.style.transform = `scale(${p})`; b.style.opacity = String(clamp(p * 3)); });
        if (fb) { const p = seg(t, fb.at, 0.6, E.outBack); fb.el.style.opacity = String(clamp(p * 2)); fb.el.style.transform = `scale(${0.85 + 0.15 * p})`; }
        if (strip) {
          rise(strip.box, t, strip.at, 0.6, 30);
          popMarks(strip.mr, t, strip.at + 0.3);
          rise(strip.nt, t, strip.noteAt, 0.6, 10);
        }
        notes.forEach(n => { if (n.cls.startsWith('endcard')) rise(n.el, t, n.at); else writeOn(n.el, seg(t, n.at, 0.9, E.inOutSine)); });
        src.style.opacity = String(seg(t, 0.8, 0.6));
      };
    },
  });

  // ------------------------------------------------------------------ refcard
  Studio.register('refcard', {
    bg: 'paper',
    build(root, sc, ctx) {
      bgfx(root);
      const card = h('div', { class: 'refcard' });
      const paper = h('div', { class: 'rc-paper display', text: sc.paper || '' });
      const subj = h('div', { class: 'rc-subj body', text: sc.subject || '' });
      const qn = h('div', { class: 'rc-q mono', text: sc.q || '' });
      const txt = h('div', { class: 'rc-text body', text: sc.text || '' });
      const link = h('div', { class: 'rc-link mono', text: sc.link || '' });
      card.append(qn, paper, subj, txt, link);
      root.append(card);
      fit(paper, 1380, 90, 30); fit(txt, 1380, 330, 30); fit(link, 1380, 40, 14);
      card.style.top = Math.max(130, (1080 - card.offsetHeight) / 2 - 30) + 'px';
      const kn = note(sc.kalam_note);
      let k = null;
      if (kn && kn.text) { k = { el: h('div', { class: 'knote hand', text: kn.text }), at: num(kn.at, ctx.dur * 0.7) }; root.append(k.el); k.el.style.left = '300px'; k.el.style.top = (parseFloat(card.style.top) + card.offsetHeight + 34) + 'px'; }
      const src = source(root, sc.source);
      return t => {
        const p = seg(t, 0.05, 0.7, E.outExpo);
        card.style.opacity = String(p); card.style.transform = `translateY(${(1 - p) * 40}px) rotate(${-0.6 * p}deg)`;
        rise(qn, t, 0.35); rise(paper, t, 0.45); rise(subj, t, 0.55);
        writeOn(txt, seg(t, 0.8, Math.min(2.2, ctx.dur * 0.3), E.inOutSine));
        rise(link, t, 1.4);
        if (k) writeOn(k.el, seg(t, k.at, 0.9, E.inOutSine));
        src.style.opacity = String(seg(t, 1.2, 0.6));
      };
    },
  });

  // ------------------------------------------------------------------ sectiontable
  Studio.register('sectiontable', {
    bg: 'paper',
    build(root, sc, ctx) {
      bgfx(root);
      const hd = heading(root, sc.heading, { size: 84 });
      const cols = sc.columns || ['Section', 'Questions', 'Marks (हर एक)', 'Trig marks'];
      const keys = sc.keys || ['section', 'questions', 'marks_each', 'trig_marks'];
      const widths = [300, 340, 400, 520];
      const left = 200, top0 = hd.bottom + 50;
      const rows = sc.rows || [];
      const rh = Math.min(96, (1080 - top0 - 300) / (rows.length + 1));
      const tbl = h('div', { class: 'stable' });
      Object.assign(tbl.style, { left: left + 'px', top: top0 + 'px' });
      const head = h('div', { class: 'st-row st-head mono' });
      cols.forEach((c, i) => head.append(h('div', { class: 'st-c', text: c, style: { width: widths[i] + 'px' } })));
      head.style.height = rh + 'px';
      tbl.append(head);
      const R = rows.map((r, i) => {
        const row = h('div', { class: 'st-row' + (r.highlight ? ' hi' : '') });
        row.style.height = rh + 'px';
        keys.forEach((k, j) => row.append(h('div', { class: 'st-c ' + (j === 0 ? 'display' : 'body'), text: r[k] == null ? '' : String(r[k]), style: { width: widths[j] + 'px' } })));
        tbl.append(row);
        const at = Array.isArray(sc.row_reveal) && typeof sc.row_reveal[i] === 'number' ? sc.row_reveal[i] : 0.8 + i * 0.5;
        return { row, at };
      });
      root.append(tbl);
      let total = null;
      if (sc.total) { total = h('div', { class: 'st-total display', text: sc.total }); tbl.append(total); }
      const tAt = R.length ? R[R.length - 1].at + 0.8 : 1;
      const feet = (sc.footer || []).map((f, i) => {
        f = note(f);
        const el = h('div', { class: 'st-foot body', text: f.text });
        el.style.top = (top0 + tbl.offsetHeight + 30 + i * 62) + 'px';
        root.append(el);
        fit(el, 1600, 60, 22);
        return { el, at: num(f.at, tAt + 0.6 + i * 0.6) };
      });
      const src = source(root, sc.source);
      return t => {
        reveal(hd.spans, t, 0.05, 0.05, 0.6);
        rise(head, t, 0.3);
        R.forEach(r => { const p = rise(r.row, t, r.at, 0.55, 18); if (r.row.classList.contains('hi')) r.row.style.setProperty('--hp', String(seg(t, r.at + 0.3, 0.5, E.outCubic))); });
        if (total) rise(total, t, tAt);
        feet.forEach(f => rise(f.el, t, f.at));
        src.style.opacity = String(seg(t, 0.9, 0.6));
      };
    },
  });

  // ------------------------------------------------------------------ stripstack
  Studio.register('stripstack', {
    bg: 'paper',
    build(root, sc, ctx) {
      bgfx(root);
      const hd = heading(root, sc.heading, { size: 80 });
      const top0 = hd.bottom + 44;
      let card = null;
      if (sc.intro_card) {
        const c = sc.intro_card;
        card = h('div', { class: 'refcard small' });
        card.append(h('div', { class: 'rc-q mono', text: c.q || '' }), h('div', { class: 'rc-paper display', text: c.paper || '' }));
        (c.options || []).forEach(o => card.append(h('div', { class: 'rc-opt body', text: o })));
        if (c.link) card.append(h('div', { class: 'rc-link mono', text: c.link }));
        Object.assign(card.style, { left: '96px', top: top0 + 'px', width: '820px' });
        root.append(card);
        card.querySelectorAll('.rc-opt,.rc-paper').forEach(e => fit(e, 760, 200, 20));
        card.querySelectorAll('.rc-link').forEach(e => fit(e, 760, 50, 12));
      }
      const sx = card ? 980 : 200, sw = 1824 - sx;
      const S = (sc.strips || []).map((st, i) => {
        const box = h('div', { class: 'msstrip' });
        const lab = h('div', { class: 'ms-label body', text: st.label || '' });
        const mr = markRow(st.entries, st.sum);
        box.append(lab, mr.row);
        if (st.source) box.append(h('div', { class: 'ms-src mono', text: st.source }));
        Object.assign(box.style, { left: sx + 'px', width: sw + 'px', top: (top0 + i * 200) + 'px' });
        root.append(box);
        return { box, mr, at: num(st.at, 1 + i * 1.2), i };
      });
      // two strips at the same moment come in one after the other
      S.forEach((s, i) => { if (i && Math.abs(s.at - S[i - 1].at) < 0.01) s.at = S[i - 1].at + 0.8; });
      let nt = null;
      if (sc.note) {
        const o = note(sc.note);
        nt = { el: h('div', { class: 'st-note body', text: o.text }), at: num(o.at, S.length ? S[S.length - 1].at + 2 : ctx.dur * 0.7) };
        root.append(nt.el);
        fit(nt.el, 1728, 110, 20);
      }
      return t => {
        reveal(hd.spans, t, 0.05, 0.05, 0.6);
        if (card) { const p = seg(t, 0.2, 0.7, E.outExpo); card.style.opacity = String(p); card.style.transform = `translateX(${(1 - p) * -40}px)`; }
        S.forEach(s => { rise(s.box, t, s.at, 0.6, 30); popMarks(s.mr, t, s.at + 0.3); });
        if (nt) rise(nt.el, t, nt.at);
      };
    },
  });

  // ------------------------------------------------------------------ quote
  Studio.register('quote', {
    bg: 'paper',
    build(root, sc, ctx) {
      bgfx(root);
      const kick = h('div', { class: 'q-kick mono', text: (sc.heading || '').replace(/\*/g, '') });
      root.append(kick);
      const qt = h('blockquote', { class: 'q-text display' });
      const spans = words(qt, '“' + (sc.quote || '') + '”');
      root.append(qt);
      fit(qt, 1560, 420, 40);
      qt.style.top = Math.max(200, 470 - qt.offsetHeight / 2) + 'px';
      const qs = h('div', { class: 'q-src mono', text: sc.quote_source || '' });
      qs.style.top = (parseFloat(qt.style.top) + qt.offsetHeight + 34) + 'px';
      root.append(qs);
      fit(qs, 1560, 40, 14);
      const below = parseFloat(qs.style.top) + 70;
      const extra = [];
      const mn = note(sc.margin_note);
      if (mn && mn.text) {
        const el = h('div', { class: 'knote hand', text: mn.text + (mn.source ? '  (' + mn.source + ')' : '') });
        Object.assign(el.style, { left: '180px', top: below + 'px' });
        root.append(el); fit(el, 1500, 120, 22);
        extra.push({ el, at: num(mn.at, ctx.dur * 0.4), write: true });
      }
      const fx = note(sc.fix);
      if (fx && fx.text) {
        const el = h('div', { class: 'q-fix body', text: fx.text });
        Object.assign(el.style, { left: '180px', top: (below + (mn ? 100 : 0)) + 'px' });
        root.append(el); fit(el, 1500, 120, 22);
        extra.push({ el, at: num(fx.at, ctx.dur * 0.6) });
      }
      const src = source(root, sc.source);
      return t => {
        rise(kick, t, 0.05);
        reveal(spans, t, 0.25, 0.05, 0.7);
        rise(qs, t, 0.6 + spans.length * 0.05);
        extra.forEach(x => (x.write ? writeOn(x.el, seg(t, x.at, 0.9, E.inOutSine)) : rise(x.el, t, x.at)));
        src.style.opacity = String(seg(t, 1, 0.6));
      };
    },
  });

  // ------------------------------------------------------------------ slips
  function slip(side, kind) {
    const el = h('div', { class: 'slip ' + kind });
    const lab = h('div', { class: 'slip-label body' }, h('span', { text: side.label || '' }));
    const body = h('div', { class: 'slip-body' });
    (side.lines || []).forEach(l => body.append(h('div', { class: 'slip-line hand', text: l })));
    el.append(lab, body);
    const mark = h('div', { class: 'slip-mark' }, Studio.icon(kind === 'left' ? 'cross' : 'check', { stroke: 5 }));
    el.append(mark);
    return { el, lab, body, mark };
  }
  Studio.register('slips', {
    bg: 'paper',
    build(root, sc, ctx) {
      bgfx(root);
      const hd = heading(root, sc.heading, { size: 80 });
      const top0 = hd.bottom + 40;
      const groups = sc.pairs ? sc.pairs : [{ left: sc.left, right: sc.right, at: 0.4 }];
      const G = groups.map((g, i) => {
        const wrap = h('div', { class: 'slipset' });
        wrap.style.top = top0 + 'px';
        const L = slip(g.left || {}, 'left'), R = slip(g.right || {}, 'right');
        L.el.style.left = '96px'; R.el.style.left = '1000px';
        wrap.append(L.el, R.el);
        let ref = null;
        if (g.ref) { ref = h('div', { class: 'slip-ref mono', text: g.ref }); wrap.append(ref); }
        root.append(wrap);
        [L, R].forEach(S => S.el.querySelectorAll('.slip-line').forEach(x => fit(x, 740, 92, 22)));
        const hgt = Math.max(L.el.offsetHeight, R.el.offsetHeight);
        L.el.style.height = R.el.style.height = hgt + 'px';
        if (ref) ref.style.top = (hgt + 18) + 'px';
        const at = num(g.at, 0.4);
        const tick = sc.reveal && typeof sc.reveal.right_tick === 'number' && !sc.pairs ? sc.reveal.right_tick : at + 2.2;
        return { wrap, L, R, ref, at, tick, until: groups[i + 1] ? num(groups[i + 1].at, ctx.dur) : 1e9, hgt };
      });
      const maxH = Math.max(...G.map(g => g.hgt + (g.ref ? 60 : 0)));
      let between = null;
      if (sc.between) {
        between = { el: h('div', { class: 'slip-between body', text: sc.between }), at: sc.reveal && typeof sc.reveal.between === 'number' ? sc.reveal.between : 1.5 };
        between.el.style.top = (top0 + maxH + 30) + 'px';
        root.append(between.el); fit(between.el, 1728, 110, 22);
      }
      let nt = null;
      const no = note(sc.note);
      if (no && no.text) {
        nt = { el: h('div', { class: 'knote hand', text: no.text }), at: num(no.at, ctx.dur * 0.7) };
        nt.el.style.left = '96px'; nt.el.style.top = (top0 + maxH + (between ? 120 : 30)) + 'px';
        root.append(nt.el); fit(nt.el, 1728, 80, 22);
      }
      const ill = h('div', { class: 'slip-ill mono', text: sc.illustration_note ? 'Illustration · ' + sc.illustration_note : '' });
      root.append(ill);
      const src = source(root, sc.source);
      return t => {
        reveal(hd.spans, t, 0.05, 0.05, 0.6);
        G.forEach(g => {
          const inP = seg(t, g.at, 0.6, E.outExpo), outP = seg(t, g.until - 0.5, 0.5, E.inCubic);
          g.wrap.style.opacity = String(inP * (1 - outP));
          g.wrap.style.transform = `translateY(${(1 - inP) * 40 - outP * 30}px)`;
          g.wrap.style.visibility = inP <= 0 || outP >= 1 ? 'hidden' : '';
          rise(g.R.el, t, g.at + 0.35, 0.6, 20);
          g.L.lab.style.setProperty('--strike', String(seg(t, g.at + 0.9, 0.5, E.inOutCubic)));
          const xp = seg(t, g.at + 1.1, 0.45, E.spring); g.L.mark.style.transform = `scale(${xp})`; g.L.mark.style.opacity = String(clamp(xp * 3));
          const tp = seg(t, g.tick, 0.45, E.spring); g.R.mark.style.transform = `scale(${tp})`; g.R.mark.style.opacity = String(clamp(tp * 3));
          if (g.ref) rise(g.ref, t, g.at + 0.8);
        });
        if (between) rise(between.el, t, between.at);
        if (nt) writeOn(nt.el, seg(t, nt.at, 0.9, E.inOutSine));
        ill.style.opacity = String(seg(t, 0.8, 0.6));
        src.style.opacity = String(seg(t, 1, 0.6));
      };
    },
  });
})();
