<!-- Lane L, phase 2 chair-code insight. Coordinator: land as
     docs/DORMANT_STATES_AUDIT.md in mhvnsnt/M-Endorphin. -->

# Dormant States Audit — partial states retail never exposed

Date: 2026-12-15 (owner insight 11:48 CST, Lane L)

The chair pattern (CHAIR_CODE_FINDINGS.md): retail ships a state
(set-up/open chair — `Chair_o.hkt`, announce-area sitting chairs,
slam-onto knockdown) but never exposes the player action that
creates or reuses it (no set-up button, no step-up, no re-set).
Owner direction: check the same pattern on other props — dormant
or partial states in base code/data that retail never exposed to
the player. Bases 100% first: every hypothesis below is checked
against held/decoded data before any beyond-base build; a state
proven in data is base wiring, only the missing player action is
beyond-base. File-given names only; [HELD] / [LIKELY] / [NOT FOUND]
/ [EXTRACT] / [TUNE] as Lane K. Evidence from the same held set as
the chair findings (crosswalks 859/170, motion names 8,167,
prop_configs_69, props/weapons JSON).

## 1. Table — `0005_table`, `4410_Stackable_Table`, `4418_Dynamic_Table`, `0170_table`, `4411_Table_Mocap`

- Held: `Table_01.hkt`/`Table_02.hkt` (3 bodies, 5/5/20 kg, 3
  shapes) + `Table_03.hkt` (7 bodies, 35 shapes) on 0005/4410/4411;
  `4418_Dynamic_Table` single `Dynamic_Table.hkt` (3 bodies, 27
  shapes); PropConfig long parts list (E7 findings); state names
  `Drag to Table Lean`, `Drive to Folding Table - Table Supine`,
  `Recovery - Folding Table`, `Lift onto Table` [HELD].
- Hypothesis: three table bodies = folded / set-up / broken tiers
  (parallel to chair `Chair`/`Chair_o`/`Chair_b`, but numbered not
  suffixed); lean and supine are exposed states, but *bridged/
  leaning placements* (table against apron/barricade, across
  chairs) and *stacking* (`4410_Stackable_Table` name promises it)
  are partial/dormant player-side: retail setup is flat-ground
  only. Fire state absent from held data (Lane K §5.4) — not
  dormant, genuinely missing; stays beyond-base until W6 source.
- Check job **D1**: geometry decode Table_01/02/03 (with C1, same
  sitting) + C5 table-setup record; test whether lean state
  accepts arbitrary support surfaces in data (PropConfig parts
  semantics, C3). Board: folds into Lane K table-family row;
  add beyond-base row "Table bridged/stacked placements" only if
  D1 shows data support without player exposure.

## 2. Ladder — `0011_Ladder`, `0161_Ladder_12ft`, `9326_Ladder_Orange`, `9176_WL_Ladder`, `9336_Ladder_2x`

- Held: `0011.hkt` (1 body, 20 kg) + `0011_o.hkt` (3 bodies,
  ~30 kg); `0214.hkt`/`0214_o.hkt` same split for orange ladder;
  **12 ft ladder has no `_o` body** — `0161.hkt`/`0161_v2019.hkt`
  both 6 bodies, 5 kg each [HELD]. No ladder-climb/setup motion
  name in held bank (0 hits) — climb is prop interaction like
  table setup.
- Hypothesis: standard ladder open state is exposed (set up +
  climb in retail) — control case, not dormant. Dormant/partial:
  (a) 12 ft ladder articulation differs (6-body assembly, no
  open/closed pair — maybe always-open or break-apart only);
  (b) bridged ladder (flat across apron–barricade/table as
  platform) and ladder-as-ramp placements unexposed player-side;
  (c) `9336_Ladder_2x` (no PropConfig, unmapped) — doubled ladder
  prop with no behaviour config, possible dormant variant.
- Check job **D2**: geometry decode `0161` 6 bodies (hinge pairs?
  break segments?) + `0011_o` control; usage hunt propId 9336/9176
  in placement/mode data (with C6). Board: Lane K ladder row;
  beyond-base row "Ladder bridged/ramp placements" seeded design
  only until D2.

## 3. Trash can — `0167_Trash_Can`, `4326_Trash_Lid`, `9042/9249/9352_Trash_Can`, `9253_Trash_Can_Wheeled`, `9254_Trash_Bin`

- Held: `Trash_Can_01/02/03.hkt` (1 body, 10 kg, 14 shapes each) +
  `Trash_Can_bb.hkt` (1 shape) — three same-shape tiers + crushed
  tier, parallel to table numbering; lid `Lid.hkt` separate weapon
  [HELD]. Motion names: grab-front/heavy-rear/light attacks,
  throw, ringside-to-ring toss (15 unique) — no over-head trap, no
  stand-on/invert name [NOT FOUND in held names].
- Hypothesis: dent tiers 01→02→03→bb are the dormant progression
  (retail swaps dented can bodies; player never chooses); can
  over opponent head/torso and inverted-can platform are
  unexposed interactions on a body that already supports them
  physically (open cylinder, 14-shape collision). Wheeled can
  `9253` has own PropConfig, no Havok in 170 — rolling state
  possibly dormant.
- Check job **D3**: geometry/dent decode 01/02/03/bb (C1 sitting);
  break-record rows for 0167 (C4) to confirm tier thresholds;
  `9253` usage hunt. Board: Lane K trash can/lid family row;
  beyond-base rows "Can over-head trap" + "Inverted can platform"
  only on D3 evidence.

## 4. Barricade — arena `Barricade.hkt`, `6049_Barricade_Collision`, `9383_Chain_Link_Fence`

- Held: `Arena/Commonness/Barricade/Modern_LED/havok/Barricade.hkt`
  60 bodies, all mass 0 (static arena collision); `6049_Barricade_
  Collision` prop entry with `.ycl`, no PropConfig/Havok;
  `9383_Chain_Link_Fence` in PropConfig 69 + `Fence_b.hkt` break
  variant [HELD]. Motion names rich on barricade *use*: lean,
  vault, dives off (450/Moonsault/Swanton…), whip reactions
  (47 unique) — barricade-as-platform is exposed.
- Hypothesis: dormant side is barricade *state change*: 60 static
  bodies suggest segmented construction, but mass 0 = never moves
  in retail; breakable/movable barricade segment (fence `_b`
  pattern proves break variants exist for barrier props) and
  player-dragged barricade placement are unexposed. LED barricade
  damage state (panels darkening) unknown in held data.
- Check job **D4**: segment decode of the 60 bodies (per-panel
  shapes? hinge/break joints in source `.hkt`?); `6049`/`9383`
  placement + break rows. Board: Lane J arena row; beyond-base
  row "Breakable/movable barricade segment" design-only until D4.

## 5. Announce table — `0006_Announcer_Table`, `0007_Announcer_Table_Cover`, `4400/9404/9409/9422` variants, arena back pieces

- Held: `1060.hkt`/`1060_b.hkt`/`1060_b_v2019.hkt` (5 bodies,
  10 kg each — intact/broken pair, no folded/open pair); cover
  `1070.hkt` (5 bodies) separate prop with own PropConfig; arena
  static backs `AnnouncerTable_Back_Double/Single` mass 0;
  `9404/9409` `table.hkt` 200 kg single body + `table_b.hkt`
  5-body broken; PropConfig `0006` in f3/f4=41 family with chair
  (findings E7) [HELD]. State names exposed: lean, supine,
  standing-on, OMG setup (33 unique announce names).
- Hypothesis: announce table is the *inverse* chair — states
  exposed, but re-set is dormant: once broken/knocked, retail
  never lets player re-set cover/monitors or stand it back up;
  cover as separate removable/replaceable prop (`0007`, monitor
  props `4402_AT_Monitor_19`, `4405_AT_Monitor_Classic` in
  PropConfig 69) suggests a dressed/undressed state pair retail
  only drives one way (strip for OMG spot). Commentators' chairs
  beside it (findings E6) complete the dormant set: whole announce
  station is set-dressing retail lets you wreck but not rebuild.
- Check job **D5**: cover/monitor PropConfig semantics (C3 sitting)
  + placement records (C2 sitting): is dressed state a placement
  flag a player action could re-apply? Board: Lane K table row
  covers break; beyond-base row "Announce station re-dress/re-set"
  design-only until D5.

## 6. Ring steps — `0032_silver_stair`, `0033_silver_upper_stair`, `0034_silver_lower_berth_stair`, `9286_Stairs`

- Held: `1320.hkt` (1 body, 10 kg, 7 shapes) + `_v2019` twin;
  upper `1330.hkt` 1000 kg, lower berth `1340.hkt` 5000 kg (static
  arena masses); all three in PropConfig 69 but `0032` config
  records empty (`records: []`) [HELD]. Motion names: steel steps
  strikes/throws only (8 unique) — steps-as-weapon exposed,
  steps-as-platform (climb/stand/dive off) has no named state.
- Hypothesis: two-tier steps assembly (upper+lower props) is
  arena placement; the movable 10 kg `0032` piece is the weapon,
  but *re-stacking* steps into a platform / step-up dive entry /
  steps bridged to apron are unexposed player actions on bodies
  that already collide as stairs. Empty PropConfig for 0032 =
  behaviour possibly compiled-only or dormant config.
- Check job **D6**: placement records for 0032/0033/0034 (C2
  sitting) — one assembly or independent props?; geometry decode
  `1320` step profile for platform spec. Board: Lane K remainder
  row; beyond-base row "Steps platform/step-up entry" design-only
  until D6.

## 7. Pattern rules going forward

1. Every prop family gets the chair question at catalogue time
   (Lane K W1): which states ship in data (body variants `_o`/`_b`/
   numbered tiers, placement flags, PropConfig families) vs which
   player actions retail exposes? Gap = dormant-state candidate,
   logged here, never silently built as "base" or dismissed as
   invented.
2. Body-variant naming is evidence, not proof: `_o`/`_b`/`_bb`/
   numbered tiers get geometry decode (C1/D1–D6, one decoder
   sitting) before any state is quoted as retail.
3. Proven dormant state = base wiring row; missing player action =
   beyond-base row. Percentages never mix (Lane F).
4. Absence in held names/data is stated as [NOT FOUND] with the
   extraction job that could find it — missing is a fetch/extract
   job, never a verdict (standing rule).

## 8. Board rows seeded by this audit

All seed 0% video-proven; design-only rows move nothing until
their D-job lands evidence.

| Row | Denominator (100% =) | Held | Decoded | Wired | Video-proven |
|---|---|---|---|---|---|
| Dormant-state checks D1–D6 | 6 prop families (table/ladder/can/barricade/announce/steps) | variant bodies + names (§1–§6) | 0 | n/a | n/a |
| Table bridged/stacked placements (beyond-base, pending D1) | 1 placement system | `4410` name + lean state | design only | 0 | 0 |
| Ladder bridged/ramp placements (beyond-base, pending D2) | 1 placement system | open body `0011_o` | design only | 0 | 0 |
| Trash-can trap + inverted platform (beyond-base, pending D3) | 2 interactions | can/lid bodies | design only | 0 | 0 |
| Breakable/movable barricade segment (beyond-base, pending D4) | 1 segment system | 60-body static + fence `_b` | design only | 0 | 0 |
| Announce station re-dress/re-set (beyond-base, pending D5) | 1 interaction system | cover/monitor props | design only | 0 | 0 |
| Steps platform/step-up entry (beyond-base, pending D6) | 1 entry system | `1320.hkt` 10 kg piece | design only | 0 | 0 |

## 9. Ranked next steps

1. One decoder sitting: C1 + D1 + D2 + D3 geometry (chair/table/
   ladder/can variant bodies) — settles four families at once.
2. C2 placement sitting covers D5/D6 announce/steps records.
3. C3/C4 PropConfig + break semantics sitting covers D1/D3/D5.
4. Only then promote any design-only row above to a build spec,
   chair-extension style: base state wired first, player action
   beyond-base, video proof clean/degraded/failed/interrupted.
