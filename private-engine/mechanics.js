/* M-Endorphin private-engine mechanics (2026-12-22, working-in-game lane).
   PRIVATE USE ONLY. Vendor systems actually drive gameplay here:
   - PhySim environment (drag/gravity/buoyancy) + per-bone ragdoll params
     are applied to every joint's verlet velocity every substep.
   - ToriLLE joint-action states (relax/contract/extend/hold) scale the
     pose-motor torque per joint group by fighter state.
   - OpenDMS solver spine: Rapier preferred when its package is present;
     otherwise the in-repo verlet solver runs and is labelled as fallback.
   Provenance/licenses: see vendor_bridge.js + LICENSE_BOUNDARY.md. */
(function (global) {
  "use strict";
  var V = global.MEndorphinVendor ||
    (typeof require !== "undefined" ? require("./vendor_bridge.js") : null);
  if (!V) throw new Error("vendor_bridge.js must load before mechanics.js");

  var JOINT_GROUPS = {
    pelvis: "core", chest: "core", head: "core",
    shL: "arm", elL: "arm", haL: "arm", shR: "arm", elR: "arm", haR: "arm",
    hipL: "leg", kneeL: "leg", footL: "leg", hipR: "leg", kneeR: "leg", footR: "leg"
  };
  /* Fighter state -> ToriLLE joint actions per group. This is gameplay:
     a downed defender relaxes (limp ragdoll), a spearing attacker contracts
     core/arms (drive-through), a reversal extends the knee leg. */
  var STATE_ACTIONS = {
    stand:    { core: "hold",     arm: "hold",     leg: "hold" },
    run:      { core: "contract", arm: "contract", leg: "contract" },
    spearRun: { core: "contract", arm: "extend",   leg: "contract" },
    guideAtk: { core: "contract", arm: "contract", leg: "hold" },
    guideDef: { core: "relax",    arm: "relax",    leg: "relax" },
    down:     { core: "relax",    arm: "relax",    leg: "relax" },
    ko:       { core: "relax",    arm: "relax",    leg: "relax" },
    getup:    { core: "contract", arm: "extend",   leg: "contract" },
    stumble:  { core: "hold",     arm: "extend",   leg: "hold" },
    sell:     { core: "relax",    arm: "hold",     leg: "hold" },
    grappleAtk:{ core: "contract", arm: "contract", leg: "hold" },
    grappleDef:{ core: "hold",     arm: "extend",   leg: "contract" }
  };
  var TORQUE = { relax: 0.25, hold: 1.0, contract: 1.35, extend: 1.2 };

  function selectSolver() {
    if (global.RAPIER) return { id: "rapier", source: "OpenDMS @dimforge/rapier3d-compat (present)" };
    return { id: "verlet", source: "in-repo verlet (OpenDMS rapier pkg not bundled; labelled fallback)" };
  }

  function createEngine(opts) {
    opts = opts || {};
    var envName = opts.environment || "atmosphere";
    if (!V.ENVIRONMENTS[envName]) throw new Error("unknown environment " + envName);
    var stats = { substeps: 0, jointsDriven: 0, envApplications: 0,
                  torqueApplications: 0, solver: selectSolver(), environment: envName };
    var boneCache = {};
    function bone(joint, mass) {
      if (!boneCache[joint]) boneCache[joint] = V.boneParams({
        mass: mass || 1,
        gravityScale: joint === "head" ? 0.92 : 1,
        angularDamping: JOINT_GROUPS[joint] === "core" ? 0.08 : 0.04,
        linearDamping: 0.01
      });
      return boneCache[joint];
    }
    /* Called every physics substep for each fighter body (verlet p/prev).
       Mutates velocity (p-prev): PhySim drag + per-bone gravity scale,
       then ToriLLE torque scaling of pose-motor stiffness. */
    function preIntegrate(body, dt, state, masses) {
      var env = V.ENVIRONMENTS[envName];
      var actions = STATE_ACTIONS[state] || STATE_ACTIONS.stand;
      var dragK = Math.max(0, 1 - env.drag * dt); /* per-second drag */
      for (var joint in body.p) {
        var p = body.p[joint], pr = body.prev[joint];
        var b = bone(joint, masses && masses[joint]);
        var vx = (p[0] - pr[0]) * dragK * (1 - b.linearDamping * dt);
        var vy = (p[1] - pr[1]) * dragK;
        var vz = (p[2] - pr[2]) * dragK * (1 - b.linearDamping * dt);
        /* PhySim gravity/buoyancy delta vs the base -12.5 game gravity:
           apply only the environment's correction so tuning stays stable. */
        vy += env.gravity * dt * dt * (b.gravityScale - 1) * 1.275;
        if (env.buoyancy) vy += -env.gravity * env.buoyancy * dt * dt * 1.275;
        pr[0] = p[0] - vx; pr[1] = p[1] - vy; pr[2] = p[2] - vz;
        if (body.motorK && joint in body.motorK) {
          var act = actions[JOINT_GROUPS[joint]] || "hold";
          var base = body._mechBaseK && body._mechBaseK[joint];
          if (base === undefined || Math.abs(body.motorK[joint] - base * (body._mechTorque && body._mechTorque[joint] || 1)) > 1e-9) {
            base = body.motorK[joint];
            body._mechBaseK = body._mechBaseK || {}; body._mechBaseK[joint] = base;
          }
          body._mechTorque = body._mechTorque || {};
          body._mechTorque[joint] = TORQUE[act];
          body.motorK[joint] = Math.min(0.95, base * TORQUE[act]);
          stats.torqueApplications++;
        }
        stats.jointsDriven++;
      }
      stats.substeps++; stats.envApplications++;
      return stats;
    }
    /* Guide stiffness modulated by ToriLLE state actions (attacker
       contracts = stiffer drive; defender relaxes = looser sell). */
    function guideStiffness(kind, u) {
      var sa, sd;
      if (kind === "spear4") { sa = u < 0.15 ? 0.62 : u < 0.7 ? 0.34 : 0.52; sd = u < 0.15 ? 0.5 : u < 0.9 ? 0.16 : 0.3; }
      else { sa = u < 0.4 ? 0.55 : 0.4; sd = 0.78; }
      return { atk: Math.min(0.95, sa * TORQUE.contract),
               def: Math.min(0.95, sd * (kind === "spear4" ? TORQUE.relax + 0.55 : TORQUE.extend)) };
    }
    return { preIntegrate: preIntegrate, guideStiffness: guideStiffness,
             stats: stats, STATE_ACTIONS: STATE_ACTIONS, TORQUE: TORQUE,
             setEnvironment: function (n) { if (!V.ENVIRONMENTS[n]) throw new Error("unknown environment " + n); envName = n; stats.environment = n; } };
  }
  var api = { createEngine: createEngine, STATE_ACTIONS: STATE_ACTIONS, TORQUE: TORQUE };
  global.MEndorphinMechanics = api;
  if (typeof module !== "undefined" && module.exports) module.exports = api;
})(typeof window !== "undefined" ? window : globalThis);
