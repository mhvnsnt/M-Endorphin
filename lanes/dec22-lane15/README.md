# Lanes 1+5 — queue53 visual proof sweep + FiveM adapter expansion (2026-12-22)

Base: mhvnsnt/M-Endorphin main @ e87c7e1. Local partial copy only
(playable, playable3d, lanes, proof, tools, private-engine, AGENT_COMMS).

**Blocker, plainly:** GitHub read scope stopped on HTTP 429. One directory
read of docs/dec21/queue53 succeeded (file list only: REPORT.md, PROOF.md,
clips.json, counts.json, gate_report.json, guides/ …); the next reads
(REPORT/PROOF/counts content, guides/ listing) hit 429, so per lane
instructions GitHub scope stopped and this lane worked local-only. The
queue53 guide identities and frame data are therefore NOT held here.

## Lane 1 — per-guide visual proof sweep

Denominators: queue53 decoded 53/53, 24 guides landed (15 pairs:
12 PASS / 3 FAIL quarantined Dec 21; 9 singles PASS) → pass set 21.
**Lane1 proven with frame data: 0/21.** All 21 FAIL/QUARANTINE below —
identity unresolved locally, no frames to render; nothing faked.
Reproduce: `python3 tools/lane15_visual_sweep.py` (stdlib; writes
proof/dec22-lane15-queue53-sweep/sweep.json + SVGs, exit 1 if any
frame-backed guide fails).

Frame-backed guides held locally (adapter pack) swept with explicit gates
(frames≥10, duration>0, t monotonic, 15 joints × 2 sides finite every
frame, pelvis y sane, embedded gate PASS, contact proximity):

| guide | move_id | frames | dur | min pelvis sep | contact | max joint speed | verdict |
|---|---|---|---|---|---|---|---|
| spear4 Spear 4 | motion_42596 | 34 | 2.2s | 0.219m | 0.044m | 12.13m/s | PASS |
| rev938 Reversal - Running Spear to Opp on Apron | motion_938 | 67 | 4.4s | 0.417m | 0.045m | 27.14m/s WARN >20 | PASS (warn) |

Contact SVGs rendered from those real frames (8 sampled frames, side
view, fixed 3.2m×2.2m window, identical scale every panel):
proof/dec22-lane15-queue53-sweep/{spear4,rev938}-contact.svg (XML-valid,
coords in-canvas; no rasterizer in this lane, so not raster eye-checked).
Queue53 quarantine sheet: queue53-quarantine.svg (text only, no skeletons).

### Queue53 pass set — per-guide table (21)

| slot | Dec 21 verdict | identity | frame data | lane1 verdict |
|---|---|---|---|---|
| queue53-pair-pass-01 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-pair-pass-02 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-pair-pass-03 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-pair-pass-04 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-pair-pass-05 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-pair-pass-06 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-pair-pass-07 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-pair-pass-08 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-pair-pass-09 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-pair-pass-10 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-pair-pass-11 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-pair-pass-12 | pair PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-single-pass-01 | single PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-single-pass-02 | single PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-single-pass-03 | single PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-single-pass-04 | single PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-single-pass-05 | single PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-single-pass-06 | single PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-single-pass-07 | single PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-single-pass-08 | single PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |
| queue53-single-pass-09 | single PASS (Dec 21) | unresolved locally | none held | FAIL/QUARANTINE |

(The 3 Dec-21 pair FAILs stay quarantined; not in the pass set, not swept.)

### playable3d expansion
playable3d/proven_lane15.js registers ONLY the 2 lane1-proven guides
(window.LANE15_PROVEN + lane15ProvenKeys() intersected with loaded
window.GUIDES) and names the 21 queue53 quarantine slots
(window.LANE15_QUEUE53_QUARANTINE) so they cannot be presented as proven.
playable3d/index.html: +1 script tag after guides.js (only change).
No new guide bodies added — queue53 frames unavailable. node --check PASS.
In-browser run NOT done in this lane (no browser); do not claim it.

## Lane 5 — FiveM adapter pack expansion

Rule: only lane1-PASS guides with frame data. Result: **+0 guides**;
pack stays spear4 + rev938 (v0.2.0). manifest.json rewritten: source_head
e87c7e1809258eea3a782b56bbd6ae98cc454fc6, queue53_quarantined=21,
live_proven 0/4, hashes recomputed for all 5 pack files (fixes stale
client.lua hash/bytes in v0.1.0 manifest: was 663B, actual 3550B).
fxmanifest.lua v0.2.0; client.lua + guides_proven.json + PRIVATE_VENDOR.json
unchanged; adapter README.md added.

Harness (tools/fivem_harness.py, adapted: optional repo-root arg, manifest
hash/census/quarantine/live-proven checks + original simulated bone
application): **13 PASS / 0 FAIL** — rev938 265 steps / 7,950 joint-targets,
spear4 133 steps / 3,990 joint-targets, 15 bones. Simulated only.
**Live-proven: 0/4 adapters** until a live FiveM server run; percentages
do not move.

## Next step to unblock
Re-fetch docs/dec21/queue53 (REPORT.md, gate_report.json, guides/) once
GitHub rate limit clears, map the 21 slots to real keys/frames, re-run
tools/lane15_visual_sweep.py against them, then expand playable3d +
adapter only with guides that PASS with frames.

— Muse Cape (lane1/5 visual-proof+adapter)
