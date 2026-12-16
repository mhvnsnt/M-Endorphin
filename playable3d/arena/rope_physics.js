// rope_physics.js — GLUE module (not the Rapier original).
// Pure-JS port of the HELD BANNON_ROPES_RAPIER spring law
// (bannon-pack/bannon_gameplay.html L101460-1019xx, duplicated L137584;
//  audit: bannon-pack/GAMEPLAY_AUDIT.md L36/L48) onto the MEASURED 2K26 ring
// (out/parameters.json). No deps, deterministic fixed-substep step(dt).
// Frame: three.js Y-up, mat top y=1.0668 (arena.html frame).
//
// HELD parameters (verbatim from BANNON_ROPES_RAPIER.K / ROPE coupling):
//   tensionY 1200, tensionXZ 70, link 900 (spring accel per metre, per-mass),
//   density 125, nodeR 0.055 (catalog), friction 0.55, restitution 0.5,
//   linDamp 0.25, nodeVMax 8, escapeDist 2.0, ROPE_REB 0.55, ROPE_CATCH 14,
//   ROPE_MAX_DISP 0.34, ROPE_N 14 verlet nodes/rope, rebound trigger 0.8 m/s.
// MEASURED geometry (out/parameters.json): rope length 5.0316, dia 0.0325,
//   heights y 1.52/1.92/2.32, line offset 2.516, post span 6.101.
// DERIVED/GLUE (labelled, not held): body-contact spring k/c (sized so a
//   70 kg body at held MAX_BODY_VEL 3.8 m/s bows ~0.3 m and rebounds at
//   held ROPE_REB 0.55), grab radius/stiffness, break strain threshold.
// Fetch-needed for the Rapier original: see HANDOFF fetch list in report —
//   the brick itself IS held locally; what is not held is a standalone
//   module form + tools/harness/rope_rapier_truth.cjs it cites.

export const ROPE_PARAMS = {
  // measured
  lengthM: 5.0316, diameterM: 0.0325, radiusM: 0.01625,
  heightsM: [1.52, 1.92, 2.32], lineM: 2.516, postSpanM: 6.101,
  // held BANNON_ROPES_RAPIER.K
  tensionY: 1200, tensionXZ: 70, link: 900, density: 125, nodeCatalogRM: 0.055,
  friction: 0.55, restitution: 0.5, linDamp: 0.25, nodeVMax: 8, escapeDistM: 2.0,
  nodesPerRope: 14, reboundKeep: 0.55, catchK: 14, maxDispM: 0.34,
  reboundTriggerMps: 0.8, substepS: 1 / 240, // held law evaluated per 1/120 substep; 1/240 = glue safety margin, same law
  // derived/glue
  bodySpringK: 3733,         // N/m PER ROPE (3 heights share load: total 11200, derived 0.5*k*0.3^2 ~= KE of 70kg @3.8m/s)
  bodySpringZeta: 0.08,      // derived/calibrated so measured rebound ratio ~= held ROPE_REB 0.55 (contact separates before full spring cycle)
  grabRadiusM: 0.14, grabOmega: 30, // critically-damped pull of held segment to hand (glue)
  breakStrain: 0.30,         // link stretch fraction at break (glue; no held break rule)
  gravity: 9.81,
};
const P = ROPE_PARAMS;
const SIDES = [ // side: outward normal + run axis; endpoints = turnbuckle attach
  { name: 'north', n: [0, 0, -1], run: [1, 0, 0] },
  { name: 'east',  n: [1, 0, 0],  run: [0, 0, 1] },
  { name: 'south', n: [0, 0, 1],  run: [-1, 0, 0] },
  { name: 'west',  n: [-1, 0, 0], run: [0, 0, -1] },
];

function closestOnSeg(p, a, b) {
  const abx = b[0]-a[0], aby = b[1]-a[1], abz = b[2]-a[2];
  const l2 = abx*abx + aby*aby + abz*abz || 1e-12;
  let t = ((p[0]-a[0])*abx + (p[1]-a[1])*aby + (p[2]-a[2])*abz) / l2;
  t = t < 0 ? 0 : t > 1 ? 1 : t;
  return [a[0]+abx*t, a[1]+aby*t, a[2]+abz*t];
}

export class RopePhysics {
  constructor(opts = {}) {
    this.p = { ...P, ...opts };
    this.time = 0; this.ropes = [];
    const half = this.p.lengthM / 2, N = this.p.nodesPerRope;
    for (const s of SIDES) for (let hi = 0; hi < 3; hi++) {
      const y = this.p.heightsM[hi], nodes = [];
      for (let i = 0; i < N; i++) {
        const t = -half + this.p.lengthM * i / (N - 1);
        const rest = [s.n[0]*this.p.lineM + s.run[0]*t, y, s.n[2]*this.p.lineM + s.run[2]*t];
        nodes.push({ pos: [...rest], vel: [0,0,0], rest, pin: i === 0 || i === N - 1 });
      }
      this.ropes.push({ side: s.name, normal: s.n, heightIdx: hi, y, nodes,
        segRest: this.p.lengthM / (N - 1), broken: null, grabbedBy: null,
        tension: 0, maxDeflection: 0, contacts: 0 });
    }
  }
  rope(side, heightIdx) { return this.ropes.find(r => r.side === side && r.heightIdx === heightIdx); }
  // render API: polyline points per rope, arena.html-ready
  polyline(side, heightIdx) { return this.rope(side, heightIdx).nodes.map(n => [...n.pos]); }
  allPolylines() { return this.ropes.map(r => ({ side: r.side, heightIdx: r.heightIdx,
    broken: !!r.broken, grabbedBy: r.grabbedBy, points: r.nodes.map(n => [...n.pos]) })); }
  deflection(r) { let m = 0; for (const n of r.nodes)
    m = Math.max(m, Math.hypot(n.pos[0]-n.rest[0], n.pos[1]-n.rest[1], n.pos[2]-n.rest[2])); return m; }
  // spring potential energy proxy (tensionXZ/Y + link), joules at node mass
  energy() {
    const m = this.p.density * 4/3 * Math.PI * this.p.nodeCatalogRM ** 3; let e = 0;
    for (const r of this.ropes) {
      for (const n of r.nodes) { if (n.pin) continue;
        e += 0.5*m*(this.p.tensionXZ*((n.pos[0]-n.rest[0])**2 + (n.pos[2]-n.rest[2])**2)
                  + this.p.tensionY*(n.pos[1]-n.rest[1])**2)
           + 0.5*m*(n.vel[0]**2 + n.vel[1]**2 + n.vel[2]**2); }
      for (let i = 0; i < r.nodes.length - 1; i++) {
        if (r.broken && r.broken.atLink === i) continue;
        const a = r.nodes[i].pos, b = r.nodes[i+1].pos;
        const len = Math.hypot(b[0]-a[0], b[1]-a[1], b[2]-a[2]);
        e += 0.5*m*this.p.link*(len - r.segRest)**2; }
    } return e;
  }
  reset() { for (const r of this.ropes) { r.broken = null; r.grabbedBy = null;
    for (const n of r.nodes) { n.pos = [...n.rest]; n.vel = [0,0,0]; } } this.time = 0; }

  // bodies: [{id,a:[x,y,z],b:[x,y,z],radius,mass,vel:[x,y,z],dynamic}]
  //   capsule a-b; vel mutated with rebound impulse when dynamic!==false.
  // hands:  [{id,pos:[x,y,z],grip}] grip!==false + hand near rope = held.
  // returns contact events [{bodyId,side,heightIdx,deflection,rebound}]
  step(dt, bodies = [], hands = []) {
    const events = [];
    let remain = Math.min(dt, 0.1);
    while (remain > 1e-9) {
      const h = Math.min(this.p.substepS, remain); remain -= h; this.time += h;
      this._substep(h, bodies, hands, events);
    }
    return events;
  }
  _substep(h, bodies, hands, events) {
    const p = this.p;
    for (const r of this.ropes) {
      r.grabbedBy = null; r.contacts = 0;
      const N = r.nodes.length, acc = r.nodes.map(() => [0, -p.gravity, 0]);
      for (let i = 1; i < N - 1; i++) {
        const n = r.nodes[i];
        if (!r.broken) { // turnbuckle tension to rest line (held anisotropic law)
          acc[i][0] += (n.rest[0]-n.pos[0]) * p.tensionXZ;
          acc[i][1] += (n.rest[1]-n.pos[1]) * p.tensionY;
          acc[i][2] += (n.rest[2]-n.pos[2]) * p.tensionXZ;
        }
        for (const s of [-1, 1]) { // link springs (held)
          const li = s < 0 ? i - 1 : i;
          if (r.broken && r.broken.atLink === li) continue;
          const o = r.nodes[i+s].pos;
          const dx = o[0]-n.pos[0], dy = o[1]-n.pos[1], dz = o[2]-n.pos[2];
          const len = Math.hypot(dx, dy, dz) || 1e-9;
          const f = p.link * (len - r.segRest) / len;
          acc[i][0] += dx*f; acc[i][1] += dy*f; acc[i][2] += dz*f;
        }
      }
      // grab state: hand near a node holds it (held deflection follows hand)
      for (const hand of hands) {
        if (hand.grip === false) { hand._grabKey = null; continue; }
        if (r.broken) continue;
        // grab targets the nearest SEGMENT (no node at rope centre), pull
        // distributed to its two nodes by segment parameter
        const gKey = r.side + r.heightIdx;
        let best = -1, bt = 0;
        let bd = hand._grabKey === gKey ? 0.6 : p.grabRadiusM; // latched grip, wider release radius (glue)
        for (let i = 0; i < N - 1; i++) {
          const a = r.nodes[i].pos, b = r.nodes[i+1].pos;
          const c = closestOnSeg(hand.pos, a, b);
          const d = Math.hypot(c[0]-hand.pos[0], c[1]-hand.pos[1], c[2]-hand.pos[2]);
          if (d < bd) { bd = d; best = i;
            const ab = [b[0]-a[0], b[1]-a[1], b[2]-a[2]];
            bt = ((c[0]-a[0])*ab[0] + (c[1]-a[1])*ab[1] + (c[2]-a[2])*ab[2]) /
                 (ab[0]**2 + ab[1]**2 + ab[2]**2 || 1e-12); }
        }
        if (best >= 0) { r.grabbedBy = hand.id ?? 'hand'; hand._grabKey = gKey;
          for (const [i, w] of [[best, 1-bt], [best+1, bt]]) {
            if (r.nodes[i].pin || w <= 0) continue;
            for (let k = 0; k < 3; k++)
              acc[i][k] += ((hand.pos[k] - r.nodes[i].pos[k]) * p.grabOmega * p.grabOmega
                          - r.nodes[i].vel[k] * 2 * p.grabOmega) * (0.4 + w);
          } }
      }
      for (let i = 1; i < N - 1; i++) {
        const n = r.nodes[i], damp = Math.exp(-(p.linDamp + 2.0) * h); // +2.0 derived: held intent 'snaps back in ~1s'
        for (let k = 0; k < 3; k++) {
          n.vel[k] = (n.vel[k] + acc[i][k] * h) * damp;
          n.pos[k] += n.vel[k] * h;
        }
        const sp = Math.hypot(...n.vel); // held nodeVMax cap
        if (sp > p.nodeVMax) for (let k = 0; k < 3; k++) n.vel[k] *= p.nodeVMax / sp;
      }
      // body capsule contact: push nodes out of capsule, spring the body back
      for (const body of bodies) {
        const rad = (body.radius ?? 0.2) + p.radiusM;
        // side the body pushes from: inside ring -> rope bows outward (+normal)
        const centreN = ((body.a[0]+body.b[0])/2)*r.normal[0] + ((body.a[2]+body.b[2])/2)*r.normal[2];
        // latch push side for the whole contact episode: centre crosses the
        // line mid-bow, and flipping there would eject the body through
        body._ropeSide = body._ropeSide || {};
        const sideKey = r.side + r.heightIdx;
        if (body._ropeSide[sideKey] == null)
          body._ropeSide[sideKey] = centreN <= p.lineM ? 1 : -1;
        const pushSign = body._ropeSide[sideKey];
        let hitNode = -1;
        // segment-vs-capsule (no node sits at capsule centre; node-only
        // contact under-pushes and the body slips between nodes)
        for (let i = 0; i < N - 1; i++) {
          if (r.broken && r.broken.atLink === i) continue;
          const A = r.nodes[i], B = r.nodes[i+1];
          // sample segment at 5 points, take deepest capsule penetration
          let bestPen = 0, bestT = 0;
          for (let s = 0; s <= 4; s++) {
            const t = s / 4;
            const p = [A.pos[0]+(B.pos[0]-A.pos[0])*t, A.pos[1]+(B.pos[1]-A.pos[1])*t,
                       A.pos[2]+(B.pos[2]-A.pos[2])*t];
            const c = closestOnSeg(p, body.a, body.b);
            const d = Math.hypot(p[0]-c[0], p[1]-c[1], p[2]-c[2]);
            if (rad - d > bestPen) { bestPen = rad - d; bestT = t; }
          }
          if (bestPen > 0) {
            // push along rope normal (push side), NOT radially: radial push
            // lets the rope slip around the capsule instead of bowing.
            hitNode = i;
            const wa = 1 - bestT, wb = bestT;
            const scale = 1 / Math.max(0.5, wa*wa + wb*wb);
            for (const [node, w] of [[A, wa], [B, wb]]) {
              if (node.pin) continue;
              node.pos[0] += r.normal[0]*pushSign*bestPen*w*scale;
              node.pos[2] += r.normal[2]*pushSign*bestPen*w*scale;
              const vn = node.vel[0]*r.normal[0]*pushSign + node.vel[2]*r.normal[2]*pushSign;
              const bv = body.vel ? (body.vel[0]*r.normal[0] + body.vel[2]*r.normal[2]) * pushSign : 0;
              if (vn < bv) { node.vel[0] += r.normal[0]*pushSign*(bv-vn)*w;
                             node.vel[2] += r.normal[2]*pushSign*(bv-vn)*w; }
            }
          }
        }
        const key = r.side + r.heightIdx;
        body._ropeKeys = body._ropeKeys || new Set();
        // bowed rope keeps springing the body while it is still in the bow
        // zone, even on substeps where nodes spring clear of the capsule
        let bowDefl = 0;
        for (const n of r.nodes) bowDefl = Math.max(bowDefl,
          ((n.pos[0]-n.rest[0])*r.normal[0] + (n.pos[2]-n.rest[2])*r.normal[2]) * pushSign);
        const vnNow = body.vel ? (body.vel[0]*r.normal[0] + body.vel[2]*r.normal[2]) * pushSign : 0;
        const inBowZone = bowDefl > 0.02 && (centreN - (p.lineM - rad)) * pushSign > -0.02 && vnNow > -1.5;
        if (hitNode > 0 || inBowZone) {
          r.contacts++;
          let defl = 0; // signed bow along push direction
          for (const n of r.nodes) defl = Math.max(defl,
            ((n.pos[0]-n.rest[0])*r.normal[0] + (n.pos[2]-n.rest[2])*r.normal[2]) * pushSign);
          if (body.dynamic !== false && body.vel) {
            const m = body.mass ?? 70;
            const vn = (body.vel[0]*r.normal[0] + body.vel[2]*r.normal[2]) * pushSign;
            const c = 2 * p.bodySpringZeta * Math.sqrt(p.bodySpringK * m);
            const F = -p.bodySpringK * Math.max(0, defl) - c * vn;
            body.vel[0] += r.normal[0]*pushSign * F / m * h;
            body.vel[2] += r.normal[2]*pushSign * F / m * h;
            if (!body._ropeKeys.has(key)) { body._ropeKeys.add(key);
              events.push({ bodyId: body.id ?? null, side: r.side, heightIdx: r.heightIdx,
                deflection: defl, inboundSpeed: vn }); }
          }
        } else { body._ropeKeys.delete(key);
          if (Math.abs(centreN - p.lineM) > 0.6) delete body._ropeSide[key]; }
      }
      // tension + break threshold state
      let maxStrain = 0, atLink = -1;
      for (let i = 0; i < N - 1; i++) {
        if (r.broken && r.broken.atLink === i) continue;
        const a = r.nodes[i].pos, b = r.nodes[i+1].pos;
        const strain = Math.hypot(b[0]-a[0], b[1]-a[1], b[2]-a[2]) / r.segRest - 1;
        if (strain > maxStrain) { maxStrain = strain; atLink = i; }
      }
      r.tension = maxStrain; r.maxDeflection = this.deflection(r);
      if (!r.broken && maxStrain > p.breakStrain)
        r.broken = { atLink, strain: maxStrain, time: this.time };
    }
  }
}
export default RopePhysics;
