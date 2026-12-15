// Capture selected stills per run for by-eye tuning checks.
// Usage: node tools/stills.mjs [runIndex0based]
import { createServer } from 'node:http';
import { readFile, writeFile, mkdir } from 'node:fs/promises';
import { join, extname, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { chromium } from 'playwright-core';
const ROOT = join(dirname(fileURLToPath(import.meta.url)), '..');
const onlyRun = process.argv[2] !== undefined ? Number(process.argv[2]) : null;
const WANT = [8, 26, 38, 46, 54, 64, 78, 98, 125, 155];
const server = createServer(async (req, res) => {
  try {
    const p = decodeURIComponent(new URL(req.url, 'http://x').pathname);
    const f = join(ROOT, p === '/' ? 'index.html' : p);
    const b = await readFile(f);
    res.writeHead(200, { 'content-type': extname(f) === '.js' ? 'text/javascript' : 'text/html' });
    res.end(b);
  } catch { res.writeHead(404); res.end('nf'); }
});
await new Promise(r => server.listen(0, '127.0.0.1', r));
const browser = await chromium.launch({
  executablePath: `${process.env.HOME}/.cache/ms-playwright/chromium-1259/chrome-linux64/chrome`,
  args: ['--no-sandbox', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'],
});
const page = await browser.newPage({ viewport: { width: 960, height: 540 } });
page.on('pageerror', e => console.log('[pageerror]', e.message));
await page.goto(`http://127.0.0.1:${server.address().port}/index.html?capture=1&low=1`,
  { waitUntil: 'domcontentloaded', timeout: 60000 });
await page.waitForFunction(() => window.__ready === true, null, { timeout: 60000 });
await mkdir(join(ROOT, 'proof', 'stills'), { recursive: true });
for (let run = 0; run < 4; run++) {
  if (onlyRun !== null && run !== onlyRun) continue;
  const shots = await page.evaluate(({ run, want }) => {
    window.__chimera.reset(run);
    const out = [];
    for (let i = 0; i < 175; i++) {
      if (want.includes(i)) {
        const s = window.__chimera.captureFrame();
        out.push({ i, phase: s.phase, t: s.t, jpeg: s.jpeg });
      } else {
        window.__chimera.advanceFrame();
      }
    }
    return out;
  }, { run, want: WANT });
  for (const s of shots) {
    const name = `r${run + 1}f${String(s.i).padStart(3, '0')}.jpg`;
    await writeFile(join(ROOT, 'proof', 'stills', name), Buffer.from(s.jpeg, 'base64'));
    console.log(name, 't=' + s.t.toFixed(2), s.phase);
  }
}
await browser.close(); server.close();
