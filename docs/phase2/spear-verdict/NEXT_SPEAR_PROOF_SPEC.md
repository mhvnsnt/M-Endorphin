<!-- Lane F spec, phase 2. Coordinator: land as
     docs/NEXT_SPEAR_PROOF_SPEC.md in mhvnsnt/M-Endorphin. Extends Lane E
     PROTOTYPE_NEXT_PROOF.md (labelled stiffness states) with the owner
     2026-12-15 11:22 CST spear verdict: wrap-arm IK, full behaviour set.
     Lane E runs/labelling/pass items remain in force unless tightened
     here; this spec is the stricter standard where they overlap. -->

# Next spear proof — wrap-arm IK + full behaviour set + labelled stiffness

Date prepared: 2026-12-15 (Lane F, phase 2 spear-verdict)
Trigger: owner spear verdict, 2026-12-15 11:22 CST — arm IK wrong
(push-up stance after ground impact; real spear arms fork forward and
wrap around the opponent), physics GTA-close but not Endorphin/
Euphoria enough (whiff, stumble, brace, grab, recover missing).
Extends Lane E's labelled-stiffness proof (11:19 CST, §3A): same
spear, stiffness states labelled from actual `s` values — now with
correct arm targeting from real data and the behaviour set around
the move. Runs after the vendor/run lane lands; uses held material
first. **No placeholder arm guide counts toward passing**: if real
2K spear/tackle effector targets are not extracted yet, the proof
waits on that extraction job or runs explicitly as a non-counting
rehearsal, labelled as such on screen. Percentages move only on a
passing video to this spec.

## The proof, in one line

The **same spear**, five runs — clean wrap drive, glancing give,
whiff + stumble recovery, defender brace/grab struggle, knockout/
get-up — arms **wrapped around the opponent through contact and
landing, never planted in a push-up stance**, stiffness labelled
live from actual `s`, behaviours named on screen as they fire.
Video, checked by eye before sending, conditions stated. Movement
proof is never still frames.

## Source-data requirement: wrap-arm IK (the 11:22 fix)

The arms are targeted from **real spear/tackle animation data, held
WWE 2K bank first**. No hand-placed arm pose anywhere in the proof.

1. **Identify the source clips.** Spear/tackle-family records in the
   held bank (14,999 CAMMoveData records, ~32k converted clips;
   file-given names only — record/clip/motion ids stated in the proof
   log). If the exact spear record's arm tracks are incomplete, use
   the closest held tackle-family clips and say so; unknown motions
   stay hash-identified until watched and labelled.
2. **Extract effector targets, frame by frame, relative to the
   defender:** both hands, forearms/elbows, shoulders, head, hips —
   position + orientation targets in defender-torso space, through
   approach, fork (arms opening forward around the torso), contact,
   wrap closure (forearms around sides/back, hands reaching behind
   or gripping), drive, ground impact, and release. Paired alignment
   from the clip's `J_Opponent` track where present (976 moves carry
   it, record); contact/impact/release timing from held contact-
   timing data. This extraction is guide data per
   `DYNAMIC_MOVE_LAYER.md` §2 (IK targets, contact points, timing),
   landed with manifest/hash.
3. **What correct looks like (from the source, stated so the eye can
   check):** arms fork **forward** around the torso before/at
   contact — elbows out and forward, forearms closing around the
   sides toward the back; head driven in beside the torso, pointing
   at/through the opponent; through the drive and the ground impact
   the arms **stay wrapped** (the grip is on the opponent, not the
   mat); release happens when the source motion releases — roll off,
   scramble up, or stay draped — never by planting palms and pressing
   up. Hand-to-partner contact within the held rule (arm IK within
   5 cm of partner, inventory) during the wrap window.
4. **Side-by-side check, recorded.** Source clip (ghost/reference
   pose) beside or overlaid on the proof run at contact, wrap
   closure, impact and release frames; targeting/alignment/timing
   compared, deviations stated in the proof log with numbers (hand
   target error in cm, timing offset in frames). Bannon base-exact
   standard: checked against the actual files, check recorded, or it
   is not done.
5. **Stiffness applies to the wrap, does not replace it** (§3A):
   arms at dynamic-active grip stiffness around the wrap (grip
   driver stiffens the chain), spine/hips/legs/neck stiff-authored
   on the drive. A glancing hit may tear one arm loose — that is
   physics negotiating with real targets, and it must read as a grip
   failing, not as arms wandering to the mat.

## Runs (minimum set; Lane E runs 1–3 absorbed and tightened)

1. **CLEAN WRAP DRIVE (stiff-authored).** Fresh attacker, full
   run-up, centred contact. Fork → wrap closure → drive → landing
   **still wrapped** → source-timed release. Attacker drive chain
   `s` 0.85–1.00 contact-through-drive; defender impact-drops
   dynamic-active → ragdoll sell, head-protect behaviour on landing
   scaled by damage. Reads as the retail spear shape, alive in
   detail, feet grounded, no clipping, no grip teleport, **no
   push-up stance at any frame**.
2. **GLANCING GIVE (dynamic-active).** Same setup, entry offset
   stated. Contact bends the line; wrap forms partially or one arm
   tears loose under load (grip slip visible, logged); defender
   spins/staggers instead of folding; both recover stiffness as
   balance returns. Give visible without reading labels.
3. **WHIFF + STUMBLE RECOVERY (the miss).** Defender ducks/steps
   aside late. Attacker momentum carries past: arms fork at air
   (targets honest — no wrap forms on nobody), **stumble** behaviour
   fires (balance recovery, arms windmill/reach per behaviour guide,
   stiffness dynamic-active, not ragdoll unless he goes down),
   **recover** to a facing stance or a controlled fall + get-up.
   No guide followed into the mat, no canned whiff clip, no
   push-up landing if he does go down — fall behaviours (brace/
   protect/roll) own the landing.
4. **BRACE / GRAB STRUGGLE (defender answers).** Defender sees it
   coming: **brace** (stance drops, arms/forearms into the
   attacker's path, stiffness spikes toward brace guide) and
   **grab** (hands/forearms catch attacker head/shoulder/arm —
   grip formed, logged) turning the spear into a struggle: drive
   stalls or deflects, both bodies dynamic-active, outcome decided
   by momentum/grip/balance (stuffed, deflected to the side, or
   driven through late). This run proves the defender is a body with
   behaviours, not a target dummy.
5. **KNOCKOUT / GET-UP (ragdoll end).** Clean hit knocks defender
   out **or** attacker bails on the miss (player-input release):
   guide released (`s` 0.00–0.34, behaviours only), wrap releases as
   bodies separate, brace/protect/writhe scaled by consciousness,
   then **get-up** with stiffness ramping ragdoll → dynamic-active
   → stiff-authored as balance returns (get-up race visible if both
   go down). No limp-forever unless knockout; no push-up get-up —
   scramble/roll/knees per behaviour guide.

Optional 6th run if cheap (Lane E): gassed attacker
(`s_max ~0.65`), laboured wrap, grip tears earlier — fatigue driver.

## Behaviour checklist (mapped to source names)

Names are file-given or catalogue-given only. Held sources:
Endorphin LE behaviour modules (95 files; tackle/grab/fall/get-up
class confirmed in inventory — exact `.nmb` names recorded when
catalogued, `SOURCE_COMPLETENESS_BOARD.md` Endorphin row), own
`BANNON_EUPHORIA.js` (live: CatchFall/ArmsBrace, Writhe, Stagger,
HeadDodge; catalogue-only: Tackle, FreeFall, Protect, Shield, Reach
— record), `DYNAMIC_MOVE_LAYER.md` §6.3 behaviour set (balance,
brace, head-protect, limb-clutch, grab-for-support, get-up,
roll-with-impact). GTA/Euphoria-side names join as S3 catalogues
them; until then the checklist uses the held names above and says so.

| Owner word (11:22) | Behaviour(s) that must fire | Held name(s) | Proven in run |
|---|---|---|---|
| Whiff | Miss with momentum kept, no phantom wrap, interrupt exits move guide | (interrupt table §5; Tackle catalogue) | 3 |
| Stumble | Balance loss + recovery steps/reach, stiffness dynamic-active | Stagger; balance (§6.3) | 3 (also 2) |
| Brace | Defender stance/arms into path, stiffness spike, absorb/deflect | ArmsBrace; brace (§6.3); Shield (catalogue) | 4 |
| Grab | Grip formed on attacker, struggle, slip/tear under load | grab class (LE); grip system §3.3 | 4 (wrap grip: 1, 2) |
| Recover | Stiffness slide back up, re-face, ready stance | balance/get-up (§6.3) | 2, 3, 5 |
| Get-up | Ground → knees/roll → standing, ramp visible | get up class (LE); get-up (§6.3) | 5 (3 if down) |
| (landing) | Head protect, roll with impact, writhe scaled by damage | HeadDodge, Writhe, CatchFall; head-protect, roll-with-impact (§6.3) | 1, 5 |
| (reach) | Grab-for-support / clutch where the situation offers it | Reach (catalogue); grab-for-support, limb-clutch (§6.3) | 3–5 as situation allows; absence stated, not faked |

Every behaviour firing is logged with its trigger (impact / grip /
fatigue / input / phase, §3A.2) and labelled on screen when it
fires. A behaviour that cannot fire yet (catalogue-only source,
extraction pending) is stated in the proof log as not-yet-wired with
its fetch/catalogue job — never mimed by hand-timing.

## On-screen labelling (Lane E honesty requirements, kept + extended)

- Per-body state label (STIFF-AUTHORED / DYNAMIC-ACTIVE / RAGDOLL)
  from each body's actual weighted `s`, numeric `s` readout per body
  (drive-chain joints if readable), driver named at each transition
  (IMPACT / GRIP / FATIGUE / BAIL / PHASE) from the transition log.
  Never hand-timed captions.
- **Arm-state label** during contact/landing windows: FORK / WRAP /
  GRIP-HELD / GRIP-TORN / RELEASED, driven by grip state + hand-
  target error from the simulation, so the wrap the owner asked for
  is readable as data, not just silhouette.
- **Behaviour label** as each checklist behaviour fires (held name),
  with trigger.
- Run title + conditions before each run (entry speed/angle/offset,
  fatigue, defender state/awareness). HUD/labels readable; text
  dumps off never means HUD off.

## Pass / fail checklist (all on video, checked by eye)

Pass requires every box. Any single **FAIL** item fails the proof
regardless of the rest.

- [ ] Five runs visibly different, all clearly the same spear system.
- [ ] Run 1: fork → wrap closure → drive → landing still wrapped →
      source-timed release; hand targets within stated tolerance of
      extracted source targets (side-by-side log attached).
- [ ] Run 2: give visible — line bends, partial/torn wrap reads as
      grip failure, stagger/spin, recovery ramp; no snap to guide.
- [ ] Run 3: whiff honest (no wrap on air), stumble + recover fire
      and are labelled, momentum kept, no guide into the mat.
- [ ] Run 4: brace + grab fire from the defender; struggle outcome
      decided by physics, stated in log; attacker wrap vs defender
      grab both readable.
- [ ] Run 5: full release visible, behaviours scaled by state,
      get-up stiffness ramp shown; no limp-forever unless knockout.
- [ ] Stiffness labels match bodies at every moment (spot-checked at
      transitions); every transition has a logged driver; labels
      driven by actual `s` values.
- [ ] Behaviour checklist: each row fired + labelled, or explicitly
      stated not-yet-wired with its job named.
- [ ] No clipping through bodies/mat, no floating, no grip/body
      teleports, feet grounded where they should be.
- [ ] Guide source stated: 2K clip/record/motion ids, extraction
      manifest, side-by-side check recorded with deviation numbers.
- [ ] Video + transition/behaviour log + conditions + side-by-side
      frames landed in repo same session (`proof/`), verified;
      AGENT_COMMS.md posted; board cells moved named
      (`SOURCE_COMPLETENESS_BOARD.md`).

**FAIL — proof rejected outright if any appears:**

- [ ] **Push-up stance in any run**: palms planted on the mat bearing
      weight with arms pressing down/extending to lift the chest,
      in the contact, landing, or get-up window. (Banned proof state,
      owner 11:22 CST.) A single hand touching for balance during a
      stumble/recover, clearly not bearing the body's weight in a
      press-up shape, is not this — when in doubt, it fails and the
      log says why.
- [ ] Arms down toward the ground instead of forked/wrapped during
      contact or landing; wrap absent on the clean run.
- [ ] Hand-placed arm pose or placeholder arm guide presented as
      source targeting; missing side-by-side check.
- [ ] Hand-timed labels; state/behaviour label contradicting the
      body; transition with no logged driver.
- [ ] Whiff run wraps air, follows guide into mat, or recovers by
      snap/teleport; defender inert (no brace/grab) in run 4.

Percentages move only on this proof passing, denominators stated
(WWE 2K spear guide +1 video-proven; behaviour items as catalogued).
Owner verdict is the final gate: he caught the arms at 11:22; this
video answers with real wrap targeting and the full behaviour set,
or it does not count.

## Ranked next steps after this proof

1. Clothesline + RKO through the same standard (wrap/grip targeting
   from source, whiff/stumble/brace/grab/recover, labelled `s`) —
   proves a system, not a spear trick.
2. Endorphin LE behaviour catalogue (95 files) feeding exact
   file-given names/triggers into the checklist above; S3 GTA/
   Euphoria enumeration replacing provisional names.
3. S1 WWE stiffness pass numbers into §3A.3; spear-family guide
   extraction generalised to the tackle/grapple record set (board
   decoded column).
