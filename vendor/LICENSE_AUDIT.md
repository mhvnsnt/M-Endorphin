# Vendor License Audit — M-Endorphin phase 2, Lane A2

Date: 2026-12-15. Staged under `vendor/` in
`~/workspace/m-endorphin-phase2/vendor-stage/` for coordinator integration
into the M-Endorphin repo. `.git` excluded from every tree; license files
preserved in place. Machine-readable twin: `VENDOR_MANIFEST.json` (same
directory), which also states the per-tree SHA-256 method.

Owner confirmation on record: Dec 15, 2026 11:18 CST — "Go ahead: process
and run the four GitHub projects in M-Endorphin", given after the
execution-risk flag on these exact four projects was explained in plain
words. Staging proceeded under that confirmation.

Not staged, by boundary: the NaturalMotion Endorphin Learning Edition
binary (`~/workspace/endorphin/`) and any cracked/key material. None of
the four trees contains Endorphin proprietary binaries; ReEndorphin's
README states this explicitly for its own tree.

Chunking rule applied: any single file over 95,000,000 bytes is removed
from its tree and stored base64 in chunks under 95 MB each in
`vendor/chunks/`, with manifest entries. Result per tree is stated below.

## Summary

| Project | Upstream | Pin | License | Files | Tree bytes |
|---|---|---|---|---|---|
| OpenDMS | https://github.com/renderJAB/OpenDMS | `6145917c95108a5524978c01f5bb296534613a17` | MIT | 102 | 44,371,463 |
| ReEndorphin | https://github.com/endorphinwres/ReEndorphin | `e721a451343bff084316e2013fcbd52ce7e7253a` | MIT | 61 | 2,111,846 |
| PhySim | https://github.com/DbrittoRicky/PhySim | `72bc276afecaeb8d6a58de2d259ee2a829b18161` | GPL-3.0-or-later | 89 | 38,571,736 |
| PhoriaSandbox | https://github.com/lucsss86/PhoriaSandbox | `46a8ac628b941f47d648cf8e35aa1400bfa7e7ff` | GPL-3.0 | 3,215 | 294,373,646 |

Totals staged: 3,467 files, 379,428,691 bytes. No file in any tree
exceeds 95,000,000 bytes (largest single file overall:
`phoria-sandbox/bin/libdelirium_skate.so`, 38,443,120 bytes), so
`vendor/chunks/` was not needed and the manifest chunk list is empty.
Each staged tree was verified byte-identical to its source clone
(excluding `.git`, and OpenDMS's gitignored build artifacts) by the
per-tree SHA-256 in `VENDOR_MANIFEST.json`; clone `.git` directories
were deleted after that verification.

Plain consequence, once: **MIT stays MIT** — OpenDMS and ReEndorphin keep
their copyright/license notices and may be used inside GPL work.
**GPL stays GPL** — PhySim and PhoriaSandbox code, and anything
distributed that integrates it, must be GPL-3.0 (PhySim: or later) with
source available. Copying GPL code into an MIT-labelled folder does not
make it MIT. The combined M-Endorphin distribution is GPL-3.0 if it
integrates the GPL parts; the OpenDMS browser-studio path can ship
MIT-clean on its own. (Per `docs/ARCHITECTURE.md`, "Modules and
licenses".)

---

## 1. OpenDMS — `vendor/opendms/`

- Upstream: https://github.com/renderJAB/OpenDMS
- Pin: `6145917c95108a5524978c01f5bb296534613a17` (HEAD of the existing
  clone `~/workspace/opendms`, `refs/heads/main`, verified equal to pin).
- License: **MIT**, read from `LICENSE` in tree: "MIT License /
  Copyright (c) 2026 OpenDMS Contributors", standard MIT grant, notice
  must be included in all copies/substantial portions.
- Tree: 102 files, 44,371,463 bytes. No file over 95 MB; no chunking.
- Excluded as untracked build artifacts (both in upstream `.gitignore`,
  not part of the pinned source): `node_modules/` (150,591,807 bytes on
  disk) and `dist/` (69,100,149 bytes). npm dependencies are declared in
  `package.json` (three, @dimforge/rapier3d-compat, @mujoco/mujoco,
  jolt-physics, physx-js-webidl, pako; dev: vite, @types/*) and are NOT
  vendored in this tree — they install from npm at build time under
  their own licenses.
- What M-Endorphin takes (ARCHITECTURE.md): the authoring/export spine —
  browser DMS studio (Three.js + WASM physics), four switchable solvers
  (Rapier, PhysX 5, Jolt, MuJoCo), timeline authoring, 1:1-metre BVH and
  skinned-armature GLB export. GTA/Euphoria behaviour authoring/tuning,
  WWE 2K move-recipe authoring, and bail-scene authoring plug into it.
- Largest files: `public/models/sam_human.fbx` 7,884,560;
  `public/motions/Cautious walk with rifle.fbx` 2,386,251;
  `public/models/xbot.fbx` 1,750,032;
  `public/motions/Getup Back Slow.fbx` 1,672,144;
  `public/motions/Sword.fbx` 1,665,652.
- **Unverified third-party asset flag:** `public/models/` (2 FBX,
  9,634,592 bytes) and `public/motions/` (48 files — 27 FBX + 21 BVH —
  32,966,253 bytes) are bundled character/motion assets whose names and
  the README's "Mixamo, Unreal Mannequin, Blender Rigify, and BVH
  skeletons" normalizer note suggest third-party (e.g. Mixamo-style)
  origin. The tree contains no per-asset license, credit, or provenance
  file — only the root MIT LICENSE. Treat these 50 files / 42,600,845
  bytes as unverified: do not redistribute them as MIT until provenance
  is confirmed with upstream or they are replaced with owned assets.

## 2. ReEndorphin — `vendor/reendorphin/`

- Upstream: https://github.com/endorphinwres/ReEndorphin
- Pin: `e721a451343bff084316e2013fcbd52ce7e7253a` (detached HEAD of
  `clones/reendorphin`, verified equal to pin; "Bump version to v2.7.3").
- License: **MIT**, read from `LICENSE` in tree: "MIT License /
  Copyright (c) 2026 ReEndo Contributors", standard MIT grant, notice
  must be included in all copies/substantial portions.
- Tree: 61 files, 2,111,846 bytes. No file over 95 MB; no chunking.
- What M-Endorphin takes (ARCHITECTURE.md): the runner for the real
  NaturalMotion Endorphin Learning Edition 2.7.1 — drop-in 32-bit Vulkan
  viewport renderer + in-memory performance patch (`opengl32.dll`
  replacement), behaviour ground truth beside OpenDMS. It does not touch
  licensing/registration. The Learning Edition binary itself is NOT in
  this tree and was NOT staged.
- Largest files: `third_party/vulkan/include/vulkan/vulkan_core.h`
  552,469; `src/vk_backend.cpp` 166,193; `src/gl_frontend.cpp` 132,468;
  `src/camera_keyframes.h` 121,503; `src/qol_hooks.h` 89,682.
- Third-party flag (verified, not unverified):
  `third_party/vulkan/include/vulkan/` (4 headers, 558,936 bytes) are
  Khronos Vulkan headers; each header carries "Copyright 2014/2015-2026
  The Khronos Group Inc. / SPDX-License-Identifier: Apache-2.0 OR MIT".
  README confirms Apache-2.0. No separate LICENSE file in
  `third_party/`; the SPDX headers are the notice — keep them intact.
- Minor unverified: `assets/` (`ReEndo.ico` 64,161, `ReEndo_Logo.png`
  11,630, `ReEndo_GettingStarted.html` 12,289) — project branding, no
  separate credit; presumed project-own under the root MIT.

## 3. PhySim — `vendor/physim/`

- Upstream: https://github.com/DbrittoRicky/PhySim
- Pin: `72bc276afecaeb8d6a58de2d259ee2a829b18161` (detached HEAD of
  `clones/physim`, verified equal to pin; "Update MLManager.gd").
- License: **GPL-3.0-or-later**. `COPYING.txt` in tree is the verbatim
  GNU GPL Version 3 text (Copyright 2007 Free Software Foundation).
  README License section grants "version 3 of the License, or (at your
  option) any later version". Authors per `AUTHORS.txt`: Tricia Almeida,
  Ricky Dbritto, Steve Miranda, Dhruv Dalvi.
- Tree: 89 files, 38,571,736 bytes. No file over 95 MB; no chunking.
- What M-Endorphin takes (ARCHITECTURE.md): the Godot 4 sandbox/editor
  half of the runtime — runtime grab/move/throw of rigid bodies,
  per-bone ragdoll control, live physics-property editing, fluid
  volumes, ONNX inference. Human Fall Flat grabbing/positioning wires
  onto its runtime grab; Phoria bodies are the grabbed system.
- Largest files: `ML/Models/opus_i_best.onnx` 17,944,969;
  `ML/Models/opus_i_best_fp16.onnx` 8,977,945;
  `ML/Models/sonata2.onnx` 5,099,611; `ML/Models/sonata1.onnx`
  5,084,695; `Physics Objects/Ragdoll/RagdollFinalBackup.glb` 1,229,672.
- **Unverified third-party asset flags:**
  - `ML/Models/` — 4 ONNX model files, 37,107,220 bytes, with no model
    license, training-data provenance, or credit anywhere in the tree.
    Unverified: do not redistribute as GPL-covered project work until
    provenance is confirmed.
  - `Physics Objects/Ragdoll/RagdollFinalBackup.glb` (1,229,672 bytes)
    — bundled ragdoll model, no provenance/credit in tree. Unverified.
  - Missing dependency, not in tree: the Godot ONNX AI Models Loader
    GDExtension (`bin/` folder, gitignored) by mat490, built on ONNX
    Runtime. README says its license is "see upstream repository" and
    that PhySim's GPL covers PhySim's own code only. The ONNX runtime
    path will not run from this tree alone; that dependency and its
    license must be pulled and audited separately before use.

## 4. PhoriaSandbox — `vendor/phoria-sandbox/`

- Upstream: https://github.com/lucsss86/PhoriaSandbox
- Pin: `46a8ac628b941f47d648cf8e35aa1400bfa7e7ff` (cloned this lane to
  `clones/phoria-sandbox`, detached HEAD verified equal to pin;
  "Embed R_4d creator watermark in core controller and add source
  attribution"). Clone was 529 MB on disk including `.git`
  (251,070,945 bytes of git data).
- License: **GPL-3.0**. `LICENSE` in tree is the verbatim GNU GPL
  Version 3 text (35,149 bytes; a second identical copy sits at
  `reference_core/LICENSE`). No "or later" grant was found in the tree;
  README says "See LICENSE (GPL v3)". Attribution: `NOTICE` —
  "Delirium Sandbox / PhoriaSandbox, Originally made by R_4d", and
  explicitly does not claim authorship of third-party engines,
  libraries, models, sounds or other assets. README credits: PVCPC
  (upstream Delirium native physics/behavior engine), ronokopl
  (standalone/no-game work), NaturalMotion (Euphoria, inspiration).
  README also states plainly: "Third-party reference assets and game
  data have their own rights and requirements; the code license does
  not grant rights to redistribute proprietary assets."
- Tree: 3,215 files, 294,373,646 bytes. No file over 95 MB; no
  chunking. Composition highlights: `assets/` 1,853 files /
  176,287,655 bytes; `bin/` 12 files / 82,604,564 bytes;
  `addons/` 157 files / 23,057,948 bytes; `scripts/` 246 files /
  2,310,298 bytes; `tests/` 665 files / 1,000,306 bytes;
  `docs/` 122 files / 6,514,828 bytes.
- What M-Endorphin takes (ARCHITECTURE.md): the Godot 4 active-ragdoll
  runtime — Open Delirium++ (modified native Delirium SDK reconstructing
  Euphoria-style DMS), Animator workflow with muscular keys / pose keys
  / "Physics Here" intervals, recorded physics playback with suffix
  re-simulation. GTA/Euphoria behaviour sets and the GTA bail grammar
  plug into this runtime first. It is not the original proprietary
  Euphoria source and does not claim GTA IV/RDR2 parity.
- Largest files: `bin/libdelirium_skate.so` 38,443,120;
  `assets/offboard/human_poses.f32` 27,069,000;
  `addons/godot_als/character/als_character.glb` 14,839,248;
  `assets/skate3/private/stock/data/anim/OnBoard.abin` 10,783,864;
  `bin/libph_euphoria_runtime.so` 10,764,408;
  `bin/linux/libdelirium_room.so` 9,231,624;
  `assets/skate3/private/stock/skater-collections.json` 8,427,246;
  `bin/libdelirium_room.so` 7,397,840;
  `assets/ost/track-03-a.ostpack` 7,367,134;
  `assets/ost/track-03-b.ostpack` 7,301,538.
- **Unverified third-party / retail-derived asset flags** (the big one
  in this audit — most of this tree's bytes are not clearly the
  project's own GPL code):
  - `assets/skate3/` — 589 files, 46,695,624 bytes, including
    `private/stock/` data and 320 `.abin` animation files tree-wide
    (35,990,992 bytes). Skate 3-derived data; README: "Skate 3 belongs
    to its respective rights holders… not affiliated with EA or
    NaturalMotion." Unverified / retail-derived: do not redistribute
    as GPL project work.
  - `assets/ost/` — 17 files, 58,997,313 bytes (15 `.ostpack`
    soundtrack packs, 58,991,827 bytes). No music license or credit in
    tree. Unverified.
  - `assets/offboard/` — 10 files, 29,787,347 bytes, including
    `human_poses.f32` (27,069,000 bytes). No provenance in tree.
    Unverified.
  - `assets/animations/` — 32 files, 21,104,285 bytes, including
    `clips-gta1040.json` (6,467,792) and `clips.json` (5,932,536):
    GTA-derived clip data, no per-asset license in tree. Unverified /
    retail-derived.
  - `assets/gtaiv/` — 38 files, 828,399 bytes of GTA IV-named data.
    Unverified / retail-derived.
  - `assets/voices/` — 90 files, 1,523,803 bytes of voice audio, no
    credit/license in tree. Unverified.
  - `assets/skins/` — 14 files, 1,077,519 bytes, no provenance.
    Unverified. Root `assets/` files (34 files, 11,216,446 bytes,
    incl. `taxi.glb` 5,884,656) likewise carry no per-asset credit.
  - `bin/` — 12 prebuilt native libraries, 82,604,564 bytes
    (7 `.so` 71,479,680 + 3 `.dll` 11,124,224, plus loaders): the
    Delirium/Open Delirium++ native runtime as binaries. Corresponding
    source lives in the separate `lucsss86/Open-Delirium-PlusPlus` and
    `PVCPC/delirium-physics` repos, NOT in this tree — for GPL
    compliance the coordinator must vendor or reference that source
    alongside any distribution of these binaries.
- Verified third-party inside the tree:
  - `addons/godot_als/` — 152 files, 23,056,615 bytes, **MIT**
    (`addons/godot_als/LICENSE.md`: Copyright (c) 2026 Sixze, Caleb
    Longmire, Doğa Can Yanıkoğlu, and Advanced Locomotion System
    Refactored contributors), including the 14,839,248-byte
    `als_character.glb`. Kenney Prototype Textures inside it are CC0
    (`Kenney_License.txt`, `prototype_CREDITS.txt`).
  - `assets/sfx/` — 95 files, 1,190,918 bytes: Kenney Impact Sounds
    CC0, gunshot recordings CC-BY-3.0 (Copyright (c) 2009 Vincent
    Sevedge) — credits and license texts preserved in
    `assets/sfx/CREDITS.md`, `KENNEY-LICENSE.txt`,
    `GUN-ORIGINAL-LICENSE.txt`. CC-BY attribution must be carried in
    any distribution.

## Coordinator notes

1. Integration target naming in ARCHITECTURE.md is `vendor/OpenDMS/`,
   `vendor/ReEndorphin/`, `vendor/PhySim/`, `vendor/PhoriaSandbox/`;
   staged slugs here are lowercase (`opendms/`, `reendorphin/`,
   `physim/`, `phoria-sandbox/`) per the lane task. Rename on
   integration if the repo wants the architecture spelling.
2. Nothing here was run, built, or installed in this lane — staging,
   hashing, and license reading only. OpenDMS npm dependencies and
   PhySim's ONNX GDExtension `bin/` are not in these trees.
3. The unverified-asset flags above are the redistribution risk list.
   The code licenses (MIT ×2, GPL-3.0-or-later, GPL-3.0) are clean and
   preserved; the flagged asset bytes (OpenDMS `public/` 42.6 MB,
   PhySim ONNX models 37.1 MB, PhoriaSandbox retail-derived/music/
   binary material ~200 MB+) are not cleared by those licenses.


