# OpenDMS everything-inventory — wired vs vendored-only (phase 3, Lane B)

Date: 2026-12-15. Owner order 13:27 CST: pull EVERYTHING from OpenDMS
and wire it up, not just vendor — behaviours, presets, studio/timeline,
physics backends, BVH/GLB export, Endorphin parser, wired into
prototype/guide layer, our running/targeting/IK on top. A parallel
wiring lane runs the actual prototype/guide integration; this lane
(bug fixes + re-run proof) supplies the honest inventory that lane and
the coordinator measure against, plus the two patches in PATCHES.md.
Nothing here is pushed; integration lane owns repo landing.

Base: renderJAB/OpenDMS MIT pin
`6145917c95108a5524978c01f5bb296534613a17`, 102 files, 44,371,463 bytes
staged (phase-2 manifest), `src/` 25 JS modules / 33,209 lines
(`main.js` alone 11,942). In the M-Endorphin repo today
(`~/workspace/m-endorphin/`) OpenDMS is a row in `vendor/README.md`
only — vendor tree itself not yet landed there, prototype mentions it
in a comment, zero code imports. So "wired into M-Endorphin" is
currently 0 subsystems; what exists is: staged vendor copy (phase 2),
this patched copy + proven run (phase 3 Lane B), and the parallel
wiring lane's in-flight work (not counted here until it lands/proves).

## Denominator and status key

18 subsystems (rows below). Status per subsystem, from code reading +
what our runs actually exercised:

- **PROVEN** — exercised end-to-end in phase-2/3 runs with numbers/video.
- **IN-APP, UNTESTED** — reachable in the studio UI / imported by
  `main.js`, never exercised by us. Vendored and runnable in
  principle, not wired into prototype/guide, not proof.
- **VENDORED-ONLY / BLOCKED** — orphaned code, needs sidecar/API
  key/Windows, or license-unverified assets. Must not be claimed.

## The 18 subsystems

| # | Subsystem (source) | What it is | Status |
|---|---|---|---|
| 1 | Behaviour catalogue + engine (`src/dms/behaviors.js`, 2,781 lines) | 52 definition entries / 51 unique ids (duplicate `balanceWithProps` key): effects 5, protective 14, arms 14, locomotion 10, legs 4, agony 4, balance 1. Joint pose targets + one-shot impulses; NO locomotion/run/steering behaviour exists | PARTIAL PROVEN: tackle, idleStance, hitReaction, catchFall, ragdoll layers ran in the tackle bake (5/51 ids). Other 46 ids IN-APP, UNTESTED |
| 2 | Timeline / layer engine (`src/dms/timeline.js`, 2,664) | Layer types BEHAVIOR/ANIMATION/PERTURBATION/CONSTRAINT/ACTIVE_POSE/SEVER/SIMULATION, reactive triggers (frame/impact/proximity/loss_of_balance/ground_contact), grab coupling, bake cache, seek | PROVEN for BEHAVIOR layers + impact/loss_of_balance triggers + grab + bake + seek (patched). Proximity trigger code correct but preset mis-staged (patched to frame). ANIMATION/PERTURBATION/CONSTRAINT/SEVER/SIMULATION layers IN-APP, UNTESTED |
| 3 | Studio UI (`src/main.js` 11,942 + `index.html`) | Viewport, timeline editor, inspector, flow graph, staging presets, export dialog, telemetry/HUD | PROVEN for flow-graph→stunt preset→bake→export dialog path. Rest IN-APP, UNTESTED |
| 4 | Stunt presets (`aiStuntDirector.js` offline grammar + `main.js` preset buttons) | Stunt buttons: tackle, shove, trip. Preset buttons: dive-tackle, idle-stance, jog-hit, ragdoll, storm-fluid, walk-stumble, walk-trip, stalk-trip (8) | PROVEN: tackle & wrap only (patched). Other 2 stunt + 8 presets IN-APP, UNTESTED |
| 5 | AI stunt director online path (`aiStuntDirector.js`) | Gemini API-key prompt→layers | VENDORED-ONLY (needs API key; offline grammar is what we ran) |
| 6 | Physics backend Rapier (`core/physics.js` + `core/character.js` 2,004) | Default engine, 19-body character, balance/sensors (`dynamicBalance.js`, `sensors.js`) | PROVEN (both bakes) |
| 7 | Physics backend PhysX (`physicsPhysx.js` + `characterPhysx.js` 915) | Switchable in UI (`#physics-engine-select`) | IN-APP, UNTESTED |
| 8 | Physics backend Jolt (`physicsJolt.js` + `characterJolt.js` 1,108) | Switchable in UI | IN-APP, UNTESTED |
| 9 | Physics backend MuJoCo (`physicsMujoco.js` + `characterMujoco.js` 1,021) | Switchable in UI, wasm 10.9 MB | IN-APP, UNTESTED |
| 10 | BVH export (`export/exportBVH.js` + `resampleFrames.js`) | Per-actor, meters, 60 fps | PROVEN, parse-verified, byte-identical across phase 2/3. Limit: "both actors" silently exports actor-1 |
| 11 | GLB export (`export/exportGLB.js`) | Scene GLB (unskinned proxy meshes) + armature GLB (skinned, single actor) | PROVEN, parse-verified. Limits as stated |
| 12 | GLTF export (`export/exportGLTF.js`, 163) | Separate glTF path imported by main | IN-APP, UNTESTED |
| 13 | Endorphin file parser (`parsers/endorphinParser.js`, 271) | Decompress (zlib + 20-byte trailer magic) + parse .ens scene / .nmc character / .nme engine / .nma pose XML, hex-float decode; wired to a file-open handler in main.js (~line 9883) | IN-APP, UNTESTED — never fed a real Endorphin file by us; no sample .ens/.nmc in tree. High value for LE 2.7.1 interop, needs a real file test |
| 14 | Mocap retarget + library (`parsers/animationRetargeter.js`, 617; `public/motions/` 48 clips, `public/models/` 2 FBX) | Bone maps, retarget to 19-body rig, bundled Mixamo-style clips | VENDORED-ONLY for assets: FBX/BVH clips + models have NO per-asset license/provenance (phase-2 flag) — do not wire/redistribute until cleared. Retarget code IN-APP, UNTESTED |
| 15 | Pose library (`parsers/poseLibrary.js`, 349, ~16 poses) + Mixamo bridge (`core/mixamo.js`, 1,272) | Pose presets, skinned-mesh bridge over the 19 bodies | IN-APP, UNTESTED (bridge visible in runs only as mannequin) |
| 16 | Props + fluids (`core/props.js`, 1,477) | Primitive props, materials, fluid pools (`updateFluids` — the seek-bug call site) | IN-APP, UNTESTED (no props/fluid in tackle scene; storm-fluid preset untested) |
| 17 | Euphoria brain (`dms/euphoriaBrain.js`, 805) + history (`dms/history.js`, 347) | Per-actor brain profiles/state instantiated by timeline; undo history (50 steps) | IN-APP, UNTESTED (instantiated during bake; no behaviour claim verified) |
| 18 | Video-to-physics / text-to-motion / sequencer / GVHMR sidecar (`parsers/videoToPhysics.js` 733, `dms/textToMotionClient.js` 696, `dms/sequencer.js` 93, `scripts/gvhmr_sidecar.py` + `flowhmr_worker.py`) | Video→motion, prompt→keyframes (Gemini/sidecar/HF space), legacy sequencer, SMPL sidecar | VENDORED-ONLY/BLOCKED: sequencer imported nowhere (orphan); text-to-motion needs API key or sidecar; GVHMR sidecar is Windows-venv auto-start (`vite.config.js`), not present here |

## Honest totals

- Proven end-to-end by us: subsystems 2, 3, 6, 10, 11 fully for the
  exercised path; 1 and 4 partially (5/51 behaviour ids, 1/11
  presets). Call it **5/18 proven, 2/18 partial**.
- In-app reachable but untested: 7, 8, 9, 12, 13, 15, 16, 17 plus the
  untested remainders of 1, 2, 3, 4 — **8/18**.
- Vendored-only/blocked: 5, 14 (assets), 18 — **3/18**.
- Wired into M-Endorphin prototype/guide layer: **0/18** as of this
  writing (repo vendor = README row only). That is the parallel
  wiring lane's denominator to move; this lane's patches + proof are
  its input, per PATCHES.md "What wiring our IK guide layer needs".

## Wiring order this inventory implies (for coordinator/wiring lane)

1. Land patched vendor tree (PATCHES.md diff) — everything else builds
   on a preset that fires and a seek that does not throw.
2. Guide-layer entry = behaviour layers via `timeline.addLayer` with
   explicit `targetActorId`/`targetBone`; our run/target/IK closes
   distance and places hands, OpenDMS behaviour + grab coupling does
   contact/fall. (Detail in PATCHES.md.)
3. Exercise the other 10 presets + PhysX/Jolt/MuJoCo switch with the
   same headless driver pattern (one bake each, sim-summary numbers)
   before claiming them — each is a small lane, driver already exists.
4. Feed the Endorphin parser a real LE 2.7.1 file (.ens/.nmc from the
   Learning Edition lane) — single test that unlocks subsystem 13.
5. Clear or replace the 48 bundled motions + 2 FBX models licensing
   before any of subsystem 14's assets enter the repo/game.

## Per-clip animation-pull checklist (standing rule, 2026-12-15)

Rule: move animations pulled from WWE 2K / commercial games must come
through correctly — right segment/branch (hit vs reversal vs miss),
right pairing, right facing/orientation, right alignment, verified by
eye side by side against source before presenting; headline proof is
the plain named move first, variants labelled as variants.

Applied to this lane's clips:

- [x] Segment/branch: exported BVH/GLB pair is the tackle **hit**
  branch (contact + grab + shared fall), not a miss/reversal — min
  pelvis distance 0.218 m, grab engaged, both prone. No variant
  presented as the plain move; the clip is labelled tackle & wrap,
  which is what it is.
- [x] Pairing: Hero BVH + Enemy BVH are the matched pair from the
  same bake (same 240 frames, same timing), exported per actor
  because BVH "both" silently drops actor-2 — pairing preserved by
  exporting both files, noted in PATCHES.md.
- [x] Facing/orientation: Enemy staged facing Hero (yaw 0 vs π),
  dive direction +Z toward Hero, verified in sim trajectory
  (Enemy z −1.50→+2.68) and contact sheet by eye.
- [x] Alignment: root motion meters, start positions match staging
  exactly (Hero (0,0.949,1.501), Enemy (0,0.949,−1.500)); exports
  byte-identical to phase-2 bake, so no drift introduced by patches.
- [x] Eye-verified side by side: phase-3 contact sheet checked
  against phase-2 contact sheet (same action, same framing class);
  see RUN_REPORT.md.
- [ ] Bundled `public/motions/` 48 clips: checklist NOT done, license
  unverified — none pulled, presented, or wired by this lane. Each
  clip needs segment/pairing/facing/alignment + eye check + license
  clearance before use, per the rule.
