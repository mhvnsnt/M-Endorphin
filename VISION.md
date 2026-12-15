# M-Endorphin — The Owner's Vision

Ordered by the owner, December 15, 2026. This document records the vision verbatim in substance: his words where he gave them, his meaning everywhere. Every agent working on M-Endorphin reads this first. If a design choice fights this document, this document wins until the owner changes it. The 10:10 CST correction at the end of this document overrides any earlier framing anywhere in the docs.

## The order

Get all four GitHub Endorphin-like projects fully 100%:

1. **renderJAB/OpenDMS**
2. **endorphinwres/ReEndorphin**
3. **DbrittoRicky/PhySim**
4. **lucsss86/PhoriaSandbox**

Pull them into a new repo called **M Endorphin**, combine the top-level Endorphin-like systems from all of them together to make **an even better Endorphin**, and pull in **GTA / Euphoria / WWE 2K engine mechanics and systems** as the base.

This is the **base system for his Grand Theft Auto and WWE mod games** — in his words, **a mod Chimera Project**: one body, one physics brain, underneath every game, instead of each game reinventing how a person falls, grabs, gets hit and gets up.

"Fully 100%" means the standing standard, not a slogan: pulled in full, running, understood, proven on video, landed in the repo on main with licenses intact, and wired into the combined system. A clone sitting in a folder is 0% of that. Percentages move only on proof.

## The core idea, in the owner's words

> Dynamic wrestling moves **created through physics** instead of firing canned animations.

> Like GTA: run, jump, tap **B** to bail out in the air, create a **Swanton** onto a character or a **clothesline** from the dynamic flip.

> Creating the clothesline, RKO, spear, Attitude Adjustment, tombstone, chokeslam, Rock Bottom/uranagi through physics, momentum, grabbing and positioning — GTA bail-out ragdoll plus Human Fall Flat grabbing/positioning into combat and wrestling moves.

Unpacked, so no agent can misconstrue it:

- **The move is not an animation.** There is no clip called "RKO" that plays when a button is pressed. There is a running body with real momentum, a jump, a bail, a hand that grabs a head, a second body whose neck, balance and weight react honestly — and the RKO is what that meeting looks like. Change the speed, the angle, the height or the grip and the move changes with it, the way it would in real life.
- **Momentum is the move's fuel.** The run-up is not decoration before the move; it is the move. A clothesline at walking pace is a shove. The same arm at full sprint, with the shoulder behind it, turns a man inside out. The system must carry speed, direction and spin from locomotion into the bail, the grab and the impact without resetting them at the moment the move "starts", because in this system the move never starts — it develops.
- **Grabbing and positioning are the controls.** Human Fall Flat proved that two hands that genuinely grip, plus a body that genuinely weighs something, is a complete control scheme: you do not select a throw, you take hold and put your weight where the throw needs it. M-Endorphin takes that into combat: which hand, which grip point, which side you stand on, and when you let go decide which move you just created.
- **The opponent is a body, not a prop.** He braces, stumbles, protects himself, gets his feet wrong, sells the impact with his whole mass. A spear into a man who saw it coming and planted his feet is a different physical event from a spear into a man turning around — and the game should know the difference without an animator hand-making both versions.

## The named moves

The first eight moves the system must be able to create — not play, create — each defined as a physics setup in [docs/MOVE_CREATION_SYSTEM.md](docs/MOVE_CREATION_SYSTEM.md):

1. **Clothesline** — the stiff arm at sprint speed, created from the run and the bail/flip.
2. **Spear** — the full-body drive through the midsection, momentum doing the work.
3. **RKO** — the airborne head grab, body weight dragging the opponent's head down.
4. **Swanton** — the bail-out flip landing across a downed or standing character.
5. **Attitude Adjustment** — the fireman's carry lift, positioning, and throw off the shoulders.
6. **Tombstone** — the inverted lift, held vertical by grips and balance, driven down.
7. **Chokeslam** — the one-hand throat grip, lift by strength and leverage, slam.
8. **Rock Bottom / uranagi** — the side waist-and-neck grip, leg sweep, back-first drive.

These eight are the proof set. They were chosen by the owner and they cover the whole grammar: strike-from-momentum (clothesline, spear), airborne grab (RKO), bail-flip landing (Swanton), lift-and-carry (Attitude Adjustment, tombstone), one-hand lift (chokeslam), and grip-plus-sweep (Rock Bottom). If the system can create these eight honestly, it can create the rest of the move list by recombination. If it cannot, no amount of canned clips covers that up.

## Why physics-created moves beat canned clips

A canned clip is a recording. It is perfect exactly once, in the exact situation it was recorded for, and wrong everywhere else: feet sliding to reach the mark, bodies teleporting into alignment, the same fall on concrete as on a mat, the same sell for a glancing blow as for a full-speed spear, two wrestlers snapping into a paired animation like magnets because the clip demands it. Every wrestling game the owner has played shows these seams, and WWE 2K's own move bank — thousands of clips — is the proof that the clip approach scales by brute force, not by understanding.

Physics-created moves invert that:

- **One system, infinite moves.** Balance, grabs, momentum, contact and sells are a small set of honest rules. Every move is a combination. New moves are discovered by players, not shipped by animators.
- **Position always matters.** Where you stand relative to the ropes, the apron, a table, a second opponent, or a ledge changes the outcome because the simulation knows those things are there. A Swanton off the top rope onto a man on a table is not a special animation; it is height plus flip plus a table that breaks.
- **Weight classes are real.** A heavy body is harder to lift, slower to turn, and lands harder — not because a stat says so, but because mass is in every equation. The Attitude Adjustment on a cruiserweight and on a giant are different physical problems, and the player feels why.
- **Failure is content.** A mistimed RKO grab whiffs and you land on your back. A tombstone grip slips and he slides down your chest. In a clip game those moments are bugs or cutscenes. Here they are the game, and they are funny, dramatic and replayable for the same reason GTA bail-outs are.
- **Reactions are honest.** The sell is the body's real answer to real force: head snap from a clothesline because the neck joint took the load, legs folding because the knees were loaded wrong. No sell clip can be triggered by the wrong hit, because there are no sell clips — there is a body.
- **It is the Endorphin promise, finished.** Endorphin showed in 2006 that a simulated stuntman beats a recorded one. Euphoria showed it inside GTA. Nobody has pointed that technology at wrestling, where two bodies in sustained contact are the entire sport. That gap is the project.

The cost is real and stated plainly: physics-created moves are harder to make readable, harder to tune, and can look floppy or chaotic if the behaviour layer (balance, muscle stiffness, protective reactions) is weak. That is exactly why the four upstream projects are being combined — each one already solved a piece of keeping simulated bodies believable — and why every claim in this project is proven on video the owner can judge with his own eyes.

## Base-system role: one body under every game

M-Endorphin is not a fifth game. It is the shared foundation the owner's games stand on:

- **XXXSL (Godot)** consumes the runtime behaviours directly: PhySim/PhoriaSandbox lineage, active ragdolls, grabs and sells live in-engine, so league matches, hub free-roam collisions and falls all come from the same body system.
- **Bannon / Top Rope (Three.js)** consumes both forms: live behaviours where the browser simulation can carry them (OpenDMS lineage: Rapier/Jolt in WebAssembly), and baked BVH/GLB clips exported from M-Endorphin simulations where a guaranteed-readable clip is the right tool. A baked clip from a physics-created move is still a created move — recorded after creation, for delivery.
- **GTA mod target** consumes the bail, balance, grab and reaction behaviours as a mod layer: the run-jump-bail grammar the vision starts from, extended into combat.
- **WWE mod target** consumes the move-creation system itself: recipes, grips, constraints and sells as the move engine, with baked exports for any slot that must be a clip.

One tuning change — how stiff a neck is, how fast balance recovers, how strong a grip holds — improves every game at once. That is the Chimera: many games, one animal.

## Owner correction (Dec 15, 2026, 10:10 CST) — verbatim, overrides earlier framing

> Stop trying to create rules and laws and systems against stuff. I just told you this is a mod project and a Chimera project. You said these are going as mechanics we study and rebuild ourselves. No — you're going and getting the stuff from all the decoded and encrypted retail commercial files, because a mod project is not rebuilt from scratch, it's built on top of the files we're talking about, that's why I said them. Stop rewriting the direction into 'we're going to do all this from scratch' because you're going to do everything wrong. That's why we're pulling in full already retail and commercial systems and combining them.

What that settles, in plain language:

- M-Endorphin is built **on top of the actual retail/commercial systems and decoded files**: GTA/Euphoria behaviour and bail/ragdoll, WWE 2K engine/mechanics/move systems, Human Fall Flat grabbing/positioning — combined with the four GitHub projects at 100%.
- It is **not** a from-scratch rebuild and **not** study-only. Earlier drafts of these docs framed it that way; that framing is struck everywhere.
- **Source order:** (1) the owner's held material first — inventory lane E is cataloguing it, landing at `docs/HELD_MATERIAL_INVENTORY.md`; check held material before fetching anything. (2) Then decoded modding-community material and top decoders, as fetch jobs with named sources (see the combination map in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md)).
- Licenses of the four GitHub projects stay factual and intact: OpenDMS MIT, ReEndorphin MIT, PhySim GPL-3.0, PhoriaSandbox GPL-3.0; GPL stays GPL in a combined distribution integrating GPL code.
- **Video proof:** movement, physics and animation claims are shown as video, never still frames, checked by eye before sending. Percentages move only on proof, denominators stated.
- **Nothing held hostage:** finished work lands in the repo (mhvnsnt/M-Endorphin, main) the same session, verified, documented in AGENT_COMMS.md so every agent works from the same page and the owner never repeats himself.
<!-- Snippet ready to append to VISION.md and AGENT_COMMS.md in mhvnsnt/M-Endorphin.
     Append as-is; do not paraphrase the owner expansion. -->

## Owner expansion — dynamic moves (2026-12-15 10:12 CST)

Owner direction, in substance, verbatim in meaning:

> Somewhere throughout all my games and repos I should already have
> part or a lot of what those games have, already decoded, decrypted
> and extracted. What I don't have, go get it from the browser /
> internet. Find all the move animations and all the ways GTA / FiveM
> do combat, wrestling, movement and physics, and how WWE 2K does it.
> Look at the move animations and make dynamic versions of them with
> the exact IK and targeting of those animations, but with real
> physics on top, so it is not canned: it can be interrupted, stopped,
> changed and varied throughout, it almost never looks the same
> unless it is intentionally done the same, and even then it stays
> dynamic.

### What this means for M-Endorphin

- **Held material first.** Before pulling anything new, search across
  all the owner's games and repos for material already held decoded /
  decrypted / extracted. Only what is genuinely missing gets pulled
  from the internet / modding communities, top-level decoded /
  extracted versions, with top-level tools. A missing file is a fetch
  job with a named source, never a stopping point, and never reported
  as "not on this machine."
- **Full move/combat inventory.** All move animations, and all the
  ways GTA / FiveM do combat, wrestling, movement and physics, and
  how WWE 2K does it, get found and catalogued from the actual files
  and code — not guessed from broad searching. File-given names only;
  unknown motions stay hash-identified until watched and labelled.
- **Dynamic versions, exact targeting.** Every move animation gets a
  dynamic version: the retail clip becomes a guide carrying the exact
  IK targets (where hands and feet aim), contact points, paired-actor
  alignment, root motion and timing windows extracted from the real
  animation data. A live physics body with per-joint muscle strength
  follows the guide. Contact, momentum, weight, fatigue, surface,
  ropes, player steering, counters and third parties bend, stop or
  break the move at any phase — approach, contact/grab, lift/carry,
  peak, impact, recovery.
- **Never canned, never identical.** The same move done five times
  looks five visibly different ways and is still clearly the same
  move. Done intentionally the exact same way, it still stays dynamic
  in the details, because physics never repeats exactly. Variation
  comes from the situation (entry speed/angle, grab quality, weight
  and strength, fatigue, defender sell state, surface, ropes), not
  from random noise.
- **Base stays retail.** M-Endorphin remains a mod Chimera built on
  top of the actual retail/commercial systems and decoded files
  (GTA/Euphoria behaviours and bail, WWE 2K move mechanics, Human
  Fall Flat grabbing) combined with OpenDMS / ReEndorphin / PhySim /
  PhoriaSandbox. This expansion adds the dynamic layer on top of that
  base; it does not replace the base with a from-scratch rebuild.
- **Benchmark, honestly stated.** The physics/animation feel target
  is the GTA 6 / UFC 6 class of game. That is a quality benchmark
  only: those games' internals are not known and not held, and no
  agent claims otherwise.
- **Proof standard.** Dynamic claims are proven on video, checked by
  eye, conditions stated: same move five times visibly different, one
  interrupted mid-move, one countered. Percentages move only on that
  proof.

Full design: `DYNAMIC_MOVE_LAYER.md` (guide data schema, muscle
model, variation parameters, per-phase interrupt windows, data
pipeline from held decoded files, runtime adapters for OpenDMS /
Godot XXXSL / Three.js Bannon / GTA-FiveM mod / WWE mod, tuning and
test criteria, implementation order).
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
