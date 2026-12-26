# Facing rebuild, all paired entries — Dec 19, 2026 (owner Dec 18 23:58 CST)

Owner: opponent facing wrong direction from source; correct it and gate it
so he stops having to correct agents. Facing-gate wave (177790c) fixed
Dropkick 11 and quarantined the registry defect: 306/1,003 standing paired
entries with defender face0>90. This wave is the owed per-entry rebuild.
No blanket switch. Poses never edited; rigid placement formulation only,
chosen per entry from file-given candidates.

## Method
All 1,450 paired entries (setup-audit denominator) scored under every
file-given formulation: raw_exact_overlay, jopp_def_at_atk,
jopp_def_translation_only, exactvec_def_translation (facing-gate
correction), jopp_atk_at_def, jopp_atk_translation_only,
exactvec_atk_translation. Exact-FK poses, placement triage.opp_of/place.
Script rebuild.py, full per-entry/per-formulation metrics
rebuild_results.json.

Pass requires ALL THREE together:
1. Facing vs raw source: between-facings deviation from raw source clips
   <=45deg; when raw clips face each other (>120deg) and both standing
   sep0>=0.3m, both face0<=90deg (landed FACING_GATE). Raw between<=120
   is file evidence of a source side/behind setup (source_behind label),
   never a guessed label.
2. Contact/setup: contact_min<=0.35m with named pair, sep0>=0.05m, no
   sustained pelvis penetration (setup gate).
3. Sell trajectory: defender pelvis displacement contact->+90f direction
   within 60deg of source sell re-anchored to attacker facing + signed
   raw between-facings (a flipped defender sells opposite and fails).
Recorded formulation kept untouched if it passes all three; else best
passing formulation by contact+facing+trajectory score; else quarantined
with exact failing criteria, never shown as pass.

## Counts before / after (denominator 1,450 paired)
| | pass | fail/quarantined |
|---|---|---|
| recorded before | 906 | 544 |
| after per-entry choice | 1,426 (906 recorded untouched + 520 rebuilt) | 24 quarantined |

Recorded fail reasons (entries can carry several): facing_between_dev 497,
trajectory_reversed 337, facing_def_away 237, facing_atk_away 159,
no_contact 58, coincident_start 16, pelvis_sustained 4.
Standing subset face0>90: defender 306/1,003 -> 65/983 after (63 of 65
raw_between<=120 source side/behind evidence; remaining 2 quarantined);
attacker 210/1,003 -> 47/983 (45 source-evidence, 2 quarantined).
Contact_min>0.35: 58 -> 9 (all 9 quarantined, named below).
Contact tradeoff resolved per entry, not blanket: rebuilt entries contact
median 0.054 recorded -> 0.036 chosen; only 13/520 contact worsened by
>0.10m (max +0.218, still <=0.35), 115 improved by >0.10m. Blanket
translation-only worsened contact (52->125 on J_Opponent subset, facing
audit); per-entry choice does not.
Chosen formulations: raw_exact_overlay 853, jopp_def_translation_only 192,
jopp_atk_translation_only 144, exactvec_def_translation 119,
jopp_def_at_atk 74, exactvec_atk_translation 68. (Recorded-correct
entries keep their recorded formulation inside these totals.)

## The 306
Defender face0>90 standing set: 240 rebuilt to pass all three, 56 recorded
pass with raw_between<=120 source side/behind evidence (69/306 of the set
carry that evidence), 10 quarantined. Dropkick 11 verified rebuilt
exactvec_def_translation face0 [24.7,25.0], between 179.7 = raw source,
contact 0.108 footR->haR, trajectory 0.0deg — matches facing-gate fix.

## Quarantined 24 (never proof-shown as pass)
Best formulation still fails: no_contact 9, coincident_start 8,
pelvis_sustained 2, coincident+pelvis 2, facing_def_away 1,
facing_atk_away 1, facing both away 1. Named with keys/reasons in
rebuild_results.json (verdict QUARANTINED). Waist Lock Grab & Lockup
family 5, Drag Lean on Ropes 2, Prone (Upper) Grab 2, plus Marti-Knees,
Leaping Headbutt, Kinshasa 1, Forearm/Basement Haymaker, Finn Comeback 2,
Apollo Comeback, Generic Comeback 1, Front Facelock X-Factor,
Shining Wizard 4, Scoop Slam 9, Fisherman Driver 2, Float-Over
Neckbreaker 2, Fireman's Carry Leg Drop, Reversal - punch - trent seven.
No file-given formulation passes all three for these; next route is
re-pair/reselect branch or exact-FK root-composition audit, not a guessed
placement.

## Guides
guides_facing_rebuilt_part1..8.js overlay (520 rebuilt entries, corrected36
precedent): alignment_mode exact_source_fk_root_hierarchy+facing_rebuild:
<formulation>, facing_fix block with before/after face0, between, contact
pair, trajectory. Recorded-untouched and quarantined entries are not in
the overlay. Merge over guide parts by move_id.

## Gates re-run
Facing gate (pre-render, both bodies) + setup gate + trajectory criterion
above on all 1,450: 1,426 pass / 24 quarantined. Proof reel beats each
gate-checked before render; BEFORE beats FAIL and block as pass, shown
labelled BEFORE only; AFTER beats PASS. gate_results.json.
