// M-Endorphin — Chimera prototype 01: dynamic SPEAR created through physics.
//
// This is the first combination testbed slice of the M-Endorphin mod
// Chimera: a small original active-ragdoll core (see ragdoll.js) that the
// decoded retail/commercial systems plug into — GTA/Euphoria-style bail
// state, Human Fall Flat-style grab points, WWE 2K-style move recipes —
// combined with the four GitHub Endorphin-like projects (OpenDMS,
// ReEndorphin, PhySim, PhoriaSandbox). It is NOT a from-scratch
// replacement for those systems; it is the testbed where their plug
// points are exercised. Plug points are marked PLUG POINT below.
//
// What is scripted vs physics (honest split):
//   Scripted: the run-up path, the jump impulse, the target poses the
//             joint motors pull toward, and the slow-motion window.
//   Physics:  every joint position you see, the shoulder-to-torso
//             contact, the defender folding and falling, the attacker
//             driving through and tumbling, ground contact and settling.
//             No canned animation clip drives the hit or the fall.

import * as THREE from 'three';
import { Ragdoll, collideRagdolls, JOINTS, STAND } from './ragdoll.js';

// ---------------------------------------------------------------- tuning
const TUNE = {
  gravity: -12.5,
  runStartX: -5.6,
  slowMoScale: 0.30,
  slowMoLead: 0.16,            // sim-seconds before expected contact
  slowMoTail: 0.50,            // sim-seconds after contact
  defenderX: 0,
};

// PLUG POINT (move recipe variants): the same spear recipe run with
// different entry parameters and defender reactions. Outcomes differ
// because the physics differs — nothing here is a canned clip.
const RUNS = [
  { label: 'RUN 1 — CLEAN SPEAR', sub: 'baseline entry · shoulder to torso · defender yields',
    runSpeed: 3.7, jumpAtX: -1.70, jumpVel: [4.3, 1.55], divePitch: 0.88,
    atkZ: 0, defender: 'stand', yieldTime: 0.09, duration: 4.1 },
  { label: 'RUN 2 — FAST / HIGH ENTRY', sub: 'more speed, higher bail · defender braces, still flattened',
    runSpeed: 4.7, jumpAtX: -1.95, jumpVel: [5.3, 1.7], divePitch: 1.02,
    atkZ: 0, defender: 'brace', yieldTime: 0.20, duration: 4.1 },
  { label: 'RUN 3 — GLANCING / OFF-ANGLE', sub: 'slower, offset line · clips the shoulder · defender spun down',
    runSpeed: 3.4, jumpAtX: -1.65, jumpVel: [3.9, 1.45], divePitch: 0.85,
    atkZ: 0.10, defender: 'stand', yieldTime: 0.06, duration: 4.1 },
  { label: 'RUN 4 — INTERRUPTED: DEFENDER DUCKS', sub: 'move changed mid-flight · attacker sails past, crashes alone',
    runSpeed: 3.9, jumpAtX: -1.75, jumpVel: [4.4, 1.35], divePitch: 0.95,
    atkZ: 0, defender: 'duck', yieldTime: 0.16, duration: 4.3 },
];

// PLUG POINT (move recipe): a WWE 2K-style move recipe would supply these
// phases — approach, bail trigger, pose targets, yield thresholds — as
// data. Here the spear recipe is inline constants + pose functions.
const PHASE = { RUN: 'RUN-UP', BAIL: 'BAIL — AIRBORNE', CONTACT: 'CONTACT', MOMENTUM: 'MOMENTUM', SETTLE: 'SETTLED' };

// ---------------------------------------------------------------- poses
// Local space: x forward, y up, z left, origin at pelvis.
function runPose(phase) {
  const p = structuredClone(STAND);
  const leg = (side, ph) => {
    const hip = side === 'L' ? 'hipL' : 'hipR';
    const knee = side === 'L' ? 'kneeL' : 'kneeR';
    const foot = side === 'L' ? 'footL' : 'footR';
    const a = 0.78 * Math.sin(ph);
    const bend = 0.18 + 1.05 * Math.max(0, Math.sin(ph - 0.7));
    const b = a - bend;
    p[knee] = [p[hip][0] + Math.sin(a) * 0.44, p[hip][1] - Math.cos(a) * 0.44, p[hip][2]];
    p[foot] = [p[knee][0] + Math.sin(b) * 0.43, p[knee][1] - Math.cos(b) * 0.43, p[knee][2]];
  };
  const arm = (side, ph) => {
    const sh = side === 'L' ? 'shL' : 'shR';
    const el = side === 'L' ? 'elL' : 'elR';
    const ha = side === 'L' ? 'haL' : 'haR';
    const a = 0.85 * Math.sin(ph);
    const zOut = side === 'L' ? 0.05 : -0.05;
    p[el] = [p[sh][0] + Math.sin(a) * 0.30, p[sh][1] - Math.cos(a) * 0.30, p[sh][2] + zOut];
    const b = a + 1.25; // forearm carried forward, runner style
    p[ha] = [p[el][0] + Math.sin(b) * 0.28, p[el][1] - Math.cos(b) * 0.28, p[el][2]];
  };
  leg('L', phase); leg('R', phase + Math.PI);
  arm('L', phase + Math.PI); arm('R', phase);
  p.chest = [0.03, 0.50, 0];
  p.head = [0.06, 0.80, 0];
  return p;
}

// PLUG POINT (bail state): GTA/Euphoria-style bail = motors loosen to a
// ragdoll while a pose bias holds the spear shape (shoulder leading,
// head tucked beside the torso, arms reaching to wrap, legs trailing).
function divePose() {
  const p = structuredClone(STAND);
  p.chest = [0.05, 0.50, 0];
  p.head = [0.10, 0.78, 0.02];            // tucked to the side
  p.elL = [0.30, 0.33, 0.27]; p.haL = [0.55, 0.13, 0.21];
  p.elR = [0.30, 0.33, -0.27]; p.haR = [0.55, 0.13, -0.21];
  p.kneeL = [-0.16, -0.48, 0.15]; p.footL = [-0.36, -0.85, 0.18];
  p.kneeR = [-0.04, -0.50, -0.14]; p.footR = [-0.18, -0.90, -0.19];
  return p;
}

// PLUG POINT (grab points): Human Fall Flat-style grabs would attach the
// attacker's hands (haL/haR) to defender grab points (pelvis/hip) on
// contact. The reaching wrap pose above is where those grabs engage;
// this prototype leaves the hands free so momentum alone does the work.
function guardPose(t) {
  const p = structuredClone(STAND);
  const sway = Math.sin(t * 2.2) * 0.02;
  const bob = Math.sin(t * 4.4) * 0.02;
  p.chest = [0.06, 0.47, sway];
  p.head = [0.10, 0.76, sway];
  p.elL = [0.18, 0.12 + bob, 0.32]; p.haL = [0.32, 0.34 + bob, 0.25];
  p.elR = [0.18, 0.12 + bob, -0.32]; p.haR = [0.32, 0.34 + bob, -0.25];
  p.kneeL = [0.16, -0.48, 0.14]; p.footL = [0.02, -0.90, 0.16];
  p.kneeR = [0.10, -0.48, -0.14]; p.footR = [-0.14, -0.90, -0.16];
  return p;
}

function blendPose(a, b, t) {
  const out = {};
  for (const j of JOINTS) out[j] = [
    a[j][0] + (b[j][0] - a[j][0]) * t,
    a[j][1] + (b[j][1] - a[j][1]) * t,
    a[j][2] + (b[j][2] - a[j][2]) * t,
  ];
  return out;
}

// Local pose -> world targets. pitch leans the top of the body forward;
// facing is +1 (toward +x) or -1 (toward -x).
function placePose(pose, root, pitch, facing) {
  const c = Math.cos(pitch), s = Math.sin(pitch);
  const out = {};
  for (const j of JOINTS) {
    const [lx, ly, lz] = pose[j];
    const x = lx * c + ly * s;
    const y = -lx * s + ly * c;
    out[j] = [root[0] + facing * x, root[1] + y, root[2] + facing * lz];
  }
  return out;
}

const clamp01 = (v) => Math.min(1, Math.max(0, v));
const smooth = (a, b, v) => { const t = clamp01((v - a) / (b - a)); return t * t * (3 - 2 * t); };
const lerp = (a, b, t) => a + (b - a) * t;

// ---------------------------------------------------------------- scene
const canvas = document.getElementById('view');
const SEARCH = new URLSearchParams(location.search);
const CAPTURE = SEARCH.has('capture');
const LOW = SEARCH.has('low'); // cheap materials/no shadows for software-GL capture
function stdMat(opts) {
  if (!LOW) return new THREE.MeshStandardMaterial(opts);
  const { roughness, metalness, ...rest } = opts;
  return new THREE.MeshLambertMaterial(rest);
}
const renderer = new THREE.WebGLRenderer({ canvas, antialias: !CAPTURE, preserveDrawingBuffer: CAPTURE });
renderer.setPixelRatio(1);
renderer.shadowMap.enabled = !LOW;
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
renderer.outputColorSpace = THREE.SRGBColorSpace;

const scene = new THREE.Scene();
scene.background = new THREE.Color(0x0b0e16);
scene.fog = new THREE.Fog(0x0b0e16, 14, 30);

const camera = new THREE.PerspectiveCamera(38, 16 / 9, 0.1, 60);

scene.add(new THREE.HemisphereLight(0xbdd0ff, 0x1a1410, 0.85));
const key = new THREE.DirectionalLight(0xffffff, 2.6);
key.position.set(-3, 7, 5);
key.castShadow = !LOW;
key.shadow.mapSize.set(1024, 1024);
key.shadow.camera.left = -8; key.shadow.camera.right = 8;
key.shadow.camera.top = 6; key.shadow.camera.bottom = -4;
key.shadow.bias = -0.0004;
scene.add(key);
const rim = new THREE.PointLight(0x6fa8ff, 60, 30);
rim.position.set(4, 3.5, -5);
scene.add(rim);
const warm = new THREE.PointLight(0xffb36b, 25, 25);
warm.position.set(-6, 2.5, -3);
scene.add(warm);

// ---- ring / arena dressing (original, capsule-dummy stage only)
function matTexture() {
  const c = document.createElement('canvas'); c.width = c.height = 1024;
  const g = c.getContext('2d');
  g.fillStyle = '#39415a'; g.fillRect(0, 0, 1024, 1024);
  g.strokeStyle = 'rgba(255,255,255,0.10)'; g.lineWidth = 3;
  for (let i = 0; i <= 1024; i += 128) {
    g.beginPath(); g.moveTo(i, 0); g.lineTo(i, 1024); g.stroke();
    g.beginPath(); g.moveTo(0, i); g.lineTo(1024, i); g.stroke();
  }
  g.strokeStyle = 'rgba(255,209,102,0.85)'; g.lineWidth = 10;
  g.beginPath(); g.arc(512, 512, 300, 0, Math.PI * 2); g.stroke();
  g.fillStyle = 'rgba(255,255,255,0.88)';
  g.font = '900 92px system-ui, sans-serif'; g.textAlign = 'center';
  g.fillText('M-ENDOPHIN', 512, 500);
  g.font = '700 44px system-ui, sans-serif'; g.fillStyle = 'rgba(255,209,102,0.95)';
  g.fillText('CHIMERA', 512, 565);
  const tex = new THREE.CanvasTexture(c);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.anisotropy = 8;
  return tex;
}
const mat = new THREE.Mesh(
  new THREE.BoxGeometry(9.6, 0.18, 7.2),
  stdMat({ map: matTexture(), roughness: 0.92 }),
);
mat.position.set(-1.2, -0.09, 0);
mat.receiveShadow = true;
scene.add(mat);
const floor = new THREE.Mesh(
  new THREE.PlaneGeometry(80, 80),
  stdMat({ color: 0x11141f, roughness: 1 }),
);
floor.rotation.x = -Math.PI / 2; floor.position.y = -0.19;
floor.receiveShadow = true;
scene.add(floor);

// posts + ropes on far side and both ends (near side open for camera)
const postMat = stdMat({ color: 0x22262f, roughness: 0.5, metalness: 0.6 });
const ropeMats = [0xd23b3b, 0xf2f2f2, 0x3b6fd2].map(
  (col) => stdMat({ color: col, roughness: 0.7 }));
function ropeBetween(a, b, material) {
  const dir = new THREE.Vector3().subVectors(b, a);
  const lenR = dir.length();
  const mesh = new THREE.Mesh(new THREE.CylinderGeometry(0.028, 0.028, lenR, 10), material);
  mesh.position.copy(a).addScaledVector(dir, 0.5);
  mesh.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), dir.normalize());
  mesh.castShadow = true;
  scene.add(mesh);
}
const postX = [-5.6, 3.2], postZ = [-3.3, 3.3];
for (const x of postX) for (const z of postZ) {
  const post = new THREE.Mesh(new THREE.CylinderGeometry(0.07, 0.07, 1.65, 14), postMat);
  post.position.set(x, 0.82, z); post.castShadow = true;
  scene.add(post);
  const cap = new THREE.Mesh(new THREE.SphereGeometry(0.1, 14, 10),
    stdMat({ color: 0xffd166, roughness: 0.4 }));
  cap.position.set(x, 1.68, z);
  scene.add(cap);
}
[1.45, 1.08, 0.71].forEach((h, i) => {
  ropeBetween(new THREE.Vector3(postX[0], h, postZ[0]), new THREE.Vector3(postX[1], h, postZ[0]), ropeMats[i]);
  ropeBetween(new THREE.Vector3(postX[0], h, postZ[0]), new THREE.Vector3(postX[0], h, postZ[1]), ropeMats[i]);
  ropeBetween(new THREE.Vector3(postX[1], h, postZ[0]), new THREE.Vector3(postX[1], h, postZ[1]), ropeMats[i]);
});

// crowd bokeh backdrop
{
  const N = 500, pos = new Float32Array(N * 3), col = new Float32Array(N * 3);
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  const palette = [[0.35, 0.42, 0.65], [0.65, 0.45, 0.35], [0.5, 0.5, 0.55], [0.8, 0.65, 0.3]];
  for (let i = 0; i < N; i++) {
    pos[i * 3] = -14 + rnd() * 28;
    pos[i * 3 + 1] = 1.2 + rnd() * 6.5;
    pos[i * 3 + 2] = -9 - rnd() * 5;
    const c = palette[(rnd() * palette.length) | 0];
    const dim = 0.25 + rnd() * 0.5;
    col[i * 3] = c[0] * dim; col[i * 3 + 1] = c[1] * dim; col[i * 3 + 2] = c[2] * dim;
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.BufferAttribute(pos, 3));
  geo.setAttribute('color', new THREE.BufferAttribute(col, 3));
  scene.add(new THREE.Points(geo, new THREE.PointsMaterial({
    size: 0.14, vertexColors: true, transparent: true, opacity: 0.8, depthWrite: false,
  })));
}

// ---- character meshes (capsule dummies)
function buildCharacter({ jersey, shorts, skin, hair, boot }) {
  const group = new THREE.Group();
  const mats = {
    jersey: stdMat({ color: jersey, roughness: 0.55 }),
    shorts: stdMat({ color: shorts, roughness: 0.65 }),
    skin: stdMat({ color: skin, roughness: 0.6 }),
    hair: stdMat({ color: hair, roughness: 0.85 }),
    boot: stdMat({ color: boot, roughness: 0.45 }),
  };
  const segments = [
    // [a, b, radius, material]
    ['pelvis', 'chest', 0.185, 'jersey'],
    ['chest', 'head', 0.075, 'skin'],
    ['shL', 'elL', 0.082, 'jersey'], ['elL', 'haL', 0.066, 'skin'],
    ['shR', 'elR', 0.082, 'jersey'], ['elR', 'haR', 0.066, 'skin'],
    ['hipL', 'kneeL', 0.10, 'skin'], ['kneeL', 'footL', 0.074, 'skin'],
    ['hipR', 'kneeR', 0.10, 'skin'], ['kneeR', 'footR', 0.074, 'skin'],
  ];
  const segMeshes = segments.map(([a, b, r, m]) => {
    const mesh = new THREE.Mesh(new THREE.CapsuleGeometry(r, 1, 6, 14), mats[m]);
    mesh.castShadow = true;
    group.add(mesh);
    return { a, b, mesh };
  });
  const balls = [
    ['pelvis', 0.20, 'shorts', [1, 0.82, 1.05]],
    ['chest', 0.195, 'jersey', [1, 0.95, 1.12]],
    ['shL', 0.105, 'jersey'], ['shR', 0.105, 'jersey'],
    ['elL', 0.07, 'skin'], ['elR', 0.07, 'skin'],
    ['haL', 0.085, 'boot'], ['haR', 0.085, 'boot'],
    ['hipL', 0.115, 'shorts'], ['hipR', 0.115, 'shorts'],
    ['kneeL', 0.082, 'skin'], ['kneeR', 0.082, 'skin'],
    ['footL', 0.085, 'boot', [1.5, 0.75, 1]], ['footR', 0.085, 'boot', [1.5, 0.75, 1]],
  ].map(([j, r, m, s]) => {
    const mesh = new THREE.Mesh(new THREE.SphereGeometry(r, 18, 14), mats[m]);
    if (s) mesh.scale.set(...s);
    mesh.castShadow = true;
    group.add(mesh);
    return { j, mesh };
  });
  const headMesh = new THREE.Mesh(new THREE.SphereGeometry(0.145, 22, 18), mats.skin);
  headMesh.castShadow = true;
  const hairMesh = new THREE.Mesh(new THREE.SphereGeometry(0.152, 22, 14, 0, Math.PI * 2, 0, Math.PI * 0.55), mats.hair);
  hairMesh.castShadow = true;
  group.add(headMesh, hairMesh);
  scene.add(group);

  const UP = new THREE.Vector3(0, 1, 0);
  const va = new THREE.Vector3(), vb = new THREE.Vector3(), vd = new THREE.Vector3();
  return {
    update(body, facing) {
      for (const { a, b, mesh } of segMeshes) {
        va.fromArray(body.p[a]); vb.fromArray(body.p[b]);
        vd.subVectors(vb, va);
        const d = Math.max(vd.length(), 0.001);
        mesh.position.copy(va).addScaledVector(vd, 0.5);
        mesh.quaternion.setFromUnitVectors(UP, vd.normalize());
        mesh.scale.set(1, d, 1);
      }
      for (const { j, mesh } of balls) mesh.position.fromArray(body.p[j]);
      headMesh.position.fromArray(body.p.head);
      // hair cap sits up/back relative to chest->head direction
      va.fromArray(body.p.chest); vb.fromArray(body.p.head);
      vd.subVectors(vb, va).normalize();
      hairMesh.position.copy(vb).addScaledVector(vd, 0.012);
      hairMesh.quaternion.setFromUnitVectors(UP, vd);
    },
  };
}

const attackerMesh = buildCharacter({
  jersey: 0xc22430, shorts: 0x181a20, skin: 0x8a5a3b, hair: 0x14100c, boot: 0x101114,
});
const defenderMesh = buildCharacter({
  jersey: 0x2456c8, shorts: 0xf0f0f2, skin: 0xd9a37e, hair: 0x4a2f18, boot: 0xf0f0f2,
});

function labelSprite(text, color) {
  const c = document.createElement('canvas'); c.width = 512; c.height = 112;
  const g = c.getContext('2d');
  g.font = '900 58px system-ui, sans-serif'; g.textAlign = 'center';
  g.fillStyle = 'rgba(5,8,14,0.72)';
  const w = g.measureText(text).width + 56;
  g.beginPath(); g.roundRect(256 - w / 2, 14, w, 84, 42); g.fill();
  g.fillStyle = color; g.fillText(text, 256, 76);
  const tex = new THREE.CanvasTexture(c); tex.colorSpace = THREE.SRGBColorSpace;
  const spr = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, transparent: true, depthTest: false }));
  spr.scale.set(1.15, 0.25, 1);
  scene.add(spr);
  return spr;
}
function blobShadow() {
  const c = document.createElement('canvas'); c.width = c.height = 128;
  const g = c.getContext('2d');
  const grad = g.createRadialGradient(64, 64, 4, 64, 64, 62);
  grad.addColorStop(0, 'rgba(0,0,0,0.5)');
  grad.addColorStop(1, 'rgba(0,0,0,0)');
  g.fillStyle = grad; g.fillRect(0, 0, 128, 128);
  const mesh = new THREE.Mesh(
    new THREE.PlaneGeometry(1.5, 1.5),
    new THREE.MeshBasicMaterial({ map: new THREE.CanvasTexture(c), transparent: true, depthWrite: false }),
  );
  mesh.rotation.x = -Math.PI / 2;
  mesh.position.y = 0.012;
  mesh.renderOrder = 1;
  scene.add(mesh);
  return mesh;
}
const atkBlob = blobShadow();
const defBlob = blobShadow();
const atkLabel = labelSprite('ATTACKER', '#ff8a8a');
const defLabel = labelSprite('DEFENDER', '#9db9ff');

// impact ring + burst particles
const ring = new THREE.Mesh(
  new THREE.RingGeometry(0.42, 0.5, 48),
  new THREE.MeshBasicMaterial({ color: 0xffd166, transparent: true, opacity: 0, side: THREE.DoubleSide, depthWrite: false }),
);
scene.add(ring);
const BURST_N = 90;
const burstPos = new Float32Array(BURST_N * 3);
const burstVel = new Float32Array(BURST_N * 3);
const burstGeo = new THREE.BufferGeometry();
burstGeo.setAttribute('position', new THREE.BufferAttribute(burstPos, 3));
const burst = new THREE.Points(burstGeo, new THREE.PointsMaterial({
  color: 0xffd166, size: 0.055, transparent: true, opacity: 0, depthWrite: false,
}));
scene.add(burst);
let burstAge = 99;
function fireImpact(point) {
  ring.position.fromArray(point);
  burstAge = 0;
  let seed = 12345; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < BURST_N; i++) {
    burstPos.set(point, i * 3);
    const th = rnd() * Math.PI * 2, ph = Math.acos(2 * rnd() - 1), sp = 1.2 + rnd() * 2.6;
    burstVel[i * 3] = Math.sin(ph) * Math.cos(th) * sp + 1.4;
    burstVel[i * 3 + 1] = Math.cos(ph) * sp * 0.8 + 0.8;
    burstVel[i * 3 + 2] = Math.sin(ph) * Math.sin(th) * sp;
  }
  burstGeo.attributes.position.needsUpdate = true;
}

const phaseEl = document.getElementById('phase');
const slowEl = document.getElementById('slowmo');
const clockEl = document.getElementById('clock');
const runcardEl = document.getElementById('runcard');
const runlabelEl = document.getElementById('runlabel');
const runsubEl = document.getElementById('runsub');

// ---------------------------------------------------------------- sim state
let S;
const MOTION = [];
function reset(runIdx = 0) {
  const cfg = RUNS[runIdx];
  const atkRoot = [TUNE.runStartX, 0.98, cfg.atkZ];
  const defRoot = [TUNE.defenderX, 0.90, 0];
  const attacker = new Ragdoll(placePose(runPose(0), atkRoot, 0.22, 1), 1.4);
  attacker.setVelocity([cfg.runSpeed, 0, 0], 1 / 240);
  const defender = new Ragdoll(placePose(guardPose(0), defRoot, 0.14, -1));
  S = {
    t: 0, runIdx, cfg, attacker, defender, runAge: 0, ducked: false,
    atkRoot: [...atkRoot], atkVel: [cfg.runSpeed, 0],
    defRoot: [...defRoot],
    phase: PHASE.RUN, jumped: false, jumpT: 0,
    contacted: false, contactT: 0, contactPoint: null,
    runPhase: 0, shake: 0, timeScale: 1,
  };
  runlabelEl.textContent = cfg.label;
  runsubEl.textContent = cfg.sub;
  burstAge = 99;
  ring.material.opacity = 0; burst.material.opacity = 0;
  updateMeshes(0);
}
reset(0);

function motorProfile(body, profile) {
  for (const j of JOINTS) body.motorK[j] = profile[j] ?? profile.default ?? 0;
}

function stepSim(dt) {
  const { attacker, defender, cfg } = S;
  S.t += dt;
  const t = S.t;

  // --- attacker root trajectory (scripted approach + bail impulse;
  //     the body itself is always simulated)
  if (!S.jumped) {
    S.atkRoot[0] += cfg.runSpeed * dt;
    S.atkRoot[1] = 0.98 + Math.abs(Math.sin(S.runPhase)) * 0.045;
    S.runPhase += dt * 10.5;
    if (S.atkRoot[0] >= cfg.jumpAtX) {
      S.jumped = true; S.jumpT = t;
      S.atkVel = [...cfg.jumpVel];
      S.phase = PHASE.BAIL;
    }
  } else {
    // ballistic root target; after contact it drags and settles so the
    // motors stop dragging the body through the defender
    const drag = S.atkRoot[1] <= 0.43 ? 3.2 : S.contacted ? 1.6 : 0.12;
    S.atkVel[0] *= Math.exp(-drag * dt);
    S.atkVel[1] += TUNE.gravity * dt;
    S.atkRoot[0] += S.atkVel[0] * dt;
    S.atkRoot[1] += S.atkVel[1] * dt;
    if (S.atkRoot[1] < 0.42) { S.atkRoot[1] = 0.42; S.atkVel[1] = Math.max(S.atkVel[1], 0); }
  }

  // --- attacker pose targets + motor strengths
  const flight = S.jumped ? t - S.jumpT : 0;
  const diveBlend = S.jumped ? smooth(0, 0.20, flight) : 0;
  const atkPose = blendPose(runPose(S.runPhase), divePose(), diveBlend);
  const pitch = lerp(0.22, cfg.divePitch, diveBlend);
  attacker.targets = placePose(atkPose, S.atkRoot, pitch, 1);
  if (!S.jumped) {
    motorProfile(attacker, { default: 0.30, pelvis: 0.42, chest: 0.38, head: 0.30, footL: 0.20, footR: 0.20 });
  } else if (!S.contacted) {
    // bail: loose limbs, pose bias holds the spear shape
    motorProfile(attacker, { default: 0.08, pelvis: 0.13, chest: 0.15, head: 0.10, shL: 0.12, shR: 0.12, footL: 0.04, footR: 0.04 });
  } else {
    const since = t - S.contactT;
    const k = lerp(0.055, 0.002, smooth(0, 0.35, since)); // momentum drives through, then tumble/settle
    motorProfile(attacker, { default: k, pelvis: k * 1.4, chest: k * 1.4 });
  }

  // --- defender pose targets + motors (balance yields on impact)
  // PLUG POINT (interruption): the defender reaction is an input that can
  // change mid-move — ducking here rewrites the outcome live.
  let defPitch = 0.14;
  if (cfg.defender === 'duck' && S.jumped) {
    const duck = smooth(0.02, 0.30, t - S.jumpT);
    const rise = smooth(1.15, 1.7, t - S.jumpT);
    const d = duck * (1 - rise);
    S.defRoot[1] = lerp(0.90, 0.50, d);
    S.defRoot[2] = lerp(0, 0.62, d);
    defPitch = lerp(0.14, 0.62, d);
    if (duck > 0.6 && !S.contacted) S.ducked = true;
  }
  defender.targets = placePose(guardPose(t), S.defRoot, defPitch, -1);
  if (!S.contacted) {
    const brace = cfg.defender === 'brace' ? 1.45 : 1;
    motorProfile(defender, { default: 0.24 * brace, pelvis: 0.34 * brace, chest: 0.32 * brace, footL: 0.55, footR: 0.55, head: 0.26 * brace });
  } else {
    const since = t - S.contactT;
    const floorK = 0; // balance gone: no motor recovery after yield // glancing: partial recovery
    const k = lerp(0.30, floorK, smooth(0, cfg.yieldTime, since)); // yield: balance gone
    motorProfile(defender, { default: k, pelvis: k, chest: k, footL: k * 0.6, footR: k * 0.6 });
  }

  // --- integrate + solve
  const sub = 4, h = dt / sub;
  let penSum = 0, deepest = 0, point = null;
  for (let i = 0; i < sub; i++) {
    attacker.integrate(h, TUNE.gravity);
    defender.integrate(h, TUNE.gravity);
    attacker.applyMotors(h);
    defender.applyMotors(h);
    for (let iter = 0; iter < 6; iter++) {
      attacker.solveConstraints();
      defender.solveConstraints();
      const hit = collideRagdolls(attacker, defender, h, iter === 0);
      penSum += hit.totalPen;
      if (hit.deepest > deepest) { deepest = hit.deepest; point = hit.contactPoint; }
      attacker.collideGround();
      defender.collideGround();
    }
  }

  // --- contact event: momentum takes over from here
  if (!S.contacted && S.jumped && deepest > 0.008) {
    S.contacted = true; S.contactT = t; S.contactPoint = point;
    S.phase = PHASE.CONTACT;
    S.shake = 1;
    fireImpact(point);
  } else if (S.contacted) {
    S.phase = t - S.contactT < 0.9
      ? (cfg.atkZ > 0.2 ? 'GLANCING CONTACT' : PHASE.MOMENTUM)
      : PHASE.SETTLE;
  } else if (S.ducked && S.atkRoot[0] > TUNE.defenderX + 0.4) {
    S.phase = 'DUCKED — MOVE INTERRUPTED';
  }
  return { penSum, deepest };
}

// slow-motion window around the hit (presentation only; sim is fixed-step)
function targetTimeScale() {
  if (!S.jumped) return 1;
  const expectedContact = S.jumpT + 0.34;
  const start = expectedContact - TUNE.slowMoLead;
  const end = (S.contacted ? S.contactT : expectedContact) + TUNE.slowMoTail;
  return S.t >= start && S.t <= end ? TUNE.slowMoScale : 1;
}

function updateMeshes(dtSim) {
  attackerMesh.update(S.attacker, 1);
  defenderMesh.update(S.defender, -1);
  const ah = S.attacker.p.head, dh = S.defender.p.head;
  const labelFade = S.contacted ? Math.max(0, 1 - (S.t - S.contactT) / 0.5) : 1;
  const placeBlob = (blob, body) => {
    const c = body.centroid();
    blob.position.x = c[0]; blob.position.z = c[2];
    const s = Math.min(1.5, 0.75 + c[1] * 0.55);
    blob.scale.set(s, s, 1);
    blob.material.opacity = Math.max(0.35, 1 - c[1] * 0.35);
  };
  placeBlob(atkBlob, S.attacker);
  placeBlob(defBlob, S.defender);
  atkLabel.position.set(ah[0], ah[1] + 0.42, ah[2]);
  defLabel.position.set(dh[0], dh[1] + 0.42, dh[2]);
  atkLabel.material.opacity = labelFade;
  defLabel.material.opacity = labelFade;

  // impact fx advance in sim time (so they slow down too)
  if (burstAge < 1.2) {
    burstAge += dtSim;
    const a = burstAge;
    ring.scale.setScalar(0.4 + Math.min(a, 0.45) * 2.6);
    ring.material.opacity = Math.max(0, 0.9 - a * 2.4);
    ring.lookAt(camera.position);
    for (let i = 0; i < BURST_N; i++) {
      burstVel[i * 3 + 1] += TUNE.gravity * 0.55 * dtSim;
      burstPos[i * 3] += burstVel[i * 3] * dtSim;
      burstPos[i * 3 + 1] += burstVel[i * 3 + 1] * dtSim;
      burstPos[i * 3 + 2] += burstVel[i * 3 + 2] * dtSim;
      if (burstPos[i * 3 + 1] < 0.02) burstPos[i * 3 + 1] = 0.02;
    }
    burstGeo.attributes.position.needsUpdate = true;
    burst.material.opacity = Math.max(0, 0.95 - a * 1.1);
  }

  // tracking camera: side shot that follows the action, pushes in for contact
  const ac = S.attacker.centroid(), dc = S.defender.centroid();
  const focusX = S.contacted ? (ac[0] + dc[0]) / 2 : lerp(ac[0], dc[0], 0.38);
  const push = S.jumped && !S.contacted ? 0.5 : S.contacted && S.t - S.contactT < 1 ? 1 : 0;
  const camX = lerp(-2.6, 0.4, clamp01((focusX + 4.5) / 6));
  const camY = lerp(1.95, 1.6, push * 0.6);
  const camZ = lerp(6.5, 5.5, push * 0.7);
  S.shake *= Math.exp(-6 * Math.max(dtSim, 1 / 240));
  const sh = S.shake * 0.05;
  camera.position.set(
    camX + Math.sin(S.t * 71) * sh,
    camY + Math.cos(S.t * 83) * sh,
    camZ,
  );
  camera.lookAt(focusX, 0.92, 0);

  runcardEl.style.opacity = S.runAge < 1.15 ? String(Math.min(1, S.runAge / 0.25)) : String(Math.max(0, 1 - (S.runAge - 1.15) / 0.4));
  phaseEl.textContent = S.phase;
  phaseEl.dataset.phase = S.phase;
  const slow = S.timeScale < 0.6;
  slowEl.style.opacity = slow ? '1' : '0';
  clockEl.textContent = `sim ${S.t.toFixed(2)}s`;
}

// One output frame (1/30s of presentation time). Deterministic: fixed
// substeps, no wall-clock or unseeded randomness in the simulation.
function advanceFrame() {
  S.runAge += 1 / 30;
  const target = targetTimeScale();
  S.timeScale += (target - S.timeScale) * 0.35;
  const dtSim = (1 / 30) * S.timeScale;
  // fixed 1/240 substeps of sim time
  const steps = Math.max(1, Math.round(dtSim / (1 / 240)));
  const h = dtSim / steps;
  for (let i = 0; i < steps; i++) stepSim(h);
  return dtSim;
}

// Render-free outcome check for tuning: runs every recipe and reports
// whether contact happened and where both bodies ended up.
function simulateAll() {
  const results = [];
  for (let r = 0; r < RUNS.length; r++) {
    reset(r);
    let defMinChestY = 99, defMaxX = -99;
    const samples = [];
    let frame = 0;
    while (S.t < S.cfg.duration) {
      advanceFrame();
      if (frame++ % 5 === 0) samples.push({
        t: +S.t.toFixed(2),
        atkChest: S.attacker.p.chest.map((v) => +v.toFixed(2)),
        atkPelvis: S.attacker.p.pelvis.map((v) => +v.toFixed(2)),
        defChest: S.defender.p.chest.map((v) => +v.toFixed(2)),
        defPelvis: S.defender.p.pelvis.map((v) => +v.toFixed(2)),
        phase: S.phase,
      });
      defMinChestY = Math.min(defMinChestY, S.defender.p.chest[1]);
      defMaxX = Math.max(defMaxX, S.defender.centroid()[0]);
    }
    const dc = S.defender.centroid(), ac = S.attacker.centroid();
    results.push({
      run: r + 1, label: S.cfg.label, contacted: S.contacted,
      contactT: S.contacted ? +S.contactT.toFixed(3) : null,
      defFinal: dc.map((v) => +v.toFixed(2)),
      defPelvisY: +S.defender.p.pelvis[1].toFixed(2),
      defChestY: +S.defender.p.chest[1].toFixed(2),
      defMinChestY: +defMinChestY.toFixed(2), defMaxX: +defMaxX.toFixed(2),
      atkFinal: ac.map((v) => +v.toFixed(2)),
      atkPelvisY: +S.attacker.p.pelvis[1].toFixed(2),
      samples,
    });
  }
  reset(0);
  return results;
}

function stepFrame() {
  const dtSim = advanceFrame();
  updateMeshes(dtSim);
  // motion export: joint transforms per output frame
  const snap = (body) => Object.fromEntries(
    JOINTS.map((j) => [j, body.p[j].map((v) => +v.toFixed(4))]));
  MOTION.push({
    run: S.runIdx + 1, runLabel: S.cfg.label,
    t: +S.t.toFixed(4), phase: S.phase, timeScale: +S.timeScale.toFixed(3),
    attacker: snap(S.attacker), defender: snap(S.defender),
  });
  renderer.render(scene, camera);
  const out = {
    t: S.t, run: S.runIdx + 1, phase: S.phase, contacted: S.contacted, contactT: S.contactT, done: false,
    // HUD state for the frame just rendered (sequencing below may reset
    // S to the next run before captureFrame draws its overlay)
    hud: { phase: S.phase, label: S.cfg.label, sub: S.cfg.sub, runAge: S.runAge, timeScale: S.timeScale, t: S.t },
  };
  if (S.t >= S.cfg.duration) {
    if (S.runIdx < RUNS.length - 1) reset(S.runIdx + 1);
    else out.done = true;
  }
  return out;
}

function resize() {
  const w = window.innerWidth, h = window.innerHeight;
  renderer.setSize(w, h, false);
  camera.aspect = w / h;
  camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);
resize();
updateMeshes(0);
renderer.render(scene, camera);

// Capture one composited frame (WebGL + HUD) as a JPEG data URL.
// Used by tools/capture.mjs; avoids the browser screenshot path, which
// is slow/unreliable under software WebGL.
const compCanvas = document.createElement('canvas');
function captureFrame() {
  const state = stepFrame();
  const w = canvas.width, h = canvas.height;
  compCanvas.width = w; compCanvas.height = h;
  const g = compCanvas.getContext('2d');
  g.drawImage(canvas, 0, 0);
  const u = w / 1280; // design units
  g.textBaseline = 'alphabetic';
  // brand
  g.font = `900 ${30 * u}px system-ui, sans-serif`; g.textAlign = 'left';
  g.fillStyle = '#eef1f8'; g.fillText('M-', 26 * u, 52 * u);
  const mw = g.measureText('M-').width;
  g.fillStyle = '#ffd166'; g.fillText('ENDOPHIN', 26 * u + mw, 52 * u);
  g.font = `700 ${14 * u}px system-ui, sans-serif`; g.fillStyle = '#aeb8d4';
  g.fillText('C H I M E R A   P R O T O T Y P E   0 1   —   D Y N A M I C   S P E A R', 26 * u, 76 * u);
  // run card
  const hud = state.hud;
  const cardA = hud.runAge < 1.15 ? Math.min(1, hud.runAge / 0.25)
    : Math.max(0, 1 - (hud.runAge - 1.15) / 0.4);
  if (cardA > 0.01) {
    g.save(); g.globalAlpha = cardA;
    g.font = `900 ${34 * u}px system-ui, sans-serif`;
    const lw = g.measureText(hud.label).width;
    g.font = `600 ${15 * u}px system-ui, sans-serif`;
    const sw = g.measureText(hud.sub).width;
    const bw = Math.max(lw, sw) + 60 * u, bh = 78 * u, bx = (w - bw) / 2, by = 96 * u;
    g.fillStyle = 'rgba(5,8,14,0.66)';
    g.beginPath(); g.roundRect(bx, by, bw, bh, 16 * u); g.fill();
    g.strokeStyle = 'rgba(255,209,102,0.45)'; g.lineWidth = 1.5; g.stroke();
    g.textAlign = 'center';
    g.font = `900 ${34 * u}px system-ui, sans-serif`; g.fillStyle = '#ffd166';
    g.fillText(hud.label, w / 2, by + 40 * u);
    g.font = `600 ${15 * u}px system-ui, sans-serif`; g.fillStyle = '#d6dcee';
    g.fillText(hud.sub, w / 2, by + 64 * u);
    g.restore();
  }
  // phase + caption
  g.textAlign = 'left';
  g.shadowColor = 'rgba(0,0,0,0.65)'; g.shadowBlur = 14 * u; g.shadowOffsetY = 3 * u;
  g.font = `900 ${40 * u}px system-ui, sans-serif`;
  g.fillStyle = hud.phase === 'CONTACT' || hud.phase === 'GLANCING CONTACT' ? '#ffd166'
    : hud.phase.startsWith('BAIL') ? '#8fd0ff' : '#eef1f8';
  g.fillText(hud.phase, 26 * u, h - 58 * u);
  g.font = `600 ${14.5 * u}px system-ui, sans-serif`; g.fillStyle = '#c6cee4';
  g.fillText('Active ragdolls · momentum contact · no canned hit animation', 26 * u, h - 30 * u);
  g.shadowBlur = 0; g.shadowOffsetY = 0;
  // slow-mo badge + clock
  g.textAlign = 'right';
  if (hud.timeScale < 0.6) {
    g.font = `900 ${15 * u}px system-ui, sans-serif`;
    const tw = g.measureText('SLOW-MO').width + 28 * u;
    g.fillStyle = '#ffd166';
    g.beginPath(); g.roundRect(w - 26 * u - tw, h - 86 * u, tw, 30 * u, 15 * u); g.fill();
    g.fillStyle = '#0b0e16'; g.fillText('SLOW-MO', w - 40 * u, h - 65 * u);
  }
  g.font = `700 ${13 * u}px system-ui, sans-serif`; g.fillStyle = '#8d97b5';
  g.fillText(`sim ${hud.t.toFixed(2)}s`, w - 26 * u, h - 30 * u);
  return { ...state, jpeg: compCanvas.toDataURL('image/jpeg', 0.88).split(',')[1] };
}

// ---------------------------------------------------------------- modes
const params = new URLSearchParams(location.search);
if (CAPTURE) {
  // Driven frame-by-frame by tools/capture.mjs for deterministic video.
  document.querySelectorAll('.hud').forEach((el) => { el.style.display = 'none'; });
  window.__chimera = {
    stepFrame,
    captureFrame,
    simulateAll,
    advanceFrame,
    reset,
    exportMotion: () => ({
      move: 'spear', version: 1, fps: 30,
      note: 'Joint world positions per output frame from the M-Endorphin chimera prototype. Physics-created motion, no canned clip.',
      joints: JOINTS, runs: RUNS.map((r) => r.label), frames: MOTION,
    }),
    state: () => ({ t: S.t, run: S.runIdx + 1, phase: S.phase, contacted: S.contacted, contactT: S.contactT, jumpT: S.jumpT }),
  };
  window.__ready = true;
} else {
  let playing = true, last = performance.now(), acc = 0;
  const btn = document.getElementById('replay');
  btn.style.display = 'block';
  btn.addEventListener('click', () => { MOTION.length = 0; reset(0); playing = true; });
  window.addEventListener('keydown', (e) => {
    if (e.code === 'Space') { e.preventDefault(); MOTION.length = 0; reset(0); playing = true; }
  });
  function loop(now) {
    requestAnimationFrame(loop);
    const dtReal = Math.min((now - last) / 1000, 0.1);
    last = now;
    if (!playing) return;
    acc += dtReal;
    while (acc >= 1 / 30) { stepFrame(); acc -= 1 / 30; }
    if (S.runIdx === RUNS.length - 1 && S.t >= S.cfg.duration) playing = false;
  }
  requestAnimationFrame(loop);
}
