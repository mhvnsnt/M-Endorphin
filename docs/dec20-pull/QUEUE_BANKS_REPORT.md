# M-Endorphin held-banks lane — named queue search (Dec 20, 2026)

## Verdict: ALL FOUND locally, staged here
All 5 named motions are in MotionArea banks already on this machine from the
Oracle bf03 pull (Dec 19): `~/workspace/top-rope-oracle-clips/pull-dec19/clips-flat/`
(290 .clips, 1,567,154,752 B, sha256 verified 290/290 vs release manifests).
Copies staged in `banks/` beside this report; sha256 re-verified exact vs
`pull-dec19/manifest_rows.json`. No pirated dumps used; owner repos/local only.

| Motion | Name (file-given) | Bank | Entries in bank | Decoded where |
|---|---|---|---|---|
| 33902 | Sweet Chin Music 1 | MotionArea_33901_34000.clips | 11 | already bundled anim26_full_03/13 |
| 22602 | Pedigree 5 (+ Attitude Adjustment 8, Powerslam 12, Butterfly DDT 2, Styles Clash 2, Powerbomb 18, Chokeslam 13 — same motion) | MotionArea_22602_22603.clips | 28 | NEW in anim26_26–55 (bf03 decode) |
| 56221 | Avalanche Pedigree 1 | MotionArea_56200_56250.clips | 2 | already bundled anim26_full_09/13 |
| 56520 | Avalanche Pedigree 2 | MotionArea_56500_56900.clips | 4 | already bundled anim26_full_04/08 |
| 33965 | Spear / Spear 17 | MotionArea_33901_34000.clips | 8 | already bundled anim26_21_base/full_10 |

Total 53 clip entries; per-entry hash/frames/tracks/bank index in `queue_entries.json`
(from `top-rope-oracle-clips/decode-dec19/bf03_entries.json`, 80,610 entries).
Roles (attacker/receiver) NOT asserted — no role-map match recorded; tracks vary
(73/26/11/3), pairing must come from source, not guessed.

## Staged banks (sha256, bytes)
- MotionArea_22602_22603.clips — 1,399,856 — f7cad8b6957881195021f26e392d022175c5ab49eb86eb62ce03350c5c9465dc
- MotionArea_33901_34000.clips — 10,538,056 — 2283eb4af01a4337cbd5f05959add00999affae33faec973b46dc1ac13c46ed9
- MotionArea_56200_56250.clips — 5,930,376 — 7451bb97d1a7b55310d4843a2b88a967b7718acfb47e2cd87c587f4ea57389f9
- MotionArea_56500_56900.clips — 5,398,304 — ba145a045a8322e88ee926ff37d21e9a790ee299673398a0ac4924d25ded798c

## Where they are NOT
- Bannon-game main tree (GitHub API, 20,003 entries, not truncated): 0 `.clips`,
  0 MotionArea-named files; none of the 53 hashes as clips-animit filenames
  (decoded forms live inside anim26 bundle zips, see table).
- M-Endorphin main tree (4,556 entries): 0 `.clips`, 0 MotionArea files.
  (Spear guides there are motion 938/1284/42596, not 33965.)
- WWE-2k-repo `muse/2k26-raw` (11,885 entries): 40 MotionArea banks, motions
  <2020 only (bakedfile01/03); none of the 4 queue banks.
- WWE-2k-repo exact-path checks (contents API, 24 checks): the 4 banks at
  `2k26-raw/extracted/2k26-subsets/{bakedfile01,bakedfile03}/Animation/Acts/Basic/`
  = 404 on main, land/held-clips, land/bf01-bf03-remainder.
  land/held-clips does hold decode check logs for 33901_34000 (655 entries, ok),
  56200_56250 (154, ok), 56500_56900 (128, ok) under
  docs/lane-records/arcade-fight-move-2k26/lane-conversion/logs/checks/;
  22602_22603 check log = 404.
- Local clones ~/workspace/m-endorphin, bannon-bound-bf01-dec20 (Bannon-game),
  bannon/, endorphin/: 0 filename hits for IDs/names/MotionArea.
- bf01 pull (Dec 20, 96 banks): 0 entries for any of the 5 motions.

## 7,224 extraction set status
7,224 = file-known motions in Bannon-game `assets/moves/2k26/animit-motion-map.json`
(by_clip_status: verified 1,224 / file-known 7,224 / cae-only 8 / unlinked 3;
all 5 queue motions still listed file-known, clip_records 0 there — index is
Nov 22/Dec 17 vintage, not updated for bf03 decode).
- bf03 banks on disk cover 6,564 of the 7,224 file-known motions (10,806 CAM
  records; decode SUMMARY Dec 19–20). 19,622 new clips decoded/converted 0 errors,
  landed anim26_26–55 on Bannon-game main; queue Pedigree5 clips are among them,
  other queue clips were already in anim26_01–25/full bundles.
- Remaining true gap: 588 file-known motions whose MotionArea banks are in
  neither staged bf03 nor staged bf01 subsets (bf01 Dec 20 pull covered 0 of
  them; correction in top-rope-oracle-clips/bf01-dec20/SUMMARY.md). Needs
  extraction from bakedfile01.cak / fg bins on Oracle or other archive route.
- Bank sizes for queue banks in ranked decode list: 33901_34000 = 59 motions/259
  records; 56200_56250 = 50/53; 56500_56900 = 31/34; 22602_22603 = 1/7.

## Next
1. M-Endorphin lane can decode/convert the 53 queue entries straight from
   `banks/` here (K26Decode route already proven Dec 19) or pull the already-
   decoded forms from the anim26 bundles named above; pair roles from source.
2. Update animit-motion-map/move-bank-index file-known status for bf03-covered
   motions so the queue stops reading as missing.
3. 588-motion remainder: Oracle cak/fg extraction, separate lane.
