/* M-Endorphin private-engine vendor bridge (2026-12-22).
   PRIVATE USE ONLY - not for redistribution/sale. Provenance:
   OpenDMS MIT, ReEndorphin MIT, PhySim GPL-3.0-or-later,
   PhoriaSandbox GPL-3.0, ToriLLE GPL-3.0. Notices stay in vendor/. */
(function (global) {
  "use strict";
  var SOLVERS = [ // OpenDMS package.json dependency spine
    { id: "rapier", pkg: "@dimforge/rapier3d-compat" },
    { id: "mujoco", pkg: "@mujoco/mujoco" },
    { id: "jolt", pkg: "jolt-physics" },
    { id: "physx5", pkg: "physx-js-webidl" }
  ];
  // PhySim EnvironmentManager model: vacuum vs atmosphere drag.
  var ENVIRONMENTS = {
    vacuum:     { drag: 0.0,    gravity: -9.81 },
    atmosphere: { drag: 0.012,  gravity: -9.81 },
    fluid:      { drag: 0.35,   gravity: -9.81, buoyancy: 0.6 }
  };
  function applyEnvironment(body, presetName, dt) {
    var p = ENVIRONMENTS[presetName];
    if (!p) throw new Error("unknown environment: " + presetName);
    var k = Math.max(0, 1 - p.drag * dt * 60);
    body.vx *= k; body.vz *= k;
    body.vy = body.vy * k + p.gravity * dt * (1 - (p.buoyancy || 0));
    return body;
  }
  // PhySim per-bone ragdoll parameter model with validation.
  function boneParams(overrides) {
    var b = { mass: 1, gravityScale: 1, angularDamping: 0.05, linearDamping: 0.01 };
    Object.assign(b, overrides || {});
    ["mass","gravityScale","angularDamping","linearDamping"].forEach(function (f) {
      if (!isFinite(b[f]) || b[f] < 0) throw new Error("bad bone param " + f);
    });
    if (b.mass === 0) throw new Error("bone mass must be > 0");
    return b;
  }
  // ToriLLE joint-action model: discrete joint states -> torque scale.
  var JOINT_STATES = { relax: 0, contract: 1, extend: -1, hold: 0.5 };
  function mapJointActions(actions) {
    return actions.map(function (a) {
      if (!(a in JOINT_STATES)) throw new Error("unknown joint action: " + a);
      return JOINT_STATES[a];
    });
  }
  var COMPONENTS = {
    opendms:  { license: "MIT", path: "vendor/opendms/" },
    reendorphin: { license: "MIT", path: "vendor/reendorphin/",
      target: "Endorphin LE 2.7.1.7332, Windows 32-bit opengl32.dll" },
    physim:   { license: "GPL-3.0-or-later", path: "vendor/physim/" },
    phoria:   { license: "GPL-3.0", path: "vendor/phoria-sandbox/",
      assetsPrivateIndex: ["skate3", "gta", "ost", "voices", "skins"] },
    torille:  { license: "GPL-3.0", path: "vendor/torille/" }
  };
  var api = { SOLVERS: SOLVERS, ENVIRONMENTS: ENVIRONMENTS,
    applyEnvironment: applyEnvironment, boneParams: boneParams,
    mapJointActions: mapJointActions, COMPONENTS: COMPONENTS,
    PRIVATE_USE_ONLY: true };
  global.MEndorphinVendor = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
