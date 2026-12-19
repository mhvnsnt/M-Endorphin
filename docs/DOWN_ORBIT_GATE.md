# DOWN-ORBIT GATE — permanent standard (Dec 18, 2026)

Owner defect: Sweet Chin Music stay-down pin — opponent fell, attacker was
supposed to fall onto him and pin, instead orbited/moved around him, not
clean from source. Fix on ALL animations of the class; nothing below this
gate is proof-shown.

## Root cause (SCM2 192f stay-down pin, motion 50051)
Attacker D6FDDA5C + defender 21369644 both authored at origin
(sep0 0.141m, bodies overlapping at frame 0). The placement translation
was dropped: attacker clip carries `J_anim_origin` frame0
t=[-1.54, 0, -163.0]cm (opponent 1.63m away) and root q=180°Y, defender
root identity at origin. `J_Opponent` in this branch is zeroed.
Applying J_Opponent yaw placement (rotate defender 180°) is wrong here:
defender clip already carries its facing in its root track; yaw placement
gives contact_min 0.139m, end sep 1.069m, down-contact med 0.807m (no pin).
Source-exact fix: translate defender only by attacker `J_anim_origin`
frame0 mapped to exact-FK space, C=(−z, x) metres, no extra yaw.
Same defect/fix on SCM2 182f fresh (anim_origin z=−166.5cm):
orbit_all 222°→40°, contact_min 0.052→0.126m (fresh branch is not a pin;
attacker ends up, end sep 2.35m is correct for fresh).

## SCM2 192f before → after (gate.py metrics)
| metric | raw overlap | anim_origin translate |
|---|---|---|
| sep0 | 0.141m | 1.636m |
| sep_end (pin) | 1.265m | 0.398m |
| orbit_all | 102.2° | 58.7° |
| orbit_down (final down stretch) | 40.9° | 36.6° |
| contact_min | 0.020m | 0.075m |
| contact_down_med | 0.207m | 0.224m |
| attacker pelvis path | 1.465m | 1.465m (unchanged, source) |
| end pelvis Y atk/def | 0.21/0.07 | 0.21/0.07 |
Pin end sep 0.398m matches the held 71f pin-cover segment sep 0.399m —
independent source confirmation. Attacker falls prone across defender.

## Class + gate (gate.py, gate_results.json)
Class: paired registry entries ending attacker-down + defender-down
(pelvis_y_end<0.45 both): 207 of 1,449 paired, plus SCM2 192f (not in
registry). Placement formulations are source-data only, chosen per move,
no blanket fix: raw as-is / recorded J_Opponent yaw placement (triage.py
transform) / J_Opponent translate-only / J_anim_origin translate-only
(only where placement is demonstrably dropped: overlap start both-up, or
recorded J_Opponent mode with raw sep0<0.35 — never on segments starting
down, where anim_origin is the attacker's own origin and translating the
defender by it makes bodies coincident and fakes contact). Recorded
formulation wins ties; an alternative must reduce FAIL count to replace it.

FAIL (not proof-shown) if any:
- overlap_start_sep0: both start up (pelvis_y0>0.6) and sep0<0.30m
  (dropped placement, bodies coincident).
- overlap_orbit: sep0<0.30, both start up, orbit_all>180°.
- down_apart_sep_end: sep_end>1.15m (down attacker not near defender;
  leg-drop beside ~0.93m passes, SCM raw apart 1.265m fails).
- no_contact: contact_min>0.35m.
- no_down_contact: contact_down_med>0.45m in final down stretch
  (after defender pelvis last rises >0.6m).
- down_orbit_no_arrival: orbit_down>90° in final down stretch AND
  (sep_end>0.85m OR contact_down_med>0.30m). Orbit ending in pin
  contact is a source roll/reposition: WARN, eye-check before show
  (49 class entries), not a fail — grapple rotation while the defender
  is lifted is source-legit and is excluded by the final-down window.

## Results Dec 18
Registry class 207: **192 PASS, 15 FAIL held not shown**
(down_apart 12, no_down_contact 8, down_orbit_no_arrival 4, overlaps).
Best formulation: raw 133, J_Opponent yaw 58+2, J_Opponent
translate-only 8, anim_origin translate-only 6 (+SCM2 192f/182f).
Raw-as-is would pass 182/209 incl. SCM; placement formulation choice
fixed 11 class entries + SCM pin. FAIL list with metrics in
gate_results.json — re-pair/reselect/quarantine, never proof-show.
Note: guides_source_all_part*.js still carry the ~590 defender-at-origin
placement defect (moreperfect lane); rebuild must apply per-move
formulation choice above, not yaw placement blanket.
