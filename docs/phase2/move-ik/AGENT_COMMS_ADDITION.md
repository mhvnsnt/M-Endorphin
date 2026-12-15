<!-- Ready to append to AGENT_COMMS.md in mhvnsnt/M-Endorphin. Append as-is.
     Lane G, phase 2 move-ik. Extends 11:19 stiffness + 11:22 spear verdict. -->

## Owner move-IK expansion: IK is the identity of the move (2026-12-15 11:24 CST)

Owner direction, in substance, verbatim in meaning:

> In the proof dive the arms go back and down to the sides — that is a
> SHOULDER BLOCK, not a spear. IK is per-move; it is the identity of the
> move: shoulder block, spear, clothesline, hurricanrana, dragonrana,
> running moves, diving moves, Swantons, 450 splashes, springboards,
> rope physics, apron maneuvers, different positions and zoning.
> Everything needed is in the standing source list (Endorphin
> behaviours, WWE 2K move/IK data, UFC including Pride-era systems,
> GTA/FiveM physics/mechanics). Not just bailing: wrestling, fighting,
> combat, Endorphin-style, playable like a game, dynamic.

### What this changes

- **Per-move IK signature is now a named, catalogued system**
  (`docs/MOVE_IK_CATALOGUE.md`, Lane G): every move carries its own
  arm/hand targets and paths, head/spine line, leg scissor/tuck,
  contact points, paired alignment, zoning window, entry states,
  stiffness profile through phases (Lane E spectrum: stiff-authored /
  dynamic-active / ragdoll), and interrupt/counter windows. Two moves
  with the same entry and different IK signatures are different moves —
  spear vs shoulder block is the proof case: same sprint dive, arms
  forked forward and wrapping = spear; arms back/down at the sides =
  shoulder block. A proof that gets the signature wrong has shown the
  wrong move, however good the physics underneath it is.
- **Rope, springboard, apron and zoning are systems, not scenery**
  (`docs/ROPE_ZONING_SYSTEMS.md` addition to MOVE_CREATION_SYSTEM.md):
  rope elasticity/rebound, springboard launch off rope tension with
  foot-placement IK, apron-edge balance, turnbuckle zones, and a
  positioning layer (relative position/facing/height/ring zone) that
  gates move availability and adapts IK, built on held 2K positioning
  data (`J_Opponent`, CharacterPositionerData) plus UFC clinch/ground
  positions.
- **Catalogue honesty rule:** each signature states its source-data
  status — documented from held data, or awaiting source extraction
  (ranked fetch job). No invented IK numbers are presented as retail
  data; tuning ranges are labelled tuning ranges. File-given names
  only; unknown motions stay hash-identified until watched.
- **Standing source list unchanged and permanent:** WWE 2K, FiveM,
  GTA 5 (GTA 6 class benchmark), UFC (UFC 6 class, incl. Pride-era
  systems), Endorphin, Euphoria, Human Fall Flat, Gang Beasts,
  MDickie/Wrestling Empire, other top ragdoll-combat/movement games.
  Every "pull more" means more from all of them until 100% of
  everything from everything is in and wired. Owner never repeats
  the titles.
- **Scope restated:** not just bailing — wrestling, fighting, combat,
  Endorphin-style, playable like a game, dynamic throughout.
- **Next proof (after vendor/run):** spear-wrap-IK vs shoulder-block
  contrast video first (same entry, different IK signature), then one
  diving move (Swanton/450), one springboard/rope interaction —
  `docs/PROOF_ORDER.md` spec. Percentages move only on checked video,
  denominators stated.
