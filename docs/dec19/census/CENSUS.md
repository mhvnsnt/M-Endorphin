# M-Endorphin census — Dec 19, 2026: broken / needs fixed / tired / dynamic reactions

Owner ask Dec 19. Built by joining the staged Dec 18/19 audits by registry key
(`build_census.py` in this dir; machine counts in `census.json`, key sets +
full overlap matrix in `census_sets.json`, named lists as CSVs below).
No new measurement, no invented counts. **Denominators differ per audit and
are stated on every line** — do not add across denominators.

## Denominators (read first)

| Universe | Count | Source |
|---|---:|---|
| Registry entries (label + gate_all audits) | 2,480 | labelaudit, source-physics |
| Unique registry (excl. `spear4` duplicate entry) | 2,479 | setup-audit, moreperfect |
| Source-exact guides (triage/evidence gate) | 2,471 | moreperfect |
| Paired, setup audit | 1,450 of 2,479 | setup-audit |
| Paired, tired/reversal/dynamic census | 1,449 of 2,480 | tired, reversals |
| Singles / no-source-clips (gate_all) | 1,022 / 9 | source-physics |

8 of the 9 no-source-clips entries were rebuilt source-exact and pass
(moreperfect); `spear4` is a duplicate to retire. Unique source-exact after
rebuild: 2,479/2,479. Old gate (Dec 17) vs evidence gate (Dec 18) are
different gates — every "gate-pass" below says which.

## 1) Broken / quarantined

### Facing — 306 defender / 210 attacker (proof-quarantine, not all proven broken)
Standing subset only: sep0 ≥ 0.3 m, both pelvis_y0 > 0.6 → **n = 1,003** of
1,450 paired. Defender face0 > 90°: **306** (J_Opponent-yaw modes 253,
as_is_own_root 53). Attacker > 90°: **210**. Either: **509**, both: 7.
J_Opponent re-audit (596 entries): recorded defender > 90° in 253/434
standing; corrected translation-only 165/416, but contact_min > 0.35 worsens
52 → 125. So: **no blanket switch**; per-entry formulation choice by
facing + contact + trajectory is owed, gate quarantines facing-fail entries
from proof until then (facing-gate Dec 19). Behind/side grapples legitimately
face away — 306 is the quarantine set, not a proven-broken count. Dropkick 11
is proven flipped and corrected in the reel; the setup audit's "Dropkick
clean" verdict is superseded.
Lists: `broken_facing_defender_gt90.csv` (306), `broken_facing_attacker_gt90.csv`
(210), `broken_facing_quarantine_either.csv` (509).

### Setup / placement — 36 fixable + 28 unresolved of 1,450 paired
Clean 1,386. **BROKEN_FIXABLE 36**: J_Opponent yaw double-applied,
translation-only fixes 26; wrong J_Opponent direction, alt fixes 6; unused
J_Opponent placement 3; recorded J_Opponent double-offsets shared space, raw
fixes 1. **UNRESOLVED 28** (quarantine, no guessed placement): no-contact 24
(14 proto-contact-good = exact-FK divergence, 10 proto also no-contact =
pairing/segment wrong), pelvis-sustained 2, coincident-start 1, both 1.
Waist Lock family dominates coincident/sustained.
Lists: `broken_setup_fixable36.csv`, `broken_setup_unresolved28.csv`.

### Evidence gate — 143 fail of 2,471 source-exact (2,328 pass)
Fail reasons (overlapping): end_unsettled 104, pelvis_penetration (real) 17,
no_contact (real) 13, below_floor (deep) 9, joint_speed teleport 2.
End-unsettled reselection: 92/104 have a longer same-name gate-pass candidate
held, 8 same-name pass not longer, 4 none — name-matched only, branch
identity must be verified before swapping. Warns (not proof-blocking, eye-check):
mild/mid limb dip 117, strike-snap speed 54, exact-FK contact divergence 45,
close-grapple pelvis 30. For scale: Dec 17 raw-overlay gate passed 1,717/2,471;
placement-corrected same thresholds 2,105/2,471.
List: `broken_evidence_gate_fail143.csv`.

### Down-orbit — 15 fail of 207 registry both-down-end (192 pass)
Fail reasons (overlapping): down_apart 12, no_down_contact 8,
down_orbit_no_arrival 4. 49 PASS carry source-roll orbit WARN (eye-check
before show). CSV has 16 rows: the 15 registry fails + `scm2_182_fresh`
(non-registry SCM extra, also FAIL). Named fails incl. TBD×4, Prawn Hold,
GTS 4, Kinshasa 1, Axe Kick 3, Batista Bomb 1, Front Slam 3.
List: `broken_down_orbit_fail.csv`.

### guides_source_all placement defect — ~590 entries
Dec 17 `guides_source_all_part1..12.js` (2,471 entries, source-physics staged
dir) drop J_Opponent placement: defender misplaced at origin on ~590 paired
entries. Do not proof-show or land those parts as-is; rebuild with per-move
formulation choice (moreperfect + pinorbit). The yaw audit notes a placement
rebuild landed in repo Dec 18; this census does not re-verify repo state.

### Labels — name UNKNOWN 266/2,480; category UNKNOWN 2,477/2,480
Name provenance: FILE-CAM 2,141, FILE-CLIP 61, MISMATCH 22 (12 corrected to
single CAM name, 10 multi-name → HUD UNKNOWN), UNKNOWN-no-file-name 256.
**266 = 256 + 10.** Category: file-given category **0** in held data;
OWNER-CORRECTED 3 (Slapjack), INFERRED bank cat 2,088, INFERRED-CONFLICTING
104, UNKNOWN-no-bank-cat 285. Open fetch: slot→situation map for the 358
CharMoveSet slots (`slot-map.json` not held) and/or library cat derivation.
Lists: `label_name_unknown266.csv`, `label_category_unknown2477.csv`.

### a/d role audit — owed, no count held
Denominator: 1,449 paired, registry a/d labels as recorded. Proven:
Pedigree 3 a/d SWAPPED (eye-verified); reversal a/d not consistently
reverser/victim (Bro-Ton role-swapped both ways). Registry-wide a/d audit
still owed (tired + yaw audits); **no swap count exists in held audits and
none is invented here.** Tired/dynamic end-state counts inherit any unproven
swaps. Reversal role labelling for the 29 paired old-gate-pass entries is
still outcome-derivation work.

### Extraction — 0 / 7,224 motions (11,727 records)
File-known unextracted: **7,224 motions / 11,727 records** of 14,999 bank
records / 8,168 index motions. Extracted: **0**. Top banks (1,854 motions)
Oracle-only; Oracle runners offline at Dec 18 check; fg-01 parts held 74/626.
Named targets include SCM 1 (33902), Pedigree 5 (22602), Avalanche Pedigree
1/2 (56221/56520), Superkick/Pedigree Combo (34151).

### Broken/quarantine union (registry keys, overlaps removed)
Facing-defender 306 ∪ setup 64 ∪ evidence-fail 143 ∪ down-orbit 15 =
**462 keys**. With either-facing 509 instead of defender-only: **636 keys**.
Facing is proof-quarantine pending per-entry choice, not all proven broken.

## 2) Tired needed

### Source both-down branches — 222, reclassified (tiredpin)
| Class | All 222 | Old-gate-pass | Full up/up-start (22) | Segments (200) |
|---|---:|---:|---:|---:|
| TRUE-TIRED lay-out | **51** | **19** | 8 | 43 |
| NORMAL-PIN-COVER | **35** | 31 | 4 | 31 |
| TIRED-PIN | **0 proven** | 0 | 0 | 0 |
| AMBIGUOUS | **136** | 82 | 10 | 126 |

Ambiguous breakdown: near-contact intertwined 86, chest cover without
collapse evidence 26, below-floor/label-swap geometry 12, seated upright 8,
separated attacker not flat 4. Only 22/222 start up/up (full move).
List: `tired_bothdown222_classified.csv`.

### Created-tired candidates — 227 by family (map-cat UNVERIFIED)
Definition: old-gate-pass fresh attacker-up/defender-down branches of the
1,449 paired census. Family = `cat` from animit-move-map, **INFERRED and
unverified** (Slapjack strike_stand proved wrong — label audit); counts
inherit that error class.
grapple_front 158 · unknown 22 · strike_stand 21 · corner 15 · ground 5 ·
carry 2 · taunt 2 · dive 1 · system 1 = **227**.
Wave 1 created: **212 PASS / 15 FAIL quarantined** (pelvis penetration in
aftermath 11, below floor 4, aftermath too short 1; overlapping), 36 velocity
variants made. Still needed: the 15 quarantined fixes; submission + dropkick
candidates from outside the 227 (none in the 227 by name; no count held);
diverse/looser variants for one-tired moves; velocity variants for remaining
PASS entries; tired-pin class authored/attached (0 proven in source).
Lists: `tired_candidates227.csv`, `tired_created_wave1_fail15.csv`.

### Source fresh-vs-tired groups
715 motion+name groups, 246 multi-branch; any fresh+tired 86 groups;
fresh-full + tired-full only **6** groups (2 old-gate-pass both sides:
Corkscrew Axe Kick 33033, Float-Over Neckbreaker 2 50715); fresh-full +
tired-segment-only 80. Tired is rare and authored per move, not generated
for every move (variant audit).

## 3) Dynamic reactions (sell / landing / ground-hit branches)

Method (this census, from `tired_census.csv` end states): paired branches
grouped by motion_id+name; down = pelvis_y_end < 0.45; ground-impact/sell
branch = defender ends down. Branch types are measured end states, not
file-given labels; a/d swaps can move branches between signatures.
1,449 paired branches; 1,427 grouped (22 rows have no motion_id, ungrouped);
**715 motion+name groups**.

- **Multi-branch groups: 246 / 715** (469 single-branch).
- **Groups with ≥2 defender-down (ground-impact/sell) branches held: 148 / 715**
  — of those, **146** still have ≥2 after removing evidence-gate fails.
  Defender-down branches per group: 0→230 groups, 1→337, 2→85, 3→35, 4→16, 5→11, 6→1.
- Groups with ≥2 distinct end signatures (different sell outcomes): **212**.
- Groups with ≥2 distinct signatures among defender-down branches
  (e.g. fresh up/down + both-down): **119**.
- Fresh up/down + both-down (any start): **103** groups.
- Up/down + down/up (reversal-type sell held): **44** groups.
- ≥2 full up/up-start branches: 77 groups; ≥2 full up/up-start with
  defender down: **16** groups (the true full-move alternate-landing set is small).
- End-signature census (1,449): up/down 495, up/up 376, down/up 267,
  down/down 222, low/down 38, up/low 25, down/low 12, low/up 11, low/low 3.
Lists: `dynamic_multi_branch_groups246.csv`,
`dynamic_multi_ground_impact_groups.csv` (148, with branch keys + signatures).

### Reversals — 90 entries / 75 old-gate-pass
Explicit "Reversal" in file-given name: **90** (paired 40, singles 50;
28 distinct names, 87 distinct source-clip pairs). Old-gate-pass **75**
(paired 29, singles 46); by key join, 7 of the 90 are evidence-gate fails.
No held Counter/Dodge/Evade/Duck/Catch/Escape/Denial/Whiff/Parry library
(0 each); 1 "miss - left jab" single. Per-guide window extraction +
state-class matrix across paired gate-pass guides not yet built (reversals audit).
List: `reversal90.csv`.

### Branch-selection trigger — not held
No stamina/damage/condition field in any held clip, map or code (variant
audit). The trigger is our system, labelled CREATED; retail values are not
held and are not guessed.

## 4) Overlaps (by registry key; full matrix in census_sets.json)

- Facing-defender 306 ∩ setup-fixable 36 = 23; ∩ setup-unresolved 28 = 7;
  ∩ evidence-fail 143 = 15; ∩ down-orbit 15 = 4; ∩ label-unknown 266 = 40;
  ∩ both-down 222 = 10; ∩ reversal 90 = 9; ∩ tired-candidates 227 = 2.
- Facing-attacker 210 ∩ setup-unresolved 28 = 15; ∩ both-down 222 = 23;
  ∩ evidence-fail 143 = 14. Facing atk ∩ def = 7.
- Setup broken+unresolved 64 ∩ evidence-fail 143 = 20 (fixable 7, unresolved 13).
- Evidence-fail 143 ∩ down-orbit 15 = 2; ∩ label-unknown 266 = 7;
  ∩ reversal 90 = 7; ∩ both-down 222 = 3.
- Down-orbit 15 ⊂ both-down 222 (15/15, by construction); ∩ label-unknown = 4.
- Label-unknown 266 ∩ both-down 222 = 16; ∩ tired-candidates 227 = 13;
  ∩ reversal 90 = 9.
- Tired-candidates 227 ∩ created-fail 15 = 15 (subset); ∩ reversal 90 = 4.
- Both-down 222 ∩ reversal 90 = 2. Setup-fixable ∩ down-orbit = 0;
  tired-candidates ∩ both-down = 0 (fresh vs both-down by construction).

## 5) Files in this dir

`CENSUS.md` · `census.json` · `census_sets.json` (key sets + overlap matrix) ·
`build_census.py` (regenerates CSVs + sets) · CSVs:
broken_facing_defender_gt90 (306), broken_facing_attacker_gt90 (210),
broken_facing_quarantine_either (509), broken_setup_fixable36,
broken_setup_unresolved28, broken_evidence_gate_fail143, broken_down_orbit_fail
(16 rows incl. SCM extra), label_name_unknown266, label_category_unknown2477,
tired_bothdown222_classified, tired_candidates227, tired_created_wave1_fail15,
dynamic_multi_branch_groups246, dynamic_multi_ground_impact_groups (148),
reversal90.

## Sources
facing-gate-dec19 · setup-audit-dec18 · moreperfect-dec18 · pinorbit-dec18 ·
labelaudit-dec18 · tiredpin-dec18 · tired-dec18 · yaw-surfaces-tired-dec18 ·
created-tired-wave1-dec18 · variant-dec18 · reversals-dec18 ·
source-physics-dec17 (gate_all_results + guides_source_all parts) ·
extraction-dec17. All under `~/workspace/m-endorphin-*/`.
