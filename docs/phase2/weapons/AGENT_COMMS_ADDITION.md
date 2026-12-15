<!-- Lane K, phase 2 weapons/props. Coordinator: append to AGENT_COMMS.md
     in mhvnsnt/M-Endorphin as-is, after the 11:29 arena entry. -->

## Owner detail — weapons/props: table break, all 2K weapons, ladders, table setup/fire, chair setup (2026-12-15 11:44 CST)

Owner direction, in substance, verbatim in meaning:

> Get the code and systems for how tables break, all the weapons
> from WWE 2K, ladder climbing and jumping off ladders, setting up
> tables, knocking tables down, breaking them, setting them on
> fire, and how chairs sit up and get knocked down. You cannot set
> up chairs in the game itself — we figure out a way anyway.

### What this changes / adds

- **`docs/WEAPONS_PROPS_SYSTEM.md` (Lane K):** the arena track's
  weapons/props detail under Lane J `ARENA_SYSTEM.md` §4.3–4.6.
  Per-weapon/prop state machines (held, swung, thrown, set up,
  knocked down, broken, burning) for table, chair, ladder, kendo
  stick/bat, sledgehammer, trash can, stop sign, barbed wire bat,
  thumbtacks and fire; weapon hit physics (mass, swing momentum,
  contact damage / stiffness effect on the receiver); board rows
  with denominators per prop family; video proof spec per family.
- **Weapon list from held data first, file-given names only:** the
  held crosswalk (`~/workspace/top-rope-crosswalks/
  prop_to_physics_body.csv`, 859 props) carries a 59-entry weapons
  list (`in_weapons_59`, `K2K_*` ids). 57/59 are exact Havok-mapped
  in the decoded 170-file set; 2 are not (`0003_Ringbell`,
  `0072_Knuckle_duster`). 69 PropConfigs with grip/hit slots
  [HELD]. Nothing on the list is invented; anything not in held
  data is a named fetch job, not a name we made up.
- **Thumbtacks are held, fire is partial — stated plainly:**
  `9426_Thumbtack` (K2K_THUMBTACK) and `9431_Thumbtacks_Pouch`
  (K2K_THUMBTACKS_POUCH) are in the 59 and Havok-mapped. Fire
  props exist in the 859 by file-given name — `0139_Fire_
  Extinguisher`, `3003_Seth_Rollins_Flamethrower`, `4003_Torch`,
  `6011_Fire_Stick` — but none is in the weapons 59 and none is
  Havok-mapped in the 170 set. No held "flaming table" prop/state
  was found in the crosswalk. So table fire (ignition source, burn
  duration, damage, extinguishing) is specced as a system with
  every number [TUNE] until a source lands (fetch job W6), never
  quoted as retail behaviour.
- **Break thresholds stay honest:** break settings 749 records /
  259 props are held [HELD count], threshold semantics unproven
  until decoded (Lane J A3 / Lane K W2). Every break number in the
  system doc is [TUNE] until that extraction replaces it. Held
  body counts are exact and cited per prop (e.g. `0005_table`
  13 physics bodies, `4112_Kendo_Stick` 15, `0011_Ladder` 4,
  `0161_Ladder_12ft` 12) — those are the fracture/debris seed.
- **Chair setup is a named beyond-base feature:** the owner notes
  chairs cannot be set up in the game itself; we build it anyway —
  chair as a real physics prop with a full setup state machine
  (carried folded → unfold/set up standing → step-up platform →
  knocked down → picked back up), stability/weight/hit behaviour
  per state. Labelled beyond-base, own board row, never inflates
  base percentages (11:29 order of work). The base chair (grab,
  swing, throw, dent/break from held `Chair.hkt` variants) stays
  base-exact underneath it.
- **Ladder climb + jump-off:** rung IK targets, balance/support-
  polygon tipping, dive entries from ladder top into destination
  move guides — entry height/speed from actual physics, no
  teleport-to-top, no canned dive (Lane J §4.5/§6 generalised).
- **Standing source list unchanged:** WWE 2K, FiveM, GTA 5 (GTA 6
  class benchmark), UFC (UFC 6 class, incl. Pride-era), Endorphin,
  Euphoria, Human Fall Flat, Gang Beasts, MDickie/Wrestling
  Empire, other top ragdoll-combat / ragdoll-movement games. Held
  first, fetch the rest, legit routes only.

### Lane K deliverables this round

`WEAPONS_PROPS_SYSTEM.md`, `FETCH_JOBS_ADDITION.md`,
`VISION_ADDITION.md`, `VERBATIM_LOG_ADDITION.md`, this entry —
staged in `~/workspace/m-endorphin-phase2/weapons/` for coordinator
integration into mhvnsnt/M-Endorphin main. No board percentage
moves on this round: weapons/props rows seed at 0 video-proven
with denominators stated.
