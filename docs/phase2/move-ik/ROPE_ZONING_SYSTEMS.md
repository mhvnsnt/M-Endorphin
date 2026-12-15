<!-- Lane G, phase 2 move-ik. Coordinator: insert into
     docs/MOVE_CREATION_SYSTEM.md as new Part 2A (after Part 1 core
     systems, before Part 2 recipes) or land as docs/ROPE_ZONING_SYSTEMS.md
     cross-referenced from MOVE_CREATION_SYSTEM §1.1/§1.4 and
     MOVE_IK_CATALOGUE §6/§7. Append/insert as-is. -->

# Rope, springboard, apron, turnbuckle and zoning systems

Date: 2026-12-15 (owner expansion 11:24 CST, Lane G)

Ropes are not scenery and position is not decoration. Rope rebound
creates entries, springboard launch is a timed physical skill, the
apron is a balance zone with a floor under it, and where both bodies
are — relative position, facing, height, ring zone — decides which
moves exist and how their IK adapts. This document designs those
systems on held data, with gaps named honestly.

## 1. Held rope/ring data (exact, from inventory Lane E)

Decoded Havok, 170 2K26 `.hkt` files (SDK 20250100) →
`havok_170_files_physics.json`, in Bannon-game
`top-rope/docs/decoded/2k-physics/` (+ 443 2K22 files, crosswalk CSVs
in `~/workspace/top-rope-crosswalks/`):

| Item | Held value |
|---|---|
| Ring mat | 50 kg slider, ±0.08 m travel, friction 1.75 |
| Ring posts | ±2.118 m |
| Ring layout | 12 ropes / 12 turnbuckles |
| Rope collision capsule | r = 0.099 m × 5.8 m, friction 0, restitution 0.3984 (2K22 `ring_break` value) |
| Rope rig (2K26) | 25 bones, 0.208 m apart |
| Rope heights | 0.4531 / 0.9031 / 1.3531 m (bottom/middle/top) |
| Broken-rope droop | Measured (decoded set) |
| Arena model | `arena2k26.glb` 14 MB in old Bannon; **missing in Bannon-game** (404 → procedural fallback, root cause on record; sync job exists) |

**Not held, stated plainly:** rope stiffness / damping / tension are
**not in any held data file** (searched; list in
`rope_physics_summary.json`) — they are compiled-code behaviour in
retail. Stand-in measured kit from BANNON work: 17-node chains,
0.056 m sag, 0.2 m bow. Those are [TUNE] starting values, not retail
numbers. Fetch/extraction job: `FETCH_JOBS_ADDITION.md` R1.

## 2. Rope elasticity and rebound timing

Model: each rope is a chain of nodes (start 17 nodes/rope [TUNE],
matching BANNON kit; 25-bone rig is the visual/skinning reference
[HELD]) with distance constraints + bending stiffness, endpoints
anchored at turnbuckles, collision capsule r=0.099 m [HELD] swept
along chain. Bodies contact ropes as ordinary physics bodies:
impulse in, deflection, rebound out. No scripted bounce animation.

- **Irish whip / rope run:** defender thrown into ropes deflects
  chain, rebound returns speed opposite direction scaled by
  restitution + chain stiffness [TUNE around held 0.3984 capsule
  restitution as starting point]; attacker clothesline/spear entry
  timing is read off actual rebound velocity — early/late arrival is
  player skill, whiff/stuff outcomes emerge.
- **Rope lean / drape:** body weight sags chain (0.056 m sag [TUNE]
  unloaded baseline); draped defender is a zoning state (see §5):
  moves against draped opponent unlock (chops, running strike),
  rope-break grip available to defender hand.
- **Rope shake:** impulse applied to chain by defender/attacker
  shaking — breaks springboard foot plant, unbalances apron/top-rope
  opponent. Same chain solver, no special case.
- **Rebound timing window:** catalogue zoning declares entry window
  in terms of defender rebound speed/position, not frames: e.g.
  clothesline clean window = defender rebounding toward attacker
  above jog band (MOVE_CREATION §1.1 speed bands). Guide clock bends
  (§3.4) if rebound is slower than guide expects.
- **Stiffness:** rope contact dents body stiffness dynamic-active at
  contact chain; rebound launch brief stiff-authored legs if player
  drives off; tangled in ropes = dynamic struggle + grab-for-support.
- **Rope break:** chain node force past threshold → rope breaks,
  droop state [HELD measured droop]; broken side zoning changes
  (no rebound/springboard that side until reset).

Tuning knobs [TUNE]: `rope_stiffness`, `rope_damping`,
`rope_restitution` (init 0.3984 [HELD capsule]), `rope_sag`,
`rope_break_force`. Proof: whip-rebound-clothesline timing video in
`PROOF_ORDER.md` run set 3.

## 3. Springboard launch (rope tension + foot-placement IK)

Springboard = loading the rope chain with body weight and timing
extension with rebound. Signature in catalogue §6; mechanics here:

1. **Foot plant IK:** foot targets on rope line (top rope 1.3531 m
   or middle 0.9031 m [HELD heights]); plant accepted when toe
   contact + relative speed low (held foot rule adapted: toe <3 cm,
   <0.15 m/s [HELD rule, TUNE adaptation to moving rope]). Foot is
   constrained to chain node — as rope deflects, foot follows rope,
   not world. Slip check: tangential force vs friction (rope capsule
   friction 0 [HELD] means grip comes from foot wrap/constraint
   model [TUNE], stated openly — retail value not held).
2. **Load:** crouch deflects chain downward/outward; stored
   deflection + leg extension = launch energy. Deeper load = higher
   launch, longer timing risk (defender moves, rope shake).
3. **Launch timing:** extension synced to chain rebound phase gives
   full height/distance; early/late extension loses energy visibly —
   short flight, low catch, honest failure. Input timing skill,
   measured in proof log as extension-vs-rebound phase offset.
4. **Hand release:** optional top-rope hand grip (balance) must
   release at/before launch; holding on converts launch into swing/
   hang state (valid outcome, different move).
5. **Flight handoff:** at launch, destination move guide takes over
   (rana/clothesline/450/spear wrap signature preserved); trajectory
   committed, shape controlled (bail grammar §1.2–1.3).
6. **Failure modes:** foot slip → crotch rope / fall to apron/floor;
   rope shake during load → plant breaks; defender out of zone →
   flight to empty mat, self-damage sell.

## 4. Apron edge and turnbuckle zones

- **Apron:** narrow strip outside ropes (exact dimensions from held
  arena GLB at sync/extraction — not guessed here). Balance model:
  support polygon = apron strip; centre-of-mass margin small;
  hand-on-rope/post grip widens effective margin (grip constraint).
  Apron moves (catalogue §7) declare edge distance in zoning.
  Fall from apron = floor impact (harder surface, §1.8), brace/
  protect behaviours, possible table/steps contact.
- **Turnbuckle/corner:** post at ±2.118 m [HELD]; corner zone =
  within reach of post/pads. Top-rope perch: feet on top rope at
  corner (rope chain stiffer near anchor — chain solver gives this
  free), hand on post; launch as diving entry. Corner-trapped
  defender zoning unlocks corner moves, blocks retreat (zoning
  advantage, UFC cage-pressure analogue).
- **Outside/floor:** floor, ramp, steps, barricade zones; diving
  moves to floor, apron grapples to floor, count-out rules layer
  reads zone state. Surface table §1.8 applies.

## 5. Zoning / positioning layer

The layer that answers, every step: **where are both bodies, what
moves exist here, and how does IK adapt?**

### 5.1 Inputs (held data first)

- **Paired alignment [HELD]:** `J_Opponent` joint in attacker clip =
  receiver placement, exact (976 moves p-track, 679 `_root` offset,
  33 neither; verified 0.0 cm/frame sample). Zoning tolerance starts
  from guide `alignment` block (DYNAMIC_MOVE_LAYER §2:
  relative_pos, relative_yaw, tolerances, facing).
- **CharacterPositionerData / Presets [HELD raw, semantics
  unproven]:** jsfb 4,408 B / 3,456 B, structural decode (vec 9/31,
  vec 41), decoded dumps on WWE-2k-repo main. Presumed retail
  positioning presets; **do not claim semantics until decoded** —
  extraction job R4. GameplayData jsfb (bf01 533,856 B / bf03
  535,628 B) structural only, same caution. JaseSolution jsfb ×2
  (7,864 B) held. MirrorMoves.jsfb missing (in fg-01) — fetch job.
- **Contact rules [HELD]:** hand arm-IK within 5 cm of partner;
  foot plant toe <3 cm, <0.15 m/s.
- **UFC clinch/ground positions:** position graph (`UFC_LAYER.md`):
  clinch (single/double collar, over-under, front headlock), ground
  (guard, half, side, mount, back), Pride-era positions where rules
  allow. No EA UFC retail held; graph seeded from held 2K grapple/
  submission clips + XXXSL BJJ mode, UFC material [FETCH].

### 5.2 Zone model

Ring zones: **centre, ropes (lean/drape/rebound), apron, turnbuckle/
corner, outside/floor**, plus relative state: distance band,
facing (front/back/side), height delta (standing/elevated/down/
airborne), defender state (standing, staggered, down, draped,
cornered, clinch, ground position node).

Each catalogue move declares zoning window over these; layer
computes availability live:

- **In window:** move guide offered; IK targets as extracted.
- **Edge of window:** move offered degraded — reach/step-in added,
  grip quality poor (§3.3 grading), guide clock bends; outcome
  visibly muscled/glancing.
- **Out of window:** move not offered as that move; input produces
  nearest honest action (step-in, shove, clinch entry, whiff) —
  never teleport into alignment. HUD/prompt shows available moves
  for current zone (labelled controls, standing rule).

### 5.3 IK adaptation by position

- **Body-relative anchors** (§2 schema): hand/foot targets stored
  relative to defender body part / rope / apron edge, so taller/
  heavier/off-balance defender, draped-in-ropes defender, apron-edge
  defender all adapt through anchor + physics, not new clips.
- **Height adaptation:** elevated attacker (apron/top rope) vs
  standing/down defender shifts catch targets down-line; springboard
  flight length from actual launch energy.
- **Facing adaptation:** front/back/side variants are separate
  catalogue signatures where retail has separate moves; mirror via
  MirrorMoves data when fetched, else extracted left/right guides —
  never silently mirrored if retail treats them differently.
- **Zone conversion:** same guide, different zone = different
  outcome (suplex centre = mat impact; suplex apron = floor impact;
  throw near ropes = rebound/tangle). Conversion emerges from
  physics + zone state, recorded in proof logs.

### 5.4 Grapple advantage from position (UFC layer tie-in)

Position context feeds advantage: cornered/draped defender, clinch
dominance, ground top position raise attacker guide rate/muscle
caps and widen counter windows; defender near ropes gains rope-
break/rope-grab escapes. Shown on HUD, never hidden dice
(UFC_LAYER §2.4 rule).

## 6. What is missing (named, not hidden)

Rope tension/stiffness retail values, CharacterPositionerData
semantics, MirrorMoves, apron exact dimensions in wired arena,
springboard/apron clip effector extraction, UFC/Pride position
material. Ranked jobs: `FETCH_JOBS_ADDITION.md` (this lane).
