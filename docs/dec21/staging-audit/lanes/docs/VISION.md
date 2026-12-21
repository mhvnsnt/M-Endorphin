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
