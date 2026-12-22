# Everything working in-game (2026-12-22)
Private use only. Mechanics actually drive gameplay, not just wired:
- private-engine/mechanics.js loaded before game code in playable +
  playable3d; MECH.preIntegrate runs every physics substep both fighters:
  PhySim environment drag/gravity/buoyancy + per-bone params on verlet
  velocity; ToriLLE joint-action torque by state (down=relax limp,
  spearRun/guideAtk=contract, getup=extend); OpenDMS solver select
  (Rapier when pkg present, verlet fallback labelled).
- Proof: node tools/mechanics_proof.js 9/9 (env ordering vacuum>
  atmosphere>fluid, torque motorK 0.675 contract / 0.125 relax).
- Rapier: tools/rapier_proof.js PASS with @dimforge/rapier3d-compat
  0.21.0 — spear-charge body collides, defender driven (contact step 26).
- FiveM: client.lua PlayGuide bone-driving (15-bone map, interpolation,
  world transform, reversal guide included); tools/fivem_harness.py 5/5
  simulated (11,940 joint-targets). Live FiveM server run still owed;
  adapters remain 0/4 live-proven until then.
- Visual: proof/dec22-working-{spear4,rev938}-contact.svg real frames.
- Blockers: Godot 4 free ~66MiB (match PhySim project version first);
  OpenDMS npm reachable; ReEndorphin hard-blocked on legit Endorphin LE
  binary (substitute Rapier DMS); Phoria native -> Rapier WASM port;
  ToriLLE Toribash native Linux exists but RAM/GUI, env reimplemented
  in mechanics.js. Queue53 guides: registry wiring verified Dec22
  coverage lane; fresh per-guide visual proof still owed beyond proven set.
