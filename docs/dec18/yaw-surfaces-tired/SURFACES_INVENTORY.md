# Surfaces / friction / sound inventory — held vs missing (Dec 18, 2026)

Owner order 21:12 CST: pull ALL surfaces/friction points from WWE 2K26
files held (mat, apron, floor, concrete, post metal, ropes, steps,
announce table), friction values, zoning, impact sounds + timing/trigger,
running footstep sounds/timing. No invented values.

## Held (file-given / measured)
- Arena geometry/materials in Bannon-game base (2K26 arena GLBs, ring,
  ropes, apron, posts) — zoning by geometry: canvas inside ropes, apron
  outside ropes, floor ringside, posts at corners. Decoded Havok rope/mat
  material noted in held-material inventory (phase 1).
- Animation contact geometry measured from source joints (foot plants,
  landing frames, pelvis heights) — trigger timing from contact, e.g.
  Rocket Kick foot contact f23, German back contact f151.
- Source tired lay-out branches (222 both-down; 132 gate-pass; 14 full
  lay-out gate-pass) with family census.
- Weapons/props held list (59 weapons, chair/table states) from phase-2
  weapons audit — table/chair/steps exist as props, no friction values.

## Missing (exact, not invented)
- 2K26 friction coefficients per surface: NOT held in any searched repo
  (no physics material table found). Values in yaw_physics.py are labelled
  literature estimates.
- 2K26 impact/footstep audio assets + Wwise/FMOD banks/events: NOT held.
  Proof audio is labelled synthesis; trigger system is ours (contact
  impulse threshold + surface switch + RTPC intensity, Wwise/FMOD pattern).
- 2K26 stamina/tired trigger values: 0 hits in held maps (prior variant
  audit). Tired trigger is our stamina system, labelled.
- Surface zoning data file (material IDs per arena mesh): not held;
  zoning currently geometric (inside/outside ropes, ringside, post/step/
  table prop volumes). Fetch job: arena material/physics tables from
  decoded 2K26 files when banks/materials pulled.

## Wired now (yaw_physics.py SURFACES)
mat, apron, floor, concrete, post, ropes, table, steps: mu_s/mu_k/e
(labelled estimates), zone, impact sound, footstep sound. Spin/slide
friction by landing surface; impact trigger j_n>=120 N s; footstep
trigger foot plant. Proof: German hard on mat/apron/concrete/post —
yaw 60/63/56 deg, slide differs, sound voice differs per surface.
