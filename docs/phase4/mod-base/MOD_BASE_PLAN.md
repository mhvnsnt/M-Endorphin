# MOD BASE PLAN — M-Endorphin pivot lane, 2026-12-15

## Owner pivot (verbatim as relayed to this lane)

> Owner Dec 15 2026 18:02 CST emphatic: this is a MOD, stop hand-building
> game chunk by chunk; base is already-built WWE 2K26 material (animations,
> models, arena, rigs, systems) held/assembled across repos — Bannon-game
> playable base, Top Rope material, move bank, arena GLBs — pulled complete,
> M-Endorphin physics/dynamic layer ON TOP. Said 10:10 CST, keeps happening.
> Video proof on real base with real models/arena, waves with proof, no
> giant report hold.

> OWNER 18:04 CST: Mod Base Law saved in AGENTS.md + repo
> docs/MOD_BASE_LAW.md. Get full WWE 2K26 in — very next step, should not
> take long.

AGENTS.md law (landed during this lane): "MOD BASE LAW / COMPLETE PICTURE
(user, 2026-12-15 18:02-18:04, emphatic): this is a MOD. Stop building a
game/engine by hand chunk by chunk. The base is the already-built complete
game material (WWE 2K26 animations, models, arena, rigs, systems as
held/assembled across repos: Bannon-game playable base, Top Rope material,
move bank, arena GLBs), pulled complete; the physics/dynamic layer goes ON
TOP of that base. Get the full WWE 2K26 in first, fast, inventory
in-vs-fetched, assemble playable base, video proof on real models/arena.
Animations from the bank complete and labelled, never recreated/hand-tooled.
Deliver in waves with video proof per wave, never hold for one giant report.
Said 2026-12-15 10:10 and repeated; hand-building from scratch wastes tokens
and is the wrong method."

## Verdict first

**Chosen base: Bannon-game (`mhvnsnt/Bannon-game` main, local work tree
`~/workspace/bannon/work/Bannon-game` at `f479acc`).** It is the only
candidate that already boots, shows menus/HUD/life bars, runs entrances and
a match inside the real 2K26 arena, with real rigged models and a wired
animation bank, today. M-Endorphin becomes a brick + asset pack ON TOP of
it (the game's own extension pattern), not a game beside it.

Proof already in hand today (not re-run in this lane — parallel lanes are
running Chromium on the shared cell and the arena boot is the known
OOM/10-minute-block route; re-booting it here would collide, not prove
more): `docs/ARENA_ATTACH_RETRY_2026-12-15.md` (commit `a88d322`) —
`ready:true` attached, entrances + match video eye-checked, 882 responses,
zero arena/audience/audio 404s, clips 437 loaded, page errors 0.
Video `~/workspace/bannon/bannon-arena-attach-entrances-proof.mp4`
ffprobe-verified this lane: h264, 640x360, 25 fps, 9,642 frames, 385.7 s,
1,377,384 B. Frames extracted + eye-checked this lane in
`mod-base/proof/arena-attach-frame-{60,300}s.png`: real arena bowl, crowd
stands, ring, BANNON vs TITAN HUD with life bars and labelled buttons
(FINISHER / STRIKE+ / GRAB / PAUSE) all visible; honest caveat — huge
mobile touch buttons cover much of the small frame and the wrestlers are
small in frame. That is exactly what wave-1 proof must fix (desktop
framing, camera on the bodies).

## Candidate ranking (boots/plays, real models+arena, anim bank, rig, physics attach)

### 1. Bannon-game — CHOSEN
- Boots/plays: YES, proven today (above). Earlier boot run 6: 580
  responses, arena 1/1, audience 61/61, audio 5/5, page errors 0
  (`~/workspace/bannon/proof-lane/ARENA_DEFAULT_PROOF_2026-12-15.md`).
  Baseline Dec 14 was 275/296 loaded with arena 404s; that failure mode is
  closed and now loud (red banner + `window.__arenaLoadFailed`, commit
  `98fcf9c`).
- Real arena: `assets/models/2k26/arena/arena2k26.glb` 14,067,680 B in
  repo main (landed `ca4c48f`, verified in git tree this lane) +
  `arena2k26_lod.glb`; 18 presets default to it (BUC -> BUC_2K);
  audience 160/160 files (32 bodies x 5 LOD tiers).
- Real models/rigs: 806 GLB paths referenced by shipped code (719 models +
  87 characters); 156/806 in Bannon-game git, 650/806 sync-from-source
  byte-verified manifest; roster measured 108/108 working (RYUJI_TATSU fix
  `3bc9988`); rig2k = 175 joints (Titan pose proof, no spikes/collapse);
  5 retargeted 2K26-rig bodies wired as variants (0/5 in-match proven —
  owner-rejected video, `f479acc`; do not claim them).
- Animation bank wired: `assets/moves/clips` 1,985 files in git,
  `clips_available.json` 2,481 names / 2,328 keys, `clips-animit` 369
  files, `pairs-animit` 10 files, mocap bulk 83/102, baked 196/202.
  Move bank index: 14,999 CAMMoveData records (8,526 named / 5,596 TBD /
  877 empty), bound file-present 293/14,999 records, 111/8,168 motions,
  paired ATK+VIC 30 records (`assets/moves/2k26/move-bank-index.json`,
  counted this lane). Low bound % is the wiring job, not a base problem:
  the loaders (`BANNON_CLIPS2K26`, `BANNON_PAIR_STAGING`,
  `BANNON_COMBAT_MOCAP` bricks) already exist.
- Systems already in base: shipped single-file game
  `BANNON_v150.src.html` 8.2 MB / 119,063 lines, 38 build modules;
  bricks include BANNON_ARENA_2K, BANNON_ENTRANCE, BANNON_ROSTER,
  BANNON_ROPES_RAPIER (ropes already real Rapier chained bodies),
  BANNON_LIFTPHYS, ragdoll (713 refs), HUD, creator (2,122 creation
  files), audio 144 files in git / 137 of 138 referenced present.
- Known base defects to fix in wave 1, named: same-key `setArenaPreset`
  re-attach spiral (849 attaches, starves input — needs no-op guard);
  desktop-LOD + 2k-real-crowd default-settings proof still owed (lighter
  route proven); bodies delivery 650/806 still sync-dependent.

### 2. Top Rope (Spawn) — material source, NOT the base we can mod here
- Bound 1,635/14,999 records at v436 (Dec 14 record) — higher bound count
  than Bannon-game, but owner play-test verdict Dec 14: walking plays a
  running grapple, buttons unlabelled, HUD/life bars wrongly removed;
  owner direction stands: Savi builds Top Rope, Muse is messenger only.
- No local code tree on this machine (only material: `top-rope-savi-batch1`
  indexes/bone maps, `top-rope-anim26-22..25` converted clips,
  `top-rope-2k26-controller` decoded controller data). Cannot boot, audit
  or attach physics to it from here. Its material feeds candidate 1.

### 3. playable3d (hand-built) — STOP as base, strip for parts
- Boots fast and carries the physics/guide proof, but capsule bodies,
  procedural ring, no real models/arena/roster/entrances. Exactly the
  chunk-by-chunk build the owner just banned as the base.
- FLAG: integrator has pre-pivot edits in the `~/workspace/m-endorphin`
  working tree right now (`playable3d/index.html`, `guides_wave1.js`,
  `guides_rope.js`, proof videos; `m-endorphin-phase4/integration/patch.py`
  wires the 85-guide registry into playable3d). Those edits are useful as
  the registry/physics reference implementation — do not build further
  game on them; land them only as the parts bin, or park them.

### 4. Old Bannon archive (101.7 GB, pushes rejected, issue #718) — vault
- Holds the bulk material (31,521 raw clips in `clips-animit/`, 5.44 GB
  referenced GLBs, alt-sources 27.52 GB). Source to pull FROM, never the
  playable base. Nothing gets added to it.

## Full WWE 2K26 inventory: in vs fetched (counts, denominators stated)

Animations (from phase4 catalogue, counted Dec 15, + move-bank index):
- Index complete: 14,999 records / 8,459 motions enumerated
  (8,167 CAM + 292 nonmove), 8,321 library moves, 11,372 parsed clips.
- Converted in hand: 9,837 unique anim26_01-25 (1,990 stems on this
  machine in bundles 20/22/23/24/25); raw held 31,521 clips, ~21,684 not
  yet converted. Full CAK bank estimate 73,986-84,138 clip records
  (estimate, not count).
- In Bannon-game + wired: bound 293/14,999 records; clips-animit 369
  files; guide-extracted for physics layer: 85 guides (Spear 4 motion
  42596 + 938 reversal + 72 wave1 + 11 rope).
- FETCH/WIRE JOB: 7,224 file-known motions (banks named in
  bakedfile01/03, not extracted; source Oracle/modding pull per catalogue
  fetch list) + convert/bind the ~21,684 raw-held. This is a throughput
  pipeline (FK measured 44 clips/min single-core), run in waves by family
  — it is not a reason to delay wave-1 proof on the real base.

Models/arena/rigs/systems:
- IN: arena2k26.glb + LOD, audience 160/160, 156/806 bodies in git +
  650 sync-verified, rig2k 175-joint rig + atlas_175 skeleton, creator
  2,122 files, shows 7 profiles, audio 137/138 referenced.
- FETCH/WIRE JOB: durable delivery for 650 bodies (storage/CDN or repo
  subsets), stage/arena variants beyond the 18 presets, 2K19 packs
  (2.05 GB raw), retargeted-2k26rig 219 clips unwired in archive,
  dbz.m4a missing audio, DIVING_HEADBUTT_GABLE__RECV pair missing.

## Exact wiring plan (physics/source-animation layer onto Bannon-game)

1. **Base stability first (small, named):** same-key no-op guard in
   `setArenaPreset`/`attachPreset`; re-run entrances at default settings.
   Without this every proof capture needs the disclosed harness guard.
2. **New brick `BANNON_ENDORPHIN`** appended via the game's own brick
   pattern (`scripts/append_bricks.py` marker discipline, build with
   `scripts/build_web.cjs`, parity check) into `BANNON_v150.src.html`.
   No fork, no second game. Toggleable; base game untouched when off.
3. **Guide registry as assets:** `guides_wave1.js` (72) + `guides_rope.js`
   (11) + Spear 4/938 (2) land under `assets/moves/2k26/endorphin-guides/`
   with file-given names/motion ids; each registration updates
   `move-bank-index.json` bound counts. Registry code ports from
   `integration/patch.py` (GUIDE_REGISTRY / MOVE_TABLE) unchanged in shape.
4. **Pose authority:** native paired clip playback first where held
   (BANNON_CLIPS2K26 / PAIR_STAGING loaders — full 175-joint fidelity,
   base-exact), guide 15-joint targets drive the physics layer:
   pelvis/chest/head direct, limbs via IK onto rig2k bones using
   `docs/atlas_175_skeleton.json` + held universal bone maps
   (`top-rope-savi-batch1/k26_universal_bone_maps.json`). Never strip
   bones; second skeleton rule already satisfied by rig2k + guide layer.
5. **Physics overlay:** port `Ragdoll` solver + `diag()` from
   `m-endorphin-phase4/physics/index.html` (XPBD, real kg/m/s, de Leva
   segment masses, impulse contact, torque) as the brick's solver.
   Blend by phase: guide-track pre-contact (base-exact identity),
   impulse at contact window (`k26-contact-timing.json`), ragdoll sell
   after. Ropes stay BANNON_ROPES_RAPIER; rope guides (11) attach to it.
6. **Readout:** physics HUD panel (mass, COM speed, momentum, KE, peak
   impulse, torque impulse, pitch/roll/yaw) as a toggle in the existing
   HUD — life bars/names/labelled buttons stay on (standing law).

## First-wave proof definition (fast, real base, video)

One video, Bannon-game served from repo main, desktop framing (not
320x180 POTATO), real 2K arena default, two real rigged models:
1. Boot -> menu -> QUICK FIGHT -> entrances (arena `ready:true`,
   `loadFailed:null`, zero arena/audience/audio 404s logged).
2. **Spear 4** (motion 42596, plain named headline) on both real models,
   physics readout on screen, then same spear at a second entry
   speed/mass showing a measurably different sell (numbers on screen).
3. **Clothesline 14** (motion 42556, real wave1 pair) same treatment.
4. Eye-check side by side vs source guide skeletons; ffprobe the video;
   banner shows file-given name + motion id. No hand-tooled move anywhere
   in frame; dive/Swanton absent until a real guide exists.

## Transfers vs stops

TRANSFERS to the base: physics solver + diag/readout, 85-guide registry +
MOVE_TABLE, guide extraction pipeline + catalogue, spear matrix harness
(as the variation test), rope guides onto ROPES_RAPIER, contact-timing use.
STOPS: playable3d as a game (ring, capsule bodies, hand-tooled pose
functions, its HUD/camera/match loop), any new hand-built arena/model/
animation, giant-report holds. Waves with video proof per wave from here.
