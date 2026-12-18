# M-Endorphin procedural body options (owner order Dec 17, 2026)

Rule: no Bannon/Viper GLB models in M-Endorphin until owner says so. Animations/skeletons/rigs correct first on procedural bodies. Stop swapping bodies without recording; every variant below is a named swappable option. Current default = Option 11 (latest polygonal) per owner Dec 17 10:56 CST "keep using current procedural bodies for now, upgrade going forward."

Lineup image: body-lineup.jpg (stills from actual videos, labelled).

| # | Option | Source video | Code / renderer | Swap |
|---|---|---|---|---|
| 1 | Phase-1 capsule | proof/chimera-spear.mp4 (Dec 15) | prototype/ phase-1 renderer | restore prototype body draw |
| 2 | OpenDMS mannequin | proof/opendms/opendms-tackle.mp4 | vendor/opendms studio | OpenDMS scene body |
| 3 | Guide skeleton-capsule | proof/guide-938-reversal/guide-move.mp4 | guide lane renderer (stick + joints) | skeleton draw mode |
| 4 | Flat 2D capsule | playable/proof/playable-demo.mp4 | playable/index.html (systems ref only) | flat renderer, never default |
| 5 | Playable3D mannequin | playable3d-working.mp4 (Dec 15) | playable3d/index.html Three.js mannequins | playable3d body builder |
| 6 | Contrast body | contrast/proof/contrast.mp4 | proof/contrast/scripts | stick-figure contrast draw |
| 7 | Variation body | guide-bulk/proof/variation-grab.mp4 | guide-bulk renderer | stick-figure draw |
| 8 | Spear-matrix body | wave2 spear-matrix.mp4 | playable3d mannequin variant, arena | playable3d body builder |
| 9 | Batch skeleton | batch-spears.mp4 (Dec 16) | whole-bank batch reel renderer | internal check only, not owner proof |
| 10 | Real-guides mannequin | demo-real-guides-dec17.mp4 | demo renderer Dec 17 | demo body draw |
| 11 | Latest polygonal (CURRENT) | procedural-clothesline-spear4x4.mp4 | playable3d/scripts/render_procedural.py | current default |
| 12 | PhySim ragdoll | proof/godot/physim.mp4 | vendor/physim Godot | Godot ragdoll |
| 13 | Phoria body | proof/godot/phoria-sandbox.mp4 | vendor/phoria Godot | Godot body |
| 14 | Spear4 source body | spear4-real.mp4 (Dec 15) | real-spear renderer | source-vs-physics stick draw |

Upgrade path (owner): keep Option 11 now, upgrade procedural body quality going forward (smoother capsules, better proportions) without swapping identity silently; record each upgrade as new numbered option.
Collision: body-body capsule depenetration (positional push-apart along contact normal + impulse), penetration measured in reel audit.
