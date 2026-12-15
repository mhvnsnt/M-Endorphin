<!-- Lane L, phase 2 chair-code insight. Coordinator: land as
     docs/CHAIR_CODE_FINDINGS.md in mhvnsnt/M-Endorphin; corrects
     Lane K WEAPONS_PROPS_SYSTEM.md §1/§7 framing (see §5). -->

# Chair Code Findings — the set-up chair state in held 2K material

Date: 2026-12-15 (owner insight 11:48 CST, Lane L)

Owner insight being tested: set-up chair state already exists in
WWE 2K — chairs near the announce table sit up, code for being set
up exists, you can slam people onto a set-up chair and it falls
down. Missing is the player side: no set-up-chair button like the
set-up-table button, no running up it / interactive use, no sitting
it back up again. Chair setup is not inventing from nothing: find
the existing set-up state / collision / slam-onto code in
held/decoded 2K material, wire it as base, extend beyond base.

Method: searched only material reachable on this machine —
`~/workspace/top-rope-crosswalks/` (prop_to_physics_body.csv 859
rows, havok_files_to_prop.csv 170 rows,
motion_id_file_given_names.csv 8,167 motion_ids, MANIFEST.md,
crosswalk_summary.json), `~/workspace/top-rope-savi-quality/`
(prop_configs_69.json, weapons-2k26.json, wwe2k26-props.json,
havok_170_files_physics.json), Lane K WEAPONS_PROPS_SYSTEM.md,
Lane J ARENA_SYSTEM.md, `~/workspace/m-endorphin/docs/
HELD_MATERIAL_INVENTORY.md`. File-given names only. Status tags:
**[HELD]** in held data, **[LIKELY]** strong pattern, not proven,
**[NOT FOUND]** searched, absent from held material reachable here,
**[EXTRACT]** job to confirm in decoded data.

## 1. Verdict up front

The owner is right in substance, with one precision: what is
**proven in held data** is a distinct open-configuration physics
body for the steel chair (`Chair_o.hkt`), shipped for every chair
variant, in the same `_o` naming pattern the ladder uses for its
open A-frame body — plus a separately catalogued open chair prop
(`9451_Chair_Open`) and a commentators' chair prop with its own
PropConfig (`0012_Commentators_chair`). What is **not proven in
held data reachable here** is the runtime state machine that swaps
folded↔open, the announce-area placement records that spawn chairs
sitting up, and any slam-onto-set-up-chair move record. Those live
in compiled code / arena placement data / jsfb semantics not yet
decoded — named extraction jobs C1–C6 (§6), not invented claims.

So the split changes from Lane K's framing: **chair set-up state =
base material to wire; player set-up action + step-up/run-up +
re-set loop = beyond-base extension** (CHAIR_EXTENSION_SPEC.md).
Lane K §7 called the whole setup state beyond-base; that is
corrected here. Beyond-base never inflates base percentages, and
base state never gets labelled invented.

## 2. Evidence table

| # | Evidence (exact file-given name/path/number) | Where held | Status |
|---|---|---|---|
| E1 | `bakedfile01/Props/0004_Dent_able_Chair_Black/havok/Chair_o.hkt` — 1 body, 4.08 kg, 3 shapes, SDK 20250100; beside `Chair.hkt` (1 body, 4.08 kg, **10 shapes**), `Chair_b.hkt` (1 body, 4.08 kg, 3 shapes), `Chair_bb.hkt` (0 bodies, 0 shapes) | havok_files_to_prop.csv; havok_170_files_physics.json | [HELD] four distinct chair physics variants ship |
| E2 | `Chair_o.hkt` repeats for every steel-chair variant: `4323_Steel_Chair_Mocap`, `4328_Royal_Rumble_Chair` (bakedfile01); `4313_Motorcycle_Chair` (10.0 kg), `4324_Chair_Beige`, `4325_Chair_Blue`, `6504_Damians_Chair` (bakedfile03) — 7 chair `_o` files total | havok_files_to_prop.csv | [HELD] |
| E3 | The only non-chair `_o.hkt` files in the whole 170-file set are ladders: `0011_Ladder/havok/0011_o.hkt` (3 bodies, 10.0/10.0/9.97 kg) vs `0011.hkt` (1 body, 20.0 kg, 1 shape); `9326_Ladder_Orange/havok/0214_o.hkt` (3 bodies) vs `0214.hkt` (1 body, 20.0 kg). 9 `_o` files total = 7 chairs + 2 ladders, both hinged folding props | havok_files_to_prop.csv | [HELD] pattern; `_o` = open configuration [LIKELY — see §3] |
| E4 | `_b.hkt` pattern is the break/damage variant across props (24 files: chair, announce table `1060_b`, guitar, kendo, light tube, cinderblock, fence, pedestal…); `_bb.hkt` only chair + trash can (`Trash_Can_bb.hkt`, 1 shape vs 14) | havok_files_to_prop.csv | [HELD] pattern; `_b`/`_bb` semantics [LIKELY] bent/broken tiers, unproven |
| E5 | `9451_Chair_Open` (propId 9451) — a chair catalogued explicitly as open: `.mcd`/`.mtls` resolved, **no PropConfig jsfb, no Havok file in the 170**, `f3: 2` (weapon chairs carry `f3: 1`), no `f1` (weapon chairs `f1: 3`) | wwe2k26-props.json (PropsData_AssetMap.jsfb decode); prop_to_physics_body.csv row `9451_Chair_Open`, mapping_status `unmapped_unknown_no_havok_file_in_170` | [HELD] open chair exists as its own prop entry; placement/use [NOT FOUND] |
| E6 | `0012_Commentators_chair` (propId 12) — own PropConfig `Props/0012_Commentators_chair/0012_PropConfig.jsfb`, in the 69 configs, **no Havok file in the 170**; PropConfig fields `{f0:20, f1:12, f2:12, f3:41, f4:41, f5:557}`, `parts: []`; asset-map `f1: 19` vs weapon chair `f1: 3` | prop_configs_69.json; wwe2k26-props.json; crosswalk | [HELD] announce-area chair is a distinct prop with behaviour config; semantics unproven |
| E7 | Weapon chair `0004_Dent_able_Chair_Black` PropConfig: `{f0:20, f1:4, f2:4, f3:41, f4:41, f5:551}`, `parts: []` — same f3/f4=41 family as commentators chair + announce table `0006` (`f3:41, f4:41, f5:557`); table `0005` and ladder `0011` instead carry long `parts` lists (per-part records with f8 values 15150–15182) and f3/f4 = 29/33, 21/25 | prop_configs_69.json | [HELD] raw fields; field meanings UNPROVEN (FlatBuffers, no schema — weapons-2k26.json _meta says so explicitly) |
| E8 | No chair-setup, chair-unfold, seated-on-chair or slam-onto-chair motion name in the held bank: 25 unique chair-named motions, all strikes/throws/submission/Electric-Chair moves (`Chair Strike vs Standing` 15030, `Running Chair Strike` 15038, `Weapon Submission - Chair`, `Weapon Throw - Chair - Miss/Reversal`, `Rev_Chair_Strike_Overhead_A`…); 9 unique "setup"-named motions, none prop setup (`SETUP - Announce Table OMG` 28450 is the closest) | motion_id_file_given_names.csv (8,167 motion_ids) | [NOT FOUND] in held names — consistent with owner: no player set-up action, and slam-onto is physics/state, not a named CAM move |
| E9 | No table-setup motion name either: table names are lean/supine states (`Drag to Table Lean`, `Drive to Folding Table - Table Supine`, `Recovery - Folding Table` 15317, `Lift onto Table` 15312). Table setup in retail is a prop interaction, not a CAM move — the template for chair setup input | motion_id_file_given_names.csv | [HELD] absence; template conclusion [LIKELY] |
| E10 | Announce-table arena collision ships as arena (non-prop) Havok: `Arena/Global/Havok/AnnouncerTable_Back_Double.hkt` (4 bodies, mass 0), `Announcer_Table_Back_Single.hkt` (1 body, mass 0), `..._Single_NXT.hkt`; barricade `Arena/Commonness/Barricade/Modern_LED/havok/Barricade.hkt` (60 bodies, mass 0) | havok_files_to_prop.csv (19 arena/other paths, unmapped_unknown_not_a_prop_path) | [HELD] announce area is arena-placed static collision; chair placement records beside it [NOT FOUND] in held set |
| E11 | Break settings: 749 records / 259 props held; no field mapping to break/integrity proven; move-id joins to AttackData/BreakSettings disjoint | HELD_MATERIAL_INVENTORY.md; weapons-2k26.json _meta propconfigDecode (2026-11-21) | [HELD] count; chair-specific break record [EXTRACT C4] |
| E12 | Chair mass is real retail data: 4.08 kg every steel-chair variant body; motorcycle chair 10.0 kg. Ladder open body ≈29.97 kg total vs closed 20.0 kg — open/closed bodies are genuinely different physics assemblies, not reskins | havok_files_to_prop.csv | [HELD] |

## 3. What the `_o` body most likely is — and what would prove it

Reasoning, stated as reasoning: `_o` appears **only** on the two
hinged folding prop families (chair, ladder) in the entire decoded
170-file set. For the ladder, the closed body is one 20 kg slab
(1 shape — a folded ladder carried/swung) and the `_o` body is
three bodies totalling ~30 kg (two A-frame sides + top — an open,
climbable ladder; nobody disputes retail ladders open). By the same
naming convention, `Chair_o.hkt` is the open (set-up) chair body
and `Chair.hkt` (10 shapes, detailed folded profile) is the folded
carry/weapon body. `Chair_b` (3 shapes) and `Chair_bb` (empty)
fit bent/broken tiers, matching the cross-prop `_b` pattern (E4).

That is [LIKELY], not proven: the held Havok JSON carries masses,
materials, motion and shape counts but **no shape geometry/extents**,
so nobody has yet looked at the `Chair_o` collision silhouette and
seen seat + backrest + four feet. Proof is one extraction job (C1):
decode shape transforms/AABBs for `Chair.hkt` vs `Chair_o.hkt` vs
`Chair_b.hkt` and compare footprints — open chair footprint is
wide/deep with a seat plane; folded is a thin slab. Until C1 lands,
no doc quotes "`_o` = open" as retail fact; it is quoted as the
working hypothesis with this evidence table behind it. Owner's
in-game observation (chairs sit up at announce table, slam onto
set-up chair knocks it down) is independent corroboration from
playing retail — recorded as owner observation, the strongest
behavioural evidence we hold.

Alternative explanations checked and why they fail: `_o` = "old"
version (ladder `_o` body count/mass differ structurally, and
versioned files elsewhere use `_v2019` suffix — e.g. `1060_b_v2019`,
`1320_v2019` [HELD]); `_o` = mocap-only (ships on beige/blue/
Damian's variants, not just `4323_Steel_Chair_Mocap`).

## 4. Found vs not-found, plainly

**Found [HELD]:** open-configuration chair physics body for all 7
chair variants (E1/E2); ladder open body as naming-pattern control
(E3); explicitly-named open chair prop `9451_Chair_Open` (E5);
commentators' chair prop + own PropConfig (E6); chair/commentator/
announce-table PropConfig field family (E7); announce-area static
arena collision (E10); real chair mass 4.08 kg (E12); absence of
any chair-setup or table-setup CAM motion (E8/E9).

**Not found in held material reachable here [NOT FOUND]:**
- The runtime state machine / code that swaps `Chair.hkt` ↔
  `Chair_o.hkt` (compiled behaviour; jsfb semantics undecoded).
- Arena placement records that spawn announce-area chairs sitting
  up (which prop: `0004` in open state, `0012`, or `9451`?).
- Slam-onto-set-up-chair records (damage/break trigger for a body
  landing on open chair; likely generic prop-impact + break
  settings, E11 — unproven).
- Player set-up-chair input/action — expected absent (owner), and
  E8 confirms no motion; input mapping data not held either way.
- Table-setup input/state records as a decoded template: table
  lean/supine state names exist (E9) and table PropConfig parts
  list is held raw (E7), but the setup interaction record itself
  (input → state transition) is not in held decoded material.
- `Chair_o` geometry (seat height, footprint, support polygon).

None of these absences is a stopping point: each is an extraction
job below against material already held on Oracle/repos
(HELD_MATERIAL_INVENTORY: 118.8 GB source, CAK toolchain held).

## 5. Correction to Lane K / Lane J framing

- Lane K WEAPONS_PROPS_SYSTEM.md §1: "chair setup behaviour (does
  not exist in the source game per owner — beyond-base design §7,
  no retail data claimed)" and §7 "setup as named beyond-base
  feature" — **superseded in part**: the set-up *state* (open body,
  knock-down by slam, announce-area sitting chairs) is base
  material per owner observation + E1–E6; only the *player set-up
  action, step-up/run-up use, and re-set loop* are beyond-base.
  Lane K §7.1/§7.2 state machine stands as the extension spec
  seed; CHAIR_EXTENSION_SPEC.md re-splits base vs beyond-base.
- Lane K §10 board row "Chair setup (beyond-base) | 1 setup state
  machine" — splits into two rows (see CHAIR_EXTENSION_SPEC.md §7):
  "Chair set-up state (base: open body/knockdown)" and "Chair
  player set-up + step-up + re-set (beyond-base)".
- Lane J ARENA_SYSTEM.md §4.6 already describes set-up/knocked-down/
  re-set-up chair behaviour without labelling it invented — Lane L
  confirms that treatment and supplies the held-data basis.

## 6. Extraction jobs to confirm in decoded data (ranked)

- **C1 — `Chair_o` geometry decode [EXTRACT, first].** Shape
  transforms/AABBs for `Chair.hkt` / `Chair_o.hkt` / `Chair_b.hkt`
  (+ ladder pair as control) from the held `.hkt` set / Oracle
  source with the held Havok decoder. Proves/refutes `_o` = open,
  yields seat height/footprint/support polygon for the platform
  spec. Denominator: 4 chair files + 2 ladder files.
- **C2 — Announce-area placement records [EXTRACT].** Arena
  placement/layout data for announce table area: which chair prop
  spawns sitting up (`0004` open / `0012_Commentators_chair` /
  `9451_Chair_Open`), transform, initial state flag. Source:
  bakedfile01/03 arena payloads on Oracle / WWE-2k-repo.
- **C3 — PropConfig semantics for the f3/f4=41 family [EXTRACT].**
  Decode `0004`/`0012`/`0006` PropConfig fields against table
  `0005`/ladder `0011` parts lists (E7): does any field select
  initial open state, state-swap pair (`Chair`↔`Chair_o`), or
  knockdown threshold? Joins Lane K W3 / Lane J A4 — same job, one
  owner, chair fields named in its scope.
- **C4 — Chair break/damage records [EXTRACT].** Chair rows inside
  the 749 break records / 259 props + damage presets: slam-onto
  load vs dent (`_b`) vs break (`_bb`) thresholds. Joins Lane K W2
  / Lane J A3.
- **C5 — Table-setup interaction record as template [EXTRACT].**
  Find how retail table setup is represented (input prompt record,
  prop state enum, unfold guide clip if any) in decoded jsfb /
  GameplayData; chair player action mirrors it
  (CHAIR_EXTENSION_SPEC.md §3). If no record exists in data (pure
  compiled code), say so and mirror the *observed* input family
  only, labelled.
- **C6 — `9451_Chair_Open` + `0012` usage hunt [EXTRACT].** Any
  arena/mode reference to propIds 9451/12 in placement or mode
  data; if `9451` is a cutscene/backstage-only open chair, record
  that and use its geometry as open-chair reference regardless.

## 7. Ranked next steps

1. C1 geometry decode — cheapest job, converts the central
   hypothesis to proven base data and feeds every number in the
   extension spec (seat platform, tip polygon).
2. C2 placement records — proves the announce-area sitting chair
   is the same state the player action will produce.
3. Wire base chair states (folded/open/knocked-down/dented) from
   E1 bodies in the prototype; video proof per extension spec §8
   items 1–2 before any beyond-base input work.
4. C5 table-setup template, then player set-up action (beyond-base
   row) mirroring it.
5. Dormant-states audit (DORMANT_STATES_AUDIT.md) jobs D1–D6 run
   alongside C1–C4 — same decoder, same sitting.
