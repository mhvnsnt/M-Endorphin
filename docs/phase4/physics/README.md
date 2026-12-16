# M-Endorphin — Playable Match 3D

Real 3D version of the playable match. Same systems, controls, AI and
moves as `../playable/index.html` (active-ragdoll verlet bodies, pose
motors, capsule contact, guide-driven spear/reversal); only the
renderer changed, from flat side-view canvas to a Three.js broadcast
scene: 3D ring (mat, apron, skirt, posts, turnbuckle pads, sagging
ropes), 3D mannequin bodies with depth and shadows, arena crowd and
lighting, broadcast camera that follows the action.

**Visual standard (owner, Dec 15 2026): every playable proof is 3D,
phase-1 video standard. No flat side-view. No shortcut regressions —
speed never justifies downgrading look, systems or correctness.**

## How to open

Open `index.html` in a browser (double-click / `file://` works, runs
offline — Three.js r170 is vendored in `vendor/three.global.js`, MIT).
No build step, no server needed.

- `index.html?demo=1` — scripted demo match (same action system a
  player uses): strikes, grapple + reversal, clothesline, Spear 4,
  motion-938 knee reversal, Swanton dive off the ropes, match reset.

## Controls

| Input | Action |
|---|---|
| WASD / arrows (or touch pad) | move |
| Shift | run |
| Space | jump |
| J | strike |
| K | grapple / grab (defender: R in the window to reverse) |
| L | spear — real "Spear 4" motion 42596 guide, arms fork + wrap |
| I | clothesline |
| O | dive / Swanton off the ropes (near ropes = climb + dive) |
| R | reversal — incl. motion 938 opponent REVERSAL branch knee vs spear (labelled; never the spear itself) |
| B | bail (motors loose, ragdoll) |
| T | reset match |

Touch buttons on screen mirror every action. HUD: names, health and
stamina bars, match clock, move banners, reversal prompt. The CPU
(Viper) fights back: approaches, strikes, grapples, spears,
clotheslines, and attempts reversals.

## Proof

- `proof/playable3d-demo.mp4` — captured from this build
  (`?demo=1&capture=1`, headless Chromium screenshot sequence +
  ffmpeg, frames checked by eye via `proof/contact-sheet.jpg`).
- `proof/capture-log.json` — sim state sampled once per second.
- Regenerate: `node scripts/capture.mjs` (frames to `/tmp`), then
  ffmpeg the frame sequence at 30 fps.

## Honest limits

- Bodies are 3D mannequins (cylinder limbs, joint spheres, chest/hip
  volume, headband/face for readable facing), not skinned character
  models. Held GLBs nearby are tackle-scene exports, not rigged
  wrestlers, so mannequins were used rather than stall.
- Spear and the 938 reversal are guide-driven (real extracted motion);
  other moves are pose targets + physics outcomes, as in the 2D build.
- One ring, one opponent, no entrances/weapons/pin-count yet.

## Broadcast-camera pass (Dec 15, 2026)
Closer dynamic camera: distance from wrestler spread, push-in on
contact/moves, bodies large in frame, both readable. Arena backdrop:
LED screen/boards, truss towers, light cones. Guide tracking
tightened base-exact so both models perform the guide animation
(Spear 4 wrap eye-checked at entry; mean joint error ~6-9 cm in
proof/capture-log.json). Proof video ffprobe-verified h264/faststart
(previous file was corrupt, moov missing, replaced).
Skinned models: held FBX are unverified-license, no loader/bone-map
yet — named next step, mannequins stay rather than regress.

## Phase 4 physics staging (lane A)

Real-unit physics core (de Leva segment masses, momentum/KE/COM/
angular momentum/inertia/torque, impulse contact with friction +
restitution, g=9.81) with live on-screen PHYSICS readout, plus the
9-run Spear 4 variation matrix at `?matrix=1`. Full detail, formulas,
Rapier evaluation and measured matrix table: `PHYSICS_REPORT.md`.
Proof: `proof/spear-matrix.mp4` + `proof/matrix-results.json`
(regenerate with `scripts/capture-matrix.mjs`).

Placeholder labelling (owner Dec 15 2026): strike/grapple/clothesline/
dive are hand-tooled placeholder poses, labelled NOT-YET-REAL in HUD,
buttons, controls and banners. Spear (Spear 4 motion 42596) and the
knee reversal (motion 938 reversal branch) are the real 2K guides.
