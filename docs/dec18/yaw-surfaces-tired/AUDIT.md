# Yaw-from-impulse + surfaces + tired/velocity wave (Dec 18, 2026)

Owner orders: 21:10 Rocket Kick spin yawed wrong direction, real physics
reasons, 360 needs extreme torque, no random trigger; 21:12 all surfaces/
friction/sound/zoning; 21:15 tired+velocity variants all families;
21:18 Rocket Kick tired really cool, pull more source tired lay-outs.

## Gate results (gate_results.json) — all 12 beats PASS
Sign gate: sign(delta_phi) = -sign((r x J)_y). Magnitude: measured
physics-added yaw vs predicted (deviation vs orientation-locked baseline).
Below threshold (|omega|<0.35 rad/s or |theta|<15 deg) = no spin event.

| Beat | Predicted | Measured | Trigger |
|---|---|---|---|
| German default symmetric | +0.2 deg | +0.2 | NO — stays perpendicular |
| German hard late right-arm | +59.6 | +59.6 | yes |
| German extreme (140kg,7.8m/s) | +355.1 | +355.1 | yes, extreme only |
| Rocket centred through COM | -0.1 | -0.1 | NO |
| Rocket measured geometry | -6.1 | -6.1 | NO — correct direction, small settle |
| Rocket fast+glancing | -69.9 | -69.9 | yes, correct (negative) direction |
| German hard apron mu_k.48 | +63.3 slide .51m | +63.3 | yes |
| German hard concrete mu_k.65 | +55.7 slide .38m | +55.7 | yes |
| German into post | +55.2 arrested | +55.2 | clang + rebound |
| Brainbuster fresh/tired | ~0 | ~0 | source rise vs created stay-down |
| German fast delivery 1.3x | +77.1 | +77.1 | J scales with velocity |

Rocket Kick root cause: previous reel chose +phi spin by label. Measured
contact geometry gives L_y>0 => delta_phi negative. Direction now always
computed from r x J; vectors r/J drawn on screen at contact.

## Surfaces wired (yaw_physics.py)
mat/apron/floor/concrete/post/ropes/table/steps: mu_s/mu_k/restitution
(labelled literature estimates — no 2K values held, see inventory), zone,
impact sound, footstep sound. Spin/slide friction by landing surface.
Impact trigger contact impulse j_n>=120 Ns + surface switch + RTPC
intensity (Wwise/FMOD pattern); footstep trigger foot plant. Reel audio
is labelled synthesis at contact timing: canvas thump vs apron hollow
thud vs concrete slap vs post clang differ audibly.

## Tired census by family (1,449 paired)
both-down source lay-outs 222 (grapple 154, corner 18, ground 10,
strike_stand 9, dive 3, unknown 21, strike_run 4, rope 1, taunt 2);
gate-pass both-down 132; full lay-out gate-pass (atk up->down, def down)
14. Created-tired candidates gate-pass fresh up/down 227 (grapple 158,
strike_stand 21, corner 15, ground 5, dive 1, carry 2, taunt 2...).
2K does tired several ways: both-down finish, collapse stay-down (SCM2),
pin-cover stay-down, delayed get-up — branch segments inside motions,
no stamina trigger values held. Source-tired reel: Slapjack, Corkscrew
Axe Kick, Running Knee Strike 6, Cave-In, Rolling Pin — all SOURCE.
Created labelled CREATED-VARIANT (Brainbuster/German/Rocket tired).

## Velocity system
Delivery time-warp (faster character/running entry) + J proportional to
entry velocity; impact impulse, yaw, slide recomputed from same source
core. German 5.7->7.4 m/s: yaw 60->77 deg, harder impact voice.

## Honest limits
Friction/restitution/thresholds labelled estimates/design, not 2K file
values (none held). Audio synthesized, not held 2K assets. Source-tired
guides from Dec17 local parts (placement rebuild landed in repo Dec18;
these 5 pelvis separations 0.46-1.03 m, no origin overlap). a/d label
audit still owed registry-wide. Next: created-tired batch from 227
candidates in family waves, arena material table fetch, bank sync.
