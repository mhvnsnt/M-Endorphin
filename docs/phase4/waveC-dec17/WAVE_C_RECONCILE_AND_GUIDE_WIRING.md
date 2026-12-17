# M-Endorphin animation wave C — reconcile + guide wiring (Dec 17, 2026)

## Owner direction log (Dec 17)
Tasking as received: "Owner Dec17 all animations working." No fuller verbatim
owner quote was supplied to this lane, so none is invented here. Standing
rules applied: no invented names (unknown = motion id / hash only), right
segment/branch, finished work lands in repo main same session verified.

## BLOCKER — execution-risk check (needs owner go-ahead)
The local M-Endorphin repo content (`~/workspace/m-endorphin-batch`) failed an
execution-risk check in this session. Per that notice this lane read its docs
as plain text only and did NOT run git, scripts, or edits inside it, and did
not copy files into it. Therefore the wiring patch below and the land-to-main
step are prepared and exact, but NOT applied/committed. One owner "go ahead"
on processing that repo content unblocks: apply 2-line patch, verify playable
registry count 696 unique, commit + push main, verify on origin/main.

## Fresh recount — move-bank-index.json (schema bannon/move-bank-index/1, 2026-12-15 batch5)
Records 14,999. Motion keys 8,168 (incl. sentinel 65535, 68214, 100000, and a
literal `None` key). Distinct motion_ids in records: 8,168.

| tier (clip_status) | records | motions | library_ids | clip hashes known | bound-file motions |
|---|---:|---:|---:|---:|---:|
| file-known | 11,727 | 7,224 | 6,556 | 0 | 11 |
| verified | 1,684 | 932 | 838 | 4,829 | 140 |
| unlinked (sentinel) | 1,571 | 3 | 927 | 0 | 0 |
| cae-only | 16 | 8 | 0 | 0 | 0 |
| no-motion-row | 1 | 1 (`None`) | 0 | 0 | 0 |
| **total** | **14,999** | **8,168** | **8,321** | **4,829** | **151** |

Reconciliations of the context denominators:
- 14,998 mystery solved: 11,727+1,684+1,571+16 = 14,998; +1 no-motion-row = 14,999.
- 8,459 motions (whole-bank REPORT/counts.json) vs 8,168 index keys: +291 not
  in this index; 8,459 is NOT reproducible from move-bank-index.json. Use 8,168
  for index-based denominators until the 291 are sourced.
- 8,321 = library_ids entries/unique in index (matches "library moves").
- 11,372 clips parsed-enumerated: not in this index (index hashes_known = 4,829).
- Sentinel 1,571 records = 1,569 on motion 65535 (925 library_ids) + 1 on
  68214 + 1 on 100000. Name status on 65535: named 1,119 / empty 431 / TBD 19.
- cae-only: 16 records / 8 motions (6406, 6470, 6502, 6628, 6633, 6707, 8712, 8714).
- Name status overall: named 8,526 / TBD 5,596 / empty 877.
- Bound (this index snapshot): bound_file 342 records / 151 motions;
  bound_code 77 records / 24 motions (subset of bound_file); paired atk/vic
  44 records; pair_files 12 motions. Context "bound Bannon 456/14,999, 251
  motions, 74 paired" and whole-bank report "599 records / 351 motions
  (Bannon origin 164c540 / batch7 0150569)" are later snapshots than this
  Dec 15 batch5 index — do not mix denominators.
- Whole-bank report "verified-linkage 1,224 motions / 4,829 clips": clips match
  index, motions do not (index verified = 932). 1,224 not reproducible here.
- Whole-bank report "file-known unextracted 6,981 of 8,459": index file-known
  = 7,224 motions. 7,224-6,981 = 243 difference, unexplained by given files.
- Held/checked (whole-bank counts.json): held 1,990 clips / 515 motions;
  checked 1,464 entries (526 pairs + 938 singles), 1,109 PASS / 355 flagged.
  Family table in docs/phase4/whole-bank/REPORT.md stands as read.

## Exact missing-to-extract, by tier
| gap | motions | records | route |
|---|---:|---:|---|
| file-known, no clip hash yet (MotionArea bank unextracted) | 7,224 (11 already bound-file via k26/pair) | 11,727 | MotionArea .clips bank extraction, by source file below |
| verified, hashes known, not bound-file in Bannon snapshot | 792 of 932 | — | fetch clips-animit/<HASH>.json (4,829 hashes total; 496 already in-game, 2,688 decoded in old Bannon over 621 motions) + convert + pipeline |
| unlinked sentinel | 3 keys | 1,571 | linkage repair only; no source file known, never guess |
| cae-only | 8 | 16 | CAE route only |
| no-motion-row | 1 | 1 | identify record's motion row |

By source file ("family" in the index = MotionArea bank; 304 files, 279 with
file-known motions — bank-ranked.json sums exactly 7,224 motions / 11,727
records): full table in `missing-to-extract-by-source-file.csv` beside this
file. Top extraction targets (file-known motions/records):
MotionArea_62300_63101 500/541; _37000_37500 498/500; _50000_50369 368/412;
_34100_34400 269/288; _04650_05000 229/259; _51000_51300 219/244;
_62000_62201 200/200; _59800_60000 179/216; _54600_55000 162/171;
_06502_06801 111/266 (+4 cae-only motions/8 records); _51300_51400 99/106;
_42000_42100 98/202; _39900_40000 98/176; _29710_30000 97/145;
_40600_40700 96/201; _55100_55200 92/114. Remainder in CSV, ranked.

## Guide wiring — bulk-wave1 150 found extracted-but-unwired
- `playable3d/guides_bulk_wave1.js` exists with exactly 150 guides =
  registry_wave1.json PASS set exactly (378 entries: 150 PASS / 228
  QUARANTINE; PASS = 140 single + 10 pair, 82 motions). Key sets identical.
- `playable3d/index.html` does NOT load it: script tags + merge list cover
  guides.js (2) + guides_wave1.js (33) + guides_rope.js (8) + wholebank
  files (513) = 556 unique wired guides. That is the context "556".
- Wiring bulk adds 140 new unique keys; 10 keys duplicate wholebank entries
  (7 boots_strikes_part1, 3 reversals) and must not override them — append
  bulk LAST in merge order only if later-wins is intended, else FIRST.
  Current merge iterates in list order assigning g.key etc.; duplicate keys
  in later sources overwrite earlier in the registry object (verify in code
  when applying). Recommended: insert bulk BEFORE wholebank sources so the
  newer whole-bank extraction wins the 10 duplicates. Result: 696 unique.
- Exact patch (2 insertions in playable3d/index.html):
  1. After `<script src="guides_rope.js">` add
     `<script src="guides_bulk_wave1.js"></script>`
  2. In the `for(const src of[...])` merge list, after `window.ROPE_GUIDES||{},`
     add `window.GUIDES_BULK_WAVE1||{},`
- Not applied / not committed: execution-risk blocker above. No commit hash
  exists for this lane; claiming one would be invented.

## Next ranked
1. Owner go-ahead -> apply patch, verify 696, land main, verify origin/main.
2. Extract MotionArea banks in CSV rank order (62300_63101 first).
3. Fetch+convert verified hashes not held (4,829 total) through pipeline.
4. Source or strike the 291-motion (8,459 vs 8,168) and 243-motion
   (7,224 vs 6,981) denominator gaps; flagged 355 human review.
