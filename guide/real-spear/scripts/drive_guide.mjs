// Drive prototype active-ragdoll body with a real guide JSON.
// Usage: node scripts/drive_guide.mjs <guide.json> <out.json> [sidestepStartT]
// Run A clean; Run B defender sidestep +0.65 m (labelled test offset,
// whiff/interrupted variant, not source data).
import { readFileSync, writeFileSync } from 'node:fs';
import { Ragdoll, collideRagdolls, JOINTS } from '../prototype/src/ragdoll.js';

const guidePath = process.argv[2];
const outPath = process.argv[3];
const sidestepStart = parseFloat(process.argv[4] ?? '0.05');
const guide = JSON.parse(readFileSync(guidePath, 'utf8'));
const frames = guide.joint_targets.frames;
const DUR = guide.duration_s;
const GRAVITY = -12.5;

function guidePose(actor, t) {
  const f = Math.min(frames.length - 1, Math.max(0, t * 30));
  const i = Math.min(frames.length - 2, Math.floor(f));
  const a = f - i;
  const out = {};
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
function run(sidestep) {
  const atk = new Ragdoll(guidePose('attacker', 0), 1.4);
  const def = new Ragdoll(guidePose('defender', 0));
  fitProportions(atk); fitProportions(def);
  for (const [body, actor] of [[atk, 'attacker'], [def, 'defender']]) {
    const p0 = guidePose(actor, 0), p1 = guidePose(actor, 1 / 30);
    for (const j of JOINTS)
      body.prev[j] = body.p[j].map((v, k) => v - (p1[j][k] - p0[j][k]) / 8);
  }
  const out = [];
  let contacted = false, contactT = null, maxPen = 0;
  const dt = 1 / 60, sub = 4, h = dt / sub;
  const steps = Math.round(DUR / dt);
  for (let s = 0; s <= steps; s++) {
    const t = s * dt;
    const phase = phaseAt(t);
    const aT = guidePose('attacker', t);
    const dT = guidePose('defender', t);
    if (sidestep) {
      const k = 0.65 * smooth(sidestepStart, sidestepStart + 0.3, t);
      for (const j of JOINTS) dT[j][2] += k;
    }
    atk.targets = aT; def.targets = dT;
    let aScale = guide.strength_profile.attacker[phase];
    let dScale = guide.strength_profile.defender[phase];
    if (contacted) {
      const since = t - contactT;
      aScale *= 1 - 0.55 * smooth(0, 0.25, since);
      dScale *= 1 - 0.65 * smooth(0, 0.20, since);
    }
    for (const j of JOINTS) {
      atk.motorK[j] = (j === 'pelvis' || j === 'chest' ? 0.42 : 0.30) * aScale;
      def.motorK[j] = (j === 'pelvis' || j === 'chest' ? 0.36
        : j.startsWith('foot') ? 0.50 : 0.27) * dScale;
    }
    let deepest = 0;
    for (let i = 0; i < sub; i++) {
      atk.integrate(h, GRAVITY); def.integrate(h, GRAVITY);
      atk.applyMotors(h); def.applyMotors(h);
      for (let iter = 0; iter < 6; iter++) {
        atk.solveConstraints(); def.solveConstraints();
        const hit = collideRagdolls(atk, def, h, iter === 0);
        deepest = Math.max(deepest, hit.deepest);
        atk.collideGround(); def.collideGround();
      }
    }
    maxPen = Math.max(maxPen, deepest);
    if (!contacted && deepest > 0.008) {
      contacted = true; contactT = t;
    }
    if (s % 2 === 0) {
      const err = (body, target) => {
        let sum = 0;
        for (const j of JOINTS)
          sum += Math.hypot(...body.p[j].map((v, k) => v - target[j][k]));
        return sum / JOINTS.length;
      };
      const snap = (body) => Object.fromEntries(
        JOINTS.map((j) => [j, body.p[j].map((v) => +v.toFixed(4))]));
      out.push({
        t: +t.toFixed(3), phase, deepest: +deepest.toFixed(4),
        guide: { attacker: aT, defender: guidePose('defender', t) },
        physics: { attacker: snap(atk), defender: snap(def) },
        track_err_m: {
          attacker: +err(atk, aT).toFixed(4),
          defender: +err(def, dT).toFixed(4),
        },
      });
    }
  }
  return { sidestep: !!sidestep, contacted, contactT,
           maxPen: +maxPen.toFixed(4), frames: out };
}
const result = {
  guide: guide.file_given_name, move_id: guide.move_id,
  observed_label: guide.observed_label,
  source_clips: [guide.source.clip_attacker, guide.source.clip_defender],
  gravity: GRAVITY, runs: [run(false), run(true)],
};
writeFileSync(outPath, JSON.stringify(result));
for (const r of result.runs) {
  const errs = r.frames.map((f) => f.track_err_m.attacker);
  const derrs = r.frames.map((f) => f.track_err_m.defender);
  const at = (t) => r.frames.reduce((a, b) =>
    Math.abs(b.t - t) < Math.abs(a.t - t) ? b : a);
  console.log(JSON.stringify({
    guide: guide.file_given_name,
    run: r.sidestep ? 'B sidestep-whiff' : 'A clean',
    contacted: r.contacted, contactT: r.contactT, maxPen_m: r.maxPen,
    atk_err_mean_m: +(errs.reduce((a, b) => a + b, 0) / errs.length).toFixed(3),
    atk_err_max_m: Math.max(...errs),
    def_err_mean_m: +(derrs.reduce((a, b) => a + b, 0) / derrs.length).toFixed(3),
    def_pelvis_y_min_physics: Math.min(
      ...r.frames.map((f) => f.physics.defender.pelvis[1])),
    def_pelvis_at_end: at(DUR).physics.defender.pelvis,
    atk_pelvis_at_end: at(DUR).physics.attacker.pelvis,
    guide_def_pelvis_at_end: at(DUR).guide.defender.pelvis,
    guide_atk_pelvis_at_end: at(DUR).guide.attacker.pelvis,
  }));
}
