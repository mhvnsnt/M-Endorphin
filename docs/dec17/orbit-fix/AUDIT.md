# Orbit fix — owner Dec 17 18:49 CST
Verbatim: "you're doing the neck breaker one completely wrong from the source. You're making him orbit around the opponent when he's supposed to rotate on his own axis. You need to fix that bro you keep making them orbit and flip and spin around in ways where they're not supposed to be orbiting around the opponent. They're supposed to be turning on the axis... Make a gate on that shit... You got so many thousands of animations bro I can't keep correcting every single animation bro."

## Root cause (verified from data)
Per-frame `_root` yaw was applied about world origin (0,0): `rot_yaw_frames` in exact-rebuild, same in fullanim build_guides. Attacker pelvis sits ~1.1m from origin on Neckbreaker; yaw swings 180->0->-180, so pelvis orbits opponent: orbit 385deg, pelvis path 7.34m vs source pelvis path 2.23m / orbit 98deg.
Fix: rotate about body's OWN pelvis axis by relative root yaw, pelvis path = source hips translation untouched:
`joint' = pelvis(t) + R(-(yaw-yaw0)) * (joint - pelvis(t))` (XZ). Neckbreaker orbit 385->98deg (=source), path 7.34->2.23m.
Scoop Slam 7: orbit 293->191deg, contact median 0.229->0.225m. Spear 4 is J_Opponent mode, unaffected.

## ORBIT GATE (permanent, orbit_gate.py)
FAIL if orbit angle around opponent exceeds source pelvis-path orbit by >60deg, or attacker pelvis path >1.5x source +0.5m. Fail = not shown.
- 843 root-yaw guides: origin formulation FAIL 530/843; own-axis FAIL 0/843.
- Clean-335 subset present in root-yaw set: 326, FAIL origin 145 -> axis 0.
- Quality-gate-279 subset: 272, FAIL origin 102 -> axis 0.
Honest trade: median contact 0.306m (origin) -> 0.403m (axis) across 843; some moves (Body Blow) separate more under axis formulation — contact gate still applies, those must not be shown until pairing/placement resolved. Orbit fixed does not claim contact fixed.

## Reel
Same 9 gate moves, full animations, procedural bodies, 57.8s ffprobe-verified. Neckbreaker eye-checked: attacker rotates in place behind defender, both down together, no orbit. Side-by-side stills: neckbreaker-origin-vs-axis-stills.jpg (ORIGIN / AXIS_REL / INTEG rows).
Staged only; repo landing pending routine yes-check, not claimed landed.
