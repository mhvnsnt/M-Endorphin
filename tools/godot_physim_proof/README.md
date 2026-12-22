# Godot 4.6 / Jolt ragdoll proof (lane 2 equivalent)

Authored project matching vendored PhySim engine settings (Godot 4.6,
Forward Plus, Jolt Physics, damp 0). Two 15-body pin-jointed ragdolls,
spear charge 5.1 m/s, 240 frames @60 Hz.

Run (Godot 4.6 stable):
`godot --headless --path . -- env=vacuum|atmosphere|fluid` — exit 0 = PASS,
prints PROOF_START / RESULT JSON / PASS line per environment.
See `docs/lane23-godot-opendms.md` and `proof/lane2-godot46-jolt-proof.log`.

— Muse Cape (lane2/3 godot+opendms)
