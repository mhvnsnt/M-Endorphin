# Lane C — Godot proof: PhySim + PhoriaSandbox (M-Endorphin phase 2)

Date: 2026-12-15. Owner go-ahead 11:18 CST to process/run the four GitHub projects.
Machine: this VM, xvfb virtual display, Mesa llvmpipe software rendering.
Godot used for both: **4.7.2-stable** (`~/workspace/tools/godot/Godot_v4.7.2-stable_linux.x86_64`).
Method for both videos: Godot movie maker (`--write-movie`, `--fixed-fps 30`, 960x540)
under xvfb, PNG frames encoded to mp4 with ffmpeg (libx264, crf 20).
A small proof harness was added inside each clone (`proof_harness/`, new files only,
clearly marked not part of the project) to drive each project's own spawn/push
systems without a human at the mouse. No project file was edited; the only other
clone changes are `.godot/` import cache and `.import` version stamps from the
4.7.2 import (revert with `git checkout -- .` when vendoring; GPL notices untouched).

---

## 1. PhySim — RUNS, ragdoll proof recorded

- Source: https://github.com/DbrittoRicky/PhySim @ `72bc276afecaeb8d6a58de2d259ee2a829b18161`
  ("Update MLManager.gd"), GPL-3.0 (`COPYING.txt` + per-file headers).
- Clone: `~/workspace/m-endorphin-phase2/godot/physim/` (72 MB incl. import cache).
- Project facts: Godot **4.6**, Forward Plus, Jolt Physics, main scene
  `Scenes/Environment/environment.tscn` (uid `dt3ci7wfi5r4d`): orbit camera + editor UI,
  empty world; ragdolls/objects/floors spawned from UI buttons via `SignalManager`.
  Ragdoll = `Physics Objects/Ragdoll/ragdoll_final_backup.tscn`, GLB humanoid with
  `PhysicalBoneSimulator3D`, 15 PhysicalBone3D; simulation starts on `ui_accept`
  in their `ragdoll_final_backup.gd`.
- Import: `--headless --import` exit 0. One real error, exactly as their README warns:
  the ONNX GDExtension `bin/` folder is not in the repo, so the `MLManager` autoload
  fails to compile:
  `Parse Error: Could not find type "ONNXLoader"` / `Failed to instantiate an autoload`.
  ML is off by default and nothing in the sandbox path needs it (only rigid-body
  spawns touch `MLManager` via `MlSceneManager._rebuild_runtimes`); the editor,
  ragdolls and physics run without it. Their ML layer additionally wants a Python
  FastAPI inference server (`ML/Server/physim_inference_server.py`, port 7842).
- Run: headless harness run exit 0; movie render fell back from Vulkan
  (`VK_KHR_surface not found` under xvfb) to OpenGL 3 / llvmpipe automatically.
  Their own warnings seen: `!is_inside_tree()` in `add_floor.create_floor` and
  `ui.ragdoll_button_pressed` (global_position set before add_child) — harmless.
- Harness actions (their systems only): instance their main scene, frame their
  orbit camera (distance/pitch/target vars), `add_floor.create_floor(14,14)`,
  spawn ragdoll via `SignalManager.on_ragdoll_button_pressed`, lift/tilt it,
  press `ui_accept` (their simulation start), drop; repeat with a second ragdoll.
- Proof: `proof/physim.mp4` — 7.77 s, 30 fps, 960x540, 233 frames
  (render hit the lane timeout at frame 233/270 under CPU contention with other
  lanes; both drops and settling are fully in). Contact sheet
  `proof/physim-contact-sheet.png` read by eye: blue humanoid falls, crumples,
  settles lying on the floor; second ragdoll drops headfirst, lands twisted,
  settles beside the first; their editor UI visible (Add Ragdoll, ML Off,
  environment state, outliner listing Ragdoll / Ragdoll-1). Bodies grounded with
  shadows, no floating.
- State: **working sandbox + per-bone ragdoll on this machine.** Missing piece is
  only their optional ML layer (ONNX `bin/` from mat490/Godot-ONNX-AI-Models-Loaders
  + Python server) — named next action if ML is wanted: fetch that GDExtension
  `bin/` into the clone root per their README, no code changes needed.

## 2. PhoriaSandbox — RUNS, native DMS balance/stepping/recovery proof recorded

- Source: https://github.com/lucsss86/PhoriaSandbox @ `46a8ac628b941f47d648cf8e35aa1400bfa7e7ff`
  ("Embed R_4d creator watermark in core controller and add source attribution"), GPL-3.0.
- Clone: `~/workspace/m-endorphin-phase2/godot/phoria-sandbox/` (612 MB incl. import cache;
  529 MB at checkout).
- Project facts: Godot **4.4**, GL Compatibility, main scene `boot.tscn` -> `main.tscn`
  (`scripts/studio.gd`, ~311 KB). Native solver is a bundled GDExtension
  (`bin/delirium_studio.gdextension`, compatibility_minimum 4.4) with Linux x86_64
  libraries in `bin/linux/` (`libdelirium_studio.so`, `libdelirium_room.so`,
  `libdelirium_skate.so`). README: "Development captures use Godot 4.7.2 with the
  bundled native extension" — exactly the binary used here. Project comment:
  "native solver required, no substitute physics" — none was substituted.
- Import: `--headless --import` exit 0, zero error lines.
- Their own native smoke test passes headless (`-s res://scripts/smoke.gd`):
  `Native Delirium smoke test: 240 ticks, 21 parts, behavior catalog, impulse`, exit 0.
- Run: harness instances `main.tscn` with their own `--studio-direct` user arg
  (skips frontend into the Playroom; Homer auto-spawns, agent 0). Startup ~15 s
  wall under contention (`Delirium startup: ready`). Pushes use the exact call
  from their Push buttons: `runtime.impulse(selected, 0, runtime.center(selected), Vector3(0,0,±strength))`.
  - 70 N·s (2x their default poke 35): center z 12.02 -> 12.54, height stayed
    0.932 m — stepped/staggered and recovered standing.
  - 170 N·s opposite: center z 12.54 -> 11.23 (1.3 m travel), height stayed
    ~0.93 m — hard stagger with arm swing/brace, recovered upright, never floored.
    (Earlier headless probe: 35 N·s barely moved him, 90 N·s stepped ~0.8 m.)
  Balance is strong; even 170 N·s at center height does not put him down.
- Proof: `proof/phoria-sandbox.mp4` — 12.03 s, 30 fps, 960x540, 361 frames, exit 0.
  Contact sheets `proof/phoria-contact-sheet.png` (1 fps) and
  `proof/phoria-push-moments.png` (frames around both pushes) read by eye:
  red/blue Homer standing in the tiled Playroom, Delirium task menu visible
  (Balance, Brace, Catch, Highfall, Fall, Rise, ...), stepping/staggering after
  each push with arm swing and torso twist, recovering to standing, ending
  ~1.3 m from where the second push caught him. Grounded throughout, shadow
  contact correct.
- State: **fully working on this machine, native Euphoria-style DMS included.**
  No wall hit. Optional next action for a fall/get-up clip: much larger impulse
  or their Fall/Highfall task buttons / throw-object tools — not needed to prove
  balance/stepping/bracing/recovery, which is what the video shows.

## Deliverables in this lane dir

- `proof/physim.mp4` (394 KB, 7.77 s) + `proof/physim-contact-sheet.png`
- `proof/phoria-sandbox.mp4` (1.9 MB, 12.03 s) + `proof/phoria-contact-sheet.png`
  + `proof/phoria-push-moments.png`
- `proof/frames-physim/`, `proof/frames-phoria/` — raw movie-maker frames
  (proof/ total 380 MB; delete frames after vendoring if disk is wanted back)
- Logs: `physim-import-4.7.2.log`, `physim-headless-run.log`, `physim-movie*.log`,
  `phoria-clone.log`, `phoria-import-4.7.2.log`, `phoria-smoke.log`,
  `phoria-headless-run.log`, `phoria-movie.log`
- Clones kept for coordinator vendoring: `physim/` (72 MB), `phoria-sandbox/` (612 MB).
  Each contains only additions `proof_harness/` + import cache/`.import` stamps
  on top of the pinned checkout; no source edits, GPL notices untouched.
- `~/workspace/m-endorphin/` (repo) not touched, per lane boundary.
