'use strict';
/* Shared plumbing: storyboard loading, timing, captions, the local page server, Chromium. */
const fs = require('fs');
const path = require('path');
const http = require('http');
const crypto = require('crypto');
const { spawn, spawnSync } = require('child_process');

const ROOT = path.resolve(__dirname, '..');
const PLAYER = path.join(ROOT, 'player');
const FONTS = path.join(ROOT, 'fonts');

function sh(cmd, args, opts = {}) {
  const r = spawnSync(cmd, args, { encoding: 'utf8', maxBuffer: 64 * 1024 * 1024, ...opts });
  if (r.status !== 0) throw new Error(`${cmd} ${args.join(' ')}\n${r.stderr || r.error}`);
  return r.stdout;
}

function probeDuration(file) {
  return parseFloat(sh('ffprobe', ['-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', file]).trim());
}

const CH = require('./channels');

function readTimings(file) {
  const j = JSON.parse(fs.readFileSync(file, 'utf8'));
  if (!Array.isArray(j.sentences)) throw new Error(`${file}: not a tts_sarvam timings file (no "sentences" list)`);
  j.sentences.forEach((s, i) => { if (!(s.end >= s.start)) throw new Error(`${file}: sentence ${i} has no valid start/end`); });
  j._file = file;
  return j;
}
/** tts_sarvam.py writes P.wav, P.mp3 and P.timings.json side by side. */
function findTimings(audioFile, explicit, dir) {
  if (explicit) { const f = path.resolve(dir, explicit); if (!fs.existsSync(f)) throw new Error(`timings file not found: ${f}`); return readTimings(f); }
  const guess = audioFile.replace(/\.[^.\/]+$/, '') + '.timings.json';
  return fs.existsSync(guess) ? readTimings(guess) : null;
}
function checkTimings(t, audioDur, label) {
  const last = t.sentences.length ? t.sentences[t.sentences.length - 1].end : 0;
  const said = t.audio && t.audio.duration;
  if (said && Math.abs(said - audioDur) > 0.3) console.warn(`  warning: ${label}: timings say the audio lasts ${said}s but the file lasts ${audioDur.toFixed(2)}s (wrong timings file?)`);
  if (last > audioDur + 0.3) console.warn(`  warning: ${label}: last sentence ends at ${last}s, after the audio ends (${audioDur.toFixed(2)}s)`);
}

/** Replace { at: "s3" } / "s3+0.4" / "s3e" (end of sentence 3) anywhere in a scene with scene-local seconds. */
function resolveAt(obj, toLocal) {
  if (Array.isArray(obj)) { obj.forEach(o => resolveAt(o, toLocal)); return; }
  if (!obj || typeof obj !== 'object') return;
  for (const k of Object.keys(obj)) {
    const v = obj[k];
    if ((k === 'at' || k === 'until') && typeof v === 'string' && /^s\d/.test(v.trim())) {   // other strings ("right") belong to the scene
      const m = /^s(\d+)(e?)([+-]\d+(?:\.\d+)?)?$/.exec(v.trim());
      if (!m) throw new Error(`"${k}": "${v}" should be seconds or "s<N>" (sentence N), e.g. "s2", "s2e", "s2+0.5"`);
      obj[k] = +(toLocal(+m[1], !!m[2]) + (m[3] ? parseFloat(m[3]) : 0)).toFixed(3);
    } else if (k !== 'narration' && k !== 'captions') resolveAt(v, toLocal);
  }
}

/** Read a storyboard and work out everything that depends on time:
    frames per scene, scene start times, captions. Returns a plain plan object. */
function loadStoryboard(file) {
  const sbPath = path.resolve(file);
  const dir = path.dirname(sbPath);
  const sb = JSON.parse(fs.readFileSync(sbPath, 'utf8'));
  if (!Array.isArray(sb.scenes) || !sb.scenes.length) throw new Error('Storyboard has no scenes');
  const meta = sb.meta = sb.meta || {};
  const fps = meta.fps = meta.fps || 30;
  const pad = meta.pad === undefined ? 0.5 : meta.pad;

  // ---- channel brand: theme, fonts, defaults ----
  // a storyboard inside channels/chN/ belongs to that channel unless it says otherwise
  if (meta.channel === undefined) {
    const rel = path.relative(CH.CHANNELS_DIR, sbPath);
    const m = /^(ch\d+)[\/\\]/.exec(rel);
    if (m && !rel.startsWith('..')) { meta.channel = m[1]; console.log(`  channel ${m[1]} (from the storyboard's folder)`); }
  }
  const channel = meta.channel ? CH.loadChannel(meta.channel) : null;
  if (channel) {
    sb._channel = { id: channel.id, css: channel.css, vars: channel.vars, texture: channel.texture, families: channel.families, direction: channel.direction };
    if (!meta.transition && channel.transition) meta.transition = channel.transition;
    if (meta.counter === undefined && channel.counter !== undefined) meta.counter = channel.counter;
    sb.scenes.forEach((sc, i) => {
      if (sc.bg && channel.avoidBg.includes(sc.bg)) {
        console.warn(`  warning: scene ${i} (${sc.id || sc.type}): bg "${sc.bg}" is ruled out by ${channel.id}'s brand; using "${channel.defaultBg || 'paper'}"`);
        sc.bg = channel.defaultBg || 'paper';
      }
      if (!sc.bg && channel.defaultBg) sc._defaultBg = channel.defaultBg;
    });
  }

  // ---- one narration file for the whole video, optionally with timings ----
  const A = sb.audio || {};
  let gTimings = null, gDelay = A.narrationDelay || 0;
  if (A.narration) {
    const f = path.resolve(dir, A.narration);
    if (!fs.existsSync(f)) {
      // scripts are storyboarded before the voice exists: render silent, say so loudly
      console.warn(`  warning: audio.narration not found (${f}); rendering without it`);
      sb.audio = { ...A }; delete sb.audio.narration;
    } else {
      gTimings = findTimings(f, A.timings, dir);
      if (gTimings) checkTimings(gTimings, probeDuration(f), 'audio.narration');
    }
  }
  const lead = meta.lead === undefined ? 0.25 : meta.lead;   // picture changes this long before the sentence starts

  let startF = 0;
  const timing = [];
  sb.scenes.forEach((sc, i) => {
    const label = `scene ${i} (${sc.id || sc.type})`;
    let audioDur = null, audioFile = null, timings = null;
    if (sc.audio) {
      audioFile = path.resolve(dir, sc.audio);
      if (!fs.existsSync(audioFile)) throw new Error(`${label}: audio file not found: ${audioFile}`);
      audioDur = probeDuration(audioFile);
      timings = findTimings(audioFile, sc.timings, dir);
      if (timings) checkTimings(timings, audioDur, label);
    }
    const delay = sc.audioDelay === undefined ? 0.2 : sc.audioDelay;
    let dur;
    if (audioDur != null) {
      // the clip sets the length; "duration" (or "minDuration") can only make the scene longer
      dur = delay + audioDur + pad;
      const min = sc.minDuration !== undefined ? sc.minDuration : sc.duration;
      if (typeof min === 'number' && min > dur) dur = min;
    } else if (Array.isArray(sc.sentences) && gTimings) {
      const [a, b] = sc.sentences, S = gTimings.sentences;
      if (!S[a] || !S[b]) throw new Error(`${label}: sentences [${a}, ${b}] not in ${gTimings._file} (${S.length} sentences)`);
      const from = i === 0 ? 0 : gDelay + S[a].start - lead;
      const to = S[b + 1] ? gDelay + S[b + 1].start - lead : gDelay + S[b].end + pad;
      dur = to - from;
      if (Math.abs(from - startF / fps) > 1.5 / fps) console.warn(`  warning: ${label} starts at ${(startF / fps).toFixed(2)}s but sentence ${a} needs it at ${from.toFixed(2)}s; give every scene its "sentences" range`);
    } else {
      dur = sc.duration;
      if (dur === undefined || dur === 'auto') throw new Error(`${label}: needs "duration" (seconds), an "audio" file, or "sentences" with audio.narration timings`);
    }
    const frames = Math.max(1, Math.round(dur * fps));
    sc._frames = frames;
    if (sc.type === 'image' && sc.src && !fs.existsSync(path.resolve(dir, sc.src))) { console.warn(`  warning: ${label}: image not found: ${sc.src} (drawing a placeholder)`); sc._missing = true; }
    if (sc.type === 'map' && sc.outline) sc._outline = JSON.parse(fs.readFileSync(path.resolve(dir, sc.outline), 'utf8'));
    const tm = { index: i, id: sc.id || `scene${i + 1}`, startF, frames, start: startF / fps, dur: frames / fps, audioFile, audioDur, delay, timings };
    // sentence-anchored beats: "at": "s2" means "when sentence 2 starts"
    if (timings) resolveAt(sc, (n, end) => { const s = timings.sentences[n]; if (!s) throw new Error(`${label}: sentence ${n} not in its timings`); return delay + (end ? s.end : s.start); });
    else if (gTimings) resolveAt(sc, (n, end) => { const s = gTimings.sentences[n]; if (!s) throw new Error(`${label}: sentence ${n} not in narration timings`); return gDelay + (end ? s.end : s.start) - tm.start; });
    else resolveAt(sc, () => { throw new Error(`${label}: "at": "sN" needs a timings file`); });
    timing.push(tm);
    startF += frames;
  });
  const totalFrames = startF;
  const captions = buildCaptions(sb, timing, gTimings ? { t: gTimings, delay: gDelay } : null);
  sb._captions = captions;
  return { sb, sbPath, dir, fps, timing, totalFrames, duration: totalFrames / fps, captions, channel };
}

// ---------- captions ----------
const wrap2 = (text, max = 42) => {
  // balance the text over at most two lines
  if (text.length <= max) return text;
  const words = text.split(' ');
  let best = null;
  for (let i = 1; i < words.length; i++) {
    const a = words.slice(0, i).join(' '), b = words.slice(i).join(' ');
    const score = Math.abs(a.length - b.length) + (Math.max(a.length, b.length) > max ? 1000 : 0);
    if (!best || score < best.score) best = { score, text: a + '\n' + b };
  }
  return best ? best.text : text;
};
function splitCaption(text, maxChars = 84) {
  const words = String(text).replace(/\s+/g, ' ').trim().split(' ');
  const chunks = [];
  let cur = '';
  for (const w of words) {
    const next = cur ? cur + ' ' + w : w;
    if (next.length > maxChars && cur) { chunks.push(cur); cur = w; continue; }
    cur = next;
    // prefer to end a caption where the sentence ends
    if (/[.?!।]["')\]]?$/.test(w) && cur.length >= maxChars * 0.35) { chunks.push(cur); cur = ''; }
  }
  if (cur) chunks.push(cur);
  return chunks;
}
/** Cues for one spoken sentence between t0 and t1: long sentences become several cues,
    each given a share of the sentence's time by length. */
function sentenceCues(text, t0, t1) {
  const chunks = splitCaption(text).flatMap(c => { const w = wrap2(c); return w.split('\n').some(l => l.length > 42) ? w.split('\n') : [c]; });
  const total = chunks.reduce((n, c) => n + c.length, 0) || 1;
  let t = t0;
  return chunks.map(c => { const d = (t1 - t0) * c.length / total; const cue = { start: +t.toFixed(3), end: +(t + d - 0.04).toFixed(3), text: wrap2(c) }; t += d; return cue; });
}
function buildCaptions(sb, timing, global) {
  if (Array.isArray(sb.captions)) return sb.captions.map(c => ({ start: +c.start, end: +c.end, text: String(c.text) }));
  if (global) return global.t.sentences.flatMap(s => sentenceCues(s.text, global.delay + s.start, global.delay + s.end));
  const out = [];
  sb.scenes.forEach((sc, i) => {
    const tm = timing[i];
    if (Array.isArray(sc.captions)) { sc.captions.forEach(c => out.push({ start: tm.start + c.start, end: tm.start + c.end, text: String(c.text) })); return; }
    // the voice tool's timing JSON: one or more cues per spoken sentence, at the sentence's own time
    if (tm.timings) { tm.timings.sentences.forEach(s => out.push(...sentenceCues(s.text, tm.start + tm.delay + s.start, tm.start + tm.delay + s.end))); return; }
    if (!sc.narration) return;
    // No timings: share the scene (or its audio clip) between chunks by length.
    const a = tm.audioDur != null ? tm.start + tm.delay : tm.start + 0.15;
    const b = tm.audioDur != null ? tm.start + tm.delay + tm.audioDur : tm.start + tm.dur - 0.15;
    out.push(...sentenceCues(sc.narration, a, b));
  });
  return out;
}
const stamp = s => {
  const ms = Math.max(0, Math.round(s * 1000));
  const p = (n, w = 2) => String(n).padStart(w, '0');
  return `${p(Math.floor(ms / 3600000))}:${p(Math.floor(ms / 60000) % 60)}:${p(Math.floor(ms / 1000) % 60)},${p(ms % 1000, 3)}`;
};
const toSRT = caps => caps.map((c, i) => `${i + 1}\n${stamp(c.start)} --> ${stamp(c.end)}\n${c.text}\n`).join('\n');

// ---------- local page server (nothing leaves the machine) ----------
const MIME = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.woff2': 'font/woff2', '.ttf': 'font/ttf', '.json': 'application/json', '.geojson': 'application/json', '.png': 'image/png', '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
function serve(sbDir) {
  const mounts = { '/player/': PLAYER, '/fonts/': FONTS, '/sb/': sbDir, '/channels/': CH.CHANNELS_DIR };
  const server = http.createServer((req, res) => {
    const url = decodeURIComponent(req.url.split('?')[0]);
    for (const prefix in mounts) {
      if (!url.startsWith(prefix)) continue;
      const file = path.normalize(path.join(mounts[prefix], url.slice(prefix.length)));
      if (!file.startsWith(mounts[prefix])) break;
      if (prefix === '/channels/' && !/^ch\d+\/brand\/fonts\/[^/]+\.woff2$/.test(url.slice(prefix.length))) break;   // only brand fonts
      if (fs.existsSync(file) && fs.statSync(file).isFile()) {
        res.writeHead(200, { 'Content-Type': MIME[path.extname(file).toLowerCase()] || 'application/octet-stream', 'Cache-Control': 'no-store' });
        fs.createReadStream(file).pipe(res);
        return;
      }
    }
    res.writeHead(404); res.end('not found');
  });
  return new Promise(resolve => server.listen(0, '127.0.0.1', () => resolve({ server, base: `http://127.0.0.1:${server.address().port}` })));
}

// ---------- Chromium ----------
async function openPage(base, pagePath, width, height) {
  const { chromium } = require('playwright');
  const browser = await chromium.launch({ args: ['--force-color-profile=srgb', '--font-render-hinting=none', '--disable-lcd-text', '--hide-scrollbars'] });
  const context = await browser.newContext({ viewport: { width, height }, deviceScaleFactor: 1 });
  const page = await context.newPage();
  const errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  page.on('console', m => { if (m.type() === 'error') errors.push(m.text()); });
  await page.goto(base + pagePath);
  const cdp = await context.newCDPSession(page);
  return { browser, page, cdp, errors };
}

/** A Chromium page with the storyboard built and ready to seek. */
async function openPlayer(base, sb) {
  const p = await openPage(base, '/player/index.html', 1920, 1080);
  try {
    p.info = await p.page.evaluate(sb => Studio.init(sb, { base: '/sb/' }), sb);
  } catch (e) {
    await p.browser.close();
    throw new Error('Storyboard failed to build in the page: ' + e.message + (p.errors.length ? '\n' + p.errors.join('\n') : ''));
  }
  p.seek = f => p.cdp.send('Runtime.evaluate', { expression: `Studio.seek(${f})` });
  p.jpeg = async () => Buffer.from((await p.cdp.send('Page.captureScreenshot', { format: 'jpeg', quality: 92, optimizeForSpeed: true })).data, 'base64');
  p.png = async () => Buffer.from((await p.cdp.send('Page.captureScreenshot', { format: 'png' })).data, 'base64');
  return p;
}

function rendererHash() {
  const hash = crypto.createHash('sha1');
  const walk = d => fs.readdirSync(d).sort().forEach(f => { const p = path.join(d, f); if (fs.statSync(p).isDirectory()) walk(p); else hash.update(f).update(fs.readFileSync(p)); });
  walk(PLAYER);
  return hash.digest('hex').slice(0, 12);
}

module.exports = { CH, ROOT, sh, spawn, probeDuration, loadStoryboard, toSRT, serve, openPage, openPlayer, rendererHash };
