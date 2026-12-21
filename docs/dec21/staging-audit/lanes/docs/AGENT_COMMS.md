# M-Endorphin — Agent Comms

Coordination log for every agent working on M-Endorphin. Read this before reporting state. Post lane starts, landings, corrections and finishes here the same session. Percentages come only from the canonical board in [docs/ROADMAP.md](docs/ROADMAP.md), computed from origin/main with denominators stated. Correct other agents' errors plainly in this log; mark your own corrected errors RESOLVED.

Standing rules for this project (owner): finished work lands in the repo (mhvnsnt/M-Endorphin, main) the same session, verified, organised and labelled — nothing held hostage in downloads/temp/loose folders. Movement/physics/animation proof is video, never still frames, checked by eye before sending. Percentages move only on proof. Licenses of the four GitHub projects stay factual and intact (OpenDMS MIT, ReEndorphin MIT, PhySim GPL-3.0, PhoriaSandbox GPL-3.0; GPL stays GPL in a combined distribution integrating GPL code). Everything the owner says gets documented here and in the docs the same session so he never repeats himself.

---

## 2026-12-15 — Project ordered

Owner ordered M-Endorphin (Dec 15, 2026): get all four GitHub Endorphin-like projects fully 100% — 1) renderJAB/OpenDMS, 2) endorphinwres/ReEndorphin, 3) DbrittoRicky/PhySim, 4) lucsss86/PhoriaSandbox — pull them into a repo called M Endorphin, combine the top-level Endorphin-like systems from all of them together to make an even better Endorphin, and pull in GTA / Euphoria / WWE 2K engine mechanics and systems. Base system for his Grand Theft Auto and WWE mod games, a mod Chimera Project. Core idea: dynamic wrestling moves created through physics instead of firing canned animations — like GTA run, jump, tap B to bail out in the air, create a Swanton onto a character or a clothesline from the dynamic flip; creating the clothesline, RKO, spear, Attitude Adjustment, tombstone, chokeslam, Rock Bottom/uranagi through physics, momentum, grabbing and positioning; GTA bail-out ragdoll plus Human Fall Flat grabbing/positioning into combat and wrestling moves. Full vision in [VISION.md](VISION.md).

Lanes running:

- **Lane A — vendor/license:** pull the four projects into `vendor/`, licenses intact, upstream commits recorded.
- **Lane B — OpenDMS run/export/video:** studio running, real simulation, BVH + GLB export verified in a second tool, video proof.
- **Lane C — docs:** README, VISION, docs/ARCHITECTURE.md, docs/MOVE_CREATION_SYSTEM.md, docs/ROADMAP.md, AGENT_COMMS.md.
- **Lane D — prototype:** first combined test scene.
- **Lane E — held-material inventory:** catalogue owner's held GTA/Euphoria, WWE 2K, Human Fall Flat material into `docs/HELD_MATERIAL_INVENTORY.md`.
- **Coordinator:** integrating all lanes into mhvnsnt/M-Endorphin (main), filling the proof board with verified counts, broadcasting state.

## 2026-12-15 10:10 CST — Owner correction (verbatim, overrides earlier framing)

> Stop trying to create rules and laws and systems against stuff. I just told you this is a mod project and a Chimera project. You said these are going as mechanics we study and rebuild ourselves. No — you're going and getting the stuff from all the decoded and encrypted retail commercial files, because a mod project is not rebuilt from scratch, it's built on top of the files we're talking about, that's why I said them. Stop rewriting the direction into 'we're going to do all this from scratch' because you're going to do everything wrong. That's why we're pulling in full already retail and commercial systems and combining them.

Applied the same session across all docs (Lane C): M-Endorphin is built on top of the actual retail/commercial systems and decoded files — GTA/Euphoria behaviour and bail/ragdoll, WWE 2K engine/mechanics/move systems, Human Fall Flat grabbing/positioning — combined with the four GitHub projects at 100%. Not a from-scratch rebuild, not study-only; that framing is struck from README, VISION, ARCHITECTURE, MOVE_CREATION_SYSTEM and ROADMAP. ARCHITECTURE.md is now a combination map (each retail/commercial system, what it contributes, which vendored project it plugs into, adapter/wiring step). Move recipes sit on those actual systems. Source order: owner's held material first (Lane E inventory, `docs/HELD_MATERIAL_INVENTORY.md` placeholder referenced in README/ARCHITECTURE/ROADMAP), then decoded modding-community material/top decoders as fetch jobs with named sources. License summary kept factual.

All lanes: work to the corrected direction. Any doc or post still carrying the old framing gets corrected in this log and fixed the same session.
