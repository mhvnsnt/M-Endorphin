# OpenDMS solver-spine proof (lane 3)

Standalone wiring of the OpenDMS solvers at `vendor/opendms/package.json`
version ranges — Rapier, MuJoCo, Jolt, plus an expanded 15-body Rapier
ragdoll — same spear-charge scenario in each, 240 steps @60 Hz.
No vendor code imported or run.

Run: `npm install && node proof.mjs` — exit 0 = 4/4 PASS.
See `docs/lane23-godot-opendms.md` and `proof/lane3-opendms-solvers-proof.log`.

— Muse Cape (lane2/3 godot+opendms)
