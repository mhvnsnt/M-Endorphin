# M-Endorphin queue guides — Dec 21, 2026

All 53 queue entries decoded/converted; 24 source-exact guides built
(15 pairs, all gate-PASS; 9 singles). Nothing run inside
`~/workspace/m-endorphin-modtools-dec20`. No git/push (coordinator wires).

## Pipeline
Banks in `~/workspace/m-endorphin-queue-pull-dec20/banks/` ->
K26Decode `--decodebank-hashes` (53/53 decoded, 53/53 finite; `raw/`) ->
`fast_convert.convert_fast` (decode-dec19, k26c/2 keyframed; `converted/`,
53 files, each with `_queue` provenance) -> dense-packed convert variant
(guideconv-dec17 precedent) -> exact FK (`audit843.exact_poses` math;
Rig/JOINT_MAP from `m-endorphin-phase4/anim-wave1/scripts/guide_lib.py`;
batched sample/qmul/qrot equivalents of guide_lib, since the
m-endorphin-batch clone holding batch_pipeline was swept) -> guides
30Hz (step 2 from 60fps, last frame kept), 15 joints, origin = attacker
pelvis frame0 (y=0), wholebank/source-all entry format.

Validations: reconstructed exact FK vs cached exactcache poses for clip
2B43F4305C58E37F (anim26_22_base.zip, 259f): max abs diff 1.6e-06 m.
`triage.place` reconstruction
`mir(rot_yaw(mir(P)) + [opp_z, opp_y, -opp_x])` proven exact against
facing-rebuild-dec19 batch1 recorded metrics (sep0/contact_min/pelvis_y0
match to 0.000 on 14 entries incl. intermediate yaws).
All 24 guide JSON + bundle JS + 53 converted JSON load, finite, 15 joints/actor.

## Pairing evidence (source file data only, never guessed)
- FNV-1a-64 clip name `<motion:05d><a|b><nnn>` exact hash match recovered
  for 39/53 clips = every body clip (a=attacker, b=receiver per
  k26-clip-roles note, labelad-dec19). Same motion + same suffix a+b = pair.
- role-map.json / k26-clip-roles.json: 0 hits for these 53 hashes.
- J_Opponent: present only in 73-track clips; frame0 p nonzero in some
  (placement formulations), all-zero in Spear a000/a001/a002 (no placement
  from those clips). 26-track clips have no J_Opponent track at all;
  their pairs pass on raw exact overlay (shared source space).
- Placement chosen per pair by facing-rebuild judge/score over file-given
  formulations (raw overlay always candidate, preferred when passing).
- 14 non-body clips (22602, 3-track x7 + 11-track x7): no J_Root/J_Hips/
  body joints (unknown hashes + `vector`), no FNV a/b name -> role UNKNOWN,
  converted-only, no guide frames invented. Suffix-group candidates by
  frame-count proximity only, ambiguous where counts duplicate/nearly
  coincide (see registry.json).
- CAM names: 56221/56520 single named; 33902 Sweet Chin Music 1 (+TBD);
  33965 Spear/Spear 17 and 22602 seven names (Attitude Adjustment 8,
  Butterfly DDT 2, Chokeslam 13, Pedigree 5, Powerbomb 18, Powerslam 12,
  Styles Clash 2) are motion-level only - which suffix branch is which
  name is NOT in held file data, labelled named-multiple-branch-unknown.
  22602 structure is exactly 7 suffix groups (000-060 step 10) x
  (a + b + 3-track + 11-track) = 28, matching its 7 CAM records.

## Counts
53 clips: 39 body (26-track x23, 73-track x16), 14 non-body.
15 pairs PASS (10 raw_exact_overlay, 5 placed), 0 quarantined.
9 singles (a-side only, no b clip among queue entries for that suffix).
Per motion: 22602: 7 pairs + 14 non-body; 33902: 3 pairs + 5 singles;
33965: 2 pairs + 4 singles; 56221: 1 pair; 56520: 2 pairs.

## Pairs (chosen formulation, gate metrics)
| Guide | a (attacker) | d (receiver) | frames a/d | formulation | sep0 | contact_min | face0 |
|---|---|---|---|---|---|---|---|

| motion_22602_000_202A7A0B_6B006E02 | 22602a000 202A7A0B | 22602b000 6B006E02 | 1346/1346 | raw_exact_overlay | 0.842 | 0.061 (head->haL@801) | [17.7, 138.8] |
| motion_22602_010_202DE00B_6AFCE802 | 22602a010 202DE00B | 22602b010 6AFCE802 | 1161/1161 | raw_exact_overlay | 0.873 | 0.038 (haR->head@373) | [17.6, 138.6] |
| motion_22602_020_2023EE0B_6B077A02 | 22602a020 2023EE0B | 22602b020 6B077A02 | 1857/1857 | raw_exact_overlay | 0.756 | 0.036 (hipR->haL@319) | [16.1, 138.7] |
| motion_22602_030_2026F40B_6B03F402 | 22602a030 2026F40B | 22602b030 6B03F402 | 1857/1857 | raw_exact_overlay | 0.756 | 0.027 (haL->head@674) | [16.1, 138.7] |
| motion_22602_040_2037F20B_6B0E0602 | 22602a040 2037F20B | 22602b040 6B0E0602 | 1351/1345 | raw_exact_overlay | 1.027 | 0.039 (haR->shL@687) | [37.0, 138.9] |
| motion_22602_050_203B780B_6B0A8002 | 22602a050 203B780B | 22602b050 6B0A8002 | 1191/1191 | raw_exact_overlay | 0.873 | 0.009 (haR->kneeR@667) | [17.6, 138.6] |
| motion_22602_060_2031660B_6B14F202 | 22602a060 2031660B | 22602b060 6B14F202 | 1064/1064 | raw_exact_overlay | 0.96 | 0.063 (haL->elR@568) | [0.6, 138.7] |
| motion_33902_010_2C1D15CA_E14E0DD3 | 33902a010 2C1D15CA | 33902b010 E14E0DD3 | 166/166 | raw_exact_overlay | 2.202 | 0.072 (footR->haR@24) | [104.8, 8.0] |
| motion_33902_090_2C3825CA_E1329DD3 | 33902a090 2C3825CA | 33902b090 E1329DD3 | 116/98 | raw_exact_overlay | 1.549 | 0.275 (footR->head@2) | [90.8, 10.1] |
| motion_33902_110_237A86CA_EA5D3CD3 | 33902a110 237A86CA | 33902b110 EA5D3CD3 | 315/315 | exactvec_def_translation | 1.375 | 0.232 (footR->kneeL@102) | [1.2, 11.9] |
| motion_33965_010_B18F3489_1120DC81 | 33965a010 B18F3489 | 33965b010 1120DC81 | 331/331 | exactvec_atk_translation | 2.007 | 0.035 (footR->haL@264) | [74.9, 69.0] |
| motion_33965_080_B1A6BE89_1108F281 | 33965a080 B1A6BE89 | 33965b080 1108F281 | 96/96 | jopp_def_translation_only | 0.497 | 0.028 (hipL->elL@19) | [137.1, 56.8] |
| motion_56221_000_EECD8B36_A4CB4F4D | 56221a000 EECD8B36 | 56221b000 A4CB4F4D | 686/676 | raw_exact_overlay | 1.523 | 0.058 (elR->elL@435) | [5.0, 2.3] |
| motion_56520_000_37D4A8CC_82AABCC3 | 56520a000 37D4A8CC | 56520b000 82AABCC3 | 1281/1281 | jopp_def_translation_only | 1.394 | 0.044 (haL->haR@62) | [5.1, 31.9] |
| motion_56520_080_37B998CC_82C5ACC3 | 56520a080 37B998CC | 56520b080 82C5ACC3 | 350/350 | jopp_def_translation_only | 0.903 | 0.031 (footL->kneeL@14) | [152.0, 100.1] |

## Singles (attacker, no pair clip in queue)

- motion_33902_000_2C209BCA_single: 33902a000 2C209BCA5AB2A0B9 639f
- motion_33902_001_2C209ACA_single: 33902a001 2C209ACA5AB29F06 32f
- motion_33902_002_2C2099CA_single: 33902a002 2C2099CA5AB29D53 48f
- motion_33902_005_2C209ECA_single: 33902a005 2C209ECA5AB2A5D2 191f
- motion_33902_006_2C209DCA_single: 33902a006 2C209DCA5AB2A41F 231f
- motion_33965_000_B18BAE89_single: 33965a000 B18BAE89BDC4E596 237f
- motion_33965_001_B18BAF89_single: 33965a001 B18BAF89BDC4E749 279f
- motion_33965_002_B18BAC89_single: 33965a002 B18BAC89BDC4E230 127f
- motion_33965_005_B18BB389_single: 33965a005 B18BB389BDC4EE15 289f

## Files
- `guides/*.json` (24) + `guides_queue_dec21.js` (window.GUIDES_QUEUE_DEC21, same 24)
- `converted/*.json` (53, k26c/2 + `_queue` provenance/role evidence)
- `registry.json` (38 entries: 15 pairs, 9 singles, 14 non-body, with metrics/evidence)
- `clips.json` (53 per-clip records), `counts.json`, `fnv_clip_names.json`
- `build_queue_guides.py` + `build.log` (regenerable; FK validation line first)
- `MANIFEST.json` (sha256/bytes for deliverables above)
- `raw/` (78M K26Decode output + manifests) and `poses/` (5M exact-FK npz)
  are working caches for the coordinator; sweep after landing/wiring.

## Caveats / next
- Suffix-branch -> CAM name mapping for 22602 (7 names) and 33965
  (Spear vs Spear 17) needs a held record tying branch to name; do not
  label guides with a specific one of those names until then.
- Singles a000/a001/a002/a005/a006 (33902) and a000/a001/a002/a005 (33965)
  have no b counterpart in the bank entries pulled; if receiver clips
  exist they are under a different motion/suffix not in this queue.
- Pair frame-count mismatches kept source-exact, guide span = min(a,d):
  22602_040 1351/1345, 33902_090 116/98, 56221_000 686/676.

