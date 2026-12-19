# M-Endorphin facing rebuild batch 1 — Dec 19, 2026

All 596 J_Opponent paired entries processed (same selection as facing-gate
audit: paired + `j_opponent` in mode; 574 defender_at_attacker, 7 rotated,
5 attacker_at_defender rotated, 10 as_is_shared_space). 0 errors.
Per-entry formulation choice, NO blanket switch. Script `rebuild_batch1.py`,
exact-FK poses (`audit843.exact_poses`, moreperfect cache), placement
`triage.opp_of/place`. Inputs: staged `m-endorphin-facing-gate-dec19`
(AUDIT/FACING_GATE/facing_audit.json), `m-endorphin-setup-audit-dec18`,
registry guides `m-endorphin-source-physics-dec17/gate_all_results.json`.

## Candidates scored per entry (file-given only)
`recorded_rigid` (recorded J_Opponent pos+yaw) · `translation_exactvec`
(moved body + [opp_z,0,-opp_x], facing-gate correction) ·
`translation_delta` (setup-audit translation-only, to recorded pelvis0) ·
`translation_place0` (place(opp, yaw=0)) · `alt_rigid` (other clip's
J_Opponent rigid) · `raw_overlay` (only counts at sep0>=0.30).
Dropped: `rot180_def_own` — invented rotation, not file-given (setup-audit
aggregate contact>0.35 252/1450).

Score = facing + contact + trajectory together: 100·facing_fail (standing
sep0>=0.3, either face0>90, source-behind exempt when raw pair itself faces
away) + 100·contact_fail (contact_min>0.35) + 50·pelvis_sustained +
50·sep0<0.05 + face excess over 65° + 2·contact_min + contact_median +
sell-trajectory penalty (defender pelvis travel >0.3m in 30f post-contact
directed toward attacker, proj<-0.5: +1.5) + between-collapse vs raw
(raw>120°, placed<60°: +2). Ties prefer recorded (no change without
evidence). Sep-collapse guard: a candidate collapsing sep0<0.30 while
recorded sep0>=0.30 is disqualified (+1000) — coincident raw overlay
(Dec 17 defect) must never dodge the facing check; first run without the
guard chose raw_overlay 161× with sep_fail 153, rejected and rerun.

## Counts before / after (all 596)
| | facing-fail | contact-fail | both-pass | either-fail | between-collapse |
|---|---|---|---|---|---|
| before (recorded) | 419 | 52 | 168 | 428 | 426 |
| blanket translation_exactvec (n=586) | 175 | 125 | 395 | 191 | 0 |
| blanket translation_delta (n=586) | 172 | 127 | 396 | 190 | 0 |
| **after per-entry choice** | **165** | **17** | **424** | **172** | 102 |

Standing subset: defender face0>90 253 → 69; attacker face0>90 172 → 154.
Before counts reproduce the facing-gate audit exactly (defender 253/434
standing, contact recorded 52 → blanket corrected 125).
Pelvis-sustained fail 0 → 0; sep0<0.05 fail 0 → 0.

Chosen: translation_delta 213 · translation_exactvec 184 · recorded_rigid
124 (kept untouched) · alt_rigid 61 · translation_place0 13 · raw_overlay 1.
Changed from recorded: 472, of which 378 now both-pass. Both-pass
168 → 424 (+256) with contact-fail also falling 52 → 17 — per-entry choice
beats either blanket (395/396 both-pass, contact-fail 125/127).

Dropkick 11 `motion_50583_3EB55F8E_1FA3FB74` verified: chosen
translation_exactvec, face0 [24.7, 25.0], contact_min 0.108 (recorded
[45.0, 129.4], contact 0.008, facing-fail) — matches facing-gate fix.

## Gate quarantine: 172 entries
Chosen formulation still fails: facing-only 155 · facing+contact 10 ·
contact-only 7. No undisqualified candidate both-passes for any of the 172
(checked). Quarantined from proof under FACING_GATE until a source-proven
formulation exists; named in `batch1_quarantine.csv`. Examples: Famouser 1,
Back Sledge, Fisherman Suplex 1, F-5 1, Razor's Edge 1, Ankle Pick/Knee
Crusher Combo, Prawn Hold, Phenomenal Blitz, Brainbuster 4 (+163 more in CSV).

Quarantine anatomy (honest): attacker face0>90 in 157/172, defender >90 in
71/172; raw clips face each other (raw between>120°) in 148/172, yet every
file-given placement leaves a body facing away — typical placed face0 pair
≈[135°,135°] (Famouser 1, Razor's Edge 1), i.e. placement direction sits
diagonal to the facing axis. Tested opp-vector frame variants
([±z,±x]/[±x,±z] permutations) on 60 quarantined: no single convention wins
(-z,x 32, -z,-x 18, x,z 5, rest scattered, all guideconv_cache) — picking a
rotation per entry by score would be overfitting, not source proof, so it
was NOT applied. Next lane: derive opp frame from file evidence per
clip family (frame0 root yaw / J_Opponent parent frame), then re-run batch
on the 172 only.

## Files
- `guides_corrected_batch1.json` — corrected guide spec for all 596: chosen
  formulation + params (side, opp vector, yaw / translation vec), source
  clips, frames, quarantine flag, chosen + recorded metrics. Rebuildable
  into full guides; quarantined entries flagged, never proof-shown as pass.
- `batch1_all.csv` (596 named rows) · `batch1_changed.csv` (472) ·
  `batch1_quarantine.csv` (172) — per-entry recorded vs chosen face0,
  contact, pair/frame, sell trajectory, score.
- `batch1_results.json` (all formulations' metrics per entry) ·
  `summary.json` · `rebuild_batch1.py`.

Not landed to repo, not rendered — batch output staged here for parent
landing + proof render of changed both-pass entries under facing gate.
