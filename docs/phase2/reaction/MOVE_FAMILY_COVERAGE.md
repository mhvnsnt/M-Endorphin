<!-- Lane I, phase 2 reaction. Coordinator: land as
     docs/MOVE_FAMILY_COVERAGE.md in mhvnsnt/M-Endorphin; fold the board
     table into docs/ROADMAP.md / SOURCE_COMPLETENESS_BOARD.md.
     Extends MOVE_IK_CATALOGUE.md (per-move signatures) to per-family
     coverage; reaction outcomes per REACTION_SYSTEM.md. -->

# Move Family Coverage — every move type, IK signature, source state, denominator

Date: 2026-12-15 (owner expansion 11:26 CST, Lane I)
Repo home when landed: `mhvnsnt/M-Endorphin` `docs/MOVE_FAMILY_COVERAGE.md`

Owner direction: **all grapple moves, lock-up IK, grounded moves
(stomp, elbow drop), every move type** — IK/targeting from the
standing source list games, dynamic not canned, reactions computed
per `REACTION_SYSTEM.md`. This file is the family-level board.
Per-move signatures live in `MOVE_IK_CATALOGUE.md`; this file says
which families exist, what their shared IK signature is, where
their source data stands, and what 100% means for each.

## How counting works (binding, same as source completeness board)

- **Unit = one catalogued guide item**: a named move/position/
  behaviour in the family, file-given name where a file gives one,
  with IK signature + reaction profile extracted as a dynamic-move
  guide. No catalogue entry, no count.
- **Pipeline:** held → decoded (guide extracted) → wired →
  video-proven. Headline % = video-proven / denominator.
  Percentages move only on proof, denominators stated every line.
- **Denominator per family** is defined below. Where the held bank
  has not yet been tagged by family, the denominator is marked
  **(prov.)** = the catalogue shape listed here; the first job for
  that family is the record-search/tagging pass over the 14,999
  CAMMoveData records (8,526 named) + 8,321 library rows that fixes
  the real denominator. When it lands, (prov.) comes off and the
  change is logged, never quietly edited.
- **Status tags:** [HELD] documented from held data · [EXTRACT]
  source in held bank, per-move IK not yet extracted · [FETCH]
  named fetch job from standing sources · [TUNE] tuning, not
  retail data.
- Held base every family draws on [HELD]: 14,999 records, 9,837
  unique converted clips (ANIMATION_BANK_COUNT.md), `J_Opponent`
  paired alignment (976 p-track / 679 offset-baked / 33 neither),
  hand rule (arm IK within 5 cm), foot rule (toe <3 cm, <0.15 m/s),
  174-joint rig, decoded ring/rope/mat, 451 role clips
  (idle/walk/jog/run/get-ups/sells/stumbles/tie-ups/rope lean/pin).

## Board (seeded 2026-12-15, honest state)

| # | Family | Denominator (100% =) | Held | Decoded guides | Wired | Video-proven | Headline |
|---|---|---|---|---|---|---|---|
| 1 | Lock-up / grapple | Prov.: catalogued lock-up positions + grapple entries from bank tagging pass | Bank + tie-up role clips [HELD] | 0 | 0 | 0 | **0%** |
| 2 | Grounded (stomp, elbow drop + family) | Prov.: grounded strike/hold catalogue from tagging pass | Bank [HELD]; UFC ground positions design [HELD doc] | 0 | 0 | 0 | **0%** |
| 3 | Running | Prov.: running-move catalogue; seeded entries: spear, clothesline, shoulder block, running knee/dropkick, pounce, bulldog, suicide dive | Bank + locomotion role clips [HELD] | 0 (signatures catalogued, guides not extracted) | 0 | 0 (spear proof failed arm-IK standard 11:22) | **0%** |
| 4 | Diving | Prov.: diving catalogue; seeded: Swanton, 450, moonsault, diving clothesline/elbow, missile dropkick, dragonrana | Bank [HELD] | 0 | 0 | 0 | **0%** |
| 5 | Springboard | Prov.: springboard entry + destination catalogue | Rope geometry [HELD]; rope stiffness [TUNE]/[FETCH] | 0 | 0 | 0 | **0%** |
| 6 | Apron | Prov.: apron manoeuvre catalogue | Arena/rope geometry [HELD] (arena GLB sync job on record) | 0 | 0 | 0 | **0%** |
| 7 | Clinch / ground (UFC) | Prov. 8 UFC systems (source board) + position-graph nodes | XXXSL BJJ + 2K grapple/submission clips [HELD]; no EA UFC material | Design catalogue only | 0 | 0 | **0%** |
| 8 | Submissions | Prov.: submission catalogue from tagging pass (2K submissions + UFC staged submissions) | Bank [HELD] | 0 | 0 | 0 | **0%** |
| 9 | Striking | Prov.: strike catalogue (punches, kicks, knees, elbows, chops) from tagging pass | Bank + Tekken strike reference [HELD, secondary] | 0 | 0 | 0 | **0%** |

Reading it plainly: source material for every family is held deep
in the 2K bank except UFC-retail and the GTA/FiveM/HFF/Gang
Beasts/MDickie behaviour layers, which are named fetch jobs.
Decoded guides, wiring and video proof are at zero across the
board — that is the work, family by family, spear/clothesline
first.

## 1. Lock-up / grapple

- **IK signature (family):** collar-and-elbow (one hand collar/neck
  side, one hand elbow/forearm, head position fighting for inside
  line), waistlock (arms around waist, hands clasped, hips close,
  head to side), front headlock, wrist control, two-hand
  positioning (HFF grab layer: differential pull = orientation
  control). Grips are breakable constraints with force limits;
  lock-up is a stiffness contest — both bodies dynamic-active,
  gripped chains stiffen (§3A grip driver), advantage = stiffness
  + position advantage, never a paired-animation lock.
- **Reaction outcomes:** grip tear/slip, dead-weight drop,
  struggle weight-shift against carrier balance, shove-off to
  stumble, duck-under to waistlock, arm-drag exit, rope-break
  grab. Lock-up reactions feed every grapple entry: suplex/DDT/
  carry families start from the actual grip state reached.
- **Source state:** tie-up role clips [HELD in anim26_20_roles];
  grapple records/clips [EXTRACT] from bank; HFF two-hand grab
  [FETCH, ownership check]; FiveM paired-anim/attach plumbing
  [FETCH S2]; MDickie contact+leverage grappling [FETCH S7].
- **Denominator:** (prov.) lock-up positions (collar-and-elbow,
  waistlock front/back, front headlock, wrist control, clinch
  tie-ups shared with §7) + grapple entries catalogued by the
  tagging pass. 100% = each position/entry guide-extracted, wired,
  shown in proof with at least one grip-tear and one chain exit.

## 2. Grounded — stomp, elbow drop and family

- **IK signature (family):** attacker standing/kneeling/mounted
  over a grounded receiver; **stomp**: boot target = named body
  part (chest, head-side, limb, hand), leg drive line vertical,
  arms counter-balance, support foot planted beside receiver;
  **elbow drop**: jump/fall line over receiver torso, elbow point
  target, body rotates to side landing, off-arm posts; family
  includes mounted punches, ground knees, leg-drop, senton-class
  grounded variants, ground holds/pins. Receiver signature:
  grounded sell — clutch, roll-away, guard-up (knees/arms),
  catch-the-boot, kip-up escape when fresh.
- **Reaction outcomes:** grounded receiver has no brace/stumble —
  outcome set truncates to absorb/clutch, roll-away (timing window
  vs. attacker commitment), guard block (damage reduced, attacker
  bounce), catch (boot/elbow caught → leg lock / scramble entry),
  crumple-to-limp, get-up race after. Attacker whiff (receiver
  rolled) = self-impact sell on mat, honest and punishable.
- **Source state:** grounded records in bank [EXTRACT] (e.g.
  mounted punches, belly stomp motions exist in linkage names —
  verify by tagging pass, file-given names only); UFC ground
  positions/GnP design [HELD doc, UFC_LAYER]; XXXSL BJJ ground
  [HELD feeder].
- **Denominator:** (prov.) grounded catalogue from tagging pass,
  seeded stomp + elbow drop first (owner-named). 100% = each
  grounded move guide + receiver grounded-reaction set proven,
  including one roll-away whiff and one catch counter.

## 3. Running

- **IK signature (family):** momentum is the weapon; signature =
  entry posture + arm line at contact (catalogue §1 contrast:
  spear wrap forked forward / shoulder block arms back-down /
  clothesline arm extended level). Family: spear, clothesline +
  Clothesline From Hell, shoulder block, running knee, running
  dropkick, pounce, running bulldog, suicide dive (through
  ropes). Locomotion guides [HELD role clips]; speed bands and
  turning cost per MOVE_CREATION §1.1.
- **Reaction outcomes:** full REACTION_SYSTEM spectrum; running
  family is the reference case (clothesline §3 there).
- **Source state:** [EXTRACT] bank; GTA bail/tackle behaviour
  [FETCH S3]; FiveM tackle-into-ragdoll resources [FETCH S2].
- **Denominator:** (prov.) running catalogue from tagging pass.
  First proofs: spear (next-proof spec) + clothesline reaction
  set. 100% = each running move proven clean + glancing + whiff.

## 4. Diving

- **IK signature (family):** bail grammar — trajectory committed,
  shape controlled (tuck/spread rotation, arm line = identity:
  Swanton back-first, 450 front-first 1¼ flips, moonsault
  backflip front landing, diving clothesline arm bar, missile
  dropkick both feet, dragonrana leg-scissor catch). Height zones:
  top rope / apron / stage / sprint jump.
- **Reaction outcomes:** receiver roll-away, knees-up reversal,
  standing catch → powerbomb, crushed sell; attacker missed-dive
  self-damage ragdoll. Rotation misjudge logged as the shape
  actually shown (catalogue rule 1).
- **Source state:** [EXTRACT] bank aerial family; GTA bail
  [FETCH S3].
- **Denominator:** (prov.) diving catalogue from tagging pass,
  seeded entries in board. 100% = each proven hit + roll-away
  miss from stated height.

## 5. Springboard

- **IK signature (family):** entry system, catalogue §6: feet
  plant on rope (foot-IK on rope line), knee load + rope
  deflection timing = launch, hand rope grip optional; destination
  move signature takes over in flight (clothesline, rana, splash,
  spear with wrap preserved, dropkick).
- **Reaction outcomes:** rope shake breaks foot plant (honest
  slip/crotch/fall), receiver steps out of zone, mid-flight
  catch, destination reaction per REACTION_SYSTEM.
- **Source state:** rope geometry [HELD: capsule r=0.099 m,
  heights 0.4531/0.9031/1.3531 m]; rope stiffness/tension not in
  held data files — [TUNE] + [FETCH] compiled-behaviour job;
  springboard clips [EXTRACT].
- **Denominator:** (prov.) springboard entry + each destination
  pairing catalogued. 100% = entry proven (load/launch/slip) +
  each destination proven off it.

## 6. Apron

- **IK signature (family):** catalogue §7: edge awareness, hand
  rope/post balance anchor, feet on apron strip, destination
  signature in flight/contact; apron grapples (suplex/DDT on
  edge) start from lock-up grips in the apron zone.
- **Reaction outcomes:** stumble truncates to floor fall, knock
  off apron, catch dive, drag back inside; zone decides endings
  (REACTION_SYSTEM run H).
- **Source state:** arena/rope geometry [HELD]; arena2k26.glb
  missing in Bannon-game sync job on record; apron clips
  [EXTRACT].
- **Denominator:** (prov.) apron catalogue from tagging pass.
  100% = each apron manoeuvre proven incl. one floor-fall outcome.

## 7. Clinch / ground (UFC)

- **IK signature (family):** position graph is the game
  (UFC_LAYER): clinch (single/double collar, over-under, body
  lock — head position, hip line, hand locks), takedown entries
  vs. sprawl, ground nodes guard/half/side/mount/back with leg
  hooks and hand fighting, transitions as stiffness contests with
  denial windows (early/late/completed).
- **Reaction outcomes:** denial, sprawl stuff, grip-fight
  scramble, knockdown grading, gassed-vs-fresh movement change;
  Pride-era clinch knees/soccer-kick-class positions included in
  catalogue shape.
- **Source state:** no EA UFC retail material held — [FETCH] via
  legit routes (held XXXSL BJJ + 2K grapple/submission guides
  first, GrappleMap/BJJGraph, published docs, licence-checked
  mocap, S4). UFC 6 class = benchmark only.
- **Denominator:** (prov.) 8 UFC systems (source board) with
  position nodes enumerated by S4 catalogue job. 100% = each
  system wired + proven (denial early/late/completed, chain
  denied mid-way, gassed vs. fresh).

## 8. Submissions

- **IK signature (family):** staged submission: entry grip →
  position lock (leg scissor, arm isolation, neck crank lines) →
  leverage ramp; defender hand-fight targets, stack/roll escapes,
  rope-break grab. Submission pressure = sustained grip/constraint
  force vs. defender stiffness/fatigue ceiling; tap = threshold
  crossing, logged.
- **Reaction outcomes:** escape by stack, roll-through, grip tear,
  rope break, dead-weight, tap; attacker overcommit → reversal
  into pin/grounded family.
- **Source state:** 2K submission records/clips [EXTRACT]; UFC
  staged submissions [FETCH S4]; XXXSL BJJ [HELD feeder].
- **Denominator:** (prov.) submission catalogue from tagging pass.
  100% = each submission proven finished at advantage + escaped
  without it (UFC_LAYER proof standard).

## 9. Striking

- **IK signature (family):** strike line + recovery line per
  strike (jab/cross/hook/uppercut, chop, elbow, knee, front/
  round/super kick, enzuigiri-class): hip rotation, guard hand
  stays home, chin tuck, weight transfer foot plant. Identity =
  limb path + target height, same law as spear vs. shoulder
  block.
- **Reaction outcomes:** head snap, stagger, knockdown grading by
  impulse/fatigue, block/check (forearm/shin), catch-the-kick →
  grapple entry, duck/slip counter window. Tekken hit-reaction
  reference secondary [HELD material, not on standing list].
- **Source state:** strike records [EXTRACT] bank; UFC
  hit-reaction/knockdown grading [FETCH S4]; GTA melee reactions
  [FETCH S3].
- **Denominator:** (prov.) strike catalogue from tagging pass.
  100% = each strike proven clean + blocked + whiff-counter.

## Ranked next steps (count-moving)

1. **Tagging pass over 14,999 records / 8,321 library rows** by
   family (file-given names only; TBD/empty stay unknown) — fixes
   every (prov.) denominator above in one job. Held data, no fetch.
2. **Clothesline reaction proof** (REACTION_SYSTEM §5) + spear
   next-proof — first non-zero headline in running family.
3. **Lock-up + grounded guide extraction** (owner-named stomp/
   elbow drop; tie-up role clips already held) — families 1–2
   decoded counts move.
4. **S2/S3/S4 fetch jobs** (FiveM, GTA/Euphoria, UFC legit
   sources) — behaviour layers for reactions, clinch/ground
   denominators fixed.
5. **Springboard/apron rope-stiffness job** — unblocks families
   5–6 wiring.
