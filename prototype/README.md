# M-Endorphin Chimera — Prototype 01: Dynamic Spear

First dynamic-move proof for the M-Endorphin mod Chimera: **one wrestling
move (the spear) created through physics, run four times with visibly
different outcomes, including one interrupted mid-move** — no canned
animation clip drives the hit, the fall, or the recovery.

![Proof video](proof/chimera-spear.mp4) · contact sheet: `proof/contact-sheet.jpg` ·
per-run stills: `proof/stills/r{1..4}-sheet.jpg` · exported joint motion:
`exports/spear-motion.json`

## What this is (and is not)

M-Endorphin is a mod Chimera built **on top of** the actual decoded
retail/commercial systems — GTA/Euphoria bail and ragdoll behaviour,
WWE 2K move mechanics, Human Fall Flat grabbing, UFC transition logic —
combined with the four GitHub Endorphin-like projects (OpenDMS,
ReEndorphin, PhySim, PhoriaSandbox). It is not a from-scratch rebuild of
those systems.

This prototype is the **first combination testbed slice**: a small,
original active-ragdoll core (Three.js rendering, hand-written verlet
physics in `src/ragdoll.js`, MIT) where the retail systems plug in and
their interaction can be exercised and filmed before the full material
is wired. The plug points are marked `PLUG POINT` in `src/main.js`:

| Plug point | Retail/commercial system that lands here |
|---|---|
| **Bail state** (`divePose`, motor loosening on jump) | GTA/Euphoria run + jump + tap-B bail: motors drop to ragdoll with a pose bias |
| **Grab points** (attacker hands `haL`/`haR` reaching to wrap) | Human Fall Flat-style grabs onto defender grab points (pelvis/hips) at contact |
| **Move recipe** (`RUNS` config: entry speed/angle, bail impulse, yield thresholds) | WWE 2K move data: approach, trigger window, paired alignment |
| **Guide pose targets** (`runPose` / `divePose` / `guardPose`) | **Placeholder guide data only.** The build standard is real IK targeting from real mocap-authored moves (WWE 2K first, incl. `J_Opponent` paired alignment) — these hand-set poses get replaced by mocap IK targets, not kept as hand-tooled moves |
| **Defender reaction / interruption** (`stand` / `brace` / `duck`) | UFC/WWE transition logic: duck, counter, catch, or yield decided mid-move, changing the outcome live |

## The four runs (same move, different physics)

1. **Clean spear** — baseline entry, shoulder to torso, defender yields
   and is driven down/back, attacker lands on top.
2. **Fast / high entry** — more speed, higher bail, defender braces;
   he folds over the attacker and is flattened in place.
3. **Glancing / off-angle** — slower, offset line; clips the shoulder,
   defender is spun down sideways, attacker stumbles past.
4. **Interrupted: defender ducks** — defender ducks and sidesteps
   mid-flight; the move is changed after launch, attacker sails past
   and crashes alone, defender stays up and rises.

Each run is labelled on screen, with a slow-motion window around contact
(presentation only; the simulation is fixed-step).

## Physics vs scripted (honest split)

- **Scripted:** the run-up path, the jump/bail impulse, the target poses
  the joint motors pull toward, the defender's chosen reaction, and the
  slow-motion window.
- **Physics:** every joint position you see. Bodies are verlet particle
  ragdolls (15 joints, distance-constraint bones + torso braces) with
  positional pose motors — strong while running/standing, loosened on
  bail and on impact yield. Body-vs-body contact is capsule-vs-capsule
  with positional correction plus a velocity impulse on the deepest
  contact; ground contact has friction and rolling resistance. The
  shoulder-to-torso hit, defender folding/falling, attacker driving
  through and tumbling, and all settling are produced by momentum and
  constraint solving. Change the entry speed, angle, or defender
  reaction and the outcome changes — that is the point of the proof.

## Run it

```sh
npm install
npm run dev          # http://localhost:5173 — Space / Replay button restarts
npm run capture      # deterministic frame capture -> proof/chimera-spear.mp4
                     # + exports/spear-motion.json (needs ffmpeg + Chromium)
node tools/simcheck.mjs   # render-free outcome metrics for all four runs
node tools/stills.mjs 0   # selected stills for one run (0-based)
```

Interactive mode uses full materials and shadows. Capture mode
(`?capture=1&low=1`) uses Lambert materials, blob shadows and in-page
canvas compositing because GPU readback under software WebGL
(SwiftShader) costs ~1.5 s/frame even at 960×540; the simulation is
identical and deterministic (fixed 1/240 substeps, no wall-clock or
unseeded randomness), so the video is exactly reproducible.

## Tuning knobs

- `RUNS` in `src/main.js` — per-run entry speed, jump point/impulse,
  dive pitch, lateral offset, defender reaction, yield time, duration.
- `TUNE` in `src/main.js` — gravity, slow-motion scale/window.
- Motor profiles in `stepSim` — run / bail / post-contact / defender
  balance strengths and how fast they yield.
- `src/ragdoll.js` — joint masses/radii, bone constraints, collision
  capsule radii, impulse scale, speed cap, ground friction.

## Honest limits

- Capsule dummies only; no retail models, animations, or assets. Guide
  poses are placeholder data pending real mocap IK targets (above).
- No grab constraint yet: hands reach to wrap but do not attach, so
  momentum alone does the work (by design for this slice).
- One move, one defender reaction set, flat mat, no ropes interaction,
  no self-collision, no joint angle limits (braces only) — limbs can
  hyperextend in hard tumbles.
- Outcomes are sensitive to entry parameters (that is the feature), so
  the four runs are tuned set-pieces, not a general move system yet.
- Capture is 960×540 due to software-GL readback cost on this machine;
  the interactive scene renders at full window size with shadows.

## Files

- `index.html` — page, HUD, run cards
- `src/ragdoll.js` — active-ragdoll physics core (original, MIT)
- `src/main.js` — scene, move recipe/runs, poses, camera, capture API
- `tools/serve.mjs` — static dev server
- `tools/capture.mjs` — deterministic video + motion export
- `tools/simcheck.mjs` — render-free outcome metrics
- `tools/stills.mjs` — per-run stills for by-eye checks
- `proof/` — video, contact sheet, per-run still sheets
- `exports/spear-motion.json` — joint world positions per output frame,
  all four runs (physics-created motion, for downstream retarget tests)

Dependencies are pinned in `package.json` (`three` 0.180.0;
`playwright-core` 1.57.0 for capture tooling only). No proprietary
GTA/Euphoria/WWE 2K/Endorphin code or assets are used in this slice.
