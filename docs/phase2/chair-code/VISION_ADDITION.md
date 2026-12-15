<!-- Lane L, phase 2 chair-code insight. Coordinator: append to
     VISION.md in mhvnsnt/M-Endorphin as-is, after the 11:44
     weapons/props addition. -->

## Owner insight — chair code: the set-up state is already in the game (2026-12-15 11:48 CST)

Owner direction, in substance, verbatim in meaning:

> Set-up chair state already exists in WWE 2K: chairs near the
> announce table sit up, code for being set up exists, you can slam
> people onto a set-up chair and it falls down. Missing is the
> player side: no set-up-chair button like the set-up-table button,
> no running up it / interactive use, no sitting it back up again.
> Chair setup is not inventing from nothing: find the existing
> set-up state / collision / slam-onto code in held/decoded 2K
> material, wire it as base, extend beyond base. Same pattern check
> other props: dormant/partial states retail never exposed.

### What this means for M-Endorphin

- **We do not invent chair setup; we finish it.** Retail already
  ships the open chair (held data: `Chair_o.hkt` body on all 7
  chair variants, `9451_Chair_Open`, `0012_Commentators_chair` —
  `docs/CHAIR_CODE_FINDINGS.md`), already sits chairs up at the
  announce table, already knocks a set-up chair down when a body
  slams onto it. M-Endorphin wires that state base-exact first,
  then adds the player side retail never gave: set-up action in
  the same input family as set-up-table, step-up / run-up /
  jump-off with real IK and physics, knock down, pick up, re-set
  repeatedly (`docs/CHAIR_EXTENSION_SPEC.md`). A chair you set up
  by hand is the same physical chair as the announce-area chair —
  slam onto it, stand on it, kick it out, set it up again, until
  damage says otherwise. The spot works or fails by physics; a
  clean chair-step dive stays the rare Rube Goldberg miracle
  (11:26 standard).
- **Dormant states are a standing audit, not a one-off.** Every
  prop family gets the chair question: what states ship in the
  data vs what actions retail exposes? Table, ladder, trash can,
  barricade, announce table and ring steps are audited in
  `docs/DORMANT_STATES_AUDIT.md` with a check job per prop.
  Proven dormant state = base wiring; missing player action =
  beyond-base extension with its own board row. We break the base
  games' limits by completing their own systems first (11:29
  order), not by bolting inventions on top.
- **Honesty rule holds:** `_o` = open is a strong pattern
  (chairs + ladders only, the two hinged props), quoted as
  hypothesis until geometry decode C1 proves it. Nothing is
  called retail code that has not been seen in the files.
