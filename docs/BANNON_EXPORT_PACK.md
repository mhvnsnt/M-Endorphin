# Bannon export pack — clean-from-source animations from M-Endorphin

Owner direction Dec 18 17:35 CST, corrected 17:39 CST: M-Endorphin
perfects animations / skeleton / rig clean from source so that EVERYTHING
that moves, fixes or corrects animations crosses over and stacks onto
Bannon's models — all animations, cleaner source mapping/mechanics,
targeting, weighting, rig, whatever is missing or broken in Bannon.
What does NOT cross: Bannon characters/models never go into M-Endorphin,
and M-Endorphin procedural models/ring never go to Bannon. Both crews
share the same animation bank (exact current difference counted below).
This file is the consumable handoff for the Bannon crew. Everything below
is in this repo (mhvnsnt/M-Endorphin, main); nothing needs to be
re-derived.

## Animation bank — exact difference (counted Dec 18, not the same bank yet)

Shared universe: 14,999 CAM records / 8,168 motions (Bannon
`assets/moves/2k26/move-bank-index.json`, batch 10, Dec 17).

| | M-Endorphin (this pack) | Bannon-game (main 3c2d523) |
|---|---|---|
| Entries | 2,479 guides (1,450 paired / 1,029 singles) | 1,039 / 14,999 records bound (file present); 660 / 8,168 motions bound |
| Unique source clips | 3,884 clip hashes referenced | 5,800 clips-animit clip files |
| Paired coverage | 1,450 paired guides, placement applied | 222 paired motions (pair file or K26 ATK+VIC); 264 paired records |
| Gate-clean | 2,336 evidence-pass / 143 quarantined | bound_code 77 (code-referenced); play proof still owed per batch docs |

Clip-hash intersection (exact, counted Dec 18 from Bannon-game tree
`assets/moves/2k26/clips-animit/` vs this pack's `source_clips`):
**shared 3,009 · M-Endorphin-only 875 · Bannon-only 2,791.**
So the banks overlap but are NOT identical: Bannon holds 2,791 raw clips
M-Endorphin guides don't reference yet, and 875 clips behind M-Endorphin
guides are not in Bannon-game clips-animit. Closing to one shared bank =
land the 875 into Bannon, guide/convert the 2,791 Bannon-only clips here,
and keep extracting the unbound remainder (13,960 records / 7,508 motions
unbound in Bannon; archive extraction 0/7,224 motions, Oracle offline).
Neither repo holds the full ~15,000 yet — do not claim otherwise.

## Where the guides live

- `docs/dec17/source-physics/guides_source_all_part1.js` … `part12.js`
  — the full source-exact guide bank, REBUILT Dec 18 with recorded
  J_Opponent placement applied (the Dec 17 build dropped placement on 590
  paired entries, defender misplaced at origin — do not use any older copy).
  2,479 entries total: 2,471 registry entries (1,449 paired / 1,022 singles)
  + 8 rebuilt not-exact entries merged in. `spear4` was a duplicate entry
  and is retired (map to its held pair).
- `docs/dec18/moreperfect/guides_notexact9_rebuilt.js` — the 8 rebuilt
  entries standalone (also merged into the parts above).
- `docs/dec18/moreperfect/triage.json` — per-entry registry: key, name,
  paired, recorded mode, placement, source clip ids, full metrics,
  regate_fails, evidence_fails, classification, reselect candidate.
- `docs/dec18/moreperfect/regate_results.json` — placement-corrected
  re-gate, same thresholds as Dec 17.
- `docs/dec18/moreperfect/AUDIT.md` — root-cause audit + evidence gate.
- `docs/dec18/tired/` — tired-branch census/gate (Pedigree 2/3/4, Sweet
  Chin Music 2; owner verdict Dec 18 17:34: tired SCM placement correct,
  Pedigrees correct).
- `docs/dec18/reversals/` — reversal census (90 named, 75 gate-pass) +
  any-to-any reversal design.
- Rebuild script: `docs/dec18/moreperfect/rebuild_guides_placement.py`
  (placement transform proven in `docs/dec18/moreperfect/triage.py`).

## Guide format (per entry, keyed by move_id)

Each part file is `window.GUIDES_SOURCE_ALL_<n> = { <move_id>: {...}, ... };`

- `name`, `move_id`, `source_clips: {a, d}` (retail clip ids, attacker /
  defender; `d` absent on singles)
- `alignment_mode: exact_source_fk_root_hierarchy+recorded_j_opponent_placement`
- `recorded_mode` — the registry alignment mode from the source files
  (e.g. `defender_at_attacker_j_opponent_frame0_yaw_rotated`,
  `as_is_own_root`, `as_is_shared_space_no_j_opponent`)
- `placement` — `raw`, `def_at_atk_jopp:<source>` or
  `atk_at_def_jopp:<source>` (590 entries carry J_Opponent placement:
  583 defender-at-attacker, 7 attacker-at-defender)
- `gate_pass` / `gate_fails` — same-threshold gate (below)
- `evidence_pass` / `evidence_fails` / `classification` / `quarantined`
  — evidence gate (below); quarantined = evidence fail, do not proof-show
  or ship as clean until fixed/reselected
- `reselect` — for end_unsettled entries: verified same-motion longer
  gate-pass replacement, or `REJECTED_cross_motion_do_not_swap`
- `frames[]` — 30 Hz subsample of the 60 Hz source (every 2nd frame +
  final frame), `t` in seconds, coordinates in metres, 3-decimal rounding,
  origin = attacker pelvis frame 0 with y zeroed (floor plane y=0).
  `frames[].a` = attacker, `frames[].d` = defender (paired only).
  15 joints per body, fixed set:
  `pelvis chest head shL elL haL shR elR haR hipL kneeL footL hipR kneeR footR`
  mapping to source bones `J_Hips J_Chest J_Head J_Shoulder_L J_Elbow_L
  J_Wrist_L J_Shoulder_R J_Elbow_R J_Wrist_R J_Leg_L J_Knee_L J_Foot_L
  J_Leg_R J_Knee_R J_Foot_R`.

## Source-exact FK method (the standard — do not re-invent)

Every guide is reconstruction C: FK through the source file hierarchy —
`J_Root` `_root` quaternion+position, `J_Hips` `_hipsLocal`, every track
quaternion composed down the universal rig — then ONE global rigid proto
mapping. No heuristic toggles, no blanket transforms, no own-axis/origin
guesses (both retired Dec 17 after they broke facing). Joint/facing error
vs source = 0 by construction; owner verdict Dec 17: first two source-exact
moves perfect, this gate applies to all thousands, physics variance goes
ON TOP (angle/velocity/speed/torque/stamina), never instead.

### Placement rule (exact pairing law)

The paired source animation directs BOTH bodies, including reorientation.
Where the recorded mode carries J_Opponent placement, the partner body is
placed rigidly by the J_Opponent frame-0 position + yaw recorded in the
source clip (transform: mirror-Z to proto space, `place_defender_jopp`
frame-0 pos+yaw, mirror back — see triage.py). Never guess, toggle or
"correct" placement after the fact. No exact placement data = labelled
not-exact/quarantined, never shown as paired proof. Dropping this step is
exactly what misplaced the defender at origin on 590 entries in the Dec 17
build and faked 496/521 pelvis-penetration fails.

## Gate thresholds

Same-threshold gate (placement-corrected): **2,105 / 2,471 pass**
(+8 rebuilt all pass = 2,113 / 2,479).
Fail if any of: `no_contact` contact_min > 0.35 m (paired),
`joint_speed` max joint speed > 20 m/s at 60 Hz,
`below_floor` min joint y < −0.10 m,
`end_unsettled` end pelvis speed > 3 m/s,
`pelvis_penetration` min pelvis separation < 0.18 m (paired).

Evidence gate (source-decided, thresholds NOT loosened — warn classes
separated from real defects): **2,328 / 2,471 pass, 143 fail**
(+8 = 2,336 / 2,479). Real fails: end_unsettled 104 (incomplete segments
ending mid-travel; 92 have a longer same-name gate-pass candidate —
branch identity must be verified per entry before swapping; lane-4 rebuild
marks verified same-motion reselections in `reselect`), pelvis 17,
no_contact 13, below_floor 9 (deep, wrong-height segments), joint_speed 2
(real teleports). Warn classes (eye-check before show, not proof-blocking):
mild/mid limb dip 117, source-true strike snap 54, exact-FK contact
divergence 45, close grapple 30.

Permanent source gate (Dec 17): source-error median > 0.05 m = fail;
facing > 15° from source face0 = fail; any change worsening joint error or
facing vs previous formulation = fail and revert; full animation as in the
2K26 moveset-editor preview (setup → move → sell → end pose), downed body
stays where source puts him.

## How Bannon consumes this (targeting / weighting / rig)

1. **Targeting**: use the guide pair as ground truth for relative
   placement — frame-0 pelvis separation (`sep0` in triage.json metrics),
   facing, contact timing/point, and full root paths of BOTH bodies.
   Bannon's grapple/strike entry should solve to the source pair geometry,
   not to a hand-tuned offset. `placement`/`recorded_mode` tell you which
   body the source anchored and where the partner starts.
2. **Rig**: retarget from the 15-joint source-exact positions as the
   reference pose stream; the referee-clean standard applies — every
   Bannon model must look as clean as the source (no crush/twist/cross/
   fold). If Bannon's retarget/IK/pose-writer layers glitch the fighters,
   replace that setup with the source file hierarchy setup above instead
   of patching homebrew layers. Check left/right bone chains and poles
   for swapped sides (arms folding behind back / X across chest).
3. **Weighting**: validate skinning against guide joint positions per
   frame — a correctly weighted model tracks the 15 reference joints with
   no limb stretch, twist or crunch through the full segment; measure
   joint-position error of the skinned model vs guide, gate at the same
   0.05 m median source-error standard.
4. **Selection**: ship `evidence_pass` entries first (2,336); quarantined
   entries stay out until reselected/fixed. Use `reselect` verified
   replacements for end_unsettled; never swap cross-motion candidates.
5. **Physics/variance on top**: source core intact through entry/contact;
   angle, velocity, speed, torque, stamina/tiredness decide impact and
   aftermath so moves are not canned-identical. Tired branches and
   reversal chains: see `docs/dec18/tired/` and `docs/dec18/reversals/`.
   Owner orders Dec 18 17:34: variant system + SCM pin orbit fix (pin
   orbit defect is in the SCM pin follow-through — fix orbit around own
   axis, source pair geometry is the gate).

## Known defects (named, not hidden)

- 143 evidence-gate fails quarantined (breakdown above); Waist Lock family
  appears in pelvis + no_contact + placement-defect classes — re-pair first.
- 45 no_contact warns: exact-FK hand positions diverge 0.55–0.67 m median
  from proto on those entries while pelvis separation matches — audit
  `_root` quaternion composition vs source before trusting contact truth
  there; do not loosen the 0.35 m threshold.
- 3 Waist Lock entries: sep0 < 0.05 coincident start = wrong recorded mode
  (`as_is_own_root`), needs J_Opponent placement or re-pair.
- Legacy guides elsewhere in the repo at 15 Hz are a named defect; these
  parts are 30 Hz subsamples of 60 Hz source. True fix for legacy sets is
  re-extract at 30/60 Hz.
- Extraction still 0/7,224 archive-bank motions — Oracle runners offline.
  Held bank is what this pack covers; do not claim the full ~15,000.
- No Bannon models/binaries in this repo, by owner law. This pack is
  data + standard only; models stay in Bannon.
