# M-Endorphin — Physics-Layer Testbed (NOT the game)

> MOD BASE LAW (owner Dec 15, 2026 18:02-18:04 CST): this is a MOD.
> The game base is already-built WWE 2K26 material (Bannon-game
> playable base, Top Rope material, move bank, arena GLBs) pulled
> complete; the M-Endorphin physics/dynamic layer goes ON TOP of
> that base. This folder is the physics/guide-layer testbed and wave
> evidence only — do not present it as the game. See
> `../docs/MOD_BASE_LAW.md`.

Real 3D playable match (Three.js broadcast scene, active-ragdoll
verlet bodies, pose motors, capsule contact, real-unit physics
readout). Phase 4 (Dec 15, 2026): **every move is real WWE 2K guide
data** — owner corrections 17:06/17:07/17:08 CST. Hand-tooled move
poses (punch/clothesline/grapple/spear pose functions) are deleted.
The only placeholder left is dive/Swanton, labelled **NOT-YET-REAL**
in HUD, buttons and banners (0 real guides held; fetch job F3 in
`../docs/phase4/rope-setups/ROPE_SETUPS_REPORT.md`), never presented
as the move.

**Visual standard (owner, Dec 15 2026): every playable proof is 3D.
No flat side-view. No shortcut regressions.**

## Guide registry — 85 real guides, all playable

`guides.js` (Spear 4 motion 42596 + motion 938 opponent REVERSAL
branch) + `guides_wave1.js` (72 wave-1 guides: 29 pairs + 43
singles) + `guides_rope.js` (11 rope/springboard guides) merge into
one registry in `index.html`. Banner name + motion id always come
from the guide's own file-given fields. Paired guides: both bodies
perform the source animation (Source Animation Law), defender placed
by J_Opponent alignment, end states read from the guide's own final
pelvis heights, damage/knockback from measured momentum transfer.
Singles perform on the actor only — no receiver sell is faked for a
single-actor source clip. Press **N** to cycle/play every one of the
85 registry guides in order.

## Real-guide demo (Dec 17, 2026 — owner verdict rebuild)

Owner verdict Dec 17 00:03 CST: the Dec 16 demo video was ~90%
hand-tooled (run/guard/dive/sell pose functions, sliding root, instant
face-opp flips), one animation at 2K level, facing/head flipping.
**`demo.html` replaces it; `index.html?demo=1` redirects there.**
demo.html contains ZERO pose functions: every joint is a real 2K26
guide frame (file-given name + motion on the banner), J_Opponent
placement, no added root translation except labelled physics carry
after contact. Physics/dynamic layer on top (Endorphin/Euphoria/GTA/
FiveM direction): per-joint spring-damper offsets from capsule contact
impulse + ground, stiffness spectrum STIFF/MID/LOOSE/RAGDOLL-DYNAMIC
labelled per run, momentum carry/deflect from entry speed x mass.
Same Spear 4 (motion 42596) four runs land differently: baseline,
heavy+fast into loose receiver, brace vs heavy (attacker deflects +
stumbles), whiff (contact = 0, stumble + recover). Locomotion/facing/
recover from Triple Clotheslines motion 50723 source segment;
strike Running Forearm Smash 3 motion 42583; Clothesline 14 motion
42556; grab Waist Lock Grab & Lockup motion 100; throw Hip Toss 1
motion 50254; reversal motion 938. Dive/Swanton REMOVED (0 real
guides held). Mannequins clearly labelled until Bannon base model is
wired to these joints. Proof: `proof/demo-real-guides.mp4` +
`proof/demo-real-contact-sheet.jpg` + `proof/demo-real-audit.txt`
(facing-continuity / foot-plant / contact numbers, frame-by-frame).
Regenerate: `python3 scripts/render_demo.py` (headless Chrome blocked
on this VM; renderer mirrors demo.html beat sheet/physics over the
same guide files), `python3 scripts/audit_demo.py`, ffmpeg 30 fps.
Free-play index.html still uses pose-motor states for locomotion/idle/
get-up (not presented as 2K moves); wiring the whole-bank movement
family (439/453 PASS, registry-only) as playable locomotion is the
named replacement job.

## How to open

Open `index.html` in a browser (`file://` works, offline; Three.js
vendored in `vendor/three.global.js`, MIT). No build step.

- `index.html?demo=1` — scripted demo through the same action system
  a player uses: Running Forearm Smash 3, Clothesline 14, Big Boot
  10 (CPU), Running Lariat, Waist Lock Grab & Lockup, Hip Toss 1,
  Spear 4, CPU spear reversed by motion-938 knee branch, Five Star
  Rope Climb, Old School rope walk, Slingshot Single Leg Dropkick,
  movement motion 63 (id only, no file-given name), dive*
  NOT-YET-REAL labelled.
- `index.html?matrix=1` — spear variation matrix: same real Spear 4
  guide, 9 runs varying speed/mass/entry angle/receiver stance/
  height; physics (momentum, impulse, torque |r×J|) decides connect
  + land. Live PHYSICS readout in real units (kg, m/s, kg·m/s, J,
  rad/s, pitch/roll/yaw) in every mode.

## Controls (repeat a move key to cycle its real variants)

| Input | Action (real guide, file-given name on banner) |
|---|---|
| WASD / arrows (or touch pad) | move |
| Shift | run |
| J | strike — Running Forearm Smash 3 / Rebound Elbow Strike 3 |
| K | grapple lock-up — Waist Lock Grab & Lockup (2k22) |
| G | throw — Hip Toss 1 / Scoop Slam 7 / Suplex 1 |
| L | spear — Spear 4 / Spear 11 / Spear 18 / Spear vs Double Stacked Opp in Corner |
| I | clothesline — Clothesline 14 / Triple Clotheslines |
| H | lariat — Running Lariat / Seven Star Lariat 1 2 / Short-Arm Lariat 2 |
| U | big boot — Big Boot 10 / Big Boot 12 |
| Y | rope setup — rope climbs, rope grabs, Old School, rope grab, slingshot dropkick/backbreaker, middle-rope draped recovery, TBD motion 220 |
| M | movement guide (motion-id only singles, no invented names) |
| N | next guide in the full 85-guide registry |
| R | reversal — motion 938 knee branch vs spear/clothesline/lariat; Reversal - Running Knee Lift 4 vs other early guides |
| O | dive* — NOT-YET-REAL placeholder only (fetch job F3) |
| B | bail (motors loose, ragdoll) |
| T | reset match |

Touch buttons mirror the actions. HUD: names, health/stamina bars,
match clock, file-exact move banners, reversal prompt, physics
readout. CPU (Viper) approaches, strikes, grapples, throws, spears,
clotheslines, lariats, big-boots, rope setups, and reverses.

## Proof

- `proof/phase4-playable3d-demo.mp4` — scripted demo captured from
  this build (`?demo=1&capture=1`), ffprobe-verified, frames
  eye-checked (`proof/phase4-contact-sheet.jpg`,
  `proof/phase4-capture-log.json` with per-guide tracking error).
- `proof/spear-matrix.mp4` — 9-run spear physics variation matrix.
- `proof/anim-wave1-source-skeletons.mp4`,
  `proof/rope-setups-real-2k.mp4` — source-guide skeleton proof.
- Regenerate demo: `node scripts/capture.mjs` (segments via
  `SEG_START`/`SEG_COUNT`, frames to `/tmp`), then ffmpeg at 30 fps.

## Open jobs (worked-next, not notes)

- F3 Swanton/dive real guides (MotionArea_45100_45190 etc., Oracle
  extraction) — replaces the NOT-YET-REAL dive placeholder.
- F1 springboard bank, F2 middle-rope move bank (exact banks in
  rope-setups report).
- Locomotion/idle/get-up/sell/down still pose-motor states (not
  presented as 2K moves); movement singles are wired (M), full
  locomotion replacement is the next animation wave.
- Skinned wrestler model + joint-map adapter (held FBX are
  unverified-license); mannequins stay rather than regress.
