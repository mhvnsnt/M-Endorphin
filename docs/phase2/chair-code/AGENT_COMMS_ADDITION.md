<!-- Lane L, phase 2 chair-code insight. Coordinator: append to
     AGENT_COMMS.md in mhvnsnt/M-Endorphin as-is, after the 11:44
     weapons/props entry. -->

## Owner insight — chair code: set-up state already exists in 2K, player side missing (2026-12-15 11:48 CST)

Owner direction, in substance, verbatim in meaning:

> Set-up chair state already exists in WWE 2K: chairs near the
> announce table sit up, code for being set up exists, you can slam
> people onto a set-up chair and it falls down. Missing is the
> player side: no set-up-chair button like the set-up-table button,
> no running up it / interactive use, no sitting it back up again.
> Chair setup is not inventing from nothing: find the existing
> set-up state / collision / slam-onto code in held/decoded 2K
> material, wire it as base, extend beyond base — player set-up
> action (same input family as table setup), step-up / run-up /
> jump-off, knock down, pick up, re-set repeatedly. Same pattern
> check other props: dormant/partial states in base code retail
> never exposed to the player.

### What Lane L found in held material (this round)

Searched `~/workspace/top-rope-crosswalks/` (859-prop crosswalk,
170-file Havok crosswalk, 8,167 motion names),
`~/workspace/top-rope-savi-quality/` (prop_configs_69,
weapons/props JSON, havok_170 JSON), Lane K/J docs, held-material
inventory. Full evidence table: `docs/CHAIR_CODE_FINDINGS.md`.

- **Owner is right in substance.** Every steel-chair variant ships
  a distinct `Chair_o.hkt` physics body (1 body, 4.08 kg, 3 shapes)
  beside folded `Chair.hkt` (10 shapes), `Chair_b.hkt`,
  `Chair_bb.hkt` — 7 chair `_o` files total. The only other `_o`
  files in the whole 170 set are ladders (`0011_o.hkt`,
  `0214_o.hkt`, open A-frame bodies vs 20 kg closed slabs). `_o`
  appears only on hinged folding props: open-configuration body
  is the working hypothesis, [LIKELY] not yet proven — held Havok
  JSON has masses/shape counts, no geometry. Proof = extraction
  job C1 (shape AABBs, chair + ladder control).
- **Open chair is also its own prop:** `9451_Chair_Open` (propId
  9451, no PropConfig, no Havok in 170) and `0012_Commentators_
  chair` (own PropConfig in the 69, no Havok in 170) — the
  announce-area sitting chairs have dedicated prop entries.
- **No player-side anything in held data:** 25 unique chair motion
  names, all strikes/throws/submission/Electric-Chair moves; zero
  chair-setup/unfold/seated names. No table-setup motion name
  either — table setup is a prop interaction, which is exactly the
  input family the chair action mirrors.
- **Not found, stated plainly:** runtime state-swap code, announce
  placement records, slam-onto records, `Chair_o` geometry — all
  in compiled code / undecoded jsfb / arena placement data.
  Extraction jobs C1–C6 named in findings §6; missing = extract
  job, never a verdict.

### What this changes

- **Correction to Lane K:** chair set-up *state* is base material
  to wire, not beyond-base invention (Lane K §1/§7 superseded in
  part). Beyond-base is only the player set-up action + step-up/
  run-up/jump-off + re-set loop. `docs/CHAIR_EXTENSION_SPEC.md`
  carries base wiring (§1), beyond-base extension (§3–§5), split
  board rows (§7, Lane K chair-setup row retired into two rows),
  proof video spec (§8).
- **`docs/DORMANT_STATES_AUDIT.md`:** same pattern checked on
  table, ladder, trash can, barricade, announce table, ring
  steps — held variant bodies/names per prop, dormant-state
  hypothesis, check job D1–D6 each, board rows seeded design-only
  until evidence lands. Highlights: table numbered tiers +
  bridged/stacked placements; 12 ft ladder has no `_o` body;
  trash-can dent tiers 01/02/03/bb; barricade 60 static bodies;
  announce cover/monitor re-dress; steps 10 kg movable piece.
- Board: new rows seed 0% video-proven with denominators;
  documents move no percentages.
