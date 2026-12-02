const { chromium } = require('playwright');
(async () => {
  const browser = await chromium.launch();
  const page = await browser.newPage({ deviceScaleFactor: 2 });
  for (const name of process.argv.slice(2)) {
    await page.goto('file://' + require('path').resolve(name + '.svg'));
    const svg = await page.$('svg');
    await svg.screenshot({ path: name + '.png' });
  }
  await browser.close();
})();
