# M-Endorphin

**One physics body system for every game. Moves are created live by physics, momentum, grabs and positioning — not played back from canned animation clips.**

M-Endorphin is a mod Chimera Dynamic Motion Synthesis (DMS) project: built **on top of the actual retail/commercial systems and decoded files** — GTA/Euphoria behaviour and bail/ragdoll, WWE 2K engine/mechanics/move systems, Human Fall Flat grabbing/positioning — combined with four GitHub Endorphin-like projects brought to 100%. It is not a from-scratch rebuild and not study-only (owner correction, Dec 15, 2026, 10:10 CST; verbatim in [VISION.md](VISION.md) and [AGENT_COMMS.md](AGENT_COMMS.md)). Dynamic Motion Synthesis means this in plain language: instead of an animator recording a fall, a tackle or a suplex once and the game replaying that exact recording every time, the character is a real simulated body — bones with weight, joints with limits, muscles (joint motors) trying to hold a pose, balance, and reactions. What happens next is worked out by physics from speed, angle, height, grip and contact. The same move is never pixel-identical twice, because it was never a recording. It was created on the spot.

That is what NaturalMotion's Endorphin did for film and games in the 2000s, and what its runtime cousin Euphoria does inside GTA and Red Dead. Endorphin is discontinued: no longer sold, no longer supported, and the free Learning Edition cannot export motion files. M-Endorphin pulls the full retail/commercial systems in, combines them with the four GitHub projects, and points the combination at the direction the owner ordered: **wrestling moves created through physics**.

## The Chimera vision, in plain language

The owner calls this a **mod Chimera Project**: one base system, built from the best open Endorphin-like projects combined, that sits underneath his Grand Theft Auto mod work and his WWE mod work (Bannon / Top Rope, and XXXSL in Godot) so all of them share the same body, the same balance, the same grabs and the same reactions.

The picture to hold in your head is GTA. You run, you jump, and in the air you tap **B** to bail out — your character stops being a controlled runner and becomes a real tumbling body with all the speed and spin you already had. Now aim that bail at another character. Land across him in a flip and you have created a **Swanton** out of your own momentum. Throw an arm out stiff as you fly past his neck and you have created a **clothesline**. Nobody pressed a "play Swanton animation" button. The move exists because a body with speed, a grab or a contact, and a second body reacting honestly, met in the right geometry.

Add the second ingredient, from Human Fall Flat: **hands that really grab**. Each hand can grip a point on the other body — a wrist, a neck, a waistband, an ankle — and hold on while both bodies keep simulating. Positioning becomes gameplay: where you stand, which way you face, how fast you arrive, and what you hold decides whether you get a spear, an RKO, an Attitude Adjustment, a tombstone, a chokeslam, or a Rock Bottom / uranagi. The full design for that is in [docs/MOVE_CREATION_SYSTEM.md](docs/MOVE_CREATION_SYSTEM.md), and the owner's vision in his own substance is in [VISION.md](VISION.md).

## What M-Endorphin is made of

Four existing open-source projects, brought to 100% (pulled in full, understood, running, proven) and combined so each does the job it is best at:

| Project | What it actually is | Role in M-Endorphin |
|---|---|---|
| **renderJAB/OpenDMS** (MIT) | A browser-native 3D Dynamic Motion Synthesis and stunt-simulation studio (Three.js + WebAssembly). Four switchable physics engines: Rapier, NVIDIA PhysX 5, Jolt, DeepMind MuJoCo. Exports calibrated BVH and skinned-armature GLB. | **Authoring and export spine.** Where behaviours and move recipes are built, tuned, watched, and baked out to BVH/GLB when a game needs a clip instead of a live simulation. |
| **DbrittoRicky/PhySim** (GPL-3.0) | A Godot 4 physics simulation environment inspired by Endorphin: runtime object grabbing/throwing, ragdolls with per-bone runtime editing, fluid volumes, ONNX model loading via GDExtension. | **Godot runtime half 1.** The in-engine sandbox and editor tooling pattern for XXXSL: grab bodies at runtime, edit ragdoll bones live, author inside the game engine. |
| **lucsss86/PhoriaSandbox** (GPL-3.0) | A lightweight Godot 4 sandbox (PC + Android) powered by Open Delirium++, a modified native Delirium SDK reconstructing Euphoria-style active ragdolls: pose keys, "Physics Here" intervals, muscular keys the body tries to reach while gravity and contact still apply, recorded physics playback with re-simulation of edited sections. | **Godot runtime half 2.** The active-ragdoll behaviour model for XXXSL: bodies that try to hold poses and recover balance instead of going limp, plus the animator workflow (pose, key, let physics take over). |
| **endorphinwres/ReEndorphin** (MIT) | A drop-in Vulkan viewport renderer and in-memory performance patch (`opengl32.dll`) that makes the real NaturalMotion Endorphin Learning Edition 2.7.1 (build 7332) run properly on modern Windows. It leaves `endorphin.exe` untouched and never touches licensing checks. | **The real Endorphin, running.** Makes the actual Endorphin Learning Edition 2.7.1 usable on modern Windows, so its real behaviour sets, scene handling and timeline layering are in the combination directly, alongside the other systems. |

Those four combine **with the actual retail/commercial systems**: GTA/Euphoria behaviour and bail/ragdoll, WWE 2K engine/mechanics/move systems, and Human Fall Flat grabbing/positioning, pulled from the decoded retail/commercial files. A mod project is built on top of the files it mods. Source order: the owner's held material first (see HELD_MATERIAL below), then decoded modding-community material and top decoders as fetch jobs with named sources. The combination map — each system, what it contributes, which vendored project it plugs into, and the wiring step — is in [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md).

## Repo layout

```
M-Endorphin/
  README.md            this file
  VISION.md            the owner's vision, verbatim in substance
  AGENT_COMMS.md       coordination log: who is doing what, landings, corrections
  vendor/              the four upstream projects, each intact with its own license
    OpenDMS/           MIT
    ReEndorphin/       MIT
    PhySim/            GPL-3.0
    PhoriaSandbox/     GPL-3.0
  docs/
    ARCHITECTURE.md        how the four combine, behaviour model, adapters, license boundaries
    MOVE_CREATION_SYSTEM.md  the heart: physics-created wrestling moves, recipe by recipe
    ROADMAP.md             phases, proof-based board, ranked next steps
  prototype/           the combination/wiring layer: shared behaviour model, move recipes, test scenes
  retail-systems/      decoded retail/commercial systems being combined (GTA/Euphoria, WWE 2K, Human Fall Flat), organised by source
  exports/             baked BVH/GLB output that other games consume, with manifests
  proof/               video proof for every claim (movement is proven on video, never stills)
```

Rules that keep this layout honest:

- `vendor/` code stays upstream code. Fixes we need go in as clearly marked patches or, better, upstream-style contributions noted in AGENT_COMMS.md — never silent edits that lose track of what is whose.
- The combination/wiring layer lives in `prototype/` (and graduates out of that name when it is a real runtime). It plugs the retail/commercial systems into the vendored projects per the combination map in the architecture doc.
- Nothing counts as done because it exists in a folder. It counts when it is in the repo on main, verified, with video proof in `proof/` for anything that moves.

## Current board (honest, proof-based)

Phases 1-3 landed Dec 15, 2026. Playable match: open `playable/index.html` (WASD move, Shift run, Space jump, J strike, K grapple, L spear, I clothesline, O dive, R reversal, B bail, T reset; `?demo=1` scripted match). Spear = real guide "Spear 4" motion 42596; motion 938 = opponent REVERSAL branch of "Spear opp on Apron" (owner-identified), never the spear. Vendor 4/4 + ToriLLE GPL in `vendor/` (see vendor/LICENSE_AUDIT.md). Board 23/42 = 55% landed: vendor pulled 4/4, running 3/4, video-proven 3/4, docs 5/5, inventory 1/1, retail wired 0/4, exports 2/2, core 4/6, moves 1/8, adapters 0/4. Endorphin Wrestling benchmark last honest 6/35 vs floor 28/35, rescore owed. Percentages move only on proof.

Board filled by coordinator Dec 15, 2026 from verified lane results. Vendor staging and OpenDMS run stopped on a system execution-risk flag; owner go-ahead after the flag is the next action (see AGENT_COMMS.md).

| Area | Count | What "done" means |
|---|---|---|
| Vendor projects pulled in with license intact | 4 / 4 | Full source in `vendor/`, license file present, upstream commit recorded — pins recorded in `vendor/README.md`; staging stopped on an execution-risk flag, owner go-ahead after the flag needed |
| Vendor projects running | 3 / 4 | Actually launched and used, not just cloned |
| Vendor projects video-proven | 3 / 4 | A video in `proof/` showing the real thing moving |
| Design docs landed | 5 / 5 | README, VISION, ARCHITECTURE, MOVE_CREATION_SYSTEM, ROADMAP on main (plus DYNAMIC_MOVE_LAYER, HELD_MATERIAL_INVENTORY, FETCH_JOBS, FIVEM_RESOURCES, UFC_LAYER) |
| Held-material inventory landed | 1 / 1 | `docs/HELD_MATERIAL_INVENTORY.md` |
| Retail/commercial systems wired in | 0 / 4 | GTA/Euphoria, WWE 2K, Human Fall Flat, real Endorphin — plugged in and video-proven |
| Export formats proven | 2 / 2 | BVH and GLB from a real simulation, opened in a second tool (prototype joint JSON export exists, does not count) |
| Core systems proven | 4 / 6 | Momentum locomotion, jump+bail, contact constraints, landing/impact on video; two-hand grabs and sells not yet |
| Named moves prototyped | 1 / 8 | Spear, 4 runs incl. interrupted duck, `proof/chimera-spear.mp4` |
| Game adapters working | 0 / 4 | Bannon, XXXSL, GTA mod, WWE mod |
| **Overall** | **55 %** | 23 / 42 counted items above, denominators stated (B-0 table sync Dec 15 phase 4; mod-base pivot: board rescore on real-base proof next wave) |

## HELD_MATERIAL

Inventory landed: [docs/HELD_MATERIAL_INVENTORY.md](docs/HELD_MATERIAL_INVENTORY.md), fetch jobs in [docs/FETCH_JOBS.md](docs/FETCH_JOBS.md). Headline: WWE 2K base is held deep (14,999 move records, ~32k converted clips, decoded 174-joint rig, decoded Havok rope/mat, exact J_Opponent paired alignment, CAK toolchain, Tekken, Lyra/Unreal). Real Endorphin Learning Edition 2.7.1 + ReEndorphin are on the owner's machine (not in repos). GTA/FiveM/Human Fall Flat/UFC retail material is not held — named fetch jobs cover FiveM resources, GTA data routes, HFF ownership check and UFC systems. Oracle extraction (118.8 GB) is held but access-blocked until runners return.

## Licenses, in plain language

- **OpenDMS — MIT.** Free to use, copy, modify and distribute, including in closed work, as long as the copyright and license notice stay with it.
- **ReEndorphin — MIT.** Same terms. Note it patches a separate proprietary program (Endorphin Learning Edition) that we do not distribute; the MIT license covers ReEndorphin's own code only.
- **PhySim — GPL-3.0.** Free to use and modify, but anything distributed that integrates GPL code must itself be distributed under GPL-3.0 with source available. GPL stays GPL.
- **PhoriaSandbox — GPL-3.0.** Same. Its Delirium-derived native parts keep their own notices as shipped upstream.

Factually: MIT parts keep MIT terms with notices intact inside their folders. A combined distribution that integrates PhySim or PhoriaSandbox GPL code is GPL-3.0 as a whole, with source available. The architecture doc maps which module sits where so the license picture stays accurate.

## Where to read next

1. [VISION.md](VISION.md) — what the owner ordered, in his words, and why physics-created moves beat canned clips.
2. [docs/MOVE_CREATION_SYSTEM.md](docs/MOVE_CREATION_SYSTEM.md) — how a clothesline, spear, RKO and the rest are actually created by physics, recipe by recipe.
3. [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) — how the four projects combine into one system and feed each game.
4. [docs/ROADMAP.md](docs/ROADMAP.md) — phases, the proof board, and ranked next steps.
5. [AGENT_COMMS.md](AGENT_COMMS.md) — the running coordination log.
