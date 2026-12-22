/* Lane 3 proof: OpenDMS solver spine actually simulates, standalone.
   Same spear-charge scenario in every solver: attacker body (3.2 kg,
   r=0.16 m) at x=-2, h=0.95, vx=5.1 m/s into defender at x=0.5, ground
   plane, gravity 9.81, 240 steps @ 60 Hz. Versions are the ranges in
   vendor/opendms/package.json (rapier ^0.14.0, mujoco ^3.16.0,
   jolt-physics ^1.1.0). No vendor code is imported or run.
   Run: npm install && node proof.mjs   (exit 0 = all solvers PASS) */
import { readFileSync } from "node:fs";

const STEPS = 240;
const results = [];
function version(pkg) {
  try {
    return JSON.parse(readFileSync(new URL(
      `./node_modules/${pkg}/package.json`, import.meta.url), "utf8")).version;
  } catch { return "?"; }
}
function record(solver, pkg, contactStep, atk, def) {
  const defDx = def[0] - 0.5;
  const finite = [...atk, ...def].every(Number.isFinite);
  const pass = finite && contactStep > 0 && defDx > 0.1;
  const r = { solver, pkg, version: version(pkg), steps: STEPS,
    contactStep, atk: atk.map(v => +v.toFixed(4)),
    def: def.map(v => +v.toFixed(4)), defDx: +defDx.toFixed(4), pass };
  results.push(r);
  console.log(`${pass ? "PASS" : "FAIL"} ${solver}@${r.version} ` +
    `contactStep=${contactStep} atk=[${r.atk}] def=[${r.def}] defDx=${r.defDx}`);
  return r;
}

async function rapier() {
  const RAPIER = (await import("@dimforge/rapier3d-compat")).default;
  await RAPIER.init();
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.timestep = 1 / 60;
  const ground = world.createRigidBody(
    RAPIER.RigidBodyDesc.fixed().setTranslation(0, -0.1, 0));
  world.createCollider(RAPIER.ColliderDesc.cuboid(10, 0.1, 10), ground);
  const mk = (x, vx) => {
    const b = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic()
      .setTranslation(x, 0.95, 0).setLinvel(vx, 0, 0));
    world.createCollider(RAPIER.ColliderDesc.ball(0.16).setMass(3.2), b);
    return b;
  };
  const atk = mk(-2, 5.1), def = mk(0.5, 0);
  let contact = -1;
  for (let i = 0; i < STEPS; i++) {
    world.step();
    if (contact < 0 && Math.abs(def.translation().x - 0.5) > 0.01) contact = i;
  }
  const a = atk.translation(), d = def.translation();
  record("rapier", "@dimforge/rapier3d-compat", contact,
    [a.x, a.y, a.z], [d.x, d.y, d.z]);
}

async function mujoco() {
  const loadMujoco = (await import("@mujoco/mujoco")).default;
  const mj = await loadMujoco();
  // MuJoCo is z-up: height is qpos z. Free joints: 7 qpos / 6 qvel each.
  const xml = `<mujoco><option timestep="0.0166667" gravity="0 0 -9.81"/>
    <worldbody><geom name="ground" type="plane" size="10 10 0.1"/>
    <body name="atk" pos="-2 0 0.95"><freejoint/>
      <geom type="sphere" size="0.16" mass="3.2"/></body>
    <body name="def" pos="0.5 0 0.95"><freejoint/>
      <geom type="sphere" size="0.16" mass="3.2"/></body>
    </worldbody></mujoco>`;
  const model = mj.MjModel.from_xml_string(xml);
  const data = new mj.MjData(model);
  data.qvel[0] = 5.1;
  let contact = -1;
  for (let i = 0; i < STEPS; i++) {
    mj.mj_step(model, data);
    if (contact < 0 && Math.abs(data.qpos[7] - 0.5) > 0.01) contact = i;
  }
  record("mujoco", "@mujoco/mujoco", contact,
    [data.qpos[0], data.qpos[2], data.qpos[1]],
    [data.qpos[7], data.qpos[9], data.qpos[8]]);
  data.delete(); model.delete();
}

async function jolt() {
  const initJolt = (await import("jolt-physics")).default;
  const Jolt = await initJolt();
  const NON_MOVING = 0, MOVING = 1;
  const objectFilter = new Jolt.ObjectLayerPairFilterTable(2);
  objectFilter.EnableCollision(NON_MOVING, MOVING);
  objectFilter.EnableCollision(MOVING, MOVING);
  const bp = new Jolt.BroadPhaseLayerInterfaceTable(2, 2);
  bp.MapObjectToBroadPhaseLayer(NON_MOVING, new Jolt.BroadPhaseLayer(0));
  bp.MapObjectToBroadPhaseLayer(MOVING, new Jolt.BroadPhaseLayer(1));
  const settings = new Jolt.JoltSettings();
  settings.mObjectLayerPairFilter = objectFilter;
  settings.mBroadPhaseLayerInterface = bp;
  settings.mObjectVsBroadPhaseLayerFilter =
    new Jolt.ObjectVsBroadPhaseLayerFilterTable(bp, 2, objectFilter, 2);
  const iface = new Jolt.JoltInterface(settings);
  const bi = iface.GetPhysicsSystem().GetBodyInterface();
  const mk = (shape, x, y, motion, layer, vx) => {
    const cs = new Jolt.BodyCreationSettings(shape, new Jolt.RVec3(x, y, 0),
      new Jolt.Quat(0, 0, 0, 1), motion, layer);
    if (motion === Jolt.EMotionType_Dynamic) {
      cs.mOverrideMassProperties =
        Jolt.EOverrideMassProperties_CalculateInertia;
      cs.mMassPropertiesOverride.mMass = 3.2;
    }
    const body = bi.CreateBody(cs);
    bi.AddBody(body.GetID(), Jolt.EActivation_Activate);
    if (vx) body.SetLinearVelocity(new Jolt.Vec3(vx, 0, 0));
    return body;
  };
  mk(new Jolt.BoxShape(new Jolt.Vec3(10, 0.1, 10)), 0, -0.1,
    Jolt.EMotionType_Static, NON_MOVING, 0);
  const atk = mk(new Jolt.SphereShape(0.16), -2, 0.95,
    Jolt.EMotionType_Dynamic, MOVING, 5.1);
  const def = mk(new Jolt.SphereShape(0.16), 0.5, 0.95,
    Jolt.EMotionType_Dynamic, MOVING, 0);
  let contact = -1;
  for (let i = 0; i < STEPS; i++) {
    iface.Step(1 / 60, 1);
    if (contact < 0 && Math.abs(def.GetPosition().GetX() - 0.5) > 0.01)
      contact = i;
  }
  // GetPosition returns a reused temp: extract scalars before next call.
  const ap = atk.GetPosition(), a = [ap.GetX(), ap.GetY(), ap.GetZ()];
  const dp = def.GetPosition(), d = [dp.GetX(), dp.GetY(), dp.GetZ()];
  record("jolt", "jolt-physics", contact, a, d);
}

async function rapierRagdoll() {
  // Expanded equivalent: two 15-body spherical-jointed ragdolls (same
  // joint/mass table as private-engine mechanics + Godot proof).
  const RAPIER = (await import("@dimforge/rapier3d-compat")).default;
  await RAPIER.init();
  const JOINTS = ["pelvis","chest","head","shL","elL","haL","shR","elR","haR",
    "hipL","kneeL","footL","hipR","kneeR","footR"];
  const MASS = {pelvis:3.2,chest:3,head:1.1,shL:.8,elL:.55,haL:.4,shR:.8,
    elR:.55,haR:.4,hipL:1,kneeL:.7,footL:.5,hipR:1,kneeR:.7,footR:.5};
  const OFF = {pelvis:[0,0,0],chest:[0,.45,0],head:[0,.85,0],shL:[-.25,.35,0],
    elL:[-.5,.1,0],haL:[-.65,-.15,0],shR:[.25,.35,0],elR:[.5,.1,0],
    haR:[.65,-.15,0],hipL:[-.15,-.45,0],kneeL:[-.18,-.85,0],
    footL:[-.18,-1.2,0],hipR:[.15,-.45,0],kneeR:[.18,-.85,0],
    footR:[.18,-1.2,0]};
  const LINKS = [["pelvis","chest"],["chest","head"],["chest","shL"],
    ["shL","elL"],["elL","haL"],["chest","shR"],["shR","elR"],["elR","haR"],
    ["pelvis","hipL"],["hipL","kneeL"],["kneeL","footL"],["pelvis","hipR"],
    ["hipR","kneeR"],["kneeR","footR"]];
  const world = new RAPIER.World({ x: 0, y: -9.81, z: 0 });
  world.timestep = 1 / 60;
  const ground = world.createRigidBody(
    RAPIER.RigidBodyDesc.fixed().setTranslation(0, -0.1, 0));
  world.createCollider(RAPIER.ColliderDesc.cuboid(10, 0.1, 10)
    .setCollisionGroups((1 << 16) | (2 | 4)), ground);
  const fig = (ox, vx, member, filter) => {
    const bodies = {};
    for (const j of JOINTS) {
      const b = world.createRigidBody(RAPIER.RigidBodyDesc.dynamic()
        .setTranslation(ox + OFF[j][0], 1.35 + OFF[j][1], OFF[j][2])
        .setLinvel(vx, 0, 0).setLinearDamping(0.05));
      world.createCollider(RAPIER.ColliderDesc
        .ball(j === "pelvis" || j === "chest" ? 0.16 : 0.09)
        .setMass(MASS[j]).setFriction(0.8)
        .setCollisionGroups((member << 16) | filter), b);
      bodies[j] = b;
    }
    for (const [a, c] of LINKS) {
      const mid = OFF[a].map((v, i) => (v + OFF[c][i]) / 2);
      const anchor = j => ({ x: mid[0] - OFF[j][0], y: mid[1] - OFF[j][1],
        z: mid[2] - OFF[j][2] });
      world.createImpulseJoint(
        RAPIER.JointData.spherical(anchor(a), anchor(c)),
        bodies[a], bodies[c], true);
    }
    return bodies;
  };
  const atk = fig(-2, 5.1, 2, 1 | 4), def = fig(0.5, 0, 4, 1 | 2);
  let contact = -1;
  for (let i = 0; i < STEPS; i++) {
    world.step();
    if (contact < 0 && Math.abs(def.pelvis.translation().x - 0.5) > 0.05)
      contact = i;
  }
  const a = atk.pelvis.translation(), d = def.pelvis.translation();
  record("rapier-ragdoll15", "@dimforge/rapier3d-compat", contact,
    [a.x, a.y, a.z], [d.x, d.y, d.z]);
}

for (const [name, fn] of [["rapier", rapier], ["mujoco", mujoco],
    ["jolt", jolt], ["rapier-ragdoll15", rapierRagdoll]]) {
  try { await fn(); }
  catch (e) {
    results.push({ solver: name, pass: false, error: String(e && e.message || e) });
    console.log(`FAIL ${name} error=${e && e.message || e}`);
  }
}
console.log("RESULT " + JSON.stringify(results));
const pass = results.filter(r => r.pass).length;
console.log(`SOLVER PROOF: ${pass}/${results.length} PASS`);
process.exit(pass === results.length ? 0 : 1);
