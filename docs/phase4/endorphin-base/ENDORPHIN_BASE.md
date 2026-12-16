# FULL ENDORPHIN BASE — inventory + wiring plan (sequence lane, prep now)

Executes AFTER the full WWE 2K26 base wave. Base game = Bannon-game
(plan: `~/workspace/m-endorphin-phase4/mod-base/MOD_BASE_PLAN.md`).
Law: Mod Base Law, AGENTS.md + `~/workspace/m-endorphin/docs/MOD_BASE_LAW.md`.
Nothing built piece by piece other than connecting full pieces together.
Nothing playing wrong: every wave eye-checked side by side vs source,
video proof per wave (movement proof is video, never stills).

## Owner order (verbatim as relayed to this lane)

> Owner Dec 15 2026 18:05 CST: after full 2K26 base, pull in full
> Endorphin base, then full bases of everything else needed (standing
> sources), fully wire up; nothing playing wrong; nothing built piece
> by piece other than connecting full pieces together.

Hard boundary (standing, restated in lane brief): no cracked full
Endorphin, no key/serial/dongle/activation bypass — legitimate routes
only. "Full Endorphin base" therefore = the complete behaviour system
assembled from every legitimate piece held: Learning Edition 2.7.1
(same behaviours as full 2.7, export disabled) as the reference/
catalogue source + OpenDMS (MIT reimplementation, vendored) as the
runnable/exportable engine + ReEndorphin (MIT) to run the real LE on
modern Windows for side-by-side reference + PhySim/PhoriaSandbox (GPL)
Godot runtime + ToriLLE (GPL) joint-control face. That assembly is the
full base; no piece of it is hand-tooled from scratch.

---

## 1. FULL INVENTORY — in vs fetched (counts counted this lane unless noted)

### 1a. Endorphin Learning Edition 2.7.1 — HELD, verified, local only

Source record: `~/workspace/endorphin/ENDORPHIN_ACCESS.md`.
Installer `installEndorphinLearningEdition2.7.1.exe` 74,016,536 B,
SHA256 `b06b6105…e5cdd5`, Archive.org free Learning Edition; extracted
tree 390 files / 111 MB in `~/workspace/endorphin/extracted/`.
Proprietary: never enters any repo. Cannot run on this Linux VM
(32-bit Windows binary; Wine routes exhausted Dec 15, logs kept);
Windows-ready with ReEndorphin v2.7.3 (MIT, SHA256-verified, vendored
`vendor/reendorphin/`). First-run email/product-key screen is the
known risk on Windows (NaturalMotion key system gone) — a job with a
route (see §2.5), never a bypass. Motion-file export disabled in LE;
export route is OpenDMS bake (proven, §1b).

Resources tree counted this lane (`extracted/app/Resources/`):

| Folder | Count | Contents |
|---|---|---|
| Behaviours | 95 files | 64 `.nmb` behaviour modules + 31 BehaviourPoses `.elp` |
| Scenes | 57 `.els` | 34 Behaviour Scenes + 23 Sample Scenes |
| Characters | 29 `.elc` | 11 standard body types, 4 stylised, 6 third-party mocap rigs, 4 previous-version, 2 rigs, 2 standard |
| Animation | 48 files | 26 FBX (Audiomotion1 16 + Audiomotion2 10), 21 BVH (EyesJapan), 1 txt |
| Poses | 15 `.elp` | Standing, TPose, Crouching family, Rolling, Sitting family, Weapon family, ArmsRaised |
| Props | 13 `.elc` | BreakingTable, Chair, RoundTable, vehicles, guns, glider, biplane… |
| Tutorials | 77 files | 23 elc / 19 els / 12 fbx / 11 elp / 9 obj / 2 ma / 1 mb |
| Objects / Help / Third Party | 3 / 2 / 11 | obj, PDF manuals, Maya/Max exporters |

Behaviour modules: `M2001.nmb`–`M2026.nmb` (26) + `M3001.nmb`–`M3038.nmb`
(38) = 64. The `.nmb` files are opaque binary (strings check this lane:
no readable names inside) — file-given names only, unknown stays
unknown. The named behaviour catalogue is the 34 Behaviour Scenes,
which are the LE's own one-scene-per-behaviour reference set:

Arms crossed on chest, Arms raised above head, Arms wide of head,
Arms windmill, Arms zombie, Balance, Balance with props, Body damping,
Body foetal, Body stiffness, Catch fall, Fall back and twist with
passive arms, Fall back twist and catch fall, Fall back twist and
cover face, Hands covering face, Hands from behind back, Hands
protecting groin, Hands reach and look at, Hold, Jump, Jump and dive,
Land and crouch, Legs kick, Legs reach, Legs straighten, Physical
Effect Damping, Physical Effect Fluid, Physical Effect Push, Physical
Effect Twist, Stagger, Tackle, Whole body stiffness, Writhe,
Writhe in mid-air. (34)

Sample Scenes (23, multi-behaviour reference compositions): Arrows,
Balcony, Bendy Stick, Bridge Escape, Car Crash, Car Hit, Catch Ball,
Catch Rope, Gymnast Rings, Heli Leap, Kick With Compression, Monster
2 Characters, Multi Martial, Powerboat Crash, Rotating Floor, Soldier
Animation Wheel, Soldier Multi Weapons, Stagger Walk, Sticky Boy,
Sword Play, Tackle, Trapeze, Walk With Gun.

BehaviourPoses (31 `.elp`): cf1–cf6 (catch-fall), r1–r4, rsk1–rsk17,
Scuba1–3, dp. Poses library 15 named (above). Character set includes
the body-type spread (Short/Medium/Tall × plain/Fat/Muscular, Medium
Woman, Child) — the mass/proportion reference for per-wrestler bodies.

IN: all of the above, byte-verified on disk. FETCHED-OWED: nothing
for LE itself. The only LE gaps are runtime (Windows + first-run key
risk) and export (disabled by licence) — both routed in §2, neither
is a fetch.

### 1b. OpenDMS (MIT) — VENDORED + WIRED 9/20, the runnable Endorphin base

Vendored `~/workspace/m-endorphin/vendor/opendms/` (pin 6145917c +
lane-B patches in `opendms-fixes/`), wiring in `opendms-wiring/`
(REPORT.md + `proof/inventory.json`, counted there, spot-verified
this lane against `src/dms/behaviors.js`, 2,781 lines).

- 28 src files; 51 behaviour definitions in `behaviors.js`:
  fluid, pusher, twister, damping, stickiness, bodyStiffness,
  balanceWithProps, catchFall, fallbackTwistCatchFall,
  fallBackTwistCatch, fallbackTwistCoverFace, fallBackTwistCover,
  fallbackTwistPassive, fallBackPassive, headProtect,
  handsProtectGroin, bodyFoetal, tuckAndRoll, hitReaction, flail,
  idleStance, balance, stagger, jump, jumpDive, jumpAndDive,
  landCrouch, crouchPose, tackle, armsWindmill, armsCrossedChest,
  armsCrossed, armsRaisedHead, armsRaised, armsWideHead, armsWide,
  armsZombie, handsBehindBack, handsReachLookAt, reachHold, lookAt,
  hold, chestShove, legsKick, legsReach, legsStraighten, activeTwist,
  writhing, writheMidAir, pushUpRecovery, ragdoll.
  (Duplicates are alias pairs, e.g. reachHold/handsReachLookAt.)
- 42 category items across 5 Endorphin categories: Whole Body 16,
  Hand & Arm 13, Leg & Torso 4, Physical Effects 5, Ground & Ragdoll
  4. 8 selection sets (all/upper/lower/arms/left_arm/right_arm/legs/
  head_neck). Coverage vs LE's 34 named behaviours: every LE behaviour
  scene has an OpenDMS counterpart except none missing at name level —
  the catalogue mapping job (§2.1) proves it row by row, including
  parameter ranges; any LE behaviour with no OpenDMS match becomes a
  named connection/build job, not a silent gap.
- 4 offline stunt presets parsed (tackle, shove, trip, balance) from
  `aiStuntDirector.js` (1,270 lines); tackle adapted + baked.
- Pose library 16, mocap library 48 clips, bone-map entries 74,
  props (8 materials, 6 primitives, 6 fluids), Euphoria brain
  (4 profiles: stuntman/drunk/heavy/injured; 7 states).
- Export paths PROVEN parse-verified: BVH pair (19 joints, 60 ch,
  240 f @60), armature GLB (skinned, 19 joints), scene GLB (both
  actors, unskinned proxies — known defect, job), GLTF-as-GLB,
  resample 240→121 f. This is the export the LE cannot do.
- Endorphin file parser (`endorphinParser.js`): ENS/NMC/NME/NMA +
  zlib/trailer decompress, wired on synthetic samples; real-file
  validation OPEN — and now closable legitimately: the held LE tree
  ships 57 real `.els` scenes + 29 `.elc` + 64 `.nmb` to validate
  against (§2.2). That is the single highest-value connection job:
  it turns the LE catalogue from reference into machine-readable
  behaviour/scene data.
- 4 physics backends declared: Rapier (wired, all bakes), MuJoCo
  (init+step), Jolt (init+step), PhysX (Node init fails, browser
  route untested).

Wired score (REPORT.md): **9/20 wired end-to-end, 6/20 partial,
5/20 vendored-only.** Wired: behaviours (4 exercised: tackle,
reachHold, hitReaction, catchFall — 47 catalogue-only), timeline
bake, stunt presets, character+Rapier, BVH, GLB, GLTF, resample,
parser (synthetic), sensors/dynamicBalance (indirect). Remaining
11/20 are connection jobs in §2.3.

### 1c. Rest of the Endorphin-family base — HELD

- ReEndorphin v2.7.3 MIT — vendored + local; runs real LE on
  Windows 10/11 (Vulkan 1.1+). Reference-video route.
- PhySim (GPL-3.0-or-later) + PhoriaSandbox (GPL-3.0) — vendored,
  run; Godot runtime half (grabbing, active ragdoll) for XXXSL side.
- ToriLLE (GPL-3.0) — vendored; Toribash joint-control face
  (20 joints + 2 grips, extend/contract/hold/relax).
- Our layer already connecting pieces: `opendms-wiring/src/
  guideToOpenDMS.mjs` (15-joint guide → 19-bone clip, guide → scene
  + behaviour layers, preset adapter with proximity trigger restored)
  and `src/playable.mjs` (live timeline + export). Headline bake
  proven: reachHold F64, tackle F81, catchFall F78/F86, hitReaction
  F101 fired reactively off our running/targeting approach.
- Guide library feeding it: 85 guides (Spear 4 motion 42596 + 938
  reversal + 72 wave1 + 11 rope) per MOD_BASE_PLAN; wave1 catalogue
  growing in `m-endorphin-phase4/anim-wave1/`.

### 1d. In vs fetched summary

| Piece | In (held/wired) | Fetched-owed / job |
|---|---|---|
| LE 2.7.1 behaviours/scenes/characters/mocap | 64 nmb, 57 els, 29 elc, 48 mocap, 31+15 poses — all on disk | Runtime on Windows; parser validation on real files |
| OpenDMS engine | Vendored complete, 9/20 wired, exports proven | 11/20 connection jobs (§2.3) |
| Behaviour catalogue mapping LE↔OpenDMS | Name-level match apparent | Row-by-row parameter catalogue (job E-1) |
| ReEndorphin / PhySim / Phoria / ToriLLE | Vendored, run | Per-project video proof where board counts it |
| Full (paid) Endorphin | Not held, discontinued, $9,495 was price | NEVER fetched cracked; LE+OpenDMS is the legitimate full base |

---

## 2. WIRING PLAN — connecting full pieces onto the Bannon-game base

Architecture (one stack, no parallel game): Bannon-game is the base
(real 2K26 arena/models/rigs/anim bank, HUD, entrances, match loop).
On top, the `BANNON_ENDORPHIN` brick from MOD_BASE_PLAN carries three
connected layers, in authority order:

1. **Guide targets (identity):** native paired 2K26 clip playback
   first where held (full 175-joint, base-exact); 15-joint guide
   targets drive pelvis/chest/head direct + limb IK onto rig2k.
   Source Animation Law: move starts looking like the source
   animation on both models.
2. **Behaviour layer (alive):** OpenDMS behaviour definitions run as
   timeline layers over the guide — balance/stagger/catchFall/
   hitReaction/writhe/get-up fire on triggers (frame, proximity,
   impact, loss_of_balance) exactly as the proven headline bake does.
   Behaviour records are data (trigger + parameters + selection set),
   authored/tuned in OpenDMS, baked or stepped live per frame
   (`stepSingleSimulationFrame`; bake ≈7 s/240 f is offline only).
3. **Physics overlay (consequence):** Rapier character bodies +
   sensors/dynamicBalance under the behaviour layer; guide-track
   pre-contact, impulse at contact window (`k26-contact-timing.json`),
   ragdoll/behaviour sell after. Ropes stay `BANNON_ROPES_RAPIER`;
   rope guides attach to it. Physics readout in existing HUD;
   life bars/names/labelled buttons stay on.

Connection jobs, in order (each is connecting a full held piece,
none is hand-building a subsystem):

### 2.1 Behaviour catalogue E-1 (LE 34 ↔ OpenDMS 51)
Row per LE Behaviour Scene: file-given name, OpenDMS definition key,
parameter set/ranges from `behaviors.js`, trigger types, selection
set, exercised-in-bake or catalogue-only. Acceptance: catalogue
landed in repo docs; every LE row mapped or named as a build job;
the 47 unexercised OpenDMS definitions each get a one-scene bake
(the LE Behaviour Scenes are the staging template — same staging,
our engine) so "catalogue-only" goes to zero with video per family.

### 2.2 Parser validation on real LE files
Run `endorphinParser.js` against held real files: 57 `.els`,
29 `.elc`, 64 `.nmb`, 46 `.elp`. Acceptance: parse report with
per-format success counts; ENS→behaviour-layers conversion of the
34 Behaviour Scenes into OpenDMS timeline layers (machine-readable
catalogue, parameters from the actual files, not guessed). Failures
are parser-fix jobs with the failing file named. LE files stay
local; only derived parameter records/catalogue land in repo.

### 2.3 OpenDMS remaining 11/20 as connection jobs
Partial 6 → wired: pose library into a bake (16 poses); retargeter
one clip end-to-end (licence-cleared clip only — bundled 48
unverified, use held 2K26 guide or LE mocap locally); MuJoCo
character bake; Jolt character bake; euphoriaBrain driven as a layer
(profiles/states onto wrestlers: heavy/injured/stuntman/drunk →
damage/fatigue states); (sensors already indirect-wired — count
kept honest). Vendored-only 5 → wired or explicitly parked with
reason: PhysX browser route test; props/fluids into bakes (chair/
table props first — wrestling-relevant); history/sequencer only if
studio UI is re-hosted (park candidate, stated); text-to-motion/
video-to-physics (needs API/sidecar — park candidate, stated);
character/motion assets replaced by licence-cleared skinned wrestler
GLB + joint-map adapter (skinned-model job). Acceptance per job:
rerun report + video + export parse, same as the 9 already wired.
Target: 20/20 accounted — wired, or parked with named reason and
route back. Known defects carried as jobs: hand IK into grab range
(<0.45 m; reachHold alone reached 0.73 m — guide hand curves drive
reach targets per frame), scene GLB unskinned proxies → both actors
skinned, positionsToClip twist approximation stated in code.

### 2.4 Brick integration onto Bannon-game
Per MOD_BASE_PLAN §wiring: `BANNON_ENDORPHIN` brick via
`append_bricks.py` + `build_web.cjs` parity, toggleable, base
untouched when off; guide registry as assets under
`assets/moves/2k26/endorphin-guides/` with file-given names/motion
ids; behaviour layer definitions shipped as data records the brick
steps live; OpenDMS studio stays the authoring/bake tool offline
(BVH/GLB bake-out into Bannon/XXXSL clip slots), runtime is the
brick. No second game, no fork.

### 2.5 LE runtime reference route (Windows)
Install LE + ReEndorphin on a Windows 10/11 machine per
ENDORPHIN_ACCESS.md steps; capture reference video of the 34
Behaviour Scenes + Tackle sample scene for side-by-side eye-check
against our bakes. First-run key screen: if it blocks, route is
(a) check ReEndorphin community guidance (it does not touch
licensing), (b) ask owner — he may hold an old key/email —,
(c) proceed without LE runtime: catalogue + parser + OpenDMS bakes
already carry the base; LE video is reference, not a dependency.
Never a keygen/bypass. This job never blocks the wave.

---

## 3. STANDING-SOURCES FULL-BASE SEQUENCE AFTER ENDORPHIN

From `dynamic-design/PHYSICS_SOURCES.md` (held vs fetch, licences).
Order = closest-to-wrestling-physics first; each is a full-base
connection onto the same Bannon-game + Endorphin stack, not a rebuild.

| # | Source base | Held now | Pull route for the rest |
|---|---|---|---|
| 1 | Euphoria grammar (GTA-class reactions) | Own layer: BANNON_EUPHORIA.js (CatchFall/ArmsBrace, Writhe, Stagger, HeadDodge live; Tackle/FreeFall/Protect/Shield/Reach catalogue), XXXSL active_ragdoll.gd, OpenDMS euphoriaBrain 4 profiles/7 states | EU-1 port held set into core behaviour records; EU-2 GTA/FiveM open reference (natives, anim dicts, licensed FiveM resources) + recover owner's FiveM match code from game disk (preservation-critical) |
| 2 | GTA / FiveM | FiveM resource docs held; match code on game disk only | Recover disk code into repo with manifest; licensed FiveM resources per FIVEM_RESOURCES.md; catalogue movement/combat reference. Retail GTA files never redistributed |
| 3 | Toribash joint control | ToriLLE GPL vendored; mapping landed (22 controllables, 4 states, fracture/dismember thresholds) | TB-W: wire joint-state records under guide motors (hold-all/relax-all, per-chain presets). Game closed (Nabi) — mechanics re-implemented, no assets copied |
| 4 | UFC / grappling | XXXSL BJJ work + 2K submission clips (armbar, guillotine, RNC, kimura — file-given names); no EA retail held | UFC-1: GrappleMap/BJJGraph open data + EA public controls/design docs + licence-checked mocap → transition-graph records (clinch, takedown vs sprawl, denial windows, grapple advantage, stamina) |
| 5 | Gang Beasts | Not held | GB-1: ownership check → own-copy extract + grip/KO parameter catalogue; else build from observable behaviour + OpenDMS grab coupling, parameters recorded as ours. No pirated dump |
| 6 | Human Fall Flat | Not held | HFF-1: ownership check → own-copy extract + grip catalogue; interim two-hand grab from OpenDMS mutual grab + J_Opponent anchors |
| 7 | MDickie / Wrestling Empire | Not inventoried in held records this lane — inventory job first | Check owner's library/repos; Wrestling Empire is the closest wrestling-sandbox reference (match flow, weapons, career) — catalogue systems from owned copy/observable play, re-implement mechanics, no asset copy |
| 8 | Solvers (Rapier/Jolt/MuJoCo/PhysX) | Declared in OpenDMS package.json, Rapier wired | S-1: pin versions + record each LICENSE verbatim in vendor audit before shipping; MuJoCo offline muscle/torque fidelity checks |

Licence law across all: MIT notices stay; GPL (PhySim/Phoria/ToriLLE)
ships GPL-3.0 with source, OpenDMS browser path can ship MIT-clean
alone; proprietary retail (Endorphin LE, GTA, HFF, Gang Beasts, EA
UFC, MDickie) never redistributed — held copies, parameters and
behaviour records are what land; closed mechanics re-implemented
from held/observable material; no cracked binaries, ever.

---

## 4. WAVE ORDER — video proof per wave, nothing playing wrong

Wave 0 (prerequisite, separate lane): full WWE 2K26 base assembled
on Bannon-game, video on real models/arena. Endorphin waves start
on that base, not beside it.

- **Wave E1 — Catalogue + parser (data proof):** E-1 catalogue
  (34 LE rows ↔ 51 OpenDMS defs) + parser run over 57 els/29 elc/
  64 nmb/46 elp with success counts. Proof: catalogue doc + parse
  report landed; no video owed (no movement claim), counts stated.
- **Wave E2 — Behaviour families exercised:** one-scene bake per
  unexercised definition, staged like the LE Behaviour Scenes,
  grouped by the 5 categories (Whole Body 16, Hand & Arm 13,
  Leg & Torso 4, Physical Effects 5, Ground 4). Proof: video per
  family, eye-checked vs LE scene staging (and LE reference video
  if §2.5 lands); wrong-facing/wrong-branch = fail, re-bake.
- **Wave E3 — Behaviour layer on the real base:** BANNON_ENDORPHIN
  brick in Bannon-game; Spear 4 (motion 42596, plain named headline)
  + Clothesline 14 (42556) with behaviour layers firing
  (reachHold wrap, tackle/catchFall/hitReaction on receiver),
  physics readout on, second entry speed/mass showing measurably
  different sell. Proof: one video, desktop framing, real arena/
  models, HUD/life bars/labelled buttons on, banner with file-given
  name + motion id, ffprobe-verified, eye-check side by side vs
  source guide skeletons. Grab-range job (<0.45 m) closed or shown
  honestly in numbers on screen.
- **Wave E4 — OpenDMS 20/20 accounted:** remaining 11 connection
  jobs (§2.3) each with rerun report + video/export parse; parked
  items named with reason. Proof: updated wiring table 20/20.
- **Wave E5 — Full move-family coverage:** behaviour layers bound
  across guide families as the 2K26 bank binds (spear/lariat/
  clothesline/grapple/reversal/rope…), each family video-proven
  before its board row moves. Percentages move only on proof.
- **Waves S1–S7 — Standing sources in §3 order:** Euphoria records →
  FiveM recovery → Toribash joint face → UFC transition graph →
  Gang Beasts grip/KO → HFF two-hand grab → MDickie systems
  catalogue. Each wave: full piece connected onto the stack, video
  proof in the real base (caught-dive→clinch→takedown chain for
  UFC, two-hand lift/throw for HFF, hold/relax presets for Toribash,
  bail/brace/stagger/writhe for Euphoria), eye-check vs source
  reference, parameters/records landed, licence audit updated.

Acceptance, every wave ("nothing playing wrong"): right segment/
branch (hit vs reversal vs miss), right pairing, right facing/
orientation/alignment (J_Opponent paired alignment, not position
only), headline proof uses the plain named move first, variants
labelled as variants, file-given names only (unknown = hash/motion
id), checked by eye side by side against source before presenting,
video ffprobe-verified, zero arena/audience/audio 404s, HUD on.
A technically complete clip playing as the wrong move is a failure.

## Ranked next actions (on wave-0 completion)

1. E-1 catalogue + parser validation (E1) — cheapest, unlocks
   machine-readable behaviour parameters from real LE files.
2. Behaviour-family bakes (E2) — zeroes catalogue-only definitions.
3. BANNON_ENDORPHIN brick + Spear/Clothesline proof (E3) — first
   Endorphin layer visible on the real base.
4. Windows LE reference capture (§2.5) in parallel — never blocks.
5. OpenDMS 11 connection jobs (E4), then standing sources S1–S7.
