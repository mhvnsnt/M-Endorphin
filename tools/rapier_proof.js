/* OpenDMS solver spine proof: Rapier rigid bodies actually simulate.
   Needs @dimforge/rapier3d-compat (npm i). Exit 2 = pkg absent (labelled). */
"use strict";
let RAPIER;
try { RAPIER = require("@dimforge/rapier3d-compat"); }
catch (e) { console.log("SKIP rapier pkg absent — verlet fallback in mechanics.js"); process.exit(2); }
(async () => {
  await RAPIER.init();
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  const ground = world.createRigidBody(RAPIER.RigidBodyDesc.fixed().setTranslation(0, -0.1, 0));
  world.createCollider(RAPIER.ColliderDesc.cuboid(10, 0.1, 10), ground);
  // attacker pelvis body with spear-charge velocity, defender standing
  const atk = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(-2, 0.95, 0).setLinvel(5.1, 0, 0));
  world.createCollider(RAPIER.ColliderDesc.ball(0.16).setMass(3.2), atk);
  const def = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic().setTranslation(0.5, 0.95, 0));
  world.createCollider(RAPIER.ColliderDesc.ball(0.16).setMass(3.2), def);
  let contactStep = -1;
  for (let i = 0; i < 240; i++) {
    world.step();
    const a = atk.translation(), d = def.translation();
    if (contactStep < 0 && Math.abs(d.x - 0.5) > 0.01) contactStep = i;
    if (i === 239) console.log(`atk x=${a.x.toFixed(3)} y=${a.y.toFixed(3)} def x=${d.x.toFixed(3)} y=${d.y.toFixed(3)} contactStep=${contactStep}`);
  }
  const d = def.translation();
  const ok = contactStep > 0 && d.x > 0.6 && d.y > 0 && d.y < 1.2;
  console.log(ok ? "PASS rapier spear-charge collision drives defender" : "FAIL rapier collision");
  process.exit(ok ? 0 : 1);
})();
