# M-Endorphin lane 3 Dec 18 — SCM stay-down pin orbit fix + down-orbit gate

Staged only, repo landing by coordinator. Procedural polygonal bodies,
source-exact FK (audit843.exact_poses), full branches.

## 1) Exact segment owner saw
SCM2 (motion 50051) 192f tired stay-down pin: atk D6FDDA5C, def 21369644.
Kick f13, defender down by ~f28, attacker collapses prone f90–120.
As shown raw, both pelvises start at origin (sep0 0.141m) so the attacker
fell beside/around the overlapping defender and ended 1.265m away — no pin.
Not the 315f both-down branch (sep0 1.375m, placement already in root,
owner-approved tired) and not the 71f pin-cover segment (sep 0.399m held).

Diagnosis: dropped placement translation, not segment pairing and not
root composition. Attacker `J_anim_origin` frame0 t=[-1.54,0,-163.0]cm,
root q 180°Y; defender root identity at origin; `J_Opponent` zeroed in
this branch. J_Opponent yaw placement (previous lane's test) rotates the
defender a second time: contact_min 0.139, end sep 1.069, down-contact
med 0.807 — still no pin, which is why it was left as-is.
Fix: translate defender only by anim_origin frame0, C=(−z,x)m, no yaw.
Before→after: sep0 0.141→1.636m, sep_end 1.265→0.398m (matches held
71f pin-cover sep 0.399m), orbit_all 102.2→58.7°, orbit_down
40.9→36.6°, contact_min 0.020→0.075m, contact_down_med 0.207→0.224m,
attacker path 1.465m unchanged (source), end Y 0.21/0.07.
Same fix SCM2 182f fresh: orbit_all 222.3→40.0°, contact_min
0.052→0.126m; end sep 2.35m correct (fresh attacker stays up).

## 2) Class audit (gate.py / gate_results.json)
207 registry paired both-down-end of 1,449 paired + SCM2 192f.
Per-move source formulation choice (raw / J_Opponent yaw / J_Opponent
translate-only / anim_origin translate-only where placement demonstrably
dropped), recorded formulation wins ties, no blanket fix.
**192/207 PASS, 15 FAIL held not shown** (down_apart 12,
no_down_contact 8, down_orbit_no_arrival 4). 49 PASS carry source-roll
orbit WARN (orbit_down>90° ending in pin contact; eye-check before show).
FAIL names/metrics in gate_results.json: TBD×4, Prawn Hold, GTS 4,
Kinshasa 1, Axe Kick 3, Forearm/Basement Haymaker, Generic Comeback 1,
Batista Bomb 1, Diamond Cutter 1, SVB, Front Slam 3, The Message.

## 3) Gate + standard
DOWN_ORBIT_GATE.md + gate.py in this dir. FAIL = not proof-shown.

## 4) Proof reel
m-endorphin-scm-pin-fixed.mp4 (also ~/workspace/your_files/),
contact-sheet.jpg eye-checked: SCM kick connects, defender falls,
attacker falls prone across defender into pin hold; Sit-Out Powerbomb 1
109f, Float-Over Neckbreaker 2 146f, F-5 1 185f (pin segment) all
gate PASS labelled with metrics. Full branch each, 60Hz source at 30fps.

## Next
1. Rebuild guides_source_all with per-move formulation choice (not yaw
   blanket) + this gate; ~590 placement-defect entries.
2. 15 FAIL: re-pair/reselect/quarantine per gate_results.json.
3. Anim_origin translate check on overlap-start entries outside the
   both-down class (SCM 182f fresh is the proven example).
