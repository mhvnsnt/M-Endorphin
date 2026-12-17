# M-Endorphin WHOLE-BANK batch pipeline — run + landed Dec 16, 2026

Owner order Dec 15 (batch method): one automated pipeline over the whole
bank, extract/convert every held clip to guide format in parallel by
family, auto-register file-given names/segments/pairing/facing
(J_Opponent position+rotation), auto-validate tracking/contact/facing,
proof reels per family, humans review flagged only. No hand-tooling, no
invented names (unknown stays hash/motion id), right segment/branch
(hit vs reversal vs miss — motion 938 Spear opp on Apron = opponent
REVERSAL), headline plain named moves.

Owner YES Dec 16 21:52 CST, verbatim: **"go ahead anyway run batch
pipeline over whole animation bank and land it"** — that yes covers the
flagged execution step. Run same session, landed on main.

## What ran

`scripts/batch_pipeline.py` (resumable, pose cache in `.batch-cache/`,
4-process parallel by motion group) over **every held converted clip on
this machine**: anim26 bundles 20_roles (451) + 22/23/24_base (480 each)
+ 25_base (99) = **1,990 clips / 515 motions**, 682 with J_Opponent
tracks. Batched-numpy FK, same math as
`docs/phase4/anim-wave1/scripts/guide_lib.py pose_at`, verified against
it in-run: max diff 4.97e-05 m. Auto-pairing same motion + same frame
count, all ordered pairs, duplicate-identical clips excluded from
pairing, movement/non-move motions singles only (never invented pairs).
Alignment modes scored per pair: as-is own-root, defender at attacker
J_Opponent frame-0 placement+yaw; facing_gate deterministic rigid
corrections (identity / defender rot180 own pelvis / defender rot180
attacker pelvis / translate-mirror) recorded per entry. Gate (strict
facing_gate): contact ≤0.35 m, initial pelvis separation ≥0.30 m,
face-to-face both ≤65° at frame 0 (behind/side classes labelled),
no sustained torso-centre interpenetration ≥12f, pelvis not below
−0.15 m. Singles: named/role-known + pelvis sane, else flagged.
Segment/branch from file-given name only: reversal 48 / miss-reach 74 /
sync 2 / unknown 1,340 entries. Motion 938 registered family=reversals,
segment=reversal, file name kept — never the plain spear.

Already-landed material built on, not duplicated: bulk-wave1 registry
(550 fetched clips / 378 entries / 150 PASS, 67 of those clips also held
locally and re-checked here in local form) and the 85-guide set
(69 pass / 16 flagged, Bannon-game docs/ENDO_WAVE2_BATCH_CHECK.md).
Bannon-game origin/main 164c540 / batch7 0150569: move bank bound
599 records / 351 motions — Bannon wiring counts unchanged by this lane
(guides land in M-Endorphin; Bannon endorphin-guides sync is the
integrator's next step).

## Counts (checked / pass / flagged, denominators stated)

Denominators: 8,459 motions enumerated / 8,321 library moves /
11,372 clips parsed-enumerated / 31,521 raw clips (old Bannon) /
9,837 converted unique anim26_01–25 / 14,999 CAM records.

**This run: 1,464 entries checked (526 pairs + 938 singles) over all
1,990 held clips / 515 motions — 1,109 PASS, 355 FLAGGED.**
Pairs 393/526 pass; singles 716/938 pass.

| family | checked | pass | flagged | pairs pass/total | singles pass/total | motions | clips |
|---|---:|---:|---:|---:|---:|---:|---:|
| boots_strikes | 80 | 73 | 7 | 29/36 | 44/44 | 60 | 116 |
| clotheslines_lariats | 5 | 5 | 0 | 3/3 | 2/2 | 4 | 8 |
| grapples_throws | 381 | 342 | 39 | 198/237 | 144/144 | 171 | 618 |
| movement | 453 | 439 | 14 | 0/0 | 439/453 | 90 | 453 |
| other | 435 | 160 | 275 | 117/185 | 43/250 | 174 | 620 |
| reversals | 48 | 39 | 9 | 24/32 | 15/16 | 11 | 80 |
| spears | 5 | 4 | 1 | 3/4 | 1/1 | 1 | 9 |
| springboard_rope | 49 | 39 | 10 | 15/25 | 24/24 | 4 | 74 |
| submissions | 8 | 8 | 0 | 4/4 | 4/4 | 2 | 12 |

Flagged file-exact in `flagged.json` (355). Top reasons: unnamed/TBD
single quarantined from move set 207 (kept hash/motion-id only),
sustained bodies-clipping, initial separation <0.30 m, no contact,
pelvis below floor (apron/floor-context segments, e.g. motion 938
variants at −0.99/−1.03 m). Humans review flagged only.

## Outputs landed

- `registry_wholebank.json` — 1,464 entries: file-given name, motion
  id, family + base family, segment/branch, paired/single, clips,
  bundles, J_Opponent presence, alignment mode + correction, contact
  m/frame/pair, separation, facing frame0/contact, verdict + reasons.
- `counts.json`, `flagged.json`, `held_clips_inventory.json`
  (1,990 clips with sha256).
- PASS **named** guides exported playable3d entry format, 15 Hz full
  span, chunked ≤70/file: `playable3d/guides_wholebank_<family>[_partN].js`
  — 513 guides (boots_strikes 73, clotheslines_lariats 5,
  grapples_throws 342, other 3, reversals 39, spears 4,
  springboard_rope 39, submissions 8). Unnamed/TBD and movement PASS
  entries stay registry-only until named — never shipped as a move.
  Not yet wired into playable3d/index.html (sibling lane owns playable;
  wiring = script tags + registry merge, next integrator step).
- Proof reels per family `proof/<family>.mp4` + contact sheets,
  ffprobe-verified h264 960×540 15 fps, eye-checked (pairs face each
  other, contact, defender sells/falls; 938 reads reversal segment):
  boots_strikes 23.3 s, clotheslines_lariats 11.3 s,
  grapples_throws 20.5 s, movement 13.9 s, other 14.4 s,
  reversals 20.1 s, spears 3.8 s, springboard_rope 14.7 s,
  submissions 4.0 s. Copies at
  `~/workspace/your_files/m-endorphin-batch-<family>.mp4`.
  Reel moves listed in `proof/reels.json` (plain named first).
- Resumable pipeline: `scripts/batch_pipeline.py` +
  `scripts/render_reels.py`. Re-run rebuilds registry/counts/guides
  deterministically from the pose cache.

## Remaining exact (not held converted on this machine)

- Converted bank 9,837 unique; held here 1,990; **7,847 converted
  clips not on this machine** (anim26_01–19 bundles held by
  Savi/Top Rope side). Pipeline takes them unchanged when landed here:
  drop zips in, extend ZIPS, re-run.
- Verified-linkage motions 1,224 (4,829 clips); 3,282 verified clips
  neither held locally nor in bulk-wave1 — fetchable from
  mhvnsnt/Bannon `assets/moves/2k26/clips-animit/<HASH>.json` +
  held k26conv converter (bulk-wave1 route, 550-clip fetch precedent).
  Next wave: fetch+convert+run pipeline over those, family order
  spears/clotheslines/boots first.
- File-known motions with unextracted MotionArea bank: **6,981**
  (of 8,459) — no clip hash exists until bank extraction (Oracle
  route); pipeline input once extracted.
- Flagged 355 for human review; per-frame J_Opponent root-fix
  alignment (bulk-wave1 mode) is the named refinement for flagged
  pairs before any hand review.
- Board: unchanged on this lane (percentages move only on in-game
  proof; registry/guide counts above are the proof for this wave).
