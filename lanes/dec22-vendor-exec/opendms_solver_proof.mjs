// Lane A solver proof using OpenDMS's own installed dependency
// (@dimforge/rapier3d-compat, vendor/opendms/package.json). Run from the
// OpenDMS checkout so node_modules resolves: node <this file> with cwd there,
// or set OPENDMS_DIR. — Muse Cape (lane A vendor)
import { createRequire } from 'node:module';
const dir = process.env.OPENDMS_DIR || process.cwd();
const require = createRequire(dir + '/package.json');
const RAPIER = require('@dimforge/rapier3d-compat');
await RAPIER.init();
const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
// ground
world.createCollider(RAPIER.ColliderDesc.cuboid(50, 0.5, 50).setTranslation(0, -0.5, 0));
// 15 capsule bodies (mirrors PhySim 15-bone count) dropped from y=3..4.9
const bodies = [];
for (let i = 0; i < 15; i++) {
  const rb = world.createRigidBody(
    RAPIER.RigidBodyDesc.dynamic().setTranslation((i % 5) * 0.4 - 0.8, 3 + i * 0.13, Math.floor(i / 5) * 0.4 - 0.4));
  world.createCollider(RAPIER.ColliderDesc.capsule(0.2, 0.12).setDensity(1), rb);
  bodies.push(rb);
}
const y0 = bodies.map(b => +b.translation().y.toFixed(3));
for (let s = 0; s < 240; s++) world.step();
const ys = bodies.map(b => b.translation().y).sort((a, b) => a - b);
const finite = ys.filter(Number.isFinite).length;
console.log(`SOLVER rapier bodies=15 steps=240 finite=${finite}/15`);
console.log(`SOLVER y0_first=${y0[0]} y_min=${ys[0].toFixed(3)} y_median=${ys[7].toFixed(3)} y_max=${ys[14].toFixed(3)}`);
console.log(`SOLVER sleeping=${bodies.filter(b => b.isSleeping()).length}/15`);
if (finite !== 15 || ys[14] > 2) process.exit(2);
