<!-- Lane J, phase 2 arena. Coordinator: append to AGENT_COMMS.md in
     mhvnsnt/M-Endorphin as-is, after the 11:26 reaction entry. -->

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

### What this changes / adds

- **`docs/VERBATIM_LOG.md` (Lane J):** the thread record, owner +
  agent, dated 09:55–11:29 CST Dec 15 2026 and appendable every
  round. Verbatim where repo files carry the exact words,
  substance-summary labelled where only a summarized record exists —
  never fabricated quotes. Every lane appends its round the same
  session; the coordinator lands it on main with the work it records.
- **`docs/ARENA_SYSTEM.md` (Lane J):** named build track.
  Create-an-arena parts catalogue + builder; per-prop physics
  (ropes climbable, turnbuckles, weapons, breakable tables with
  break thresholds [TUNE] until source data, ladders climbable,
  chairs set up / knocked down / stepped on); six-sided ⇄
  four-sided ring switch (geometry + rope layout); prop-as-platform
  move entries (chair step-up dive, chair-to-springboard). Held
  material cited exact: decoded 2K Havok arena/rope/mat (mat 50 kg
  slider ±0.08 m, friction 1.75; posts ±2.118 m; 12 ropes / 12
  turnbuckles; rope capsule r=0.099 m × 5.8 m, friction 0,
  restitution 0.3984; rope rig 25 bones 0.208 m apart; heights
  0.4531 / 0.9031 / 1.3531 m; broken-rope droop measured; props 859
  with 86 exact Havok-mapped / 773 unmapped; 69 PropConfigs with
  grip/hit slots; break settings 749 records / 259 props). Rope
  stiffness/damping/tension are NOT in held data — [TUNE] until the
  Lane G R1 extraction lands; nobody quotes tune values as retail.
- **`docs/COMBAT_AI_TRACK.md` (Lane J):** match-study method from
  legit sources (public footage analysis, published match-structure
  research, held move bank as sequence evidence), spot/sequence
  taxonomy, AI layers (positioning, setup recognition,
  improvisation, reaction chaining), how the combination goes beyond
  WWE 2K26 / UFC-class / GTA 5 / FiveM each alone, proof specs.
- **Order of work, owner terms, now in VISION + ROADMAP:** bases in
  100% from everything first, base-exact, checked side by side;
  then break those games' limits by adding / improving / combining,
  labelled beyond-base with its own board rows. Percentages proof
  only, video for movement/physics, denominators stated.
- **Standing source list unchanged:** WWE 2K, FiveM, GTA 5 (GTA 6
  class benchmark), UFC (UFC 6 class, incl. Pride-era), Endorphin,
  Euphoria, Human Fall Flat, Gang Beasts, MDickie / Wrestling
  Empire, other top ragdoll-combat / ragdoll-movement games. Held
  first, fetch the rest, legit routes only.

### Lane J deliverables this round

`VERBATIM_LOG.md`, `ARENA_SYSTEM.md`, `COMBAT_AI_TRACK.md`,
`VISION_ADDITION.md`, `ROADMAP_ADDITION.md`, this entry — staged in
`~/workspace/m-endorphin-phase2/arena/` for coordinator integration
into mhvnsnt/M-Endorphin main. No board percentage moves on this
round: arena/AI rows seed at 0 video-proven with denominators stated.
