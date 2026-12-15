<!-- Lane G, phase 2 move-ik. Coordinator: land as docs/PROOF_ORDER.md
     (move-IK section) in mhvnsnt/M-Endorphin. Runs after vendor/run
     lane lands. Extends Lane E labelled-stiffness + Lane F spear spec;
     where Lane F banned all push-up stance, owner correction
     2026-12-15 applies: post-impact catch/push-up is fine/fun
     self-preservation; banned is arms-down instead of wrap DURING
     contact. -->

# Proof order — move-IK identity (Lane G)

Date: 2026-12-15. All proof is **checked labelled video**, never
still frames. Labels driven by actual simulation values (stiffness
`s`, grip state, hand-target error, zone state), never hand-timed.
Conditions stated before each run. No placeholder/hand-placed IK
counts: if extraction job for a set is not landed, run is labelled
NON-COUNTING REHEARSAL on screen or waits. Percentages move only on
passing video, denominators stated. Owner verdict is final gate.

Labelling standard (all sets): per-body STIFF-AUTHORED /
DYNAMIC-ACTIVE / RAGDOLL + numeric `s`; driver at each transition
(IMPACT/GRIP/FATIGUE/BAIL/PHASE); move-signature label; zone label
(CENTRE/ROPES/APRON/TURNBUCKLE/OUTSIDE); behaviour labels as they
fire (held names); HUD readable (text dumps off ≠ HUD off).

---

## Set 1 FIRST — Spear-wrap-IK vs shoulder-block contrast (identity test)

Same entry both moves: same attacker/defender, same start distance,
same sprint speed, same defender state, centre ring. Only the IK
signature changes. This is the 11:24 test: can the system show two
different moves, not one dive with two names?

Runs:
1. **SPEAR clean:** fork → wrap closure → drive → landing still
   wrapped → source-timed release. Arm-state labels FORK/WRAP/
   GRIP-HELD/RELEASED from grip state + hand error. Post-impact
   catch/brace after release allowed and labelled RECOVER — not a
   fail.
2. **SHOULDER BLOCK clean:** identical entry; arms back/down at
   sides through contact, shoulder→chest, no grip forms, defender
   driven/staggered by shoulder contact; post-impact catch allowed.
3. **SPEAR glancing:** offset entry; partial/torn wrap reads as grip
   failure; defender spins/staggers; recovery ramp.
4. **SHOULDER BLOCK braced:** defender braces shoulder-to-shoulder;
   heavier/planted defender stuffs or deflects; attacker stumble/
   recover. (Contrast: spear vs brace = Lane F run 4 struggle.)
5. **WHIFF pair (one each, short):** defender sidesteps; spear arms
   fork at air, block arms trail; both stumble/recover, momentum
   kept, no phantom wrap, no guide into mat.

Side-by-side: source clip ghost/overlay at contact/wrap/impact/
release for spear and block; hand-target error (cm) + timing offset
(frames) logged. Clothesline contrast run added if IK1 clothesline
guide landed (same entry, arm extended level) — third identity.

Pass checklist:
- [ ] Runs 1 vs 2 visibly different moves in silhouette, same entry
      conditions stated and matched.
- [ ] Spear: wrap during contact/drive/landing; arms never back/down
      in contact window. Block: arms back/down, no wrap/grip.
- [ ] Name follows signature in log; any signature swap logged as
      the other move, not passed as intended move.
- [ ] Stiffness labels match bodies; transitions have logged drivers.
- [ ] Whiff/stumble/brace/grab/recover behaviours fire + labelled,
      or stated not-yet-wired with job named.
- [ ] No clipping/floating/teleports; feet grounded honestly.
- [ ] Source ids, extraction manifest, side-by-side deviations in
      proof log; video+log landed repo `proof/`, verified, comms posted.
FAIL outright: hand-placed arm pose as targeting; spear contact with
arms down/back; block forming wrap grip; hand-timed labels.
(Post-impact push-up/catch alone is **not** a fail — owner correction.)

## Set 2 — One diving move (Swanton or 450)

Pick whichever extraction (IK3) lands first; other follows.
Runs: clean from top rope onto down defender; short/long travel
variant; defender rolls away (miss = attacker self-damage sell);
knees-up counter; bail-created variant if Swanton (run/jump/tap B).
Labels add rotation angle/rate, height, tuck state.
Pass: rotation completes at contact (Swanton back-first / 450
front-first identity correct), miss/counter honest, stiffness
flight-dynamic → impact drop labelled, side-by-side source check.

## Set 3 — One springboard / rope interaction

Springboard clothesline or rana (IK4) plus rope-rebound entry:
Runs: clean springboard (foot plant, load, launch timing offset
logged, destination signature intact); rope-shake interrupt during
load (plant breaks honestly); defender out of zone (flight to empty
mat); Irish-whip rebound → clothesline timing (early/late variant).
Labels add zone, rope deflection, launch phase offset, foot-plant
state.
Pass: launch energy visibly from rope load+timing, foot slip/shake
failures physical not scripted, rebound speed drives entry outcome,
no magnetised feet, side-by-side source check.

## Order rationale + denominators

Set 1 proves identity (catalogue law) before depth; set 2 proves
aerial signature + bail grammar; set 3 proves rope/zoning systems.
Each passing set moves board cells named in log (e.g. WWE 2K guides
video-proven +n / catalogued denominator; rope system +1). Ranked
next after these: hurricanrana/dragonrana pair (IK2), apron move,
clinch/ground position chain (IK6 + UFC layer).
