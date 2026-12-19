# M-Endorphin arena physics + climbing (lane 2/3, Dec 18 2026)
No video rendered, nothing landed in repo (per task).

- `arena_physics.py` — rope taut-string catenary/spring tension deflection+
  rebound energy, mat/apron spring-damper depression, turnbuckle pad
  compression, post rigidity. Held 2K values used where found in workspace
  docs (rope heights 0.4531/0.9031/1.3531 m, capsule r 0.099 m friction 0
  restitution 0.3984, posts ±2.118 m, mat 50 kg slider ±0.08 m friction
  1.75); tension/stiffness NOT held anywhere searched — labelled [EST].
- `climb_guides_source_exact.npz` + `climb_guides.json` — 13/13 climb/rope/
  corner/apron guides extracted source-exact, 30→60 Hz, error 0.
- `beats.npz` + `beats.json` — 9 beats with gate metrics (deflection m,
  rebound m/s, mat depression m, pad compression m, source error 0):
  middle-rope climb slice, middle-rope draped recovery, top-rope/turnbuckle
  climb, IYO rope climb, grab top rope corner, rope lean rebound +
  springboard (physics-only, no springboard-named guide held), mat
  depression German + Brainbuster (created-variant npz), pad compression.
- `INPUTS_CLIMBING.md` — FILE-GIVEN vs INFERRED input map, state machine
  standing→apron→middle→top, interrupt/reversal windows.
- `build_beats.py` — reproducible builder (uses target_guides_cache.json.gz).
