# M-Endorphin setup / world-space audit — Dec 18 (audit only, NOT landed, NOT rendered)

Owner defect: Dropkick 11 positioning/world-space off from source, opponent/contact
wrong. Audit of ALL paired setup vs source. Fix ONLY source-proven broken, leave
correct untouched, no blanket change. Scripts: `setup_audit.py` (formulations +
metrics, exact-FK `audit843.exact_poses`, placement `triage.opp_of/place`),
`classify_setup.py`. Outputs: `setup_audit.json`, `setup_audit.csv`,
`setup_audit_raw.json`. Exact-pose cache regenerable, swept after audit.

## Headline counts (1,450 paired of 2,479 total; 1,029 singles have no opponent setup)
| verdict | count |
|---|---|
| CLEAN (recorded formulation source-true) | **1,386** |
| BROKEN_FIXABLE (source formulation materially fixes) | **36** |
| UNRESOLVED (broken metric, no held formulation fixes) | **28** |

Classes: clean_recorded_jopp 539 · clean_raw_shared_space_no_jopp 832 ·
clean_raw_despite_jopp_present_alt_not_better 15 ·
broken_jopp_yaw_double_applied_translation_only_fixes 26 ·
broken_wrong_jopp_direction_alt_direction_fixes 6 ·
broken_unused_jopp_placement 3 · broken_recorded_jopp_raw_shared_space_fixes 1 ·
unresolved_no_contact 24 · unresolved_pelvis_sustained 2 ·
unresolved_coincident_start 1 · unresolved_coincident+pelvis_sustained 1.

Recorded modes audited: def_at_atk J_Opponent 584 (574 + 8 rotated + 2 rootfix),
atk_at_def 7 (5 rotated + 2 rootfix), raw/as_is 859 (849 own-root + 10 shared).
J_Opponent track presence is both-clips 606, neither 841, attacker-only 1,
defender-only 2 — presence alone does not prove placement must be applied
(15 raw entries with J_Opponent present are clean raw; applying it double-offsets).

## Dropkick 11 `motion_50583_3EB55F8E_1FA3FB74` — verified
Mode `defender_at_attacker_j_opponent_frame0_yaw`, clips 3EB55F8EF1C64013 /
1FA3FB741881EF60, both carry J_Opponent (yaw -174.7deg / +174.7deg).
Old Dec17 part8 guide confirmed raw overlay: both pelvis0 = [0, 0.971, 0]
(placement dropped — that is what the yaw reel showed; owner defect correct
for that guide). Lane4 rebuilt recorded placement is the correct formulation:

| formulation | sep0 | pelvis_sep_min | contact_min | contact_median | face0 [a,d] | contact pelvis |
|---|---|---|---|---|---|---|
| raw_exact_overlay | 0.0 | 0.0 (f0, lt010=4f lt018=7f) | 0.0 pelvis->pelvis f0 | 0.287 | [None, None] | 0.0 rel_fwd_lat=[0.0, 0.0] |
| recorded_current | 1.373 | 0.099 (f129, lt010=2f lt018=12f) | 0.008 kneeR->chest f151 | 0.183 | [45.0, 129.4] | 0.666 rel_fwd_lat=[0.129, 0.426] |
| jopp_def_at_atk | 1.373 | 0.099 (f129, lt010=2f lt018=12f) | 0.008 kneeR->chest f151 | 0.183 | [45.0, 129.4] | 0.666 rel_fwd_lat=[0.129, 0.426] |
| jopp_def_translation_only | 1.373 | 0.925 (f23, lt010=0f lt018=0f) | 0.12 haL->haL f5 | 0.452 | [45.0, 45.3] | 1.238 rel_fwd_lat=[1.0, -0.729] |
| jopp_atk_at_def | 1.373 | 0.337 (f125, lt010=0f lt018=0f) | 0.054 hipR->shR f117 | 0.251 | [34.5, 139.9] | 0.432 rel_fwd_lat=[-0.426, -0.047] |
| anim_origin_translation | 0.0 | 0.0 (f0, lt010=4f lt018=7f) | 0.0 pelvis->pelvis f0 | 0.287 | [None, None] | 0.0 rel_fwd_lat=[0.0, 0.0] |
| rot180_def_own_on_recorded | 1.373 | 0.93 (f23, lt010=0f lt018=0f) | 0.124 haL->haL f10 | 0.478 | [45.0, 50.6] | 1.128 rel_fwd_lat=[0.992, -0.537] |

Recorded: sep0 1.373, contact 0.008 kneeR->chest, pelvis_min 0.099 at f129
with both pelvis_y ~0.14 (both down after the kick, lying close), lt010 only
2f. That is source-true close fall, NOT penetration: the Dec18 evidence gate
(sep_min<0.10 AND frames_lt018>=12; Dropkick lt018=12 exactly) misfires.
Verdict: CLEAN recorded J_Opponent, warn close_pelvis_brief. Do not change
Dropkick 11 placement; re-show from rebuilt guide, never old part8 raw.
Translation-only/rot180 look better on face0 alone ([45,45] vs [45,129]) but
destroy the interaction (pelvis_min 0.925, contact haL->haL at f5) — face0
alone must never flip a formulation (blanket-flip guard).

## Formulation comparison (all paired, exact-FK space)
| formulation | n | sep0<0.05 | contact>0.35 | pelvis sustained lt010>=12 | contact_min median | sep0 median | face0 both>65 |
|---|---|---|---|---|---|---|---|
| raw_exact_overlay | 1450 | 387 | 6 | 220 | 0.04 | 0.547 | 8 |
| recorded_current | 1450 | 3 | 58 | 4 | 0.061 | 1.058 | 24 |
| jopp_def_at_atk | 607 | 0 | 52 | 1 | 0.055 | 1.124 | 16 |
| jopp_atk_at_def | 608 | 0 | 58 | 2 | 0.057 | 1.125 | 17 |
| jopp_def_translation_only | 607 | 0 | 128 | 2 | 0.065 | 1.137 | 150 |
| anim_origin_translation | 1450 | 837 | 0 | 618 | 0.015 | 0.036 | 0 |
| rot180_def_own_on_recorded | 1450 | 3 | 252 | 16 | 0.063 | 1.058 | 234 |

Raw overlay: 387 coincident starts, 220 sustained pelvis — the Dec17 defect,
confirmed. Anim-origin translation is coincident by construction (837 sep0<0.05)
and is never source proof. Translation-only overall is worse than rigid
J_Opponent (128 vs 52 no-contact) — no blanket switch; it fixes only the
26 named entries below. Both-direction J_Opponent (606 entries): contact delta
median 0.0, p90 0.062 — directions usually agree; 6 entries where alt
direction materially fixes are named below.

## Broken, source-proven fixable (36) — fix these entries only
### J_Opponent yaw double-applied on exact FK; translation-only fixes (26)
Recorded rigid yaw: contact>0.35. Same J_Opponent pelvis0, no yaw rotation
(defender exact clip already carries its orientation): contact <=0.35,
sep0 unchanged. Proto-space placement contact corroborates (24/26 proto
contact <=0.35, most <0.16, triage exact_fk_vs_proto divergence set).
- Arm Wringer/Kick Combo `motion_50804_07F364A2_A85AB0AA` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.2 contact=0.443 (haL->hipR f22) pelvis_min=0.914 -> jopp_def_translation_only: sep0=1.2 contact=0.045 (chest->haR) pelvis_min=0.492 face0=[37.9, 23.2]
- Scoop Slam/Leg Drop `motion_50847_47AAC827_9219840F` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.334 contact=0.387 (footL->footR f486) pelvis_min=1.293 -> jopp_def_translation_only: sep0=1.334 contact=0.033 (elL->haR) pelvis_min=0.49 face0=[43.2, 35.5]
- Weight Detection Shove, roll to Prone `motion_224_08EC83F2_BE1691FB` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.071 contact=0.415 (head->elR f24) pelvis_min=0.646 -> jopp_def_translation_only: sep0=1.071 contact=0.02 (kneeL->hipL) pelvis_min=0.118 face0=[145.0, 145.0]
- Weight Detection Shove, roll to Prone `motion_224_08EC84F2_BE1690FB` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.189 contact=0.351 (head->haR f21) pelvis_min=0.696 -> jopp_def_translation_only: sep0=1.189 contact=0.016 (hipR->hipR) pelvis_min=0.143 face0=[140.8, 140.5]
- Running Knee Lift/Lariat Combo `motion_33021_E601746F_86018668` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.248 contact=0.664 (haL->chest f19) pelvis_min=1.248 -> jopp_def_translation_only: sep0=1.248 contact=0.04 (haL->haL) pelvis_min=0.986 face0=[45.5, 42.1]
- Finn Comeback 2 `motion_42562_02A63ED3_F86BFEB9` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=2.468 contact=0.635 (footR->haL f106) pelvis_min=1.635 -> jopp_def_translation_only: sep0=2.468 contact=0.077 (haR->elL) pelvis_min=1.453 face0=[69.8, 37.6]
- Finn Comeback 2 `motion_42562_02A9C7D3_F86C01B9` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=2.066 contact=0.896 (footL->footR f34) pelvis_min=1.601 -> jopp_def_translation_only: sep0=2.066 contact=0.242 (footL->footL) pelvis_min=0.69 face0=[67.1, 38.7]
- Pumphandle Powerslam 1 `motion_50428_666FD289_B2250E71` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.485 contact=0.462 (elR->chest f27) pelvis_min=0.972 -> jopp_def_translation_only: sep0=1.485 contact=0.025 (haR->chest) pelvis_min=0.414 face0=[6.8, 6.8]
- Cactus Driver `motion_50436_0D281B26_D77BFF3E` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=0.868 contact=0.401 (haR->chest f0) pelvis_min=0.868 -> jopp_def_translation_only: sep0=0.868 contact=0.024 (kneeR->head) pelvis_min=0.609 face0=[25.0, 0.9]
- Cemetery Drive  `motion_50472_99A01807_E40ED5EF` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=0.658 contact=0.377 (pelvis->elR f52) pelvis_min=0.651 -> jopp_def_translation_only: sep0=0.658 contact=0.145 (shL->footL) pelvis_min=0.651 face0=[159.9, 53.9]
- Back Stabber 3  `motion_50490_61CAB351_806F976C` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.411 contact=0.36 (footL->footR f16) pelvis_min=1.044 -> jopp_def_translation_only: sep0=1.411 contact=0.057 (haL->elL) pelvis_min=0.526 face0=[49.5, 49.5]
- Facelock Knee Smash `motion_50518_FCD2D155_F2170D3A` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.483 contact=0.476 (haR->chest f49) pelvis_min=1.025 -> jopp_def_translation_only: sep0=1.483 contact=0.06 (haR->shL) pelvis_min=0.693 face0=[4.4, 4.4]
- Elbow Breaker `motion_50537_090B183C_1359DC56` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.297 contact=0.351 (kneeL->footR f41) pelvis_min=0.919 -> jopp_def_translation_only: sep0=1.297 contact=0.04 (head->shL) pelvis_min=0.434 face0=[36.9, 36.5]
- Fallaway Slam 3 `motion_50550_88767B01_7E27B6E7` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.483 contact=0.529 (haR->chest f23) pelvis_min=1.032 -> jopp_def_translation_only: sep0=1.483 contact=0.069 (haL->haR) pelvis_min=0.406 face0=[4.4, 4.4]
- Wind-Up Punch `motion_50610_E0A70F22_2B7D0319` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.182 contact=0.535 (haL->shR f17) pelvis_min=1.032 -> jopp_def_translation_only: sep0=1.182 contact=0.063 (haL->haL) pelvis_min=1.077 face0=[44.1, 49.8]
- Spinning Powerbomb 1 `motion_50659_435CA4AC_E3C3F0B4` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.053 contact=0.407 (footL->head f371) pelvis_min=0.862 -> jopp_def_translation_only: sep0=1.053 contact=0.018 (elL->hipR) pelvis_min=0.406 face0=[26.4, 4.7]
- Sit-Out Piledriver 6 `motion_50666_A5D2284B_872D4431` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.288 contact=0.363 (haL->hipR f125) pelvis_min=0.98 -> jopp_def_translation_only: sep0=1.288 contact=0.067 (haL->haL) pelvis_min=0.604 face0=[42.8, 45.6]
- Tree Slam `motion_50702_8ACD29D2_EC18DDC9` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=0.948 contact=0.516 (hipR->haL f6) pelvis_min=0.948 -> jopp_def_translation_only: sep0=0.948 contact=0.076 (footL->shR) pelvis_min=0.948 face0=[137.9, 138.0]
- Riptide 2 `motion_50711_B7A510EE_580C5CF6` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.278 contact=0.39 (haR->haR f33) pelvis_min=1.126 -> jopp_def_translation_only: sep0=1.278 contact=0.032 (shR->haL) pelvis_min=0.372 face0=[38.0, 39.1]
- Short-Arm Lariat 2 `lariat_motion50577_8F69C829` mode=attacker_at_defender_j_opponent_frame0_yaw_rotated sep0=1.049 contact=0.52 (haR->elL f0) pelvis_min=1.025 -> jopp_def_translation_only: sep0=1.05 contact=0.277 (elR->elR) pelvis_min=1.05 face0=[45.7, 46.4]
- Low Blow 1 `motion_50523_2CD7B36C_CC9ABB66` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.32 contact=0.391 (hipL->haL f58) pelvis_min=0.976 -> jopp_def_translation_only: sep0=1.32 contact=0.028 (footR->kneeR) pelvis_min=0.385 face0=[170.7, 170.7]
- Shoot Kicks & Roundhouse 2 `motion_50617_AAE2B2EF_6073F707` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.286 contact=0.364 (kneeR->footR f31) pelvis_min=1.141 -> jopp_def_translation_only: sep0=1.286 contact=0.093 (chest->haR) pelvis_min=0.704 face0=[141.5, 125.0]
- Crowning Glory 1 `motion_50276_55C395B2_F556A9AC` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.153 contact=0.504 (haL->chest f15) pelvis_min=1.001 -> jopp_def_translation_only: sep0=1.153 contact=0.042 (haL->head) pelvis_min=0.974 face0=[44.8, 39.9]
- Crowning Glory 2 `motion_50281_54D156F8_20D83B10` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.268 contact=0.352 (elR->elR f28) pelvis_min=0.985 -> jopp_def_translation_only: sep0=1.268 contact=0.06 (haL->haL) pelvis_min=0.796 face0=[42.5, 42.0]
- Standing Shiranui 2 `motion_50504_6448EB45_AF1EDF3C` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.428 contact=0.64 (haL->shL f39) pelvis_min=1.195 -> jopp_def_translation_only: sep0=1.428 contact=0.034 (haL->head) pelvis_min=0.611 face0=[6.7, 6.7]
- Bankrupt `motion_50803_B98D6B7C_85944F94` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.173 contact=0.353 (haR->hipL f99) pelvis_min=1.026 -> jopp_def_translation_only: sep0=1.173 contact=0.031 (haL->haL) pelvis_min=0.597 face0=[11.9, 15.6]
### Wrong J_Opponent direction; alt direction fixes (6)
- Scoop Slam/Leg Drop `motion_50847_47AAC727_9219850F` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=0.933 contact=0.439 (elR->hipR f95) pelvis_min=0.922 -> jopp_atk_at_def: sep0=0.933 contact=0.14 (haL->kneeL) pelvis_min=0.932 face0=[158.8, 52.2]
- Scoop Slam/Leg Drop `motion_50847_47AAC927_9219870F` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=0.933 contact=0.468 (elR->hipR f23) pelvis_min=0.919 -> jopp_atk_at_def: sep0=0.933 contact=0.031 (footL->haR) pelvis_min=0.53 face0=[158.9, 52.2]
- Triple Hip Attack `motion_33004_FA62CD49_1907B164` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.414 contact=0.428 (footR->footR f52) pelvis_min=0.939 -> jopp_atk_at_def: sep0=1.414 contact=0.35 (haR->footR) pelvis_min=0.977 face0=[46.8, 153.2]
- Headbutt 15 `motion_50529_2166110D_6BD4CCF6` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.383 contact=0.38 (haR->head f95) pelvis_min=1.011 -> jopp_atk_at_def: sep0=1.383 contact=0.294 (haR->head) pelvis_min=1.009 face0=[24.0, 138.5]
- Snap Suplex 5  `motion_50562_7E77B102_1E0B24FB` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.149 contact=0.443 (haR->chest f20) pelvis_min=0.906 -> jopp_atk_at_def: sep0=1.149 contact=0.297 (footL->footR) pelvis_min=0.882 face0=[43.7, 138.4]
- Tombstone Piledriver 5 `motion_50791_516E73F0_9C4487E7` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.265 contact=0.395 (elL->footL f427) pelvis_min=1.253 -> jopp_atk_at_def: sep0=1.265 contact=0.201 (elL->footL) pelvis_min=1.25 face0=[163.0, 4.6]
### Unused J_Opponent placement, raw current broken (3)
- Reigns' Island Combo `motion_33060_E8FFDD03_89A4350B` mode=as_is_own_root sep0=0.341 contact=0.017 (kneeR->kneeR f308) pelvis_min=0.035 -> jopp_def_at_atk: sep0=1.412 contact=0.235 (shR->haR) pelvis_min=0.99 face0=[28.3, 60.9]
- Waist Lock Grab & Lockup (2k22) `motion_100_89E06D59_D8FFCD51` mode=as_is_own_root sep0=0.0 contact=0.0 (pelvis->pelvis f0) pelvis_min=0.0 -> jopp_def_at_atk: sep0=1.3 contact=0.154 (footL->footR) pelvis_min=0.502 face0=[28.7, 142.1]
- Reversal - punch - trent seven `motion_40_5D95DF46_5D994A46` mode=as_is_own_root sep0=0.845 contact=0.381 (haL->head f2) pelvis_min=0.799 -> jopp_atk_at_def: sep0=2.222 contact=0.084 (haR->haR) pelvis_min=1.369 face0=[5.4, 14.5]
### Recorded J_Opponent double-offsets shared-space pair; raw fixes (1)
- Punch reversal - Hogan / Reversal - Venom Strike Payback - Left / Reversal - Venom Strike Payback - Right / Reversal - gutkick - humberto carillo / Reversal - punch - keith lee / Reversal - punch - trent seven `reversal_motion40_5D8F5946` mode=attacker_at_defender_j_opponent_frame0_yaw_rotated sep0=2.428 contact=1.534 (haL->head f74) pelvis_min=2.428 -> raw_exact_overlay: sep0=1.051 contact=0.041 (elR->elL) pelvis_min=0.503 face0=[23.0, 20.2]

## Unresolved (28) — quarantine, never proof-show as pass, no guessed placement
No-contact 24: 14 proto-contact-good (exact-FK limb/orientation divergence,
placement right in proto space, formulation fix not held) + 10 proto also
no-contact (pairing/segment wrong). Waist Lock family dominates coincident/
sustained classes.
- Full Nelson Slam 2 `motion_50973_E83A8F70_DD7ECB56` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.695 contact=0.536 (footR->elR f135) pelvis_min=1.682
- Afterglow Combo `motion_50987_D31AF1FF_DD69B619` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.238 contact=0.359 (haL->footR f300) pelvis_min=1.113
- Marti-Knees `motion_33013_B92C38B4_834310CC` mode=as_is_own_root sep0=0.733 contact=0.367 (footR->hipR f0) pelvis_min=0.727
- Forearm/Basement Haymaker `motion_33042_167C92AA_167C91AA` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.501 contact=0.783 (footR->haL f39) pelvis_min=1.48
- Forearm/Basement Haymaker `motion_33042_CBAD89B3_CBAD88B3` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.496 contact=0.95 (haL->elL f0) pelvis_min=1.496
- Finn Comeback 2 `motion_42562_02A9C4D3_F86898B9` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=2.063 contact=1.053 (haL->elL f22) pelvis_min=1.918
- Finn Comeback 2 `motion_42562_F86895B9_02A643D3` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=2.068 contact=1.427 (elR->elR f10) pelvis_min=2.016
- Jumping Knee Strike 4 `motion_42584_83597C27_4EECD43F` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.104 contact=0.469 (haL->kneeR f36) pelvis_min=1.104
- Kitchen Sink 3 `motion_42608_BA5D2A87_6F8E2290` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=0.991 contact=0.64 (footR->kneeL f10) pelvis_min=0.991
- Chokeslam 2 `motion_50378_6C8115E8_227EDA00` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.1 contact=0.358 (elR->kneeL f243) pelvis_min=0.866
- Perfect Knee Lift `motion_50438_0EFBB7F3_C425A3FC` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.219 contact=0.476 (chest->elL f28) pelvis_min=1.062
- Roundhouse Kick 2 `motion_50512_BE966E45_096C623C` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.392 contact=0.412 (shR->footR f163) pelvis_min=0.928
- Snatch & Release Back Suplex `motion_50628_70FD593C_26276545` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=2.321 contact=0.55 (footL->footL f24) pelvis_min=0.977
- Fisherman Driver 2 `motion_50683_F5D03FCF_553273C7` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=0.996 contact=0.767 (hipL->haR f16) pelvis_min=0.977
- Waist Lock Grab & Lockup (2k22) `motion_100_80C04059_7050E359` mode=as_is_own_root sep0=1.451 contact=0.716 (footL->haR f32) pelvis_min=1.283
- Waist Lock Grab & Lockup (2k22) `motion_100_89E06E59_D8FFCC51` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.465 contact=0.636 (footR->footL f22) pelvis_min=1.461
- Waist Lock Grab & Lockup (2k22) `motion_100_E204E951_E215E351` mode=as_is_own_root sep0=1.392 contact=0.539 (footR->footL f9) pelvis_min=1.236
- Waist Lock Grab & Lockup (2k22) `motion_100_E204EA51_CFE98C51` mode=as_is_own_root sep0=1.066 contact=0.442 (footR->footL f0) pelvis_min=1.066
- Waist Lock Grab & Lockup (2k22) `motion_100_F2F31060_F2F30F60` mode=as_is_own_root sep0=0.986 contact=0.503 (haL->chest f34) pelvis_min=0.984
- Prone (Upper) Grab `motion_131_63015E5D_29EB2066` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=1.545 contact=0.556 (elR->footR f208) pelvis_min=1.35
- Drag to Table Lean `motion_843_4632C95D_91E80745` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=0.798 contact=0.549 (footL->footL f5) pelvis_min=0.798
- Drag Lean on Ropes `motion_842_21922DA2_2BE77DBC` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=0.798 contact=0.484 (footR->footR f2) pelvis_min=0.7
- Drag Lean on Ropes `motion_842_2195B4A2_2BE476BC` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=0.798 contact=0.404 (elL->chest f0) pelvis_min=0.798
- Drag Lean on Ropes `motion_842_2195B8A2_2BE479BC` mode=defender_at_attacker_j_opponent_frame0_yaw sep0=0.798 contact=0.403 (elL->chest f2) pelvis_min=0.798
- Generic Comeback 1 `motion_42595_C3002A9D_C3002B9D` mode=as_is_own_root sep0=0.958 contact=0.0 (pelvis->pelvis f178) pelvis_min=0.0
- Prone (Upper) Grab `motion_131_21418566_6C17995D` mode=as_is_own_root sep0=0.872 contact=0.027 (shR->kneeR f212) pelvis_min=0.064
- Waist Lock Grab & Lockup (2k22) `motion_100_80C04159_80CA3759` mode=as_is_own_root sep0=0.032 contact=0.027 (hipL->hipL f0) pelvis_min=0.032
- Waist Lock Grab & Lockup (2k22) `motion_100_E215E551_E215E751` mode=as_is_own_root sep0=0.0 contact=0.0 (pelvis->pelvis f0) pelvis_min=0.0

## Warns on clean entries (not broken, eye-check before show)
close_pelvis_brief_or_mild 41 · face0_both_gt65 24 (behind/side grapples legit;
face0 is warn-only, Dropkick proves it) · close_start_sep0 0.05-0.30: 3.
11 entries triage evidence-failed for pelvis are clean here under sustained=
lt010>=12 (incl. Dropkick 11): brief close pelvis at grapple/fall is source-true.

## Permanent setup gate (definition, source-distribution based)
Per paired entry, recorded formulation must pass ALL:
1. sep0 >= 0.05 (coincident start = placement dropped/wrong; warn <0.30).
2. contact_min <= 0.35 with a named striking pair (clean p50 0.059, p95 0.21,
   p99 0.284); contact frame + pair + relative pelvis recorded per entry.
3. Pelvis sustained: NOT (pelvis_sep_min < 0.10 AND frames_lt010 >= 12).
   Brief lt018 close (grapple/fall, both-down) is warn, not fail.
4. Contact-frame relative pelvis within clean envelope or eye-check:
   contact_pelvis_sep p5 0.356 / p50 0.78 / p95 1.279; rel fwd p5 -0.629 /
   p50 0.402 / p95 1.069; |lat| p95 0.909. Outside = warn + formulation
   comparison, never auto-flip.
5. Formulation change ONLY if: current fails 1-3 AND a file-given alternative
   (J_Opponent rigid either direction, J_Opponent translation-only, or raw
   shared-space with sep0_xz>=0.30) passes 1-3 with contact improvement
   >=0.05 and pelvis_sep_min>=0.08. Anim-origin/coincident overlays never count.
6. face0 both>65 (standing, sep0>=0.30) = warn only.
Fail with no fixing formulation = UNRESOLVED/quarantined, named, not shown.

## Next (ranked)
1. Apply the 36 named formulation fixes per-entry in guide rebuild (no blanket),
   re-gate with gate above; Dropkick 11 untouched, re-show from rebuilt guide.
2. 14 proto-good unresolved no-contact: audit exact-FK _root composition vs
   proto orientation (same root cause family as the 26).
3. 10 proto-bad no-contact + Waist Lock coincident/sustained: re-pair/reselect
   branch or quarantine permanently.
4. Replace evidence pelvis rule lt018>=12 with lt010>=12 in gate_all/classify.
