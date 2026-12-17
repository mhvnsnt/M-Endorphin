# M-Endorphin guide-conversion wave — Dec 17, 2026

No commit/push to M-Endorphin (coordinator integrates/wires). Nothing only
in /tmp. No hand-tooling; file-given names only (TBD stays TBD).

## Method (same gates as whole-bank batch_pipeline)
Raw AnimIT clips -> `k26conv.convert` (bone maps fitted 0.49deg/1.4mm;
dense per-frame packing instead of its keyframe-reduction storage step,
sign-continuity vectorized with identical math, verified max diff 0.0) ->
`batch_pipeline.clip_poses` batched FK (equivalence vs
`guide_lib.pose_at` checked this run: max diff 4.96e-05 m) ->
`batch_pipeline.process_motion` verbatim: pair by motion+frame-count,
attacker/defender by gate search incl. J_Opponent frame-0 placement+yaw
alignment, facing_gate corrections, `gate_pair` contact/facing/
interpenetration/floor gates, single quarantine rules. Script:
`convert_wave.py` (resumable, pose cache in `cache/`).

## Fetch
Wanted (not on local disk at start): 3,463 hashes = 2,605 originally
missing + 858 swept since the extraction manifest. Present in repos:
**3,461 / 3,463 fetched to disk** (Bannon-game @ a0604779 jgz preferred,
else Bannon @ bb9b2f83 json; 3,352 parallel raw + 109 git checkout before
switching route, 1 truncated file refetched+verified). In neither repo:
CA29F55F110644E0, CA48895F11203DEB.

## Counts
- Denominators: verified-linkage 4,829 hashes / 932 motions; bank
  14,999 records / 8,168 index motions; wired registry 696 unique guide
  keys / 961 source clips.
- Overlap excluded (clips already in wired 696): **634 clips / 165
  motions** (151 local + 483 fetched). Unavailable: 2 (above).
- Clips in: **4,193** (1,215 local-manifest + 2,443 fetched:Bannon-game
  + 535 fetched:Bannon). Unconvertible: 7 few-track clips with no
  J_Root (2-12 raw tracks; listed in counts JSON).
- Converted: **4,186 clips / 866 motions** (1,391 with J_Opponent).
- Registry entries checked: **2,565** = pairs 1,621 + singles 944.
  **PASS 1,784** (pairs 1,139 + singles 645), **FLAGGED 781**.
  PASS named 1,532; PASS TBD/motion-id-only 252 (exported, name kept
  file-given; coordinator may filter like whole-bank export did).
  Duplicate keys vs existing 696: 0 (node-verified).
- Top flag reasons: unnamed/TBD quarantine 291, initial pelvis
  separation <0.30m ~123, bodies clipping 41, facing gate ~35+,
  no contact 20 (full list in counts JSON).
- Batch8: 36/36 pairs both clips converted (all 72 clips are inside
  the verified set, none in existing 696); 34 paired as that exact pair
  in registry, **30 PASS**, 4 paired FLAGGED, 2 not paired together
  (Mat Return 2 motion 50526, Fireman's Carry Sidewalk Slam 50945 —
  clips paired/singled otherwise by the same gate search).

## Files (~/workspace/m-endorphin-guideconv-dec17/)
- guides_verified_wave.js — window.GUIDES_VERIFIED_WAVE, 1,784 PASS
  guides, 15Hz full-span, wholebank entry format, 91,734,486 bytes
  (node-verified load: 1,139 pairs + 645 singles, 125,996 frames, 0 bad,
  0 dup keys vs 696). Coordinator note: will likely want splitting like
  guides_wholebank_* parts before landing.
- registry_verified_wave.json — all 2,565 entries with verdict/reasons.
- flagged_verified_wave.json — 781 FLAGGED entries.
- counts_verified_wave.json — denominators, overlap, sources, family/
  segment tallies, flag reasons, batch8 detail, unconvertible list.
- converted_clips.json — 4,186 converted clips w/ source paths.
- convert_wave.py / fetch_clips.py / convert_wave.log / fetch_result.json
- existing_696_registry.json — keys+clips snapshot used for exclusion.
- cache/ (222MB pose cache) + fetch/ (735MB fetched clips + partial
  clones) — working material for coordinator; sweep after landing.
