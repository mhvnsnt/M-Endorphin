# Anatomy / body systems catalogue — boss order 2026-12-15 20:44 CST
PARTIAL: proxy proof only; final anatomy meshes/systems fetch-queued/installed below. Procedural skeleton = proof default; Bannon models selectable, not proof.

## 1. Why model rigs bend/twist (held wave2 code, read-only)
`m-endorphin-wave2/upload/Bannon-game/tools/bricks-endorphin/endorphin_limbs.js`:
- Only 15 joint POSITIONS driven (JOINTS L28), no rotations/twist data from guide. Engine retarget must invent bone roll (parallel-transport aim, header L5-7).
- Twist/intermediate joints are plain midpoints: faTwL/R = mid(elbow,hand,0.5), wrists/ankles/clavicles interpolated (L200-213) — forearm twist bone gets no pronation/supination signal, skin weights twist around invented roll = candy-wrapper limbs.
- No joint limits/constraints anywhere in brick; authority lerp + vel=0 (L226-232) forces positions even if model segment lengths differ from guide skeleton → elbows/knees bend wrong way / hyperextend to reach targets.
- Guide z negated, sell pitch/scale around pelvis (L181-199) further distorts limb lengths.
Procedural skeleton didn't show it: it draws guide positions directly, true to source.
FIX PATH (pulled, not hand-tooled): 2K22 decoded ragdoll joint limits held (22 bodies, 59 capsules, 21 joints with limits — HELD_MATERIAL_INVENTORY L50; 2K26 new_rig_proto.hkt fetch job) + OpenDMS motorized joints/limits (MIT, held local) + pyPBD BallJoint/BendTwistConstraint (MIT, INSTALLED this lane, verified import) as constraint layer. Models return as proof only after limits+twist-from-source (full 175-joint rotations, not 15 positions) pass eye-check.

## 2. Pulled systems by layer (licence / status)
| Layer | System | Licence | Status |
|---|---|---|---|
| Character creation | MakeHuman/MPFB (parametric body/face/skin/eyes/rig/weights, Blender present /usr/bin/blender) | code GPL/AGPL, assets CC0/CC-BY | CATALOGUED, install MPFB extension next (no account) |
| Character creation | MetaHuman / Character Creator / DAZ Genesis (held DAZ material in league shelves) | proprietary/Unreal-only/per-seat | FETCH: held DAZ anatomy/morphs from boss repos 23:00; MetaHuman/CC study-only unless boss licences |
| Anatomy meshes | BodyParts3D 4.0 (bones/organs/vessels/nerves/muscles/skin) | CC BY 4.0 | FETCH download (free, attribution) |
| Anatomy meshes | Z-Anatomy (3,892 structures) | CC BY-SA 4.0 (share-alike on model files) | FETCH download, keep SA files separate |
| Anatomy meshes | Human Reference Atlas organs | CC BY 4.0 | FETCH download |
| Skeleton/organs/cavities | BodyParts3D+Z-Anatomy registered to 175-joint rig; skull/brain/eyeballs/teeth in sets | as above | DESIGN below |
| Soft tissue/fat/face wobble | PositionBasedDynamics/pyPBD XPBD+FEM tet/triangle, BendTwist | MIT | INSTALLED venv, import verified (FEMTetConstraint etc.) |
| Soft/fluid blood/guts | SPlisHSPlasH SPH | MIT | CATALOGUED, pip pySPlisHSPlasH install next |
| Bruise/blood decals | decal/wound layer on damage map; bevy_carnage wounds/bruise/bleed kernels | MIT/Apache-2.0 | CATALOGUED (Bevy; port kernels/design reference) |
| Fracture/bone-out | bevy_carnage fracture + 2K ragdoll limits; bone mesh from BodyParts3D exposed at fracture site | MIT/Apache + CC BY | DESIGN |
| Dismember/decapitate | manifold3d boolean slice + trimesh | Apache-2.0/MIT | INSTALLED + PROVEN slice watertight (metrics.json) |
| Dismember systems | bevy_carnage chunk break, EzySlice (Unity), Mesh Cut System | MIT/Apache, MIT, MIT | CATALOGUED |
| Explosion/guts | SPlisHSPlasH particles + organ meshes as rigid/soft chunks + bevy_carnage viscera | MIT | DESIGN |
| Commercial reference | GTA6/MK/UFC6 gore/face-wobble level = target bar; held GTA/FiveM = NONE (inventory L33-40), UFC/MK files not held | proprietary | FETCH exact: boss repos GTA/FiveM recovery (game disk record), MK/UFC material if in repos — 23:00 queue, no guessing |

Counts: 13 layers catalogued / 3 installed (pyPBD, trimesh, manifold3d) / 1 proven (manifold slice + proxy video) / 6 fetch-queued downloads / 3 design-only.

## 3. Wiring design
- Anatomy attaches to 175-joint 2K rig + procedural skeleton FIRST (organs parented pelvis/chest/head segments, cavities = torso capsule volumes from 2K ragdoll capsules).
- Damage map per body part (head/chest/armL/R/legL/R/back) accumulates from contact-timing/impulse; thresholds: bruise decal → blood → fracture (bone-out mesh swap) → dismember (manifold slice at joint plane, chunk becomes physics body) → decapitate/explosion (organ chunks + SPH).
- Face wobble: pyPBD soft particles on cheek/jaw anchored head joint, impulse at contact frame (UFC bar).
- Fat/soft: XPBD volume/distance constraints over torso/limb proxies, stiffness by body composition dial (MakeHuman weight/muscle).
- Endorphin/Euphoria triggers: hurt-part clutch reads damage map; dismember/fracture changes behaviour set (one-arm grab etc.).
- Gates: joint limits (2K ragdoll), collision/interpenetration, connected-reaction, eye-checked full-length video per layer. Models selectable only until constraint fix proven.

## 4. Damage progression (boss 2026-12-15 20:46) — PARTIAL proxy, 3D game frame
Boss 20:48: skeleton/mocap = animation QA/gates ONLY, never presented as game. Game proof = 3D bodies, ring/arena, game camera, HUD. Real 2K arena file NOT held locally = PARTIAL headline; ring+3D bodies+HUD in proof, arena backdrop proxy, real arena fetch-queued.

### Top-level stack per layer (source/licence/status)
| Layer | Top-level source | Licence/status |
|---|---|---|
| Behaviour body | Endorphin LE behaviours + OpenDMS (MIT) + Euphoria/GTA classes | OpenDMS held; Endorphin tree swept FETCH; GTA not held FETCH |
| Character/rig | WWE 2K26 175-joint rig + decoded ragdoll limits/capsules (2K22 held, 2K26 hkt FETCH) | held/FETCH |
| Creation | MakeHuman/MPFB CC0 assets; DAZ Genesis held shelves; MetaHuman/CC proprietary study-only | install/FETCH |
| Anatomy | BodyParts3D CC BY + Z-Anatomy CC BY-SA (separate) + HRA CC BY: skull/brain/eyes/teeth/organs/cavities/vessels | FETCH download+register |
| Soft/fat/face wobble | pyPBD XPBD/FEM MIT INSTALLED; UFC face-wobble = target bar, files not held | installed/FETCH ref |
| Skin/bruise/swell/cut | bevy_carnage wound kernels MIT/Apache (port) + decal layer on damage map | catalogued |
| Blood fluid/drip/pool | SPlisHSPlasH SPH MIT; drip particles + mat decal pool/smear persistence | install queued; proxy proven |
| Teeth/nose/mouth bleed | zone bleed sources in model below; anatomy meshes FETCH | model proven proxy |
| Fracture/skull crack | bevy_carnage fracture + BodyParts3D bone exposed + 2K limits | design |
| Dismember/decap/explode | manifold3d+trimesh INSTALLED proven slice; organ chunks + SPH; MK/GTA6 = bar, not held | installed/FETCH ref |

### Progression model (code/damage_progression.py, wired code/damage_3d.py)
Per zone (eye/brow/nose/lip/teeth/jaw/cheek/forehead/skull/chest/ribs/arms/legs/back): integrity, swelling, bruise, cut_depth, bleed_rate ml/s, fracture, hits, cumulative force. Hit input = contact-gate data {zone, force Ns, surface fist1/elbow1.3/knee1.5/weapon2.5/mat0.7, contact point}; repeat same spot multiplier 1+0.35/hit. Stages: intact>reddened>bruised>swollen (eye closes)>cut>dripping>flowing>fractured. Zone bleed/swell/fracture factors: nose/teeth/lip bleed heavy, eye swells shut, brow/forehead cut+run. Clotting decays bleed; between-rounds heal (swell/cut reduce, bruise persists); between-match reset option. Perf: state O(zones), drips capped particle pool, mat stains capped decal list, SPH only for guts/explosion events.
Blood transfer: drip particles from bleeding zones fall to mat -> stains+pool grows, smear on contact movement; striker hitting bleeding zone gains transfer (hands/chest); blood_on_self accumulates chest/face; cleanup/reset per match, persistence within match.
Proof metrics (9 hits): eye reddened>swollen>cut, nose bruised>fractured bleed 2.31, teeth fractured, forehead dripping, mat pool 0.56, transfer 0.32, total bleed 2.64 ml/s proxy scale. Video proof/damage-progression_3d-game.mp4 16s full-length eye-checked frames 0.5/8/15.5. Skeleton version labelled QA only, not game proof.
Counts update: 16 layers catalogued / 3 installed / 2 proven proxy (slice, damage 3D) / 8 fetch-queued / 3 design-only.
