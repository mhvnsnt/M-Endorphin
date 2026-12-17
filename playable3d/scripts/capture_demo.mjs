// Capture the real-guide demo (demo.html?capture=1) frame by frame at
// 30 fps, deterministic stepping. Dumps audit JSON (facing yaw, contact
// impulse, offsets, pelvis/feet per frame) for the facing-continuity /
// foot-plant / different-landings checks.
import { chromium } from '/home/hatch/workspace/m-endorphin-lanes/prototype/node_modules/playwright-core/index.mjs';
import fs from 'node:fs';
const ROOT = process.env.ROOT || '/home/hatch/workspace/m-endorphin-batch/playable3d';
const FRAMES = process.env.FRAMES_DIR || '/tmp/demo-real-frames';
fs.rmSync(FRAMES, { recursive: true, force: true });
fs.mkdirSync(FRAMES, { recursive: true });
const browser = await chromium.launch({
  executablePath: '/opt/meta-chromium/chrome',
  args: ['--no-sandbox', '--use-angle=swiftshader'],
});
const page = await browser.newPage({ viewport: { width: 1280, height: 720 } });
page.on('pageerror', e => console.log('PAGEERROR', e.message));
await page.goto('file://' + ROOT + '/demo.html?capture=1',
  { waitUntil: 'domcontentloaded', timeout: 90000 });
await page.waitForFunction(() => window.__step, null, { timeout: 90000 });
const total = await page.evaluate(() => window.__totalDur);
const N = Math.ceil(total * 30);
console.log('totalDur', total.toFixed(2), 'frames', N);
const cdp = await page.context().newCDPSession(page);
for (let i = 0; i < N; i++) {
  await page.evaluate(() => window.__step(1));
  const r = await cdp.send('Page.captureScreenshot',
    { format: 'jpeg', quality: 86, fromSurface: true });
  fs.writeFileSync(`${FRAMES}/f${String(i).padStart(4, '0')}.jpg`,
    Buffer.from(r.data, 'base64'));
  if (i % 300 === 0) console.log('frame', i, '/', N);
}
const audit = await page.evaluate(() => ({ rows: window.__audit, beats: window.__beats }));
fs.writeFileSync(FRAMES + '/audit.json', JSON.stringify(audit));
console.log('beats', JSON.stringify(audit.beats, null, 1));
await browser.close();
console.log('capture done', N);
