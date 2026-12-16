# M-Endorphin Roadmap

Phases, the proof-based board, and ranked next steps. Percentages move only on proof: a count goes up when there is a verified file on main, a passing run, or a video the owner can judge. Denominators are stated on every line. The coordinator fills verified counts from origin/main; counts below are verified Dec 15, 2026.

Direction (owner, Dec 15, 2026, with 10:10 CST correction applied): a mod Chimera project built **on top of the actual retail/commercial systems and decoded files** — GTA/Euphoria behaviour and bail/ragdoll, WWE 2K engine/mechanics/move systems, Human Fall Flat grabbing/positioning — combined with the four GitHub projects (OpenDMS, ReEndorphin, PhySim, PhoriaSandbox) brought fully to 100%. Not a from-scratch rebuild, not study-only. Verbatim correction in [../VISION.md](../VISION.md) and [../AGENT_COMMS.md](../AGENT_COMMS.md). Source order: owner's held material first (`docs/HELD_MATERIAL_INVENTORY.md`, inventory lane E), then decoded modding-community material/top decoders as fetch jobs with named sources.

## The board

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

## Phase 1 — Pull everything in, get it running, prove it (in progress)

Goal: all four GitHub projects at 100% as vendored, running, video-proven systems, the held-material inventory landed, and the design docs on main. Nothing is combined yet in this phase except on paper (the combination map); phase 1 is about holding every piece in hand and knowing it works.

- Lane A: vendor + license — pull OpenDMS, ReEndorphin, PhySim, PhoriaSandbox into `vendor/`, licenses intact, upstream commits recorded, organised and labelled.
- Lane B: OpenDMS run/export/video — studio running, a real simulation (grab/tackle class), BVH + GLB exported and verified in a second tool, video proof.
- Lane C: docs — README, VISION, ARCHITECTURE (combination map), MOVE_CREATION_SYSTEM, ROADMAP, AGENT_COMMS.
- Lane D: prototype — first combined test scene (see Phase 2 entry criteria; lane D may start the skeleton during phase 1).
- Lane E: held-material inventory — catalogue held GTA/Euphoria, WWE 2K, Human Fall Flat material into `docs/HELD_MATERIAL_INVENTORY.md`.
- Coordinator: creates/integrates mhvnsnt/M-Endorphin, lands lanes on main, fills the board with verified counts, posts to AGENT_COMMS.md.
- ReEndorphin + real Endorphin Learning Edition 2.7.1 running on modern Windows, video-proven; PhySim and PhoriaSandbox running in Godot 4, video-proven (ragdoll/grab/active-ragdoll behaviour visible).

Phase 1 exit criteria: board rows 1–6 filled with verified counts, every vendor project video-proven, exports proven or the exact failure recorded with its next action.

## Phase 2 — Combine: retail systems plugged in, core systems, first moves

Goal: the Chimera actually combined. Retail/commercial systems wired into the vendored projects per the combination map, core move-creation systems proven, and the first moves created live on video.

- Wire GTA/Euphoria behaviour data into PhoriaSandbox active ragdolls (balance, brace, stagger, get-up, sells) and the bail grammar end to end: run, jump, tap-B bail, tumble, land — video proof.
- Wire Human Fall Flat two-hand grabbing through PhySim runtime grabbing onto Phoria bodies: grip points, hold/slip/break, two-hand positioning — video proof (lift and throw a body by grips alone).
- Map WWE 2K move staging/grapple data onto the first recipes in OpenDMS; author/tune there, execute live in the Godot runtime, bake BVH/GLB for clip slots.
- Core systems proven in order: momentum locomotion → jump+bail → grabs → contact constraints → sells → landing/impact (board row: core systems, currently 4/6).
- Moves prototyped in the implementation order (MOVE_CREATION_SYSTEM Part 3): clothesline, spear, Swanton, RKO first (striking, drive, bail-flip, airborne grab), each meeting the six video test criteria.
- Fetch jobs as needed, named sources: decoded WWE 2K material/tools via ProWrestlingMods/Smacktalks-class sources and top decoders (CakeView and current extractors), GTA decoded data via GTA5-Mods/OpenIV/CodeWalker-class sources and FiveM resources, Human Fall Flat mod/workshop material — held material checked first every time, everything landed organised with manifests/hashes.

Phase 2 exit criteria: retail systems wired (currently 0/4) or exact gaps named with fetch jobs running; core systems 6/6 on video; moves at least 4/8 prototyped and owner-approved on video.

## Phase 3 — Full move set, adapters, base system under every game

Goal: all eight named moves created live, and M-Endorphin standing as the shared base under the owner's games.

- Remaining moves: Rock Bottom/uranagi, Attitude Adjustment, chokeslam, tombstone (positioning, carry, one-hand lift, inversion) to 8/8, owner-approved on video.
- Adapters: XXXSL (Godot) live behaviours in matches/hub; Bannon/Top Rope (Three.js) hybrid live + baked; GTA mod target bail/grab/combat layer; WWE mod target move-creation engine. Each adapter video-proven in its actual game, HUD/labelled controls intact where applicable.
- Tuning pass across the whole set: weight classes, stamina/damage scaling of sells and grips, counter windows, camera/readability at gameplay distance.
- Export library: baked BVH/GLB for every proven move with manifests (recipe, solver, parameters, hash) in `exports/`, verified in second tools.
- Board to 100% on stated denominators, then expansion beyond the first eight moves by recombination (new recipes are setups, not new systems).

Phase 3 exit criteria: moves 8/8, adapters 4/4, overall board computed and published with proof links for every count.

## Ranked next steps (from phase 1, with reasons)

1. **Land the four vendor projects + licenses on main (Lane A).** Everything else plugs into them; until they are in the repo verified, every other lane is working on sand. Also the fastest board movement with real denominators.
2. **OpenDMS run + BVH/GLB export + video (Lane B).** Proves the authoring/export spine end to end and gives Bannon its first consumable output. Export proven in a second tool is the difference between a studio demo and a pipeline.
3. **Held-material inventory (Lane E).** Source order says held first; the inventory decides which retail systems are already in hand versus fetch jobs, and stops agents re-fetching what the owner holds.
4. **PhySim + PhoriaSandbox running in Godot, video-proven.** The XXXSL runtime half. Active ragdoll + runtime grabbing visible on video is the foundation the GTA/Euphoria and Human Fall Flat wiring lands on.
5. **ReEndorphin + real Endorphin running, video-proven.** Puts the actual Endorphin behaviour/scene system in the combination and gives behaviour setups a ground truth to match in OpenDMS.
6. **First combined scene: run-jump-bail onto a second body (Lane D).** The owner's signature example (bail-created Swanton/clothesline geometry) as the first proof the combination creates moves. Small scene, huge signal: momentum, bail, contact and sell in one video.
7. **Clothesline recipe to test criteria.** First named move, no grips needed; proves momentum + contact trigger + sell read in silhouette. Every later move builds on its tuning.
8. **Two-hand grab lift/throw proof.** Human Fall Flat positioning wired through PhySim/Phoria; unlocks every lift/carry recipe (Attitude Adjustment, tombstone, chokeslam, Rock Bottom).
