# Board + Benchmark — denominators, proof that moves each item, rescore criteria

M-Endorphin phase 4, lane D. State at main `34813d8` (AGENT_COMMS.md,
README board header): **board 23/42 = 55%**, **Endorphin Wrestling
benchmark last scored 6/35 vs floor 28/35** (docs/phase2/benchmark/
ENDORPHIN_BENCHMARK.md). Percentages move only on proof; every limit
below is a job with the proof that closes it (owner 17:08 CST).

Note for coordinator landing: README/ROADMAP board *tables* still show
the phase-1 counts (11/42) under the updated 23/42 header — job B-0:
replace tables with the denominators below so no agent reports stale
numbers. Acceptance: README + ROADMAP tables match AGENT_COMMS board.

## 1. Board denominators and what proof moves each row this phase

| Row | Now | Proof that moves it (this phase) |
|---|---|---|
| Vendor pulled, license intact | 4/4 | Done. ToriLLE also vendored. New pulls (GB-1/HFF-1/UFC-1) land with license record or they don't count. |
| Vendor running | 3/4 | The 4th project launched + used, run log landed. Coordinator confirms which of the four is uncounted before claiming (do not guess); likely route: ReEndorphin + real Endorphin LE on Windows, or PhySim/Phoria in Godot — whichever lacks run proof. |
| Vendor video-proven | 3/4 | Checked video of the 4th project moving (behaviour/ragdoll/grab visible), landed in proof/. Same identification job as above. |
| Design docs | 5/5 | Done; phase-4 docs (this set) land on main to stay true. |
| Held-material inventory | 1/1 | Done; update inventory when GB-1/HFF-1/UFC-1/EU-2 land. |
| Retail/commercial wired | 0/4 | Per system (GTA/Euphoria, WWE 2K, HFF, real Endorphin): plugged in + video-proven. WWE 2K guide already drives playable3d spear — coordinator ruling needed on whether that counts as "wired" or full-system wiring is the bar; record ruling in AGENT_COMMS, then count. Euphoria route: EU-1 port proof. HFF route: HFF-1 grab proof. Endorphin route: E-1 catalogue + behaviour records driving playable3d. |
| Exports proven | 2/2 | Done (BVH+GLB parse-verified). Variation bake-out extends, doesn't recount. |
| Core systems | 4/6 | Remaining two (two-hand grabs, sells per phase-1 definition — coordinator confirms current pair): grab lift/throw video; behaviour-layer sell set video (writhe/clutch/protect/get-up race). |
| Named moves prototyped | 1/8 | Each family: base-exact both models + tracking-error band + side-by-side eye-check video. Spear counted. Next families per anim lanes; variation proof (spear from dive/springboard/rope walk) strengthens spear, does not inflate move count. |
| Game adapters | 0/4 | Per adapter (Bannon, XXXSL, GTA mod, WWE mod): guide/launch records consumed in that game + video in that game, HUD/labelled controls intact. |

Total check: 4+3+3+5+1+0+2+4+1+0 = 23; denominators 4+4+4+5+1+4+2+6+8+4
= 42. New phase-4 rows proposed (coordinator adds with denominators,
never silently): variation families proven / eligible families;
rope systems (walk, springboard, dive-physics) / 3; Toribash joint
layer wired / 22 controllables; OpenDMS behaviours wired / 20
(currently 9 wired, 6 partial, 5 vendored-only).

## 2. Benchmark rescore criteria (honest: criteria now, score on proof)

Last scored 6/35 (spot variety 1, readability 2, reaction variety 1,
prop/arena 0, unpredictability 1, selling 1, pacing 0; scale 0–5/row,
floor 4/row live = 28/35). Since scoring, playable3d landed (3D ring,
broadcast camera, base-exact spear4 + rev938, dive placeholder, HUD) —
that is candidate evidence, **not** a rescore. Rescore job B-1: one
scoring pass over current proof video(s), eye-checked, each row scored
against the criteria below with timestamped evidence per point gained.
No row moves on design docs, code existence, or unviewed video.

Per-row criteria for points above current:
- **Spot variety (1→):** 2 = second named family base-exact on video
  or first height/prop spot (simulated dive/rope variation counts when
  V1–V4 proof lands); 3 = three+ families incl. one prop spot
  (chair/table/ladder as physics bodies); 4 = dive/prop/multi-body/
  finisher-from-nowhere set live; 5 = variation space beyond authored
  videos (any-move-from-launch sets).
- **Readability (2→):** 3 = contrast set on video (spear vs shoulder
  block vs clothesline, same entry, silhouette-named) + second family
  passes silhouette; 4 = every proven family passes, identity-joint
  error in band logged; 5 = variations read as their move from
  rope/springboard/dive launches.
- **Reaction variety (1→):** 2 = same move 5 runs, visibly different
  reactions, drivers labelled from sim values; 3 = brace/stumble/
  catch/recover set wired + shown; 4 = reaction spectrum across
  families/zones; 5 = counter/chain reactions live.
- **Prop/arena (0→):** 1 = ropes as physics (deflect/snap-back,
  springboard or rope-walk proof V2/V3); 2 = apron/turnbuckle zones +
  one prop body; 3 = chair/table/ladder stand/climb/break set;
  4 = prop-as-platform entries in live spots; 5 = arena variants.
- **Unpredictability (1→):** 2 = five-repeat variation set per move
  (entry speed/angle/fatigue/weight spread measured); 3 = whiff/
  stumble/brace/grab/recover behaviours live + one counter; 4 = chain
  + happy-accident outcomes unscripted; 5 = Rube-Goldberg sequences
  emergent in match play.
- **Selling (1→):** 2 = writhe/clutch/protect set on video; 3 =
  damage/fatigue-scaled get-up race; 4 = sell carries across exchanges
  (state persists, late-match sells bigger); 5 = sell variety across
  families/zones at video level live.
- **Pacing (0→):** 1 = two chained spots (reaction → follow-up);
  2 = 3-spot escalating sequence; 3 = setup/anticipation phases +
  combat AI sequencing; 4 = full match flow live; 5 = escalation +
  variation across a match without repeats reading canned.

Rescore acceptance: updated ENDORPHIN_BENCHMARK.md with per-row
evidence timestamps, old score struck not erased, board rows updated
in same landing, AGENT_COMMS post. Until B-1 runs, every report says
"benchmark last scored 6/35, rescore job B-1 queued with criteria" —
and B-1 is scheduled work, not a note.

## 3. Ranked jobs from this lane (why in this order)

1. **B-0 board table sync** — cheapest, kills stale-number reports.
2. **V1 simulated dive** (DYNAMIC_VARIATION_SYSTEM §2) — replaces the
   one scripted flight; moves spot variety + prop/arena evidence.
3. **V2/V3 rope walk + springboard** — named variation space; prop row
   leaves 0.
4. **V4/V5 spear variation set** — first any-move-from-launch proof;
   readability/unpredictability evidence.
5. **B-1 benchmark rescore** — after V1–V4 evidence exists, score once,
   honestly, with timestamps.
6. **Fetch jobs GB-1 / HFF-1 / UFC-1 / EU-2** in parallel — grip and
   transition quality for catch/counter layer; held-check first.
