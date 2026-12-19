# Ground-impact variants — Dec 19, 2026

Owner: after knockdown many ways hit ground, some freer almost ragdoll dynamic
impact. Same slam, 4 ground impacts, physics decides by velocity/angle/stamina.

## Setup
- Slam: Front Slam 3 (file-given name), source-exact paired guide from
  m-endorphin-tiredpin-dec18/beats.npz. Procedural bodies (render_lib), same
  orange/blue identity, fixed camera all 4 beats.
- Ground contact frame 203/382 (defender pelvis y min 0.085 m, descent
  4.8 m/s measured, body near-flat, axis elevation ~11deg).
- Source core frames 0-203 byte-identical in all 4 (max diff 0.0). Attacker
  source throughout (max diff 0.0). Defender diverges ONLY post-contact
  (170 frames, 2.83 s). Phase label on screen switches at contact.
- Facing gate (facing_gate.py check_beat, blocks render on FAIL): PASS all 4,
  face0 [9.7, 14.3] deg, between-facings 175.4 deg, sep0 1.262 m.

## Selector (physics decides, labelled on screen per beat)
- stamina <0.12 + asym >0.5 -> RAGDOLL LOOSE (no tone catches shoulder-first torque)
- v_horiz >1.6 + stamina >0.55 -> ROLL-THROUGH (horizontal momentum + tuck)
- v_down >4.2 + stamina >0.5 + tilt >6deg -> BOUNCE-SIT-UP (mat restitution + core)
- else -> FLAT (energy absorbed, source sell)
Branch DOFs are damped springs; stiffness/damping from stamina (muscle tone).
Impact inputs are branch conditions on the identical source core — labelled as
such; only FLAT's v_down 4.8 is the measured source value.

## Results (audit.json)
| branch | inputs v_down/v_horiz/tilt/asym/stam | pelvis travel | end pelvis y / torso elev | yaw change | min joint y |
|---|---|---|---|---|---|
| FLAT (source sell) | 4.8/0.4/10/0.20/0.25 | 0.088 m | 0.089 / 4.1deg | 17.5deg | -0.012 (source's own dip) |
| ROLL-THROUGH | 4.8/2.4/18/0.30/0.85 | 0.823 m (=0.27*theta rolling-coupled) | 0.389 / 15.2deg prone push-up | 0.4deg | 0.045 |
| BOUNCE-SIT-UP | 5.6/0.3/14/0.15/0.70 | 0.100 m | 0.085 / 75.4deg seated | 35.3deg* | 0.048 |
| RAGDOLL LOOSE | 5.2/0.9/4/0.85/0.05 | 0.419 m friction-stopped flop | 0.340 / 15.7deg sprawled on side | 9.7deg | 0.045 |

*Sit-up yaw is axis-projection artefact once torso is near-vertical (horizontal
axis component small); pelvis travel 0.10 m, no orbit.
- No slide: travel is rolling-coupled (roll), friction-decay flop (ragdoll),
  or <=0.10 m. No orbit: rotation about own pelvis/body axis. No phasing:
  generated branches min joint y 0.045 m (mat floor clamp); flat branch is
  source frames incl. source's own -0.012 m dip, named not hidden.
- Segment lengths exact in generated branches (max dev ~7e-16 m); flat source
  variation 0.033 m is the source clip's own.

## Census (held data, on end card)
Registry 2,480, paired 1,449. End states (atk,def): up/down 495, down/down
222, down/up 267, up/up 376, low mixes 89. 246 multi-branch groups, 6
fresh-vs-tired groups. 222 both-down re-audit: TRUE-TIRED 51, NORMAL-PIN 35,
TIRED-PIN 0 proven, AMBIGUOUS 136.

## Video / eye-check
~/workspace/your_files/m-endorphin-ground-impact-variants.mp4 — 35.7 s,
1280x720, 30 fps, h264, ffprobe-verified. Contact sheet eye-checked:
setup facing each other, lift, descent, contact identical across rows;
flat stays flat, roll goes over to prone push-up, sit-up seated, ragdoll
sprawled twisted. Defects named: bodies still modest in frame; roll recovery
reads prone push-up rather than full kneel-stand; attacker source rises
mid-branch then settles flat (source tired sell, same all beats); limb motion
is spring-DOF, not full ragdoll solver — freer solver is next step if wanted.

Rebuild: python3 build_ground_impact.py (writes frames/ + contact-sheet.jpg +
audit.json), then ffmpeg encode as in session log. Frames swept after encode.
