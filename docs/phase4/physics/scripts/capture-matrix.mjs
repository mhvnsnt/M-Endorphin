// Capture the spear variation matrix (?matrix=1&capture=1) from the
// build itself. Frames are composited in-page (WebGL canvas + HUD text
// drawn into a capture canvas) in one batched evaluate per segment —
// CDP screenshots were ~9 s/frame under parallel-lane CPU load.
// SEG_START/SEG_COUNT (in output frames) run segments in parallel;
// each segment fast-forwards the deterministic sim to its start.
// Output: 15 fps, 960x540. FAST=1 = sim-only measurement pass.
import { chromium } from '/home/hatch/workspace/m-endorphin-lanes/prototype/node_modules/playwright-core/index.mjs';
import fs from 'node:fs';
const ROOT = '/home/hatch/workspace/m-endorphin-phase4/physics';
const FRAMES = process.env.FRAMES_DIR || '/tmp/physframes';
const FPS = 15, SECONDS = Number(process.env.SECONDS || 50);
const START = Number(process.env.SEG_START || 0);
const COUNT = Number(process.env.SEG_COUNT || FPS * SECONDS);
fs.mkdirSync(FRAMES, { recursive: true });
const browser = await chromium.launch({
  executablePath: '/home/hatch/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell',
  args: ['--no-sandbox', '--use-angle=swiftshader'],
});
const page = await browser.newPage({ viewport: { width: 960, height: 540 } });
page.on('pageerror', e => console.log('PAGEERROR', e.message));
await page.goto('file://' + ROOT + '/index.html?matrix=1&capture=1',
  { waitUntil: 'domcontentloaded', timeout: 120000 });
await page.waitForFunction(() => window.__step, null, { timeout: 120000 });
if (process.env.FAST) {
  await page.evaluate(n => window.__step(n, false), 30 * SECONDS);
  const st = await page.evaluate(() => window.__state());
  console.log(JSON.stringify(st.matrixResults, null, 1));
  await browser.close(); process.exit(0);
}
// __step(1) = 1/30 s sim; output frame = 2 steps = 1/15 s
if (START > 0) await page.evaluate(n => window.__step(n, false), START * 2);
const CHUNK = 25;
for (let base = START; base < START + COUNT; base += CHUNK) {
  const n = Math.min(CHUNK, START + COUNT - base);
  const frames = await page.evaluate((n) => {
    const cv = document.getElementById('view');
    const cap = document.createElement('canvas'); cap.width = 960; cap.height = 540;
    const x = cap.getContext('2d'); const out = [];
    for (let i = 0; i < n; i++) {
      window.__step(2);
      x.drawImage(cv, 0, 0, 960, 540);
      const ml = document.getElementById('matrixLabel');
      x.fillStyle = 'rgba(0,0,0,.62)'; x.fillRect(0, 0, 960, 58);
      x.fillStyle = '#fff'; x.font = '900 25px system-ui'; x.textAlign = 'center';
      x.fillText(ml.childNodes[0] ? ml.childNodes[0].textContent : '', 480, 27);
      x.fillStyle = '#ffd166'; x.font = '700 15px system-ui';
      x.fillText(ml.querySelector('div') ? ml.querySelector('div').textContent : '', 480, 49);
      const phys = document.getElementById('phys').textContent.split('\n');
      x.fillStyle = 'rgba(0,0,0,.62)'; x.fillRect(0, 540 - phys.length * 16 - 8, 960, phys.length * 16 + 8);
      x.fillStyle = '#cfe6ff'; x.font = '700 13px monospace'; x.textAlign = 'left';
      phys.forEach((l, k) => x.fillText(l, 10, 540 - (phys.length - k) * 16 + 4));
      const bn = document.getElementById('banner');
      if (bn.style.opacity === '1') {
        x.fillStyle = '#ffd166'; x.font = '900 30px system-ui'; x.textAlign = 'center';
        x.fillText(document.getElementById('bannerT').textContent, 480, 104);
        x.fillStyle = '#fff'; x.font = '700 14px system-ui';
        x.fillText(document.getElementById('bannerS').textContent, 480, 126);
      }
      out.push(cap.toDataURL('image/jpeg', .8));
    }
    return out;
  }, n);
  frames.forEach((d, k) => fs.writeFileSync(
    `${FRAMES}/f${String(base + k).padStart(4, '0')}.jpg`,
    Buffer.from(d.split(',')[1], 'base64')));
  console.log('segment', START, 'frames to', base + n);
}
const st = await page.evaluate(() => window.__state());
if (START + COUNT >= FPS * SECONDS)
  fs.writeFileSync(ROOT + '/proof/matrix-results.json', JSON.stringify(st.matrixResults, null, 1));
await browser.close();
