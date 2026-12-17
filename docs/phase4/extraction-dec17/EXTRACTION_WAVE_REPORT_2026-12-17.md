# M-Endorphin extraction wave — investigation + execution (Dec 17, 2026)

No commit/push made (coordinator integrates). Nothing only in /tmp.
No animations hand-tooled. Unextracted material is NOT claimed done.

## Denominators (from tasking / waveC recount)
- Bank records 14,999; index motions 8,168.
- File-known unextracted: 7,224 motions / 11,727 records (304 source
  MotionArea files, 279 with file-known motions; top bank
  MotionArea_62300_63101 = 500 motions / 541 records).
- Verified-linkage hashes 4,829 over 932 motions (index tier).
- Held converted clips before this wave: 1,990 / 515 motions;
  whole-bank checked 1,464 entries, 1,109 PASS / 355 flagged.

## Found on this machine (full ~/workspace filename sweep, .git/browser/agents pruned)
- MotionArea `.clips` banks: **0 files**. `.cak` files: **0**.
  `fg-*.bin` pieces: **0**. MotionArea-named files: only
  `top-rope-2k26-controller/MotionAreaData.decoded.json` (73,936 B) +
  `scratch/MotionAreaData.jsfb` (20,696 B) — data, not banks.
  Inventory: `inventory.json` beside this report.
- Extractor present: AnimIT K26Decode (.NET 8, built binary)
  `bannon-bank-waveB-dec17/work/K26Decode/bin/Release/net8.0/K26Decode`
  with C# source — the industry-standard MotionArea bank decoder used
  by waveB. No CakeView/AuroraForge binaries on local disk (vendored
  only in WWE-2k-repo per waveB doc; `tools/cakeview` path on
  `muse/2k26-raw` returned 404 via gh API this session — path/branch
  in that doc needs re-verification before relying on it).
- Decoded clips-animit hash files locally: 863 plain `.json` +
  863 retargeted in `bannon-lane-batch9/old/.../clips-animit*`;
  `.json.jgz` hash/named clips across Bannon checkouts: 8,208 files,
  4,081 unique filename stems (named-move clips in `moves/clips`
  included). Unique 16-hex hash files: 2,278.
- Manifests: Bannon-game local checkout manifest count 453 (Dec 15);
  waveB current-manifest 1,382 (batch7); batch9 meta manifest 4,943
  (waveB+batch8 union, generated Dec 17); batch9 landing9 manifest
  5,341 entries (batch9 lane actively landing Dec 17 morning — counts
  moving, not touched by this lane). Remote Bannon-game
  `clips-manifest.json` exists (1,910,474 B via gh API).

## Top banks: Oracle-only, verified again this session
- gh API live check: runner `oracle-ppp`
  (mhvnsnt/physics-playground-pwa) **offline**; runner `oracle-bannon`
  (mhvnsnt/Bannon) **offline**. Bannon-game / WWE-2k-repo: no runners.
- Workflow "Oracle staged clips pull (read-only tar)"
  (physics-playground-pwa) is active but cannot run on an offline
  runner; NOT dispatched (would queue to expiry, as Dec 15/16 probes).
- Remote exact-path check this session:
  `WWE-2k-repo muse/2k26-raw .../bakedfile03/Animation/Acts/Basic/MotionArea_62300_63101.clips`
  = 404. WaveB doc records 132 exact-path checks, 0 found, across
  WWE-2k-repo/Bannon branches + Bannon-game; top banks staged only on
  Oracle VM `/data/2k/extracted/2k26-subsets/bakedfile03/Animation/Acts/Basic/`
  (290 .clips). Alternate route fg-01.bin: only parts 000–073 of 626
  landed in repo (~55 GB missing); no local pieces.
- Therefore extraction of the 7,224 file-known motions / 11,727 records
  could NOT run this session: no bank material reachable. Extracted
  this session from MotionArea banks: **0 / 7,224 motions**.

## Already-decoded present banks (waveB, same morning, not re-run)
40 present banks (motions 0–2020 range) decoded with K26Decode:
4,543 entries / 3,249 distinct hashes, linkage-verified 3,249/3,249,
+3,169 clips / 474 motions landed, manifest 1,382 → 4,551. These do
not move the file-known tier. Raw .clips were not retained locally
(swept), hence the 0 above.

## Verified-linkage clips reachable locally (this session's execution)
- Linkage map `bannon/work/Bannon-game/assets/moves/2k26/move-clip-linkage.json`:
  4,829 verified rows / 4,829 unique hashes / 932 motions.
- Reachable as local hash files: **2,224 / 4,829 hashes (46.1%),
  550 / 932 motions**. Missing locally: 2,605 hashes (list:
  `verified-linkage-missing-local-hashes.txt`) — fetchable from
  Bannon/Bannon-game clips-animit repos per whole-bank REPORT.
- Nonmove map: 1,748 hashes / 292 motions, 26 reachable locally.
- Wire-ready manifest with exact local paths, names (file-given only,
  TBD stays TBD), frames/tracks: `verified-linkage-reachable-local.json`.
- Data validation of every reachable verified clip (full read = gzip
  CRC for .jgz, header clip_hash/motion_id/frames/tracks/ok/finite vs
  linkage): **checked 2,224, PASS 2,119 (548 motions), FLAGGED 105**.
  All 105 flagged are `bannon-lane-batch9/old/...retargeted` copies
  swept off disk mid-validation by the concurrent batch9 lane (local
  paths gone on recheck), not proven data failures; their hashes are
  in the reachable manifest for repo re-fetch. Detail:
  `verified-reachable-validation.json`.
- Guide conversion of these: **0 converted this session** — pipeline
  execution-risk blocker below. Extracted from banks: **0**. So
  PASS-guide count stays at whole-bank 1,109 / 1,464 checked.

## Batch8 pairs
`bannon-lane-batch8/batch8_stats.json`: selected 100 motions,
pairs_built 36 (36 non-null pair entries), totals_after bound
741 records / 451 motions, paired 149 motions / 182 records,
new_clips 395. Only 11 / 395 batch8 hashes are present as local hash
files (rest landed via API / swept) — pair clips are in repo/manifest,
not local disk. Guide conversion of the 36 pairs NOT run: see blocker.

## BLOCKER — guide conversion pipeline execution-risk check
The M-Endorphin repo content (`~/workspace/m-endorphin-batch`, incl.
`docs/phase4/whole-bank/scripts/batch_pipeline.py`) failed an
execution-risk check in this session (same as waveC lanes). Per that
notice: plain-text reads only; no running its scripts, no git inside
it, no copying its files. So verified clips above are validated and
wire-ready by manifest, but guide conversion (PASS/flagged guide
entries) was NOT run and is NOT claimed. One owner "go ahead" on
processing that repo content unblocks, in order:
1. Run whole-bank pipeline over the 2,224 reachable verified clips
   (+ fetch 2,605 missing hashes from repo clips-animit first).
2. Convert batch8 36 pairs + waveB early-bank clips (pair-gate first;
   roles unknown until then).
3. When Oracle runner/SSH returns: pull top banks
   (62300_63101, 37000_37500, 50000_50369, 34100_34400, 51000_51300,
   45280_45300; ~118 MB expanded top five) → K26Decode --decodebank →
   verify vs linkage → pipeline. That binds 1,854 motions / 1,985
   records in one wave (waveB count), then remaining ~250 staged banks
   in waveC CSV rank order toward 7,224 / 11,727.

## Files produced (~/workspace/m-endorphin-extraction-dec17/)
- EXTRACTION_WAVE_REPORT_2026-12-17.md (this file)
- inventory.json (banks/CAK/extractor/animit/batch8 filename sweep)
- verified-linkage-reachable-local.json (2,224 hashes, exact paths)
- verified-linkage-missing-local-hashes.txt (2,605 hashes)
- verified-reachable-validation.json (per-clip PASS/FLAGGED)
