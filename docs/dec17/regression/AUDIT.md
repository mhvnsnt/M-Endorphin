# Regression audit — owner Dec 17 21:43 + 21:44 CST
Verbatim: "You quote unquote fixed some of the moves that were not broken look at the source bro the source will tell you if it needed a fix or not. The Oklahoma Stampede was already close to done. And you broke it more... None of this stuff should have been off from the source in the first place. Now you're breaking things that were already close to correct while I'm asking you to correct other things."
Addendum: orbit fix broke ALL moves, opponent facing away when source facing each other (unless source facing away). Stop guessing, source is gate each time.
RULE: never fix what source says isn't broken. No blanket formulation. Source-error regression = FAIL, not shown.

## Three formulations vs SOURCE world joints (843 root-yaw guides, 0 errors)
C (true source reconstruction) = FK through file hierarchy: J_Root `_root` q+p,
J_Hips `_hipsLocal`, every track quat, universal rig ("engine exact path
uses _root + _hipsLocal instead, never both" — clip `_retarget` note).
Proto mapping is one global rigid rotation, relative geometry source-true.
A = origin rotation -yaw (pre-orbit-fix). B = own-axis relative -(yaw-yaw0)
(blanket orbit fix). G = own-axis 180-yaw (diagnostic only).

| Form | Joint err vs source (med of med) | Contact median (med) | Face0 err >30° vs source |
|---|---|---|---|
| A origin | 1.028 m | 0.306 m | 273/842 |
| B axis-rel (blanket) | 0.638 m | 0.403 m | **804/842** |
| G axis 180-yaw | 0.272 m | 0.266 m | 125/842 |
| **C source FK** | **0.000 m** | **0.209 m** | **0/842** |

Wins by joint error vs source: **C 843/843**. A vs B head-to-head: B closer
674, A closer 120 — neither is source; choosing between them per move was
still guessing. B preserved raw frame-0 facing, which is defender-facing-away
in 804/842 — exactly owner's addendum. A faked contact by rotating pelvis
paths around origin (Body Blow end pelvis sep source 2.36 m, A 0.38 m).

## Oklahoma Stampede (326f) before/after
A: jointErr 0.882 m, contact 0.142, orbit 381°, face0 3.0/1.3 (source 16.9/12.6)
B: jointErr 0.275 m, contact 0.283, orbit 212°, face0 3.0/**178.7** (broken facing)
C: jointErr 0, contact 0.154, orbit 212°, face0 16.9/12.6 = source. Restored.
## Hangman's Neckbreaker 4 (265f)
A: jointErr 0.876, contact 0.349, orbit 385°, path 7.34 m
B: jointErr 0.446, contact 0.396, orbit 98°, face0 defender 177.5 (broken)
C: jointErr 0, contact 0.356, orbit 98° = source, path 2.23 m, face0 8.4/5.6.
Axis-correct AND facing-correct; neither A nor B had both.

## FACING GATE + SOURCE-ERROR GATE (permanent, see GATE.md)
Face0 both bodies within 15° of source face0; facing-each-other preserved
where source face0 both <45° (500/843); joint-error median vs source
>0.05 m = FAIL not shown. Any regression vs previous shown formulation on
joint error OR facing = FAIL. C passes by construction; A/B/G all fail gate
on nearly every move — retired, not per-move selectable.

## Reel
Same 9, C guides, full animations, 57.8 s ffprobe-verified. Eye-check
start/mid/end contact sheet: every start facing as source (Crossbody/
Running Knee defender kneeling setup facing attacker; Drag side grapple
63/63 source), Oklahoma carry->slam defender down, Neckbreaker rotate
in place both down, no orbit, no facing-away starts.
Honest: C contact_min Oklahoma 0.072 / Body Blow 0.118 — source joint
distance, capsule contact reads close; Body Blow median contact 0.622 is
source separation phases, not a defect to "fix" by moving bodies together.
Staged only; repo landing pending routine yes-check, not claimed landed.
