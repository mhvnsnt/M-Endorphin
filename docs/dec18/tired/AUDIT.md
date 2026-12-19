# M-Endorphin lane A Dec 18 — Pedigree / Sweet Chin Music / tired branches

Source-exact standard: FK file hierarchy (root+hipsLocal+tracks, audit843.exact_poses),
joint error 0 by construction. Procedural polygonal bodies only (orange attacker,
blue defender). Full branches, moveset-preview length. No blanket fixes; source decides.
Gate = gate_all thresholds (contact_min<=0.35, joint_speed<=20, min_y>=-0.10,
end_speed<=3, pelvis_sep_min>=0.18).

## 1) Pedigree + Sweet Chin Music — all variants in bank maps
Searched: registry 2,480 (gate_all_results.json), Bannon-game bank maps
(animit-move-map 8,321 rows / animit-motion-map 8,459 / animit-clip-map 11,372,
local clone ~/workspace/bannon/work/Bannon-game), owner repos via gh/raw.
Registry held only Pedigree 3/4 (3 entries); SCM and Pedigree 2 were NOT in the
2,480 registry but their decoded clips ARE in mhvnsnt/Bannon
assets/moves/2k26/clips-animit/<HASH>.json (fetched + clip_hash verified this lane,
fetch/; Bannon-game clips-animit 404 for these). F7491961 fetch SSL-failed, held
local copy used.

| Move | Motion | Clips | Branches (paired by frames, eye-checked pair-strips.jpg) | Gate |
|---|---|---|---|---|
| Pedigree 2 (corner) | 50334 | 6 | 444f fresh atk 63FADB2D/def 98607715; 418f TIRED both-down atk 5AE7C62D/def A1732C15; 144f pin segment 6415EB2D/98458715 | fresh FAIL below_floor (def min_y -0.108); tired PASS; pin FAIL below_floor (-0.126) |
| Pedigree 3 | 50734 | 2 | 516f fresh atk F84AF2D4/def D9398EB9 — registry a/d labels SWAPPED (recorded a=D939 is the defender, eye-verified) | PASS |
| Pedigree 4 | 50416 | 4 | 554f fresh atk F7491961/def 428BAD58; 193f pin segment F7642961/42709D58 | fresh FAIL below_floor (def min_y -0.179); pin PASS |
| Sweet Chin Music 2 (strike_stand) | 50051 | 14 | 182f fresh atk D6E2EA5C/def 2151A644; 192f TIRED atk collapses prone D6FDDA5C/def 21369644; 315f TIRED both-down atk CF83355C/def 2A645B44; 145f reversal D6FA745C/21399C44 (also in reversals.clips); 71f pin-cover segment; 330f+418f down/get-up segments | 315 PASS, 145 PASS, 71/330/418 PASS; 182+192 FAIL pelvis_penetration (pelvis sep min 0.107/0.141m, sep0=0, both clips carry J_Opponent; J_Opponent frame0 placement tested: sep0 1.666 but contact_min worsens 0.052->0.411, so as-is C kept, defect named, not fixed by guess) |

Not held / exact fetch-extraction targets (file-known only, 0 clip records/hashes
in bank maps — extraction from MotionArea .clips in bakedfile01/bakedfile03):
- Sweet Chin Music 1, motion 33902, Animation/Acts/Basic/MotionArea_33901_34000.clips
- Pedigree 5, motion 22602, MotionArea_22602_22603.clips (shared motion, 7 names)
- Avalanche Pedigree 1, motion 56221, MotionArea_56200_56250.clips
- Avalanche Pedigree 2, motion 56520, MotionArea_56500_56900.clips
- Superkick/Pedigree Combo, motion 34151, MotionArea_34100_34400.clips
No substitutes/hand-tooling used for these.

## 2) Tired-variant census
Named search (tired/exhaust/stamina/fatigue/hurt/winded/gassed/dazed/groggy/
collapse/stay down/crawl) across bank move-map 8,321 + registry 2,480:
- Bank named hits: 5 only — Move Start - Cradle Lift - Exhausted (motion 65535
  sentinel, unlinked, 0 clips: the ONLY exhausted-named entry, no motion/clips held),
  Stay Down (62008, taunt, file-known, 0 clips), The Hurt Lock (58050, ground,
  file-known, 0 clips; a submission name, not a tired variant),
  Crawling Headbutts (50624, verified 2 clips), Scoop Slam & Crawling Headbutt
  (50684, verified, in registry). Tired/stamina/fatigue/winded/gassed/dazed: 0.
- Conclusion: tired is NOT a named move family in held data; it is a BRANCH
  inside a motion (attacker stays down with opponent vs fresh attacker up).
Branch census (registry paired 1,449; end pelvis height down<0.45/low<0.75/up;
full branch = both start up). Files: tired_census.json/.csv, fresh_vs_tired.csv.
- End-state census: A-up/D-down 495, A-down/D-down 222, A-down/D-up 267
  (reversal/pin-type), A-up/D-up 376, low variants 89.
- By cat (A-down/D-down): grapple_front 154, unknown 21, corner 18, ground 10,
  strike_stand 9, strike_run 4, dive 3, taunt 2, rope 1.
- 715 motion+name groups, 246 multi-branch. Fresh-full vs tired-full
  (both branches full-length): 6 groups (grapple_front 5, dive 1), gate-pass
  both sides: 2 (Corkscrew Axe Kick 33033, Float-Over Neckbreaker 2 50715).
  Fresh-full + tired segment-branch only: 80 more groups. Any fresh+tired: 86.
- Caveat: registry a/d labels as recorded; Pedigree 3 label swap eye-verified,
  so tier counts inherit any other swaps. A-down/D-down also includes inherent
  sit-out/pin moves — branch classification is end-state evidence, not a
  source-given "tired" label. Defender-tired vs both-tired cannot be separated
  from held data (no branch labels in clip metadata: checked all fetched clips).

## 3) Proof reel
m-endorphin-pedigree-scm-tired.mp4 (also ~/workspace/your_files/), contact-sheet.jpg,
pair-strips.jpg (all 13 Pedigree/SCM pairs eye-checked).
Beats, full branch each, gate status labelled on screen:
Pedigree 3 fresh PASS; Pedigree 2 fresh FAIL below_floor; Pedigree 2 tired
stay-down PASS; SCM2 fresh FAIL pelvis_penetration; SCM2 tired stay-down FAIL
pelvis_penetration; SCM2 tired both-down PASS; Corkscrew Axe Kick fresh PASS;
Corkscrew Axe Kick tired PASS (strike-family gate-pass fresh-vs-tired pair,
clips fetched from mhvnsnt/Bannon, motion 33033).
Eye-check: contact connected on kick/pedigree entry, defender down stays down
(no inward slide added — poses are source FK only, no physics offsets),
fresh attacker up vs tired attacker down readable at end holds.
Known defects named: SCM 182/192 frame0 bodies overlap (sep0=0 source placement),
gate fails above shown labelled for verdict, not claimed pass.

## Gaps / next
- Extract SCM1 33902, Pedigree5 22602, Avalanche 56221/56520, Combo 34151 from
  MotionArea banks (targets above); no clip hashes held yet.
- Registry a/d label audit (Pedigree 3 swap) before trusting tier counts exactly.
- J_Opponent placement for SCM 182/192 unresolved by source data held; do not guess.
- Repo landing: coordinator lands; nothing pushed from stale ~/workspace/m-endorphin.
