# M-Endorphin lane C — labels + a/d audit from files, Dec 19, 2026

Owner law: every move labelled how it comes from the WWE 2K26 files, no
guessing (Slapjack = standing front grapple, not strike). Only file-given or
measured-outcome labels below; unknown stays UNKNOWN. Not pushed, not landed.
Repo context mhvnsnt/M-Endorphin main e2d532c (verified via gh api).
Inputs: census `m-endorphin-census-dec19/`, label audit
`m-endorphin-labelaudit-dec18/` (corrected_labels + LABEL_GATE), setup audit
`m-endorphin-setup-audit-dec18/` (1,450 paired = 1,449 gate paired + rebuilt
Slingshot Backbreaker 3), exact-FK pose caches (moreperfect + setup-audit),
Bannon-game held decoded material `assets/moves/2k26/` + `assets/moves/`.

## Headline defect: registry a/d is swapped on 493/1,450 paired (34.0%), file-proven

Retail clip names are recoverable from clip hashes: FNV-1a-64 of
`<motion_id zero-padded to 5><a|b><nnn>` (pattern documented in Bannon-game
`k26-clip-roles.json`: "the name side (a=attacker, b=receiver) is
authoritative"; zero-padding found here — `00100a000`, not `100a000`).
Hash match is exact, so side+suffix are file-given per clip.

- Both clips recovered, opposite sides: **1,411/1,450**. Recorded a = name-a
  (CORRECT) **918**; recorded a = name-b (**SWAPPED**) **493**.
- Same-side pair (both a or both b, different suffix): 25. One/both
  unrecovered: 14. Those 39 get measured-outcome verdicts only (below).
- Pedigree 3 verified: recorded a `D9398EB9…` = `50734b000`, recorded d
  `F84AF2D4…` = `50734a000` → SWAPPED, matches the eye-verified swap.
- Slapjack paired entry: `50788a080`/`50788b080` CORRECT; category stays
  owner-corrected standing front grapple, bank strike_stand struck.
- Reversal-named paired (HUD name contains "Reversal", 33): CORRECT 18 /
  SWAPPED 15 — reversal a/d was indeed not consistently reverser/victim.
- Downstream impact: every census/audit count keyed on recorded a/d
  (tired end signatures, both-down 222, facing attacker/defender 210/306,
  dynamic branch signatures) inherits these 493 swaps. Counts must be
  recomputed from `corrected_registry_overlay.csv`, not patched by eye.

### Outcome cross-check (measured, exact-FK pelvis end state)
Deliverer = body ending up (pelvis_y ≥ 0.70) vs down (< 0.45), end = mean of
last ≤15 frames. On file-side-known decisive entries (up/down or down/up,
756): outcome agrees with file side **706/756 (93.4%)**; suffix-000 full
moves **492/497 (99.0%)**. The 50 conflicts are segment branches where the
name-a performer legitimately ends down (090 aftermath/sell segments,
comeback segments, system grabs/reversals, 27 UNKNOWN-name system motions
1006/1007/101/102/103…). They are flagged `OUTCOME_CONFLICT` in
`ad_audit_1450.csv` — file side and outcome deliverer are separate labels;
neither overwrites the other.

### The 39 without opposite file sides (measured outcome only)
End-state decisive: 9 (CORRECT/SWAPPED by who ends up). Outcome vote
(end_y, pelvis travel, down frames, pelvis XZ speed, ground drop;
validated 80–88% on non-decisive file-known entries, threshold |score|≥1.5):
PROBABLE_CORRECT 7, PROBABLE_SWAPPED 4. Weak vote: **AMBIGUOUS 19** —
mostly Waist Lock same-side pairs (both bodies up, lockup segments).
Totals: CORRECT 925, SWAPPED 495, PROBABLE_* 11, AMBIGUOUS 19 = 1,450.
Corrected a/d clips in the overlay flip only on file-side SWAPPED or
end-state SWAPPED; PROBABLE/AMBIGUOUS keep recorded order, flagged.

## Name UNKNOWN 266 — still UNKNOWN, now with exact reasons

No new file-given name found in any held record. Breakdown
(`label_unknown266_audit.csv`):
- **243 CAM_NAME_IS_TBD_IN_FILE** — CAMMoveData f0 itself is `TBD` for the
  motion (68 distinct motions across the 266). The file does not name them.
- **10 MULTI_CAM_NAMES_BRANCH_UNPROVEN** — motion carries 2–6 CAM names;
  no held record ties a branch/clip to one name. Defect example: motion 54
  clip `FB7035FF…` is "Basement Dropkick vs Apron" in animit-clip-map but
  "Running Forearm vs Apron" in k26-baked-manifest — conflicting held
  labels, neither branch-proven, stays UNKNOWN.
- **9 NO_SOURCE_CLIPS_NO_MOTION**, **4 NONMOVE_MOTION_NO_CAM_NAME**
  (motions 170/177/210).
- FNV clip names recovered for 256/266 (side+suffix file-given, e.g.
  `01006a004`/`01006b004`) — identity, not a move name. adefs_name: none.
  Moveset slots held for only 2 entries (slots 6/7/88); slot situation
  names for those slots are not held. HUD name stays UNKNOWN for all 266.

## Category — file-given still 0; conflicting 104 mostly resolved as INFERRED

Searched for a category/position field: CAMMoveData records (f2/f4 raw u32;
f2 cross-tab vs bank cat is mixed — None/255/90/10… each span grapple/
strike/taunt/corner, not a category code), animit clip/move/motion maps,
move-clip-linkage, k26 manifest/roles/strike-pools, role-map,
move_name_index (position_rows_2k = 6 position rows, not moves),
moveset_schema (Bannon editor taxonomy, 439 slots ≠ 358 retail slots, no
retail slot linkage), bannon_move_library (MDickie taxonomy), catalogue.json
(same bank cat), cam_record_to_damage_index (no category field).
`slot-map.json` (358-slot situation map): absent from this Bannon-game
clone, 404 on mhvnsnt/Bannon-game main `assets/moves/moveset-2k26/`, absent
from mhvnsnt/Bannon `assets/moves/moveset-2k26/` (5 files, no slot-map),
code search `filename:slot-map user:mhvnsnt` = 0. Still the open fetch job.
Only file-given situation held: signature slots 38–47 "signatures /
finishers" + 179–180 "tag finishers" (animit-motion/move-map `signature[]`);
507 registry entries have ≥1 such assignment, 97 only such assignments.
That is a moveset situation, not a grapple/strike category — HUD category
stays UNKNOWN except owner-corrected Slapjack (3).

Conflicting 104 (`label_conflicting104_audit.csv`): the conflict was
motion-level — multiple library rows (different CAM names) on one motion.
Matching the entry's file-given CAM name to its library row resolves
**98/104 to a single INFERRED cat** (strike_stand 51, grapple_front 42,
corner 3, strike_run 2); 2 match two rows with different cats (still
conflicting); 4 have no name-matched row (UNKNOWN). Resolved cat is still
bank-library INFERRED provenance — usable for sorting, HUD stays UNKNOWN
or `INFERRED: <cat>` per LABEL_GATE. Label gate on overlay: 0 FAIL.

## Deliverables (this dir, not pushed)
- `corrected_registry_overlay.csv` / `.json` — all 2,480 registry entries:
  HUD name/category (unchanged from Dec 18 corrected table), provenance,
  resolved inferred cat where applicable, recorded vs corrected a/d clips,
  clip names, a/d verdict + provenance, outcome deliverer/conflict.
- `ad_audit_1450.csv` — per paired entry verdict, signals, end state.
- `label_unknown266_audit.csv`, `label_conflicting104_audit.csv`.
- `summary.json`, `ad_signals.csv/json`, `fnv_clip_names.json`.
- Scripts: `fnv_recover.py` (+ `fnv_helper` C source pattern in script doc),
  `ad_signals.py`, `build_labelad.py` — regenerable from held inputs.

## Defects / next
1. 493 file-proven a/d swaps — recompute tired/facing/dynamic censuses from
   overlay; guides rendered with recorded a/d have attacker/defender
   reversed on those entries (placement formulation may also flip:
   J_Opponent direction was chosen per recorded labels).
2. 50 outcome-conflict segments need branch-role labels (deliverer ≠
   name-a) before reversal/comeback chaining uses them.
3. 19 AMBIGUOUS a/d (Waist Lock same-side etc.) — eye-check or accept.
4. Category still 0 file-given; fetch slot-map/library derivation or keep
   UNKNOWN/INFERRED. 266 names UNKNOWN in the files themselves (243 TBD).
