# OpenDMS wiring into M-Endorphin — Lane F (phase 3)

Owner order 2026-12-15 13:27 (pull in everything, wire it up, our
running/targeting/IK on top) + 13:30 (playable build first, feed the
playable lane, brief). Not pushed; coordinator lands. OpenDMS MIT,
imported never copied (`OD_ROOT` env, default lane-B patched copy in
`../opendms-fixes/opendms`; repoint to `vendor/opendms` after patch lands).

## For the playable lane (import this)

- `src/playable.mjs` — browser-safe. `buildWiredTimeline(OD, THREE, scene)`
  → `{timeline, chars, bake()}`; `exportWired(OD, cache, chars)` → BVH pair
  + armature/scene GLB functions. Usage in file header.
- `src/guideToOpenDMS.mjs` — browser-safe pure functions:
  `positionsToClip()` (our 15-joint positions → OpenDMS 19-bone clip),
  `guideToScene()` (guide JSON → staging + approach clips + behaviour
  layers), `adaptStuntPreset()` (stunt preset + our approach inserted,
  proximity trigger restored). `loadOpenDMS()` is the Node loader.
- Proof it works: `node tools/run_wiring.mjs` (3 bakes + exports + parser
  + backends, ~35 s). Video: `proof/wired-spear.mp4` + contact sheet.

## What the wired path does (headline bake, numbers from the run)

Our prototype spear run 1 (running/targeting) drives OpenDMS bodies as an
animation clip from 5.48 m; guide motion 938 ("Spear opp on Apron",
labelled variant) supplies layer plan/contact/strength/hand-IK targets.
OpenDMS behaviours then fire reactively: reachHold arm wrap F64
(proximity 1.6 m), tackle F81 (proximity 1.25 m — reachable only because
our approach closed the gap; shipped preset could never fire), defender
catchFall F78, attacker catchFall F86, defender hitReaction F101.
Min pelvis distance 0.43 m @F87; defender ends down (pelvis y 0.11,
head y 0.11), attacker down past him. Hands never inside the 0.45 m grab
radius (min 0.73/0.83 m) — grab coupling did NOT engage in this bake;
arm placement into grab range is still our IK problem, stated plainly.
Pure-guide bake (guide approach, 3.0 m): min pelvis 0.28 m, all five
triggers fired. Adapted shipped tackle preset + our approach: tackle
proximity F69, hit/catch F78, min pelvis 0.78 m.

## Inventory + wired-vs-vendored (honest denominators)

Full machine inventory: `proof/inventory.json` (28 src files, 51 behaviour
definitions, 42 category items, 4 offline presets parsed, 16 poses,
48 motion clips, 2 FBX models, props/fluids/materials, Euphoria profiles).

| # | Subsystem (files) | State |
|---|---|---|
| 1 | Behaviours `dms/behaviors.js` (51 defs) | WIRED: tackle/reachHold/hitReaction/catchFall fired in bakes; other 47 catalogue-only, not individually exercised |
| 2 | Timeline/studio bake `dms/timeline.js` | WIRED headless (same engine studio UI drives); studio UI itself (`index.html`+`main.js` 11,942 lines) vendored-only, not re-hosted |
| 3 | Stunt presets `dms/aiStuntDirector.js` offline grammar | WIRED: tackle/shove/trip/balance plans parsed; tackle adapted+baked. Gemini/API path not wired (no key, offline only) |
| 4 | Character + Rapier `core/character.js, physics.js` | WIRED: both actors, all bakes |
| 5 | BVH export `export/exportBVH.js` | WIRED: wired bake pair + prototype run1 pair + guide938 pair, parse-verified |
| 6 | GLB export `export/exportGLB.js` | WIRED: armature (skinned, attacker) + scene (both actors), parse-verified |
| 7 | GLTF export `export/exportGLTF.js` | WIRED (returns binary GLB Blob despite name): 442,292 B, parse-verified |
| 8 | Resample `export/resampleFrames.js` | WIRED: 240→121 frames 60→30 fps |
| 9 | Endorphin parser `parsers/endorphinParser.js` | WIRED on SYNTHETIC samples (no real .ens/.nmc in staged material): zlib+trailer decompress exact, ENS/NMC/NME/NMA parsed, ENS→layers. Real-file validation OPEN |
| 10 | Pose library `parsers/poseLibrary.js` (16 poses) | PARTIAL: enumerated + apply called on live character; not in a bake |
| 11 | Retargeter + Mixamo bridge `parsers/animationRetargeter.js, core/mixamo.js` | PARTIAL: bone-map/name resolution probed; no FBX/BVH clip retargeted end-to-end (48 bundled clips licensing unverified, not redistributed) |
| 12 | MuJoCo backend `core/*Mujoco.js` | PARTIAL: init+step headless OK, MJCF built (14,447 B); no character bake on it |
| 13 | Jolt backend `core/*Jolt.js` | PARTIAL: init+step headless OK; no character bake |
| 14 | PhysX backend `core/*Physx.js` | NOT WIRED headless: Node init fails (`Cannot find package 'env'` from physx wasm); browser route untested here |
| 15 | Props/fluids `core/props.js` | VENDORED-ONLY: catalogued (materials/primitives/fluids), no prop in bakes |
| 16 | Sensors + dynamic balance `core/sensors.js, dynamicBalance.js` | WIRED indirectly: constructed per character, timeline triggers read them |
| 17 | Euphoria brain `dms/euphoriaBrain.js` | PARTIAL: constructed per actor by TimelineEngine, profiles/states catalogued; not driven as a layer |
| 18 | History/sequencer `dms/history.js, sequencer.js` | VENDORED-ONLY: surface catalogued, studio-UI concerns |
| 19 | Text-to-motion / video-to-physics `dms/textToMotionClient.js, parsers/videoToPhysics.js, scripts/*gvhmr*` | VENDORED-ONLY: needs API/sidecar (Windows GVHMR), not run |
| 20 | Character/motion assets `public/models, public/motions` | VENDORED-ONLY: 2 FBX + 48 clips catalogued; licensing unverified |

Score: 9/20 wired end-to-end, 6/20 partial, 5/20 vendored-only.
Guide batch: translator ran on guide938 + 2 guide-bulk guides before that
lane's `guides/` dir was emptied mid-run (0 files at rerun); single-actor
guides handled (defender stance clip). Scene JSONs in `scenes/`.

## Exports (parse-verified independently, `proof/verify.json`)

Wired bake BVH pair 114,319/114,767 B (19 joints, 60 ch, 240 f @60);
armature GLB 133,544 B (1 skin/19 joints); scene GLB 2,097,348 B
(162 nodes, 0 skins — unskinned proxies, as phase 2 found);
exportGLTF GLB 442,292 B. Prototype run1 BVH pair ~60 KB each @30 fps;
guide938 BVH pair ~65 KB each @30 fps.

## Limits / next steps (ranked)

1. Playable lane imports `src/playable.mjs`; bake is ~7 s for 240 f in
   Node, live step is per-frame `stepSingleSimulationFrame` — playable
   should step live, not bake.
2. Hand IK into grab range (<0.45 m): reachHold alone got 0.73 m. Needs
   our guide hand curves driving constraint/reach targets per frame.
3. Real Endorphin file for parser validation; PhysX in browser;
   MuJoCo/Jolt character bakes; retarget one bundled clip end-to-end.
4. Twist is approximate in positionsToClip (positions carry no twist);
   left/right mirrored by axis mapping (stated in code).
