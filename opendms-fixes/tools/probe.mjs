// Probe: real UI clicks — open flow graph, click tackle stunt preset,
// click Simulate & Play, wait for bake, report sim cache state.
import { chromium } from 'playwright-core';
import { serveDist, CHROME, CHROME_ARGS } from './serve.mjs';
import { mkdir } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
const LANE = join(dirname(fileURLToPath(import.meta.url)), '..');
await mkdir(join(LANE, 'proof'), { recursive: true });
const { server, url } = await serveDist();
console.log('serving', url);
const browser = await chromium.launch({ executablePath: CHROME, args: CHROME_ARGS });
const page = await browser.newPage({ viewport: { width: 1600, height: 900 } });
page.on('console', m => { if (['error','warning'].includes(m.type())) console.log('[page]', m.type(), m.text().slice(0,300)); });
page.on('pageerror', e => console.log('[pageerror]', e.message.slice(0,300)));
page.on('dialog', async d => { console.log('[dialog]', d.message()); await d.accept(); });
const t0 = Date.now(); const log = (...a) => console.log(((Date.now()-t0)/1000).toFixed(1)+'s', ...a);
await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 120000 });
await page.waitForFunction(() => window.timeline && window.character, null, { timeout: 120000 });
log('app ready; totalFrames/fps:', await page.evaluate(() => [window.timeline.totalFrames, window.timeline.fps]));
await page.waitForTimeout(3000);
await page.screenshot({ path: join(LANE,'proof/probe-01-initial.png') });
log('flow btn visible:', await page.locator('#btn-open-flow-graph').isVisible().catch(e=>String(e)));
await page.click('#btn-open-flow-graph');
await page.waitForTimeout(800);
await page.screenshot({ path: join(LANE,'proof/probe-02-flow.png') });
log('tackle btn visible:', await page.locator('#btn-stunt-tackle').isVisible().catch(e=>String(e)));
await page.click('#btn-stunt-tackle');
await page.waitForTimeout(4000);
log('after tackle preset:', JSON.stringify(await page.evaluate(() => ({
  layers: window.timeline.layers?.map(l => ({actor:l.actorId, behavior:l.behavior, start:l.startFrame, end:l.endFrame, grab:l.grabTarget||null, trigger:l.triggerType||null})),
  actors: window.timeline.getAllActors?.().map(a=>a.id),
  totalFrames: window.timeline.totalFrames,
}))));
await page.screenshot({ path: join(LANE,'proof/probe-03-staged.png') });
log('play btn text:', await page.locator('#btn-play').innerText());
await page.click('#btn-play');
await page.waitForFunction(() => window.timeline.isSimulated && window.timeline.simulationCache.length >= window.timeline.totalFrames, null, { timeout: 300000 });
log('baked. cache:', await page.evaluate(() => window.timeline.simulationCache.length));
const summary = await page.evaluate(() => {
  const c = window.timeline.simulationCache;
  const pick = (f, actor) => {
    const fr = c[Math.min(f, c.length-1)];
    const bodies = actor==='actor-1' ? fr.bodies : fr.actors?.['actor-2']?.bodies;
    if (!bodies) return null;
    const p = bodies.Pelvis?.position || bodies.Pelvis?.pos || bodies.Pelvis;
    return { keys: Object.keys(bodies), pelvis: p, frameKeys: Object.keys(fr) };
  };
  const traj = [];
  for (let f=0; f<c.length; f+=20) {
    const a1 = c[f].bodies?.Pelvis?.position, a2 = c[f].actors?.['actor-2']?.bodies?.Pelvis?.position;
    traj.push({f, a1: a1&&[+a1.x.toFixed(2),+a1.y.toFixed(2),+a1.z.toFixed(2)], a2: a2&&[+a2.x.toFixed(2),+a2.y.toFixed(2),+a2.z.toFixed(2)]});
  }
  return { f0a1: pick(0,'actor-1'), f0a2: pick(0,'actor-2'), traj };
});
console.log(JSON.stringify(summary, null, 1));
await page.screenshot({ path: join(LANE,'proof/probe-04-baked-end.png') });
await browser.close(); server.close();
log('done');
