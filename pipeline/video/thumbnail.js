#!/usr/bin/env node
'use strict';
/* 1280x720 thumbnail from a storyboard's "thumbnail" block (or from a JSON file that is
   just that block).

   node thumbnail.js <storyboard.json | thumb.json> [-o thumb.jpg]

   Writes a 1280x720 JPEG (or PNG if the name ends in .png) and a 320x180 preview next to
   it, so legibility can be judged at the size the thumbnail is usually seen.             */
const fs = require('fs');
const path = require('path');
const C = require('./lib/common');

async function main() {
  const argv = process.argv.slice(2);
  let out = null; const rest = [];
  for (let i = 0; i < argv.length; i++) { if (argv[i] === '-o' || argv[i] === '--out') out = argv[++i]; else rest.push(argv[i]); }
  if (!rest[0]) { console.log('Usage: node thumbnail.js <storyboard.json | thumb.json> [-o thumb.jpg]'); process.exit(1); }
  const file = path.resolve(rest[0]);
  const json = JSON.parse(fs.readFileSync(file, 'utf8'));
  const spec = json.thumbnail || (json.lines ? json : null);
  if (!spec) throw new Error('No "thumbnail" block found in ' + file);
  const meta = json.meta || {};
  if (!spec.lang && meta.lang) spec.lang = meta.lang;
  if (!spec.theme && meta.theme) spec.theme = meta.theme;
  const name = (meta.slug || path.basename(file, '.json')) + '-thumb';
  out = path.resolve(out || path.join(path.dirname(file), 'out', name + '.jpg'));
  fs.mkdirSync(path.dirname(out), { recursive: true });

  const { server, base } = await C.serve(path.dirname(file));
  const p = await C.openPage(base, '/player/thumb.html', 1280, 720);
  try {
    const info = await p.page.evaluate(spec => Studio.thumb(spec), spec);
    const png = await p.page.screenshot({ type: 'png' });
    const isPng = /\.png$/i.test(out);
    if (isPng) fs.writeFileSync(out, png);
    else fs.writeFileSync(out, await p.page.screenshot({ type: 'jpeg', quality: 92 }));
    const small = out.replace(/\.(jpe?g|png)$/i, '-320.png');
    const tmp = out.replace(/\.(jpe?g|png)$/i, '.tmp.png');
    fs.writeFileSync(tmp, png);
    C.sh('ffmpeg', ['-y', '-loglevel', 'error', '-i', tmp, '-vf', 'scale=320:180:flags=lanczos', small]);
    fs.unlinkSync(tmp);
    const dims = C.sh('ffprobe', ['-v', 'error', '-show_entries', 'stream=width,height', '-of', 'csv=p=0', out]).trim();
    console.log(JSON.stringify({ file: out, size: dims.replace(',', 'x'), kB: +(fs.statSync(out).size / 1024).toFixed(0), titleFontPx: info.fontSize, preview: small }, null, 2));
    if (p.errors.length) console.log('page errors:\n' + p.errors.join('\n'));
  } finally {
    await p.browser.close(); server.close();
  }
}
main().catch(e => { console.error(e.stack || String(e)); process.exit(1); });
