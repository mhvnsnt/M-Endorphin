# Lane E — Real named Spear guide proof (M-Endorphin phase 3 correction)

Date: 2026-12-15. Lane dir: `~/workspace/m-endorphin-phase3/real-spear/`.
Repo untouched (coordinator lands; integration flag-blocked).

**Result: done.** Headline proof is now a plain named Spear takedown,
**"Spear 4", motion_id 42596**, extracted from the held bank, defender
facing corrected, side-by-side source-vs-physics video checked by eye.
Motion 938 is relabelled as the owner-identified **reversal** segment
with facing corrected, and re-proved. Plain "Spear" motion 33965 clips
are **not local** (fetch job in §6) — that did not stall this lane:
verified plain Spear 4/6/8/11/18 clips were in the held bank.

**For the playable lane:** consume
`guide_spear-4_motion42596.json` — same Dynamic Move Layer schema as
the phase-2 guide (`joint_targets.frames[]` at 30 Hz, 15 joints/actor,
prototype space x=forward/y=up/z=right, `phases`, `contacts`,
`alignment` incl. facing check, `strength_profile`,
`observed_label`, `pull_checklist`). Do not use the phase-2 motion-938
guide as a spear; use
`guide_spear-opp-on-apron_motion938_REVERSAL_corrected.json` only as
reversal/interrupt data.

## Verbatim log (owner, Dec 15 2026)

- 13:22 CST: guide-move video using motion 938 "Spear opp on Apron"
  looks like reversal/miss/corner spear setup, not a spear.
- 13:23 CST: motion 938 segment shown is the opponent REVERSAL branch
  of Spear opp on Apron. Label exactly that (owner-identified reversal
  segment, file name kept). Value as reversal/interrupt data, never
  as spear itself. Plain named Spear takedown proof remains fix.
- 13:23 CST detail: motion 938 reversal render had defender BACK
  toward attacker instead of facing him when he reverses. Correct
  read: opponent on apron reverses spear, attacker gets kneed and
  bounces back from rebound. Fix defender facing/orientation in guide
  placement (J_Opponent rotation, not just position), verify facing
  by eye in every paired-move proof.
- 13:26 CST standing rule (AGENTS.md): pull move animations correctly
  from WWE 2K/commercial: right segment/branch (hit vs reversal vs
  miss), pairing, facing/orientation, alignment, verified by eye side
  by side before presenting. Headline proof uses the plain named move
  first; variants labelled as variants.

## Selection rule (documented, applied)

Headline proof = plain named move first, chosen for what it reads as
on screen; variants (apron/corner/springboard/reversal/miss) after,
labelled as variants. Technical completeness (track count) never
outranks segment/branch correctness.

## 1. Candidates (file-given names only)

Full table: `candidates.json` (from
`top-rope-savi-batch1/move-clip-linkage.json` + CAM names in
`top-rope-crosswalks/motion_id_file_given_names.csv`; sentinel 65535
excluded). Plain named Spears:

| motion_id | file-given name | linkage | clips in linkage | clip file |
|---|---|---|---|---|
| 33965 | Spear; Spear 17 | file-known | 0 | MotionArea_33901_34000.clips |
| 33916 | Spear 2 | file-known | 0 | MotionArea_33901_34000.clips |
| 33901 | Spear 5 | file-known | 0 | MotionArea_33901_34000.clips |
| 33927 | Spear 7 | file-known | 0 | MotionArea_33901_34000.clips |
| 33943 | Spear 13 | file-known | 0 | MotionArea_33901_34000.clips |
| 33947 | Spear 15 | file-known | 0 | MotionArea_33901_34000.clips |
| 42056 | Spear 3 | file-known | 0 | MotionArea_42000_42100.clips |
| 42090 | Spear 16 | file-known | 0 | MotionArea_42000_42100.clips |
| 42255 | Spear 14 | file-known | 0 | MotionArea_42250_42300.clips |
| 60154 | Spear 12 | file-known | 0 | MotionArea_60150_60170.clips |
| 60305 | Spear 10 | file-known | 0 | MotionArea_60300_60350.clips |
| **42596** | **Spear 4** | **verified** | **3** | **MotionArea_42550_42850.clips** |
| 42578 | Spear 6 | verified | 3 | MotionArea_42550_42850.clips |
| 42591 | Spear 8 | verified | 3 | MotionArea_42550_42850.clips |
| 42552 | Spear 11 | verified | 5 (3 full + 2×26-track) | MotionArea_42550_42850.clips |
| 42635 | Spear 18 | verified | 5 | MotionArea_42550_42850.clips |

Variants (not headline): 938 Spear opp on Apron / Reversal - Running
Spear to Opp on Apron, 1284 Spear vs Double Stacked Opp in Corner,
13010 Running Springboard Spear, 15665 Spear vs Table in Corner,
42249 Corner Trapped Spear, 45247/45903 Middle Rope Spear 1/2,
45725 Corner Springboard Spear, 45801/45835 Slingshot Spear,
56904 Suicide Spear, combos/dual/knee (34136/40003/40304/40305/
42850/42879/42888), 54 Spear vs Apron.

Chosen: **Spear 4 (42596)** because it is plain named, verified, and
its sync pair carries full `J_Opponent` p+q on both clips with
identical frame-0 placement — exact alignment + facing from file
data, no tuning. Spear 6/8 sync pairs have dummy `J_Opponent`
(q-only, identity, no p; placement would come from `J_anim_origin`),
Spear 11/18 pairs are longer/diagonal with roll-through recoveries;
all 17 verified clips were fetched, converted and measured
(`raw/`, `converted/`, `scripts/convert_candidates.py`) so the
choice is from observed motion, not names alone.

## 2. Source pair + extraction

| | Attacker | Defender |
|---|---|---|
| Clip id | `9136324C8228224D` | `457A6A6449AEB78E` |
| File-given name / motion | Spear 4 / 42596 | Spear 4 / 42596 |
| Raw source | `mhvnsnt/Bannon` main `assets/moves/2k26/clips-animit/9136324C8228224D.json` (held bank, 31,521 raw clips) | same path, `457A6A6449AEB78E.json` |
| Raw sha256 | `7028f2b2343a5dac8e88d601cf4af11e199c4b53a12cc101b97b7325f46d44a8` | `dc6d6b7b2b7f2c136239885dd5c72f4e1d98ac96bb7d396e2a4d137d3dd03b49` |
| Converted | `converted/9136324C8228224D.json` sha256 `138f299e…a9a8` | `converted/457A6A6449AEB78E.json` sha256 `405162ed…bac` |
| Raw clip file (metadata) | `MotionArea_42550_42850.clips` (bakedfile03, verified in linkage + clip-catalog: 8,166,768 B, 409 clips) | same |
| Frames/fps | 154 / 60 (2.567 s) | 154 / 60 |
| Tracks | 70 converted (73 raw) incl. `J_Opponent` p+q, `J_Dock`, foot-IK, fingers, cameras | 70, same |

Converter: same as anim26_22–25 bundles
(`top-rope/tools/rig/k26_to_universal.py` via
`top-rope-anim26-23/convert_worker.py`); raw `motion_id`/`move_name`
in each fetched file match the linkage (asserted in conversion).
Roles are unknown in the files (`action_role=null`); attacker/defender
assigned by observed motion + `_root` turn (attacker sync clip
`_root` yaw 180°, defender identity — same pattern on every pair
checked).

Guide: `guide_spear-4_motion42596.json` (331,598 B, sha256
`46643a5bf68d3adfbdb0a45a88ee515da641ff8883a4fe15978604567600a0fe`),
`scripts/extract_guide.py`. Same schema/method as phase 2, plus the
facing correction (§3) and `observed_label` + `pull_checklist`.

Measured: defender placement 1.111 m in front of attacker
(`J_Opponent` frame-0 stored `[0,0,-1.111]` → `[x,-y,-z]`);
contact already within 0.45 m at frame 0 (sync segment starts at the
lunge), closest head→chest **8.4 cm at frame 6 (t=0.10 s)**;
attacker pelvis y min 0.104 m, end 0.971 m (standing); defender
pelvis y min 0.068 m, end 0.070 m (down). Honest limit: this sync
segment starts at close lunge distance, not a long run-up; the
same-motion 201-frame segment `9132AC4C822508C4` is a separate
segment (role unknown, not paired here) and is not claimed as the
charge.

## 3. Facing correction (root cause + fix)

Phase 2 placed the defender at the `J_Opponent` position but ignored
its rotation. `J_Opponent` frame-0 q is a 180° yaw `(0,±1,0,0)` on
both Spear 4 clips and both 938 clips. Fix in
`scripts/extract_guide.py`: defender local pose is rotated about Y by
the `J_Opponent` frame-0 yaw around the placement point; placement
uses `[x,-y,-z]` per `RIG_ROUND_BRIEF.md` (phase 2 used `[x,y,-z]`,
moot at y=0). Frame-0 facing check recorded in every guide
(shoulder-axis facing vs direction to the other body):

- Spear 4: attacker 5.0° off direction to defender; defender 14.0°
  off direction to attacker. Facing each other. ✓
- Motion 938 corrected: attacker 13.4°; defender 7.9°. ✓
  (Unrotated phase-2 placement put defender facing ~180° away —
  back toward attacker, as the owner said.)

**Flag for coordinator:** `m-endorphin-phase3/guide-bulk/scripts/
guide_lib.py` `pose_at` has the same position-only placement; bulk
guides need the same yaw rotation before they are presented.

## 4. Proof video (checked by eye)

`proof/real-spear.mp4` (1280×540, 30 fps, 180 frames, 6.0 s,
1,294,530 B, sha256
`f3c93a4939a3d459a1ac91d234294fb7142b13e8476327f7930a1215c26c254a`)
+ `proof/contact-sheet.jpg` + `proof/drive-output-spear4.json`.
Left = source guide skeleton, right = prototype verlet physics body
(ghost = guide), red head tick = facing. Run A clean, Run B
defender-offset interrupted test (+0.65 m lateral test offset, not
source data).

By eye, Run A reads as a spear: defender facing attacker with arms
up, attacker lunges head/shoulder into the midsection with arms
forked forward, defender folds/flips backward legs-up, both go to
the mat, attacker push-up recovers to standing over the defender,
defender stays down. Physics contact t=0.033 s, max penetration
2.4 cm; mean tracking error attacker 9.0 cm / defender 12.4 cm
(fast flip; peak defender error at impact, then recovers);
physics defender pelvis ends 0.16 m (capsule floor) vs guide
0.07 m, attacker pelvis end matches guide within 1 cm.
Run B is glancing/interrupted, not a pure whiff (contact t=0.32 s,
max pen 2.1 cm; defender sell remains guide-biased) — labelled as
such in the video and here.

## 5. Motion 938 relabelled + corrected

`guide_spear-opp-on-apron_motion938_REVERSAL_corrected.json`
(544,613 B, sha256
`2727b319a0ffa812c419ba6f00349fa606f214f230707f166a8d5361439e04d3`):
file-given name "Spear opp on Apron" kept, `observed_label` =
owner-identified reversal segment (opponent on apron reverses spear,
attacker kneed, bounces back). CAM names for 938 also include
"Reversal - Running Spear to Opp on Apron", consistent with the
owner ID. Corrected placement: defender 3.006 m in front, 0.202 m
to side, yaw 180°; measured closest head→chest 43.1 cm at frame 47
(knee reversal — head never drives through), both end standing
(pelvis y end attacker 0.984 m, defender 1.025 m). Phase-2 numbers
(contact t=0.417 s, 5.3 cm) were artefacts of the unrotated
placement and are superseded.

`proof/motion938-reversal-corrected.mp4` (284 frames, 9.47 s,
sha256 `0b1c0f943a12027aeef1e710a7ae13821f4b7d1693982d3b958d8b0647c12f78`)
+ `proof/contact-sheet-938reversal.jpg`, checked by eye: defender
faces the charging attacker, knee raised into him at contact,
attacker bounces back bent over and recovers, defender stays on his
feet. Physics Run A contact t=0.667 s, max pen 0.9 cm, mean error
attacker 4.6 cm / defender 4.1 cm; Run B sidestep = no contact
(max pen 0.7 cm), a clean whiff contrast.

## 6. Fetch job (plain "Spear" 33965 + file-known Spears)

Not local, stated fast: motion 33965 "Spear"/"Spear 17" and Spear
2/3/5/7/10/12/13/14/15/16 are file-known only (0 clips in linkage);
their `MotionArea_33901_34000.clips` / `42000_42100` / `42250_42300`
/ `60150_60170` / `60300_60350` files are not in the extracted bf03
subset catalog on this machine, and no clip hashes are known, so
they cannot be pulled from `clips-animit` by hash. Fetch job:
extract those MotionArea files from bakedfile01/bakedfile03 on the
Oracle VM (`/data/2k`, fg-01.bin source per
`top-rope-cak-extract/MANIFEST.md`), decode clips with motion_id in
{33965,33916,33901,33927,33943,33947,42056,42090,42255,60154,60305},
land raw hashes into the bank, then convert with the same converter
and run the §7 checklist. Until then Spear 4 is the headline plain
named spear; do not present 33965 as held.

## 7. Per-clip pull checklist (standing rule, applied)

Every guide JSON carries `pull_checklist` with: segment/branch
(hit vs reversal vs miss), pairing, facing/orientation, alignment,
eye verification. Summary for this lane:

- Spear 4 sync pair: plain named hit/takedown branch; equal-frame
  pair, full `J_Opponent` p+q both clips; defender yaw-rotated,
  facing check 5°/14°; placement from file, contact measured 8.4 cm;
  contact sheet + video checked by eye. ✓
- Motion 938 pair: owner-identified reversal branch, labelled
  reversal, never spear; facing corrected, check 13°/8°; knee +
  bounce-back verified by eye. ✓
- Spear 6/8/11/18 clips: fetched/converted/measured as candidates
  only; not presented as proof (6/8 dummy `J_Opponent` placement,
  11/18 roll-through/diagonal). Long same-motion segments
  (201/202/184/273/289f): role unknown, not claimed.
- Unknown stays unknown: roles, segment branch identity beyond
  observed/owner ID, and 33965 clip hashes are not invented.

## 8. Files + reproduce

- `REAL_SPEAR_REPORT.md`, `candidates.json`
- `guide_spear-4_motion42596.json`,
  `guide_spear-opp-on-apron_motion938_REVERSAL_corrected.json`
- `raw/` (17 fetched raw clips, 13 MB), `converted/` (17 k26c/2)
- `scripts/convert_candidates.py`, `scripts/extract_guide.py`,
  `scripts/drive_guide.mjs`, `scripts/render_video.py`
- `prototype/src/ragdoll.js` (copy of phase-2 prototype body)
- `proof/real-spear.mp4`, `proof/contact-sheet.jpg`,
  `proof/drive-output-spear4.json`,
  `proof/motion938-reversal-corrected.mp4`,
  `proof/contact-sheet-938reversal.jpg`,
  `proof/drive-output-938reversal.json`

Reproduce:
`python3 scripts/convert_candidates.py && python3 scripts/extract_guide.py && node scripts/drive_guide.mjs guide_spear-4_motion42596.json proof/drive-output-spear4.json -0.3 && node scripts/drive_guide.mjs guide_spear-opp-on-apron_motion938_REVERSAL_corrected.json proof/drive-output-938reversal.json 0.25`
then the two `render_video.py` calls in §4/§5 titles.

## 9. Limits / ranked next steps

1. **Apply the facing fix to guide-bulk** (`guide_lib.py`) and
   re-extract/re-check any bulk guide already produced — same bug,
   every paired move. Why first: playable lane will consume bulk
   guides next.
2. **Fetch 33965 plain "Spear"** per §6 and, if it reads as the
   canonical spear, promote it to headline with Spear 4 as variant.
3. **Charge segment pairing**: identify the long same-motion
   segments' role/branch from CAM/adefs data (not guesswork) so the
   guide can include the full run-up, or splice approach locomotion
   in the playable lane.
4. **Grab constraint on contact** (hands attach at measured contact)
   so the wrap drives the defender instead of guide motors alone;
   Run B defender sell is still guide-biased.
