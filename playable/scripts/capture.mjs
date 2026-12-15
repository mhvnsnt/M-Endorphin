// Capture proof frames from the playable build itself (?demo=1&capture=1:
// scripted inputs through the same action system a player uses).
import { chromium } from '/home/hatch/workspace/m-endorphin-lanes/prototype/node_modules/playwright-core/index.mjs';
import fs from 'node:fs';
const ROOT = '/home/hatch/workspace/m-endorphin-phase3/playable';
const FRAMES = ROOT + '/proof/frames';
fs.rmSync(FRAMES, { recursive: true, force: true });
fs.mkdirSync(FRAMES, { recursive: true });
const browser = await chromium.launch({
  executablePath: '/home/hatch/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell',
  args: ['--no-sandbox'],
});
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
page.on('pageerror', e => console.log('PAGEERROR', e.message));
await page.goto('file://' + ROOT + '/index.html?demo=1&capture=1');
await page.waitForTimeout(300);
const FPS = 30, SECONDS = 28, N = FPS * SECONDS;
const log = [];
for (let i = 0; i < N; i++) {
  await page.evaluate(() => window.__step(1)); // 2 x 1/60 sim steps = 1/30 s
  await page.screenshot({ path: `${FRAMES}/f${String(i).padStart(4, '0')}.jpg`, type: 'jpeg', quality: 82 });
  if (i % 30 === 0) log.push(await page.evaluate(() => window.__state()));
}
console.log(JSON.stringify(log, null, 1));
await browser.close();
console.log('frames', N);
