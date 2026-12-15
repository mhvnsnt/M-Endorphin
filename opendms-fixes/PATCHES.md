# OpenDMS local patches — M-Endorphin phase 3, Lane B

Date: 2026-12-15. Base: renderJAB/OpenDMS, MIT, pin
`6145917c95108a5524978c01f5bb296534613a17`, copied from phase-2 vendor
staging `~/workspace/m-endorphin-phase2/vendor-stage/vendor/opendms/`
into `opendms/` here. Two bugs fixed, minimal diff, nothing else touched.
Machine-readable diff: `opendms-local.patch` (49 lines, `diff -ru` of
`src/` against the pristine staged copy). Not pushed — integration lane
owns repo landing; coordinator applies `opendms-local.patch` (or copies
the two changed files) into `vendor/opendms/`.

## Patch 1 — shipped Tackle & Wrap preset can never fire

File: `opendms/src/dms/aiStuntDirector.js` (tackle branch of the offline
stunt grammar, the layer behind `#btn-stunt-tackle`).

Root cause, all three parts in shipped code:

- Preset staged the actors with `tackle-runup` (`src/main.js`
  `applyStagingPreset`): Hero z=+1.5, Enemy z=-1.5 → pelvis distance 3.0 m.
- The tackle layer shipped `triggerType: 'proximity'`,
  `triggerThreshold: 1.25`. `timeline.js evaluateLayerTriggers`
  proximity case fires only when pelvis distance ≤ threshold, and
  `isLayerActiveAtFrame` keeps a reactive layer inactive until triggered.
- No layer in the preset (or anywhere in `behaviors.js` — there is no
  run/locomotion/approach behaviour in OpenDMS at all; the catalogue is
  balance, falls, arms, jump/dive, tackle, shove, reach/look, ragdoll)
  ever closes the 3.0 m gap. Enemy stands in `idleStance`, Hero stands
  in `idleStance`, tackle never activates. Dead preset out of the box.

Fix (chosen minimal, and deliberately NOT an approach system):

```diff
-      // Actor 2 Tackle Charge (Reactive Event-Driven Proximity Trigger & 2-Way Contact Grab)
+      // Actor 2 Tackle Charge (fixed-frame launch at startFrame & 2-Way Contact Grab).
+      // Local patch (M-Endorphin phase 3, see PATCHES.md): was triggerType
+      // 'proximity' threshold 1.25m, but 'tackle-runup' staging puts the
+      // actors 3.0m apart and no layer approaches, so it could never fire.
+      // No locomotion/approach behaviour exists in OpenDMS to close the gap;
+      // the tackle dive impulse itself covers the 3.0m. Proximity remains
+      // available in the inspector for scenes staged inside the threshold.
       plan.layers.push({
         ...
         color: '#dc2626',
-        triggerType: 'proximity',
-        triggerThreshold: 1.25,
+        triggerType: 'frame',
         triggerTarget: 'actor-1',
         grabTarget: 'actor-1',
         grabBodyPart: 'Pelvis',
         grabBreakForce: 520.0
       });
```

Plus the preset's explanation string updated from "dynamic
proximity-triggered tackle" to "frame-triggered diving tackle at its
start frame" so the UI stops claiming a mechanism that is not running.

Why frame trigger and not the alternatives:

- Raising the threshold to ≥3.0 m would fire at the same start frame
  while pretending to be proximity, and breaks again the moment staging
  distance changes. Dishonest and fragile.
- Moving staging inside 1.25 m destroys the run-up the preset is named
  for and changes the dive geometry the impulse was tuned for.
- Adding an approach/run behaviour inside OpenDMS is a new system, not a
  bug fix — and per owner verdict (2026-12-15) running/targeting/IK is
  OUR guide layer's job and stays on top; OpenDMS contributes
  behaviours/studio/export. The correct integration shape is: guide
  layer runs/targets, then fires the OpenDMS tackle behaviour layer
  (frame trigger, or proximity once the guide layer has closed inside
  the threshold — proximity itself works, it was only mis-staged here).
- Frame trigger at the preset's existing `startFrame` (35) is exactly
  what the phase-2 lane did by hand in the inspector to get a working
  run, so the patched preset reproduces the phase-2 bake bit-for-bit
  (proven below: identical sim numbers, byte-identical exports).

What the fixed preset still is (honest): Enemy stands still until
F35, then one pelvis+upper-spine impulse (200/230 × intensity 1.1,
`behaviors.js` tackle impulse) aimed once at the Hero's UpperSpine
position at launch (`timeline.js` auto-resolves `targetPos` to the
other actor each frame, but the impulse is one-shot — no steering, no
re-aim, no run-up gait, no arm-fork/wrap IK signature; arms are a fixed
pose target). It is still "throw the ragdoll at the ragdoll", now
without needing a manual inspector fix first. The 2-way grab coupling
(spring-damper hand→pelvis, engage <0.45 m) and Hero hitReaction /
catchFall reactive layers are unchanged and do engage.

## Patch 2 — `timeline.seek()` throws on every baked frame

File: `opendms/src/dms/timeline.js`, `seek(frameIdx)`, baked-cache branch.

```diff
       if (this.propsManager && typeof this.propsManager.updateFluids === 'function') {
-        this.propsManager.updateFluids(f / this.fps);
+        this.propsManager.updateFluids(this.currentFrame / this.fps);
       }
```

Root cause: `f` is not defined in `seek()` scope (the parameter is
`frameIdx`, clamped into `this.currentFrame` at entry). Every seek into
a baked frame posed the actors, then threw
`ReferenceError: f is not defined`, skipping the props/constraint/
trigger-state restore below it. Review playback (`isPlaying`) drives
the same `seek()`, so in-app playback review was broken the same way.
The other two `updateFluids(simTime)` call sites in the same file
(lines ~170, ~1438) already pass a defined variable; this was the only
bad one. `this.currentFrame / this.fps` matches the intended sim time
in seconds (`props.js updateFluids(simTime = 0)`).

## Re-run proof (patched build, preset as shipped, zero UI edits)

Method: phase-2 route — `npm run build` (vite 6.4.4, exit 0, 34.4 s,
`dist/` 66 MB; `node_modules` symlinked from the phase-2 clone, no
reinstall), served on 127.0.0.1 (`tools/serve.mjs`, DIST repointed to
this lane's build), headless Chromium
(`~/.cache/ms-playwright/chromium-1259`, playwright-core 1.57.0,
SwiftShader WebGL), real UI clicks only: `#btn-open-flow-graph` →
`#btn-stunt-tackle` → orbit-drag camera → `#btn-play` bake → export
dialog UI downloads → video frames via the app's own
`window.timeline.seek(f)` + viewport screenshots, ffmpeg encode.
Driver: `tools/run.mjs` (phase-2 driver with the inspector workaround
removed and replaced by an assertion that the tackle layer ships
`triggerType: 'frame'`; seek-error counting kept, now expecting 0).
Log: `proof/run.log`, machine log `proof/run-log.json`.

Results (numbers from the run, see `proof/sim-summary.json`):

- Tackle layer as shipped: `triggerType 'frame'`, startFrame 35,
  endFrame 155, `grabTarget 'actor-1'` — no inspector edit performed.
- Bake: 240 frames @ 60 fps, deterministic. Min pelvis distance
  0.218 m @F120; Enemy hand→Hero pelvis min LeftHand 0.239 m,
  RightHand 0.328 m (inside 0.45 m grab-engage radius). Identical to
  phase 2 to the millimetre — the patch makes the shipped preset do
  what phase 2 had to force by hand, nothing more, nothing less.
- Seek: 0 errors across all 60 frame-stepped seeks (phase 2: 60/60
  threw). Playback-review path fixed with it.
- Exports via export-dialog UI, independent Python parse-verify
  (`tools/verify_exports.py`, output `proof/verify.json`), all four
  **byte-identical to the phase-2 exports** (SHA256 match):
  - `exports/opendms-tackle-hero_actor1_60fps.bvh` 113,523 B,
    sha256 `2b746ca8…c266c4bce` — 19 joints + 5 End Sites, 60 channels,
    240 frames, Frame Time 0.016667 s, 46/60 channels moving, finite.
  - `exports/opendms-tackle-enemy_actor2_60fps.bvh` 115,482 B,
    sha256 `98295b48…87142` — same skeleton, 47/60 moving,
    root y 0.223–1.271 m (dive peak), z −1.552→2.680 m.
  - `exports/opendms-tackle-scene_60fps.glb` 2,097,556 B,
    sha256 `55350b5d…a766` — glTF 2.0, 162 nodes, 110 meshes, 0 skins
    (unskinned proxy segments, as phase 2 found), 1 animation,
    76 channels (38 T + 38 R), 3.983 s.
  - `exports/opendms-tackle-hero_armature_60fps.glb` 133,668 B,
    sha256 `4154324e…f7ae` — 21 nodes, 1 mesh, 1 skin / 19 joints,
    1 animation, 20 channels (1 T + 19 R), 3.983 s. Hero only.
- Video: `proof/opendms-tackle.mp4` + `proof/contact-sheet.jpg`
  (frame-stepped render of baked sim state, every 4th frame @60 fps →
  15 fps, not a realtime recording; SwiftShader). Checked by eye —
  see RUN_REPORT.md in this directory for what it shows.

## What wiring our IK guide layer needs into OpenDMS behaviours

For the integration lane, from reading the actual code:

1. **Entry point is the layer, not the behaviour.** A behaviour layer
   (`timeline.addLayer({type:'BEHAVIOR', behavior:'tackle', actorId,
   startFrame, endFrame, intensity, speed, triggerType, grabTarget,
   grabBodyPart, grabBreakForce, targetActorId, targetBone})`) is the
   unit the guide layer should create/fire. `targetActorId` +
   `targetBone` (default `UpperSpine`) are honoured by the target
   resolver in `timeline.js`; without them it auto-targets "the other
   actor", which will not survive >2 actors.
2. **Approach/targeting must happen before the layer fires.** OpenDMS
   has no locomotion, steering, or re-aim: tackle/jumpDive/shove are
   one-shot impulses aimed at the target's position on the trigger
   frame, plus fixed joint pose targets. Our guide layer owns the run,
   the closing distance, facing, and the decision of when contact range
   is reached; then either (a) frame-trigger the behaviour layer at
   that moment, or (b) keep `triggerType:'proximity'` with a threshold
   the guide layer actually crosses — proximity evaluation itself is
   correct code, it was only the preset staging that made it
   unreachable.
3. **Arm IK is not in the tackle behaviour.** Arms get static pose
   targets (`behaviors.js` tackle branch: shoulder Euler targets +
   elbow flexion, aim pitch/yaw bias only). The spear arm-fork/wrap
   signature must be layered on top by our IK (guide-data arm targets
   driving the same joints, or a `reachHold`/constraint layer pair
   hand→target-body-part). The existing grab coupling
   (`enforceDynamicTwoWayGrabs`, spring 850 N/m, damping 45, engage
   <0.45 m, break force per layer) is the contact glue to reuse, but
   hand placement into engage range is the guide layer's problem.
4. **Stiffness spectrum hook exists but is coarse.** Behaviour
   `intensity`/`muscleStrength`/layer weight scale joint pose-target
   gains; `bodyStiffness`, `damping`, `ragdoll` layers exist for the
   stiff↔ragdoll slide. Per-joint, per-phase stiffness from our move
   data has no input yet — that is new wiring in `behaviors.js`
   weight/gain computation, not a preset tweak.
5. **Export path is ready as-is.** BVH pair (one file per actor,
   meters, 60 fps, ZXY) + skinned armature GLB (single actor) +
   unskinned scene GLB. Known export limits from phase 2 unchanged:
   BVH "both actors" silently exports actor-1; armature GLB is
   single-actor; scene GLB has no skin.

## Limits of this lane

- Only the tackle preset + seek path re-run; other backends
  (PhysX/Jolt/MuJoCo), other presets, and the `computeLineDistances`
  page error during bake (phase-2 wall 3, bake still completes) were
  not touched — out of the two-bug scope.
- `dist/` (66 MB) and the `node_modules` symlinks in this directory
  are build artifacts for the re-run, not deliverables; coordinator
  should land only the patch + docs + proof/exports, and rebuild from
  source in the repo.
- Bundled FBX models/motions licensing still unverified (phase-2
  flag); nothing here redistributes them beyond the staged copy.
