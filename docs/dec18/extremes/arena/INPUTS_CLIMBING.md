# Climbing / rope inputs, triggers, state machine — M-Endorphin lane 2/3
Dec 18, 2026. Provenance discipline: **FILE-GIVEN** = in held guides/docs
searched this session; **INFERRED** = 2K-series convention / design, NOT a
held file value. No controller-mapping data was found in searched workspace
docs (`m-endorphin/docs/`, ROPE_ZONING_SYSTEMS, ARENA_SYSTEM,
HELD_MATERIAL_INVENTORY) — button names below are therefore INFERRED and
must be replaced when a held input map is extracted.

## FILE-GIVEN (held)
- Guide names (source-exact, extracted in `climb_guides_source_exact.npz`):
  `IYO SKY Rope Climb 2` (66 f @30 Hz, pelvis y 0.59→2.07, foot max 1.467),
  `Five Star Rope Climb` (156 f, pelvis max 2.02, foot max 1.653),
  `Middle Rope Draped Recovery` (105 f), `Drag Lean on Ropes` (254 f),
  `Drag Lean in Corner` (66 f),
  `Reach - Grab Top Rope (Corner) with Both Hands` (61 f, hand max 1.461),
  `Reach - Grab top rope near corner`, `Reach - Corner - Grab Rope To Left`,
  `Reach - Step-Thru from Apron -> RIng` (79 f), `Reposition - Corner Out -> In`
  (174 f), `Reach - Corner Stunned`, `Strong Corner Whip Reaction`,
  `Grab Reversal - Rope Stunned`. 13/13 found, source joint error 0.
- Rope heights 0.4531 / 0.9031 / 1.3531 m; capsule r 0.099 m, friction 0,
  restitution 0.3984 (2K22); posts ±2.118 m; 12 ropes/12 turnbuckles;
  mat 50 kg slider ±0.08 m, friction 1.75. (Decoded Havok, per held docs.)
- Foot-plant rule held: toe <3 cm, <0.15 m/s → plant (adaptation to moving
  rope is [TUNE] per ROPE_ZONING_SYSTEMS §3).
- NOT held: rope tension/stiffness/damping, pad/apron/post stiffness,
  any button map, reversal-window frame data. All such numbers in
  `arena_physics.py` are labelled [EST].

## INFERRED input map (2K-style design — not file values)
| Action | Input [INFERRED] | Trigger condition |
|---|---|---|
| Climb to apron | LB/L1 tap toward ring edge | standing at ropes, facing out, zone=ropes |
| Step through ropes | LB/L1 + stick toward ring | zone=apron (`Step-Thru from Apron` guide) |
| Climb middle rope | LB/L1 tap at corner/ropes | zone=apron or corner, facing post |
| Climb to top rope / turnbuckle perch | LB/L1 hold (continue climb) | state=middle_rope, at corner u<0.2 |
| Grab top rope (both hands) | context auto / RB hold | corner zone, guide `Grab Top Rope (Corner)` |
| Springboard | strike/grapple button at rebound peak | feet planted on rope, deflection recovering (phase window below) |
| Diving move from top | strike (air) / grapple (air) | state=top_perch, target in range cone |
| Climb down / cancel | LB/L1 tap again or stick away | any climb state, not in interrupt lock |
| Rope shake (opponent) | grapple button at ropes | opponent state=middle/top/springboard load |
| Lean/drape opponent on ropes | Irish whip into ropes / drag to ropes | defender momentum into rope (`Drag Lean on Ropes`) |
| Rope-break grab (defender) | grapple button while draped/pinned near ropes | hand within reach of rope capsule |

## State machine (standing → apron → middle → top)
```
STANDING_RING --LB at edge--> APRON --LB+stick in--> STANDING_RING
APRON --LB at corner--> MIDDLE_ROPE (feet 0.9031 m, rope deflects under
  shared load ~0.13 m at u=0.18, 80 kg — beats.json)
MIDDLE_ROPE --LB hold, corner--> TOP_PERCH (feet 1.3531 m, perch
  deflection ~0.12 m at u=0.10; post deflection 0.4 mm — post is rigid,
  rope is the spring)
MIDDLE_ROPE/TOP_PERCH --strike/grapple--> DIVING_MOVE (guide takes over)
APRON/MIDDLE --springboard input at rebound--> SPRINGBOARD_LAUNCH
  (load deflection peak 0.447 m, rebound 1.39 m/s, 320 J stored, 80 kg
  physics beat; launch velocity = rebound + leg extension [design])
any climb --cancel--> climb-down guide reversed / drop to apron/mat
any climb --interrupt (below)--> FALL (dynamic, momentum kept)
DRAPED_ROPES (defender) --recovery--> STANDING (Middle Rope Draped
  Recovery guide); --rope-break grab--> break state
```
Load rule: rope deflection is computed every frame from climber weight
fraction and position u along span (`arena_physics.climb_loads`); feet
follow the deflected rope node, not world height. Near-anchor perch is
stiffer (u→0) — solver gives this, no special case.

## Interrupt / reversal windows [INFERRED design values]
- Climb interrupt: opponent strike/grapple connects during MIDDLE_ROPE or
  TOP_PERCH ascent → climber falls with current momentum; window = whole
  ascent except first 0.15 s (grip set) [design].
- Rope shake: during springboard load or perch, shake impulse breaks foot
  plant if plant force margin < shake force [design threshold]; result =
  slip/fall, never scripted.
- Springboard timing window: input within ±0.08 s of rebound-velocity peak
  = full launch; early/late loses energy proportionally to phase offset
  (measured in beats: contact 0.36 s, rebound 1.39 m/s) [design].
- Defender reversal vs diving move: grapple button in last 0.25 s before
  contact [design]; catch converts to defender guide, momentum preserved.
- Draped defender: rope-break grab available while draped; attacker
  running strike window while defender rebound speed > jog band
  (ROPE_ZONING_SYSTEMS §2, held design doc).
- Climb speed / stamina: tired climbers climb slower and grip-slip risk
  rises [design; no 2K stamina values held].

## Gate (this lane)
Per-beat metrics in `beats.json`: rope deflection m, rebound m/s, mat
depression m, pad compression m, source joint error 0.0 on every beat.
Hard landings bottom the mat past the held ±0.08 m slider reference
(German 0.091 m, Brainbuster 0.090 m peak) — flagged, not hidden; slider
axis is not stated in searched docs.
