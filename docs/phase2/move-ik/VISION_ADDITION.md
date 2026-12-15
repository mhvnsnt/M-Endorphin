<!-- Ready to append to VISION.md in mhvnsnt/M-Endorphin. Append as-is.
     Lane G, phase 2 move-ik. -->

## Owner addition — per-move IK identity, ropes, zoning (2026-12-15 11:24 CST)

Owner direction, in substance, verbatim in meaning:

> In the proof dive the arms go back and down to the sides — that is a
> SHOULDER BLOCK, not a spear. IK is per-move; it is the identity of
> the move: shoulder block, spear, clothesline, hurricanrana,
> dragonrana, running moves, diving moves, Swantons, 450 splashes,
> springboards, rope physics, apron maneuvers, different positions
> and zoning. Everything needed is in the standing source list.
> Not just bailing: wrestling, fighting, combat, Endorphin-style,
> playable like a game, dynamic.

### What this means for M-Endorphin

- **IK signature = move identity.** What makes a spear a spear is not
  the sprint or the dive; it is the arms forking forward and wrapping
  around the opponent up toward the head, head driven in beside the
  torso, legs driving through. Arms back/down at the sides on the
  same dive is a shoulder block — a different move with a different
  signature, different contacts, different counters. Every move in
  the catalogue (`docs/MOVE_IK_CATALOGUE.md`) therefore declares its
  full signature: arm/hand targets and paths, head/spine line, leg
  scissor/tuck, contact points, paired alignment, zoning window
  (distance/angle/height, ring zone), entry states
  (running/diving/springboard/grounded/clinch), stiffness profile
  through phases, interrupt/counter windows.
- **Signatures come from real data, never invention.** Held WWE 2K
  move bank first (14,999 CAMMoveData records, ~32k converted clips,
  exact `J_Opponent` paired alignment, contact timing — inventory
  Lane E), then the rest of the standing source list: FiveM, GTA 5
  (GTA 6 class benchmark), UFC (UFC 6 class, incl. Pride-era systems:
  clinch, ground positions, soccer-kick/stomp-era positioning where
  rules allow), Endorphin behaviours, Euphoria, Human Fall Flat,
  Gang Beasts, MDickie/Wrestling Empire, other top ragdoll-combat/
  movement games. A signature not yet extracted from source is
  marked awaiting extraction with a ranked fetch job; tuning ranges
  are labelled as tuning ranges, never dressed as retail numbers.
- **Ropes, apron, turnbuckle and zoning are gameplay systems.**
  Rope elasticity and rebound timing, springboard launch off rope
  tension with foot-placement IK, apron-edge balance, and a
  positioning layer that decides which moves are available and how
  their IK adapts by relative position, facing, height and ring zone
  (centre / ropes / apron / turnbuckle / outside) — design in
  `docs/ROPE_ZONING_SYSTEMS.md`, built on held decoded Havok rope
  data and 2K positioning data, gaps named as fetch jobs.
- **Playable combat, not a bail toy.** Bailing is one verb. The
  system is wrestling, fighting and combat, Endorphin-style: live
  physics bodies following real IK guides, stiffness sliding
  stiff-authored ↔ dynamic-active ↔ ragdoll (11:19 spectrum),
  whiff/stumble/brace/grab/recover behaviours (11:22), interruptible
  and counterable at every phase, playable like a game.
- **Proof standard.** Checked labelled video, never still frames:
  first the spear-wrap vs shoulder-block contrast (same entry,
  different signature — the identity test), then a diving move
  (Swanton/450), then a springboard/rope interaction. Percentages
  move only on that proof, denominators stated.
