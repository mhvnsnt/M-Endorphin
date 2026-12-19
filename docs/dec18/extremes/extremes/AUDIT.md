# Dec 18 21:47-21:49 wave — yaw direction, arena, body, tired-vs-pin, labels
Owner verdict good on yaw/surfaces/tired. Orders: general yaw direction (foot side,
midair, sliding, opponent coupling, directional throw), arena physics + climbing
inputs, procedural body muscles/bones/organs/extremes, tired only when DON'T pin,
Slapjack = standing front grapple, labels file-given only no guessing.

## Yaw general (10/10 gate PASS)
Rocket Kick foot right/left of COM: -65.3/+65.3 deg; centred -0.1 no-trigger.
Dropkick 11 both feet cancel, shoulder-catch slide -16.5; symmetric +0.3 no-trigger.
Opponent follows kappa=0.829 +27.9; no-yaw kappa=0.005 +0.2; Brainbuster partial +16.2.
Directional input L/R: opponent lands +/-1.85-2.01m, yaw +/-35.8. Source core byte-identical pre-physics.

## Arena
Held 2K: rope heights .4531/.9031/1.3531m, capsule r .099 restitution .3984, mat travel .08 friction 1.75, posts +/-2.118.
Not held: rope tension/stiffness, pad/apron stiffness, input map — [EST]/design labelled.
13/13 climb guides source-exact error 0. Middle deflection .188/.128m rebound 1.09;
top perch .123m pelvis 2.02; lean .272 rebound .67; springboard physics-only .447/1.39 (no guide);
mat depression German .091 bottomed vs held .08 flagged; pad .041/.12 no bottom-out.

## Tired vs pin correction
222 re-audited: TRUE-TIRED 51 (gate-pass 19), NORMAL-PIN 35, TIRED-PIN 0 proven, AMBIGUOUS 136.
Slapjack/Running Knee 6/Rolling Pin = normal pin-cover relabelled; Corkscrew Axe Kick only reel survivor.
Trigger: pin->pin; no pin+stamina<=.35->tired; tired-pin attached+pin+low->tired-pin. 9/9 tests.

## Labels
Category file-given 0/2480. Name FILE-CAM 2141, FILE-CLIP 61, corrected 12, UNKNOWN HUD 266.
Category INFERRED 2088, conflicting 104, UNKNOWN 285, owner-corrected 3 (Slapjack grapple_front).
Gate: HUD file-given only, INFERRED labelled or omitted, unknown UNKNOWN, struck labels never re-presented.

## Body upgrade
Muscle-belly/deltoid/lat/pec/abs/traps + bones/organs/damage overlays, same 15 joints/colours.
Joint error 0.0px, silhouette +7.8%. Damage regions, IK caps, joint machine, extremes off default.
GTA held: capacities/sliders/taxonomy only, 0 clips/solver. Defects: profile trunks slab, pecs ball, flat bruises.
Motion beats rendered with previous capsule renderer (new renderer too slow this pass); upgrade shown in cards/stills — named defect, wire draw_body2 optimised next.

## Video eye-check defects
Climb beats: generic ring drawing, body not visually seated on drawn ropes (source positions vs ring frame offset).
Directional-right defender partly out of frame at landing. Bodies smaller than ideal in yaw beats.
