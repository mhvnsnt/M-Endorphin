// M-Endorphin <-> OpenDMS wiring layer (phase 3, Lane F).
// Owner order 2026-12-15: pull in EVERYTHING from OpenDMS and wire it up,
// with OUR running / targeting / IK on top (OpenDMS tackle alone just threw
// ragdoll at ragdoll; OpenDMS contributes behaviours / studio / export).
//
// This module is the bridge, in plain terms:
//  1. positionsToClip()  - our 15-joint guide/prototype world positions ->
//     an OpenDMS custom-animation clip (19 bones, local quaternions +
//     rootOffset) that TimelineEngine.registerCustomAnimation() accepts.
//     This is how our running/approach drives OpenDMS bodies.
//  2. guideToScene()     - a guide JSON (phases, contacts, strength profile,
//     IK targets, alignment) -> an OpenDMS scene description: staging,
//     animation clips for the approach, and behaviour layers (tackle fired
//     by PROXIMITY once our approach has closed the gap, hitReaction on
//     impact, catchFall on loss of balance, reachHold arm wrap to the
//     guide's hand IK targets, grab coupling from the guide contact).
//  3. adaptStuntPreset() - an OpenDMS AI-stunt-director offline plan
//     (tackle / shove / trip presets) with our approach layer inserted and
//     the proximity trigger restored, so the preset can actually fire.
//
// OpenDMS source is imported, never copied. OD_SRC env var points at the
// vendored copy; default is the phase-3 patched copy (lane B fixes:
// tackle preset trigger + seek()). Coordinator repoints to vendor/opendms
// once the patch lands in the repo. License: OpenDMS MIT, preserved.
// No static node imports: pure functions below are browser-importable
// (playable lane). Node-only loading is dynamic inside loadOpenDMS/readJSON.

export const OD_ROOT = (typeof process !== 'undefined' && process.env?.OD_ROOT) ||
  '/home/hatch/workspace/m-endorphin-phase3/opendms-fixes/opendms';
export const OD_SRC = OD_ROOT + '/src';

export async function loadOpenDMS() {
  const THREE = await import(OD_ROOT + '/node_modules/three/build/three.module.js');
  const imp = (p) => import(OD_SRC + '/' + p);
  const [physics, character, behaviors, timeline, aiStuntDirector,
    exportBVH, exportGLB, exportGLTF, resample, endorphinParser,
    poseLibrary, animationRetargeter, mixamo, props, sensors,
    dynamicBalance, euphoriaBrain, history, sequencer, textToMotion] =
    await Promise.all([
      imp('core/physics.js'), imp('core/character.js'), imp('dms/behaviors.js'),
      imp('dms/timeline.js'), imp('dms/aiStuntDirector.js'),
      imp('export/exportBVH.js'), imp('export/exportGLB.js'),
      imp('export/exportGLTF.js'), imp('export/resampleFrames.js'),
      imp('parsers/endorphinParser.js'), imp('parsers/poseLibrary.js'),
      imp('parsers/animationRetargeter.js'), imp('core/mixamo.js'),
      imp('core/props.js'), imp('core/sensors.js'),
      imp('core/dynamicBalance.js'), imp('dms/euphoriaBrain.js'),
      imp('dms/history.js'), imp('dms/sequencer.js'),
      imp('dms/textToMotionClient.js'),
    ]);
  return { THREE, physics, character, behaviors, timeline, aiStuntDirector,
    exportBVH, exportGLB, exportGLTF, resample, endorphinParser,
    poseLibrary, animationRetargeter, mixamo, props, sensors,
    dynamicBalance, euphoriaBrain, history, sequencer, textToMotion };
}

// ---- 15-joint (ours) -> 19-bone (OpenDMS) position derivation ----
// Ours: pelvis chest head shL elL haL shR elR haR hipL kneeL footL hipR kneeR footR
// OpenDMS adds LowerSpine, Neck, Left/RightShoulder by interpolation.
const lerp = (a, b, t) => [a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t, a[2] + (b[2] - a[2]) * t];

export function expandJoints(j) {
  return {
    Pelvis: j.pelvis,
    LowerSpine: lerp(j.pelvis, j.chest, 0.45),
    UpperSpine: j.chest,
    Neck: lerp(j.chest, j.head, 0.55),
    Head: j.head,
    LeftShoulder: lerp(j.chest, j.shL, 0.35),
    LeftUpperArm: j.shL, LeftForearm: j.elL, LeftHand: j.haL,
    RightShoulder: lerp(j.chest, j.shR, 0.35),
    RightUpperArm: j.shR, RightForearm: j.elR, RightHand: j.haR,
    LeftThigh: j.hipL, LeftCalf: j.kneeL, LeftFoot: j.footL,
    RightThigh: j.hipR, RightCalf: j.kneeR, RightFoot: j.footR,
  };
}

// Child used to aim each bone (segment direction). End bones aim along
// their incoming segment (hand/foot/head keep their line).
const AIM_CHILD = {
  Pelvis: 'LowerSpine', LowerSpine: 'UpperSpine', UpperSpine: 'Neck',
  Neck: 'Head', Head: null,
  LeftShoulder: 'LeftUpperArm', LeftUpperArm: 'LeftForearm',
  LeftForearm: 'LeftHand', LeftHand: null,
  RightShoulder: 'RightUpperArm', RightUpperArm: 'RightForearm',
  RightForearm: 'RightHand', RightHand: null,
  LeftThigh: 'LeftCalf', LeftCalf: 'LeftFoot', LeftFoot: null,
  RightThigh: 'RightCalf', RightCalf: 'RightFoot', RightFoot: null,
};
const AIM_PARENT = {
  Head: 'Neck', LeftHand: 'LeftForearm', RightHand: 'RightForearm',
  LeftFoot: 'LeftCalf', RightFoot: 'RightCalf',
};

/**
 * Convert per-frame 15-joint world positions into an OpenDMS custom clip.
 * frames: [{t, joints:{pelvis:[x,y,z],...}}] in OUR space
 *   (x forward, y up, z right, metres).
 * opts.spawn: OpenDMS spawn {x,y,z}; the actor runs toward +Z in OpenDMS
 *   space, so our x -> world z, our z -> world x (a mirror across the
 *   run axis; stated plainly, poses are computed in world space so the
 *   mirror only swaps left/right appearance).
 * opts.facing: +1 attacker (runs +Z), -1 defender (faces -Z, mirrored x).
 * Bone world orientation = aim rest segment direction at the measured
 * segment direction, twist aligned to facing. Twist around the bone axis
 * is therefore approximate (guide positions carry no twist) - stated limit.
 * Output frames are resampled to opts.fps (default 60, OpenDMS timeline).
 */
export function positionsToClip(THREE, SKELETON_TREE, frames, opts = {}) {
  const fps = opts.fps ?? 60;
  const spawn = opts.spawn ?? { x: 0, y: 0.95, z: 0 };
  const facing = opts.facing ?? 1;
  const t0 = frames[0].t, t1 = frames[frames.length - 1].t;
  const n = Math.max(2, Math.round((t1 - t0) * fps) + 1);
  const toWorld = (p) => new THREE.Vector3(facing * p[2], p[1], p[0]);
  const sample = (t) => {
    let i = frames.findIndex((f) => f.t >= t);
    if (i <= 0) return frames[0].joints;
    if (i >= frames.length) return frames[frames.length - 1].joints;
    const a = frames[i - 1], b = frames[i];
    const u = (t - a.t) / Math.max(1e-6, b.t - a.t);
    const out = {};
    for (const k of Object.keys(a.joints)) out[k] = lerp(a.joints[k], b.joints[k], u);
    return out;
  };
  const clipFrames = [];
  for (let i = 0; i < n; i++) {
    const t = t0 + i / fps;
    const pos15 = sample(Math.min(t, t1));
    const pos = {};
    for (const [bone, p] of Object.entries(expandJoints(pos15))) pos[bone] = toWorld(p);
    // world quaternions by aiming
    const worldQ = {};
    for (const [bone, def] of Object.entries(SKELETON_TREE)) {
      const child = AIM_CHILD[bone];
      let dir;
      if (child) dir = pos[child].clone().sub(pos[bone]);
      else dir = pos[bone].clone().sub(pos[AIM_PARENT[bone]]);
      if (dir.lengthSq() < 1e-8) dir.set(0, 1, 0);
      dir.normalize();
      // rest segment direction: child offset, or own offset for end bones
      const rest = child
        ? new THREE.Vector3(...SKELETON_TREE[child].offset)
        : new THREE.Vector3(...def.offset);
      if (rest.lengthSq() < 1e-8) rest.set(0, 1, 0);
      rest.normalize();
      const q = new THREE.Quaternion().setFromUnitVectors(rest, dir);
      // twist: align bone-local +Z (character forward in rest) toward facing
      const fwd = new THREE.Vector3(0, 0, facing);
      const localZ = new THREE.Vector3(0, 0, 1).applyQuaternion(q);
      const proj = (v) => v.clone().sub(dir.clone().multiplyScalar(v.dot(dir)));
      const a = proj(localZ), b = proj(fwd);
      if (a.lengthSq() > 1e-6 && b.lengthSq() > 1e-6) {
        a.normalize(); b.normalize();
        const ang = Math.acos(THREE.MathUtils.clamp(a.dot(b), -1, 1));
        const sign = Math.sign(new THREE.Vector3().crossVectors(a, b).dot(dir)) || 1;
        const qt = new THREE.Quaternion().setFromAxisAngle(dir, sign * ang);
        q.premultiply(qt);
      }
      worldQ[bone] = q;
    }
    const localQuaternions = {};
    for (const [bone, def] of Object.entries(SKELETON_TREE)) {
      const q = def.parent
        ? worldQ[def.parent].clone().invert().multiply(worldQ[bone])
        : worldQ[bone];
      localQuaternions[bone] = [q.x, q.y, q.z, q.w];
    }
    const pelvis = pos.Pelvis;
    clipFrames.push({
      localQuaternions,
      // TimelineEngine.sampleRetargetedClip: rootPos=(dx, 0.95+dy, dz),
      // then applyForwardKinematics adds spawnOffset. So rootOffset is
      // world pelvis minus spawn, with y relative to 0.95.
      rootOffset: [pelvis.x - spawn.x, pelvis.y - 0.95, pelvis.z - spawn.z],
    });
  }
  return {
    id: opts.id || 'm-endorphin-clip',
    name: opts.name || 'M-Endorphin guide clip',
    fps, frames: clipFrames,
    avgRootSpeed: opts.avgRootSpeed ?? 3.5,
    source: opts.source || 'guide/prototype joint positions (15 -> 19 bones, aim-derived rotations, twist approximate)',
  };
}

/**
 * Guide JSON -> OpenDMS scene description (staging + clips + layers).
 * The guide owns: alignment/staging distance, phase timing, contact,
 * strength profile, hand IK targets. OpenDMS owns: bodies, behaviour
 * layers, grab coupling, reactive triggers, export. Our layer owns the
 * approach: the attacker animation clip (guide joint targets) closes the
 * distance so the tackle's PROXIMITY trigger - dead in the shipped preset
 * because nothing approached - actually fires.
 */
export function guideToScene(THREE, SKELETON_TREE, guide, opts = {}) {
  const fps = 60;
  const frames = guide.joint_targets.frames;
  const contactT = guide.timing_windows?.find((w) => w.kind === 'contact')?.t
    ?? guide.phases?.find((p) => p.name === 'contact')?.t0 ?? 0.45;
  const approachEndT = Math.min(contactT + 0.08, guide.duration_s);
  const dist = Math.hypot(...(guide.alignment?.relative_pos || [3, 0, 0]).filter((_, i) => i !== 1));
  const half = Math.max(1.2, dist / 2);
  const staging = {
    'actor-1': { role: 'defender', spawn: { x: 0, y: 0.95, z: half }, facing: -1 },
    'actor-2': { role: 'attacker', spawn: { x: 0, y: 0.95, z: -half }, facing: 1 },
  };
  // Guide positions are shared-space with attacker pelvis x~0 at t=0 and
  // defender at x~dist. Shift so attacker starts at -half, defender +half:
  // positionsToClip maps our x -> world z directly, so pre-shift x by -half
  // for both actors (shared space preserved).
  const shift = (joints) => Object.fromEntries(
    Object.entries(joints).map(([k, p]) => [k, [p[0] - half, p[1], p[2]]]));
  const stance = { pelvis:[dist,0.9,0], chest:[dist,1.35,0], head:[dist,1.65,0],
    shL:[dist,1.45,0.22], elL:[dist,1.15,0.3], haL:[dist,0.9,0.32],
    shR:[dist,1.45,-0.22], elR:[dist,1.15,-0.3], haR:[dist,0.9,-0.32],
    hipL:[dist,0.85,0.11], kneeL:[dist,0.45,0.12], footL:[dist,0.07,0.13],
    hipR:[dist,0.85,-0.11], kneeR:[dist,0.45,-0.12], footR:[dist,0.07,-0.13] };
  const singleActor = !frames[0].defender;
  const mkFrames = (actor) => frames
    .filter((f) => f.t <= approachEndT + 1e-6)
    .map((f) => ({ t: f.t, joints: shift(f[actor] || stance) }));
  const clips = {
    attacker: positionsToClip(THREE, SKELETON_TREE, mkFrames('attacker'),
      { id: `${guide.move_id}-attacker-approach`, spawn: staging['actor-2'].spawn, facing: 1 }),
    defender: positionsToClip(THREE, SKELETON_TREE, mkFrames('defender'),
      { id: `${guide.move_id}-defender-approach`, spawn: staging['actor-1'].spawn, facing: -1 }),
  };
  const approachFrames = Math.round(approachEndT * fps);
  const sp = guide.strength_profile || {};
  const contact = guide.contacts?.[0] || {};
  const total = opts.totalFrames ?? 240;
  const layers = [
    { type: 'ANIMATION', actorId: 'actor-2', clipId: clips.attacker.id, loop: false,
      name: `OUR approach (guide joint targets)`, startFrame: 0, endFrame: approachFrames, blendIn: 0, blendOut: 6 },
    { type: 'ANIMATION', actorId: 'actor-1', clipId: clips.defender.id, loop: false,
      name: `Defender guide pose`, startFrame: 0, endFrame: approachFrames, blendIn: 0, blendOut: 6 },
    // Tackle: proximity trigger, reachable ONLY because our approach closes
    // the gap (shipped preset staged 3.0 m with a 1.25 m trigger and no
    // approach - lane B PATCHES.md). Grab from the guide contact.
    { type: 'BEHAVIOR', behavior: 'tackle', actorId: 'actor-2',
      name: 'OpenDMS tackle (proximity, fired by our approach)',
      startFrame: 0, endFrame: total, durationFrames: 120,
      triggerType: 'proximity', triggerThreshold: 1.25, triggerTarget: 'actor-1',
      targetActorId: 'actor-1', targetBone: 'UpperSpine',
      grabTarget: 'actor-1', grabBodyPart: 'Pelvis', grabBreakForce: 520,
      intensity: 1.1, muscleStrength: sp.attacker?.contact ?? 0.55 },
    // Arm wrap: reachHold hands -> defender pelvis (guide hand IK targets
    // recorded in scene.ikTargets; OpenDMS reach is the actuator).
    { type: 'BEHAVIOR', behavior: 'reachHold', actorId: 'actor-2',
      name: 'Arm wrap reach (guide hand IK targets)',
      startFrame: 0, endFrame: total, durationFrames: 110,
      triggerType: 'proximity', triggerThreshold: 1.6, triggerTarget: 'actor-1',
      targetActorId: 'actor-1', targetBone: 'Pelvis', intensity: 1.0 },
    { type: 'BEHAVIOR', behavior: 'hitReaction', actorId: 'actor-1',
      name: 'Defender hit reaction (impact)', startFrame: 0, endFrame: total,
      durationFrames: 120, triggerType: 'impact', triggerThreshold: 30,
      intensity: 1.0, muscleStrength: sp.defender?.contact ?? 0.5 },
    { type: 'BEHAVIOR', behavior: 'catchFall', actorId: 'actor-1',
      name: 'Defender catch fall (loss of balance)', startFrame: 0, endFrame: total,
      durationFrames: 140, triggerType: 'loss_of_balance', triggerThreshold: 35,
      intensity: 1.0, muscleStrength: sp.defender?.impact_sell ?? 0.35 },
    { type: 'BEHAVIOR', behavior: 'catchFall', actorId: 'actor-2',
      name: 'Attacker catch fall', startFrame: 0, endFrame: total,
      durationFrames: 140, triggerType: 'loss_of_balance', triggerThreshold: 35,
      intensity: 0.9 },
  ];
  return {
    move_id: guide.move_id, file_given_name: guide.file_given_name,
    label: guide.label || null, staging, clips, layers,
    approachFrames, contactT, totalFrames: total,
    ikTargets: guide.ik_targets || null, contact, singleActor,
    phases: guide.phases, strengthProfile: sp,
  };
}

/**
 * Adapt an OpenDMS stunt-preset plan (AIStuntDirector.parsePromptOffline)
 * with our approach: insert approach animation layers and restore the
 * proximity trigger on the tackle layer (lane B changed the shipped preset
 * to frame-trigger because nothing approached; with our approach layer the
 * proximity trigger is the correct, reachable mechanism).
 */
export function adaptStuntPreset(plan, approachClipIds, approachFrames) {
  const layers = plan.layers.map((l) => ({ ...l })).filter((l) =>
    !(l.type === 'BEHAVIOR' && (!l.triggerType || l.triggerType === 'frame') &&
      l.behavior === 'idleStance' && l.startFrame < approachFrames));
  for (const l of layers) {
    if (l.type === 'BEHAVIOR' && (!l.triggerType || l.triggerType === 'frame') &&
        l.startFrame < approachFrames && l.behavior !== 'tackle') {
      l.endFrame += approachFrames - l.startFrame; l.startFrame = approachFrames;
    }
  }
  for (const l of layers) {
    if (l.behavior === 'tackle') {
      l.triggerType = 'proximity';
      l.triggerThreshold = 1.25;
      l.triggerTarget = 'actor-1';
      l.startFrame = 0;
      l.durationFrames = 120;
      l.name = (l.name || 'Tackle') + ' [adapted: proximity, fired by our approach]';
    }
  }
  layers.unshift(
    { type: 'ANIMATION', actorId: 'actor-2', clipId: approachClipIds.attacker, loop: false,
      name: 'OUR approach (inserted)', startFrame: 0, endFrame: approachFrames, blendIn: 0, blendOut: 6 },
    { type: 'ANIMATION', actorId: 'actor-1', clipId: approachClipIds.defender, loop: false,
      name: 'Defender guide pose (inserted)', startFrame: 0, endFrame: approachFrames, blendIn: 0, blendOut: 6 },
  );
  return { ...plan, layers, adapted: 'approach layers inserted; tackle proximity trigger restored (reachable via approach)' };
}

export async function readJSON(p) { const fs = await import('node:fs'); return JSON.parse(fs.readFileSync(p, 'utf8')); }
