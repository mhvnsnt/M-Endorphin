// Deterministic video capture for the chimera prototype.
// Serves the prototype locally, drives it frame-by-frame in headless
// Chromium (window.__chimera.stepFrame), screenshots each output frame,
// then encodes proof/chimera-spear.mp4 with ffmpeg and writes the
// exported joint motion to exports/spear-motion.json.
//
// Usage: node tools/capture.mjs [--frames N] [--keep-frames]
// Env:   CHROME_PATH overrides the Chromium executable.

import { createServer } from 'node:http';
import { readFile, writeFile, mkdir, rm } from 'node:fs/promises';
import { existsSync } from 'node:fs';
import { extname, join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';
import { chromium } from 'playwright-core';

const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const args = process.argv.slice(2);
const MAX_FRAMES = Number(args[args.indexOf('--frames') + 1]) || 900;
const KEEP = args.includes('--keep-frames');

const MIME = {
  '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript',
  '.json': 'application/json', '.css': 'text/css',
};
const server = createServer(async (req, res) => {
  try {
    const path = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    const file = join(ROOT, path === '/' ? 'index.html' : path);
    if (!file.startsWith(ROOT)) throw new Error('outside root');
    const body = await readFile(file);
    res.writeHead(200, { 'content-type': MIME[extname(file)] || 'application/octet-stream' });
    res.end(body);
  } catch {
    res.writeHead(404); res.end('not found');
  }
});
await new Promise((r) => server.listen(0, '127.0.0.1', r));
const port = server.address().port;

const chromeCandidates = [
  process.env.CHROME_PATH,
  `${process.env.HOME}/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome`,
  `${process.env.HOME}/.cache/ms-playwright/chromium_headless_shell-1259/chrome-headless-shell-linux64/chrome-headless-shell`,
].filter(Boolean);
const executablePath = chromeCandidates.find((p) => existsSync(p));
if (!executablePath) throw new Error(`No Chromium found in: ${chromeCandidates.join(', ')}`);
console.log('chromium:', executablePath);

const framesDir = join(ROOT, 'proof', 'frames');
await rm(framesDir, { recursive: true, force: true });
await mkdir(framesDir, { recursive: true });
await mkdir(join(ROOT, 'exports'), { recursive: true });

const browser = await chromium.launch({
  executablePath,
  args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--disable-gpu-sandbox'],
});
const page = await browser.newPage({ viewport: { width: 960, height: 540 } });
page.on('console', (m) => { if (m.type() === 'error') console.error('[page]', m.text()); });
page.on('pageerror', (e) => console.error('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${port}/index.html?capture=1&low=1`, { waitUntil: 'domcontentloaded', timeout: 120000 });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 120000 });

let lastState = null, FRAMES = 0;
const t0 = Date.now();
for (let i = 0; i < MAX_FRAMES; i++) {
  lastState = await page.evaluate(() => window.__chimera.captureFrame());
  await writeFile(join(framesDir, `f${String(i).padStart(4, '0')}.jpg`), Buffer.from(lastState.jpeg, 'base64'));
  FRAMES = i + 1;
  if (i % 30 === 0) {
    console.log(`frame ${i} run=${lastState.run} sim=${lastState.t.toFixed(2)}s phase=${lastState.phase} contacted=${lastState.contacted} elapsed=${((Date.now()-t0)/1000).toFixed(1)}s`);
  }
  if (lastState.done) break;
}
console.log(`captured ${FRAMES} frames in ${((Date.now()-t0)/1000).toFixed(1)}s`);
const motion = await page.evaluate(() => window.__chimera.exportMotion());
const state = await page.evaluate(() => window.__chimera.state());
await browser.close();
server.close();

await writeFile(join(ROOT, 'exports', 'spear-motion.json'), JSON.stringify(motion, null, 1));
console.log('motion export frames:', motion.frames.length, 'state:', JSON.stringify(state));

const out = join(ROOT, 'proof', 'chimera-spear.mp4');
const enc = spawnSync('ffmpeg', [
  '-y', '-framerate', '30', '-i', join(framesDir, 'f%04d.jpg'),
  '-c:v', 'libx264', '-pix_fmt', 'yuv420p', '-crf', '17', '-preset', 'medium',
  '-movflags', '+faststart', out,
], { stdio: 'inherit' });
if (enc.status !== 0) throw new Error('ffmpeg encode failed');

// contact sheet: 12 evenly spaced frames for a quick by-eye check
const sheet = join(ROOT, 'proof', 'contact-sheet.jpg');
const step = Math.max(1, Math.floor(FRAMES / 16));
spawnSync('ffmpeg', [
  '-y', '-i', join(framesDir, 'f%04d.jpg'),
  '-vf', `select='not(mod(n\\,${step}))',scale=420:-1,tile=4x4:margin=6:padding=6`,
  '-frames:v', '1', sheet,
], { stdio: 'inherit' });

if (!KEEP) await rm(framesDir, { recursive: true, force: true });
console.log('video:', out);
console.log('contact sheet:', sheet);
