# M-Endorphin Lane 4 — Dec 18 upgrade (placement fix, reselection, tired)

Procedural polygonal bodies only. No Bannon/Viper models in this repo.
Source is the gate: no pose edited, no blanket fix, regression vs source
fails/reverts.

## Gate counts before / after
| gate | pass | fail |
|---|---|---|
| Dec 17 gate_all (raw overlay, placement dropped) | 1,717 / 2,471 | 754 |
| Placement-corrected, SAME thresholds | 2,105 / 2,471 | 366 |
| Evidence gate (source-distribution rules, moreperfect AUDIT) | 2,328 / 2,471 | 143 |
| + 8 not-exact rebuilt (all pass), spear4 duplicate retired | **2,336 / 2,479 evidence; 2,113 / 2,479 same-threshold** | 143 quarantined |

Fail reasons after (same thresholds): below_floor 126, end_unsettled 104,
no_contact 58, joint_speed 56, pelvis_penetration 47.
Evidence-real fails: end_unsettled 104, pelvis_penetration 17,
no_contact 13, below_floor 9, joint_speed 2 (overlaps; 143 entries).

## Root cause + generic fix
Dec 17 `build_all_guides.py` overlaid attacker/defender exact-FK clips raw,
dropping recorded J_Opponent placement: defender misplaced at origin on
~590 paired entries (516/521 pelvis_penetration fails had sep0 = 0).
Fix (`rebuild_guides.py`): rebuild all guides with recorded placement
(def_at_atk_jopp 584, atk_at_def_jopp 7, raw 1,881, raw_single 7),
evidence/gate fields per entry, quarantined flag on 143 evidence fails.
Verified independently (REBUILD_VERIFICATION.json): 2,479 entries
(1,450 paired / 1,029 singles), frame-0 pelvis separation vs triage
metrics 0 mismatches, part hashes recorded. Guides replace
`docs/dec17/source-physics/guides_source_all_part1..12.js`.

## Reselection (full-animation branches)
End-unsettled 104 = incomplete segments ending mid-travel. Candidates
verified by motion identity: **89 same-motion, longer, gate-pass branches
verified as reselection targets** (recorded per-entry `reselect` in
guides); 3 cross-motion candidates REJECTED (do not swap); 12 with no
candidate stay quarantined. Quarantined entries are never proof-shown.

## Pedigree / Sweet Chin Music / tired (fresh branches)
All held variants paired/gated in docs/dec18/tired/AUDIT.md. Owner verdict
Dec 18: tired SCM placement correct, all Pedigree variations incl. tired
correct. Not held (extraction targets, no substitutes): SCM1 33902,
Pedigree5 22602, Avalanche Pedigree 56221/56520, Combo 34151.
Tired is a branch inside a motion, not a named family (named
tired/stamina/fatigue hits 0); census: A-up/D-down 495, A-down/D-down 222,
fresh-full vs tired-full groups 6 (gate-pass both 2), any fresh+tired 86.
Stamina physics variance: Dec 17 physics reel Tired Both (A35/D30) x3
moves + tired branches here (Corkscrew fresh vs tired in lane4 reel).

## SCM pin-orbit defect (owner, Dec 18) — measured
Orbit metric (attacker pelvis angle around defender pelvis, sep<1.2m):
SCM2 tired stay-down 192f total angular travel 97.6deg, last-half 2.3deg,
sep0 0.141, sep_min 0.141 (gate FAIL pelvis_penetration, quarantined
class); SCM2 tired both-down 315f 10.5deg total / 0.0 last-half, PASS;
SCM2 fresh 182f 222.3deg / 35.6 last-half, sep0 0.107 FAIL;
Pedigree3 61.3 / 11.9 PASS. The orbiting variants are exactly the
coincident-start (sep0~0.1, both clips carry J_Opponent) placement-unresolved
pair — already gate-fail/quarantined, never proof-shown as pass. Permanent
gate: sep0 < 0.05 or sustained sep_min < 0.10 = fail; orbit angular travel
recorded for pin/fall branches. No guessed placement applied.

## Proof reel
m-endorphin-lane4-placement-tired.mp4: Famouser 1, Razor's Edge 1, F-5 1,
Chop Combination (all old pelvis FAIL -> PASS with placement), Pedigree 3
fresh, SCM2 tired both-down, Corkscrew Axe Kick fresh vs tired. Full
branches, many families, no spear/clothesline. Metrics reel_metrics.json
(pelvis_sep_min / contact_min / min_y / end pelvis heights per beat).

## Defects named / next
143 quarantined (above); exact-FK vs proto contact divergence 45 warn;
Waist Lock family pairing defects; extraction 0/7,224 (Oracle offline);
registry a/d label audit (Pedigree 3 swap eye-verified); tired-variant
creation system from 2K file variant labels (owner order Dec 18) next.

## Eye-check (contact-sheet.jpg, 2026-12-18)
Placement beats: bodies separated at start, contact connected, no
defender-at-origin overlap, no pelvis clipping visible, downed body stays
down (no inward slide added). Defects named: Famouser 1 + Razor's Edge 1
registry a/d roles are swapped in the reel colours (blue delivers, orange
ends down, blue ends up) — same label-swap class as Pedigree 3, registry
a/d audit owed; placement/gate result unaffected. F-5 1 branch starts
mid-carry (sep0 0.395, both low at frame 0), not a standing setup — full
held branch shown as-is. Chop, Pedigree 3, SCM2 tired both-down,
Corkscrew fresh (attacker up) vs tired (attacker down) read clean.
Reel 69.9s, 1280x720, 30fps, ffprobe verified.
