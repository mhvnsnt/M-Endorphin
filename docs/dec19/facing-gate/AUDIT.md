# Facing audit + correction — Dec 19, 2026 (owner Dec 18 23:58 CST)
Owner: opponent facing wrong direction from source in midair-yaw/Dropkick
reel; correct it and gate it so it stops repeating.

## Reel beats vs source (frame0)
| beat | recorded face0 [atk,def] | corrected | verdict |
|---|---|---|---|
| Dropkick 11 before/after | [45.0, 129.4] between 5.6 | [24.7, 25.0] between 179.7 | was FAIL, fixed |
| Dropkick midair x3 | [45.0, 129.4] | [24.7, 25.0] | fixed, defender rebuilt |
| Rocket Kick x2 | [20.0, 0.1] between 160.1 | unchanged | was correct, untouched |
Raw source clips Dropkick 11 face each other 179.7deg. Facing sign verified
anatomically (knee-bend forward along facing vector, both clips).
Cause: J_Opponent yaw double-applied on exact-FK defender (see FACING_GATE.md).
Not role swap, not marker sign: pose itself was rotated.

## Registry counts
All paired recorded (setup audit, 1,450; standing sep>=0.3 subset n=1,003):
attacker face0>90 210, defender >90 306. By mode defender>90:
J_Opponent yaw 249/422 standing, as_is_own_root 53/568.
J_Opponent entries re-audited (596, facing_audit.json):
recorded defender face0 median 129.8deg, >90 in 253/434 standing;
corrected translation-only median 40.0deg, >90 in 165/416.
Contact tradeoff honest: contact_min>0.35 recorded 52, corrected 125 —
per-entry formulation choice by facing+contact+trajectory is next rebuild;
gate quarantines facing-fail entries from proof until then. No blanket switch.

## Gate enforcement
facing_gate.py check_beat runs pre-render in render_corrected.py:
old Dropkick beat FAILS and blocks (demonstrated in render log);
all 6 corrected/unchanged beats PASS. Gate doc docs/FACING_GATE.md.

## Video
m-endorphin-facing-fixed.mp4 43.4s ffprobe-verified, contact sheet
eye-checked: before blue facing away same direction as orange; after blue
faces orange at start, falls away right after kick; Rocket unchanged.
Defects named: bodies small, defender contact gap larger in corrected
formulation (feet-chest 0.31m min), timeline text small.
