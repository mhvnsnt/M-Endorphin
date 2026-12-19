# Facing gate — permanent (owner Dec 18, 2026 23:58 CST)
Owner: "You have the opponent facing in the wrong direction from the source
why do you keep bringing stuff in from the source wrong you need to correct
that and make a gate so you stop doing the things wrong so I stop having
to correct you."

## Rule
Every proof beat is checked BEFORE render, both bodies, against source:
- face0 angle to opponent <= 90deg each when sep0>=0.3m and both standing
  (pelvis_y>0.6), unless beat labelled source-behind with file evidence.
- between-facings must not collapse to same-direction (<60deg) when raw
  source clips face each other (>120deg).
- FAIL blocks proof render (facing_gate.py check_beat raises SystemExit).
  Failing entries are quarantined from proof, never shown as pass.
- Facing is never warn-only again. Setup audit Dec 18 made face0 warn-only;
  that is how Dropkick 11 shipped facing away. Superseded by this gate.
- No blanket formulation switch: formulation chosen per entry by source
  evidence (facing + contact + trajectory together).

## Root cause found Dec 19
J_Opponent yaw double-applied on exact-FK defender. Defender exact clip
already carries its orientation (raw pair faces each other, Dropkick 11
between-facings 179.7deg); applying attacker J_Opponent yaw (~180deg)
flipped defender facing (face0 129.4deg, between 5.6deg same-direction)
and reversed sell trajectory (defender fell toward attacker).
Corrected formulation for Dropkick 11: translation only, exact-frame
opponent vector [opp_z, 0, -opp_x]: face0 [24.7, 25.0], between 179.7,
defender falls away. Contact tradeoff named: feet-chest min 0.31m vs
0.07m recorded — recorded contact was bought by flipping the body.
