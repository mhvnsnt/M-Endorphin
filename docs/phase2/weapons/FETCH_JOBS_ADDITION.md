<!-- Lane K, phase 2 weapons/props. Coordinator: append to
     docs/FETCH_JOBS.md in mhvnsnt/M-Endorphin as weapons/props
     section. Extends Lane J A2/A3/A4/A8 (same jobs, weapons
     priority order — do not duplicate, cross-reference). -->

# Fetch / extraction jobs — weapons/props (Lane K addition)

Date: 2026-12-15. Ranked. Held material first, always: search held
repos/bank/crosswalks before any external pull. No pirated retail
dumps, no cracked anything. File-given names only; unknown =
hash/id until watched. Every extraction lands schema data
(ARENA_SYSTEM §2 / WEAPONS_PROPS_SYSTEM §2–§3) + source ids +
manifest/hash + side-by-side check, same session, verified.
Standing source list applies to all jobs: WWE 2K, FiveM, GTA 5
(GTA 6 class), UFC (UFC 6 class, incl. Pride-era), Endorphin,
Euphoria, Human Fall Flat, Gang Beasts, MDickie/Wrestling Empire,
other top ragdoll-combat/movement games.

## W1 — Weapon/prop extraction from held data (59 weapons first) — FIRST

- **Why:** every state machine in WEAPONS_PROPS_SYSTEM needs real
  mass/inertia/friction/dimensions; 57/59 weapons are already
  exact Havok-mapped in held data — this is extraction, not fetch.
- **Source:** held crosswalk `prop_to_physics_body.csv` (859
  props, 59 weapons, body counts) + decoded Havok JSON
  (`havok_170_files_physics.json`, Bannon-game
  `top-rope/docs/decoded/2k-physics/`). Lane J A2 priority order:
  chairs, tables, ladders, weapons.
- **Extract:** per weapon — bodies, masses, COM, collision shapes,
  friction/restitution, dimensions (ladder rung spacing/heights,
  table top/leg geometry, chair seat height/support polygon);
  variant→family inheritance (shared PropConfig/Havok per
  crosswalk); finalise family denominators (board prov. rows).
- **Gap inside the job:** `0003_Ringbell`, `0072_Knuckle_duster`
  unmapped in the 170 set — search held 2K22 443-file set +
  Oracle-held source before marking [TUNE].
- **Done when:** 59/59 schema rows filled from held data or
  explicitly [TUNE]-flagged with the search recorded; board
  "weapons catalogue" decoded count moves.

## W2 — Break-settings semantics decode (749 records / 259 props)

- **Why:** replaces every [TUNE] break threshold in
  WEAPONS_PROPS_SYSTEM §5.3/§7/§8/§9 with retail numbers. Same job
  as Lane J A3 — one owner, both docs consume.
- **Source:** held break-settings records + damage presets
  (inventory); Havok variant files per prop (`Chair_b/Chair_bb`,
  `Table_01/02/03`, `Kendo_Stick_b/_d`, `Stop_Sign_d` [HELD
  filenames]) for intact/bent/broken state semantics.
- **Extract:** threshold units + per-joint vs whole-prop meaning,
  damage accumulation/dent progression, debris body sets,
  damage-preset values per weapon class; cross-check against
  known body counts (table 13, kendo 15, guitar 18/20).
- **Done when:** table/chair/kendo/ladder thresholds cited from
  decoded records side by side; [TUNE] tags removed only where
  the record proves the number.

## W3 — PropConfig grip/hit completion (69 configs)

- **Source:** held 69 PropConfigs (grip/hit slots). Lane J A4.
- **Extract:** per weapon — one/two-hand grips, grip transforms,
  hit slots, carry pose class; weapons outside the 69 (cfg— in
  WEAPONS_PROPS_SYSTEM §2: staffs, shock bat, hammers 4210–4220,
  thumbtack 9426, etc.) get config search in held jsfb sets
  (WWE-2k-repo bf03-jsfb dumps) before any [TUNE] grip.
- **Done when:** every §2 weapon has grip/hit data or a recorded
  not-held + [TUNE] flag.

## W4 — Weapon/prop move guides from held bank

- **Why:** swing IK, table setup, ladder climb, chair handling
  guides must come from real animation data (10:19 no hand-tooled
  moves). Lane J A8, weapons scope.
- **Source:** held bank (14,999 CAMMoveData records, ~32k clips);
  identify by file-given names: weapon swing families per class
  (chair shot, kendo, sledgehammer, trash can, stop sign, bat),
  table setup/lean, ladder climb/top, thumbtack pour, weapon
  throw/pickup. State record/clip/motion ids per guide.
- **Extract:** grip-point arcs, contact windows, IK effector
  targets (climb rung reach, setup hand placement), `J_Opponent`
  alignment where paired. Absence per family = report plainly +
  named external source from standing list, never invented guide.
- **Done when:** named families (§8) + table/ladder/chair guides
  landed or absence recorded with fetch route.

## W5 — Chair setup reference (beyond-base design input)

- **Why:** chair setup does not exist in the source game (owner
  11:44); design §7 needs real reference, labelled beyond-base.
- **Source:** standing list first — Human Fall Flat / Gang Beasts
  prop manipulation (grab/unfold/place), FiveM/GTA prop-physics
  resources, MDickie/Wrestling Empire chair/weapon handling;
  held chair geometry/mass from W1 is the physical base.
- **Extract:** unfold interaction pattern, stability/tip tuning
  reference, step-up platform handling — as design reference,
  never claimed as 2K retail behaviour.
- **Done when:** §7 [TUNE] stability/load values replaced by
  cited reference or owner-judged video tuning, labelled either way.

## W6 — Fire system sources (table fire, ignition, extinguishing)

- **Gap:** held fire props by name only (`0139_Fire_Extinguisher`,
  `3003_Seth_Rollins_Flamethrower`, `4003_Torch`, `6011_Fire_
  Stick`), unmapped, no held flaming-table state. All fire
  numbers [TUNE] until this lands.
- **Route:** (1) held material deeper — search held jsfb/Havok/
  move bank for fire/flame behaviour data attached to those four
  props + any table-fire move records by file-given name;
  (2) standing-list fire systems — GTA/FiveM fire/prop-burn
  resources, other top ragdoll/combat games with burning props,
  modding-community decoded material; legit routes only.
- **Extract:** ignition conditions, burn duration/weakening,
  fire damage model, extinguishing mechanics — cited per source;
  where sources disagree, owner-judged on video, labelled.
- **Done when:** §5.4 [TUNE] values replaced by cited source
  values or explicitly kept [TUNE] with the search recorded;
  fire board row leaves "beyond-base until source" only on proof.

## W7 — Thumbtack / hazard-patch + remainder-of-59 behaviour check

- **Source:** held bank + PropConfigs for `9431_Thumbtacks_Pouch`
  pour/scatter behaviour; remainder weapons (guitar, light tube,
  cinderblock, chainsaw, cart, steps) break/hazard semantics via
  W2 records first.
- **Done when:** thumbtack patch parameters cited or [TUNE]-
  flagged with search recorded; remainder family notes (§8.5)
  filled per prop.

## W8 — Standing-source weapons/props expansion

- FiveM/GTA weapon/prop-physics resources, HFF/Gang Beasts prop
  interaction, MDickie/Wrestling Empire weapon systems, UFC-class
  (Pride-era ring/prop context) — per source completeness board,
  held-check first. Feeds beyond-base improvements only after
  base rows move (11:29 order).

## Ranking rationale

W1 unblocks every state machine with real numbers; W2 makes
break honest; W3/W4 make held/swung/setup behaviour base-exact;
W5/W6 close the two owner-named gaps (chair setup, table fire)
with labelled sources; W7/W8 widen coverage toward 100% of
everything from everything, board denominators stated per family.
