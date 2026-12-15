// Five-repeat variation test + grab constraint, plain named Spear 4
// (motion 42596, Lane E guide, facing corrected). Same setup each run;
// varied entry speed / entry angle / stiffness. Run 6 = grab ON
// (attacker hands lock/wrap defender pelvis at measured contact).
// Physics: prototype verlet ragdoll (copy in ../prototype/ragdoll.js).
import { readFileSync, writeFileSync } from 'node:fs';
import { Ragdoll, collideRagdolls, JOINTS } from '../prototype/ragdoll.js';

const guide = JSON.parse(readFileSync(new URL(
  '../../real-spear/guide_spear-4_motion42596.json', import.meta.url), 'utf8'));
const frames = guide.joint_targets.frames;
const DUR = guide.duration_s;
const GRAVITY = -12.5;
const CONTACT_T = guide.contacts[0].measured_closest.frame / 60;

function guidePose(actor, t) {
  const f = Math.min(frames.length - 1, Math.max(0, t * 30));
  const i = Math.min(frames.length - 2, Math.floor(f));
  const a = f - i, out = {};
  for (const j of JOINTS) {
    const p = frames[i][actor][j], q = frames[i + 1][actor][j];
    out[j] = [p[0] + (q[0] - p[0]) * a, p[1] + (q[1] - p[1]) * a,
              p[2] + (q[2] - p[2]) * a];
  }
  return out;
}
function phaseAt(t) {
  for (const ph of guide.phases) if (t >= ph.t0 && t < ph.t1) return ph.name;
  return 'recovery';
}
const smooth = (a, b, v) => {
  const t = Math.min(1, Math.max(0, (v - a) / (b - a)));
  return t * t * (3 - 2 * t);
};
function fitProportions(body) {
  for (const c of body.constraints) {
    const ds = frames.map((f) => {
      const a = f.attacker[c.a], b = f.attacker[c.b];
      return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
    }).sort((x, y) => x - y);
    c.rest = ds[Math.floor(ds.length / 2)];
  }
}
// Rotate attacker pose about defender start pelvis (vertical axis).
const defStart = guidePose('defender', 0).pelvis;
function rotatePose(pose, deg) {
  if (!deg) return pose;
  const th = deg * Math.PI / 180, c = Math.cos(th), s = Math.sin(th);
  const out = {};
  for (const j of JOINTS) {
    const p = pose[j], dx = p[0] - defStart[0], dz = p[2] - defStart[2];
    out[j] = [defStart[0] + c * dx - s * dz, p[1],
              defStart[2] + s * dx + c * dz];
  }
  return out;
}

function run(cfg) {
  const atkPose = (t) => rotatePose(
    guidePose('attacker', Math.min(DUR, t * cfg.speed)), cfg.angleDeg);
  const defPose = (t) => guidePose('defender', t);
  const atk = new Ragdoll(atkPose(0), 1.4);
  const def = new Ragdoll(defPose(0));
  fitProportions(atk); fitProportions(def);
  for (const [body, poseFn] of [[atk, atkPose], [def, defPose]]) {
    const p0 = poseFn(0), p1 = poseFn(1 / 30);
    for (const j of JOINTS)
      body.prev[j] = body.p[j].map((v, k) => v - (p1[j][k] - p0[j][k]) / 8);
  }
  const out = [];
  let contacted = false, contactT = null, contactPoint = null, maxPen = 0;
  let grab = null; // {tAttach, offsets:{haL,haR}, broken, maxStretch, dists:[]}
  const dt = 1 / 60, sub = 4, h = dt / sub;
  const steps = Math.round(DUR / dt);
  const defPelvis0 = [...def.p.pelvis];
  let defAt15 = null;
  for (let s = 0; s <= steps; s++) {
    const t = s * dt;
    const phase = phaseAt(t);
    const aT = atkPose(t), dT = defPose(t);
    atk.targets = aT; def.targets = dT;
    let aScale = guide.strength_profile.attacker[phase] * cfg.stiffness;
    let dScale = guide.strength_profile.defender[phase] * cfg.stiffness;
    if (contacted) {
      // Physics owns the sell: guide becomes a weak bias after contact
      // so entry speed/angle/stiffness produce different outcomes.
      // Attacker guide ramps back for recovery after 1.2 s.
      const since = t - contactT;
      aScale *= (1 - 0.75 * smooth(0, 0.2, since))
        + 0.75 * smooth(1.2, 1.8, since);
      dScale *= 1 - 0.88 * smooth(0, 0.15, since);
    }
    for (const j of JOINTS) {
      atk.motorK[j] = (j === 'pelvis' || j === 'chest' ? 0.42 : 0.30) * aScale;
      def.motorK[j] = (j === 'pelvis' || j === 'chest' ? 0.36
        : j.startsWith('foot') ? 0.50 : 0.27) * dScale;
    }
    // Grab attach at measured guide contact time (hands wrap pelvis).
    if (cfg.grab && !grab && t >= CONTACT_T) {
      grab = { tAttach: t, broken: false, maxStretch: 0, dists: [],
        offsets: {
          haL: atk.p.haL.map((v, k) => v - def.p.pelvis[k]),
          haR: atk.p.haR.map((v, k) => v - def.p.pelvis[k]),
        } };
    }
    let deepest = 0, deepestPoint = null;
    for (let i = 0; i < sub; i++) {
      atk.integrate(h, GRAVITY); def.integrate(h, GRAVITY);
      atk.applyMotors(h); def.applyMotors(h);
      for (let iter = 0; iter < 6; iter++) {
        atk.solveConstraints(); def.solveConstraints();
        const hit = collideRagdolls(atk, def, h, iter === 0);
        if (hit.deepest > deepest) {
          deepest = hit.deepest; deepestPoint = hit.contactPoint;
        }
        // Grab constraint: hands hold captured offset from defender
        // pelvis, force-limited (stiffness 0.5), break stretch >0.35m.
        if (grab && !grab.broken && t < CONTACT_T + 1.0) {
          for (const hand of ['haL', 'haR']) {
            const target = def.p.pelvis.map((v, k) => v + grab.offsets[hand][k]);
            const d = target.map((v, k) => v - atk.p[hand][k]);
            const dist = Math.hypot(...d);
            grab.maxStretch = Math.max(grab.maxStretch, dist);
            if (dist > 0.35) { grab.broken = true; grab.tBreak = t; break; }
            const k = 0.5;
            for (let a = 0; a < 3; a++) {
              atk.p[hand][a] += d[a] * k * 0.7;
              def.p.pelvis[a] -= d[a] * k * 0.3;
            }
          }
        }
        atk.collideGround(); def.collideGround();
      }
    }
    maxPen = Math.max(maxPen, deepest);
    if (!contacted && deepest > 0.008) {
      contacted = true; contactT = t; contactPoint = deepestPoint;
    }
    if (grab && !grab.broken && t >= CONTACT_T && t < CONTACT_T + 1.0 && s % 2 === 0) {
      grab.dists.push(Math.hypot(
        ...atk.p.haL.map((v, k) => v - def.p.pelvis[k])));
    }
    if (Math.abs(t - 1.5) < dt / 2) defAt15 = [...def.p.pelvis];
    if (s % 2 === 0) {
      const snap = (body) => Object.fromEntries(
        JOINTS.map((j) => [j, body.p[j].map((v) => +v.toFixed(4))]));
      out.push({ t: +t.toFixed(3), phase, deepest: +deepest.toFixed(4),
        grab_active: !!(grab && !grab.broken && t >= CONTACT_T && t < CONTACT_T + 1.0),
        guide: { attacker: aT, defender: dT },
        physics: { attacker: snap(atk), defender: snap(def) } });
    }
  }
  const defEnd = def.p.pelvis, atkEnd = atk.p.pelvis;
  const disp = defEnd.map((v, k) => v - defPelvis0[k]);
  const disp15 = defAt15 ? defAt15.map((v, k) => v - defPelvis0[k]) : null;
  const fallAngle = Math.atan2(disp[2], disp[0]) * 180 / Math.PI;
  return {
    cfg, contacted, contact_t: contactT,
    contact_point: contactPoint && contactPoint.map((v) => +v.toFixed(3)),
    max_pen_m: +maxPen.toFixed(4),
    defender_pelvis_start: defPelvis0.map((v) => +v.toFixed(3)),
    defender_displacement_end_m: disp.map((v) => +v.toFixed(3)),
    defender_displacement_1p5s_m: disp15 && disp15.map((v) => +v.toFixed(3)),
    defender_fall_direction_deg_from_forward: +fallAngle.toFixed(1),
    defender_pelvis_end: defEnd.map((v) => +v.toFixed(3)),
    attacker_pelvis_end: atkEnd.map((v) => +v.toFixed(3)),
    grab: grab && {
      t_attach: grab.tAttach, broken: grab.broken,
      t_break: grab.tBreak ?? null,
      max_stretch_m: +grab.maxStretch.toFixed(3),
      handL_to_def_pelvis_dist_mean_m: grab.dists.length
        ? +(grab.dists.reduce((a, b) => a + b, 0) / grab.dists.length).toFixed(3)
        : null,
      handL_to_def_pelvis_dist_max_m: grab.dists.length
        ? +Math.max(...grab.dists).toFixed(3) : null,
      offsets_at_attach: grab.offsets,
    },
    frames: out,
  };
}

const runs = [
  { name: 'R1 baseline speed1.0 angle0 stiff1.0', speed: 1.0, angleDeg: 0, stiffness: 1.0, grab: false },
  { name: 'R2 entry speed x1.5', speed: 1.5, angleDeg: 0, stiffness: 1.0, grab: false },
  { name: 'R3 entry speed x0.6', speed: 0.6, angleDeg: 0, stiffness: 1.0, grab: false },
  { name: 'R4 entry angle +20deg', speed: 1.0, angleDeg: 20, stiffness: 1.0, grab: false },
  { name: 'R5 stiffness x0.25 (ragdoll-dynamic)', speed: 1.0, angleDeg: 0, stiffness: 0.25, grab: false },
  { name: 'R6 GRAB hands wrap defender pelvis at contact', speed: 1.0, angleDeg: 0, stiffness: 1.0, grab: true },
].map(run);

const result = {
  guide: guide.file_given_name, move_id: guide.move_id,
  label: guide.observed_label,
  source_clips: [guide.source.clip_attacker, guide.source.clip_defender],
  guide_contact_t: CONTACT_T, gravity: GRAVITY, runs,
};
writeFileSync(new URL('../proof/variation-output.json', import.meta.url),
  JSON.stringify(result));
for (const r of runs) {
  const { frames, ...summary } = r;
  console.log(JSON.stringify(summary));
}
