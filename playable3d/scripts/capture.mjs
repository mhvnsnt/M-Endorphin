// Capture proof frames from the 3D playable build itself
// (?demo=1&capture=1: scripted inputs through the same action system
// a player uses). Frames go to /tmp (disk quota); video + contact
// sheet land in proof/. SEG_START/SEG_COUNT capture one deterministic
// segment (fast-forward without rendering) so segments can run in
// parallel; frame numbering is global.
import { chromium } from '/home/hatch/workspace/m-endorphin-lanes/prototype/node_modules/playwright-core/index.mjs';
import fs from 'node:fs';
const ROOT = process.env.ROOT || '/home/hatch/workspace/m-endorphin-batch/playable3d';
const FRAMES = process.env.FRAMES_DIR || '/tmp/playable3d-frames';
const FPS = 30, SECONDS = Number(process.env.SECONDS || 100);
const START = Number(process.env.SEG_START || 0);
const COUNT = Number(process.env.SEG_COUNT || FPS * SECONDS);
fs.mkdirSync(FRAMES, { recursive: true });
const browser = await chromium.launch({
  executablePath: '/home/hatch/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell',
  args: ['--no-sandbox', '--use-angle=swiftshader'],
});
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
page.on('pageerror', e => console.log('PAGEERROR', e.message));
await page.goto('file://' + ROOT + '/index.html?demo=1&capture=1',
  { waitUntil: 'domcontentloaded', timeout: 90000 });
await page.waitForFunction(() => window.__step, null, { timeout: 90000 });
const STEP_N = Number(process.env.STEP_N || 1);
if (START > 0) await page.evaluate(n => window.__step(n, false), START);
const cdp = await page.context().newCDPSession(page);
const log = [];
for (let i = START; i < START + COUNT; i++) {
  await page.evaluate(n => window.__step(n), STEP_N); // STEP_N=2 => 15 fps capture
  const r = await cdp.send('Page.captureScreenshot',
    { format: 'jpeg', quality: 82, fromSurface: true });
  fs.writeFileSync(`${FRAMES}/f${String(i).padStart(4, '0')}.jpg`,
    Buffer.from(r.data, 'base64'));
  if (i % 30 === 0) log.push(await page.evaluate(() => window.__state()));
}
fs.writeFileSync(`${FRAMES}/log-${START}.json`, JSON.stringify(log, null, 1));
console.log('segment', START, COUNT, 'done');
await browser.close();
