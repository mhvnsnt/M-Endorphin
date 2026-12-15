<!-- Lane J, phase 2 arena. Coordinator: append to VISION.md in
     mhvnsnt/M-Endorphin as-is, after the 11:26 reaction addition. -->

## Owner expansion — arena system, verbatim log, combat AI, order of work (2026-12-15 11:29 CST)

Owner direction, in substance, verbatim in meaning:

> Everything I say and everything said back in this thread goes into
> the repo verbatim, same session, nothing untracked, appended every
> round. The arena is a build track of its own: create-an-arena
> parts, building arenas, arena physics; rope physics and climbing
> ropes; the ring switchable between six-sided and four-sided;
> turnbuckle physics; weapon physics; breakable tables; climbable
> ladders; chairs set up and knocked down. The environment is
> physics props: run toward a chair, step up on it, jump off it into
> a move; jump off the chair into a springboard off the rope. Set up
> anything, Endorphin-style — an unpredictable wrestling match. And
> study real wrestling matches — footage and structure — so the AI
> understands combat and dynamic setups, the things WWE 2K26, UFC 6,
> GTA 5 and FiveM are each too limited to do alone. Order of work:
> get the bases in 100% from everything first, then break the limits
> of those games by adding, improving and combining.

### What this means for M-Endorphin

- **Verbatim log is law.** `docs/VERBATIM_LOG.md` carries the whole
  Endorphin / M-Endorphin thread: owner statements and agent replies,
  dated, appended every round, same session. Where the exact words
  survive in repo files they are quoted verbatim and labelled so;
  where only a summarized record survives, the entry is labelled
  substance-summary. Quotes are never fabricated to fill a gap.
  Nothing untracked, nothing unsaid, the owner never repeats himself.
- **Arena system is a named build track** (`docs/ARENA_SYSTEM.md`):
  create-an-arena parts catalogue + arena builder; arena physics;
  rope physics with climbable ropes; ring switchable six-sided /
  four-sided; turnbuckle physics; weapon physics; breakable tables;
  climbable ladders; chairs that set up, knock down, and serve as
  platforms. Held first: the decoded 2K arena/rope/mat Havok data
  already in hand (mat 50 kg slider ±0.08 m friction 1.75, posts
  ±2.118 m, 12 ropes / 12 turnbuckles, rope capsule r=0.099 m × 5.8 m
  friction 0 restitution 0.3984, rope heights
  0.4531 / 0.9031 / 1.3531 m, 859 props with 86 exact Havok mappings,
  69 PropConfigs with grip/hit slots, break settings 749 records /
  259 props). What is not held is a named fetch job, never a
  stopping point and never invented numbers passed off as retail.
- **Environment as physics props, props as platforms.** A chair is
  not scenery and not a move trigger: it is a rigid body with mass,
  friction and a seat you can stand on. Run at it, step up, jump off
  into a move — or jump off it into a springboard off the rope. The
  same for tables (stand, break through), ladders (climb, tip,
  bridge), weapons (grab, swing, throw, bend/break), turnbuckles
  and ropes (climb, perch, launch). Set up anything, Endorphin-style:
  the spot is built by the player/AI out of real objects, then
  physics decides whether it works. A setup landing exactly as
  planned stays the rare Rube Goldberg miracle (11:26 standard).
- **Match study / combat AI is a named track**
  (`docs/COMBAT_AI_TRACK.md`): study real wrestling match footage
  and structure — spots, sequences, escalation, improvisation when a
  spot goes wrong — so the AI understands combat as setups and
  reactions, not as a move list. The point is combination beyond
  each source game's limits: WWE 2K26's targeting and move bank,
  UFC-class clinch/ground logic, GTA/FiveM bail and ragdoll grammar,
  Endorphin/Euphoria behaviours, Human Fall Flat grabbing — none of
  them alone can improvise a dynamic spot; together, driven by an
  AI that reads position, props and momentum, they can.
- **Standing source list, unchanged and permanent:** WWE 2K, FiveM,
  GTA 5 (GTA 6 class benchmark), UFC (UFC 6 class benchmark, incl.
  Pride-era), Endorphin, Euphoria, Human Fall Flat, Gang Beasts,
  MDickie / Wrestling Empire, other top ragdoll-combat /
  ragdoll-movement games. Every "pull more" means more from ALL of
  them until 100% of everything from everything is in and wired.
  GTA 6 / UFC 6 class is a feel benchmark only; their internals are
  not held and not claimed.
- **Proof standard, unchanged:** movement/physics/animation claims
  are video, never still frames, checked by eye, conditions stated.
  Percentages move only on proof, denominators stated on every row.

### Order of work — owner terms (binding on every lane)

1. **Bases in 100% first.** Everything from everything: each standing
   source brought to 100% on its stated denominator (held → decoded
   → wired → video-proven, source completeness board rules), base-
   exact against the actual files, checked side by side. No lane
   skips the base to build its own version of a thing a source game
   already does — that is the from-scratch rewrite the 10:10
   correction struck.
2. **Then break their limits.** Only on top of the proven base:
   adding what no source game has (prop-as-platform move entries,
   six-sided dynamic ring, chair-to-springboard chains), improving
   what they do canned (dynamic reactions, interruptible moves,
   stiffness spectrum), and combining systems across games
   (2K targeting + UFC transitions + GTA bail + Euphoria behaviours
   + HFF grabs + arena props in one live spot). Beyond-base work is
   labelled beyond-base; it never masquerades as base, and it never
   replaces a base item that is still missing — a missing base item
   is a fetch job that outranks the beyond-base idea built on it.
3. **Percentages proof only.** A base counts toward 100% when it is
   wired and video-proven, not when it is downloaded, planned or
   described. Beyond-base features get their own board rows with
   their own denominators; they do not inflate base percentages.
