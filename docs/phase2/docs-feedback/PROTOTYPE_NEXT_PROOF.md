<!-- Prepared spec for the next prototype proof. Coordinator: land in
     mhvnsnt/M-Endorphin (suggested docs/PROTOTYPE_NEXT_PROOF.md or fold
     into ROADMAP) when the vendor/run lane lands. -->

# Prototype next proof — spear with labelled stiffness states

Date prepared: 2026-12-15 (Lane E, phase 2 docs-feedback)
Trigger: owner feedback on spear proof, 2026-12-15 11:19 CST —
"pretty close", needs more mechanics/systems/physics from WWE 2K,
FiveM, GTA 5, UFC-class mainly + ragdoll-combat/movement games;
stiff-and-dynamic and ragdoll-and-dynamic sliding (stiffness
spectrum, DYNAMIC_MOVE_LAYER §3A).
Runs **after** the vendor/run lane lands (four projects staged/run,
owner go-ahead given Dec 15 11:18 CST). This spec does not block that
lane and is not blocked by fetch jobs S2–S12; it uses held material
first (2K spear guide data where extraction is ready, otherwise the
existing prototype guide, labelled as placeholder until real 2K mocap
IK targets replace it — no hand-tooled moves standard unchanged).

## The proof, in one line

The **same spear**, three runs, with the stiffness state **visible and
labelled on screen from the actual simulation values**: stiff drive
through contact, dynamic give on a glancing hit, full ragdoll bail on
miss/knockout. Video, checked by eye before sending, conditions
stated. Movement proof is never still frames.

## Runs (minimum set)

1. **STIFF-AUTHORED — clean spear, drive through contact.**
   Fresh attacker, full run-up, centred contact. Attacker
   spine/hips/legs/neck in stiff-authored range (guide-follow
   strength `s` 0.85–1.00) from contact through drive; defender
   impact-drops dynamic-active → ragdoll sell. Must read as the
   retail spear shape, alive in detail, feet grounded, no clipping,
   no grip teleport.
2. **DYNAMIC-ACTIVE — glancing hit, visible give.**
   Same setup, entry angle/offset deliberately off-centre (state the
   offset). Contact bends the attacker's line: shoulder/spine dent
   into dynamic-active (`s` 0.35–0.84), defender spins/staggers
   instead of folding, both recover stiffness as balance returns.
   The give must be visible without reading the labels — labels
   confirm what the eye already sees.
3. **RAGDOLL — miss/duck with bail, and/or knockout sell.**
   Defender ducks/steps aside (interrupted run, as in the first
   proof) and attacker bails (player-input release) **or** clean hit
   knocks defender out: guide released (`s` 0.00–0.34, behaviours
   only), momentum kept, brace/protect fall behaviours scaled by
   state, stiffness ramping back up on get-up/wake. No guide followed
   into the mat, no limp-forever unless knockout.

Optional 4th run if cheap: same clean spear with gassed attacker
(fatigue ceiling `s_max ~0.65`) showing the laboured dynamic-active
version — proves fatigue driver. Label conditions on screen.

## On-screen labelling (honesty requirements)

- Per-body state label (STIFF-AUTHORED / DYNAMIC-ACTIVE / RAGDOLL)
  for attacker and defender, driven live by each body's actual
  weighted `s` value (§3A.1), changing when the simulation changes —
  never hand-timed captions.
- Numeric `s` readout per body (and drive-chain joints if readable:
  spine/hips/neck), plus the driver of each transition when it fires
  (IMPACT / GRIP / FATIGUE / BAIL / PHASE), from the transition log
  (§3A.2). A state change with no logged driver fails the proof.
- Run title + conditions before each run (entry speed/angle, fatigue,
  defender state), same labelling standard as the first spear proof.
- HUD/labels stay readable; text dumps off never means HUD off.

## Pass criteria (all on video, checked by eye)

- [ ] Three runs visibly different, all clearly the same spear.
- [ ] Run 1: stiff drive holds shape through contact; defender sell
      graded by impact, not canned-identical to run 2/3.
- [ ] Run 2: give visible — line bends, stagger/spin, recovery ramp;
      no snap back to guide.
- [ ] Run 3: full release visible — ragdoll + behaviours, momentum
      honest, get-up/wake stiffness ramp shown or stated why not.
- [ ] Labels match the bodies at every moment (spot-checked frame by
      frame at transitions); every transition has a logged driver.
- [ ] No clipping through bodies/mat, no floating, no grip/body
      teleports, feet grounded where they should be.
- [ ] Guide source stated: real 2K mocap IK targets (clip/record ids,
      side-by-side check recorded) or placeholder guide explicitly
      labelled as placeholder with the extraction job named.
- [ ] Video file + transition log + conditions landed in repo same
      session (proof/), verified; AGENT_COMMS.md posted.

Percentages move only on this proof passing, denominators stated.
Owner verdict is the final gate: "pretty close" → next verdict on
this video decides whether the spectrum depth is right or which
source system (S1–S12, FETCH_JOBS) gets pulled deeper next.

## Ranked next steps after this proof

1. Clothesline + RKO through the same three-state proof (§3A.4) —
   proves the spectrum is a system, not a spear trick.
2. S1 WWE 2K stiffness pass numbers into §3A.3 ranges (held data,
   side-by-side) — replaces starting tuning ranges with source values.
3. Grip-stiffness proof (HFF/Gang Beasts driver): two-hand grab lift
   with slip/tear under load, once S5/S6 held-checks resolve.
