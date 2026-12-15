# Guide bulk catalogue (summary; full data catalogue.json)

Standing rule verbatim: PULL ANIMATIONS CORRECTLY (user, 2026-12-15): move animations pulled from WWE 2K and commercial games must come through correctly: right segment/branch (hit vs reversal vs miss), right pairing, right facing/orientation, right alignment, verified by eye side by side against source before presenting. A technically complete clip presented as the wrong move is a failure. Headline proof uses the plain named move first; variants labelled as variants.

Per-clip checklist: right segment/branch (hit/reversal/miss), pairing, facing/orientation, alignment, verified by eye side by side

## Pairs
| motion | file-given name | frames | attacker | defender | alignment mode | closest | contact frame | yaw applied | guide |
|---|---|---|---|---|---|---|---|---|---|
| 1284 | Spear vs Double Stacked Opp in Corner | 198 | A455A245A28E3B93 | BB329E55160F7681 | defender_at_attacker_j_opponent_frame0_yaw_rotated | 0.0349 m f25 haL->pelvis | 2 | -180.0 | guide_motion1284_spear-vs-double-stacked-opp-in-corner_198f_A455A245-BB329E55.json |
| 1284 | Spear vs Double Stacked Opp in Corner | 286 | A455A145A28E39E0 | BB329D55160F74CE | attacker_at_defender_j_opponent_frame0_yaw_rotated | 0.0389 m f108 kneeL->kneeR | 0 | 0.0 | guide_motion1284_spear-vs-double-stacked-opp-in-corner_286f_A455A145-BB329D55.json |
| 938 | Spear opp on Apron | 265 | 4F392BDEDBD4853C | AF7623E55AE2556F | as_is_shared_space_no_j_opponent | 0.0412 m f133 haL->chest | 122 | 0.0 | guide_motion938_spear-opp-on-apron_265f_4F392BDE-AF7623E5.json |
| 938 | Spear opp on Apron | 266 | AF8E2DE55AF6F84E | 4F2141DEDBC018BD | defender_at_attacker_j_opponent_frame0_yaw_rotated | 0.0556 m f25 chest->pelvis | 18 | -180.0 | guide_motion938_spear-opp-on-apron_266f_AF8E2DE5-4F2141DE.json |
| 50723 | Triple Clotheslines | 527 | 2F14D2D6B2C62A23 | 64C0EEBE4D812EF0 | as_is_shared_space_no_j_opponent | 0.0894 m f89 elL->chest | 24 | 0.0 | guide_motion50723_triple-clotheslines_527f_2F14D2D6-64C0EEBE.json |
| 1284 | Spear vs Double Stacked Opp in Corner | 103 | A455B045A28E535D | BB329855160F6C4F | as_is_shared_space_no_j_opponent | 0.119 m f19 haL->pelvis | 7 | 0.0 | guide_motion1284_spear-vs-double-stacked-opp-in-corner_103f_A455B045-BB329855.json |
| 938 | Spear opp on Apron | 259 | AF7622E55AE253BC | 4F392CDEDBD486EF | defender_at_attacker_j_opponent_frame0_yaw_rotated | 0.1443 m f43 haR->kneeR | 21 | 180.0 | guide_motion938_spear-opp-on-apron_259f_AF7622E5-4F392CDE.json |
| 938 | Spear opp on Apron | 116 | AF8E32E55AF700CD | 4F213CDEDBC0103E | as_is_shared_space_no_j_opponent | 0.2455 m f8 elL->pelvis | 0 | 0.0 | guide_motion938_spear-opp-on-apron_116f_AF8E32E5-4F213CDE.json |

## Singles (pairing failures, honest)
- motion 4759 'Reach - Left Arm Clothesline 2' 9DEF765962FFEF25 136f 70trk: no same-motion same-frame partner with measured alignment <=0.35 m held locally (partner segment not in local bundles, or multi-performer segment set incomplete) -> guide_motion4759_reach---left-arm-clothesline-2_136f_single_9DEF7659.json
- motion 938 'Spear opp on Apron' 4F2140DEDBC0170A 75f 24trk: no same-motion same-frame partner with measured alignment <=0.35 m held locally (partner segment not in local bundles, or multi-performer segment set incomplete) -> guide_motion938_spear-opp-on-apron_75f_single_4F2140DE.json
- motion 938 'Spear opp on Apron' AF8E2EE55AF6FA01 91f 24trk: no same-motion same-frame partner with measured alignment <=0.35 m held locally (partner segment not in local bundles, or multi-performer segment set incomplete) -> guide_motion938_spear-opp-on-apron_91f_single_AF8E2EE5.json
- motion 1284 'Spear vs Double Stacked Opp in Corner' A43A3845A276BFBD 64f 70trk: no same-motion same-frame partner with measured alignment <=0.35 m held locally (partner segment not in local bundles, or multi-performer segment set incomplete) -> guide_motion1284_spear-vs-double-stacked-opp-in-corner_64f_single_A43A3845.json
- motion 1284 'Spear vs Double Stacked Opp in Corner' A455AF45A28E51AA 206f 24trk: no same-motion same-frame partner with measured alignment <=0.35 m held locally (partner segment not in local bundles, or multi-performer segment set incomplete) -> guide_motion1284_spear-vs-double-stacked-opp-in-corner_206f_single_A455AF45.json
- motion 1284 'Spear vs Double Stacked Opp in Corner' BB329755160F6A9C 206f 24trk: no same-motion same-frame partner with measured alignment <=0.35 m held locally (partner segment not in local bundles, or multi-performer segment set incomplete) -> guide_motion1284_spear-vs-double-stacked-opp-in-corner_206f_single_BB329755.json

## Plain Spear search
{
 "plain_named_spear_motion_id": 33965,
 "file_given_names": [
  "Spear",
  "Spear 17"
 ],
 "held_converted_locally": false,
 "evidence": "move-clip-linkage.json: status file-known, clip_records 0, records [7634, 13885], source Animation/Acts/Basic/MotionArea_33901_34000.clips (bakedfile01/bakedfile03); no clip with source_motion_id 33965 in any local anim26 zip (bundles 20/22/23/24/25 scanned). Numbered Spear 2-18 motions likewise file-known only. Verified spear motions in linkage: 54 'Spear vs Apron' (clips listed, not in local zips), 938, 1284.",
 "next_action": "extract MotionArea_33901_34000.clips from bakedfile01/03 on Oracle (Lane E REAL_SPEAR_REPORT s6); until then headline plain named spear is Spear 4 motion 42596 (Lane E guide_spear-4_motion42596.json, verified held bank clips 9136324C8228224D + 457A6A6449AEB78E, facing corrected)"
}
