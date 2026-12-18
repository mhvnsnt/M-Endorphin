# M-ENDORPHIN PERMANENT QUALITY GATE — never regress under this

Owner rule verbatim, Dec 17 18:07 CST: "some of them still have defects
that are too hard for me to explain... I shouldn't even have to because
you should be noticing the defects and then fixing them and naming them
and listing them and making a gate and a standard to not fall or aggress
under. That's your problem."

## The standard
A move is shown to the owner ONLY if it passes every FAIL check below,
measured on the guide data at rendered body proportions, plus eye-check
of start / contact / landing / end frames. Failing moves are dropped
and listed with the reason — never shipped hoping he won't notice.

## FAIL checks (quality_gate.py, automated)
| Check | Threshold | Defect it catches |
|---|---|---|
| Bone stretch | any bone >1.35x or <0.65x median | limb stretch / crunch |
| Below floor | any joint < -0.10 m | sinking through mat |
| Facing snap | >55° in one guide frame | head/facing flip |
| Joint speed | >20 m/s | splice / spike / teleport limb |
| Root jump | pelvis >9 m/s | root pop / slide teleport |
| Body penetration | capsule overlap >0.24 m | phasing through opponent |
| End unsettled | end joint vel >3 m/s | cut off mid-motion |
| No contact | closest joint >0.35 m | move never connects |
| Guide rate (new) | dt > 1/30 s | choppy 15 Hz legacy guides (WARN until rebuilt at 30/60 Hz) |

WARN (named, fixed generically, not shipped silently): penetration
>0.16 m, floor dip <-0.02 m, legacy 15 Hz sampling.

## Renderer standard (fixed Dec 17, do not regress)
- Human-proportion capsules: torso r=.155 (was .20 barrel), thigh .105,
  shin .08, upper arm .065, forearm .052. Thick capsules were the main
  visible phasing cause: source joint distances are 0.02–0.15 m in holds.
- Catmull-Rom interpolation between guide frames (linear interp on
  15 Hz guides = visible stepping/chop).
- Camera close enough bodies fill frame (3.55 m, was 4.7 m in empty ring).
- No white nose dot, no physics-number HUD clutter: name, family,
  frame counter, gate line only.
- Exact paired transform only (J_Opponent rigid or per-frame root yaw),
  full preview segment, defender fall-lock, anti-phase floor, locked
  camera — all prior standards remain in force under this gate.

## Results Dec 17
- Reel 10: **9/10 pass**. School Boy 1 FAIL body-penetration 0.25 m
  (pin roll) — dropped from reel, listed.
- Clean exact 335: **279/335 pass**. Fails: body-penetration 31,
  root-jump 18, end-unsettled 10, below-floor 4 (56 moves, overlaps).
  Those 56 are not proof-shown until fixed/reselected.
- Settled subset 271: gate pass is the stricter standard going forward;
  settled-but-penetrating moves still fail.

## Known remaining defect classes (named by us, not the owner)
1. Legacy guides sampled 15 Hz from 60 Hz source — interpolation smooths
   but true fix is re-extract guides at 30/60 Hz.
2. Procedural bodies: stub hands (no fingers/grip read), stub feet,
   sphere head + hair cap, no neck taper, flat shading. Upgrade path
   is body-options registry; proportions fixed, shapes still polygonal.
3. Hands not visibly gripping in holds (joint distance correct, no
   finger wrap) — reads as floating near opponent in grapples.
4. Foot-slide readings during runs/drags are largely source locomotion;
   true skating (planted foot moving) needs foot-plant detection vs
   source, not yet separated.
5. Defender start pose kneeling/down in setup-state moves (Running
   Knee, Crossbody) is source preview state — label setup, don't fake
   a standing start.
6. Shadow is a flat ellipse blob; ring mat untextured; back ropes only.
