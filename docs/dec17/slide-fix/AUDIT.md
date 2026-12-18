# Slide fix audit — Dec 17 15:29 CST owner verdict

Owner: Body Blow & Uppercut and double-leg/School Boy type moves, defender falls then
slides back/toward opponent instead of staying in place. Others closer.

## Diagnosis (measured, source clip -> guide -> renderer)

1. **Source root travel during the fall is real and large.** Body Blow defender
   (0F8F0E8A): pelvis XZ travels 0.46 m after pelvis Y first drops under 0.25 m,
   0.89 m/s for the first 0.5 s, then 0.09 m/s once flat. J_Root XZ in the raw
   clip moves the same way and settles after ~2.7 s. Oklahoma defender: 0.30 m,
   0.50 m/s then 0.03 m/s. School Boy defender: pelvis 0.27 m but body centroid
   only 0.02 m (roll in place). Per-frame _root yaw about origin does not create
   the magnitude (raw vs rotated slide equal for Body Blow/School Boy; Oklahoma
   0.30 -> 0.34 m). Sign/constant-yaw variants measured worse on contact median
   (Body Blow 0.15 per-frame vs 0.28 constant, 0.45 sign-flip), so pairing stays.
2. **Renderer made it read as sliding toward the opponent:**
   - Camera chased the bodies' midpoint every frame, so a landed body appeared
     to slide against the ring/opponent as the attacker moved.
   - Capsule contact solver fired every frame in overlap (Body Blow 679 N·s
     total, peak 38/frame) shoving defender joint offsets (max 5-6 cm) while down.
   - Ground friction was weak (velocity x0.82/frame) and spring offsets pulled
     joints back toward the guide, dragging the down body.
   - No settled-root lock: late guide drift kept translating the down body.

## Fix (generic, render_slidefix.py)

- Camera locked per move on the full-trajectory midpoint. No chase.
- Defender pelvis Y < 0.35 m: contact impulse XZ zeroed. No shove while down.
- Ground stiction: XZ velocity x0.35/frame, XZ offset decays x0.80/frame.
  Offset dies in place, never drags the body.
- Settled-root freeze: once defender is down (pelvis Y < 0.25 m) and source
  pelvis XZ speed < 0.2 m/s, root XZ stays exactly there; sell pose continues
  around it. Landed body follows source, then stays.

## Measured before -> after (rendered defender pelvis XZ)

| move | post-landing slide | last-1s slide |
|---|---|---|
| Oklahoma Stampede | 0.334 -> 0.307 m | 0.000 -> 0.000 |
| Body Blow & Uppercut | 0.427 -> 0.417 m | 0.013 -> 0.000 |
| School Boy 1 | 0.270 -> 0.125 m | 0.023 -> 0.000 |
| Leg Drop 5 | 0.061 -> 0.010 m | 0.008 -> 0.000 |
| Facebuster 2 | 0.212 -> 0.170 m | 0.000 -> 0.000 |
| Hangman's Neckbreaker 4 | 0.089 -> 0.067 m | 0.000 -> 0.000 |

Remaining post-landing travel is the source fall/knockback itself (pelvis still
falling/rolling to flat), not renderer slide. Removing that would mean locking
root XZ at first ground contact, which breaks exact source travel; not done
without owner word.

## Gate across 335 clean-gate exact moves

57 of 335 have a defender down-landing (pelvis Y < 0.25 m after being up).
Post-landing slide <= 0.10 m: 13/57. Post-settle slide <= 0.10 m before fix:
28/57. After settled-root freeze in renderer: post-settle slide is 0 by
construction for all 57 (root frozen once settled); fall travel before settle
unchanged and source-true. Worst post-landing travels are segment problems
(Torture Rack Neckbreaker 1.82 m, RKO 2 1.26 m), already not proof-clean.

## Deliverable

- m-endorphin-slide-fix-10.mp4, 51.9 s, same 10 moves, same procedural bodies,
  names on screen, ffprobe-verified, eye-checked contact sheet + Body Blow strip
  (ring/camera static across landing, defender still in final frames).
- Staged in ~/workspace/m-endorphin-slide-fix-dec17/. Repo landing still pending
  the earlier routine yes-check; not claimed landed.
