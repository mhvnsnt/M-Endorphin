# M-Endorphin lane C more-perfect wave — Dec 18, 2026

Staged only, repo NOT landed (mhvnsnt/M-Endorphin main verified
77a565c08a7882f3be26dd0a55ada88403fb072f this session). No video:
no new batch converted beyond the 8 rebuilt not-exact guides below,
which are singles/one pair already proof-shaped in registry.

## Headline numbers

| gate | pass | fail |
|---|---|---|
| Dec 17 gate_all (raw clip overlay) | 1,717 / 2,471 | 754 |
| Placement-corrected, SAME thresholds | **2,105 / 2,471** | 366 |
| Evidence gate (below) | **2,328 / 2,471** | 143 |
| + 8 not-exact rebuilt (all pass) | 2,336 / 2,479 unique | 143 |

spear4 is a duplicate entry, not a 2,480th unique move (see §2).

## 1) Gate-fail 754 triage — root cause was construction, not thresholds

`gate_all.py`/`build_all_guides.py` (Dec 17) overlaid attacker and
defender exact-FK clips raw, dropping the recorded alignment
placement. 590 paired entries carry J_Opponent placement modes
(defender_at_attacker 574 + rotated 8, attacker_at_defender rotated 5,
rootfix 4 −1 not-exact). Proof: 516/521 pelvis_penetration fails had
sep0 = 0.0 (both pelvises at origin); registry guides for the same
entries have sep0 1.06–1.37 (Famouser 1, Razor's Edge 1, Chop
Combination, F-5 1). The Dec 17 audit line "source grapple-hold pelvis
separation <0.18m — strict gate, source-true holds" is wrong for
496/521: it was missing placement, not grapple holds and not a
too-strict threshold. **guides_source_all_part1..12.js inherit this:
defender misplaced at origin on ~590 entries. Do not proof-show or
land them as-is; rebuild with placement (triage.py does the transform:
mirror-Z to proto, place_defender_jopp frame-0 pos+yaw, mirror back;
sep_min then matches registry guides, e.g. Famouser 0.944, Chop 0.368,
F-5 0.615).**

Re-gate all 2,471, placement applied (opp from guideconv cache 459,
zip J_Opponent track 119, fetch bone 12; 0 missing), same thresholds:
pass 1,717 → 2,105; old-fail→pass 391; old-pass→fail 3 (Faithbreaker 1
pelvis, Cemetery Drive + Punch-reversal-rotated no_contact — placement
is correct per registry mode, raw overlay had hidden them).
Fail reasons now: below_floor 126, end_unsettled 104, no_contact 58,
joint_speed 56, pelvis_penetration 47.

### Per-type verdict (source decides)

- **pelvis_penetration 521 → 47.** Remaining: proto sep_min also <0.18
  on 36/36 cached — source-true close pelvis, not construction.
  Evidence split: 30 brief/mild (sep_min ≥0.10 or <12 frames under
  0.18: knee-strike/grapple-close, warn), 14 sustained sep_min <0.10
  ≥12f (Generic Comeback 1 sep 0.0/98f, Reigns' Island Combo,
  School Boy Powerbomb 2, Riptide 2, Waist Lock ×3… = penetration or
  mispair, real fail), 3 Waist Lock sep0 <0.05 coincident start =
  placement defect (mode as_is_own_root chosen wrong; needs J_Opponent
  placement or re-pair). Revised fail rule: sep_min <0.10 sustained
  ≥12f, or sep0 <0.05. **17 real.**
- **no_contact 6 → 58.** Placement exposed exact-FK vs proto limb
  divergence: pelvis sep identical proto/exact, but hand err median
  0.55–0.67m (Arm Wringer/Kick Combo), contact_min exact 0.44 vs
  proto 0.083. 45/58 proto contact ≤0.35 (construction divergence,
  warn — fix route: audit _root quat composition in exact FK vs
  source; do NOT loosen 0.35). **13 real** (proto also >0.35:
  Finn Comeback 2 ×4 sep0 1.6–2.1, Forearm/Basement Haymaker ×2,
  Waist Lock ×4, Full Nelson Slam 2, Punch reversal rotated,
  Reversal-punch-trent) = pairing/segment wrong.
- **below_floor 145 → 126.** Pelvis_y_min never <−0.15 in any of 126;
  worst joint is hand (89) or foot (18). 100/126 min_y ≥−0.15,
  87 mild (≥−0.15, ≤10f) = source limb dip through mat plane, warn.
  30 mid (−0.30..−0.15 or sustained) warn + eye-check. **9 real deep**
  (<−0.30: TBD ×4 foot −0.99..−1.05, Running Ring Out-Slide ×2 −1.01,
  Fall-Airborne Prone −0.70, Dragon Screw −0.61, Devil Inside −0.34)
  = wrong-height segment (ring-out/apron authored below mat).
  Revised fail: pelvis_y_min <−0.15 or min_y <−0.30.
- **end_unsettled 104 → 104, all real.** End pelvis speed 3.0–5.2 m/s
  (one 32.8 teleport, also joint_speed), 76 singles, 51 clips ≤60f:
  incomplete segments ending mid-travel, not settled branches.
  Threshold stays >3. **Reselection batch prepared:** 92/104 have a
  longer same-name gate-pass entry already held (candidate key+frames
  in triage.json `reselect_candidate`); 8 more have same-name pass not
  longer; 4 none. Candidates are name-matched only — branch identity
  (hit/reversal/miss) must be verified per entry before swapping;
  not claimed swapped. Remaining route: quarantine short segment,
  promote complete branch.
- **joint_speed 56 → 56.** 52/56 are 20.0–28.1 m/s hand/foot strike
  snap, 42 single-spike (second spike <16 m/s): source-true strike
  speed at 60 Hz, warn. **2 real teleports:** TBD head 195 m/s f200
  (end_speed 32.8 same entry), Forearm/Basement Haymaker footL
  166 m/s f165. Revised fail >32 m/s (31.4 Scoop Slam 9 knee stays
  warn/eye-check).

Evidence gate recount: **pass 2,328, fail 143** = end_unsettled 104
(103 sole +1 with joint), pelvis 17, no_contact 13 (12 sole +1 joint),
below_floor 9, joint_speed 2. Warn classes (not proof-blocking, eye
check before show): mild/mid limb dip 117, strike snap 54, exact-FK
contact divergence 45, close grapple 30.

## 2) 9 not-exact — 8 rebuilt, 1 duplicate

gate_all only read `source_clips`; 8 entries carry
`source_clip_attacker` (+defender) instead. All 9 clips held locally
(anim26_22 zip ×3, fetch dirs ×6). Rebuilt source-exact, all 8 pass
same thresholds (`guides_notexact9_rebuilt.js`, `notexact9.json`):
3 rope-reach singles, IYO SKY Rope Climb 2, Five Star Rope Climb,
Slingshot Single Leg Dropkick, Middle Rope Draped Recovery, and
Slingshot Backbreaker 3 pair (J_Opponent placement: sep0 1.168 =
registry exact, sep_min 0.743 vs registry 0.747, contact_min 0.097).
spear4: no source fields at all; duplicate of held pair
motion_42596_9136324C_457A6A64 (9136324C8228224D/457A6A6449AEB78E,
itself pelvis-fail raw / placement-corrected in §1 set). Action:
retire spear4 entry, map to held pair. Unique registry = 2,479,
source-exact 2,479/2,479.

## 3) Extraction route — still 0/7,224, verified live Dec 18

- Oracle runners: `oracle-ppp` (physics-playground-pwa) **offline**,
  `oracle-bannon` (Bannon) **offline** (gh API this session);
  Bannon-game/M-Endorphin/WWE-2k-repo no runners. Workflow "Oracle
  staged clips pull (read-only tar)" still active, cannot run.
  Not dispatched (would queue to expiry).
- fg-01 parts in WWE-2k-repo `muse/2k26-raw`: **74 parts** (000–073 of
  626, tree count this session) — unchanged; parts 074–625 absent.
- Local disk sweep (maxdepth 4): 0 `.clips`, 0 `.cak`, 0 `fg-*.bin`,
  0 bakedfile. No MotionArea bank material reachable; **extracted
  this session: 0 motions. 0/7,224 motions / 11,727 records stands.**
  Top banks (1,854 motions) remain Oracle-only
  `/data/2k/extracted/2k26-subsets/bakedfile03/Animation/Acts/Basic/`.
- Next action (job, not verdict): runner/SSH return → dispatch staged
  pull → K26Decode top-5 banks (~118 MB) → pair-gate → source-exact
  convert with placement. Alternate: land fg-01 074–625 (~55 GB),
  reassemble sha256 0ef75a13…, unarc bakedfile03.cak, CakeView pull.

## Files (~/workspace/m-endorphin-moreperfect-dec18/)
AUDIT.md · triage.json (per-entry old/regate/evidence fails,
classification, metrics, reselect candidates) · regate_results.json ·
notexact9.json · guides_notexact9_rebuilt.js (8 guides) ·
triage.py · classify.py · rebuild9.py. Exact-pose cache (194 MB
regenerable) swept.

## Ranked next
1. Rebuild guides_source_all with placement (triage.py transform) —
   current 12 parts misplace defender on ~590 entries; re-gate, then land.
2. Audit exact-FK _root composition vs proto (hand err 0.55–0.67m
   median on divergence set) — decides contact truth for 45 warns.
3. End-unsettled reselection: verify branch identity for 92 candidates,
   promote complete branches, quarantine short segments.
4. Real-defect 39 non-end entries (pelvis 17/no_contact 13/below 9/
   joint 2, overlaps) re-pair or quarantine; Waist Lock family first
   (appears in all three pairing classes).
5. Extraction on Oracle return per §3 route 1.
