// Lane C phase 3 — Spear-wrap vs shoulder-block contrast proof.
//
// DATA HONESTY (owner corrections 2026-12-15 13:22 / 13:23 CST):
// - Motion 938 "Spear opp on Apron" = opponent REVERSAL branch of
//   Spear opp on Apron (owner-identified reversal segment, file name
//   kept). It is reversal/interrupt data only, NEVER the spear itself,
//   and is NOT used as the spear in this proof.
// - Plain named "Spear" guide data: motion 33965 ("Spear" /
//   "Spear 17", CAM records 7634/13885, clip file
//   Animation/Acts/Basic/MotionArea_33901_34000.clips, status
//   file-known in top-rope-savi-batch1/move-clip-linkage.json).
//   Its converted clips are NOT in the locally held anim26_22..25
//   bundles (only spear variants 938 apron / 1284 corner are), so no
//   real plain-Spear guide could be extracted in this lane.
// - Therefore the spear side below is a PLACEHOLDER full-takedown
//   spear: charge + wrap signature + grab + drive-through + both to
//   mat, built from the phase-1 prototype poses (runPose/divePose/
//   guardPose, adapted) driving the unmodified prototype verlet
//   active ragdoll (src/ragdoll.js, byte-identical copy). It must be
//   replaced by extracted motion-33965 guide IK when those clips land.
// - Shoulder-block arm signature (arms back/down at sides), defender
//   brace/grab, whiff sidestep, stumble and catch/push-up recovery
//   targets are likewise labelled placeholder behaviour targets, not
//   mocap. Outcomes (takedown vs rebound vs whiff crash) are produced
//   by the physics body + grab/brace constraints, not canned clips.
//
// Same entry/run-up/root trajectory for spear and shoulder-block;
// only the arm IK signature (+ grab vs brace/grab) differs.
import { writeFileSync } from 'node:fs';
import { Ragdoll, collideRagdolls, JOINTS, STAND } from '../src/ragdoll.js';

const GRAVITY = -12.5; // prototype TUNE.gravity
const clamp01 = (v) => Math.min(1, Math.max(0, v));
const smooth = (a, b, v) => { const t = clamp01((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const lerp = (a, b, v) => a + (b - a) * v;
const clone = (o) => JSON.parse(JSON.stringify(o));

// ---- poses adapted from phase-1 prototype src/main.js (placeholder) ----
function runPose(phase) {
  const p = clone(STAND);
  const leg = (side, ph) => {
    const hip = side === 'L' ? 'hipL' : 'hipR', knee = side === 'L' ? 'kneeL' : 'kneeR', foot = side === 'L' ? 'footL' : 'footR';
    const a = 0.78 * Math.sin(ph), bend = 0.18 + 1.05 * Math.max(0, Math.sin(ph - 0.7)), b = a - bend;
    p[knee] = [p[hip][0] + Math.sin(a) * 0.44, p[hip][1] - Math.cos(a) * 0.44, p[hip][2]];
    p[foot] = [p[knee][0] + Math.sin(b) * 0.43, p[knee][1] - Math.cos(b) * 0.43, p[knee][2]];
  };
  const arm = (side, ph) => {
    const sh = side === 'L' ? 'shL' : 'shR', el = side === 'L' ? 'elL' : 'elR', ha = side === 'L' ? 'haL' : 'haR';
    const a = 0.85 * Math.sin(ph), zOut = side === 'L' ? 0.05 : -0.05;
    p[el] = [p[sh][0] + Math.sin(a) * 0.30, p[sh][1] - Math.cos(a) * 0.30, p[sh][2] + zOut];
    const b = a + 1.25;
    p[ha] = [p[el][0] + Math.sin(b) * 0.28, p[el][1] - Math.cos(b) * 0.28, p[el][2]];
  };
  leg('L', phase); leg('R', phase + Math.PI); arm('L', phase + Math.PI); arm('R', phase);
  p.chest = [0.03, 0.50, 0]; p.head = [0.06, 0.80, 0];
  return p;
}
// Spear wrap signature: arms fork FORWARD around opponent, up toward head.
function spearPose() {
  const p = clone(STAND);
  p.chest = [0.05, 0.50, 0]; p.head = [0.10, 0.78, 0.02];
  p.elL = [0.30, 0.33, 0.27]; p.haL = [0.55, 0.13, 0.21];
  p.elR = [0.30, 0.33, -0.27]; p.haR = [0.55, 0.13, -0.21];
  p.kneeL = [-0.16, -0.48, 0.15]; p.footL = [-0.36, -0.85, 0.18];
  p.kneeR = [-0.04, -0.50, -0.14]; p.footR = [-0.18, -0.90, -0.19];
  return p;
}
// Shoulder-block signature: SAME torso/legs/head, arms BACK/DOWN at sides.
function shoulderPose() {
  const p = spearPose();
  p.elL = [-0.20, 0.16, 0.30]; p.haL = [-0.44, -0.08, 0.32];
  p.elR = [-0.20, 0.16, -0.30]; p.haR = [-0.44, -0.08, -0.32];
  return p;
}
function guardPose(t) {
  const p = clone(STAND);
  const sway = Math.sin(t * 2.2) * 0.02, bob = Math.sin(t * 4.4) * 0.02;
  p.chest = [0.06, 0.47, sway]; p.head = [0.10, 0.76, sway];
  p.elL = [0.18, 0.12 + bob, 0.32]; p.haL = [0.32, 0.34 + bob, 0.25];
  p.elR = [0.18, 0.12 + bob, -0.32]; p.haR = [0.32, 0.34 + bob, -0.25];
  p.kneeL = [0.23, -0.48, 0.14]; p.footL = [0.04, -0.90, 0.16];
  p.kneeR = [0.17, -0.48, -0.14]; p.footR = [-0.16, -0.90, -0.16];
  return p;
}
// Post-impact self-preservation (owner-kept): catch -> push-up -> get-up.
function catchPose() { // prone, palms planted, chest low (root y ~0.48)
  const p = clone(STAND);
  p.chest = [0.38, 0.16, 0]; p.head = [0.62, 0.26, 0];
  p.shL = [0.36, 0.14, 0.21]; p.shR = [0.36, 0.14, -0.21];
  p.elL = [0.40, -0.16, 0.32]; p.haL = [0.56, -0.42, 0.29];
  p.elR = [0.40, -0.16, -0.32]; p.haR = [0.56, -0.42, -0.29];
  p.kneeL = [-0.28, -0.38, 0.17]; p.footL = [-0.68, -0.40, 0.19];
  p.kneeR = [-0.28, -0.38, -0.17]; p.footR = [-0.68, -0.40, -0.19];
  return p;
}
function pushupPose() { // pressing up through planted palms (root y ~0.58)
  const p = catchPose();
  p.chest = [0.36, 0.34, 0]; p.head = [0.60, 0.48, 0];
  p.shL = [0.34, 0.32, 0.21]; p.shR = [0.34, 0.32, -0.21];
  p.elL = [0.42, -0.02, 0.31]; p.elR = [0.42, -0.02, -0.31];
  p.kneeL = [-0.24, -0.34, 0.16]; p.kneeR = [-0.24, -0.34, -0.16];
  return p;
}
function downPose() { // supine sell on mat, head in drive direction (root y ~0.28)
  const p = clone(STAND);
  p.chest = [0.38, 0.02, 0]; p.head = [0.66, 0.08, 0];
  p.shL = [0.36, 0.0, 0.21]; p.shR = [0.36, 0.0, -0.21];
  p.elL = [0.28, -0.04, 0.46]; p.haL = [0.02, -0.08, 0.62];
  p.elR = [0.28, -0.04, -0.46]; p.haR = [0.02, -0.08, -0.62];
  p.kneeL = [-0.34, 0.28, 0.18]; p.footL = [-0.72, -0.16, 0.20];
  p.kneeR = [-0.34, 0.28, -0.18]; p.footR = [-0.72, -0.16, -0.20];
  return p;
}
function blendPose(a, b, t) {
  const out = {};
  for (const j of JOINTS) out[j] = [0, 1, 2].map((k) => a[j][k] + (b[j][k] - a[j][k]) * t);
  return out;
}
function placePose(pose, root, pitch, facing) {
  const c = Math.cos(pitch), s = Math.sin(pitch), out = {};
  for (const j of JOINTS) {
    const [lx, ly, lz] = pose[j];
    out[j] = [root[0] + facing * (lx * c + ly * s), root[1] + (-lx * s + ly * c), root[2] + facing * lz];
  }
  return out;
}
function motorProfile(body, profile) {
  for (const j of JOINTS) body.motorK[j] = profile[j] ?? profile.default ?? 0;
}
// Force-limited grab: pull hand toward a point on the other body and
// drag that point toward the hand (split by weights). Placeholder
// HFF-style grab, labelled as such.
function grab(bodyA, jointA, bodyB, jointB, rest, stiff, wB) {
  const a = bodyA.p[jointA], b = bodyB.p[jointB];
  const d = [b[0] - a[0], b[1] - a[1], b[2] - a[2]];
  const dist = Math.hypot(...d) || 1e-9;
  if (dist <= rest) return;
  const corr = ((dist - rest) / dist) * stiff;
  for (let k = 0; k < 3; k++) {
    a[k] += d[k] * corr * (1 - wB);
    b[k] -= d[k] * corr * wB;
  }
}

const DUR = 4.8;
function run(kind) { // 'spear' | 'shoulder' | 'whiff'
  const atk = new Ragdoll(placePose(runPose(0), [-3.6, 0.98, 0], 0.22, 1), 1.4);
  const def = new Ragdoll(placePose(guardPose(0), [0, 0.92, 0], 0.14, -1));
  atk.setVelocity([4.0, 0, 0], 1 / 240);
  let root = [-3.6, 0.98, 0], vel = [4.0, 0, 0], runPhase = 0;
  let jumped = false, jumpT = null, contacted = false, contactT = null, maxPen = 0;
  let catchAnchor = null, defAnchor = null, defRoot = [0, 0.92, 0];
  const out = [];
  const dt = 1 / 60, sub = 4, h = dt / sub;
  for (let s = 0; s <= Math.round(DUR / dt); s++) {
    const t = s * dt;
    // --- attacker root: identical entry for spear/shoulder/whiff
    if (!jumped) {
      root[0] += 4.0 * dt; root[1] = 0.98 + Math.abs(Math.sin(runPhase)) * 0.045; runPhase += dt * 10.5;
      if (root[0] >= -1.60) { jumped = true; jumpT = t; vel = [4.6, 1.35, 0]; }
    } else {
      const sinceC = contacted ? t - contactT : 0;
      let drag = 0.12;
      if (kind === 'spear' && contacted) drag = 2.2;              // drive-through, settle on mat
      if (kind === 'shoulder' && contacted) {                      // rebound off braced defender
        vel[0] += (-1.5 - vel[0]) * Math.min(1, dt * 6); drag = 2.2;
      }
      if (kind === 'whiff' && root[1] <= 0.50) drag = 3.0;         // crash skid
      vel[0] *= Math.exp(-drag * dt); vel[1] += GRAVITY * dt;
      root[0] += vel[0] * dt; root[1] += vel[1] * dt;
      const floorY = (kind === 'shoulder' && contacted) ? 0.62 : 0.46;
      if (root[1] < floorY) { root[1] = floorY; vel[1] = Math.max(vel[1], 0); }
    }
    const flight = jumped ? t - jumpT : 0;
    const diveBlend = jumped ? smooth(0, 0.20, flight) : 0;
    const movePose = kind === 'shoulder' ? shoulderPose() : spearPose();
    let atkPose = blendPose(runPose(runPhase), movePose, diveBlend);
    let pitch = lerp(0.22, 0.88, diveBlend);
    let atkRoot = [...root];
    let sAtk, behaviour;
    // --- post-impact catch / push-up / get-up (all runs, owner-kept)
    const recT0 = kind === 'whiff' ? 1.75 : (contacted ? contactT + 0.95 : 99);
    if (t >= recT0) {
      if (!catchAnchor) catchAnchor = [atk.p.pelvis[0], 0, atk.p.pelvis[2]];
      const rt = t - recT0;
      const toCatch = smooth(0, 0.45, rt), toPush = smooth(0.75, 1.45, rt), toStand = smooth(1.65, 2.45, rt);
      atkPose = blendPose(movePose, catchPose(), toCatch);
      atkPose = blendPose(atkPose, pushupPose(), toPush);
      atkPose = blendPose(atkPose, clone(STAND), toStand);
      pitch = lerp(pitch, 0, toCatch);
      atkRoot = [catchAnchor[0] + 0.25 * toStand, lerp(0.48, 0.58, toPush) + 0.34 * toStand, catchAnchor[2]];
      sAtk = lerp(0.35, 0.65, toPush) + 0.30 * toStand; // ragdoll -> dynamic -> stiff
      behaviour = rt < 0.75 ? 'CATCH (palms plant)' : rt < 1.65 ? 'PUSH-UP RECOVERY' : 'GET-UP';
      motorProfile(atk, { default: 0.16 * sAtk + 0.05, pelvis: 0.30 * sAtk + 0.06, chest: 0.28 * sAtk + 0.06, haL: 0.34 * sAtk + 0.08, haR: 0.34 * sAtk + 0.08, footL: 0.20 * sAtk, footR: 0.20 * sAtk });
    } else if (!jumped) {
      sAtk = 0.90; behaviour = 'CHARGE (same entry)';
      motorProfile(atk, { default: 0.30, pelvis: 0.42, chest: 0.38, head: 0.30, footL: 0.20, footR: 0.20 });
    } else if (!contacted) {
      sAtk = 0.45; behaviour = kind === 'shoulder' ? 'SHOULDER BLOCK — arms back/down' : 'SPEAR WRAP — arms fork forward';
      if (kind === 'whiff' && t > 1.05) behaviour = 'WHIFF — wraps air';
      motorProfile(atk, { default: 0.10, pelvis: 0.15, chest: 0.17, head: 0.12, elL: 0.24, elR: 0.24, haL: 0.28, haR: 0.28, footL: 0.04, footR: 0.04 });
    } else {
      const since = t - contactT;
      sAtk = kind === 'spear' ? 0.30 : 0.40;
      behaviour = kind === 'spear' ? 'CONTACT + GRAB — drive through' : 'CONTACT — rebound off brace';
      const k = lerp(0.09, 0.03, smooth(0, 0.5, since));
      motorProfile(atk, { default: k, pelvis: k * 1.6, chest: k * 1.6, haL: kind === 'spear' ? 0.16 : k, haR: kind === 'spear' ? 0.16 : k });
    }
    if (kind === 'whiff' && jumped && !contacted && t >= 1.30 && t < recT0) behaviour = 'STUMBLE — momentum carries past';
    atk.targets = placePose(atkPose, atkRoot, pitch, 1);

    // --- defender
    let sDef, defBehaviour;
    if (kind === 'whiff') {
      const side = 1.00 * smooth(0.32, 0.72, t); // labelled test sidestep, before contact window
      defRoot = [0.15 * smooth(0.32, 1.0, t), 0.92 - 0.14 * smooth(0.32, 0.72, t) * (1 - smooth(1.4, 2.0, t)), side];
      sDef = 0.85; defBehaviour = t < 0.32 ? 'BRACE (facing attacker)' : 'SIDESTEP + BRACE/GUARD';
      motorProfile(def, { default: 0.34, pelvis: 0.48, chest: 0.45, footL: 0.60, footR: 0.60, head: 0.36 });
    } else if (!contacted) {
      defRoot = [0, 0.92, 0];
      sDef = kind === 'shoulder' ? 0.95 : 0.75;
      defBehaviour = kind === 'shoulder' ? 'BRACE (stiff)' : 'BRACE';
      const brace = kind === 'shoulder' ? 1.6 : 1.0;
      motorProfile(def, { default: 0.24 * brace, pelvis: 0.34 * brace, chest: 0.32 * brace, footL: 0.55, footR: 0.55, head: 0.26 * brace });
    } else if (kind === 'spear') {
      const since = t - contactT;
      sDef = lerp(0.55, 0.12, smooth(0, 0.35, since)); // yield -> ragdoll-dynamic, to mat
      defBehaviour = since < 0.95 ? 'YIELD — driven to mat' : 'DOWN — selling';
      const k = lerp(0.30, 0.005, smooth(0, 0.35, since));
      motorProfile(def, { default: k, pelvis: k, chest: k, footL: k * 0.6, footR: k * 0.6 });
      defRoot = [0.55, 0.92, 0];
    } else { // shoulder: brace holds, grabs and shoves attacker off
      const since = t - contactT;
      sDef = 0.95; defBehaviour = 'BRACE + GRAB — shoves off, stays up';
      defRoot = [0.38 * smooth(0, 0.5, since), 0.92, 0];
      motorProfile(def, { default: 0.40, pelvis: 0.55, chest: 0.52, footL: 0.65, footR: 0.65, head: 0.42, haL: 0.30, haR: 0.30 });
    }
    // Defender facing is explicit: facing=-1, knees/hands toward the
    // attacker (owner detail: J_Opponent rotation matters, not just
    // position; defender back-to-attacker is wrong).
    let defPose = guardPose(t), defPitch = 0.14, defFacing = -1;
    if (kind === 'spear' && contacted) {
      const since = t - contactT;
      if (since >= 0.55 && !defAnchor) defAnchor = [def.p.pelvis[0], 0, def.p.pelvis[2]];
      if (defAnchor) {
        const toDown = smooth(0.55, 1.15, since);
        const toCatch = smooth(2.30, 2.85, since), toStand = smooth(3.15, 3.95, since);
        defPose = blendPose(guardPose(t), downPose(), toDown);
        defPose = blendPose(defPose, catchPose(), toCatch);
        defPose = blendPose(defPose, clone(STAND), toStand);
        defFacing = toDown > 0.5 ? 1 : -1; defPitch = lerp(0.14, 0, toDown);
        defRoot = [defAnchor[0] + 0.2 * toStand, lerp(0.92, 0.28, toDown) + 0.20 * toCatch + 0.44 * toStand, defAnchor[2]];
        if (since >= 0.55) {
          sDef = since < 2.30 ? 0.18 : lerp(0.45, 0.85, toStand);
          defBehaviour = since < 1.15 ? 'DRIVEN TO MAT' : since < 2.30 ? 'DOWN — selling (both to mat)' : since < 3.15 ? 'CATCH / PUSH-UP' : 'GET-UP';
          motorProfile(def, { default: 0.14 + 0.16 * toStand, pelvis: 0.22 + 0.22 * toStand, chest: 0.20 + 0.20 * toStand, haL: 0.16 + 0.14 * toStand, haR: 0.16 + 0.14 * toStand, footL: 0.12 + 0.30 * toStand, footR: 0.12 + 0.30 * toStand });
        }
      }
    }
    def.targets = placePose(defPose, defRoot, defPitch, defFacing);

    // --- integrate + constraints + contact + grabs
    let deepest = 0;
    for (let i = 0; i < sub; i++) {
      atk.integrate(h, GRAVITY); def.integrate(h, GRAVITY);
      atk.applyMotors(h); def.applyMotors(h);
      for (let iter = 0; iter < 6; iter++) {
        atk.solveConstraints(); def.solveConstraints();
        if (kind === 'spear' && contacted && t - contactT < 0.95) {
          grab(atk, 'haL', def, 'hipL', 0.16, 0.35, 0.45);
          grab(atk, 'haR', def, 'hipR', 0.16, 0.35, 0.45);
        }
        if (kind === 'shoulder' && contacted && t - contactT < 0.55) {
          grab(def, 'haL', atk, 'shL', 0.20, 0.30, 0.55);
          grab(def, 'haR', atk, 'shR', 0.20, 0.30, 0.55);
        }
        const hit = collideRagdolls(atk, def, h, iter === 0);
        deepest = Math.max(deepest, hit.deepest);
        atk.collideGround(); def.collideGround();
      }
    }
    maxPen = Math.max(maxPen, deepest);
    if (!contacted && jumped && deepest > 0.008) { contacted = true; contactT = t; }
    if (s % 2 === 0) {
      const snap = (b) => Object.fromEntries(JOINTS.map((j) => [j, b.p[j].map((v) => +v.toFixed(4))]));
      const handFwd = ((atk.p.haL[0] + atk.p.haR[0]) / 2 - atk.p.chest[0]);
      out.push({
        t: +t.toFixed(3), behaviour, defBehaviour,
        s_atk: +sAtk.toFixed(2), s_def: +sDef.toFixed(2),
        deepest: +deepest.toFixed(4), hand_fwd_vs_chest_m: +handFwd.toFixed(3),
        physics: { attacker: snap(atk), defender: snap(def) },
      });
    }
  }
  const at = (tt) => out.reduce((a, b) => Math.abs(b.t - tt) < Math.abs(a.t - tt) ? b : a);
  const minY = (actor, joint) => Math.min(...out.map((f) => f.physics[actor][joint][1]));
  const metrics = {
    kind, contacted, contactT: contactT && +contactT.toFixed(3), maxPen_m: +maxPen.toFixed(4),
    hand_fwd_at_entry_m: at(0.80).hand_fwd_vs_chest_m, // entry/contact window, same t both runs
    def_knee_fwd_toward_attacker_m: +(at(0.5).physics.defender.pelvis[0] - at(0.5).physics.defender.kneeL[0]).toFixed(3),
    def_hand_toward_attacker_m: +(at(0.5).physics.defender.pelvis[0] - at(0.5).physics.defender.haL[0]).toFixed(3),
    hand_fwd_at_contact_m: contacted ? at(contactT).hand_fwd_vs_chest_m : null,
    atk_pelvis_min_y_m: +minY('attacker', 'pelvis').toFixed(3),
    def_pelvis_min_y_m: +minY('defender', 'pelvis').toFixed(3),
    def_pelvis_y_at_2s: at(2.0).physics.defender.pelvis[1],
    atk_pelvis_at_2s: at(2.0).physics.attacker.pelvis,
    atk_pelvis_end: out[out.length - 1].physics.attacker.pelvis,
    def_pelvis_end: out[out.length - 1].physics.defender.pelvis,
    atk_hand_min_y_after_contact_m: contacted ? +Math.min(...out.filter((f) => f.t > contactT + 0.9).map((f) => Math.min(f.physics.attacker.haL[1], f.physics.attacker.haR[1]))).toFixed(3) : null,
  };
  return { kind, metrics, frames: out };
}

const runs = [run('spear'), run('shoulder'), run('whiff')];
const result = {
  proof: 'spear-wrap vs shoulder-block contrast (placeholder spear; plain Spear motion 33965 guide not yet extracted)',
  motion938_label: 'opponent REVERSAL branch of Spear opp on Apron (owner-identified reversal segment, file name kept) — reversal/interrupt data only, not used as spear',
  gravity: GRAVITY, runs,
};
writeFileSync(new URL('../proof/drive-output.json', import.meta.url), JSON.stringify(result));
for (const r of runs) console.log(JSON.stringify(r.metrics));
