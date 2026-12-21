<!-- Snippet ready to append to VISION.md and AGENT_COMMS.md in mhvnsnt/M-Endorphin.
     Append as-is; do not paraphrase the owner addition. -->

## Owner addition — UFC layer + no hand-tooled moves (2026-12-15 10:19 CST)

Owner direction, in substance, verbatim in meaning:

> Putting UFC systems, mechanics and physics, and WWE systems,
> mechanics and physics, in with Endorphin and Euphoria, on GTA and
> FiveM physics, and turning it into dynamic physics and combat.
> Real IK targeting for the moves instead of hand-tooled moves that
> don't look like real moves — real IK from real mocap-authored moves,
> from WWE 2K and such.

### What this means for M-Endorphin

- **UFC joins the combination.** The Chimera base is now: GTA/Euphoria
  behaviours and bail/ragdoll + WWE 2K engine/mechanics/move systems +
  **UFC systems/mechanics/physics** + Human Fall Flat grabbing, on
  GTA/FiveM physics, combined with OpenDMS / ReEndorphin / PhySim /
  PhoriaSandbox at 100%. The UFC layer contributes what wrestling
  alone does not have: the clinch game, takedown entries against the
  sprawl and the drive, the ground position-transition graph (guard,
  half guard, side control, mount, back control), ground-and-pound,
  staged submissions, grapple advantage, and stamina/damage that
  visibly changes how a body moves. Full design, inventory and fetch
  jobs: `UFC_LAYER.md` (Lane H).
- **Held first, honestly stated.** No EA UFC retail material is held
  (verified by repo/code-search/local checks, Lane H §1 — no UFC/MMA
  repo among 198, no EA UFC files found). Held and feeding this layer
  now: XXXSL's own BJJ mode work in the XXXSL repo, and the WWE 2K
  move bank's real submission/grapple clips (armbar, guillotine, rear
  naked choke, kimura family and more, file-given names). Missing UFC
  material is named fetch jobs from modding/open sources (GrappleMap,
  BJJGraph, EA's public controls/design docs, licence-checked mocap),
  never pirated retail dumps and never a stopping point.

### NO HAND-TOOLED MOVES — build standard (owner, 2026-12-15)

Every move in M-Endorphin gets its targeting from **real
mocap-authored move data** — WWE 2K move bank first, then GTA/FiveM
combat animation, then other real held/fetched mocap sources:

- **IK targets** (where hands, feet, head and hips aim, frame by
  frame), **contact points** (what touches what, when), **paired
  alignment** (how the two bodies line up — in 2K data, the exact
  `J_Opponent` placement), and **timing** (approach, contact, lift
  peak, impact, recovery windows) are all extracted from the real
  animation files. None of it is eyeballed, guessed or hand-authored
  to "look about right."
- **Checked side by side against the source files** before anything
  is called done — the Bannon base-exact standard: the dynamic move
  is compared against the retail clip it came from (targeting,
  alignment, timing), and that check is recorded. File-given names
  only; unknown motions stay hash-identified until watched and
  labelled. Invented names and invented targeting are the same
  failure: they jumble everything.
- **No real source data = fetch job, not invention.** If a move has
  no mocap-authored source in hand, it goes on the fetch list with a
  named source (held repos first, then modding communities and open
  mocap). Nobody hand-tools a substitute and calls it the move. A
  hand-tooled move that doesn't look like a real move is worse than
  a missing move, because it poisons every system built on it.
- **The guide is real; the body is live.** Extracted targeting is
  the guide. The physics body — muscles, balance, grips, momentum,
  contact — tries to follow it and can be pushed off it. Correct
  targeting underneath, real physics on top: that is the difference
  between dynamic and broken.

### The dynamic recap (whole system, one paragraph)

Real mocap IK guide + live physics body + Euphoria behaviours
(balance, brace, stagger, protect, get up) + GTA/FiveM bail and
ragdoll grammar + Human Fall Flat two-hand grabs and positioning +
**UFC transition logic** (position graph, denial/reversal windows,
grapple advantage, submission stages, stamina/damage modulation) =
moves that are **created live, interruptible and varied throughout**:
stopped, changed, countered or chained at any phase, almost never
looking the same twice unless done intentionally the exact same way —
and even then still dynamic in the details, because physics never
repeats exactly. Clothesline, spear, RKO, Swanton, Attitude
Adjustment, tombstone, chokeslam, Rock Bottom — and now the shot,
the sprawl, the clinch trip, the guard pass, the armbar — all created
the same honest way: real targeting, real bodies, real contact.

### Proof standard

Video, checked by eye, conditions stated — movement is never proven
with still frames. For this layer: takedown denied early/late/
completed, clinch-to-submission chain live and denied mid-chain,
submission finished at stamina advantage and escaped without it,
gassed vs fresh movement side by side, each dynamic move checked
side by side against its source clip. Percentages move only on
proof, denominators stated.
