<!-- Lane K, phase 2 weapons/props. Coordinator: append to VISION.md
     in mhvnsnt/M-Endorphin as-is, after the 11:29 arena addition. -->

## Owner detail — weapons/props: table break, all 2K weapons, ladders, table setup/fire, chair setup (2026-12-15 11:44 CST)

Owner direction, in substance, verbatim in meaning:

> Get the code and systems for how tables break, all the weapons
> from WWE 2K, ladder climbing and jumping off ladders, setting up
> tables, knocking tables down, breaking them, setting them on
> fire, and how chairs sit up and get knocked down. You cannot set
> up chairs in the game itself — we figure out a way anyway.

### What this means for M-Endorphin

- **Weapons/props is a named system under the arena track**
  (`docs/WEAPONS_PROPS_SYSTEM.md`, detail under Lane J
  `ARENA_SYSTEM.md` §4.3–4.6): every weapon and prop is a real
  physics object with a state machine — held, swung, thrown, set
  up, knocked down, broken, burning — not a move trigger and not
  scenery. A table is set up, stood on, knocked down, broken
  through, set on fire; a ladder is climbed rung by rung and
  jumped off; a chair sits up, gets knocked down, gets picked
  back up. Physics decides whether the spot works; a setup
  landing exactly as planned stays the rare Rube Goldberg miracle
  (11:26 standard).
- **All weapons from WWE 2K, from held data first:** the held
  crosswalk's 59-entry weapons list (`K2K_*` file-given ids, 57/59
  exact Havok-mapped in the decoded 170-file set) plus 69
  PropConfigs with grip/hit slots is the base catalogue seed.
  File-given names only; unknown stays unknown; missing is a
  named fetch job, never an invented name or a hand-tooled swing
  (10:19 standard — swing IK from held weapon-move data).
- **How tables break comes from the actual files:** break
  settings 749 records / 259 props are held; decoding their
  threshold semantics replaces every [TUNE] break number. Held
  physics-body counts per prop (table 13 bodies, kendo stick 15,
  ladder 4 / 12 ft ladder 12) seed the fracture/debris model.
  Until the decode lands, no break threshold is quoted as retail.
- **Fire is specced honestly:** thumbtacks are held and mapped
  (`9426_Thumbtack`, `9431_Thumbtacks_Pouch`); fire props exist
  by file-given name (`0139_Fire_Extinguisher`,
  `3003_Seth_Rollins_Flamethrower`, `4003_Torch`,
  `6011_Fire_Stick`) but are unmapped and no held flaming-table
  state was found. Ignition, burn duration, damage and
  extinguishing are therefore a [TUNE]-labelled system with a
  ranked fetch job behind it — built, but never passed off as
  extracted retail behaviour.
- **Chair setup: beyond-base, by owner order.** Chairs cannot be
  set up in the game itself — we figure out a way anyway. The
  chair becomes a real physics prop with a setup state machine:
  carried folded, unfolded and set up standing, stepped up on as
  a platform, knocked down, picked back up — stability, weight
  and hit behaviour defined in every state. This is the 11:29
  order of work in action: base chair exact first (grab/swing/
  throw/dent from held data), then break the source game's limit
  on top of it, labelled beyond-base with its own board row.
- **Proof standard, unchanged:** movement/physics claims are
  video, never still frames, checked by eye, conditions stated,
  per prop family. Percentages move only on proof, denominators
  stated on every row; beyond-base rows never inflate base.
