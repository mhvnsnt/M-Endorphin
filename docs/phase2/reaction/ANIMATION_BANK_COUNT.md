<!-- Lane I, phase 2 reaction. Coordinator: land as
     docs/ANIMATION_BANK_COUNT.md in mhvnsnt/M-Endorphin; correct the
     "~32k converted clips" line in HELD_MATERIAL_INVENTORY.md /
     README.md / SOURCE_COMPLETENESS_BOARD.md per §4 below. -->

# Animation Bank Count — verified held wrestling/combat animations

Date: 2026-12-15 (owner expansion 11:26 CST, Lane I)
Repo home when landed: `mhvnsnt/M-Endorphin` `docs/ANIMATION_BANK_COUNT.md`

Owner estimate to verify: **20,000+ wrestling/combat animations
already in hand across repos.**

## Verdict, plainly

**Confirmed, and exceeded — on raw held clips.** The owner holds
**31,521 raw WWE 2K26 animation clips** (AnimIT JSON, old Bannon
`assets/moves/2k26/clips-animit/`, measured record Dec 14) plus
**14,999 move records** indexing them (re-verified Dec 15). But the
usable, converted pool is much smaller and must not be overstated:
**9,837 unique converted clips** (anim26 bundles), and bound/wired
counts are in the hundreds. One correction: the standing
"~32k converted clips" line is **wrong** — it double-counts the 451
role clips and mislabels the raw pool as converted (§4). Records
and clips are different units and are never added together:
records reference clips; adding them double-counts the same
animations.

## Method (what was actually checked today)

Local, counted directly this session: anim26_22–25 + anim26_20_roles
zip central directories and clip stems; `top-rope-crosswalks/`
CSVs (row counts, linkage split); `top-rope-savi-batch1/` maps
(clip-catalog, animit clip/motion/move maps, move-clip-linkage
hash census, animit-coverage counts); record indexes
anim26_22–25; Endorphin local tree extension census; Lyra
animation manifest rows. Records cited, not re-counted today:
31,521 raw clips and 4,315 anim26_01–19 clips (RIG_ROUND_BRIEF.md,
Dec 14, "measured from the files in this repo"; clips-animit tree
is too large for the GitHub API, 502 per Dec 15 move-bank index);
8,298 sent-set stems (anim26_22–25 manifests, zip central
directories); Dec 15 move-bank index totals (CAMMoveData decoded
directly that day, sha256 on record); Top Rope bound 1,635
(Dec 14 record, definition not re-verified). Duplicates: converted
pool counted by **unique clip stem** across bundles (manifests
verify zero overlap bundle-to-bundle); raw/retargeted/converted
trees overlap each other and are **never summed**.

## 1. Move records (the index, not clips)

| Count | Value | Source |
|---|---:|---|
| CAMMoveData records | **14,999** | Dec 15 move-bank index (decoded `CAMMoveData.jsfb` directly) + local `cam_record_to_damage_index.csv` counted today: 14,999 rows |
| Named in file | 8,526 / 14,999 | Dec 15 index; names file-given, never invented |
| Literally "TBD" in file | 5,596 / 14,999 | Dec 15 index |
| Empty name in file | 877 / 14,999 | Dec 15 index (8,526+5,596+877 = 14,999 ✓) |
| Distinct motion ids | 8,168 | Dec 15 index (linkage covers 8,167 motions / 14,998 records; record 10319 absent from linkage — the 1-motion difference, stated) |
| Library rows (moveset creator) | 8,321 over 6,792 motions | animit-move-map counted today: 8,321 rows |
| File-given names per motion | 8,167 rows | `motion_id_file_given_names.csv` counted today |
| Records verified (clip bank extracted + parsed) | 1,684 / 14,999 | Local CSV linkage split counted today ✓ |
| Records file-known (bank file named, not extracted) | 11,727 / 14,999 | Local CSV counted today ✓ |
| Records cae-only / unlinked (sentinel motions) | 16 / 1,571 | Local CSV counted today (1,684+11,727+16+1,571+1 unknown = 14,999 ✓) |
| Motions verified / file-known / cae-only / unlinked | 932 / 7,224 / 8 / 3 of 8,167 CAM motions | move-clip-linkage counted today (motion-map adds 292 nonmove motions: verified 1,224 of 8,459) |
| Linkage clip hashes (unique) | 4,829 | move-clip-linkage census today (clip entries = unique hashes, no dup) |
| Paired alignment | 976 moves `J_Opponent` p-track / 679 offset-baked / 33 neither (1,688 two-person moves) | RIG_ROUND_BRIEF record; 0.0 cm/frame verified on motions 50161 + 15409/4022 |
| Damage index rows (unjoined — no shared key in files) | 2,136 | Local CSV counted today; join status unjoined_unknown on all rows, never fuzzy-joined |

## 2. Clips held (the animations themselves)

| Pool | Count | State | Source / verification |
|---|---:|---|---|
| **Raw AnimIT clips, old Bannon `clips-animit/`** | **31,521** | Raw decoded JSON per hash, in repo | RIG_ROUND_BRIEF Dec 14 measured record; not re-counted today (tree API 502) |
| Converted anim26_01–19 | 4,315 | Converted (k26c, universal rig), sent to Savi | Brief record |
| Converted anim26_20_roles | 451 | Converted; idle/walk/jog/run/get-ups/sells/stumbles/tie-ups/rope lean/pin | **Verified today**: local zip = 451 clip JSONs + ACTION_TABLE.json + README (453 entries) |
| Converted anim26_21_base | 3,532 (derived) | Converted, sent | Derived: 8,298 sent-set − 4,315 − 451; brief states roles had 0 overlap with 01–19 |
| Sent-set anim26_01–21 unique stems | 8,298 | Converted | anim26_22–25 manifests (zip central directories), zero overlap with 22–25 |
| Converted anim26_22 / _23 / _24 / _25 | 480 / 480 / 480 / 99 = **1,539** | Converted from raw clips-animit, hash-verified per manifest | **Verified today**: zip clip stems counted; union with roles zip = 1,991 unique stems, no duplicates |
| **Total converted unique clips** | **9,837** | Converted subset of raw pool | 8,298 + 1,539; manifests: after bundle 25, remaining decoded-not-sent candidates = 0 |
| Raw clips not yet converted | ≈21,684 | Raw only | 31,521 − 9,837 (converted stems are a subset of raw: 22–25 + roles sourced hash-verified from clips-animit) |
| Retargeted tree, old Bannon `clips-animit-retargeted/` | 10,409 files (1.97 GB) | Retargeted form | Dec 15 index record; **overlaps raw/converted — not added to any total**; 2,785 of 4,829 linkage hashes present there |
| Parsed clip-record census (Nov 22 maps) | 11,372 rows: MotionArea 8,312 / CaeAdvanced 707 / reversals 2,353 | Catalogued records in 151 parsed files (clip-catalog: 11,343 records) | animit-clip-map counted today; of these convertible skeleton 5,263, in-hand/decoded 5,277, landed 97 (Nov 22 snapshot, superseded by Dec 15 bound counts) |
| Full CAK bank estimate | 73,986–84,138 distinct clip records | **Estimate, not held count** | animit-coverage bytes-scaled method; exact total needs all 393 MotionArea + 41 animbank files extracted (514 distinct .clips files, 124 parsed) |
| Oracle staged `.clips` | 290 files, unblocks 3,310 clips (record) | Held-on-Oracle, not pulled | Inventory record; runners offline Dec 14 |
| anim26_22–25 record indexes | 8,313 join rows → 1,539 clips / 456 motions / 649 CAM records | Role/phase unknown on all 1,539 | Counted today; rows are clip×record joins, not animations |

Named vs. unnamed, clips: converted clips are hash-named;
role/phase is file-given only for the 451 role clips (and K26
ATK/VIC baked pairs); anim26_22–25 roles are unknown on all 1,539
— never guessed from track count. Move naming lives at record/
motion level (§1): 8,526 named records, 5,596 TBD, 877 empty.

## 3. Bound / wired (where evidence exists)

| Count | Value | Definition — read before quoting |
|---|---:|---|
| Top Rope bound | 1,635 / 14,999 records | Dec 14 record; definition not re-verified this session; Top Rope also holds the 8,298 sent-set clips |
| Bannon-game bound, file present | 252 / 14,999 records (77 / 8,168 motions) | Dec 15 index: ≥1 clip file for the motion in Bannon-game (240 clips-animit hash clips + 150 K26 baked over 26 motions + 6 pair files) |
| Bannon-game bound, code referenced | 77 / 14,999 records (24 / 8,168 motions) | Dec 15 index: shipped code names the clip; neither tier claims the move plays correctly — video owed |
| Paired attacker+receiver K26 clips | 30 records (14 motions) | Dec 15 index |
| M-Endorphin wired / video-proven | **0 / 0** | Source completeness board; headline 0% until spear/clothesline proofs pass |

## 4. Correction: "~32k converted clips" is wrong

Standing line (inventory, README, source board, Lane E/G docs):
"anim26_21+ = 27,206 more clips; total ≈ 4,315 + 451 + 27,206
≈ 32k converted." Arithmetic check against source brief:
27,206 = 31,521 raw − 4,315 (anim26_01–19), so it **already
includes** the 451 role clips (found in the raw pool, 0 of them in
01–19). Adding 451 again double-counts; and the 31,521 pool is
**raw**, of which only 9,837 are converted. Correct lines to use
everywhere:

> WWE 2K base held: 14,999 move records (8,526 named), 31,521 raw
> clips in old Bannon, 9,837 unique converted anim26 clips
> (01–25), exact `J_Opponent` paired alignment, decoded rig/
> Havok. ~21,684 raw clips still to convert; 7,224 motions
> (11,727 records) file-known with banks unextracted.

## 5. Other held combat/movement animation (not in the 31,521)

| Holding | Count | Counts toward wrestling/combat total? |
|---|---:|---|
| Endorphin Learning Edition 2.7.1 mocap (local tree counted today: 38 FBX + 21 BVH; tree includes installer + extracted copies) | 59 mocap files (with duplicates across copies — unique count needs dedupe pass) | Behaviour/mocap reference; listed separately, not added |
| Endorphin behaviours `Resources/Behaviours/` | 95 files (`.nmb` + `.elp`, record) | Behaviour catalogue denominator, not clips |
| Lyra animation manifest | 651 rows (counted today) | General locomotion/combat uassets in held Lyra repo; not wrestling, listed separately |
| Tekken 7/8 material (western-heart 26.9 GB, game-reverse-engineering, Tekken 8 Bruce/Kazuya movesets downloaded Dec 14, landing unconfirmed) | No verified clip count in evidence | Secondary reference; count job open, nothing claimed |
| XXXSL BJJ mode, own BANNON movement/euphoria code | No clip count in evidence | Systems, not clip bank |
| GTA / FiveM / Human Fall Flat / Gang Beasts / MDickie / EA UFC retail animation | 0 held | Named fetch jobs (§6) |

Even excluding everything in this section, the owner's 20,000+
estimate stands on the 2K raw pool alone. Including records or
retargeted duplicates to inflate it would be double-counting and
is not done.

## 6. Fetch / conversion jobs for the remainder (ranked)

Standing sources, permanent list: WWE 2K, FiveM, GTA 5 (GTA 6
class), UFC (UFC 6 class incl. Pride), Endorphin, Euphoria, Human
Fall Flat, Gang Beasts, MDickie/Wrestling Empire, other top
ragdoll-combat/movement. Legit routes only (owner's copies, held
material, modding-community decoded material/tools, open source,
published research).

1. **Convert the remaining ≈21,684 raw clips** (held, no fetch):
   same k26_to_universal pipeline as bundles 22–25, ranked by
   named + in-moveset motions; land chunked with manifests/hashes.
   Moves converted 9,837 → toward 31,521.
2. **Land decoded-in-old-Bannon clips into Bannon-game by rank**
   (843 records' worth, Dec 15 index) — biggest bound-count gain
   per byte, pilot method proven.
3. **Extract file-known banks**: 7,224 motions / 11,727 records;
   393 MotionArea files (514 distinct .clips, 124 parsed) in
   bakedfile01/03 via held CAK toolchain + AnimIT parser, ranked
   by named/in-moveset motions per bank. This is where the
   73,986–84,138 full-bank estimate becomes a real count.
4. **Oracle staged clips pull** (290 `.clips`, unblocks 3,310
   clips record) when runners return; bakedfile01-only items
   (2K26 ragdoll bodies, body-type skeletons, MirrorMoves).
5. **Sentinel/reversals identification**: 2,432 reversal hashes,
   221 identified; 1,571 sentinel records bind only on file-proven
   links; unknowns shown to owner in video for labelling.
6. **Endorphin LE behaviour catalogue** (95 files) + mocap dedupe
   count — behaviour layer for reactions.
7. **FiveM match-code recovery** (game disk, preservation-
   critical) + 15 ranked open resources (S2); **GTA/Euphoria
   reference** (S3); **UFC legit systems** (S4); **HFF / Gang
   Beasts / MDickie held-checks** (S5–S7); **other ragdoll games
   research notes** (S8–S12) — per source completeness board.
8. **Tekken clip census** (held repos) if owner puts Tekken on the
   standing list; until then secondary reference only.

Percentages move only on landed, verified files and video proof,
denominators stated. Next count update: after job 1 first batch
or job 3 first bank, whichever lands first.
