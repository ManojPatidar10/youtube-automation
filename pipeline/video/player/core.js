/* Studio player core.
   The whole video is a pure function of the frame number: Studio.seek(frame) puts every
   element where it belongs at that instant. Nothing runs on the wall clock (no CSS
   transitions, no requestAnimationFrame), so frames can be captured in any order, at any
   speed, by any number of workers, and always come out identical. */
(function () {
  'use strict';
  const W = 1920, H = 1080;

  // ---------- maths ----------
  const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x));
  const lerp = (a, b, t) => a + (b - a) * t;
  const E = {
    linear: t => t,
    inQuad: t => t * t,
    outQuad: t => 1 - (1 - t) * (1 - t),
    inOutQuad: t => (t < 0.5 ? 2 * t * t : 1 - Math.pow(-2 * t + 2, 2) / 2),
    inCubic: t => t * t * t,
    outCubic: t => 1 - Math.pow(1 - t, 3),
    inOutCubic: t => (t < 0.5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2),
    outQuart: t => 1 - Math.pow(1 - t, 4),
    outExpo: t => (t >= 1 ? 1 : 1 - Math.pow(2, -10 * t)),
    inExpo: t => (t <= 0 ? 0 : Math.pow(2, 10 * t - 10)),
    inOutSine: t => -(Math.cos(Math.PI * t) - 1) / 2,
    outBack: t => 1 + 2.70158 * Math.pow(t - 1, 3) + 1.70158 * Math.pow(t - 1, 2),
    // damped spring that settles on 1: used for pops
    spring: t => (t <= 0 ? 0 : t >= 1 ? 1 : 1 - Math.exp(-6.5 * t) * Math.cos(11 * t)),
  };
  /** Progress 0..1 of a move that starts at t0 and lasts d seconds, eased. */
  const seg = (t, t0, d, ease = E.outCubic) => ease(clamp((t - t0) / d));
  /** Deterministic pseudo-random generator (so "random" art is the same on every render). */
  const rng = seed => () => {
    seed = (seed + 0x6D2B79F5) | 0;
    let x = Math.imul(seed ^ (seed >>> 15), 1 | seed);
    x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x;
    return ((x ^ (x >>> 14)) >>> 0) / 4294967296;
  };

  // ---------- DOM ----------
  function h(tag, props, ...kids) {
    const el = document.createElement(tag);
    if (props) for (const k in props) {
      const v = props[k];
      if (v == null) continue;
      if (k === 'class') el.className = v;
      else if (k === 'text') el.textContent = v;
      else if (k === 'style' && typeof v === 'object') Object.assign(el.style, v);
      else el.setAttribute(k, v);
    }
    for (const kid of kids.flat()) if (kid != null) el.append(kid);
    return el;
  }
  const SVGNS = 'http://www.w3.org/2000/svg';
  function sv(tag, attrs, ...kids) {
    const el = document.createElementNS(SVGNS, tag);
    if (attrs) for (const k in attrs) if (attrs[k] != null) el.setAttribute(k, attrs[k]);
    for (const kid of kids.flat()) if (kid != null) el.append(kid);
    return el;
  }

  /** Split "plain *emphasised* text\nsecond line" into word tokens. */
  function rich(text) {
    const out = [];
    let em = false;
    String(text).split('\n').forEach((line, li) => {
      if (li) out.push({ br: true });
      let wsBefore = true;   // "glue": a word that touches the previous one across a star, as in "*marks*)"
      line.split(/(\*)/).forEach(part => {
        if (part === '*') { em = !em; return; }
        if (!part) return;
        part.split(/\s+/).forEach((word, k) => {
          if (!word) return;
          out.push({ t: word, em, glue: k === 0 && !/^\s/.test(part) && !wsBefore && out.length > 0 && !out[out.length - 1].br });
        });
        wsBefore = /\s$/.test(part);
      });
    });
    return out;
  }
  /** Fill `el` with masked words; returns the inner spans, to be animated with reveal(). */
  function words(el, text) {
    const inner = [];
    rich(text).forEach((tok, i) => {
      if (tok.br) { el.append(h('br')); return; }
      if (tok.glue && el.lastChild && el.lastChild.nodeType === 3) el.lastChild.remove();
      const wi = h('span', { class: 'wi' + (tok.em ? ' em' : ''), text: tok.t });
      el.append(h('span', { class: 'w' }, wi), ' ');
      inner.push(wi);
    });
    return inner;
  }
  /** Slide masked words up into place, one after another. */
  function reveal(spans, t, t0, stagger = 0.07, d = 0.7) {
    spans.forEach((s, i) => {
      const p = seg(t, t0 + i * stagger, d, E.outExpo);
      s.style.transform = p >= 1 ? '' : `translateY(${(1 - p) * 115}%)`;
    });
  }
  /** Shrink font-size until the element fits. Call at build time. */
  function fit(el, maxW, maxH, min = 20) {
    let size = parseFloat(getComputedStyle(el).fontSize);
    let guard = 60;
    while (guard-- > 0 && size > min && (el.scrollWidth > maxW + 1 || el.offsetHeight > maxH + 1)) {
      size *= 0.95;
      el.style.fontSize = size.toFixed(1) + 'px';
    }
    return size;
  }
  /** A thick rule under the last run of emphasised words that share a line.
      Call after the text has its final size; animate with scaleX. Returns null if no *em*. */
  function underline(root, holder, spans, textEl) {
    const ems = spans.filter(s => s.classList.contains('em'));
    if (!ems.length) return null;
    const base = root.getBoundingClientRect();
    const lastTop = ems[ems.length - 1].getBoundingClientRect().top;
    const run = ems.filter(s => Math.abs(s.getBoundingClientRect().top - lastTop) < 8);
    const a = run[0].getBoundingClientRect(), b = run[run.length - 1].getBoundingClientRect();
    const fs = parseFloat(getComputedStyle(textEl).fontSize);
    // sit under the baseline, or under the descenders when the run has any (always for non-Latin)
    const runText = run.map(s => s.textContent).join('');
    const drop = /[gjpqy,;]/.test(runText) || /[^\u0000-\u024F]/.test(runText) ? 1.08 : 0.93;
    const el = h('div', { class: 'underline' });
    Object.assign(el.style, { left: (a.left - base.left) + 'px', width: (b.right - a.left) + 'px', top: (a.top - base.top + fs * drop) + 'px', height: Math.max(8, Math.round(fs * 0.08)) + 'px' });
    holder.append(el);
    return el;
  }
  const fmtNum = (n, decimals = 0, locale = 'en-IN') =>
    Number(n).toLocaleString(locale, { minimumFractionDigits: decimals, maximumFractionDigits: decimals });

  /** Background texture for a scene: the channel's motif (ruled ledger, dot grid, ruled
      answer sheet, millimetre grid) or the default drifting dots. Returns the per-frame update. */
  function bgfx(root, opts = {}) {
    const tex = opts.texture || Studio.texture || 'dots';
    const host = root.classList.contains('fit') ? root.parentElement : root;   // full-bleed, not the caption-shrunk box
    const fx = h('div', { class: 'bgfx tex-' + tex + (tex === 'dots' ? ' dots' : '') });
    host.prepend(fx);
    if (tex === 'dotgrid' || tex === 'mmgrid') host.prepend(h('div', { class: 'texticks tex-' + tex }));
    if (opts.margin === false) fx.classList.add('nomargin');
    if (tex !== 'dots') return () => {};
    return t => { fx.style.transform = `translate(${(-t * 9) % 48}px, ${(-t * 5) % 48}px)`; };
  }

  /** Text block that writes itself left to right (handwriting, typed labels). */
  function writeOn(el, p) {
    el.style.clipPath = p >= 1 ? '' : `inset(-20% ${(1 - p) * 100}% -40% -2%)`;
    el.style.visibility = p <= 0 ? 'hidden' : '';
  }
  /** Value as written in the data: numbers formatted, strings kept ("?", "−12.5"). */
  const fmtVal = (v, dec = 0, locale) => (typeof v === 'number' ? fmtNum(v, dec, locale) : String(v == null ? '' : v));
  /** Time for item i of n, spread between a and b, unless the item says "at". */
  const beat = (item, i, n, a, b) => (item && typeof item.at === 'number' ? item.at : a + (n <= 1 ? 0 : (b - a) * i / (n - 1)));

  /** Scene heading at the top left: masked words, shrunk to fit. Returns { el, spans, bottom }. */
  function heading(root, text, o = {}) {
    const el = h('h2', { class: 'display sh2' });
    const spans = words(el, text || '');
    Object.assign(el.style, { left: (o.left || 96) + 'px', top: (o.top || 108) + 'px', width: (o.width || 1728) + 'px', fontSize: (o.size || 84) + 'px' });
    root.append(el);
    fit(el, o.width || 1728, o.maxH || 140, 30);
    if (!text) el.style.display = 'none';
    return { el, spans, bottom: (o.top || 108) + (text ? el.offsetHeight : 0) };
  }
  /** Fade-and-rise for any element. */
  function rise(el, t, t0, d = 0.6, dist = 24) {
    const p = seg(t, t0, d, E.outExpo);
    el.style.opacity = String(p);
    el.style.transform = p >= 1 ? '' : `translateY(${(1 - p) * dist}px)`;
    return p;
  }

  // ---------- overlays any scene can carry: page stamp, margin note ----------
  function overlays(root, sc, ctx) {
    const ups = [];
    if (sc.year) {
      // data-year tag, top right: the year travels with the number (ch2 tone rule 2)
      const tag = h('div', { class: 'yeartag' }, h('span', { class: 'yt-k', text: sc.yearLabel || (/^en\b/.test(document.documentElement.lang) ? 'Data' : 'डेटा') }), h('span', { class: 'yt-v', text: String(sc.year) }));
      root.append(tag);
      ups.push(t => { const p = seg(t, 0.3, 0.5, E.outCubic); tag.style.opacity = String(p); });
    }
    const list = (v) => (v == null ? [] : Array.isArray(v) ? v : [v]);
    list(sc.stamp).forEach((st, k) => {
      if (typeof st === 'string') st = { text: st };
      const box = h('div', { class: 'stamp' });
      box.append(h('div', { class: 'st-main', text: st.text || '' }));
      if (st.sub) box.append(h('div', { class: 'st-sub', text: st.sub }));
      const pos = ctx.stampPos || { right: 120, top: 150 };
      if (st.x != null) box.style.left = st.x + 'px'; else if (st.right != null) box.style.right = st.right + 'px'; else if (pos.left != null) box.style.left = pos.left + 'px'; else box.style.right = pos.right + 'px';
      if (st.y != null) box.style.top = st.y + 'px'; else if (st.bottom != null) box.style.bottom = st.bottom + 'px'; else if (pos.bottom != null) box.style.bottom = pos.bottom + 'px'; else box.style.top = pos.top + 'px';
      if (st.size) box.style.fontSize = st.size + 'px';
      const rot = st.rotate == null ? -4 + k * 2.5 : st.rotate;
      root.append(box);
      const at = typeof st.at === 'number' ? st.at : Math.min(1.2, ctx.dur * 0.3);
      ups.push(t => {
        const p = seg(t, at, 0.32, E.outCubic);
        const s = 1.45 - 0.45 * p;
        box.style.opacity = String(p <= 0 ? 0 : 0.93 * clamp(p * 2.5));
        box.style.transform = `rotate(${rot}deg) scale(${s})`;
      });
    });
    list(sc.marginNote).forEach((mn, k) => {
      if (typeof mn === 'string') mn = { text: mn };
      const box = h('div', { class: 'mnote' });
      const txt = h('div', { class: 'mn-text', text: mn.text || '' });
      box.append(txt);
      const m = ctx.margin || { x: 96, y: 620, w: 400 };
      box.style.left = (mn.x != null ? mn.x : m.x) + 'px';
      box.style.top = (mn.y != null ? mn.y : m.y + k * 200) + 'px';
      box.style.width = (mn.w || m.w) + 'px';
      root.append(box);
      fit(txt, (mn.w || m.w), mn.maxH || 260, 22);
      const at = typeof mn.at === 'number' ? mn.at : Math.min(ctx.dur * 0.55, 2.2) + k * 0.6;
      ups.push(t => {
        const p = seg(t, at, 0.9, E.inOutSine);
        writeOn(txt, p);
        box.style.setProperty('--barp', String(seg(t, at - 0.15, 0.4, E.outCubic)));
      });
    });
    return t => ups.forEach(u => u(t));
  }

  // ---------- engine ----------
  const Studio = {
    W, H, E, clamp, lerp, seg, rng, h, sv, rich, words, reveal, fit, underline, fmtNum, bgfx, writeOn, fmtVal, beat, heading, rise,
    types: {},
    register(name, def) { this.types[name] = def; },
    list: [],

    async init(sb, opts = {}) {
      this.sb = sb;
      const meta = sb.meta || {};
      const fps = this.fps = meta.fps || 30;
      const rootEl = document.documentElement;
      rootEl.lang = meta.lang || 'en';
      rootEl.classList.toggle('nolatin', !/^en\b/.test(rootEl.lang));
      // channel brand (meta.channel): @font-face rules for its fonts, its colours, its texture
      const ch = this.channel = sb._channel || null;
      this.texture = (meta.texture || (ch && ch.texture) || 'dots');
      if (ch) {
        let st = document.getElementById('channel-fonts');
        if (!st) { st = document.createElement('style'); st.id = 'channel-fonts'; document.head.append(st); }
        st.textContent = ch.css;
        for (const k in ch.vars) rootEl.style.setProperty('--' + k, ch.vars[k]);
        rootEl.classList.add('ch-' + ch.id);
      }
      rootEl.classList.add('tex-' + this.texture);
      for (const k in (meta.theme || {})) rootEl.style.setProperty('--' + k, meta.theme[k]);

      // Load every face with the storyboard's own text as the sample, so the right
      // unicode-range subsets (for example Devanagari) are in before anything is measured.
      const sample = JSON.stringify(sb) + ' 0123456789₹×→✓−±½²θ';
      const loads = [document.fonts.load('800 40px Anek', sample), document.fonts.load('500 40px Anek', sample),
        document.fonts.load('600 20px JBMono', sample), document.fonts.load('500 20px StudioSym', sample)];
      if (ch) for (const fam in ch.families) for (const w of ch.families[fam]) {
        const ws = w === 'var' ? [400, 600, 800] : [w.split(' ')[0]];
        ws.forEach(wt => loads.push(document.fonts.load(`${wt} 40px "${fam}"`, sample)));
      }
      await Promise.all(loads);
      // and every face outright: a unicode-range face that load() skipped (seen with Greek) would
      // otherwise arrive late and the first frames would use a system font
      await Promise.all([...document.fonts].map(f => f.load().catch(() => null)));
      await document.fonts.ready;
      if (ch) {
        const missing = Object.keys(ch.families).filter(f => ![...document.fonts].some(ff => ff.family.replace(/"/g, '') === f && ff.status === 'loaded'));
        if (missing.length) throw new Error('Channel fonts did not load: ' + missing.join(', '));
      }

      const stage = this.stage = document.getElementById('stage');
      stage.innerHTML = '';
      this.list = [];
      let startF = 0;
      const defaultTr = meta.transition || { type: 'wipe', duration: 0.5 };
      sb.scenes.forEach((scene, i) => {
        const def = this.types[scene.type];
        if (!def) throw new Error(`Unknown scene type "${scene.type}" in scene ${i} (${scene.id || ''})`);
        const frames = scene._frames;
        const bg = scene.bg || scene._defaultBg || def.bg || 'ink';
        const el = h('div', { class: `scene bg-${bg} s-${scene.type}`, 'data-scene': scene.id || String(i) });
        // Scene content lives in .fit; when captions are burnt in, .fit shrinks to leave them a band.
        const inner = h('div', { class: 'fit' });
        el.append(inner);
        el.style.display = 'block';
        stage.append(el);
        let tr = scene.transition === undefined ? defaultTr : scene.transition;
        if (typeof tr === 'string') tr = { type: tr, duration: 0.5 };
        if (i === 0 || !tr) tr = { type: 'cut', duration: 0 };
        const dur = frames / fps;
        const ctx = { index: i, count: sb.scenes.length, fps, dur, sb, base: opts.base || '' };
        const own = def.build(inner, scene, ctx) || (() => {});
        const extra = (scene.stamp || scene.marginNote || scene.year) ? overlays(inner, scene, ctx) : null;
        const update = extra ? (t, s) => { own(t, s); extra(t); } : own;
        this.list.push({ scene, el, bg, update, startF, frames, start: startF / fps, dur, tr, trans: Math.min(tr.duration || 0, dur * 0.5) });
        startF += frames;
      });
      this.totalF = startF;
      this.list.forEach(s => { s.el.style.display = 'none'; });

      // persistent chrome: series tag, scene counter, progress bar, caption band, wipe band
      const chrome = this.chrome = h('div', { id: 'chrome' });
      this.tag = h('div', { class: 'tag mono' }, h('i'), h('span', { text: meta.series || '' }));
      this.count = h('div', { class: 'count mono' });
      this.barFill = h('i');
      chrome.append(this.tag, this.count, h('div', { class: 'bar' }, this.barFill));
      if (!meta.series) this.tag.style.display = 'none';
      if (!meta.counter) this.count.style.display = 'none';   // "03 / 06" reads as slides; off unless asked for
      if (meta.chrome === false) chrome.style.display = 'none';
      this.capEl = h('span');
      this.wipe = h('div', { id: 'wipe' });
      stage.append(this.wipe, chrome, h('div', { id: 'captions' }, this.capEl));
      this.captions = meta.burnCaptions ? (sb._captions || []) : [];
      stage.classList.toggle('captions-on', !!meta.burnCaptions);   // after build: scenes measure themselves unscaled
      this.seek(0);
      return { totalFrames: this.totalF, fps, scenes: this.list.map(s => ({ id: s.scene.id, start: s.startF, frames: s.frames })) };
    },

    seek(frame) {
      const T = frame / this.fps;
      const list = this.list;
      let current = 0, chromeBg = list[0].bg;
      this.wipe.style.display = 'none';
      for (let i = 0; i < list.length; i++) {
        const s = list[i], next = list[i + 1];
        const local = T - s.start;
        const outgoing = !!next && next.trans > 0 && T >= next.start && T < next.start + next.trans;
        const own = frame >= s.startF && frame < s.startF + s.frames;
        if (!own && !outgoing) { if (s.shown) { s.el.style.display = 'none'; s.shown = false; } continue; }
        if (!s.shown) { s.el.style.display = 'block'; s.shown = true; }
        const st = s.el.style;
        st.transform = ''; st.opacity = ''; st.clipPath = ''; st.zIndex = own ? '2' : '1';
        s.update(local, s);
        if (own) {
          current = i; chromeBg = s.bg;
          if (i > 0 && local < s.trans) {
            const raw = local / s.trans;
            this.transition(s.tr.type, raw, s, list[i - 1]);
            if (raw < 0.5) chromeBg = list[i - 1].bg;
          }
        }
      }
      this.chrome.className = 'on-' + chromeBg;
      this.barFill.style.transform = `scaleX(${clamp(frame / Math.max(1, this.totalF - 1))})`;
      const two = n => String(n).padStart(2, '0');
      this.count.innerHTML = `${two(current + 1)} <b>/ ${two(list.length)}</b>`;
      if (this.captions.length) {
        const c = this.captions.find(c => T >= c.start && T < c.end);
        this.capEl.style.display = c ? 'inline-block' : 'none';
        if (c && this.capEl.textContent !== c.text) this.capEl.textContent = c.text;
      }
    },

    /** raw: 0..1 linear progress of the transition. Styles the incoming and outgoing scenes. */
    transition(type, raw, inc, out) {
      const a = inc.el.style, b = out.el.style;
      if (type === 'fade') {
        a.opacity = String(E.inOutSine(raw));
      } else if (type === 'push' || type === 'pushup') {
        const p = E.inOutCubic(raw);
        if (type === 'push') { a.transform = `translateX(${(1 - p) * W}px)`; b.transform = `translateX(${-p * W * 0.3}px)`; }
        else { a.transform = `translateY(${(1 - p) * H}px)`; b.transform = `translateY(${-p * H * 0.3}px)`; }
        b.opacity = String(1 - 0.6 * p);
      } else if (type === 'zoom') {
        const p = E.inOutCubic(raw);
        b.transform = `scale(${1 + 0.18 * p})`; b.opacity = String(1 - p);
        a.transform = `scale(${0.9 + 0.1 * p})`; a.opacity = String(E.outCubic(raw));
      } else if (type === 'wipe') {
        // slanted edge sweeping left to right, led by a band of colour
        const p = E.inOutCubic(raw);
        const skew = 260, band = 200;
        const edge = lerp(-skew - band, W + skew, p);
        a.clipPath = `polygon(0 0, ${edge + skew / 2}px 0, ${edge - skew / 2}px 100%, 0 100%)`;
        const wp = this.wipe.style;
        wp.display = 'block';
        wp.width = band + 'px';
        wp.background = inc.bg === 'accent' ? 'var(--paper)' : 'var(--wipe)';
        wp.transform = `translateX(${edge - 1}px) skewX(${-Math.atan(skew / H) * 180 / Math.PI}deg)`;
        wp.zIndex = '45';
      }
    },

    /** Colours on screen that belong to the original sample palette (only meaningful when a
        channel is set). Returns [{ scene, el, prop, color }]. */
    paletteLeaks(bad) {
      const B = new Set(bad.map(c => c.toUpperCase()));
      const hex = (r, g, b) => '#' + [r, g, b].map(x => (+x).toString(16).padStart(2, '0')).join('').toUpperCase();
      const out = [], seen = new Set();
      const props = ['color', 'background-color', 'border-top-color', 'border-left-color', 'border-bottom-color', 'border-right-color', 'fill', 'stroke', 'outline-color', 'box-shadow', 'background-image', 'text-decoration-color'];
      const els = [this.stage, ...this.stage.querySelectorAll('*')];
      for (const el of els) {
        if (!el.getClientRects().length) continue;
        const sc = el.closest('.scene');
        if (sc && sc.style.display === 'none') continue;
        const cs = getComputedStyle(el);
        for (const pr of props) {
          const v = cs.getPropertyValue(pr);
          if (!v) continue;
          const re = /rgba?\(\s*(\d+)[,\s]+(\d+)[,\s]+(\d+)(?:[,\s\/]+([\d.]+))?\s*\)/g;
          let m;
          while ((m = re.exec(v))) {
            if (m[4] !== undefined && +m[4] === 0) continue;
            const c = hex(m[1], m[2], m[3]);
            if (!B.has(c)) continue;
            const key = (sc ? sc.dataset.scene : 'chrome') + pr + c + el.className;
            if (seen.has(key)) continue;
            seen.add(key);
            out.push({ scene: sc ? sc.dataset.scene : (el.id || 'chrome'), el: (el.tagName + '.' + (el.getAttribute('class') || '')).slice(0, 60), prop: pr, color: c });
          }
        }
      }
      return out;
    },

    /** Layout lint for the frame currently on screen: text that leaves the frame, is cut
        by a clipping box, or sits on top of other text. Returns a list of findings. */
    lint(margin = 40) {
      const issues = [];
      const blocks = [];
      const acc = new Map();           // block element -> union of the glyph boxes actually visible
      const walker = document.createTreeWalker(this.stage, NodeFilter.SHOW_TEXT);
      const effOpacity = el => { let o = 1; for (let e = el; e && e !== this.stage; e = e.parentElement) o *= parseFloat(getComputedStyle(e).opacity); return o; };
      while (walker.nextNode()) {
        const node = walker.currentNode;
        if (!node.nodeValue.trim()) continue;
        const parent = node.parentElement;
        const mask = parent.closest('.w');
        const el = mask ? mask.parentElement : parent;
        if (el.closest('#captions') || el.closest('[data-lint="skip"]')) continue;
        if (!parent.getClientRects().length || getComputedStyle(parent).visibility === 'hidden') continue;
        const range = document.createRange();
        range.selectNodeContents(node);
        const m = mask ? mask.getBoundingClientRect() : null;
        for (const q of range.getClientRects()) {
          let l = q.left, t = q.top, r = q.right, b = q.bottom;
          // a word still outside its reveal mask is not on screen yet
          if (m) { l = Math.max(l, m.left); t = Math.max(t, m.top); r = Math.min(r, m.right); b = Math.min(b, m.bottom); if (b - t < (q.bottom - q.top) * 0.6) continue; }
          if (r - l < 1 || b - t < 1) continue;
          const u = acc.get(el) || { l: 1e9, t: 1e9, r: -1e9, b: -1e9 };
          u.l = Math.min(u.l, l); u.t = Math.min(u.t, t); u.r = Math.max(u.r, r); u.b = Math.max(u.b, b);
          acc.set(el, u);
        }
      }
      for (const [el, u] of acc) {
        if (effOpacity(el) < 0.5) continue;
        // glyphs sit well inside their line box; trim so tight display leading is not a false alarm
        const fs = parseFloat(getComputedStyle(el).fontSize);
        const trim = Math.min((u.b - u.t) * 0.18, fs * 0.16);
        const rect = { l: u.l, t: u.t + trim, r: u.r, b: u.b - trim };
        // clipping ancestors
        let hidden = false, clipped = null;
        for (let e = el.parentElement; e && e !== this.stage; e = e.parentElement) {
          if (e.classList.contains('scene')) break;
          const cs = getComputedStyle(e);
          if (cs.overflow === 'visible' || e.classList.contains('w')) continue;
          const c = e.getBoundingClientRect();
          if (rect.r <= c.left || rect.l >= c.right || rect.b <= c.top || rect.t >= c.bottom) { hidden = true; break; }
          if (rect.l < c.left - 2 || rect.r > c.right + 2 || rect.t < c.top - 2 || rect.b > c.bottom + 2) clipped = e.className;
        }
        if (hidden) continue;
        const text = el.textContent.trim().replace(/\s+/g, ' ').slice(0, 60);
        const sceneEl = el.closest('.scene');
        const scene = sceneEl ? sceneEl.dataset.scene : 'chrome';
        if (sceneEl && (sceneEl.style.clipPath || sceneEl.style.transform)) continue; // mid-transition: judged at settled frames only
        if (clipped) issues.push({ kind: 'clipped', scene, text, by: clipped });
        if (rect.l < margin || rect.r > W - margin || rect.t < margin * 0.6 || rect.b > H - margin * 0.6)
          issues.push({ kind: 'out-of-frame', scene, text, rect: [rect.l, rect.t, rect.r, rect.b].map(Math.round) });
        blocks.push({ el, rect, text, scene });
      }
      for (let i = 0; i < blocks.length; i++) for (let j = i + 1; j < blocks.length; j++) {
        const A = blocks[i], B = blocks[j];
        if (A.scene !== B.scene || A.el.contains(B.el) || B.el.contains(A.el)) continue;
        const iw = Math.min(A.rect.r, B.rect.r) - Math.max(A.rect.l, B.rect.l);
        const ih = Math.min(A.rect.b, B.rect.b) - Math.max(A.rect.t, B.rect.t);
        if (iw <= 0 || ih <= 0) continue;
        const area = q => (q.r - q.l) * (q.b - q.t);
        if (iw * ih > 0.1 * Math.min(area(A.rect), area(B.rect)))
          issues.push({ kind: 'overlap', scene: A.scene, text: A.text, other: B.text });
      }
      return issues;
    },
  };
  window.Studio = Studio;
})();
