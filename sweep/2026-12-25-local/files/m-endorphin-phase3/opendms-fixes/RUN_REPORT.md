# Lane B report — OpenDMS bug fixes + re-run proof (M-Endorphin phase 3)

Date: 2026-12-15. Output dir: `~/workspace/m-endorphin-phase3/opendms-fixes/`.
Not pushed — integration lane owns repo landing. Docs: `PATCHES.md`
(diffs + reasoning + guide-layer wiring needs), `INVENTORY_WIRED.md`
(everything-inventory, wired vs vendored-only denominators, per-clip
checklist), `opendms-local.patch` (machine-readable diff).

## Verdict in one line

Both bugs fixed with a 2-file minimal diff; the shipped Tackle & Wrap
preset now fires as-is with zero UI edits and reproduces the phase-2
bake **bit-for-bit** (identical sim numbers, byte-identical exports),
and `seek()` went from throwing 60/60 to 0/60 — but the preset still
throws the ragdoll at the ragdoll: no approach, no run, no steering,
one-shot impulse aimed once at launch. Our running/targeting/IK stays
on top, exactly as the owner directed.

## Files changed (in `opendms/`, copied from phase-2 vendor staging)

1. `opendms/src/dms/aiStuntDirector.js` — tackle preset layer
   `triggerType: 'proximity'` + `triggerThreshold: 1.25` →
   `triggerType: 'frame'` (threshold line removed); comment +
   explanation string updated to stop claiming proximity. Root cause:
   `tackle-runup` staging is 3.0 m, proximity needed ≤1.25 m, and
   OpenDMS has no locomotion/approach behaviour at all (51 unique
   behaviour ids checked), so nothing ever closed the gap. Frame
   trigger at the preset's existing startFrame 35 is the minimal
   honest fix; raising the threshold would fake proximity, moving
   staging would kill the run-up geometry, and building approach
   inside OpenDMS contradicts the owner split (our guide layer runs/
   targets, OpenDMS behaviours/studio/export). Proximity code itself
   is correct and remains available once the guide layer closes range.
2. `opendms/src/dms/timeline.js` — `seek()`:
   `updateFluids(f / this.fps)` → `updateFluids(this.currentFrame / this.fps)`.
   `f` was undefined in seek scope; every baked-frame seek posed the
   actors then threw `ReferenceError`, skipping props/constraint/
   trigger restore, and review playback uses the same path.

Nothing else in the tree touched (`diff -ru src/` vs pristine staged
copy = the 49-line `opendms-local.patch`). Tools adapted from phase 2:
`tools/serve.mjs` DIST repointed to this lane's build; `tools/run.mjs`
inspector workaround removed, replaced by an assertion that the tackle
layer ships `triggerType:'frame'`, seek-error counting kept.

## Run method + numbers

Production build (`npm run build`, vite 6.4.4, exit 0, 34.4 s, dist
66 MB, node_modules symlinked from phase-2 clone — build artifacts
removed after the run), served 127.0.0.1, headless Chromium
(playwright-core 1.57.0, SwiftShader), real UI clicks:
`#btn-open-flow-graph` → `#btn-stunt-tackle` → orbit-drag camera →
`#btn-play` bake (40.4 s wall under parallel-lane load) → export
dialog UI downloads → video via app's own `timeline.seek(f)` +
viewport screenshots every 4th frame, ffmpeg encode.
Log `proof/run.log` (677 s total, screenshot-bound), `proof/run-log.json`.

- Tackle layer as shipped: trigger `frame`, F35–155, grab `actor-1`.
  No inspector edit performed.
- Bake 240 frames @60 fps, deterministic: min pelvis distance
  0.218 m @F120, Enemy hand→Hero pelvis min L 0.239 m / R 0.328 m
  (grab engage <0.45 m), reactive triggers at F87/F91. Identical to
  phase 2 to the millimetre.
- Seek errors: **0/60** (phase 2: 60/60 threw).
- One pre-existing page error during bake remains, out of scope:
  `p.computeLineDistances is not a function` (trajectory line; bake
  completes, cache full — same as phase 2).

## Video proof (checked by eye, side by side vs phase 2)

`proof/opendms-tackle.mp4` — 444×454, 15 fps, 60 frames, 4.000 s,
136,619 bytes, H.264. Frame-stepped render of baked sim state, not a
realtime recording (SwiftShader). `proof/contact-sheet.jpg` (8 tiles,
video n=0,10,20,28,35,43,50,59) read by eye and compared with the
phase-2 sheet: same action, same framing class — (1) both standing
apart, orange Enemy at left edge, blue Hero right; (2) Enemy closing;
(3) contact, Enemy inverted legs-up driving into Hero, Hero tipping;
(4) both down; (5–8) prone pile, Enemy on top, static last ~1.2 s.
Limits unchanged from phase 2: dark mannequins on dark floor, small
in frame, gizmo arrows + telemetry pills visible, Enemy clipped at
left edge in tile 1. Proves approach-by-dive/contact/fall; not a
beauty shot, and it visibly is not a run-up — Enemy stands still,
then launches.

## Export verification (independent parser, `proof/verify.json`)

All four exports **byte-identical to phase 2** (SHA256 match), which
is the strongest proof the patch = the manual workaround, no drift:

| File | Bytes | Verified |
|---|---|---|
| `exports/opendms-tackle-hero_actor1_60fps.bvh` | 113,523 | 19 joints + 5 End Sites, 60 ch, 240 fr, 0.016667 s, 46/60 moving, finite, root (0,0.949,1.501)→(−0.034,0.107,2.742), sha256 `2b746ca8…c266c4bce` |
| `exports/opendms-tackle-enemy_actor2_60fps.bvh` | 115,482 | same skeleton, 47/60 moving, root y 0.223–1.271, z −1.552→2.680, sha256 `98295b48…87142` |
| `exports/opendms-tackle-scene_60fps.glb` | 2,097,556 | glTF 2.0, 162 nodes, 110 meshes, 0 skins, 1 anim 76 ch, 3.983 s, sha256 `55350b5d…a766` |
| `exports/opendms-tackle-hero_armature_60fps.glb` | 133,668 | 21 nodes, 1 skin/19 joints, 1 anim 20 ch, 3.983 s, sha256 `4154324e…f7ae` |

Per-clip checklist (standing rule 2026-12-15) done in
`INVENTORY_WIRED.md`: hit branch (not miss/reversal), matched
Hero/Enemy pair from one bake, facing verified, alignment exact vs
staging, eye-checked vs phase 2. Bundled 48 `public/motions/` clips:
checklist NOT done + license unverified — none pulled or wired.

## Everything-inventory denominators (owner order 13:27, detail in INVENTORY_WIRED.md)

18 subsystems counted from the actual tree (25 src modules, 33,209
lines): **5/18 proven** end-to-end by us (timeline/layers, studio
path, Rapier, BVH, GLB), **2/18 partial** (behaviours 5/51 ids,
presets 1/11), **8/18 in-app reachable but untested** (PhysX, Jolt,
MuJoCo, GLTF export, Endorphin .ens/.nmc/.nme/.nma parser, pose
library/Mixamo bridge, props/fluids, Euphoria brain/history),
**3/18 vendored-only/blocked** (online AI director = API key;
bundled motions/models = license unverified; video-to-physics/
text-to-motion/sequencer/GVHMR = sidecar/API/orphan code).
**Wired into M-Endorphin prototype/guide: 0/18** as of writing (repo
vendor is a README row; parallel wiring lane owns moving that number,
this lane's patch + inventory are its inputs).

## What wiring our IK guide layer needs (summary, full text in PATCHES.md)

Entry point is the behaviour **layer** (`timeline.addLayer` with
explicit `targetActorId`/`targetBone` — default auto-targets "the
other actor", dead at >2 actors). Guide layer owns run/closing/
facing/hand placement, then frame-triggers the behaviour or crosses a
proximity threshold it actually reaches. Tackle/jumpDive/shove are
one-shot impulses aimed at launch-frame target position; arms are
static pose targets — arm-fork/wrap IK must layer on top, reusing the
grab coupling (850 N/m spring, engage <0.45 m) as contact glue.
Stiffness hooks exist (`intensity`/`muscleStrength`/`bodyStiffness`/
`damping`/`ragdoll` layers) but per-joint/per-phase stiffness from
our move data has no input yet — new wiring in `behaviors.js`, not a
preset tweak.

## Limits

Only tackle preset + seek re-run; other presets/backends/parser
untested (inventory says so per subsystem). `dist/` and node_modules
symlinks removed post-run; coordinator lands patch + docs +
proof/exports and rebuilds in repo. Directory is 47 MB, mostly the
staged `opendms/` copy incl. license-flagged `public/` assets —
flagged, not cleared.

## Ranked next steps for coordinator

1. Land `opendms-local.patch` into `vendor/opendms/` with the vendor
   tree (wiring lane) — preset fires + seek works is the floor for
   everything else.
2. Guide-layer wiring per PATCHES.md: explicit targetActorId/Bone,
   guide-owned approach, frame/proximity fire decision, arm IK over
   grab coupling.
3. One headless bake per remaining preset (10) and per physics
   backend (3) with the existing driver pattern before claiming them.
4. Feed Endorphin parser a real LE 2.7.1 .ens/.nmc file — unlocks
   subsystem 13 in one test.
5. Clear/replace bundled motions+models licensing before any asset
   from `public/` enters repo or game.
