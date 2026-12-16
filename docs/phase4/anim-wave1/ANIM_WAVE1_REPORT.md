# M-Endorphin phase 4 lane B — Animation fill-in wave 1: DONE / PROVEN

**72 real WWE 2K guides extracted** (29 measured pairs + 43 singles) in
playable3d/guides.js entry format, covering movement, grapple/lock-up,
clothesline, lariat, big boot, spear family, reversals, strike and
grapple throw. The hand-tooled playable3d moves now have real guide
replacements for clothesline, strike and grapple throw; Swanton/dive has
no verified/held clip anywhere searched and is labelled **not-yet-real**
below with its exact fetch job — never present the hand-tooled dive as
the move.

Proof video: `proof/anim-wave1-source-skeletons.mp4` (960x540, h264,
15 fps, 874 frames, 58.27 s, 3,574,705 B, sha256
`521c4da7de3d6ac6553e784a8fe1d8117a089089c02dbfa6154b9cd64f58d16c`,
ffprobe-verified, faststart) + `proof/contact-sheet.jpg`, eye-checked:
pairs face each other, defender sells/falls in clothesline / big boot /
lariat / spear / strike, suplex + hip-toss defender airborne then down,
waist-lock bodies intertwined, movement singles read as locomotion.
Some variant segments start mid-contact or with defender already down;
those are labelled variant segments, branch identity unknown.

Integrator bundle: `guides_wave1.js` (`window.GUIDES_WAVE1`, 72 keys,
2.4 MB) + individual `guides/*.json` + `wave1_catalogue.json`.

## Owner corrections (verbatim, as received by this lane)

> OWNER CORRECTION Dec 15 2026 17:07 CST (priority, alongside physics): owner could tell clothesline, Swanton, strikes in video were hand-tooled, not actual WWE 2K animations. STOP hand-tooling animations. Use ALL WWE 2K animations first, get them ALL working, labelled, organized, every single one. Your wave-1 extraction is now the front of a full-bank programme: prioritize real guides for the moves currently hand-tooled in playable3d (clothesline, Swanton/dive, strike, grapple throw) so integrator can REPLACE them with real guide data; anything not extracted must be labelled not-yet-real, never presented as the move. Catalogue counts exact, file-given names only. Post verbatim in your report.

> OWNER CORRECTION Dec 15 2026 17:08 CST: stop writing notes of honest limits instead of doing the work; laziness called honesty. Every limit is a job to break through same session: fetch it, wire it, fix it, prove it. Missing clip = go find it in held material/repos/disk before calling it a fetch job. Reports lead with done/proven. Disk Errno 122 possible despite free space — sweep verified-landed duplicates if hit. Post verbatim.

Laws applied: PULL ANIMATIONS CORRECTLY (right segment/branch, pairing,
facing/orientation, alignment, eye-checked, plain named headline first,
variants labelled, ONLY file-given names, unknown stays unknown);
Source Animation Law (source animation on both models first, physics
variation on top). Motion 938 = opponent REVERSAL branch of Spear opp
on Apron, owner-identified, file name kept, never the spear itself.
Plain "Spear" motion 33965 is not held (fetch job below); headline
plain named spear stays Spear 4 motion 42596 (existing guide), with
Spear 11 / Spear 18 pairs added this wave.

## What was fetched, not just found locally

Local zips (anim26_20_roles + 22–25) hold 1,991 unique converted clips
and zero big boot / Swanton / plain clothesline pairs. Breakthrough
route used same session: verified motions in move-clip-linkage carry
clip hashes; raw clips fetched from owner repo
`mhvnsnt/Bannon assets/moves/2k26/clips-animit/<HASH>.json` via gh api
(53 raw clips, `fetched/raw/`, 38 MB) and converted with the held
`k26_to_universal.py` converter + held bone maps + clip-joint-hashes
from Bannon-game (`fetched/converted/`). That produced the real
Clothesline 14 pair, Big Boot 10 + 12 pairs, Spear 11 + 18 pairs,
Running Lariat, Short-Arm Lariat 2, Running Forearm Smash 3,
Rebound Elbow Strike 3, Reversal - Running Knee Lift 4 pairs.
Searched before calling anything missing: local zips + record indexes,
move-clip-linkage, animit clip/motion/move maps, clip-catalog,
candidates files, bannon-move-bank indexes. Swanton motions
(42113, 45141, 45156, 45165, 45518) and plain Spear 33965 appear in
none of the parsed clip indexes — their MotionArea banks were never
extracted/parsed, so no clip hash exists to fetch by.

Disk Errno 122 hit at lane start (workspace quota); work ran in /tmp,
quota freed by sweep, deliverables landed in staging. /tmp also filled
(512 MB) during proof render; fetched clips moved to staging first.

## Inventory counts per family (exact, this session)

Bank context: 31,521 raw clips / 9,837 converted unique / 14,999 CAM
records / 8,526 named (record); linkage 8,167 motions; local converted
on this machine 1,991 clips (zips 20/22/23/24/25); J_Opponent
alignment 976 moves (record). Family = file-given name match in
linkage, sentinel motion 65535 excluded. "Verified" = linkage status
verified (clip hashes known, fetchable from Bannon repo as above).
"Owed" = named motions file-known only, no local clip, not verified —
their MotionArea bank must be extracted/parsed (Oracle) before any
clip can be fetched. Full data: `inventory.json`.

| family | named motions | verified motions | verified-bank clips | local converted clips | wave-1 guides (pairs+singles) | owed file-known motions |
|---|---:|---:|---:|---:|---:|---:|
| movement walk/run/turn | non-move: 292 motions, 1,748 linkage clips | — | — | 13 locomotion-role + 10 turn candidates | 23 singles | non-move bank parse for full set |
| grapple/lock-up | 6 | 2 | 99 | 96 + 51 tie-up-role | 10 (2+8) | 2 |
| clothesline | 116 | 17 | 57 | 3 | 5 (2+3) | 98 |
| lariat | 56 | 10 | 43 | 5 | 5 (4+1) | 45 |
| big boot | 34 | 4 | 35 | 0 | 2 (2+0) | 30 |
| spear (all spear-named) | 35 | 8 | 48 | 19 | 9 (5+4) | 27 |
| reversals | 248 | 26 | 224 | 70 | 9 (7+2) | 217 |
| Swanton/dive | 124 | 0 | 0 | 0 | 0 — NOT-YET-REAL | 124 |
| strike (hand-tooled replacement) | 479 | 60 | 257 | 97 | 5 (2+3) | 401 |
| grapple throw (hand-tooled replacement) | 550 | 114 | 447 | 98 | 4 (4+0) | 419 |

Guide-extracted before this wave: spear/clothesline only (14 bulk
guides + Spear 4 + 938 reversal). Wave 1 adds every family above
except Swanton/dive.

## Wave-1 guides (pairs, measured)

Closest = min attacker-joint to defender-joint distance over the pair;
sep0 = initial pelvis separation (pairs with sep0 < 0.3 m were rejected
as coincident duplicates and re-paired or demoted to single).

| family | motion | file-given name | frames | closest m | sep0 m |
|---|---:|---|---:|---:|---:|
| clothesline | 42556 | Clothesline 14 | 166 | 0.178 | 0.90 |
| clothesline | 50723 | Triple Clotheslines | 527 | 0.089 | 0.99 |
| big_boot | 42569 | Big Boot 10 | 176 | 0.073 | 1.51 |
| big_boot | 42597 | Big Boot 12 | 156 | 0.074 | 1.66 |
| lariat | 50451 | Seven Star Lariat 1 2 | 340 | 0.011 | 1.27 |
| lariat | 50451 | Seven Star Lariat 1 2 | 122 | 0.024 | 1.20 |
| lariat | 42670 | Running Lariat | 230 | 0.114 | 0.81 |
| lariat | 50577 | Short-Arm Lariat 2 | 321 | 0.144 | 1.05 |
| spear | 42552 | Spear 11 | 239 | 0.053 | 1.04 |
| spear | 42635 | Spear 18 | 96 | 0.062 | 0.57 |
| spear | 938 | Spear opp on Apron (variant) | 265 | 0.041 | 3.26 |
| spear | 938 | Spear opp on Apron (variant) | 266 | 0.056 | 2.37 |
| spear | 1284 | Spear vs Double Stacked Opp in Corner | 198 | 0.035 | 1.11 |
| spear | 1284 | Spear vs Double Stacked Opp in Corner | 286 | 0.039 | 0.38 |
| strike | 42583 | Running Forearm Smash 3 | 158 | 0.080 | 1.00 |
| strike | 42590 | Rebound Elbow Strike 3 | 185 | 0.161 | 0.81 |
| grapple_lockup | 100 | Waist Lock Grab & Lockup (2k22) | 101 | 0.091 | 0.38 |
| grapple_lockup | 100 | Waist Lock Grab & Lockup (2k22) | 121 | 0.078 | 0.67 |
| grapple_throw | 50501 | Suplex 1 | 401 | 0.016 | 1.27 |
| grapple_throw | 50501 | Suplex 1 | 104 | 0.160 | 1.05 |
| grapple_throw | 50254 | Hip Toss 1 | 156 | 0.015 | 1.14 |
| grapple_throw | 50024 | Scoop Slam 7 | 276 | 0.065 | 0.75 |
| reversal | 938 | Spear opp on Apron — REVERSAL branch, owner-identified | 259 | 0.144 | 3.02 |
| reversal | 42555 | Reversal - Running Knee Lift 4 | 226 | 0.161 | 3.36 |
| reversal | 40 | Reversal - punch - trent seven (+5 file names) | 184 | 0.026 | 0.37 |
| reversal | 40 | Reversal - punch - trent seven (+5 file names) | 221 | 0.042 | 0.35 |
| reversal | 135 | Grab Reversal - Rope Stunned (+2 file names) | 386 | 0.030 | 1.33 |
| reversal | 18164 | Reversal - Bro-Ton (+2 file names) | 356 | 0.073 | 1.63 |
| reversal | 41 | Reversal - Venom Strike - Left / Right | 269 | 0.107 | 1.27 |

Singles (43, labelled single/reach/branch unknown, no pair partner
measured): clothesline 42610 Clothesline 12, 50469 Short-Arm
Clothesline 1, 4759 Reach - Left Arm Clothesline 2; lariat 4660
Reach - Leg Lariat; spear 42578 Spear 6, 42591 Spear 8 (pair segments
start in contact, sep0 < 0.3, demoted), 54 multi-name apron motion;
strike 4794/4808/4812 reach segments; reversal 42592, 4832;
movement 23 (13 locomotion-role + 10 turn candidates, motion-id only,
no file-given name); grapple tie-up 8 (motions 102/170/191/220,
observed role only). Full list in `wave1_catalogue.json`.

Guide format = playable3d/guides.js entries: `{name, move_id, label,
relative_pos, relative_yaw_deg, facing_check, frames:[{t,a,d}]}` at
15 Hz, x forward / y up / z right, defender placed by J_Opponent
frame-0 placement + yaw where present (mode recorded per guide;
as-is pairs carry no J_Opponent rotation, facing as-authored).
Extra provenance fields: family, branch, source_clips, source,
source_sha256, alignment_mode, closest.

## Wiring notes for integrator (replace hand-tooled, do not add beside)

- I clothesline: drive `clothesline_motion42556_*` (Clothesline 14
  pair) as headline; Triple Clotheslines 50723 as variant. Delete
  hand-tooled clothesline pose. Reach single 4759 = whiff/reach
  branch data, not the connect.
- J strike: `strike_motion42583_*` Running Forearm Smash 3 pair
  headline, 42590 variant. Delete punchPose hand-tooling.
- K grapple: lock-up from grapple_lockup 100 pairs + tie-up singles;
  throw on completion from grapple_throw 50501 Suplex 1 / 50254
  Hip Toss 1 / 50024 Scoop Slam 7 pairs. Delete grapplePose +
  hand-tooled throw impulse timing; contact frame = guide
  closest.first_within_0.45m_frame / 60.
- L spear: keep Spear 4 42596 headline; add Spear 11 / Spear 18
  pairs as variants. Plain Spear 33965 still owed (fetch job).
- R reversal: 938 259f reversal pair (owner-identified) vs spear;
  42555 / 40 / 135 / 18164 / 41 reversal pairs by context.
- O dive/Swanton: **not-yet-real**. No real guide exists in held
  material. Label the current dive not-yet-real in HUD/banner or
  disable until fetch job lands; never present it as Swanton.
- Movement: WASD/Shift from movement singles (locomotion-role clips,
  measured travel in catalogue a_travel_m; turn candidates labelled
  with measured root yaw). Pick by speed, loop-trim at integrator.
- Big boot / lariat: new inputs or context strikes from big_boot
  42569/42597 and lariat 50451/42670 pairs.
- Physics: guide motors base-exact first (Source Animation Law),
  defender motor strength drops after measured contact frame for
  dynamic sell variation; singles drive attacker only, defender
  reacts physically.

## Fetch jobs (exact, after searching held material)

1. Swanton/dive (124 motions, 0 verified): extract+parse
   MotionArea_45100_45190.clips (Swanton Bomb 2/3, Swanton 450),
   MotionArea_42100_42150.clips (Running Swanton),
   MotionArea_45500_45540.clips (Springboard Swanton Bomb) from
   bakedfile01/03 on Oracle, AnimIT-convert, then this lane's
   fetch/convert/pair pipeline. Until then: not-yet-real.
2. Plain Spear 33965 + Spear 2/5/7/13/15: MotionArea_33901_34000.clips
   bakedfile01/03 Oracle extraction, same pipeline.
3. Big Boot 1 (42351, bakedfile01 only) and other owed file-known
   motions per family table: MotionArea extraction per
   `inventory.json` owed_sample clip_file/caks; verified motions
   (clothesline 17, lariat 10, big boot 4, spear 8, reversal 26,
   strike 60, grapple throw 114) need no Oracle — fetch hashes from
   Bannon repo and convert, exactly as this wave did. That is wave 2:
   every verified motion in these families, then full bank.
4. Clothesline 12 / Short-Arm Clothesline 1 pair partners: segments
   held, measured alignment > 0.35 m in all placement modes; try
   frame-shift pairing in wave 2 before calling partner missing.

## Files

- `ANIM_WAVE1_REPORT.md` (this file), `inventory.json`,
  `wave1_catalogue.json`, `local_clips_index.json`
- `guides/` 72 guide JSONs, `guides_wave1.js` bundle
- `proof/anim-wave1-source-skeletons.mp4`, `proof/contact-sheet.jpg`
- `fetched/raw/` 53 raw clips from Bannon repo, `fetched/converted/`
- `scripts/extract_wave1.py`, `scripts/fix_pairs.py`,
  `scripts/inventory.py`, `scripts/render_proof.py`,
  `scripts/guide_lib.py`, `scripts/k26conv.py`
- Reproduce: `python3 scripts/extract_wave1.py && python3
  scripts/fix_pairs.py && python3 scripts/render_proof.py`
  (fetch step needs gh auth; raw/converted cached in fetched/)

## Ranked next steps

1. Integrator replaces hand-tooled clothesline/strike/grapple-throw
   with wave-1 pairs, labels dive not-yet-real, video proof.
2. Wave 2 verified-motion sweep: all verified motions in the nine
   families via Bannon-repo hash fetch + convert + pair (no Oracle
   needed), then every verified motion in the bank (932 motions).
3. Oracle MotionArea extraction for Swanton + plain Spear banks
   (fetch jobs 1–2), then file-known owed motions family by family.
4. Frame-shift pairing for single-demoted segments (Clothesline 12,
   Short-Arm Clothesline 1, Spear 6/8, reach strikes).
