const { chromium } = require('playwright');
(async () => {
  const [, , input, output, scale] = process.argv;
  const b = await chromium.launch();
  const p = await b.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: Number(scale || 1) });
  await p.goto('file://' + input, { waitUntil: 'networkidle' });
  await p.evaluate(() => document.fonts.ready);
  const fams = await p.evaluate(() => [...document.fonts].filter(f => f.status === 'loaded').map(f => f.family + ' ' + f.weight));
  console.log('fonts:', [...new Set(fams)].join(', '));
  await p.screenshot({ path: output });
  await b.close();
})();
