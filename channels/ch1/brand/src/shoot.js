// Usage: node shoot.js page.html width height out.(png|jpg)
// Renders a local HTML file with the video renderer's Playwright Chromium.
const path = require('path');
const { chromium } = require(require.resolve('playwright', { paths: [require('path').resolve(__dirname, '../../../../pipeline/video')] }));
(async () => {
  const [html, w, h, out] = process.argv.slice(2);
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: +w, height: +h }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(html));
  await page.evaluate(() => document.fonts.ready);
  await page.waitForTimeout(300);
  // report any text overflowing its box
  const over = await page.evaluate(() => [...document.querySelectorAll('[data-check]')]
    .filter(e => e.scrollWidth > e.clientWidth + 1 || e.scrollHeight > e.clientHeight + 1).map(e => e.dataset.check));
  if (over.length) console.log('OVERFLOW:', over.join(', '));
  const fonts = await page.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight));
  console.log('fonts loaded:', [...new Set(fonts)].join('; '));
  const jpg = /\.jpe?g$/i.test(out);
  await page.screenshot({ path: out, type: jpg ? 'jpeg' : 'png', quality: jpg ? 92 : undefined });
  await browser.close();
})();
