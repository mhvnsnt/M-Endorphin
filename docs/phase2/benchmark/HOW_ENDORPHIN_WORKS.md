<!-- Lane M, phase 2 benchmark. Coordinator: land as docs/HOW_ENDORPHIN_WORKS.md
     in mhvnsnt/M-Endorphin. Plain-language companion to
     ENDORPHIN_BENCHMARK.md and ANY_MOVE_SYSTEM.md. -->

# How Endorphin Works — plain language

Date: 2026-12-15 (owner benchmark 11:58 CST, Lane M)
Repo home when landed: `mhvnsnt/M-Endorphin` `docs/HOW_ENDORPHIN_WORKS.md`

The owner has watched Endorphin Wrestling videos and does not know
the internals (11:58 CST). This page is the internals, short and
plain, so every agent explains it the same way and nobody has to
guess. Sources: held Learning Edition material on this machine
(`~/workspace/endorphin/ENDORPHIN_ACCESS.md` — free Learning Edition
2.7.1, same behaviours as full 2.7, motion export disabled,
proprietary installer stays local and never enters any repo) and
the public record cited in §4. No fabricated specifics: where the
held files show a thing, it says held; where public sources
describe it, it says so.

## 1. What Endorphin is

Endorphin (NaturalMotion, mid-2000s) is a **stunt-simulation
animation tool**, not a game and not a keyframe animator. Its
technology, Dynamic Motion Synthesis (DMS), simulates a character's
muscles, joints and balance with an AI motor-control system — a
virtual nervous system — so characters **animate themselves** in
response to forces and collisions instead of playing recorded
clips [1][2]. The wrestling videos were made by directing these
simulated stuntmen, the same way film shots were made with it
(*Troy*, *Poseidon* are the public-record examples) [3].

The one-sentence version: **you do not animate the move; you set up
the bodies and tell them what to try, and physics decides what it
looks like.**

## 2. How a creator made a wrestling spot

Four steps, in order. This is the workflow behind every Endorphin
Wrestling video:

1. **Pose the characters.** Place mannequin wrestlers in a modelled
   ring/arena with props (tables, ladders, chairs — community-built
   and shared [benchmark §1]), set their starting poses and
   positions: one on the top rope, one down on a table, one running
   in. Held LE ships exactly this starting material: characters,
   props, poses, sample scenes (Tackle, Stagger Walk, Catch Rope…)
   [held].
2. **Give behaviour modules.** Instead of keyframing limbs, the
   creator assigns **behaviours** — AI action modules that drive
   the simulated muscles toward a goal: tackle that man, grab that
   rope, fall, catch your fall, writhe, get up, balance, stagger,
   protect your face. Held LE: 64 behaviour modules (`.nmb` files)
   plus named Behaviour Scenes — Tackle, Balance, Stagger, Catch
   fall, Writhe, Writhe in mid-air, Hold, Jump, Jump and dive,
   Land and crouch, Arms windmill, Hands covering face, Body
   stiffness, Whole body stiffness and more [held]. Behaviours are
   parameterised (e.g. tackle urgency, stiffness) and layered —
   fall + flail, or fall + go stiff [1][2]. The Learning Edition
   has the same behaviours as the full version — tackle, grab,
   fall, get up, "the stuff the wrestling videos used" [held,
   ENDORPHIN_ACCESS.md].
3. **Schedule events on a timeline.** Each character has timeline
   tracks; behaviour events are placed like clips in a video
   editor — at this second he tackles, at that second the other
   man grabs — with start/end frames draggable, events enable/
   disable-able, forces (gravity, pushes, twists) placed as
   objects in the scene [2][4]. Held LE tutorials name the steps:
   Posing the Character, Using Multiple Behaviours, Using Multiple
   Characters, Active Posing, Motion Transfer, physical effects
   [held]. This timeline is the director's script: brief
   instructions, not frame-by-frame control [3].
4. **Press play; physics plays out.** The simulation runs: muscles
   fight for balance, bodies collide with each other, ropes, props
   and floor, grips hold or slip, falls get caught or don't.
   Nobody authored the exact landing — it falls out of momentum,
   contact and behaviour parameters. Change a parameter or a start
   pose slightly and the same spot lands differently. Creators
   re-ran takes, kept the good ones, and edited them into the
   music compilations the owner watched. (Full version could
   export the result as FBX/BVH motion files; Learning Edition
   export is disabled [held].)

That is why any move was possible: the creator never needed a
"spear animation" to exist. Pose a runner, assign tackle with the
right parameters, pose a receiver, assign fall/writhe — the spear
is what that meeting looks like. A different pose, height, prop or
parameter set makes a variation, or a move nobody had named.

## 3. The playable equivalent (what M-Endorphin builds)

Endorphin is authored and offline; M-Endorphin must do the same
thing **live, in a game, under control**. The mapping is direct:

| Endorphin (authored) | M-Endorphin (playable) |
|---|---|
| Creator poses characters before the take | Player/AI positioning: where you stand, run, climb, set the chair/table — zoning decides what is possible (ANY_MOVE_SYSTEM §1.3) |
| Behaviour modules assigned per character | Behaviour set always live on every body: balance, brace, stagger, protect, grab, writhe, get-up, self-preservation catch — attacker and defender both (Lane I reactions) |
| Timeline events ("tackle at 2.0 s") | **Player input + AI decisions in the moment**: run, jump, tap-B bail, grab, release, counter — the timeline becomes hands on controls; combat AI makes the same calls for opponents (Lane J) |
| Behaviour parameters set in panels (urgency, stiffness) | Variation axes driven by play: entry speed/angle, height, rotation, grab choice, stiffness/fatigue state (ANY_MOVE_SYSTEM §2) |
| IK/pose targets from creator's posing | IK signatures extracted from real mocap (WWE 2K bank), guide data driving live physics bodies — Lane D proved it: real spear guide, physics contact at the measured instant, interruptible |
| Re-run takes, keep the best, edit compilation | **No re-takes.** First try counts; whiffs, slips and happy accidents are gameplay (11:26 Rube Goldberg standard). Baked BVH/GLB export remains for clip slots in Bannon/XXXSL, recorded after creation |
| Props modelled and placed by creator | Arena props as live physics bodies players/AI set up mid-match: chair step-up, table stand/break, ladder climb, rope springboard (Lane J) |

Two consequences worth stating plainly:

- **Live is harder than authored.** The benchmark
  (`ENDORPHIN_BENCHMARK.md`) scores the on-screen result against
  the videos while remembering the videos had re-takes and editing.
  Clearing that floor live is the achievement; it is also only the
  floor — WWE 2K targeting depth, UFC transitions, GTA bail
  grammar, HFF grabbing and the rest of the standing source list
  stack on top.
- **The internals are not the owner's homework.** He judges video:
  does it read as the move, does it sell, can any move and its
  variations happen. Agents own the mechanism; this page exists so
  the explanation is consistent, not so the owner must learn it.

## 4. Sources

1. DMS / adaptive behaviours overview (muscles, joints, balance,
   AI motor control; behaviour layering and parameters):
   https://yelzkizi.org/endorphin-3d-animation-tutorial-dms-fbx-export/
2. Endorphin 2.5 review (director paradigm, event-based timeline,
   layered behaviours, collisions/locked limbs):
   http://www.awn.com/vfxworld/endorphin-25-review-advancing-middle-ground-character-animation
3. Archive.org Endorphin description (behaviour scripts, adaptive
   behaviours, film/game use, support ended 2014):
   https://archive.org/details/natural-motion-endorphin
4. Timeline/behaviour-event workflow (character tracks, behaviour
   events, draggable timing):
   https://developer.reallusion.com/whitepaper/Endophin/index.htm
5. Held: `~/workspace/endorphin/ENDORPHIN_ACCESS.md` (LE 2.7.1
   provenance, limits, run test) and extracted tree
   `Resources/Behaviours/` (64 `.nmb`), `Resources/Scenes/
   Behaviour Scenes/` + `Sample Scenes/`, `Resources/Tutorials/`.
   Proprietary files stay local; only these descriptions enter docs.
