// Lane F driver: inventory + wired bakes + exports + parser + backends.
// Run: node tools/run_wiring.mjs   (from opendms-wiring/)
// Everything OpenDMS is imported from the vendored/patched copy (OD_ROOT),
// never copied. Outputs land in proof/, exports/, scenes/.
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { fileURLToPath } from 'node:url';
import { loadOpenDMS, positionsToClip, guideToScene, adaptStuntPreset, readJSON, OD_ROOT, OD_SRC }
  from '../src/guideToOpenDMS.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url));
const LANE = path.join(HERE, '..');
const out = (p) => path.join(LANE, p);
for (const d of ['proof', 'exports', 'scenes']) fs.mkdirSync(out(d), { recursive: true });

// Headless shims for browser globals OpenDMS touches at import/construct
// time. In the studio these are native; here they only let the same code
// run in Node. localStorage: AIStuntDirector/TextToMotionClient cache.
// DOMParser: EndorphinParser (minimal XML reader, tags+attrs only).
globalThis.localStorage = { _m: {}, getItem(k) { return this._m[k] ?? null; },
  setItem(k, v) { this._m[k] = String(v); }, removeItem(k) { delete this._m[k]; } };
class XNode {
  constructor(tag, attrs) { this.tag = tag; this.attrs = attrs; this.children = []; }
  getAttribute(n) { return this.attrs[n] ?? null; }
  querySelector(sel) { return this.querySelectorAll(sel)[0] ?? null; }
  querySelectorAll(sel) {
    const tags = sel.split(',').map((s) => s.trim());
    const hits = [];
    const walk = (n) => { for (const c of n.children) { if (tags.includes(c.tag)) hits.push(c); walk(c); } };
    walk(this); return hits;
  }
}
globalThis.DOMParser = class {
  parseFromString(xml) {
    const root = new XNode('#root', {}); const stack = [root];
    const re = /<(\/?)([A-Za-z0-9_:-]+)((?:\s+[A-Za-z0-9_:-]+="[^"]*")*)\s*(\/?)>/g;
    let m;
    while ((m = re.exec(xml))) {
      const [, close, tag, attrStr, selfClose] = m;
      if (close) { stack.pop(); continue; }
      const attrs = {};
      for (const a of attrStr.matchAll(/([A-Za-z0-9_:-]+)="([^"]*)"/g)) attrs[a[1]] = a[2];
      const node = new XNode(tag, attrs);
      stack[stack.length - 1].children.push(node);
      if (!selfClose) stack.push(node);
    }
    return root;
  }
};

globalThis.FileReader = class { // THREE.GLTFExporter headless shim
  readAsArrayBuffer(blob){ blob.arrayBuffer().then(b=>{this.result=b; this.onloadend&&this.onloadend();}); }
  readAsDataURL(blob){ blob.arrayBuffer().then(b=>{this.result='data:application/octet-stream;base64,'+Buffer.from(b).toString('base64'); this.onloadend&&this.onloadend();}); }
};
const OD = await loadOpenDMS();
const { THREE } = OD;
const SKELETON_TREE = OD.character.SKELETON_TREE;
const log = [];
const say = (s) => { console.log(s); log.push(s); };

// ---------- 1. Full inventory (from the actual modules/files) ----------
const srcFiles = [];
const walk = (d) => { for (const e of fs.readdirSync(d, { withFileTypes: true })) {
  const p = path.join(d, e.name);
  if (e.isDirectory()) walk(p); else srcFiles.push(path.relative(OD_ROOT, p)); } };
walk(OD_SRC);
const behaviorKeys = Object.keys(OD.behaviors.BEHAVIOR_DEFINITIONS);
const categoryItems = OD.behaviors.ENDORPHIN_BEHAVIOR_CATEGORIES
  .flatMap((c) => c.items.map((i) => ({ category: c.id, key: i.key, name: i.name })));
const director = new OD.aiStuntDirector.AIStuntDirector({});
const presetPrompts = {
  tackle: 'tackle and wrap takedown between hero and opponent, run up',
  shove: 'shove opponent hard, face to face',
  trip: 'trip opponent, face to face',
  balance: 'hero and opponent stand and balance',
};
const presets = {};
for (const [name, prompt] of Object.entries(presetPrompts)) {
  try {
    const plan = director.parsePromptOffline(prompt);
    presets[name] = { prompt, staging: plan.staging, spawnActor2: plan.spawnActor2,
      layers: plan.layers.map((l) => ({ actorId: l.actorId, type: l.type, behavior: l.behavior || null,
        name: l.name, startFrame: l.startFrame, endFrame: l.endFrame,
        triggerType: l.triggerType || 'frame', triggerThreshold: l.triggerThreshold ?? null,
        grabTarget: l.grabTarget || null })) };
  } catch (e) { presets[name] = { prompt, error: String(e) }; }
}
const motions = fs.readdirSync(path.join(OD_ROOT, 'public/motions'));
const models = fs.readdirSync(path.join(OD_ROOT, 'public/models'));
const inventory = {
  source: 'renderJAB/OpenDMS MIT pin 6145917c (phase-2 vendor stage) + lane B patches (tackle trigger, seek)',
  odRoot: OD_ROOT,
  srcFiles: srcFiles.sort(),
  behaviors: { definitions: behaviorKeys.length, keys: behaviorKeys,
    categories: OD.behaviors.ENDORPHIN_BEHAVIOR_CATEGORIES.map((c) => ({ id: c.id, label: c.label, items: c.items.length })),
    categoryItems: categoryItems.length,
    selectionSets: Object.keys(OD.behaviors.SELECTION_SETS) },
  presets,
  poseLibrary: OD.poseLibrary.ENDORPHIN_POSES_LIBRARY.map((p) => p.id || p.name),
  mocapLibrary: OD.animationRetargeter.ENDORPHIN_MOCAP_LIBRARY,
  boneMapEntries: Object.keys(OD.animationRetargeter.BONE_MAP).length,
  props: { materials: Object.keys(OD.props.ENDORPHIN_MATERIALS),
    primitives: Object.keys(OD.props.PRIMITIVE_PALETTE),
    fluids: Object.keys(OD.props.FLUID_PRESETS) },
  euphoriaProfiles: Object.keys(OD.euphoriaBrain.EUPHORIA_PROFILES),
  euphoriaStates: Object.keys(OD.euphoriaBrain.EUPHORIA_STATE_META),
  assets: { motions: motions.length, motionFiles: motions, models },
  backends: ['Rapier (core/physics.js + character.js)', 'PhysX (core/physicsPhysx.js + characterPhysx.js)',
    'Jolt (core/physicsJolt.js + characterJolt.js)', 'MuJoCo (core/physicsMujoco.js + characterMujoco.js)'],
  exporters: ['exportBVH.exportToBVH/keyframesToBVH', 'exportGLB.exportSceneToGLB/exportArmatureToGLB',
    'exportGLTF.exportToGLTF', 'resampleFrames.resampleSimulationFrames'],
  parsers: ['endorphinParser (.nmc/.ens/.nme/.nma + zlib/trailer decompress)',
    'animationRetargeter (FBX/BVH/GLB clip -> 19-bone)', 'poseLibrary', 'videoToPhysics (GVHMR/FlowHMR sidecars)'],
  studio: 'index.html (4066 lines) + src/main.js (11942 lines): timeline/flow-graph/inspector/export dialog; timeline.js TimelineEngine is the bake engine wired here headless',
};
fs.writeFileSync(out('proof/inventory.json'), JSON.stringify(inventory, null, 1));
say(`inventory: ${srcFiles.length} src files, ${behaviorKeys.length} behaviour definitions, ` +
  `${categoryItems.length} category items, presets ${Object.keys(presets).join('/')}, ` +
  `${motions.length} motion clips, models ${models.join(',')}`);

// ---------- bake helper ----------
async function bakeScene(scene, totalFrames) {
  await OD.physics.initPhysics();
  const world = OD.physics.getWorld();
  const threeScene = new THREE.Scene();
  const chars = {};
  for (const [actorId, st] of Object.entries(scene.staging)) {
    const idx = actorId === 'actor-1' ? 0 : 1;
    chars[actorId] = new OD.character.BiomechanicalCharacter(world, threeScene, st.spawn, idx);
  }
  const tl = new OD.timeline.TimelineEngine(chars['actor-1'],
    new OD.behaviors.DMSBehaviorEngine(chars['actor-1']));
  tl.registerActor('actor-2', { id: 'actor-2', name: 'Actor 2 (Attacker)',
    character: chars['actor-2'], dmsEngine: new OD.behaviors.DMSBehaviorEngine(chars['actor-2']) });
  tl.totalFrames = totalFrames;
  for (const clip of Object.values(scene.clips)) tl.registerCustomAnimation(clip);
  const added = scene.layers.map((l) => tl.addLayer({ ...l }));
  const t0 = Date.now();
  for (let f = 0; f < totalFrames; f++) tl.stepSingleSimulationFrame(f, OD.physics.stepPhysics);
  const bakeMs = Date.now() - t0;
  const cache = tl.simulationCache;
  const pelvis = (f, a) => cache[f].actors[a].bodies.Pelvis.position;
  let minDist = 1e9, minFrame = -1;
  const handMin = { LeftHand: 1e9, RightHand: 1e9 };
  for (let f = 0; f < totalFrames; f++) {
    const a = pelvis(f, 'actor-1'), b = pelvis(f, 'actor-2');
    const d = Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
    if (d < minDist) { minDist = d; minFrame = f; }
    for (const h of ['LeftHand', 'RightHand']) {
      const hp = cache[f].actors['actor-2'].bodies[h].position;
      handMin[h] = Math.min(handMin[h], Math.hypot(hp[0] - a[0], hp[1] - a[1], hp[2] - a[2]));
    }
  }
  const triggers = added.filter((l) => l.isTriggered)
    .map((l) => ({ name: l.name, behavior: l.behavior || l.type, actorId: l.actorId,
      triggerType: l.triggerType, triggeredAtFrame: l.triggeredAtFrame }));
  const traj = [];
  for (let f = 0; f < totalFrames; f += 10) {
    const a = pelvis(f, 'actor-1'), b = pelvis(f, 'actor-2');
    traj.push({ f, defenderPelvis: a.map((v) => +v.toFixed(2)), attackerPelvis: b.map((v) => +v.toFixed(2)),
      pelvisDist: +Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]).toFixed(2),
      defenderHeadY: +cache[f].actors['actor-1'].bodies.Head.position[1].toFixed(2),
      attackerHeadY: +cache[f].actors['actor-2'].bodies.Head.position[1].toFixed(2) });
  }
  return { tl, chars, cache, summary: { frames: totalFrames, fps: 60, bakeMs,
    minPelvisDist: +minDist.toFixed(3), minPelvisFrame: minFrame,
    attackerHandToDefenderPelvisMin: { LeftHand: +handMin.LeftHand.toFixed(3), RightHand: +handMin.RightHand.toFixed(3) },
    triggers, traj,
    endDefenderPelvis: pelvis(totalFrames - 1, 'actor-1').map((v) => +v.toFixed(2)),
    endAttackerPelvis: pelvis(totalFrames - 1, 'actor-2').map((v) => +v.toFixed(2)) } };
}

// ---------- 2a. Headline wired scene: OUR run + guide layers ----------
// Approach motion = prototype spear run 1 (our running/targeting, physics
// created). Layer plan, contact, strength, IK targets = guide motion 938
// (Spear opp on Apron - labelled variant, not the plain named move).
const guide = await readJSON('/home/hatch/workspace/m-endorphin-phase2/guide/guide_spear-opp-on-apron_motion938.json');
const guideScene = guideToScene(THREE, SKELETON_TREE, guide, { totalFrames: 240 });
const proto = await readJSON('/home/hatch/workspace/m-endorphin/exports/spear-motion.json');
const run1 = proto.frames.filter((f) => f.run === 1 && f.t <= 1.25);
const half = 2.75;
const shiftX = (joints) => Object.fromEntries(
  Object.entries(joints).map(([k, p]) => [k, [p[0] + half, p[1], p[2]]]));
const headline = {
  staging: {
    'actor-1': { role: 'defender', spawn: { x: 0, y: 0.95, z: half }, facing: -1 },
    'actor-2': { role: 'attacker', spawn: { x: 0, y: 0.95, z: -half }, facing: 1 },
  },
  clips: {
    attacker: positionsToClip(THREE, SKELETON_TREE,
      run1.map((f) => ({ t: f.t, joints: shiftX(f.attacker) })),
      { id: 'proto-spear-attacker-approach', spawn: { x: 0, y: 0.95, z: -half }, facing: 1,
        source: 'prototype spear-motion.json run 1 (our running), t<=1.25s' }),
    defender: positionsToClip(THREE, SKELETON_TREE,
      run1.map((f) => ({ t: f.t, joints: shiftX(f.defender) })),
      { id: 'proto-spear-defender-approach', spawn: { x: 0, y: 0.95, z: half }, facing: -1,
        source: 'prototype spear-motion.json run 1 defender, t<=1.25s' }),
  },
  layers: guideScene.layers.map((l) => l.type === 'ANIMATION'
    ? { ...l, clipId: l.actorId === 'actor-2' ? 'proto-spear-attacker-approach' : 'proto-spear-defender-approach',
        endFrame: Math.round(1.25 * 60) }
    : l),
};
fs.writeFileSync(out('scenes/headline-scene.json'), JSON.stringify({
  staging: headline.staging, layers: headline.layers,
  clipFrames: { attacker: headline.clips.attacker.frames.length, defender: headline.clips.defender.frames.length },
  guide: { move_id: guide.move_id, file_given_name: guide.file_given_name, phases: guide.phases,
    contact: guide.contacts, strengthProfile: guide.strength_profile,
    ikHandTargetsAttacker: { hand_l: guide.ik_targets.attacker.hand_l.curve.length,
      hand_r: guide.ik_targets.attacker.hand_r.curve.length } },
}, null, 1));
const head = await bakeScene(headline, 240);
fs.writeFileSync(out('proof/headline-sim-summary.json'), JSON.stringify(head.summary, null, 1));
fs.writeFileSync(out('proof/headline-cache.json'), JSON.stringify(head.cache));
say(`headline bake: ${head.summary.bakeMs}ms minPelvis ${head.summary.minPelvisDist}m @F${head.summary.minPelvisFrame} ` +
  `hands ${JSON.stringify(head.summary.attackerHandToDefenderPelvisMin)} triggers ${JSON.stringify(head.summary.triggers)}`);
say(`headline end: defender ${head.summary.endDefenderPelvis} attacker ${head.summary.endAttackerPelvis}`);

// ---------- 2b. Pure guide scene bake (guide approach, 3.0 m staging) ----------
const g = await bakeScene(guideScene, 240);
fs.writeFileSync(out('proof/guide938-sim-summary.json'), JSON.stringify(g.summary, null, 1));
fs.writeFileSync(out('scenes/guide938-scene.json'), JSON.stringify({
  staging: guideScene.staging, layers: guideScene.layers,
  clipFrames: { attacker: guideScene.clips.attacker.frames.length, defender: guideScene.clips.defender.frames.length },
}, null, 1));
say(`guide938 bake: minPelvis ${g.summary.minPelvisDist}m @F${g.summary.minPelvisFrame} triggers ${JSON.stringify(g.summary.triggers)}`);

// ---------- 2c. Adapted stunt preset bake (tackle preset + our approach) ----------
const tacklePlan = director.parsePromptOffline(presetPrompts.tackle);
const adapted = adaptStuntPreset(tacklePlan,
  { attacker: 'proto-spear-attacker-approach', defender: 'proto-spear-defender-approach' }, 75);
const adaptedScene = { staging: headline.staging, clips: headline.clips, layers: adapted.layers };
const ad = await bakeScene(adaptedScene, 240);
fs.writeFileSync(out('proof/adapted-preset-summary.json'),
  JSON.stringify({ adapted: adapted.adapted, layers: adapted.layers, summary: ad.summary }, null, 1));
say(`adapted preset bake: minPelvis ${ad.summary.minPelvisDist}m @F${ad.summary.minPelvisFrame} triggers ${JSON.stringify(ad.summary.triggers)}`);

// ---------- 3. Exports through OpenDMS exporters ----------
// 3a. Headline wired bake -> BVH pair + armature GLB + scene GLB + GLTF
const exp = {};
exp.bvhDefender = OD.exportBVH.exportToBVH(head.cache, 60, { actorId: 'actor-1' });
exp.bvhAttacker = OD.exportBVH.exportToBVH(head.cache, 60, { actorId: 'actor-2' });
fs.writeFileSync(out('exports/wired-spear-defender_actor1_60fps.bvh'), exp.bvhDefender);
fs.writeFileSync(out('exports/wired-spear-attacker_actor2_60fps.bvh'), exp.bvhAttacker);
try {
  const arm = await OD.exportGLB.exportArmatureToGLB(head.cache, 60, { actorId: 'actor-2' });
  fs.writeFileSync(out('exports/wired-spear-attacker_armature_60fps.glb'), Buffer.from(arm));
  exp.armatureBytes = arm.byteLength ?? arm.length;
} catch (e) { exp.armatureError = String(e); }
try {
  const sceneGlb = await OD.exportGLB.exportSceneToGLB(head.chars['actor-1'], null, head.cache, 60,
    { actor2Character: head.chars['actor-2'] });
  fs.writeFileSync(out('exports/wired-spear-scene_60fps.glb'), Buffer.from(sceneGlb));
  exp.sceneGlbBytes = sceneGlb.byteLength ?? sceneGlb.length;
} catch (e) { exp.sceneGlbError = String(e); }
try {
  const gltf = await OD.exportGLTF.exportToGLTF(head.cache, {}); // Blob (binary GLB despite name)
  const buf = Buffer.from(await gltf.arrayBuffer());
  fs.writeFileSync(out('exports/wired-spear-scene_exportGLTF.glb'), buf);
  exp.gltfBytes = buf.length;
} catch (e) { exp.gltfError = String(e); }
// 3b. Our prototype motion (full run 1) -> OpenDMS BVH via recorded frames
function positionsToRecordedFrames(THREE, SKELETON_TREE, frames, actorKey, facing) {
  const clip = positionsToClip(THREE, SKELETON_TREE,
    frames.map((f) => ({ t: f.t, joints: f[actorKey] })),
    { spawn: { x: 0, y: 0.95, z: 0 }, facing, fps: 30 });
  // rebuild world bodies from clip local quaternions (FK over SKELETON_TREE)
  return clip.frames.map((cf) => {
    const bodies = {}; const worldQ = {};
    for (const [bone, def] of Object.entries(SKELETON_TREE)) {
      const lq = new THREE.Quaternion(...cf.localQuaternions[bone]);
      worldQ[bone] = def.parent ? worldQ[def.parent].clone().multiply(lq) : lq;
      bodies[bone] = { position: [0, 0, 0], rotation: [worldQ[bone].x, worldQ[bone].y, worldQ[bone].z, worldQ[bone].w] };
    }
    bodies.Pelvis.position = [cf.rootOffset[0], 0.95 + cf.rootOffset[1], cf.rootOffset[2]];
    return { bodies };
  });
}
const run1Full = proto.frames.filter((f) => f.run === 1);
for (const [actorKey, facing] of [['attacker', 1], ['defender', -1]]) {
  const rec = positionsToRecordedFrames(THREE, SKELETON_TREE, run1Full, actorKey, facing);
  const bvh = OD.exportBVH.exportToBVH(rec, 30, { sourceFps: 30, outputFps: 30 });
  fs.writeFileSync(out(`exports/prototype-spear-run1-${actorKey}_30fps.bvh`), bvh);
}
// 3c. Guide 938 full joint targets -> OpenDMS BVH pair
for (const [actorKey, facing] of [['attacker', 1], ['defender', -1]]) {
  const rec = positionsToRecordedFrames(THREE, SKELETON_TREE,
    guide.joint_targets.frames.map((f) => ({ t: f.t, [actorKey]: f[actorKey] })), actorKey, facing);
  const bvh = OD.exportBVH.exportToBVH(rec, 30, { sourceFps: 30, outputFps: 30 });
  fs.writeFileSync(out(`exports/guide938-${actorKey}_30fps.bvh`), bvh);
}
// 3d. Resample check (60 -> 30) on headline cache
const resampled = OD.resample.resampleSimulationFrames(head.cache, 60, 30);
exp.resample60to30 = { from: head.cache.length, to: resampled.length };
fs.writeFileSync(out('proof/export-summary.json'), JSON.stringify({...exp,bvhDefender:exp.bvhDefender.length,bvhAttacker:exp.bvhAttacker.length}, null, 1));
say(`exports: bvh ${exp.bvhDefender.length}/${exp.bvhAttacker.length} armature ${exp.armatureBytes||exp.armatureError} sceneGLB ${exp.sceneGlbBytes||exp.sceneGlbError} gltf ${exp.gltfBytes||exp.gltfError} resample ${JSON.stringify(exp.resample60to30)}`);

// ---------- 4. Endorphin parser on synthesized format samples ----------
// No real .ens/.nmc sample exists in the staged material (searched), so
// samples are built to the parser's own schema (hex floats, zlib payload,
// 20-byte trailer) and labelled synthetic. Real-file validation remains open.
const hexF = (v) => { const b = Buffer.alloc(4); b.writeFloatBE(v); return b.toString('hex'); };
const ensXml = `<Scene><BehaviourEvent behaviourName="Tackle" startTime="0.5" endTime="2.5" weight="1.1"/>` +
  `<BehaviourEvent behaviourName="Catch Fall" startTime="1.0" endTime="3.0" weight="0.9"/>` +
  `<ForceEvent bodyPart="UpperSpine" startTime="0.6" endTime="0.75" magnitude="65"/>` +
  `<ConstraintEvent bodyPart="LeftHand" startTime="0.7" endTime="2.0" type="Hold"/></Scene>`;
const nmcXml = `<Character name="SyntheticSample" buildVersion="2.7.1">` +
  `<MetaBody name="Pelvis"><CollisionSurface name="PelvisCol" material="Flesh">` +
  `<Geometry type="Capsule" bparam0="${hexF(0.12)}" bparam1="${hexF(0.10)}"/></CollisionSurface></MetaBody>` +
  `<SkeletalJoint name="Pelvis_to_LowerSpine" metaBody="LowerSpine">` +
  `<SoftLimits btwistSize="${hexF(0.5)}" bswing1Size="${hexF(0.6)}" bswing2Size="${hexF(0.4)}" ` +
  `btwistStiffness="${hexF(300)}" bswingStiffness="${hexF(280)}" btwistDamping="${hexF(35)}" bswingDamping="${hexF(30)}"/>` +
  `<HardLimits btwistSize="${hexF(0.7)}" bswing1Size="${hexF(0.8)}" bswing2Size="${hexF(0.6)}"/></SkeletalJoint></Character>`;
const nmeXml = `<Engine><WorldParams timeStepSize="0.008333333"/>` +
  `<Gravity bx="${hexF(0)}" by="${hexF(-9.81)}" bz="${hexF(0)}"/></Engine>`;
const nmaXml = `<Pose><Joint name="Pelvis" brx="${hexF(0.1)}" bry="${hexF(0.2)}" brz="${hexF(-0.05)}"/>` +
  `<Joint name="LeftUpperArm" rx="0.3" ry="0" rz="-1.1"/></Pose>`;
const trailer = Buffer.concat([Buffer.from([0, 0, 0, 0]),
  Buffer.from([0x72, 0xa0, 0x05, 0xa1, 0xc1, 0x9e, 0x8d, 0xe3, 0xcc, 0x94, 0x70, 0x05, 0xd5, 0xde, 0x53, 0x63])]);
const ensBin = Buffer.concat([zlib.deflateSync(Buffer.from(ensXml)), trailer]);
fs.writeFileSync(out('scenes/synthetic-sample.ens'), ensBin);
const EP = OD.endorphinParser.EndorphinParser;
const parserResult = {
  note: 'SYNTHETIC samples built to parser schema; no real Endorphin file in staged material',
  ensDecompressedMatches: EP.decompressFile(ensBin.buffer.slice(ensBin.byteOffset, ensBin.byteOffset + ensBin.byteLength)) === ensXml,
  ens: EP.parseSceneENS(ensXml), nmc: EP.parseCharacterNMC(nmcXml),
  nme: EP.parseEngineNME(nmeXml), nma: EP.parsePoseNMA(nmaXml),
  hexToFloat1: EP.hexToFloat('3f800000'),
};
// ENS behaviours -> timeline layers (parser output wired into scene format)
parserResult.ensAsLayers = parserResult.ens.behaviors.map((b) => ({
  type: 'BEHAVIOR', behavior: b.behavior, actorId: 'actor-2',
  startFrame: b.startFrame, endFrame: b.endFrame, intensity: b.intensity, name: `ENS: ${b.name}` }));
fs.writeFileSync(out('proof/endorphin-parser.json'), JSON.stringify(parserResult, null, 1));
say(`parser: ens decompress match=${parserResult.ensDecompressedMatches} ` +
  `behaviors=${JSON.stringify(parserResult.ens.behaviors)} nmc=${parserResult.nmc.characterName} ` +
  `nme gravity=${JSON.stringify(parserResult.nme.gravity)}`);

// ---------- 5. Physics backends probe (headless init + step) ----------
const backends = {};
async function probe(name, fn) {
  try { backends[name] = await fn(); }
  catch (e) { backends[name] = { ok: false, error: String(e).slice(0, 300) }; }
  say(`backend ${name}: ${JSON.stringify(backends[name]).slice(0, 220)}`);
}
await probe('rapier', async () => {
  await OD.physics.initPhysics(); OD.physics.stepPhysics(1 / 120);
  return { ok: true, note: 'default backend; headline/guide/preset bakes above ran on it' };
});
await probe('mujoco', async () => {
  const m = await import(path.join(OD_SRC, 'core/physicsMujoco.js'));
  const mjcf = m.buildHumanoidMJCF({ x: 0, y: 0, z: 0 });
  await m.initMujocoPhysics({ x: 0, y: 0, z: 0 });
  m.stepMujocoPhysics(1 / 120);
  return { ok: true, mjcfBytes: mjcf.length, note: 'init+1 step headless; character/timeline bake on MuJoCo not run' };
});
await probe('jolt', async () => {
  const m = await import(path.join(OD_SRC, 'core/physicsJolt.js'));
  await m.initJoltPhysics(); m.stepJoltPhysics(1 / 120);
  return { ok: true, note: 'init+1 step headless; character/timeline bake on Jolt not run' };
});
await probe('physx', async () => {
  const m = await import(path.join(OD_SRC, 'core/physicsPhysx.js'));
  await m.initPhysxPhysics(); m.stepPhysxPhysics(1 / 120);
  return { ok: true, note: 'init+1 step headless; character/timeline bake on PhysX not run' };
});
fs.writeFileSync(out('proof/backends.json'), JSON.stringify(backends, null, 1));

// ---------- 6. Pose library + retargeter + mixamo bridge surface ----------
const poseProbe = { poses: inventory.poseLibrary.length };
try {
  const pose = OD.poseLibrary.ENDORPHIN_POSES_LIBRARY[0];
  poseProbe.firstPose = pose;
  poseProbe.applyResult = OD.poseLibrary.applyPosePresetToCharacter(head.chars['actor-1'], pose.id, {});
} catch (e) { poseProbe.error = String(e).slice(0, 300); }
const retargetProbe = {
  boneMapSample: Object.entries(OD.animationRetargeter.BONE_MAP).slice(0, 5),
  resolveSample: OD.animationRetargeter.resolveBoneMapForSkeleton(
    ['mixamorig:Hips', 'mixamorig:Spine', 'mixamorig:LeftArm', 'mixamorig:RightUpLeg']),
  mixamoNormalize: ['mixamorig:LeftForeArm', 'Hips', 'LeftArm'].map((n) => [n, OD.mixamo.normalizeBoneName(n)]),
  mixamoResolve: ['mixamorig:LeftForeArm', 'Hips'].map((n) => [n, OD.mixamo.resolveBoneToSegment(n)]),
};
fs.writeFileSync(out('proof/pose-retarget-probe.json'),
  JSON.stringify({ poseProbe, retargetProbe }, null, 1));
say(`pose/retarget probe: ${JSON.stringify(poseProbe).slice(0, 200)}`);

// ---------- 7. Batch: every guide-bulk guide -> OpenDMS scene ----------
const guideDir = '/home/hatch/workspace/m-endorphin-phase3/guide-bulk/guides';
const batch = [];
for (const file of fs.readdirSync(guideDir).filter((f) => f.endsWith('.json')).sort()) {
  const gd = await readJSON(path.join(guideDir, file));
  const sc = guideToScene(THREE, SKELETON_TREE, gd, { totalFrames: 240 });
  batch.push({ file, move_id: gd.move_id, file_given_name: gd.file_given_name,
    stagingDist: +(sc.staging['actor-1'].spawn.z * 2).toFixed(2),
    approachFrames: sc.approachFrames, layers: sc.layers.length,
    clipFrames: sc.clips.attacker.frames.length });
  fs.writeFileSync(out(`scenes/${file.replace(/\.json$/, '')}.scene.json`),
    JSON.stringify({ staging: sc.staging, layers: sc.layers }, null, 1));
}
fs.writeFileSync(out('proof/guide-batch.json'), JSON.stringify(batch, null, 1));
say(`guide batch: ${batch.length} guides translated to scenes`);

// ---------- 8. Euphoria brain / history / sequencer / sensors surface ----------
const misc = {};
try {
  const brain = new OD.euphoriaBrain.EuphoriaBrain();
  misc.euphoriaBrain = { profiles: Object.keys(OD.euphoriaBrain.EUPHORIA_PROFILES),
    state: brain.state ?? brain.currentState ?? null,
    methods: Object.getOwnPropertyNames(Object.getPrototypeOf(brain)).filter((m) => m !== 'constructor') };
} catch (e) { misc.euphoriaBrain = { error: String(e).slice(0, 200) }; }
try {
  const hist = new OD.history.HistoryManager({ maxSteps: 5 });
  misc.historyMethods = Object.getOwnPropertyNames(Object.getPrototypeOf(hist)).filter((m) => m !== 'constructor');
  const seq = new OD.sequencer.SimulationSequencer();
  misc.sequencerMethods = Object.getOwnPropertyNames(Object.getPrototypeOf(seq)).filter((m) => m !== 'constructor');
  misc.sensors = { tiltAngle: head.chars['actor-1'].sensors?.tiltAngle ?? null,
    note: 'CharacterSensors live on every BiomechanicalCharacter; timeline triggers read them (impact/loss_of_balance)' };
  misc.dynamicBalance = { enabled: head.chars['actor-1'].balanceControlEnabled,
    note: 'DynamicBalanceController constructed per character; balance behaviour layers drive it' };
} catch (e) { misc.error = String(e).slice(0, 300); }
fs.writeFileSync(out('proof/misc-subsystems.json'), JSON.stringify(misc, null, 1));
say(`misc: ${JSON.stringify(misc).slice(0, 300)}`);

fs.writeFileSync(out('proof/run.log'), log.join('\n') + '\n');
say('DONE');
