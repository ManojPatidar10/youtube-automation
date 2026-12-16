// Render a local HTML page to PNG or JPG at an exact pixel size with the renderer's Playwright Chromium.
// Usage: node shot.js page.html out.(png|jpg) width height
const path = require('path');
const { chromium } = require(require.resolve('playwright', { paths: [require('path').resolve(__dirname, '../../../../pipeline/video')] }));
(async () => {
  const [page_, out, w, h] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(page_));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  const missing = await page.evaluate(() => [...document.fonts].filter(f => f.status !== 'loaded').map(f => f.family + ' ' + f.weight + ' ' + f.status));
  if (missing.length) console.log('fonts not loaded (may be unused):', missing.join('; '));
  const type = out.endsWith('.jpg') ? 'jpeg' : 'png';
  await page.screenshot({ path: out, type, quality: type === 'jpeg' ? 92 : undefined, clip: { x: 0, y: 0, width: +w, height: +h } });
  await browser.close();
  console.log('wrote', out);
})();
