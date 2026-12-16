#!/usr/bin/env node
'use strict';
/* Storyboard JSON -> 1920x1080 30 fps MP4 + .srt, all on this machine.

   node render.js <storyboard.json> [-o out.mp4] [--stills auto|1.5,7,12] [--check]
                                    [--force] [--workers N] [--crf 18]

   How it works
   1. Timing: scene lengths come from "duration" or from each scene's narration clip.
   2. A headless Chromium page builds every scene; Studio.seek(frame) poses any frame.
   3. Each scene is captured (JPEG q92) straight into its own ffmpeg, giving one H.264 file
      per scene. Transitions are drawn by the page, so they live inside those files.
   4. Scene files are joined with the concat demuxer (-c copy), then the audio track is
      added (-c:v copy). Nothing is encoded twice.
   5. Scene files are cached by content hash: change one scene and only it (and the scene
      after it, which shows it during the transition) renders again.                     */
const fs = require('fs');
const os = require('os');
const path = require('path');
const crypto = require('crypto');
const { once } = require('events');
const C = require('./lib/common');

function parseArgs(argv) {
  const a = { _: [] };
  for (let i = 0; i < argv.length; i++) {
    const k = argv[i];
    if (k === '-o' || k === '--out') a.out = argv[++i];
    else if (k === '--stills') a.stills = argv[++i] || 'auto';
    else if (k === '--check') a.check = true;
    else if (k === '--force') a.force = true;
    else if (k === '--workers') a.workers = parseInt(argv[++i], 10);
    else if (k === '--crf') a.crf = parseInt(argv[++i], 10);
    else if (k === '-h' || k === '--help') a.help = true;
    else a._.push(k);
  }
  return a;
}

const X264 = crf => ['-c:v', 'libx264', '-preset', 'veryfast', '-crf', String(crf), '-pix_fmt', 'yuv420p',
  '-color_primaries', 'bt709', '-color_trc', 'bt709', '-colorspace', 'bt709', '-color_range', 'tv', '-video_track_timescale', '15360'];

async function renderScene(p, plan, tm, file, crf) {
  const tmp = file.replace(/\.mp4$/, '.part.mp4');   // still ends in .mp4 so ffmpeg picks the muxer
  const ff = C.spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(plan.fps), '-c:v', 'mjpeg', '-i', 'pipe:0',
    // screenshots are full-range JPEG; convert once, properly, to broadcast-range BT.709
    '-vf', 'scale=in_range=full:in_color_matrix=bt601:out_range=tv:out_color_matrix=bt709,format=yuv420p',
    '-r', String(plan.fps), ...X264(crf), tmp], { stdio: ['pipe', 'ignore', 'pipe'] });
  let err = '';
  ff.stderr.on('data', d => { err += d; });
  ff.stdin.on('error', () => {});
  const closed = new Promise((res, rej) => ff.on('close', code => (code === 0 ? res() : rej(new Error('ffmpeg failed: ' + err)))));
  for (let f = tm.startF; f < tm.startF + tm.frames; f++) {
    await p.seek(f);
    const jpg = await p.jpeg();
    if (!ff.stdin.write(jpg)) await once(ff.stdin, 'drain');
  }
  ff.stdin.end();
  await closed;
  fs.renameSync(tmp, file);                           // only a finished file gets the real name
}

function audioArgs(plan, videoFile, outFile) {
  const a = plan.sb.audio || {};
  const total = plan.duration.toFixed(3);
  const inputs = [], filters = [], labels = [];
  const add = (file, atSec, gain, loop) => {
    if (loop) inputs.push('-stream_loop', '-1');
    inputs.push('-i', file);
    const n = labels.length + 1;
    filters.push(`[${n}:a]aresample=48000,aformat=sample_fmts=fltp:channel_layouts=stereo,adelay=${Math.round(atSec * 1000)}:all=1,volume=${gain}[a${n}]`);
    labels.push(`[a${n}]`);
  };
  if (a.narration) add(path.resolve(plan.dir, a.narration), a.narrationDelay || 0, 1);
  plan.timing.forEach(tm => { if (tm.audioFile) add(tm.audioFile, tm.start + tm.delay, 1); });
  if (a.music) add(path.resolve(plan.dir, a.music), 0, a.musicVolume === undefined ? 0.12 : a.musicVolume, true);
  const head = ['-y', '-loglevel', 'error', '-i', videoFile];
  const tail = ['-map', '0:v', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-ar', '48000', '-t', total, '-movflags', '+faststart', outFile];
  if (!labels.length) {
    // no narration yet: a silent stereo track keeps the file shape identical to the real thing
    return { silent: true, args: [...head, '-f', 'lavfi', '-i', 'anullsrc=channel_layout=stereo:sample_rate=48000', ...tail.slice(0, 2), '-map', '1:a', ...tail.slice(2)] };
  }
  const mix = `${filters.join(';')};${labels.join('')}amix=inputs=${labels.length}:normalize=0:duration=longest,apad,atrim=0:${total}[aout]`;
  return { silent: false, args: [...head, ...inputs, '-filter_complex', mix, ...tail.slice(0, 2), '-map', '[aout]', ...tail.slice(2)] };
}

async function main() {
  const args = parseArgs(process.argv.slice(2));
  if (args.help || !args._[0]) {
    console.log('Usage: node render.js <storyboard.json> [-o out.mp4] [--stills auto|t1,t2,...] [--check] [--force] [--workers N] [--crf 18]');
    process.exit(args.help ? 0 : 1);
  }
  const t0 = Date.now();
  const plan = C.loadStoryboard(args._[0]);
  const name = plan.sb.meta.slug || path.basename(plan.sbPath, '.json');
  const out = path.resolve(args.out || path.join(plan.dir, 'out', name + '.mp4'));
  const outDir = path.dirname(out);
  fs.mkdirSync(outDir, { recursive: true });
  console.log(`${name}: ${plan.sb.scenes.length} scenes, ${plan.totalFrames} frames, ${plan.duration.toFixed(2)} s at ${plan.fps} fps`);

  const { server, base } = await C.serve(plan.dir);
  const pages = [];
  const cleanup = async () => { await Promise.all(pages.map(p => p.browser.close().catch(() => {}))); server.close(); };
  try {
    // ---------- stills: look before you render ----------
    if (args.stills) {
      const p = await C.openPlayer(base, plan.sb); pages.push(p);
      const dir = path.join(outDir, 'stills'); fs.mkdirSync(dir, { recursive: true });
      let frames;
      if (args.stills === 'auto') frames = plan.timing.flatMap(tm => [0.3, 0.62, 0.93].map(k => tm.startF + Math.floor(tm.frames * k)));
      else frames = args.stills.split(',').map(s => Math.min(plan.totalFrames - 1, Math.round(parseFloat(s) * plan.fps)));
      for (const f of frames) {
        await p.seek(f);
        const tm = plan.timing.find(tm => f >= tm.startF && f < tm.startF + tm.frames);
        const file = path.join(dir, `${name}-${(f / plan.fps).toFixed(2).padStart(6, '0')}s-${tm.id}.png`);
        fs.writeFileSync(file, await p.png());
        console.log('  still', file);
      }
      if (p.errors.length) console.log('page errors:\n' + p.errors.join('\n'));
      return;
    }

    // ---------- check: text cut off, off screen, or on top of other text ----------
    if (args.check) {
      const p = await C.openPlayer(base, plan.sb); pages.push(p);
      const found = new Map();
      for (const tm of plan.timing) {
        for (let k = 0; k < 12; k++) {
          const f = tm.startF + Math.floor(tm.frames * (0.22 + 0.76 * k / 11));
          await p.seek(f);
          const issues = await p.page.evaluate(() => Studio.lint());
          issues.forEach(is => { const key = [is.kind, is.scene, is.text, is.other || ''].join('|'); if (!found.has(key)) found.set(key, { ...is, at: +(f / plan.fps).toFixed(2) }); });
        }
      }
      // fonts actually used to draw the text (Chromium's own answer), and sample-palette colours
      const cdp = p.cdp;
      await cdp.send('DOM.enable'); await cdp.send('CSS.enable');
      const fontUse = {}, leaks = new Map(); let fontErr = 0;
            for (const tm of plan.timing) {
        await p.seek(tm.startF + Math.floor(tm.frames * 0.97));
        const { root } = await cdp.send('DOM.getDocument', { depth: -1 });
        await p.page.evaluate(() => document.body.offsetHeight);   // settle layout before asking for fonts
        const { nodeIds } = await cdp.send('DOM.querySelectorAll', { nodeId: root.nodeId, selector: `.scene[data-scene="${tm.id}"] *, #captions span, #chrome *` });
        for (const nodeId of nodeIds) {
          let r; try { r = await cdp.send('CSS.getPlatformFontsForNode', { nodeId }); } catch (e) { fontErr = (fontErr || 0) + 1; continue; }
          for (const f of r.fonts) {
            const k = tm.id + '|' + f.familyName;
            fontUse[k] = (fontUse[k] || 0) + f.glyphCount;
            if (!f.isCustomFont && !found.has('font|' + k)) {   // a font from this machine, not one we ship
              const { outerHTML } = await cdp.send('DOM.getOuterHTML', { nodeId });
              const text = outerHTML.replace(/<[^>]+>/g, '').slice(0, 60);
              found.set('font|' + k, { kind: 'system-font', scene: tm.id, text, other: f.familyName + ' (system font)', at: +(tm.start + tm.dur * 0.97).toFixed(2) });
            }
          }
        }
        if (plan.sb._channel) {
          const lk = await p.page.evaluate(bad => Studio.paletteLeaks(bad), C.CH.SAMPLE_PALETTE);
          lk.forEach(l => { const k = l.scene + l.prop + l.color + l.el; if (!leaks.has(k)) leaks.set(k, l); });
        }
      }
      leaks.forEach(l => found.set('leak|' + l.scene + l.el + l.prop, { kind: 'sample-colour', scene: l.scene, text: l.el, other: `${l.prop} ${l.color}`, at: '-' }));
      const byScene = {};
      Object.entries(fontUse).forEach(([k, n]) => { const [sc, fam] = k.split('|'); (byScene[sc] = byScene[sc] || []).push(`${fam} ${n}`); });
      console.log('fonts used (glyphs drawn):' + (fontErr ? `  [${fontErr} nodes could not be asked]` : ''));
      Object.entries(byScene).forEach(([sc, l]) => console.log(`  ${sc.padEnd(18)} ${l.join(', ')}`));
      const list = [...found.values()];
      if (!list.length) console.log('check: no text is clipped, off-frame or overlapping at the sampled frames; no system fonts; no sample-palette colours');
      list.forEach(is => console.log(`  ${is.kind.padEnd(12)} scene=${is.scene} t=${is.at}s  "${is.text}"${is.other ? `  <->  "${is.other}"` : ''}${is.by ? `  (clipped by .${is.by})` : ''}`));
      if (p.errors.length) console.log('page errors:\n' + p.errors.join('\n'));
      process.exitCode = list.length ? 2 : 0;
      return;
    }

    // ---------- render ----------
    const crf = args.crf || 18;
    const build = path.join(outDir, '.build', name); fs.mkdirSync(build, { recursive: true });
    const rh = C.rendererHash();
    const segs = plan.timing.map((tm, i) => {
      const key = JSON.stringify({ rh, crf, ch: plan.sb._channel || null, i, startF: tm.startF, total: plan.totalFrames, meta: plan.sb.meta, scene: plan.sb.scenes[i], prev: i ? plan.sb.scenes[i - 1] : null,
        caps: plan.sb.meta.burnCaptions ? plan.captions : null });
      const hash = crypto.createHash('sha1').update(key).digest('hex').slice(0, 10);
      return { tm, file: path.join(build, `scene-${String(i + 1).padStart(2, '0')}-${hash}.mp4`) };
    });
    const todo = segs.filter(s => args.force || !fs.existsSync(s.file));
    console.log(`  ${segs.length - todo.length} scene file(s) reused, ${todo.length} to render`);
    const workers = Math.max(1, Math.min(args.workers || Math.min(2, os.cpus().length), todo.length || 1));
    const queue = todo.slice().sort((a, b) => b.tm.frames - a.tm.frames);   // longest first balances the workers
    let framesDone = 0;
    const tRender = Date.now();
    await Promise.all(Array.from({ length: workers }, async () => {
      if (!queue.length) return;
      const p = await C.openPlayer(base, plan.sb); pages.push(p);
      for (let s = queue.shift(); s; s = queue.shift()) {
        const t1 = Date.now();
        await renderScene(p, plan, s.tm, s.file, crf);
        framesDone += s.tm.frames;
        console.log(`  scene ${String(s.tm.index + 1).padStart(2)} ${s.tm.id.padEnd(12)} ${String(s.tm.frames).padStart(4)} frames  ${((Date.now() - t1) / 1000).toFixed(1)} s`);
      }
      if (p.errors.length) throw new Error('Page errors during render:\n' + p.errors.join('\n'));
    }));
    const renderSec = (Date.now() - tRender) / 1000;

    // join (stream copy), then add sound (video stream copied again)
    const listFile = path.join(build, 'concat.txt');
    fs.writeFileSync(listFile, segs.map(s => `file '${s.file.replace(/'/g, "'\\''")}'`).join('\n') + '\n');
    const silentVideo = path.join(build, 'video.part.mp4');
    C.sh('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'concat', '-safe', '0', '-i', listFile, '-c', 'copy', silentVideo]);
    const tmpOut = out.replace(/\.mp4$/, '.part.mp4');
    const au = audioArgs(plan, silentVideo, tmpOut);
    C.sh('ffmpeg', au.args);
    fs.renameSync(tmpOut, out);
    fs.unlinkSync(silentVideo);
    // drop scene files that no longer belong to this storyboard
    const keep = new Set(segs.map(s => path.basename(s.file)));
    fs.readdirSync(build).filter(f => /^scene-.*\.mp4$/.test(f) && !keep.has(f)).forEach(f => fs.unlinkSync(path.join(build, f)));

    const srt = out.replace(/\.mp4$/, '.srt');
    fs.writeFileSync(srt, C.toSRT(plan.captions));

    // ---------- prove the file is what we think it is ----------
    const probe = JSON.parse(C.sh('ffprobe', ['-v', 'error', '-count_frames', '-show_entries', 'format=duration,size:stream=codec_type,codec_name,width,height,r_frame_rate,nb_read_frames,pix_fmt,sample_rate,channels', '-of', 'json', out]));
    const v = probe.streams.find(s => s.codec_type === 'video'), a = probe.streams.find(s => s.codec_type === 'audio');
    const totalSec = (Date.now() - t0) / 1000;
    const stats = {
      file: out, srt, captions: plan.captions.length,
      duration: +(+probe.format.duration).toFixed(3), width: v.width, height: v.height, fps: v.r_frame_rate, frames: +v.nb_read_frames, video: v.codec_name, pix_fmt: v.pix_fmt,
      audio: a ? `${a.codec_name} ${a.sample_rate} Hz ${a.channels}ch${au.silent ? ' (silent placeholder)' : ''}` : 'MISSING',
      sizeMB: +(probe.format.size / 1048576).toFixed(2),
      framesRendered: framesDone, workers, renderSeconds: +renderSec.toFixed(1), totalSeconds: +totalSec.toFixed(1),
      renderSecondsPerVideoMinute: framesDone ? +(renderSec / (framesDone / plan.fps) * 60).toFixed(0) : null,
    };
    fs.writeFileSync(out.replace(/\.mp4$/, '.render.json'), JSON.stringify(stats, null, 2));
    console.log(JSON.stringify(stats, null, 2));
    const ok = v.width === 1920 && v.height === 1080 && v.r_frame_rate === `${plan.fps}/1` && +v.nb_read_frames === plan.totalFrames && !!a;
    if (!ok) { console.error('VERIFY FAILED: output does not match 1920x1080, expected frame count, or has no audio'); process.exitCode = 3; }
  } finally {
    await cleanup();
  }
}

main().catch(e => { console.error(e.stack || String(e)); process.exit(1); });
