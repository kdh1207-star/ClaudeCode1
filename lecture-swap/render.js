// node render.js deck.html states.json outDir  -> one PNG per narration frame
const { chromium } = require('playwright');
const fs = require('fs');
const path = require('path');

(async () => {
  const [html, statesFile, outDir] = process.argv.slice(2);
  const states = JSON.parse(fs.readFileSync(statesFile, 'utf8'));
  const browser = await chromium.launch();
  const page = await browser.newPage({ viewport: { width: 1920, height: 1080 }, deviceScaleFactor: 1 });
  await page.goto('file://' + path.resolve(html));
  await page.evaluate(() => document.fonts.ready);
  for (const s of states) {
    await page.evaluate(([a, b, c, d]) => window.setState(a, b, c, d), [s.slide, s.step, s.cap, s.prog]);
    await page.screenshot({ path: path.join(outDir, s.file) });
  }
  await browser.close();
  console.log(`rendered ${states.length} frames`);
})();
