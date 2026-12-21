# M-Endorphin procedural body upgrade + extremes research (Dec 18, lane 3/3)

Owner direction: keep the consistent orange/blue procedural bodies (no
Bannon/Viper models in M-Endorphin), upgrade them going forward Endorphin-shell
style: more muscle/bone structure from the held WWE 2K rig material, organs,
GTA6-dismemberment-type extremes, wrestling to extremes. This lane delivers the
renderer upgrade + damage state machine as system proof; no main video, no repo
landing (per lane scope).

## What shipped in this folder

- `render_lib2.py` — `draw_body2()` extending `render_lib.draw_body`: tapered
  muscle-belly segments (biceps peak 0.38, forearm 0.26, quad 0.42, calf 0.30
  along segment), deltoid caps, lat-wedge torso, pecs, 3-segment abs, traps,
  trunks waistband+pelvis block+trunk legs. All derived from the same 15 joints;
  elbow/knee flexion (derived from those joints) drives belly bulge. Same
  skin/trunks colours and head identity. Options: `bones=True` (spine, ribs,
  skull, pelvis ring, long bones, joint knobs), `organs=True` (schematic
  lungs/heart/liver/gut), `damage=` bruise/swelling overlay, `joint_states=`
  strained/dislocated/separated markers (separation = wireframe gap only).
- `damage.py` — per-region health (head/torso/armL/armR/legL/legR) -> bruise
  0-3, swelling 0-1, limb function -> `ik_strength()` multiplier; joint state
  machine intact -> strained -> dislocated -> separated; separation gated
  behind `extremes_enabled=False` by default; `relocate()` trainer reset;
  `pain()` whole-body value for behaviour layer. Self-test: `python3 damage.py`.
- `body_old_vs_new.jpg`, `muscle_flex_frames.jpg`, `damage_states.jpg`,
  `make_demo.py`, `gate_metrics.json`, `guide_pose.npz` (Pedigree 3 attacker
  F84AF2D4 source-exact poses via audit843, cached for reruns).

Gate (measured, `gate_metrics.json`): same guide pose + same camera,
joint projection error **0.0 px**, pose mutation error **0.0**, silhouette
45,766 -> 49,343 px (**+7.8%**, shadow excluded). Flex strip: guide frame 118,
elbow 71.7 deg, flex sweep 0/0.5/1.0/1.5.

Known visual defects (named, not hidden): side-on poses still read slab-like at
the trunks; pecs/abs are front-offset shapes so they ball slightly in pure
profile; bruise patches are flat blended ellipses, not skin shading. Next pass:
front/back three-quarter guide poses in the demo set + per-fighter build params
(mass slider -> belly scale) before any video use.

## Endorphin / Euphoria behaviours (the model to copy)

NaturalMotion's Endorphin (offline, film VFX) and Euphoria (real-time games)
use Dynamic Motion Synthesis: a simulated skeleton + muscles + motor nervous
system driven by physics and sensory input, not canned clips; characters react
to forces actually acting on them (https://www.cgw.com/Publications/CGW/2007/Volume-30-Issue-6-June-2007-/Mind-Expansion.aspx).
Shipped in GTA IV, Red Dead Redemption, Force Unleashed, Backbreaker.
Signature behaviours, all emergent from self-preservation rather than scripts:
stumble and grab objects/people for support, shield the face, reach to break a
fall, protect the head while rolling, clutch the injured limb afterward,
fetal guard when heavily injured, limp/intelligent-ragdoll instead of going
fully limp while alive (https://gta.fandom.com/wiki/Euphoria,
https://entropicdomain.net/formats/misc/pig-euphoria-engine/).
Pain is modelled as behaviour input: shot/struck characters crunch, touch
wounds, aim degrades, posture keeps residual tension while alive.
Build (fat vs skinny) changes the simulation itself, not just the mesh.

Wire into M-Endorphin: `damage.pain()` + per-region function are exactly the
inputs those behaviours need — clutch-limb (highest-bruise arm IK target =
injured region), head-protect (head health low -> guard pose bias), get-up
speed scaled by leg function, fetal guard at pain > threshold. Our muscle
bellies are the visual half of "muscles tense/relax": flex bulge should be
driven by the same activation value the physics layer uses for joint stiffness
(hold = tense = bulge + stiff; relax = no bulge + loose), Toribash-style below.

## Toribash joint states / dismemberment (the extremes model)

Toribash controls ~20 joints (neck, chest, lumbar, abs, pecs, shoulders,
elbows, wrists, hips, glutes, knees, ankles), each in one of four states:
extend, contract, hold (rigid), relax (loose, momentum only)
(https://steamcommunity.com/sharedfiles/filedetails/?id=263185620).
Match rules carry explicit numeric thresholds: `dismemberthreshold` and
`fracturethreshold`, with enable flags for dismemberment/fracture/grabbing
(https://forum.toribash.com/showpost.php?s=fb48b65a7d43ecf482d1cd3d9f6b2e04&p=11764662&postcount=1).
Fractured joint: still attached, cannot be moved. Dismembered joint: detached
free body, its distal joints still controllable, no tension across the break;
losing a limb does not end the fighter (https://tvtropes.org/pmwiki/pmwiki.php/VideoGame/Toribash).
Community physics note worth copying: a held (tense) joint dismembers easier
than a relaxed one, which absorbs impact — tension raises transmitted stress.

Our `damage.py` mirrors this: cumulative joint stress vs thresholds
(strain 35 / dislocate 75 / separate 130, ours to tune), twist/submission hits
stress joints 1.4x vs strikes 0.5x, IK caps per state (strained 0.75,
dislocated 0.35, separated 0). Missing vs Toribash, named: fracture as a
distinct state (attached but unmovable — add between strained and dislocated
for bone breaks), tension-modulated stress (hold/relax state of the joint at
impact), ghost/preview of threshold crossing. Separation stays behind the
owner extremes gate; default wrestling caps at dislocation + relocate.

## GTA / RAGE damage: honest held inventory

Per `~/workspace/m-endorphin-source-physics-dec17/GTA_UFC_INVENTORY.md`
(Dec 17, read for this lane): GTA VI material held is save data + save-editor
code + wardrobe rigs only — **0 animation clips, 0 Euphoria/RAGE solver
parameters** (no stiffness/damping/mass/collision values), no readable game
install. Wireable today is the parameter schema: health/stamina/melee-stamina/
focus capacities 0-100, strength/cardio/focus levels, body value
(4x strength + weight), 35 muscle/weight body sliders, per-part armour
(6 parts, vest 150/150), fHealth/fMaxHealth model, 639-joint rig taxonomy
(52 PH physics/attach + 4 IK + 22 roll/twist bones), vehicle per-part
health/deformation as prop-damage template. UFC: no retail material held.
So: GTA6-type dismemberment extremes are a **benchmark/design target**, not a
source in hand; every threshold in `damage.py` is labelled ours. The 35 muscle
sliders map directly onto render_lib2 belly scales per fighter build — that is
the honest GTA-derived wire-in available now. WWE 2K side: per lane brief the
174-joint rig is held decoded; this renderer deliberately consumes only the
15 guide joints so source-exact animation proof is untouched — extra rig joints
(fingers, twist, face) are a later visual layer keyed off the same guides,
never a replacement skeleton, and Bannon/Viper models stay out of M-Endorphin.

## Organs: what is modelled vs not

Modelled (schematic, `organs=True`): position/volume shapes for lungs, heart,
liver, gut inside the torso wedge — enough for target-zone logic (liver shot =
torso region + pain spike + fold behaviour; head = concussion track) and for
x-ray/bones debug views. Not modelled: no tissue simulation, no blood/
circulation, no organ deformation, no gore. Industry reference for real
anatomy simulation is film-side: Ziva VFX builds bones/muscles/fat/fascia/skin
as FEM tet meshes with fiber fields and attachments, solves nonlinear
elasticity over the animated skeleton (https://spectrum.ieee.org/oscar-winner-jernej-barbic,
https://www.fxguide.com/fxfeatured/ziva-adding-real-world-physics-to-people-sharks-pigs-and-even-sofas/).
That is offline VFX cost; real-time games use the cheap end of the same idea:
muscle-belly morphs/jiggle bones driven by joint angle + activation (exactly
render_lib2's profile approach), corrective shapes, and secondary-motion bones
(the held GTA rig's PH/SEC/RB taxonomy). Ranked path for M-Endorphin:
1. activation-driven belly bulge tied to physics joint stiffness (hold/relax);
2. per-fighter build from GTA-schema muscle sliders + 2K body identity;
3. soft-tissue lag (belly/pec offset spring on landing impacts);
4. organ target zones as damage regions (liver/ribs/head) with behaviour
   outcomes, shapes only; 5. fracture state + tension-modulated joint stress;
6. extremes separation as free-body distal chain in physics (wireframe visual
   already proven), only on owner word.
