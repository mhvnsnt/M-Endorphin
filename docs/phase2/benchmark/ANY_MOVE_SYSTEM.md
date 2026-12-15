<!-- Lane M, phase 2 benchmark. Coordinator: land as docs/ANY_MOVE_SYSTEM.md
     in mhvnsnt/M-Endorphin. Extends MOVE_IK_CATALOGUE.md (Lane G),
     REACTION_SYSTEM.md (Lane I), DYNAMIC_MOVE_LAYER.md §2/§3A/§4/§5. -->

# Any-Move System — any move and its variations, by IK

Date: 2026-12-15 (owner benchmark 11:58 CST, Lane M)
Repo home when landed: `mhvnsnt/M-Endorphin` `docs/ANY_MOVE_SYSTEM.md`

## 0. The law this system exists for

**Any move and its variations are possible by getting the IK right**
(owner, 2026-12-15 11:58 CST) — the way Endorphin lets its creators
make characters do any move, brought into a playable game, at least
at Endorphin Wrestling video level plus everything else said
(`ENDORPHIN_BENCHMARK.md` is the floor).

What that means mechanically, building on the 11:24 identity law
(IK signature = move identity; arms back/down = shoulder block, not
spear): there is no fixed move list the game can only pick from.
There is a **grammar** — IK signature + behaviour set + zoning —
and every move, named or invented on the spot, is a sentence in it.
Named moves are pre-built, source-extracted sentences. Variations
are the same sentence with parameters changed. A move nobody named
is still expressible if its signature can be stated and its grips/
contacts are physically reachable. That is the Endorphin property,
made playable.

Inherited hard rules, unchanged:

- **No hand-tooled targeting.** Named-move signatures come from real
  mocap-authored data (WWE 2K bank first), extracted, checked side
  by side, file-given names only. Variation parameters bend a real
  signature; they never invent one. A signature with no source data
  is a fetch job, not an invention.
- **Name follows signature shown.** If parameter changes push a
  variation across an identity boundary (spear wrap lost → shoulder
  block; Swanton over-rotated → back-first crash; rana catch
  backward → hurricanrana not dragonrana), the log names what was
  shown. Variation tracking (§4) records the boundary crossing.
- **Dynamic, interruptible, never canned.** Every phase can be
  stopped, changed, countered or chained; identical intent never
  produces identical motion in detail.

## 1. The move equation

```
MOVE = IK SIGNATURE  +  BEHAVIOUR SET  +  ZONING
       (identity)      (life)           (where/when legal)
       × PARAMETERS    (variation: entry, height, rotation,
                        grab, stiffness, timing, bodies)
       → live physics outcome (reaction computed, Lane I)
```

### 1.1 IK signature (identity)

Per Lane G catalogue format, every signature declares: arm/hand
targets + paths, head/spine line, leg scissor/tuck, contact points,
paired alignment (`J_Opponent` where held), entry states, stiffness
profile through phases (approach → contact → lift/drive → peak →
impact → recovery), interrupt/counter windows, source-data status
[HELD]/[EXTRACT]/[FETCH]/[TUNE]. The signature is extracted guide
data (DYNAMIC_MOVE_LAYER §2 schema: IK target curves, contacts with
measured timing, root motion, timing windows) — Lane D proved the
pipeline on motion 938 "Spear opp on Apron" (contact t=0.417 s
measured, physics contact at exactly t=0.417 s, mean tracking
5.7/5.2 cm).

### 1.2 Behaviour set (life)

The signature says where limbs aim; behaviours say how the body
lives around it: balance, brace, stagger, protect, catch, writhe,
get-up, grab/hold/slip, self-preservation (post-impact push-up
catch is wanted, 11:24 correction). Attacker behaviours keep the
move honest under contact; defender behaviours compute the reaction
(Lane I five driver groups: contact, momentum, stiffness state,
balance, fatigue/damage, zone). Source: Endorphin behaviour
catalogue (held LE: 64 `.nmb` modules; Behaviour Scenes Tackle/
Balance/Stagger/Catch fall/Writhe/Hold/Jump and dive…), Euphoria-
class behaviours via standing fetch jobs, held 2K role clips
(anim26_20_roles, 451 sells/stumbles/get-ups). Behaviour parameters
(urgency, stiffness ceiling, protect speed) are part of variation,
§2.5.

### 1.3 Zoning (where/when legal)

A move available everywhere is a bug (Lane G rule 6). Zoning gates
identity by position: distance/angle/height windows, ring zone
(centre / ropes / corner / apron / outside), defender state
(standing / rising / down / airborne / held), entry state (running
/ diving / springboard / grounded / clinch / turnbuckle). Outside
the window the same inputs produce a different honest outcome —
whiff, glancing contact, bail crash — never a magnetised snap into
the move. Lane D Run B is the seed proof: defender +0.65 m aside,
same guide, glancing outcome.

## 2. Variation axes

A variation is one signature with parameters moved along named
axes. Each axis lists what changes, what identity boundary it can
cross, and its source status. Ranges are [TUNE] until extracted
per-move; the axis itself is the design commitment.

### 2.1 Entry

Speed band (walk/jog/run/sprint/rope-rebound), approach angle
(frontal / crossing / from behind / blindside), entry state
(running, diving, springboard, apron, turnbuckle, counter-entry),
run-up distance. Entry momentum is move fuel: same clothesline
signature at jog = shove-class stumble, at sprint+rebound =
Clothesline From Hell flip sell (Lane I §3). Boundary: entry angle
too wide → glancing/spin outcome, logged as such.

### 2.2 Height

Contact height (neck vs chest vs midsection vs legs), launch height
(mat / apron / ropes / turnbuckle / ladder / platform), defender
height state (standing/kneeling/down). Height moves torque and
airtime: arm height neck→chest morphs flip sell → stumble
continuously (Lane I continuity check). Boundary: contact below
waist on a clothesline signature is no longer a clothesline.

### 2.3 Rotation

Flip direction (forward/backward), rotation count (Swanton 1×
back-landing vs 450 1¼× front-landing vs moonsault backward),
tuck/spread rate control, yaw spin on contact. Rotation count +
landing face are identity (Lane G §4/§5): under-rotate = knees/
feet crash, over-rotate = different move shape, both logged by
signature shown, both honest outcomes.

### 2.4 Grab

Which hand(s), grip point (wrist, waist/hips wrap, head, throat,
leg scissor), grip timing (early/late), grip strength/slip,
release timing. Grab converts strikes into drives and throws:
spear wrap grip turns contact into drive-through (Lane D next
step 2, force-limited attach at measured contact); short-arm
clothesline wrist grip; rana leg-scissor as grip-class contact
breakable by hand-fight. Boundary: grip missed/torn → whiff or
struggle state, never phantom hold.

### 2.5 Stiffness

Per-joint `s` profile through phases on the §3A spectrum
(stiff-authored 0.85–1.00 / dynamic-active 0.35–0.84 / ragdoll
0.00–0.34 [TUNE]), fatigue/damage ceiling (`s_max` 1.0 fresh →
~0.65 gassed → ~0.35 rocked → 0 KO [TUNE]), defender brace
anticipation (saw it / didn't). Same signature, loose defender =
fold/flip; braced defender = drive-back (Lane I runs A/B).
Stiffness is how one move sells five ways without five clips.

### 2.6 Bodies and timing (secondary axes)

Mass/height mismatch (cruiserweight vs giant lift problem),
fatigue state of attacker, timing windows (early/late contact,
counter windows), surface/zone behind defender (ropes rebound,
corner trap, apron edge, table). These ride on the five primary
axes; they are recorded in every variation log so outcome
differences always have a named driver (Lane I rule: unexplained
difference is a bug).

## 3. Worked examples

### 3.1 Spear variations (signature: arms fork forward, wrap around
sides toward back, head beside torso, drive legs churn — Lane G §1)

| Variation | Axes moved | Expected outcome shape |
|---|---|---|
| Base running spear | Entry sprint, frontal, midsection contact, wrap grip | Drive-through, defender folded/driven, both down wrapped, release per source timing |
| Apron spear (held motion 938) | Zone apron, defender standing at edge context | Contact + double-over sell, defender stays on feet, attacker backpedals — **proven, Lane D** |
| Diving/springboard spear | Entry diving/springboard, height up | Wrap signature preserved in flight; landing drive shorter, both crash; miss = attacker mat crash |
| Glancing spear | Entry angle wide / defender sidestep | Shoulder clips side, spin/stumble outcome — **seed-proven, Lane D Run B** |
| Braced spear | Defender stiffness stiff-authored, saw it | Drive stalls into grapple struggle; heavier/ fresher body wins; counter window (front headlock/DDT class) |
| Sprawl counter | Defender grab axis: hands on head/shoulders, hips back | Spear stuffed, attacker driven down, defender on top — chain into grounded family |
| Whiffed spear | Defender leapfrog/sidestep, zoning exit | Attacker sails past into ropes/corner/floor; self-preservation catch on landing; punish window |
| Boundary case | Wrap lost (arms back/down) | **Not a spear variation — a shoulder block.** Logged as block. Identity law. |

### 3.2 Clothesline variations (signature: striking arm extended
stiff, level, shoulder height, run through contact — Lane G §1,
Lane I §3)

| Variation | Axes moved | Expected outcome shape |
|---|---|---|
| Base running clothesline | Sprint entry, neck height | Flip sell or drive-back by defender stiffness (Lane I A/B) |
| Clothesline From Hell | Entry max (rebound+sprint), arm full stiffness | Inside-out flip, ragdoll landing — driver magnitude, not a different move |
| Low clothesline | Height chest/sternum | Stumble/shove sell, counter window (Lane I C) |
| Glancing clothesline | Height/offset high-side | Spin sell (Lane I D) |
| Short-arm clothesline | Grab wrist grip, short entry | Pull-in strike, defender stays in grip range, chain to follow-up |
| Diving/springboard clothesline | Entry diving/springboard | Arm line from height; landing roll; duck = attacker crash |
| Caught clothesline | Defender grab axis | Arm-drag/armbar entry; attacker momentum vs own shoulder (Lane I F) |
| Ducked clothesline | Defender height drop | Whiff into ropes/corner stumble (Lane I G) |
| Gassed-receiver clothesline | Stiffness ceiling ~0.65 | Crumple instead of brace (Lane I E) — fatigue visible |

### 3.3 Rana variations (signature: leg scissor clamp around
neck/shoulders, body-weight swing flips defender — Lane G §2/§3)

| Variation | Axes moved | Expected outcome shape |
|---|---|---|
| Hurricanrana | Running jump entry, backward swing | Defender flipped forward over, attacker roll-through |
| Dragonrana | Entry forward flip from height, catch mid-flip | Defender driven down/back, spike/pin shape — rotation direction is identity |
| Springboard rana | Entry springboard, ropes zone | Longer flight, tighter alignment tolerance; rope-shake counter |
| Apron rana | Zone apron→floor | Defender thrown to floor, damage/sell class changes with zone |
| Counter rana | Entry defender-held (powerbomb lift) | Attacker converts lift into flip; defender grip strength decides |
| Caught rana | Defender grab axis: catches legs | Powerbomb counter — classic, computed from grip + stiffness |
| Torn scissor | Grab slip / defender hand-fight | Attacker lands on back at defender's feet; both recover, race |

Pattern across all three: **one extracted signature, axes moved,
outcomes computed.** No variation is a new clip; every variation is
a loggable parameter set with a named driver path.

## 4. Variation coverage tracking (catalogue/board addition)

Add to `MOVE_IK_CATALOGUE.md` per entry, and to the board as its
own rows. A move is not "done" when its base form plays; it is done
when its variation space is mapped and the mapped cells are
video-proven.

Per-move variation record (appended to each catalogue entry):

```
Variation axes applicable: entry / height / rotation / grab / stiffness
Cells defined:        N  (named variation rows, §3 format)
Cells video-proven:   n / N   (video, drivers labelled, by-eye checked)
Boundary cases logged: list (signature-shown renames, e.g. spear→block)
Counter/chain exits proven: n / defined
Source status per cell: [HELD]/[EXTRACT]/[FETCH]/[TUNE]
```

Board rows (denominators stated, move only on video):

| Row | Count now | Denominator rule |
|---|---|---|
| Named moves with base signature video-proven | 1 / 8 | Roadmap eight; spear counted via Lane D guide segment, flagged segment-only |
| Variation cells video-proven, all moves | 2 / defined | Clean + sidestep-glancing spear cells proven; denominator = sum of defined cells across catalogued moves (grows as catalogue grows, stated each report) |
| Moves with ≥5 variation cells proven | 0 / 8 | Five-repeat standard (DYNAMIC_MOVE_LAYER §8) per move |
| Counter exits video-proven | 0 / defined | Per-move counter rows in catalogue |
| Identity-boundary cases logged | 1 / — | Phase-1 spear→shoulder-block rename; count only, no denominator (discovery metric) |

Rules: defined-cell denominator only grows by catalogue addition
with full signature fields (Lane G rule 2), never by splitting one
cell to inflate counts; a cell counts proven only with labelled
drivers on video; boundary renames are successes of the system,
not failures to hide.

## 5. How a new move gets made (the any-move workflow)

1. **State the signature** in catalogue format. Named move → find
   source clips in held bank first (14,999 CAMMoveData records,
   8,526 named), extract guide data, side-by-side check. No source
   → fetch job from standing source list. Never hand-tool.
2. **Attach behaviours**: attacker life (balance/protect/recover),
   defender reaction drivers, grip class if any.
3. **Declare zoning**: windows and zones where identity holds;
   outside-window outcomes named (whiff/glance/crash).
4. **Define variation cells** across the five axes (§3 format),
   including at least one counter exit and one boundary case.
5. **Prove on video**: base form silhouette test, then cells in
   ranked order, drivers labelled from sim values, checked by eye.
   Percentages move here and only here.
6. **Player/AI-discovered moves**: same grammar at runtime —
   entry + grab + rotation chosen live produce whatever signature
   they produce; if it reads as a move, the system names it by
   signature shown and it can be catalogued after the fact. This is
   the playable Endorphin property: the creator's timeline becomes
   the player's hands (see `HOW_ENDORPHIN_WORKS.md` §3).

## 6. Ranked next steps

1. **Grab constraint on spear wrap** (Lane D step 2): unlocks the
   grab axis, drive-through variations, caught-clothesline and
   caught-rana counters. Why first: three of three worked examples
   need it.
2. **Contrast proof + clothesline extraction**: second signature,
   identity boundaries on video, Lane I reaction cells become
   provable.
3. **Five-repeat variation test on motion 938**: first move toward
   the ≥5-cells board row; measures variation spread honestly.
4. **Behaviour set wiring** (brace/stagger/protect/writhe/get-up):
   stiffness axis becomes real instead of guide bias.
5. **Rana extraction** (verify held records first): first
   scissor-grip signature; proves grammar beyond strikes/tackles.
