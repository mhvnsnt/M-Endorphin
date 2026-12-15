# Lane D — First real guide-data move (M-Endorphin phase 2)

Date: 2026-12-15. Lane dir: `~/workspace/m-endorphin-phase2/guide/`.
Repo (`~/workspace/m-endorphin/`) untouched; coordinator integrates.

**Result: done, no wall.** A held, converted WWE 2K26 spear pair was
reachable on this machine, extracted into the Dynamic Move Layer guide
schema, and used to drive the phase-1 prototype physics body in place
of its placeholder poses. Proof video shows source guide skeleton
(left) side-by-side with the physics body (right), clean run plus a
defender-sidestep interruption run, contact sheet checked by eye.

## 1. Source clip (exact, file-given names only)

Candidate search: record indexes of the local anim26 bundles
(`~/workspace/top-rope-anim26-22..25/record_index_*.csv`) joined
against the bundle zips gave 22 distinct spear/clothesline clips
present locally, across motions 938 ("Spear opp on Apron"), 1284
("Spear vs Double Stacked Opp in Corner"), 4759 ("Reach - Left Arm
Clothesline 2") and 50723 ("Triple Clotheslines"). Chosen: the
motion 938 pair below, because both segments carry the full 70-track
set including `J_Opponent`, share frames/fps/source file, and read
cleanly as charge → contact → sell → recovery.

| | Attacker segment | Defender segment |
|---|---|---|
| Clip id | `AF7622E55AE253BC` | `4F392CDEDBD486EF` |
| Location | `~/workspace/top-rope-anim26-23/anim26_23_base.zip!anim26/AF7622E55AE253BC.json` | same zip, `anim26/4F392CDEDBD486EF.json` |
| sha256 (zip entry) | `5e963258f408bc2aaeb8c8601ecc3e21198934c4bdf5316c5d7b875ffeff0752` | `b1a5a82a2b9588242ad4efd381b4530029bc971b768cba227fee80f03e6ba197` |
| File-given move name | "Spear opp on Apron" | "Spear opp on Apron" |
| motion_id | 938 | 938 |
| Raw source file (clip metadata) | `MotionArea_00760_00975.clips` | same |
| Frames / fps / duration | 259 / 60 / 4.317 s | 259 / 60 / 4.317 s |
| Tracks | 70 (incl. `J_Opponent`, `J_Dock`, foot-IK, fingers, cameras) | 70 |

Honest role note: source roles are unknown for both clips
(record_index `role=unknown`, `_retarget.action_role=null`,
`performers[0].role="attacker"` for both — converter default).
Attacker/defender assignment is by observed motion, stated in the
guide JSON: `AF7622…` charges ~2.4 m head-lowered into the other
body; `4F392C…` stands at the attacker's `J_Opponent` spot and
doubles over. No names were invented; the move name and ids above
are file-given.

What the segment actually is (observed, side-by-side sheet): attacker
sprints in crouched, drives head/shoulder into the defender's
midsection at ~0.42–0.47 s (arms fork forward around the defender
during the tackle, per the owner's spear standard), defender doubles
over but stays on his feet (apron context), attacker backpedals bent
over and recovers to standing by ~3.5 s, defender recovers standing.
It is a spear contact + sell + reset segment, not a takedown-to-mat
spear; that is what the held data shows and it is labelled as such.

## 2. Extraction → guide JSON

`scripts/extract_guide.py` (rerunnable, args for zip/clips/rest/out)
→ `guide_spear-opp-on-apron_motion938.json` (542,525 B,
sha256 `f4c280c2b64e55ffb31edb5c8a381a8a57ec72450b0bec7d89bcb3af8359ac05`).

Method, each step validated against the files:

- FK over `~/workspace/top-rope-savi-batch1/universal_rest.json`
  (175 joints, faces +Z, left +X, Y up, metres). Rest FK reproduces
  every joint `world_t` to <0.1 mm.
- Clip quaternions are bind-relative, composed `local_q * clip_q`.
  The reverse order puts feet up to 0.87 m off the ground; this order
  keeps planted feet at ~0.05 m and the standing defender's head at
  1.71 m.
- Hips `p` track = world offset from bind in stored axes, converted
  `[x, y, -z]`. Defender placed at attacker `J_Opponent` frame-0
  `[x, y, -z]` (stored `[-0.2018, 0, -3.0064]` → defender 3.0064 m
  in front, 0.2018 m to the side), per
  `top-rope-savi-quality/RIG_ROUND_BRIEF.md`.
- Alignment proof: with that placement, attacker head comes within
  **5.3 cm of defender chest at frame 28 (t=0.467 s)** and first
  within 0.45 m at frame 25 (t=0.417 s) — the paired alignment is
  exact, not tuned.
- Output space: prototype space (x forward, y up, z right), converted
  handedness-preserving from 2K universal space.

Guide contents (schema per `docs/DYNAMIC_MOVE_LAYER.md` §2):
`move_id`/`file_given_name`/source provenance with hashes, actors,
duration 4.317 s, phases (approach/contact boundaries measured from
joint distances, impact_sell/recovery labelled template/observed),
alignment incl. full `J_Opponent` curve, root motion both actors,
IK target curves (hands, feet, head, shoulders, chest contact, hips,
both actors), joint targets (130 samples at 30 Hz × 15 joints ×
2 actors, world positions; source rotations stay in the k26c/2
clips), contacts with measured timing, timing windows, strength
profile (labelled template defaults, not source data), exit states.

Numbers: 259 source frames @60 fps → 130 guide samples @30 Hz;
contact t=0.417 s, closest approach t=0.467 s; attacker root covers
2.36 m in the first 0.5 s (sprint entry; instantaneous peak root
speed 11.4 m/s at frame 25 is a keyframe-interpolation spike in the
hips track, recorded as measured, motors smooth it in the drive).

## 3. Physics drive + proof video

`scripts/drive_guide.mjs` imports the copied prototype body
(`prototype/src/ragdoll.js`, verlet active ragdoll, capsule contact
+ impulse, ground friction; gravity −12.5 as prototype TUNE) and
drives it purely from guide targets — no placeholder poses.
Body proportions are fitted to the source rig (constraint rest
lengths = median joint distances across the guide; prototype STAND
torso is 0.50 m vs rig 0.33 m and could never track). Motor strength
follows the guide strength profile and drops after physics-detected
contact, so momentum/contact can push bodies off-guide.
`scripts/render_video.py` renders `proof/guide-move.mp4`
(1280×540, 30 fps, 284 frames, 9.47 s, 1,356,529 B,
sha256 `c626ed6d0bf99d67a6c8b180504d297ae0acaec3d1a5d9f2bc7ccc57a9ea770c`)
+ `proof/contact-sheet.jpg` (checked by eye) +
`proof/drive-output.json` (per-frame guide vs physics + errors).

- **Run A clean:** physics contact detected at t=0.417 s — exactly
  the guide's measured contact time. Max penetration 3.8 cm.
  Mean tracking error attacker 5.7 cm / defender 5.2 cm over the
  whole segment; approach ~4.5 cm; peak deviation 18.7 cm at impact
  (physics pushing off-guide, as designed); both bodies recover to
  the guide end pose (defender pelvis within ~1 cm of guide).
- **Run B interrupted:** defender guide targets sidestep +0.65 m
  laterally from t=0.25 s (labelled test offset, not source data),
  attacker guide unchanged. Contact becomes glancing (max pen
  2.1 cm vs 3.8 cm), attacker peak deviation drops to 11.9 cm, and
  the defender ends 0.65 m aside — same guide, different physical
  outcome.

By-eye check of the contact sheet: source and physics panels read
the same move at every sampled time (sprint crouch → head/shoulder
into midsection, defender doubles over → backpedal → both standing);
feet stay grounded, no floating, no explosion, no interpenetration
beyond the 3.8 cm contact correction. Rendering is skeleton/capsule
oblique projection (screen_x = x + 0.45·z), not the Three.js scene —
chosen for exact side-by-side comparison; the simulated body is the
prototype's own `ragdoll.js`, unmodified except constraint rest
lengths fitted as above (done in the drive script, not in the copy).

## 4. Walls / limits (honest)

- No access wall for this move: converted clips + rest rig + record
  indexes are all local. Oracle-only material was not needed.
- Roles/phase semantics in the source are unknown (above); segment
  branch identity (which CAM record/branch of motion 938 this pair
  serves) is not in the local files checked.
- Guide joint targets are world positions, not rotations; a
  rotation-space guide needs the universal-rig local frames exported
  per joint (extractor already computes FK, small extension).
- One segment only; no grab constraint yet (hands follow guide, do
  not attach), no ropes/apron geometry, defender sell is guide-biased
  rather than pure behaviour. Strength profile is template tuning.
- `J_Opponent` y-sign convention is untested by this pair (stored
  frame-0 y = 0.0); brief says negate y and z, extractor negates z
  only for hips/opponent — recheck on an elevated-apron pair
  (e.g. the 266-frame motion-938 segments, `J_Opponent` y = ±1.07).

## 5. Files

- `GUIDE_REPORT.md` (this file)
- `guide_spear-opp-on-apron_motion938.json`
- `scripts/extract_guide.py`, `scripts/drive_guide.mjs`,
  `scripts/render_video.py`
- `proof/guide-move.mp4`, `proof/contact-sheet.jpg`,
  `proof/drive-output.json`
- `prototype/` — copy of phase-1 prototype (src/tools/index/package)

Reproduce: `python3 scripts/extract_guide.py && node
scripts/drive_guide.mjs && python3 scripts/render_video.py`

## 6. Ranked next steps

1. **Bulk-extract the other 20 local spear/clothesline clips**
   (motions 1284/4759/50723 + remaining 938 segments) with the same
   extractor — it is already clip-agnostic; pairing/role assignment
   by observed motion is the only per-pair step. Why first: proves
   the pipeline generalizes and builds the guide library.
2. **Grab constraint on guide contact** (hands attach to defender
   pelvis/waistband at measured contact, force-limited): turns the
   spear wrap into a drive-through and is the HFF-grab plug point.
3. **Rotation-space joint targets + per-joint strength** in the
   extractor, for the Godot/OpenDMS adapters that need local frames.
4. **Five-repeat variation test** (entry speed/angle/fatigue/weight)
   on this guide per DYNAMIC_MOVE_LAYER §8 — Run B is the first
   interrupt data point.
