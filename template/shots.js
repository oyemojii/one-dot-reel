// Renders single moments for quick checks: node shots.js 0.5 3.1 6.8  ->  shots/t_000.500.jpg ...
// Then `sh sheet.sh` tiles them into shots/_sheet.png. Times are real video seconds (same as the final video).
// Handy set, one per chapter: 0.6 2.1 3.6 5.1 6.9 8.4 9.9 11.6 12.3 14.5 16.3 17.3 18.4 19.4 20.6 21.9 23.3 25.6 26.6 29.0
const path = require('path'), fs = require('fs'), { openPage } = require('./render.js');
(async () => {
  const { browser, page } = await openPage();
  fs.mkdirSync(path.join(__dirname, 'shots'), { recursive: true });
  for (const s of process.argv.slice(2)) {
    await page.evaluate(t => window.render(t), +s);
    await page.screenshot({ path: path.join(__dirname, 'shots', `t_${(+s).toFixed(3).padStart(7, '0')}.jpg`), type: 'jpeg', quality: 90 });
  }
  await browser.close();
})();
