<!-- Lane J, phase 2 arena. Coordinator: land as
     docs/COMBAT_AI_TRACK.md in mhvnsnt/M-Endorphin, cross-reference
     ARENA_SYSTEM.md, REACTION_SYSTEM.md (Lane I),
     MOVE_IK_CATALOGUE.md + ROPE_ZONING_SYSTEMS.md (Lane G),
     UFC_LAYER.md, DYNAMIC_MOVE_LAYER.md. -->

# Combat AI Track — match study, spots, improvisation

Date: 2026-12-15 (owner expansion 11:29 CST, Lane J)

Owner direction: study real wrestling matches — footage and
structure — so the AI understands combat and dynamic setups, the
things WWE 2K26, UFC 6, GTA 5 and FiveM are each too limited to do
alone. This track is how that study happens legitimately, what it
produces, and how the AI uses it. It builds on the base, in the
owner's order: bases 100% first (move guides, behaviours, arena
physics), then beyond-base combination. An AI improvising spots on
top of unproven physics is theatre; the same AI on proven bodies,
props and reactions is the game.

## 1. Why each source game alone is too limited (the gap this fills)

- **WWE 2K26:** deepest move bank and targeting held (14,999 records,
  `J_Opponent` alignment) — but canned paired clips, scripted
  reactions, props as move triggers, AI that picks moves from a
  list by range/health. It cannot invent a spot or recover when one
  goes wrong, because nothing in it is actually simulated.
- **UFC-class:** clinch/ground transition logic, denial windows,
  stamina/damage modulation — but a fenced, rules-bound, two-body
  sport with no props, no ropes-as-platforms, no spectacle spots.
- **GTA 5 / FiveM:** bail grammar, ragdoll handoff, open-world prop
  chaos — but no wrestling grammar: no grapple positioning, no
  paired alignment, no spot structure, melee is strike-and-fall.
- **Endorphin / Euphoria:** behaviour truth (brace, stagger, grab,
  recover, self-preservation) — but no match brain: behaviours react,
  they do not plan a sequence or set up a table.
- **Human Fall Flat / Gang Beasts / MDickie:** grabbing, floppy
  struggle, leverage grappling — but no targeting depth, no move
  identity, no match structure.

Combination target: 2K targeting + UFC transitions + GTA bail +
Euphoria behaviours + HFF grabs + arena props (ARENA_SYSTEM.md),
driven by an AI that reads position/momentum/props and thinks in
setups and sequences the way wrestlers do. That combination is the
beyond-base layer; every ingredient still lands base-exact first.

## 2. Match study method (legit sources only)

Study means analysis that produces data the AI can use — taxonomy,
timings, decision patterns — never ripped footage or assets in the
repo. Legit routes:

1. **Public footage analysis:** publicly posted match footage
   watched and annotated by agents/owner (timestamps, spot
   descriptions in our own words, structure notes). No downloading
   or redistributing copyrighted footage into repos; notes and
   derived timings only, sources cited by match/event/date.
2. **Published research/writing:** match-structure analysis,
   wrestling psychology writing, coaching material, published
   interviews on calling spots/improvising — cited research notes,
   same standard as Lane F S8–S12 notes.
3. **Held move bank as sequence evidence:** the 14,999-record bank
   and converted clips show what transitions retail authors expect
   (entry states, paired alignment, sell families); sequence
   patterns mined from held data are [HELD]/[EXTRACT], checked side
   by side, file-given names only.
4. **Owner identification:** unknown motions/spots shown to the
   owner on video for labelling (standing rule) — his read of a
   match is a primary source, logged in VERBATIM_LOG.md.
5. **Other standing sources:** UFC/Pride bout structure (clinch/
   ground escalation), GTA/FiveM emergent-chaos patterns, HFF/Gang
   Beasts cooperative/competitive prop use — research-labelled.

Study output per match: a **match card** — structure phases (§3),
spot list with setup/execution/payoff, improvisation moments (what
went wrong, how they recovered), prop usage, near-fall/escalation
timing. Cards are data files in repo (our annotations), counted on
the board (§6).

## 3. Spot / sequence taxonomy

Vocabulary the AI plans in. Each entry: definition, setup
requirements (positions, zones, props, states), execution guide(s),
payoff, failure/recovery branches.

- **Match phases:** feeling-out / lock-up exchanges → control
  segment → comeback → escalation (bigger moves, props enter) →
  near-fall sequence → finish; hope spots, cut-offs, heat segments.
  Phase drives AI risk appetite and move selection depth.
- **Spot types:** strike exchange, grapple chain, whip/rebound
  sequence, corner sequence, apron sequence, dive-to-floor,
  prop setup (table/chair/ladder placed — setup is itself a spot
  with vulnerability), prop payoff, platform entry (chair step-up,
  ladder dive — ARENA_SYSTEM §6), springboard sequence, submission
  chain (UFC graph), double-team / multi-body, counter chain,
  missed-move self-damage, recovery scramble.
- **Sequence grammar:** setup → tease → denial/counter → payoff or
  escalation; every spot declares entry states, zoning window
  (Lane G §5), stiffness profile, reaction family (Lane I), and at
  least one honest failure branch. A spot with no failure branch is
  a canned clip wearing a taxonomy label — rejected.
- **Improvisation patterns:** prop knocked away mid-setup → substitute
  prop or abandon to strike exchange; opponent recovers early →
  cut-off; platform tips → ride-down into different move; third
  party interferes → target switch. Catalogued from match cards,
  each pattern a decision rule with conditions, not a script.

## 4. AI combat understanding layers

1. **Perception:** bodies (position, facing, velocity, stiffness
   state, fatigue/damage, grip state), zones (Lane G), props
   (part, state, platform/break data — ARENA_SYSTEM §2 schema),
   phase and crowd/momentum state. Same state the physics uses;
   no omniscient health-bar cheating, reaction windows human-scale
   [TUNE, owner-judged on video].
2. **Positioning:** spacing, angle, ring generalship (cut off the
   ring, corner pressure, rope proximity for breaks/rebounds),
   apron/floor risk reads. UFC cage-pressure analogue on ropes/
   corner zoning.
3. **Setup recognition:** reads opponent + environment as spot
   opportunities: opponent draped on ropes, table already set,
   chair nearby and opponent down = platform entry available;
   recognises opponent's setup too (table being set up = interrupt
   window). Recognition uses the taxonomy's setup requirements
   matched against live state — the same zoning/availability math
   the player HUD uses.
4. **Planning:** short-horizon sequence planner over taxonomy:
   pick spot by phase, advantage, stamina, prop state; chain
   setup→payoff; commit with timing windows; replan on interrupt.
   Plans are intentions fed to the dynamic move layer (guides +
   physics), never guaranteed outcomes — the Rube Goldberg standard
   applies to AI spots exactly as to player spots.
5. **Execution:** drives bodies through the same inputs/guides a
   player uses (momentum, grabs, IK signatures, stiffness control).
   No AI-only animation, no teleport alignment, no reaction
   shortcuts. Difficulty = perception speed, plan depth, timing
   precision, risk appetite — not stat inflation.
6. **Reaction chaining:** when hit/countered, AI answers through
   Lane I reaction system + behaviour layer (brace, catch,
   scramble, rope-grab), then replans from the resulting state —
   chains emerge (counter → scramble → clinch → takedown) instead
   of resetting to neutral.
7. **Improvisation:** failure-branch selection under time pressure:
   substitute, escalate, abandon, or sell and recover; multi-body
   target switching; prop substitution. This layer is the
   beyond-base claim and is proven as such (§7), never asserted
   from design.

## 5. How combination goes beyond each game (worked examples)

- **Chair-to-springboard spot, AI-built:** AI drags chair ringside
  during control segment (prop setup spot), later whips opponent
  to ropes, steps up chair → springboard clothesline; opponent
  ducks (reaction), AI lands, catch/brace recovery, scramble to
  clinch (UFC graph), takedown denied, rope break. No single source
  game can produce that chain: 2K has the clothesline guide, GTA
  the bail/recovery, Euphoria the brace, HFF the chair handling,
  UFC the clinch denial, arena system the chair/rope physics,
  match study the decision to set the chair up early.
- **Table tease/denial:** AI sets table, teases powerbomb through
  it, opponent counters to apron, both balance-fight on apron edge,
  loser falls through table by physics, not by trigger.
- **Six-sided rebound chain:** whip into angled side, rebound line
  neither wrestler planned, improvised spear off the angle —
  geometry creates the spot, AI recognises it live.

## 6. Board rows (denominators stated, seeded 2026-12-15)

Headline = video-proven / denominator (Lane F rules). All seed 0%.

| Row | Denominator (100% =) | Held | Decoded/studied | Wired | Video-proven |
|---|---|---|---|---|---|
| Match cards (study) | prov. 20 cards across eras/styles (singles, tag, hardcore/prop, lucha, strong-style, UFC/Pride bout) | 0 | 0 | n/a | 0 |
| Spot taxonomy | prov. 14 spot types (§3) with setup/failure branches | design only | 0 | 0 | 0 |
| AI layers | 7 layers (§4) | 0 | design only | 0 | 0 |
| Improvisation patterns | prov. 8 patterns (§3) | 0 | 0 | 0 | 0 |
| AI spot proofs | prov. 6 proof scenarios (§7) | 0 | 0 | 0 | 0 |

Provisional denominators finalise as study catalogue lands; changes
logged, never quietly edited. AI rows are beyond-base: they never
count toward source-completeness base percentages, and AI proof
requires the underlying base systems (guides, behaviours, props)
already video-proven — otherwise the proof proves nothing.

## 7. Proof specs (video, checked by eye, conditions stated)

1. AI vs AI, 3 matches same pairing: visibly different sequences,
   phase structure readable, no identical spot order.
2. AI builds a prop spot (sets table/chair), payoff attempted;
   second run opponent interrupts setup, AI improvises substitute.
3. Player disrupts AI spot mid-execution (knocks chair away);
   AI recovers through behaviours and replans, no freeze/reset.
4. AI recognises player setup (table placed) and counters/teases
   denial instead of walking into it blindly.
5. Multi-body: AI target-switch on interference; double-team spot
   attempted, one run clean, one run broken up.
6. Difficulty contrast: same scenario, low vs high AI — difference
   is timing/plan depth visible on video, not speed/stat cheats.

Each proof logs: phase, spot attempted, drivers, failure branch
taken, outcome — so unpredictability is auditable, and unexplained
difference is a bug (Lane I rule).
