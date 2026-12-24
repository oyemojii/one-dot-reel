// Renders index.html frame by frame in headless Chrome (puppeteer-core). render(t) is a pure function of time, so any
// range can be rendered on its own and parts can run in parallel.
//   node render.js                    all frames into frames/  (o_0000.jpg ...)
//   node render.js 12 14              only 12 s to 14 s (re-render after a small change)
//   PART=1/2 node render.js           first half of the frames (build.sh runs 1/2 and 2/2 side by side)
//   node render.js info               print the frame count and write cues.json (used by build.sh and music.py)
// Env: CHROME=/path/to/chrome-or-edge  FPS=30  SUB=8 (motion-blur samples)
const puppeteer = require('puppeteer-core');
const path = require('path'), fs = require('fs'), os = require('os'), { pathToFileURL } = require('url');

function findBrowser() {
  if (process.env.CHROME) return process.env.CHROME;
  const L = process.env.LOCALAPPDATA || '', PF = process.env.PROGRAMFILES || 'C:\\Program Files', PF86 = process.env['PROGRAMFILES(X86)'] || 'C:\\Program Files (x86)';
  const c = {
    darwin: ['/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', '/Applications/Chromium.app/Contents/MacOS/Chromium',
             '/Applications/Microsoft Edge.app/Contents/MacOS/Microsoft Edge'],
    win32: [path.join(PF, 'Google\\Chrome\\Application\\chrome.exe'), path.join(PF86, 'Google\\Chrome\\Application\\chrome.exe'),
            path.join(L, 'Google\\Chrome\\Application\\chrome.exe'), path.join(PF86, 'Microsoft\\Edge\\Application\\msedge.exe'),
            path.join(PF, 'Microsoft\\Edge\\Application\\msedge.exe')],
    linux: ['/usr/bin/google-chrome', '/usr/bin/google-chrome-stable', '/usr/bin/chromium', '/usr/bin/chromium-browser', '/snap/bin/chromium'],
  }[os.platform()] || [];
  const f = c.find(p => fs.existsSync(p));
  if (!f) { console.error('No Chrome/Chromium/Edge found. Set CHROME=/path/to/browser'); process.exit(1); }
  return f;
}

async function openPage() {
  const browser = await puppeteer.launch({ executablePath: findBrowser(), headless: 'new',
    args: ['--allow-file-access-from-files', '--hide-scrollbars'] });
  const page = await browser.newPage();
  await page.setViewport({ width: 1080, height: 1920, deviceScaleFactor: 1 });
  page.on('console', m => console.log('page:', m.text()));
  page.on('pageerror', e => { console.log('PAGE ERROR', e.message); process.exitCode = 1; });
  await page.goto(pathToFileURL(path.join(__dirname, 'index.html')).href + '?sub=' + (process.env.SUB || 8), { waitUntil: 'networkidle0' });
  if (await page.evaluate(() => !window.render)) { await browser.close(); console.error('the page did not load (see PAGE ERROR above)'); process.exit(1); }
  await page.evaluate(() => window.ready);
  return { browser, page };
}
module.exports = { openPage };

if (require.main === module) (async () => {
  const args = process.argv.slice(2), FPS = +(process.env.FPS || 30);
  const { browser, page } = await openPage();
  const vdur = await page.evaluate(() => window.VDUR), total = Math.round(vdur * FPS);
  if (args[0] === 'info') {
    fs.writeFileSync(path.join(__dirname, 'cues.json'), JSON.stringify(await page.evaluate(() => window.CUES), null, 1));
    console.log(total); await browser.close(); return;
  }
  let a = args[0] != null ? Math.round(+args[0] * FPS) : 0, b = args[1] != null && args[1] !== 'end' ? Math.round(+args[1] * FPS) : total;
  if (process.env.PART) { const [i, n] = process.env.PART.split('/').map(Number), per = Math.ceil(total / n); a = (i - 1) * per; b = Math.min(total, i * per); }
  const dir = path.join(__dirname, args[3] || 'frames'), step = +(args[2] || 1);
  fs.mkdirSync(dir, { recursive: true });
  const t0 = Date.now();
  for (let f = a; f < b; f += step) {
    await page.evaluate(t => window.render(t), f / FPS);
    await page.screenshot({ path: path.join(dir, `o_${String(f).padStart(4, '0')}.jpg`), type: 'jpeg', quality: 93, optimizeForSpeed: true });
    if (f % 30 === 0) console.log('frame', f, '/', total, ((Date.now() - t0) / 1000).toFixed(1) + 's');
  }
  await browser.close();
})();
