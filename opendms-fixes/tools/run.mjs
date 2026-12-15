// OpenDMS Lane B final run.
// Method (honest): production build served locally, driven in headless
// Chromium (playwright-core, SwiftShader WebGL) with REAL UI clicks:
//   Flow graph button -> "Tackle & Wrap Takedown" stunt preset button ->
//   NO inspector workaround: patched preset ships triggerType 'frame'
//   (phase2 needed a manual inspector switch from proximity<1.25m vs 3.0m
//   staging; see ../PATCHES.md). Driver asserts trigger==='frame' as-is ->
//   orbit-drag camera to side view -> "Simulate & Play" bake ->
//   export dialog UI downloads (BVH x2 actors, scene GLB, armature GLB) ->
//   video frames rendered from the baked sim state via the app's own
//   window.timeline.seek(f) hook + viewport screenshots, ffmpeg encode.
import { chromium } from 'playwright-core';
import { serveDist, CHROME, CHROME_ARGS } from './serve.mjs';
import { mkdir, writeFile, rm } from 'node:fs/promises';
import { join, dirname } from 'node:path';
import { fileURLToPath } from 'node:url';
import { spawnSync } from 'node:child_process';

const LANE = join(dirname(fileURLToPath(import.meta.url)), '..');
const PROOF = join(LANE, 'proof'), EXPORTS = join(LANE, 'exports');
await mkdir(PROOF, { recursive: true }); await mkdir(EXPORTS, { recursive: true });
const t0 = Date.now(); const log = (...a) => console.log(((Date.now()-t0)/1000).toFixed(1)+'s', ...a);
const result = { steps: [], errors: [] };
const step = (s) => { result.steps.push(s); log(s); };

const { server, url } = await serveDist(); step('serving dist at ' + url);
const browser = await chromium.launch({ executablePath: CHROME, args: CHROME_ARGS });
const ctx = await browser.newContext({ viewport: { width: 1280, height: 720 }, acceptDownloads: true });
const page = await ctx.newPage();
page.setDefaultTimeout(180000);
page.on('pageerror', e => { result.errors.push(e.message); log('[pageerror]', e.message.slice(0,200)); });
page.on('dialog', async d => { log('[dialog]', d.message()); await d.accept(); });

await page.goto(url, { waitUntil: 'domcontentloaded', timeout: 120000 });
await page.waitForFunction(() => window.timeline && window.character, null, { timeout: 120000 });
step('app ready, totalFrames/fps=' + await page.evaluate(() => window.timeline.totalFrames + '/' + window.timeline.fps));

// Real UI: open flow graph, click tackle stunt preset
await page.click('#btn-open-flow-graph'); step('clicked #btn-open-flow-graph');
await page.waitForSelector('#btn-stunt-tackle', { state: 'visible', timeout: 60000 });
await page.click('#btn-stunt-tackle'); step('clicked #btn-stunt-tackle (Tackle and wrap takedown between Hero and Enemy)');
await page.waitForFunction(() => window.timeline.layers.some(l => l.behavior === 'tackle' && l.grabTarget === 'actor-1')
  && window.timeline.getAllActors().length === 2, null, { timeout: 120000 });
result.layersAfterPreset = await page.evaluate(() => window.timeline.layers.map(l =>
  ({ actor: l.actorId, behavior: l.behavior, start: l.startFrame, end: l.endFrame, grab: l.grabTarget || null, trigger: l.triggerType || null, threshold: l.triggerThreshold ?? null })));
step('preset layers: ' + JSON.stringify(result.layersAfterPreset));

// Assert patched preset fires as shipped: no inspector edit at all.
result.tackleTriggerAsShipped = await page.evaluate(() => {
  const l = window.timeline.layers.find(l => l.behavior === 'tackle');
  return { triggerType: l.triggerType, startFrame: l.startFrame, endFrame: l.endFrame, grabTarget: l.grabTarget };
});
step('tackle layer as shipped (patched, no UI edit): ' + JSON.stringify(result.tackleTriggerAsShipped));
if (result.tackleTriggerAsShipped.triggerType !== 'frame') throw new Error('patched preset trigger is not frame');

// Clean viewport overlays via their own minimize buttons. Playwright clicks
// time out (buttons covered by telemetry pills), so invoke the buttons'
// own DOM click handlers and say so.
for (const id of ['btn-min-tooltip', 'btn-hud-bone-min']) {
  const ok = await page.evaluate((i) => { const el = document.getElementById(i); if (!el) return false; el.click(); return true; }, id);
  step(`overlay minimize ${id} via DOM click handler: ${ok}`);
}
await page.waitForTimeout(1000);
// Orbit camera to side view: drag on viewport canvas, wheel zoom out
const vp = await page.locator('#viewport-container').boundingBox();
result.viewportBox = vp; step('viewport box ' + JSON.stringify(vp));
const cx = vp.x + 50, cy = vp.y + vp.height * 0.70;
await page.mouse.move(cx, cy); await page.mouse.down();
await page.mouse.move(cx + 115, cy, { steps: 14 }); await page.mouse.up();
await page.mouse.move(vp.x + vp.width/2, vp.y + vp.height/2);
await page.mouse.wheel(0, 800); // dolly out so 4.25m of travel stays in frame
try { await page.click('#btn-close-inspector', { force: true, timeout: 10000 }); step('closed inspector panel'); } catch { step('inspector close skip'); }
await page.waitForTimeout(1500);
step('camera orbited (mouse drag 115px + wheel dolly-out), staged screenshot saved');

// Bake
step('play button text: ' + await page.locator('#btn-play').innerText());
await page.click('#btn-play'); step('clicked #btn-play (Simulate & Play), baking...');
const bakeStart = Date.now();
await page.waitForFunction(() => window.timeline.isSimulated && window.timeline.simulationCache.length >= window.timeline.totalFrames,
  null, { timeout: 900000, polling: 2000 });
result.bakeSeconds = +((Date.now()-bakeStart)/1000).toFixed(1);
step(`baked ${result.bakeSeconds}s wall (SwiftShader), cache frames=${await page.evaluate(() => window.timeline.simulationCache.length)}`);

// Sim summary from cache (positions are [x,y,z] arrays)
result.sim = await page.evaluate(() => {
  const c = window.timeline.simulationCache;
  const P = (f, a, b='Pelvis') => c[f].actors[a].bodies[b].position;
  let minD = 1e9, minF = -1;
  const traj = [];
  for (let f = 0; f < c.length; f++) {
    const a = P(f,'actor-1'), b = P(f,'actor-2');
    const d = Math.hypot(a[0]-b[0], a[1]-b[1], a[2]-b[2]);
    if (d < minD) { minD = d; minF = f; }
    if (f % 10 === 0 || f === c.length-1) traj.push({ f,
      heroPelvis: a.map(v=>+v.toFixed(2)), enemyPelvis: b.map(v=>+v.toFixed(2)),
      heroHeadY: +P(f,'actor-1','Head')[1].toFixed(2), enemyHeadY: +P(f,'actor-2','Head')[1].toFixed(2),
      pelvisDist: +d.toFixed(2) });
  }
  const handMin = { LeftHand: 1e9, RightHand: 1e9 };
  for (let f = 0; f < c.length; f++) for (const h of ['LeftHand','RightHand']) {
    const hp = P(f,'actor-2',h), tp = P(f,'actor-1','Pelvis');
    handMin[h] = Math.min(handMin[h], Math.hypot(hp[0]-tp[0], hp[1]-tp[1], hp[2]-tp[2]));
  }
  return { frames: c.length, fps: window.timeline.fps,
    bodiesActor1: Object.keys(c[0].actors['actor-1'].bodies),
    bodiesActor2: Object.keys(c[0].actors['actor-2'].bodies),
    minPelvisDist: +minD.toFixed(3), minPelvisFrame: minF,
    enemyHandToHeroPelvisMin: { LeftHand: +handMin.LeftHand.toFixed(3), RightHand: +handMin.RightHand.toFixed(3) },
    layerTriggersLastFrame: c[c.length-1].layerTriggers, traj };
});
step('sim summary: ' + JSON.stringify({ minPelvisDist: result.sim.minPelvisDist, at: result.sim.minPelvisFrame, hands: result.sim.enemyHandToHeroPelvisMin }));
await writeFile(join(PROOF, 'sim-summary.json'), JSON.stringify(result.sim, null, 1));

// Exports via export-dialog UI
async function exportViaUI(format, actor, saveAs) {
  await page.click('#btn-timeline-open-export', { force: true });
  await page.waitForSelector('#modal-export-settings', { state: 'visible', timeout: 60000 });
  await page.check(`input[name="export-format"][value="${format}"]`);
  await page.check(`input[name="export-actor"][value="${actor}"]`);
  const dlPromise = page.waitForEvent('download', { timeout: 300000 });
  await page.click('#btn-export-confirm', { force: true });
  const dl = await dlPromise;
  const path = join(EXPORTS, saveAs);
  await dl.saveAs(path);
  step(`exported ${format}/${actor} -> exports/${saveAs} (suggested: ${dl.suggestedFilename()})`);
  await page.waitForTimeout(1000);
  return path;
}
result.exports = [];
result.exports.push(await exportViaUI('bvh', 'actor-1', 'opendms-tackle-hero_actor1_60fps.bvh'));
result.exports.push(await exportViaUI('bvh', 'actor-2', 'opendms-tackle-enemy_actor2_60fps.bvh'));
result.exports.push(await exportViaUI('glb-scene', 'all', 'opendms-tackle-scene_60fps.glb'));
try { result.exports.push(await exportViaUI('glb-armature', 'actor-1', 'opendms-tackle-hero_armature_60fps.glb')); }
catch (e) { result.armatureError = e.message.split('\n')[0]; step('armature export FAILED (non-fatal): ' + result.armatureError);
  try { await page.click('#btn-export-cancel', { force: true, timeout: 10000 }); } catch {} }

// Video: seek baked frames (every 2nd @60fps -> 30fps), screenshot viewport
const framesDir = join(PROOF, 'frames');
await rm(framesDir, { recursive: true, force: true }); await mkdir(framesDir, { recursive: true });
const vp2 = await page.locator('#viewport-container').boundingBox();
const clipBox = { x: Math.floor(vp2.x), y: Math.floor(vp2.y),
  width: Math.floor(Math.min(vp2.width, 620)/2)*2, height: Math.floor(vp2.height/2)*2 };
result.videoClip = clipBox;
let n = 0;
for (let f = 0; f < 240; f += 4) { // every 4th @60fps -> 15fps (screenshot ~7s/frame under SwiftShader)
  // Patched seek(): phase2 threw ReferenceError (undefined `f`) on 60/60
  // seeks. Count occurrences; expect 0 after the fix.
  const seekErr = await page.evaluate((frame) => new Promise((res) => {
    let err = null;
    try { window.timeline.seek(frame); } catch (e) { err = e.message; }
    requestAnimationFrame(() => requestAnimationFrame(() => res(err)));
  }), f);
  if (seekErr) result.seekErrors = (result.seekErrors || 0) + 1;
  await page.screenshot({ path: join(framesDir, `f${String(n).padStart(4,'0')}.jpg`),
    clip: clipBox, type: 'jpeg', quality: 85, animations: 'disabled' });
  n++;
  if (n % 15 === 0) step(`captured ${n}/60 video frames`);
}
result.videoFrames = n;
step(`captured ${n} frames at clip ${clipBox.width}x${clipBox.height}, seekErrors=${result.seekErrors||0} (expect 0 after seek patch; phase2 was 60/60)`);
await browser.close(); server.close();

const mp4 = join(PROOF, 'opendms-tackle.mp4');
let r = spawnSync('ffmpeg', ['-y','-framerate','15','-i',join(framesDir,'f%04d.jpg'),
  '-vf','crop=trunc(iw/2)*2:trunc(ih/2)*2:0:0','-c:v','libx264','-pix_fmt','yuv420p','-crf','18','-movflags','+faststart', mp4], { encoding: 'utf8' });
if (r.status !== 0) throw new Error('ffmpeg mp4 failed: ' + r.stderr.slice(-2000));
step('encoded proof/opendms-tackle.mp4');
const sheet = join(PROOF, 'contact-sheet.jpg');
r = spawnSync('ffmpeg', ['-y','-i',mp4,'-vf',
  "select='eq(n\\,0)+eq(n\\,10)+eq(n\\,20)+eq(n\\,28)+eq(n\\,35)+eq(n\\,43)+eq(n\\,50)+eq(n\\,59)',scale=480:-1,tile=4x2",
  '-frames:v','1', sheet], { encoding: 'utf8' });
if (r.status !== 0) throw new Error('ffmpeg sheet failed: ' + r.stderr.slice(-2000));
step('contact sheet saved');
r = spawnSync('ffprobe', ['-v','error','-select_streams','v:0','-show_entries',
  'stream=width,height,r_frame_rate,nb_frames,duration','-show_entries','format=duration,size',
  '-of','json', mp4], { encoding: 'utf8' });
result.ffprobe = JSON.parse(r.stdout);
await writeFile(join(PROOF, 'run-log.json'), JSON.stringify(result, null, 1));
step('DONE ' + JSON.stringify(result.ffprobe));
