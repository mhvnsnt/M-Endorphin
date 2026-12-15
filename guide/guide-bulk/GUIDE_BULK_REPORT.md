# Lane D — Bulk guide-data extraction + variation test (M-Endorphin phase 3)

Date: 2026-12-15. Lane dir: `~/workspace/m-endorphin-phase3/guide-bulk/`.
Repo untouched (coordinator lands).

**Result: done.** All 22 distinct held spear/clothesline clips in the
local anim26 bundles (22–25) extracted into the Dynamic Move Layer
guide schema: **8 pair guides (16 clips) + 6 single-segment guides**.
Facing bug fixed (defender rotated by `J_Opponent` frame-0 yaw, Lane E
method) and re-verified by eye. Five-repeat variation test + grab
constraint run on the plain named **Spear 4 (motion 42596)** guide from
Lane E, checked VIDEO with measured variation.

## Owner corrections applied (verbatim where given)

- Motion 938 labelled exactly: **opponent REVERSAL branch of Spear
  opp on Apron, owner-identified reversal segment, file name kept**
  (259f pair). Never presented as the spear itself; value as
  reversal/interrupt data. Correct read: apron opponent reverses,
  attacker kneed, bounces back.
- Headline proof uses plain named move first, variants labelled as
  variants. Plain "Spear" = motion **33965** (file-given names
  "Spear", "Spear 17"), **not held converted locally** (linkage
  file-known, 0 clips; no clip with source_motion_id 33965 in local
  anim26 zips 20/22/23/24/25). Headline plain named spear is Lane E's
  **Spear 4, motion 42596** (verified held bank). Fetch job for 33965:
  extract MotionArea_33901_34000.clips from bakedfile01/03 on Oracle
  (Lane E REAL_SPEAR_REPORT.md §6).
- Standing rule verbatim (in catalogue.json + CATALOGUE.md):
  "PULL ANIMATIONS CORRECTLY (user, 2026-12-15): move animations
  pulled from WWE 2K and commercial games must come through
  correctly: right segment/branch (hit vs reversal vs miss), right
  pairing, right facing/orientation, right alignment, verified by
  eye side by side against source before presenting. A technically
  complete clip presented as the wrong move is a failure. Headline
  proof uses the plain named move first; variants labelled as
  variants."
- Per-clip checklist on every catalogue entry: right segment/branch
  (hit/reversal/miss), pairing, facing/orientation, alignment,
  verified by eye side by side.

## 1. Bulk extraction

Inventory: record indexes of `top-rope-anim26-22..25` joined to bundle
zips = 22 distinct clips, motions 938 (10), 1284 (9), 4759 (1),
50723 (2). Method = phase-2 FK (universal rest, bind-relative quats
`local_q*clip_q`, hips offset `[x,y,-z]`) **plus facing fix**:
defender placed at `J_Opponent` frame-0 `[x,-y,-z]` and rotated about
Y by `J_Opponent` frame-0 yaw around the placement point
(`scripts/guide_lib.py: opp_placement_yaw/rotate_yaw`, Lane E method).
Placement modes tried per pair (defender-at-attacker-J_Opponent,
attacker-at-defender-J_Opponent for continuation segments, as-is for
24-track clips with no `J_Opponent`); coincident-origin placements
rejected (initial pelvis separation ≥0.3 m); best measured alignment
wins, mode recorded. Roles by observed motion (fall/sell = defender,
charge = attacker); source roles unknown in files.

Schema conformance: every guide carries all phase-2 top-level keys
(move_id, file_given_name, source, actors, duration_s, loop, space,
phases, alignment, root_motion, ik_targets, joint_targets 30 Hz,
contacts, timing_windows, strength_profile, exit_states) plus
`label`; alignment includes relative_yaw_deg applied + facing_check
with facing-vs-direction angles frame 0. Verified programmatically
(no missing keys, 14/14 guides).

### Pairs (8)

| motion | file-given name | f | attacker → defender | mode | closest | contact f | yaw |
|---|---|---|---|---|---|---|---|
| 1284 | Spear vs Double Stacked Opp in Corner | 198 | A455A245A28E3B93 → BB329E55160F7681 | def@atk J_Opp | 0.035 m f25 haL→pelvis | 2 | −180° |
| 1284 | Spear vs Double Stacked Opp in Corner | 286 | A455A145A28E39E0 → BB329D55160F74CE | atk@def J_Opp | 0.039 m f108 kneeL→kneeR | 0 | 0° |
| 938 | Spear opp on Apron (265f variant) | 265 | 4F392BDEDBD4853C → AF7623E55AE2556F | as-is, no J_Opp | 0.041 m f133 haL→chest | 122 | — |
| 938 | Spear opp on Apron (266f variant, connect, opp falls off apron) | 266 | AF8E2DE55AF6F84E → 4F2141DEDBC018BD | def@atk J_Opp | 0.056 m f25 chest→pelvis | 18 | −180° |
| 50723 | Triple Clotheslines | 527 | 2F14D2D6B2C62A23 → 64C0EEBE4D812EF0 | as-is, no J_Opp | 0.089 m f89 elL→chest | 24 | — |
| 1284 | Spear vs Double Stacked Opp in Corner | 103 | A455B045A28E535D → BB329855160F6C4F | as-is, no J_Opp | 0.119 m f19 haL→pelvis | 7 | — |
| 938 | Spear opp on Apron **REVERSAL branch** | 259 | AF7622E55AE253BC → 4F392CDEDBD486EF | def@atk J_Opp | 0.144 m f43 haR→kneeR (knee reversal contact) | 21 | 180° |
| 938 | Spear opp on Apron (116f variant) | 116 | AF8E32E55AF700CD → 4F213CDEDBC0103E | as-is, no J_Opp | 0.246 m f8 elL→pelvis (weak, starts mid-contact) | 0 | — |

All variant pairs labelled variants, branch identity unknown except
the owner-identified 938 reversal. Facing eye check
(`proof/pairs-contact-sheet.jpg`, red facing arrows): yaw-rotated
defenders (938 259/266, 1284 198) now face the attacker — 938
reversal defender knee up facing the charge, as owner read. As-is
24-track pairs carry no `J_Opponent` rotation data; defender facing
there is as-authored shared-space and flagged unverified in
checklist (arrows still same-direction; do not present those as
facing-verified).

### Singles (6, pairing failures honest)

- 4759 "Reach - Left Arm Clothesline 2" 9DEF765962FFEF25 136f —
  reach/miss segment, no defender partner held.
- 938 4F2140DEDBC0170A 75f, AF8E2EE55AF6FA01 91f — no same-frame
  partner held locally.
- 1284 A43A3845A276BFBD 64f — no partner.
- 1284 A455AF45A28E51AA + BB329755160F6A9C 206f — stacked-defender
  segments; third performer clip (048B9D4C2195F231 in linkage) not in
  local bundles, pair alignment >0.35 m, kept single. Likewise 1284
  set is missing 048B* third-performer clips generally; 938 set
  missing 940DA7B320C4CDEE (3-track) in linkage.

## 2. Five-repeat variation test (Spear 4, motion 42596)

`scripts/drive_variation.mjs` on Lane E guide
`../real-spear/guide_spear-4_motion42596.json` (clips
9136324C8228224D + 457A6A6449AEB78E), prototype verlet ragdoll,
guide motors with physics owning the sell after contact (defender
guide ×0.12, attacker ×0.25 ramping back for recovery).
Video: `proof/variation-grab.mp4` (1280×540, 30 fps, 540 frames,
18.0 s, 3,290,099 B, sha256
`2ec95a9691f9e03a3f85756e53cf792f03fc4cc57eacc4cf592cb301a9de3fda`),
sheet `proof/variation-contact-sheet.jpg`, data
`proof/variation-output.json`. Checked by eye: defender faces
attacker, spear folds defender to mat, attacker recovers standing
(R3 slow entry visibly different: attacker stays down/bent).

| run | variation | contact t | contact point | def fall dir | def pelvis end | atk pelvis end |
|---|---|---|---|---|---|---|
| R1 | baseline | 0.033 s | [0.918,1.111,0.024] | −156.9° | [0.209,0.16,−0.386] | [0.363,0.971,−0.227] |
| R2 | entry speed ×1.5 | 0.033 s | [0.918,1.120,0.017] | −157.3° | [0.222,0.16,−0.373] | [0.362,0.971,−0.226] |
| R3 | entry speed ×0.6 | 0.050 s | [0.909,1.118,0.027] | −158.6° | [0.131,0.16,−0.386] | [0.655,0.512,−0.242] |
| R4 | entry angle +20° | 0.033 s | [0.914,1.118,−0.030] | −149.4° | [0.249,0.16,−0.511] | [0.484,0.972,−0.469] |
| R5 | stiffness ×0.25 | 0.033 s | [0.919,1.105,0.025] | −145.5° | [0.320,0.16,−0.545] | [0.343,0.955,−0.229] |

Measured variation: fall direction spread 13.1°, defender end
position spread 0.19 m (x) / 0.17 m (z), contact timing 0.033–0.050 s,
contact point z shifts 5.7 cm on angle run, attacker end state
differs (standing vs down on slow entry). Honest limit: speed ×1.5
barely changes outcome (segment starts at lunge, contact at 0.033 s;
entry speed has almost no run-up to act on in this sync segment).

## 3. Grab constraint

R6 in same video: attacker hands attach to defender pelvis at
measured guide contact t=0.10 s (closest frame 6), captured world
offsets held by force-limited constraint (stiffness 0.5, break
stretch >0.35 m), released after 1.0 s. Result: **held, never
broke**; max stretch 0.023 m; handL-to-defender-pelvis distance
mean/max 0.386/0.387 m through the drive; defender displacement at
1.5 s [−0.968,−0.76,−0.695] vs baseline [−0.948,−0.76,−0.558] —
grab drives defender 0.14 m further laterally. Green link lines in
video at contact. Wall: none for this move; offsets are world-frame
(not pelvis-rotating), so wrap does not track defender roll —
next action is pelvis-local offset frame + arm IK.

## 4. Limits

- Plain "Spear" 33965 not held (fetch job above); Spear 4 is
  headline until then.
- As-is pairs (no `J_Opponent`) facing unverified; 1284 multi-
  performer sets incomplete locally (048B* clips missing).
- Guide joint targets are world positions, not rotations.
- Variation speed axis weak on lunge-start segment; needs charge
  segment pairing or approach locomotion splice for full run-up.
- Strength profile template tuning, not source data.

## 5. Files

- `GUIDE_BULK_REPORT.md`, `CATALOGUE.md`, `catalogue.json`
- `guides/` 14 guide JSONs (8 pairs + 6 singles)
- `scripts/guide_lib.py`, `scripts/bulk_extract.py`,
  `scripts/render_pairs_sheet.py`, `scripts/drive_variation.mjs`,
  `scripts/render_variation.py`
- `prototype/ragdoll.js` (copy of phase-2 prototype body)
- `proof/pairs-contact-sheet.jpg`, `proof/variation-grab.mp4`,
  `proof/variation-contact-sheet.jpg`, `proof/variation-output.json`

Reproduce: `python3 scripts/bulk_extract.py && python3
scripts/render_pairs_sheet.py && node scripts/drive_variation.mjs &&
python3 scripts/render_variation.py`

## 6. Ranked next steps

1. **Fetch plain Spear 33965** (Oracle MotionArea extraction, Lane E
   §6) — canonical headline if it reads as the spear.
2. **Grab pelvis-local frame + arm IK** so wrap tracks roll; then
   grab-break variation runs (stiffness/weight) for interrupt depth.
3. **Charge-segment pairing** for Spear 4 long segment
   (9132AC4C822508C4, role unknown) so entry-speed variation has a
   run-up to act on.
4. **Convert missing 1284 third-performer + 938 3-track clips** from
   held bank so stacked/apron sets are complete three-body guides.
