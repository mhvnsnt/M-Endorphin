# Dynamic Variation System — buildable spec: any move from rope walk / springboard / dive

M-Endorphin phase 4, lane D. Owner orders Dec 15, 2026 17:06 + 17:08 CST
(`VERBATIM_1706.md`): after ALL base animations work with real physics,
create dynamic variations not in 2K — any move from rope walk, any move
from springboard, any move from dive; real physics from Endorphin /
WWE 2K26 / UFC 6 class / Gang Beasts / Human Fall Flat / any source that
helps. Every limit below is a job with a build and an acceptance test.

Builds on: `docs/DYNAMIC_MOVE_LAYER.md` (guide vs body, schema, muscle
model, interrupts), `docs/MOVE_CREATION_SYSTEM.md`, `docs/phase2/
benchmark/ANY_MOVE_SYSTEM.md` (IK signature), `docs/phase2/toribash/
TORIBASH_SYSTEM.md` (joint states), `docs/UFC_LAYER.md` (transitions).
Target runtime for first builds: `playable3d/` (Three.js, main 34813d8).

## 0. Gate and current build state (facts the builds start from)

- Gate: a move enters variation builds only when its grounded base form
  is base-exact on both models with physics on top (Source Animation
  Law), measured by guide tracking error + side-by-side eye-check video.
  Spear 4 (motion 42596) is through the gate: mean joint error ~6–9 cm
  both bodies in playable3d capture log. Motion 938 opponent REVERSAL
  branch of "Spear opp on Apron" is through as the reversal exemplar.
  Every other family: base build first (phase-4 anim lanes), variation
  build queued behind it per move — parallel across moves, never
  blocked globally by the slowest family.
- Playable3d dive today is scripted (`startDive`, `case 'dive'`: root
  lerp `diveFrom→diveTo`, fixed backflip pitch, sine height). Build V1
  replaces it with simulated flight. Acceptance includes no visual
  regression vs current 3D dive on checked video (no shortcut
  regressions, 14:50 CST).
- Guide format today (`playable3d/guides.js`): `window.GUIDES[kind] =
  {name, move_id, label, relative_pos, relative_yaw_deg, facing_check,
  frames:[{t, a:{15 joints}, d:{15 joints}}]}` at 15 Hz, guide space
  x fwd / y up / z right, defender placed by J_Opponent. All structures
  below extend this format additively; nothing breaks existing guides.

## 1. The composition (what gets built)

Variation = **launch state** (simulated body at feet-off) + **move
guide** (same extracted guide as grounded base) retargeted airborne +
**physics carry** (gravity/momentum/grips/contact decide outcome).
No new hand-tooled animation anywhere in the system.

### 1.1 LaunchState record (new, `playable3d/variation.js`)

Snapshot from the live body at last foot contact / rope release; never
authored:

```jsonc
{
  "kind": "rope_walk|springboard|dive|apron|turnbuckle",
  "t_launch": 0.0, "root_pos": [0,0,0], "root_vel": [0,0,0],
  "root_ang_vel": [0,0,0], "facing_yaw_deg": 0,
  "pose": { /* 15 guide joints, world xyz */ },
  "joint_vel": { /* per joint xyz */ },
  "support": { "surface": "top_rope|mid_rope|apron|mat|turnbuckle_pad",
               "rope_deflection_m": 0.0, "rope_return_vel": [0,0,0],
               "entry_speed_mps": 0.0 },
  "stamina": 1.0, "damage": 0.0
}
```

Implementation: `captureLaunch(fighter, kind)` reads `fighter.body.p`
+ per-joint velocity (add velocity tracking to Ragdoll if absent —
job V1a, acceptance: logged joint_vel matches finite-difference of
positions within 5% over a jump). LaunchState is written into the
capture log for every variation attempt (proof conditions automatic).

### 1.2 Guide variation block (additive field per guide)

```jsonc
"variation": {
  "airborne_eligible": true,
  "entry_t": 0.18,                       // guide time launch maps to
  "identity_joints": ["haL","haR","head","chest"],
  "identity_min_strength": 0.75,
  "contact_anchor": "defender_chest",    // from guide contacts
  "needs_grip": false,
  "landing_expect": "both_down|attacker_standing|roll_through|either",
  "counter_windows": [{"t0":0.0,"t1":0.35,"kind":"catch|knee|sidestep"}]
}
```

Annotation = meaning only (phases/anchors/windows against the real
clip); positions stay sampled from source. Eligibility job per family:
annotate from the clip + base-gate result; moves whose identity needs
planted-foot leg drive are marked ineligible *as that move* with reason
recorded in catalogue — player can still attempt the grab physically
and physics answers; system never banners a broken signature as the
move. Catalogue denominator: eligible families proven / eligible total.

## 2. The three launch builds

### V1 — Simulated dive (replaces scripted dive)
- Build: run-up keeps locomotion velocity; jump applies leg-drive
  impulse; flight integrates gravity on root + joint motors shape pose;
  bail (B) drops stiffness spectrum to ragdoll-dynamic mid-flight;
  landing = behaviour layer (catch/roll/writhe/get-up) from actual
  landing velocity/orientation. Delete root lerp + sine arc + fixed
  pitch; rotation comes from launch angular velocity + tuck/extend
  (moment-of-inertia change, §5 air control).
- Files: `playable3d/index.html` (`startDive`, `case 'dive'`, `case
  'climb'` exit), new `playable3d/variation.js`.
- Acceptance (video, eye-checked, capture log attached): dive from mat
  and from top rope; short/long run-up produce visibly different flight
  distance; bail mid-flight tumbles; miss = crash sell, hit = both
  down; no root teleport (log root_vel continuous); look ≥ current dive.

### V2 — Rope as simulated support + rope walk
- Build: rope chains as simulated segments on held 2K geometry (rope
  rig heights 0.4531/0.9031/1.3531 m, capsule r=0.099 m, 25 bones
  0.208 m apart). Rope stiffness/damping/tension are compiled-code
  values in 2K (searched, not in data — FETCH_JOBS #9): job is tune
  against Bannon measured kit (17-node, 0.056 m sag, 0.2 m bow, ~1 s
  snap-back) + owner video verdict; constants recorded in
  `variation.js` as `ROPE_K, ROPE_C` with tuning log. Balance behaviour
  on rope: COM-over-support controller, arm windmill, step corrections;
  steer walks the rope; wobble grows with speed/damage/stamina loss.
- Acceptance: stand, walk half the top rope, wobble-recover, one
  fall-off to mat/apron; rope visibly deflects under weight and
  snap-backs on step-off; launch from walk captures real wobble spin.

### V3 — Springboard launch
- Build: run at ropes, step onto mid/top rope (inside or apron side),
  rope loads (deflection from entry momentum + weight), leg extension
  timed against rope return converts to launch velocity. Mistimed =
  low/sideways/stumble, from the simulation, not a branch.
- Acceptance: three entries same setup — clean high launch, mistimed
  low launch, sideways stumble — capture log shows rope_deflection_m
  and root_vel differing per entry; no scripted launch vector anywhere
  (grep-clean: launch velocity only from body state).

## 3. Airborne guide retargeting (build V4, the core)

`startVariation(guideKind, atk, def, launch)` in `variation.js`,
extending existing `startGuide`/`updateGuide`/`placeGuide`:

1. **Anchor to defender, not mat.** Solve guide origin+yaw+pitch so
   contact anchor lands on defender's actual body part at predicted
   contact; defender facing checked from body state (motion-938
   lesson: alignment rotation, not position only). Reuse `startGuide`
   J_Opponent math, extended to pitch.
2. **Root = weak bias, ballistics rule.** Pelvis follows launch
   velocity + gravity; guide root target applied as low-strength shape
   bias only. Miss geometry = whiff. No mid-air position servo.
3. **Guide clock bends to flight.** Initial clock rate =
   guide-time-to-contact / predicted-time-to-contact, clamped
   0.7–1.4× (knob `VAR_CLOCK_MIN/MAX`, logged per attempt); then
   DYNAMIC_MOVE_LAYER §3.4 load/error bending. Outside clamp =
   physically mistimed attempt, plays out early/late/glancing.
4. **Angular momentum conserved.** Guide targets expressed relative to
   current root orientation; spin from launch carries through; motors
   damp/add rotation only within torque caps.
5. **Defender guide joins at contact.** Pre-contact defender runs own
   behaviour (brace/catch prep/sidestep/counter); at real contact/grip,
   defender guide phase joins with base strength profile modulated by
   brace/sell state. Receiver half of Source Animation Law preserved
   without freezing defender during flight.

Acceptance V4 (first family = spear, already gated): spear from dive,
from springboard, from rope walk — 5 repeats each visibly different,
all read as spear (arms fork/wrap in entry), identity-joint mean error
inside base band (~6–9 cm) in capture log, one whiff + one knee/catch
counter in set, side-by-side vs grounded spear4 source skeleton clip
in same video.

## 4. IK identity preservation (build V5, instrumentation + floors)

- Identity joints hold motor strength ≥ `identity_min_strength` launch
  → contact while non-identity joints may loosen (per-joint stiffness
  spectrum, Toribash states underneath: hold/extend on identity chain,
  relax elsewhere on bail).
- Capture log extension: `lastVariation {kind, launch, clockRate,
  errIdentity, errOther, gripGrade, outcome}` beside existing
  `lastGuide`. Outcome labels plain-described after the fact
  (connected/whiff/crash/drag-down/countered); HUD banners the move
  name only when identity check passes.
- Grip moves: hand/leg must arrive at anchor — clean/poor/missed
  grading, force limit, tear-loose (DYNAMIC_MOVE_LAYER §3.3). First
  grip family builds when its base gate passes (RKO-class); acceptance
  set = clean drag-down, poor-grip slip-off, missed-grip crash, same
  launch setup.

## 5. Input scheme (build V6, bindings on existing verbs)

Reference keys today: J strike, K grapple, L spear, I clothesline,
O dive, R reversal, B bail, Space jump, WASD+Shift move/run.
- Setup: run (momentum), climb/enter ropes, steer = walk rope,
  run-at-ropes + Space timing = springboard, Space = jump/dive entry.
- Move verb during rope walk / springboard load / airborne arms that
  guide for launch (eligibility §1.2); input buffer spans load phase
  (buffer ms logged, tuning knob).
- Air control: stick = tuck/extend + limited rotation authority,
  B = bail loosen, grab verb = grip attempt. Adjusts a dive; cannot
  steer it like a plane (authority caps in `variation.js`, logged).
- Defender: brace, catch (grip attempt on incoming body), sidestep,
  R counter in window, bail/sell. AI: identical verbs/physics;
  difficulty = reaction/choice/stamina, never physics exemptions.
- HUD: names, life bars, labelled controls stay on (standing law);
  variation banner only on identity pass (§4).

## 6. Source layering (what plugs where; detail PHYSICS_SOURCES.md)

- WWE 2K26 held: guide library, J_Opponent alignment, contact timing,
  rope/arena geometry + Havok numbers → §§1–3 data.
- Endorphin behaviours (LE held local, catalogue): balance/brace/
  stagger/catch-fall/writhe/get-up → rope walk, landing, reaction.
- Euphoria lineage (own BANNON_EUPHORIA held): bail/protect/stagger
  grammar → air bail, defender reactions.
- Toribash joint states (ToriLLE GPL vendored; game closed): per-joint
  extend/contract/hold/relax → identity floors, brace holds, bail.
- OpenDMS (vendored MIT, behaviours 9/20 wired 6/20 partial): authoring/
  tuning surface, tackle/grab coupling, BVH/GLB bake-out; solvers
  Rapier/Jolt/MuJoCo/PhysX via its npm deps.
- Gang Beasts / Human Fall Flat grabbing (fetch jobs, PHYSICS_SOURCES):
  grip sag/slip/peel quality, floppy-middle, KO/wake ramps → §4 grips,
  catch mechanics.
- UFC transitions (XXXSL BJJ + 2K submissions held; EA material fetch
  job): position graph, denial windows, grapple advantage → caught-dive
  → clinch → takedown/submission chains; stamina/damage modulation.

## 7. Build order (each lands with checked video + capture log)

1. V1 simulated dive (+V1a joint velocity tracking).
2. V2 rope support + rope walk. 3. V3 springboard.
4. V4 airborne retargeting, spear family proof set.
5. V5 identity instrumentation/floors (with V4, not after).
6. V6 input buffering/air control/catch-counter layer.
7. Grip-family variations as each base gate passes; catalogue coverage
   denominator published per family.
8. Adapters: same guide/launch records into Bannon/Top Rope (Three.js)
   and XXXSL (Godot); BVH/GLB bake for clip slots via OpenDMS.

Ranked next builds with why: V1 first (kills the one scripted flight,
unlocks every dive variation, cheapest proof the composition works);
V2/V3 next (rope is the named variation space and benchmark prop row);
V4 spear set (only gated family — fastest honest "any move from X"
proof); then grip family the moment its base gate lands.
