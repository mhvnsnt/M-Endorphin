# M-Endorphin lane B fix-broken-from-source — Dec 19, 2026

Staged only, NOT pushed (coordinator lands). Repo mhvnsnt/M-Endorphin main
e2d532c as given. Source decides per entry, no blanket, no guessed fix.
Scripts: `fixlib.py` (formulations+metrics), `aligned.py`, `run_paired_classes.py`,
`reselect143.py`, `subseq143.py`, `down_reselect.py`, `assemble.py`, `fill_params.py`.
Named lists: `facing172.csv`, `setup28.csv`, `down15.csv`, `gate143.csv`.
Corrected guide spec: `guides_corrected_fixbroken.json` (195 entries, formulation
+ params + metrics, rebuildable; quarantined entries excluded).
Counts machine-readable: `summary.json`.

## Root cause found: opp frame is proto/2K space, exact FK is per-clip rotated

Batch1 candidates applied J_Opponent placement directly in exact-FK space.
Exact poses bake each clip's root yaw; proto poses (guideconv/batch_pipeline
`clip_poses`, the space `place_defender_jopp` + opp_place/opp_yaw were authored
in) do not. Per-clip frame0 yaw alignment proto->exact (Kabsch yaw+translation,
pelvis-anchored, residual median 0.0 m) shows the family split plainly:
quarantine attacker theta ~180deg in 151/172, batch-pass theta ~0 in 260/424.
That is why placed face0 pairs sat ~[135,135] with good contact: placement
direction diagonal to facing, interaction itself source-true.

Derived formulation `proto_aligned_def_at_atk` (file data only):
exact defender -> proto frame (inverse per-clip alignment) -> J_Opponent
frame0 pos+yaw placement in proto space (`place_defender_jopp`) -> exact
space via attacker alignment. Attacker exact untouched. Symmetric
`proto_aligned_atk_at_def` also scored. Validated facing+contact+trajectory
(batch1 metrics: standing face0, contact_min/pair/frame, sell projection).
No rotation picked by score: theta is measured from the same source clip's
two conversions, opp/yaw are file tracks.

Anim-origin translate-other (SCM-proven mechanism, both directions) accepted
only where recorded fails the relevant gate, sep0 >= 0.25 and neither collapsed
nor inflated >1.5x recorded (coincident start: anim sep <= 1.0), facing valid
(face-to-face or behind same-direction). Rejected examples kept quarantined:
Marti-Knees anim sep collapse 0.30->0.156; Prone Grab anim sep 2.27 vs recorded
contact already 0.027; Generic Comeback down anim sep 4.40 vs recorded 2.26.

## 1) Facing quarantine 172 -> 2

Before: batch1 chosen either-fail 172 (facing 155, facing+contact 10, contact 7).
After per-entry choice (batch-pass 424 untouched, no blanket — aligned alone
would pass only 408/424 of those, so it is NOT applied there):
- **162 FIXED proto_aligned_def_at_atk both-pass** facing+contact.
- **1 FIXED anim_origin_d_translate_other** (Finn Comeback 2
  `motion_42562_F86895B9_02A643D3`, face [38.0,69.8], contact 0.047).
- **7 SOURCE-TRUE behind/same-direction** (between <=45deg, contact <=0.35,
  behind actor facing the other): TBD 1283/1285, TBD 226, Reigns' Island Combo
  89A4330B, Paul-Verizer, Whip to Corner-From Waistlock 800, Spear vs Double
  Stacked Opp 1284. Facing gate must exempt authored behind grapples proven
  this way, not by name.
- **2 QUARANTINE**: Finn Comeback 2 `motion_42562_02A9C4D3_F86898B9`
  (aligned contact 0.274 pass, defender face0 134, between 84 — no file
  formulation passes facing+contact) and Forearm/Basement Haymaker
  `motion_33042_CBAD89B3_CBAD88B3` (best aligned contact 0.547, proto contact
  0.728, joint_speed teleport — pairing/segment wrong).
Gate rerun over 596: 424 batch-pass kept + 163 fixed + 7 behind-exempt = 594,
2 quarantined. Facing-fail 165 -> 2 (both named above).

## 2) Setup unresolved 28 -> 6

Setup gate: sep0>=0.05, contact_min<=0.35, no sustained pelvis
(sep_min<0.10 for >=12f).
- **22 FIXED**: proto_aligned 17 (Full Nelson Slam 2, Afterglow, Haymaker
  167C, Finn 02A9 contact, Jumping Knee 4, Kitchen Sink 3, Chokeslam 2,
  Perfect Knee Lift, Roundhouse 2, Snatch & Release, Fisherman Driver 2,
  Waist Lock 89E06E59, Prone Grab 63015E5D, Drag Table/Ropes x4),
  anim_origin_a 3 + anim_origin_d 2 (Waist Lock E215E551/E204E951/E204EA51/
  F2F31060, Finn F86895B9).
- **6 QUARANTINE** with exact reason in CSV: Marti-Knees (raw behind contact
  0.367, only anim candidate collapses sep), Haymaker CBAD89B3 (no-contact
  proto+exact, teleport), Generic Comeback 1 C3002A9D (pelvis coincident
  sustained 90f, no opp track), Waist Lock 80C04059 (no-contact 0.716, anim
  coincident), Waist Lock 80C04159 (coincident start, no opp/anim candidate),
  Prone Grab 21418566 (pelvis sustained lt010 37f at end, anim candidate
  destroys authored prone start).

## 3) Evidence gate 143 -> 5 quarantine, 113 promoted, 25 fixed in place

Evidence rules as classify.py (end>3, pelvis sustained/coincident, proto-real
no-contact, deep below-floor, teleport >32).
- **25 FIXED in place** by corrected placement (proto_aligned/anim, evidence
  fails empty + setup pass): pelvis/no-contact classes mostly; named in CSV.
- **113 PROMOTE complete branch**: candidate evidence-pass, tier0 same
  motion+name longer 95, tier1 same motion+name settled 15, tier2 same-name
  longer 3. Branch identity checked by subsequence pose matching (pelvis-
  relative joint err at best offset): **62 segment-of-candidate verified**
  (err<0.25), 51 same-move complete branch with segment quarantined as
  incomplete/different branch — never claimed same branch. Candidate key,
  frames, tier, pose err, offset per row in `gate143.csv`.
- **5 QUARANTINE, no pass candidate held**: Running Ring Out-Slide x2
  (below_floor, wrong-height segment), Snapmare & Penalty Kick 3 x2
  (end_unsettled, only branches held are the two failing), Dragon Screw
  (below_floor). Extraction/reselection from unheld bank is the route, not
  a guessed swap.

## 4) Down-orbit 15 -> 7 fixed, 1 reselect, 7 quarantine

Down gate as pinorbit DOWN_ORBIT_GATE (sep_end<=1.15, contact<=0.35,
contact_down_med<=0.45, orbit-no-arrival).
- **7 FIXED**: proto_aligned 4 (Prawn Hold, Diamond Cutter 1, SVB, The
  Message), anim_origin_d 2 (GTS 4 sep_end 1.338->0.681, Kinshasa 1 orbit
  arrival), translation_exactvec 1 (Haymaker 167C).
- **1 RESELECT**: Front Slam 3 original down-apart quarantined; complete
  down branch `motion_50679_7E1E3ECE_B2175CB6` (141f, down gate pass,
  sep_end 0.491) promoted.
- **7 QUARANTINE, no same-motion+name both-down pass candidate held**:
  TBD x4 (1283/1285/1287/1289, down-apart sep_end 1.41-2.58), Axe Kick 3
  (orbit-no-arrival, sep_end 1.12), Generic Comeback 1 C30A209D (down-apart;
  anim candidate rejected sep inflation), Batista Bomb 1 (down-apart
  sep_end 1.60, contact/facing source-good = down sell apart, not a pin
  branch — quarantine from pin proof, placement not proven broken).

## Union after

21 keys quarantined in at least one class (overlaps removed; Finn 02A9
setup-fixed/facing-quarantined and TBD 1283/1285 behind-exempt/down-
quarantined counted once). Census union was 462 keys; this lane's classes
now leave 21 named keys, each with exact reason in its CSV. Labels,
extraction 0/7,224, a/d audit unchanged by this lane.

## Coordinator landing notes

- Apply `guides_corrected_fixbroken.json` formulations per entry only;
  batch-pass 424 keep batch1 chosen. Behind-exempt 7 need facing-gate
  exemption rule (between<=45 + contact<=0.35 + one face<=90), not a
  placement change beyond proto_aligned.
- Promoted gate branches: promote candidate key as complete branch,
  quarantine segment key; 51 are same-move/different-branch, do not merge
  as one branch.
- Proof render still owed by coordinator (not rendered here): fixed
  facing/setup/down entries under facing+down gates, eye-check behind 7.
