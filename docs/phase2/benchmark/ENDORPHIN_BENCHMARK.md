<!-- Lane M, phase 2 benchmark. Coordinator: land as docs/ENDORPHIN_BENCHMARK.md
     in mhvnsnt/M-Endorphin. Companion: ANY_MOVE_SYSTEM.md, HOW_ENDORPHIN_WORKS.md. -->

# Endorphin Wrestling Benchmark — the floor

Date: 2026-12-15 (owner benchmark 11:58 CST, Lane M)
Repo home when landed: `mhvnsnt/M-Endorphin` `docs/ENDORPHIN_BENCHMARK.md`

## 0. The floor, stated

**M-Endorphin must be at least at the level of the Endorphin Wrestling
videos, plus everything else the owner has said.** That is a floor,
not a ceiling and not the whole target: the standing source list
(WWE 2K, FiveM, GTA 5 / GTA 6 class, UFC / UFC 6 class incl.
Pride-era, Endorphin, Euphoria, Human Fall Flat, Gang Beasts,
MDickie/Wrestling Empire, other top ragdoll-combat/movement games),
the dynamic-move layer, per-move IK identity, dynamic reactions,
arena/props, weapons and combat AI all sit **on top of** this floor.
Clearing the benchmark while missing those is not done; missing the
benchmark while having those is also not done.

Owner basis, stated honestly (11:58 CST): he has **only watched
Endorphin Wrestling videos** and does not know the internals. The
benchmark is therefore what the videos show a viewer — any move and
its variations made to happen, spots built out of bodies and props,
reactions that sell — not Endorphin's file formats or UI.
`HOW_ENDORPHIN_WORKS.md` explains the internals in plain language and
maps them to the playable equivalent; the owner never needs the
internals to judge the result. He judges video, same as always.

Two honesty rules for this document:

1. **The videos are authored, not played.** Endorphin Wrestling
   creators posed characters, scheduled behaviour events on a
   timeline, re-ran the simulation until the spot worked, and edited
   the best takes into music compilations. M-Endorphin must reach
   that on-screen level **live, under player/AI control, first try,
   no re-take**. Matching the videos live is harder than matching
   them authored; the checklist scores the on-screen result only,
   and says so per row.
2. **No fabricated specifics.** Video characteristics below come
   from the public record cited in §4 and from the held Learning
   Edition material. Where a characteristic is a general observation
   of the genre rather than a sourced fact, it is labelled
   [OBSERVED-GENRE]. Scores against our proof are from the lane
   reports named in §2, not from memory.

## 1. What the benchmark actually looks like

Endorphin Wrestling is a long-running fan-video genre (YouTube,
roughly 2007 onward, still nostalgically referenced) in which
creators used NaturalMotion's Endorphin — a Dynamic Motion Synthesis
stunt-simulation tool — to stage wrestling spots with simple
mannequin wrestlers in modelled rings/arenas, edited into highlight
compilations, usually set to rock/metal music [1][2][3]. Recurring
public-record characteristics:

- **Spot compilations, not matches.** Videos are packages of spots —
  dives, ladder/table/chair spots, scaffold/platform drops, aerial
  suplexes and powerbombs, finishers hit "outta nowhere" (RKO is the
  canonical example in titles/keywords) — cut together as highlights
  rather than full match flow [1][2].
- **Community-built arenas and props.** Creators modelled/shared
  rings, ladders, tables, chairs, barricades and Hell in a Cell
  structures; credits in descriptions name who built each prop, and
  forums existed to share objects and scenes [2][3]. The prop is
  part of the spot, not decoration.
- **Any move, staged.** Because the creator directs behaviours
  (tackle, grab, fall, get up and the rest of the behaviour set)
  rather than picking from a move list, the videos show moves and
  variations no wrestling game of the era shipped: extreme heights,
  multi-body piles, weapon/platform combinations [1][2]. This is
  the owner's 11:58 point exactly: *any move and variations possible
  by getting the IK right, the way Endorphin lets you make them do
  any move.*
- **Physics sells it.** Bodies fold, flip, crumple and writhe from
  the simulation, not from sell clips; the same setup re-run does
  not land identically. The jank is also real and part of the
  genre's look — stiff mannequins, occasional contortions — and the
  benchmark does **not** require reproducing the jank. Floor =
  capability and readability, not the defects [OBSERVED-GENRE, 1].

## 2. Our current proof, honestly (the scoring basis)

Only two proof artefacts exist to score against. Everything else is
design documents, which score 0 on video rows by the standing rule
(percentages move only on proof).

- **Phase-1 spear** (`proof/chimera-spear.mp4`, 22.3 s, 960×540,
  4 labelled runs: clean, fast/high, glancing, interrupted duck).
  Placeholder guide poses, not real mocap IK. Owner verdicts:
  "pretty close" (11:19), then arm IK wrong — arms back/down during
  entry reads as a **shoulder block, not a spear** (11:24 identity
  law); post-impact push-up catch is fine and wanted. Source:
  `docs/VERBATIM_LOG.md` 11:19/11:22/11:24 entries.
- **Lane D guide spear** (`guide/proof/guide-move.mp4`, 9.47 s,
  side-by-side source skeleton vs physics body). First real guide:
  held WWE 2K26 motion 938 "Spear opp on Apron" pair extracted to
  guide JSON (contact measured t=0.417 s, head within 5.3 cm of
  defender chest at closest approach), physics body driven from
  guide targets only. Run A clean: physics contact at exactly
  t=0.417 s, mean tracking error attacker 5.7 cm / defender 5.2 cm,
  peak deviation 18.7 cm at impact (physics pushing off-guide, by
  design). Run B interrupted: defender sidesteps +0.65 m, contact
  goes glancing, different outcome from the same guide. Honest
  limits from the report: one segment, spear contact+sell+reset
  (defender doubles over, stays on feet — apron context, no
  takedown to mat), no grab constraint yet, no ropes/apron geometry,
  defender sell guide-biased not pure behaviour, skeleton/capsule
  rendering. Source: `guide/GUIDE_REPORT.md`.

Roadmap board context (verified Dec 15): named moves prototyped
1/8, core systems proven 4/6, retail/commercial systems wired 0/4,
overall 11/42 = 26%. The benchmark rows below are a separate,
viewer-facing board; they do not replace the roadmap board.

## 3. Comparison checklist

Scoring per row: **0** absent, **1** exists in one proof artefact,
**2** repeatable in one family, **3** across families/zones,
**4** Endorphin-Wrestling-video level live, **5** beyond (live +
dynamic variation the authored videos could not do). "Good" = 4.
Every row states its board denominator; counts move only on video.

### 3.1 Spot variety

- **What good looks like:** a viewer sees many different spot
  shapes — running strikes, dives from height, ladder/table/chair
  spots, multi-body spots, finishers from nowhere — each built from
  position + props + momentum, not selected from a list [1][2].
- **Us now: 1/5.** One spot shape proven (spear entry/contact),
  twice (placeholder, then real guide). Named moves 1/8 on the
  roadmap board; no dive, no prop spot, no multi-body spot on video.
- **Gap:** seven named moves unproven; no height/prop/multi-body
  spot exists in the sim at all.
- **Closing job:** bulk-extract the other 20 local spear/
  clothesline clips (Lane D next step 1), then clothesline → Swanton
  → RKO per roadmap order; first prop spot only after arena props
  are physics bodies (Lane J), not before.
- **Board row:** spot families video-proven **1 / 8** named moves;
  prop spots **0 / 4** (table, ladder, chair, platform/scaffold).

### 3.2 Move readability

- **What good looks like:** silhouette test — a viewer names the
  move from body shape alone, mid-motion, no caption. In the videos
  this is why finishers read even on mannequins: the IK signature
  (wrap, scissor, flip direction, arm line) is unmistakable
  [OBSERVED-GENRE].
- **Us now: 2/5.** Phase-1 spear **failed** this row (read as
  shoulder block — owner verdict, the founding example of the
  identity law). Lane D guide spear **passes** for one segment:
  side-by-side sheet reads sprint crouch → head/shoulder into
  midsection, arms forked around defender during contact, defender
  doubles over, both recover standing; checked by eye in the report.
- **Gap:** readability proven for exactly one segment of one move,
  in skeleton rendering, guide-biased. No contrast pair on video
  (spear vs shoulder block vs clothesline from the same entry —
  Lane G `PROOF_ORDER.md` first proof, not yet run).
- **Closing job:** Lane G contrast proof (three signatures, same
  entry, labelled by signature shown); then per-move readability
  check attached to every catalogue entry as it is extracted.
- **Board row:** moves passing silhouette test on video **1 / 8**
  named; contrast sets proven **0 / 1** (block/spear/clothesline).

### 3.3 Reaction variety

- **What good looks like:** the receiver's answer differs with
  contact, momentum and position — fold, flip, spin, stagger,
  brace, crumple — because it is simulated, and no two takes sell
  identically [OBSERVED-GENRE; mechanism in HOW_ENDORPHIN_WORKS].
- **Us now: 1/5.** Two reaction shapes on video total: phase-1
  defender responses across 4 runs (placeholder-driven) and Lane D
  defender double-over (clean) vs glancing sidestep outcome
  (interrupted). Lane I reaction system is design-complete,
  0% video-proven by its own statement (outcomes 0/9, reference
  runs 0/7).
- **Gap:** no computed reaction spectrum; defender sell is still
  guide-biased, not behaviour-driven; no brace/stumble/catch/
  recover set on video.
- **Closing job:** Lane I proof spec — same clothesline 5+ runs,
  visibly different reactions, drivers labelled from sim values;
  behaviour layer (brace/protect/stagger/get-up) wired under the
  guide so the sell is computed, not followed.
- **Board row:** reaction outcomes video-proven **1 / 9** (fold/
  double-over only, guide-biased — counted generously, flagged);
  clothesline reference runs **0 / 7**.

### 3.4 Prop / arena use

- **What good looks like:** ring, ropes, apron, turnbuckles,
  ladders, tables, chairs, cell/scaffold structures are physical:
  climbed, stood on, broken through, fallen from; the spot is
  built out of them [2][3].
- **Us now: 0/5.** No arena geometry in either proof video (flat
  ground, skeleton bodies). Held data is deep — decoded 2K arena/
  rope/mat Havok values, 859 props, break settings (Lane J) — but
  held is not wired and not video-proven.
- **Gap:** everything: ropes as physics, apron/turnbuckle zones,
  prop bodies, breakage, prop-as-platform entries.
- **Closing job:** Lane J arena system + Lane G rope/zoning:
  rope capsule physics on held geometry first (springboard load/
  launch proof), then chair/table/ladder as rigid bodies with
  stand/break proof, six/four-sided switch after base ring works.
- **Board row:** arena systems video-proven **0 / 6** (ropes,
  apron, turnbuckle, table, ladder, chair); prop-as-platform
  entries **0 / 3** (chair step-up, table stand, ladder climb).

### 3.5 Unpredictability

- **What good looks like:** the spot can go wrong in ways nobody
  scripted — whiff, slip, mistimed catch, body landing wrong — and
  a perfect setup landing exactly as planned is rare. In authored
  videos this shows as kept-in happy accidents and re-take
  variation; live, it is the 11:26 Rube Goldberg standard
  [OBSERVED-GENRE + owner law].
- **Us now: 1/5.** Real but tiny: Lane D Run B (sidestep →
  glancing contact, peak deviation 11.9 cm vs 18.7 cm clean) and
  phase-1 interrupted duck prove interruption changes outcome.
  No whiff/stumble/brace/grab/recover behaviour set, no counter,
  no chain, no five-repeat variation test yet.
- **Gap:** unpredictability currently comes from one scripted
  offset, not from live behaviours + player/AI steering.
- **Closing job:** five-repeat variation test on the motion-938
  guide (entry speed/angle/fatigue/weight — Lane D next step 4);
  behaviour set wired (whiff, stumble, brace, grab, recover);
  one counter and one chain on video.
- **Board row:** interrupt/counter/chain proofs **1 / 3**
  (interrupt only); five-repeat variation sets **0 / 1** per move
  (denominator grows per move proven).

### 3.6 Selling

- **What good looks like:** impact reads in the whole body — head
  snap, chain collapse, writhe, slow get-up scaled by damage —
  and stays sold after landing instead of resetting to idle
  [OBSERVED-GENRE].
- **Us now: 1/5.** Lane D defender doubles over and recovers
  standing by ~3.5 s following the guide; phase-1 post-impact
  catch/push-up is the right self-preservation shape (owner:
  keep it, make it richer). No writhe, no clutch, no damage-scaled
  get-up, no down sell; consciousness/fatigue scaling is design
  only (§3A ceiling, Lane I).
- **Gap:** selling ends when the guide ends; nothing carries
  damage state into the next exchange.
- **Closing job:** behaviour-layer sells (writhe/clutch/protect/
  get-up race) from held role clips (anim26_20_roles, 451 clips)
  + Endorphin behaviour catalogue; fatigue/damage ceiling wired so
  the same hit sells bigger late.
- **Board row:** sell behaviours video-proven **1 / 6** (double-
  over fold; writhe, clutch, protect, down-sell, get-up race open).

### 3.7 Pacing

- **What good looks like:** spots breathe — setup, anticipation,
  impact, sell, recovery, next setup — and escalation across a
  sequence (bigger height, more bodies, weapons) instead of
  constant maximum. Authored videos get this from editing and
  music; live, it must come from match structure and combat AI
  [1][OBSERVED-GENRE].
- **Us now: 0/5.** Single-segment proofs only (22.3 s placeholder
  runs; 9.47 s guide segment). No sequence of two chained spots,
  no setup/anticipation phase, no AI, no match structure on video.
- **Gap:** everything above one move.
- **Closing job:** chain proof first (reaction → follow-up, Lane I
  §4), then combat-AI spot taxonomy/sequencing (Lane J
  COMBAT_AI_TRACK) driving a 3-spot escalating sequence on video.
- **Board row:** chained-spot sequences video-proven **0 / 1**
  (first 3-spot sequence); escalation sets **0 / 1**.

### 3.8 Summary score

| Row | Score /5 | Board count |
|---|---|---|
| Spot variety | 1 | 1/8 named moves; 0/4 prop spots |
| Move readability | 2 | 1/8 silhouette; 0/1 contrast set |
| Reaction variety | 1 | 1/9 outcomes; 0/7 clothesline runs |
| Prop / arena use | 0 | 0/6 arena systems |
| Unpredictability | 1 | 1/3 interrupt/counter/chain |
| Selling | 1 | 1/6 sell behaviours |
| Pacing | 0 | 0/1 chained sequence |
| **Benchmark total** | **6 / 35** | floor = 28/35 (4 per row, live) |

Plain reading: we have proven the **mechanism** the benchmark rests
on — a real mocap IK guide driving a live physics body that can be
pushed off-guide and interrupted — for one segment of one move.
We have not proven the **show**: variety, props, selling depth,
pacing. 6/35 is the honest floor distance; it moves only on video.

## 4. Sources

1. Endorphin Wrestling video packages (spot compilations, RKO
   "outta nowhere", ladder/table spots, community-site history):
   https://www.youtube.com/watch?v=HhzL3erpY0w ;
   https://www.youtube.com/watch?v=HOfBP0cbJ8c
2. Hardcore Xtra Endorphin Wrestling (community-modelled barricade/
   ladder/tables/chairs/ring/Hell in a Cell credits, spot montage):
   https://www.youtube.com/watch?v=kL6liipIlEU
3. Community forums for sharing objects/scenes:
   https://www.youtube.com/watch?v=BhuWoWYQYTE ;
   https://www.youtube.com/watch?v=z7YFDcSYJfI
4. Held material: Endorphin Learning Edition 2.7.1 local tree
   (`~/workspace/endorphin/ENDORPHIN_ACCESS.md`; Behaviours 64 `.nmb`
   modules, Behaviour Scenes incl. Tackle/Balance/Stagger/Catch
   fall/Writhe) — proprietary installer stays local, never in repo.
5. Our proof: `guide/GUIDE_REPORT.md` (Lane D), VERBATIM_LOG
   11:19–11:24 entries (phase-1 spear + owner verdicts),
   `docs/ROADMAP.md` board (11/42 = 26%).

## 5. Ranked next steps (benchmark order)

1. **Contrast proof (block/spear/clothesline, same entry).**
   Cheapest readability jump: proves identity law on video, closes
   the founding defect. Why first: every later row assumes moves
   read correctly.
2. **Bulk guide extraction (20 local spear/clothesline clips) +
   five-repeat variation test.** Turns one segment into a library
   and unpredictability from scripted offset into measured spread.
3. **Behaviour layer under the guide (brace/stumble/protect/
   writhe/get-up).** Moves reaction variety and selling together;
   without it every sell stays guide-biased.
4. **Rope physics + springboard proof on held geometry.** First
   arena row to leave 0; unlocks springboard/apron families.
5. **Clothesline reaction set (Lane I 5+ runs).** The reaction
   reference case; also the second named move.
6. **Prop bodies (chair/table/ladder) + first prop spot.** Spot
   variety's missing half; chair step-up entry is the owner's
   named example.
7. **Chained 3-spot sequence with escalation.** Pacing row; only
   meaningful once 1–6 give it material to sequence.
