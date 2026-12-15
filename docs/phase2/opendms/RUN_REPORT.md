# OpenDMS run/export/video — Lane B report (M-Endorphin phase 2)

Date: 2026-12-15. Owner go-ahead 11:18 CST ("Go ahead: process and run the
four GitHub projects in M-Endorphin") after execution-risk flag.
Source: renderJAB/OpenDMS, MIT, pin 6145917c95108a5524978c01f5bb296534613a17,
clone at `~/workspace/opendms` (read + built there; no source edits).
Lane dir: `~/workspace/m-endorphin-phase2/opendms/`. Repo `~/workspace/m-endorphin/`
not touched.

## Verdict in one line

OpenDMS **runs, tackles with grab coupling, and exports real BVH + GLB** —
but its shipped tackle preset is broken out of the box (proximity trigger
that can never fire from its own staging), its seek/playback path throws,
and the scene GLB is unskinned proxy meshes (only the separate armature
GLB is skinned, single-actor). All numbers below are from the actual run.

## Exact steps (reproducible)

1. `cd ~/workspace/opendms && npm install` — 28 packages, exit 0
   (log: `npm-install.log`). Node v24.22.1, npm 10.9.4.
2. `npm run build` — vite 6.4.4 production build, exit 0, 1m29s,
   `dist/` 66 MB (index JS 9.98 MB, MuJoCo wasm 10.9 MB, PhysX wasm 5.4 MB;
   warnings: `node:module` externalized for jolt/mujoco). Log: `build.log`.
   Dev server not used (its vite plugin auto-starts a Windows GVHMR sidecar
   if present; production build + static serve is the clean route).
3. Served `dist/` on 127.0.0.1 (lane `tools/serve.mjs`), drove it in headless
   Chromium (`~/.cache/ms-playwright/chromium-1259`, the phase-1 prototype
   route) via playwright-core 1.57.0 installed in the lane, SwiftShader WebGL
   (`--use-angle=swiftshader --enable-unsafe-swiftshader`), viewport 1280x720.
   Driver: `tools/run.mjs`; final successful run log `proof/run7.log`
   (earlier runs run.log/run2-6.log kept — see Walls).
4. **Real UI automation** (Playwright mouse/keyboard clicks on the app's own
   controls, no simulation re-implementation anywhere):
   - Click `#btn-open-flow-graph`, click `#btn-stunt-tackle`
     ("Tackle and wrap takedown between Hero and Enemy", offline grammar
     AI stunt director, no API key). This spawned Actor 2, applied
     tackle-runup staging (Hero z=+1.5, Enemy z=-1.5, 3.0 m apart), and
     created 8 layers including Enemy `tackle` F35-155 with
     `grabTarget=actor-1`, grab body part Pelvis, break force 520 N,
     trigger `proximity` threshold 1.25 m; Hero hitReaction (impact, 30 N)
     and catchFall (loss_of_balance) layers. (Note: preset did not clear
     the default Hero idle/catchFall/ragdoll layers; they stayed in.)
   - **Workaround (app's own inspector):** selected the tackle clip in the
     timeline and set Activation Trigger `proximity -> Fixed Frame Timeline`.
     Reason: shipped preset can never fire — trigger needs pelvis distance
     ≤1.25 m, staging is 3.0 m, and no layer makes anyone approach
     (code: `timeline.js evaluateLayerTriggers` proximity case;
     `aiStuntDirector.js` tackle plan; `main.js applyStagingPreset`).
     Grab checkbox verified checked. Everything else left at preset values
     (intensity 110%).
   - Minimized viewport overlays via their own buttons' DOM click handlers
     (Playwright clicks timed out — buttons covered by telemetry pills;
     stated plainly, this is the one non-mouse UI step besides seek below).
   - Orbit-dragged camera (115 px mouse drag + wheel dolly-out), closed
     inspector panel.
   - Clicked `#btn-play` ("▶ Simulate & Play") — app baked the timeline
     (Rapier 3D default engine). Bake wall time varied 24-237 s across runs
     purely with machine load (SwiftShader); sim itself is fixed-step.
     Deterministic: identical summary numbers on every bake.
5. **Exports via the app's export dialog UI** (`#btn-timeline-open-export`,
   format/actor radios, `#btn-export-confirm`, browser downloads saved):
   BVH Hero, BVH Enemy, scene GLB (both actors), armature GLB (Hero).
   Output FPS left at "Match Simulation (60 fps)", scale 1.0.
6. **Video from actual sim state:** for sim frames 0,4,8,...,236 (every 4th
   @60 fps) called the app's own `window.timeline.seek(f)` hook, waited two
   animation frames, screenshot the viewport clip; ffmpeg libx264 encode.
   This is a frame-stepped render of the baked simulation, **not** a realtime
   screen recording (realtime playback under SwiftShader runs far below
   realtime). Seek throws on every frame after posing the actors — see Walls.

## Interaction numbers (from baked sim cache, `proof/sim-summary.json`)

- 240 frames @ 60 fps = 3.983 s; 19 bodies per actor
  (Pelvis, LowerSpine, UpperSpine, Neck, Head, bilateral
  Shoulder/UpperArm/Forearm/Hand, Thigh/Calf/Foot).
- Start: Hero pelvis (0, 0.95, 1.50), Enemy pelvis (0, 0.95, -1.50), dist 3.00 m.
- Enemy dive: pelvis y peaks 1.26 m @F60, z -1.54 -> 0.42 by F70.
- Contact: pelvis distance 0.67 m @F80, 0.24 m @F110,
  **minimum 0.218 m @F120**. Enemy hand to Hero pelvis minimum:
  LeftHand 0.239 m, RightHand 0.328 m — inside the app's 0.45 m
  grab-engage radius (`enforceDynamicTwoWayGrabs`), so the 2-way grab
  coupling engages.
- Hero knocked down/back: pelvis y 0.95 -> 0.11, z 1.50 -> 2.74,
  head y 1.61 -> 0.11 by F100. Enemy ends prone on top:
  pelvis (-0.25, 0.22, 2.68), head y 0.11. Both motionless F170-239
  (dead tail ~1.2 s; no get-up in this preset).
- Reactive triggers fired during bake: two layer triggers recorded at
  F87 and F91 (hitReaction/catchFall window).

## Export parse-verification (independent Python parser, `tools/verify_exports.py`, output `proof/verify.json`)

No OpenDMS code used for verification; BVH hierarchy/channels/motion rows
and GLB header/chunks/JSON/accessors parsed from scratch.

| File | Bytes | Contents verified |
|---|---|---|
| `exports/opendms-tackle-hero_actor1_60fps.bvh` | 113,523 | 19 joints + 5 End Sites, 60 channels (6 root + 18x3), 240 frames, Frame Time 0.016667 s, duration 3.983 s, all values finite, 46/60 channels move >1 unit/deg, root y 0.099-0.949 m, root z 1.501-2.750 m, root start (0,0.949,1.501) end (-0.034,0.107,2.742) |
| `exports/opendms-tackle-enemy_actor2_60fps.bvh` | 115,482 | Same skeleton/channels/frames/timing, 47/60 channels moving, root y 0.223-1.271 m (dive peak), root z -1.552-2.680 m, start (0,0.949,-1.500) end (-0.248,0.223,2.679) |
| `exports/opendms-tackle-scene_60fps.glb` | 2,097,556 | glTF 2.0 (THREE.GLTFExporter r170), JSON chunk 187,080 B + BIN 1,910,448 B, header length == file size, 162 nodes, 110 meshes, **0 skins**, 1 animation `OpenDMS_Simulation`: 76 channels/samplers (38 translation + 38 rotation = 19 bodies x 2 actors), duration 3.983 s |
| `exports/opendms-tackle-hero_armature_60fps.glb` | 133,668 | glTF 2.0, JSON 14,128 B + BIN 119,512 B, 21 nodes, 1 mesh, **1 skin with 19 joints**, 1 animation `OpenDMS_Armature_Motion`: 20 channels/samplers (1 translation + 19 rotation), duration 3.983 s. Hero only — armature export is single-actor |

All four files << 95 MB; no manifest/chunking needed.
SHA256: hero BVH `2b746ca8...c266c4bce`, enemy BVH `98295b48...87142`,
scene GLB `55350b5d...766`, armature GLB `4154324e...ae7ae`
(full hashes in lane log; recompute with `sha256sum exports/*`).

BVH note: one file per actor (export dialog "Full Scene / Both" silently
exports actor-1 only for BVH — `executeExportFromModal` maps `all` ->
`actor-1`). Root motion is in meters, matching sim cache exactly.

## Video proof (checked by eye)

- `proof/opendms-tackle.mp4` — 444x454, 15 fps, 60 frames, 4.000 s,
  134,587 bytes, H.264 yuv420p. Capture method above (seek + viewport
  screenshot every 4th sim frame; 15 fps because a screenshot costs
  ~1-20 s under SwiftShader/machine load).
- `proof/contact-sheet.jpg` — 8 frames (video n=0,10,20,28,35,43,50,59),
  read by eye: (1) both mannequins standing apart, orange Enemy left,
  blue Hero right; (2) Enemy closing; (3) contact — Enemy inverted
  (legs up) driving into Hero, Hero tipping; (4) both down;
  (5-8) both prone in a pile, Enemy on top. Two characters, tackle
  contact, and fall are all visible. Limits: dark mannequins on dark
  floor, small in frame, transform gizmo arrows visible, telemetry pills
  across the top, last ~1.2 s static. It proves movement/contact/fall;
  it is not a beauty shot.

## Walls hit + workarounds attempted (all in lane logs)

1. **Shipped tackle preset never triggers** (proximity 1.25 m vs 3.0 m
   staging, no approach). Workaround: inspector trigger -> Fixed Frame.
   This is the single most important integration finding: preset needs
   either closer staging, an approach/run layer, or frame trigger.
2. **`timeline.seek()` throws every call**: `ReferenceError: f is not
   defined` at `propsManager.updateFluids(f / this.fps)` in
   `src/dms/timeline.js seek()` — actors are posed before the throw, so
   frame-stepped capture works if the error is caught (60/60 seeks threw).
   Review playback (`isPlaying`) uses the same seek, so in-app playback
   review is presumably broken the same way. One-line fix upstream/coordinator.
3. **Page error during bake**: `p.computeLineDistances is not a function`
   near end of bake (trajectory line); bake still completes, cache full.
4. **THREE.BufferGeometry warnings** spammed every frame (points buffer
   too small) and one 404 resource on load; neither blocked the run.
5. **Headless performance**: app main thread saturates under SwiftShader;
   screenshots 1-146 s each depending on machine load (load avg peaked
   ~12 from parallel lanes), Playwright click-stability timeouts on
   timeline clip / export confirm (worked around with force clicks on the
   same controls), canvas `toDataURL` is blank (preserveDrawingBuffer
   false — tested, `tools/captest.mjs`), CDP screenshot no faster.
   Bake itself: 24 s unloaded. On a real GPU this should all be realtime;
   not verified here (no GPU in VM).
6. **Export dialog BVH "both"** silently single-actor (above); armature
   GLB single-actor; scene GLB unskinned (110 proxy segment meshes
   keyframed, no skin) despite README "skinned armature" claim — that
   claim is true only of the armature export.
7. Camera framing: first capture had inspector panel covering half the
   viewport and action exiting frame; fixed by closing inspector,
   orbit+dolly-out, re-measuring viewport before capture. Final frame
   width 445 px (odd) broke libx264; cropped 1 px in encode (now in
   `tools/run.mjs`).

## Honest limits vs real Endorphin

- Behaviour depth is preset/pose+impulse level: tackle = joint pose targets
  + one pelvis/spine impulse toward target + spring-damper hand-to-pelvis
  grab (850 N/m, 45 damping, engage <0.45 m). It reads as a diving tackle
  with wrap contact and a shared fall, but there is no run-up gait, no
  arm-fork/wrap IK signature, no struggle/recovery/get-up in this preset,
  and the pair freezes prone for the last third. Endorphin's tuned
  behaviour library this is not — yet.
- Only Rapier backend exercised (app default). PhysX/Jolt/MuJoCo switchable
  backends, mocap retargeting, 48-clip library, flow graph editing,
  Euphoria brain sandbox, and AI director beyond the offline preset were
  **not** tested in this lane.
- Bundled FBX models/motion clips licensing still unverified (per prior
  report); exports here contain only the procedural mannequin + sim motion.
- Deterministic bake (same numbers every run) — good for a move-creation
  pipeline, means variation must come from parameter/staging changes.

## Deliverables

- `proof/opendms-tackle.mp4`, `proof/contact-sheet.jpg`,
  `proof/sim-summary.json`, `proof/verify.json`, `proof/run7.log`
  (+ run.log/run2-6.log, probe.log), `proof/staged-side.png`
- `exports/` — 2x BVH, scene GLB, armature GLB (table above)
- `tools/run.mjs` (full driver), `tools/serve.mjs`,
  `tools/verify_exports.py`, `tools/probe.mjs`, `tools/captest.mjs`
- `RUN_REPORT.md` (this file), `build.log`, `npm-install.log`

## Ranked next steps for coordinator

1. Fix the two one-liners in vendor staging: tackle preset trigger/staging
   mismatch, and `seek()` undefined `f`. Both block the headline workflow.
2. Wire BVH pair + armature GLB into Bannon/XXXSL import test (19-bone,
   meter scale, 60 fps — check axis/rotation order ZXY on import).
3. Test other physics backends + a second behaviour family (shove/stepping
   recovery, catchFall) before claiming DMS parity anywhere.
4. If video proof quality matters for owner review, re-capture on GPU or
   render the scene GLB in the prototype viewer at 30-60 fps.
