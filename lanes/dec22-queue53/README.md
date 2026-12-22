# Lane B — queue53 frame proof + FiveM adapter expansion (2026-12-22)

Source re-fetched this session via the GitHub connector
(`get_file_contents`, no 429) from mhvnsnt/M-Endorphin
`docs/dec21/queue53/` at ref
`6bba3347dbda77ef0f1e6c86e7ad3bc86126a54f`: REPORT.md, PROOF.md,
counts.json, registry.json, gate_report.json, guides/ listing
(24 files) and the 21 gate-PASS guide files byte-exact (sizes and
blob SHAs match the listing). The 3 quarantined guide files were
not fetched and are not in the adapter.

## Honest denominators

- Queue53: 53 clips decoded Dec 21 -> 24 guides (15 pairs +
  9 singles) + 14 non-body clips with no guide.
- Dec 21 gate (gate_report.json, re-read here): **21 PASS /
  3 FAIL**. Pairs 12 PASS / 3 FAIL quarantined
  (`motion_33902_110_237A86CA_EA5D3CD3` down-apart,
  `motion_56221_000_EECD8B36_A4CB4F4D` below-floor/down-apart,
  `motion_56520_080_37B998CC_82C5ACC3` down-apart); singles 9 PASS.
  Note: Dec 21 REPORT.md/counts.json say "15 pairs PASS,
  0 quarantined" — that is the earlier placement gate; the later
  gate_report.json/PROOF.md 21/3 split is the one used here and
  in COVERAGE.md. The discrepancy is in the source docs, named
  here, not smoothed over.
- Frame proof this lane (`frame_proof.py`, thresholds in file):
  **21/21 PASS** — finite frames, exactly 15 joints/actor, pelvis
  every frame, t strictly increasing at 30 Hz, max joint speed
  <= 20 m/s (observed max 17.68), pelvis height in [-0.5, 3.5] m
  (observed 0.045..3.098, elevated/top-rope segments included),
  no joint below -0.5 m (observed min -0.085, small source
  below-mat dips on 5 guides), pair contact <= 0.45 m
  (11/12 pairs <= 0.074 m; weakest `motion_33902_090` 0.274 m at
  frame 1, only 5 frames within 0.45 m — PASS by threshold,
  flagged weak). Recomputed contact minima match Dec 21
  gate_report.json to rounding on all 12 pairs.
- Singles: contact is N/A (no defender clip in queue) and is
  never claimed; they frame-prove as attacker-only guides.

| Guide | kind | frames | dur s | max joint speed m/s | pelvis y range | min joint y | contact | verdict |
|---|---|---:|---:|---:|---|---:|---|---|
| motion_22602_000_202A7A0B_6B006E02 | pair | 674 | 22.4167 | 11.02 | {'a': [0.926, 2.071], 'd': [0.829, 2.658]} | 0.037 | 0.0739m haL->head@f145 | PASS |
| motion_22602_010_202DE00B_6AFCE802 | pair | 581 | 19.3333 | 16.08 | {'a': [0.754, 1.979], 'd': [0.853, 2.718]} | 0.018 | 0.0393m haR->head@f186 | PASS |
| motion_22602_020_2023EE0B_6B077A02 | pair | 929 | 30.9333 | 9.78 | {'a': [0.688, 2.513], 'd': [0.859, 2.787]} | 0.027 | 0.0503m kneeR->elL@f541 | PASS |
| motion_22602_030_2026F40B_6B03F402 | pair | 929 | 30.9333 | 7.67 | {'a': [0.737, 2.565], 'd': [0.856, 2.539]} | 0.028 | 0.0273m haL->head@f337 | PASS |
| motion_22602_040_2037F20B_6B0E0602 | pair | 673 | 22.4 | 8.29 | {'a': [0.771, 2.479], 'd': [0.838, 2.446]} | 0.023 | 0.0429m haR->shL@f344 | PASS |
| motion_22602_050_203B780B_6B0A8002 | pair | 596 | 19.8333 | 9.81 | {'a': [0.827, 2.079], 'd': [0.853, 3.098]} | 0.016 | 0.0095m haR->kneeR@f333 | PASS |
| motion_22602_060_2031660B_6B14F202 | pair | 533 | 17.7167 | 7.83 | {'a': [0.791, 2.019], 'd': [0.856, 2.439]} | 0.026 | 0.0631m haL->elR@f284 | PASS |
| motion_33902_010_2C1D15CA_E14E0DD3 | pair | 84 | 2.75 | 11.71 | {'a': [0.885, 1.081], 'd': [0.063, 0.984]} | -0.06 | 0.0723m footR->haR@f12 | PASS |
| motion_33902_090_2C3825CA_E1329DD3 | pair | 50 | 1.6167 | 12.36 | {'a': [0.749, 1.068], 'd': [0.676, 0.954]} | 0.009 | 0.2744m footR->head@f1 | PASS |
| motion_33965_010_B18F3489_1120DC81 | pair | 166 | 5.5 | 13.92 | {'a': [0.406, 1.242], 'd': [0.061, 1.021]} | -0.077 | 0.0349m footR->haL@f132 | PASS |
| motion_33965_080_B1A6BE89_1108F281 | pair | 49 | 1.5833 | 6.92 | {'a': [0.271, 0.527], 'd': [0.045, 0.22]} | -0.076 | 0.0541m hipL->elL@f10 | PASS |
| motion_56520_000_37D4A8CC_82AABCC3 | pair | 641 | 21.3333 | 14.1 | {'a': [0.051, 2.191], 'd': [0.048, 1.85]} | -0.085 | 0.0437m haL->haR@f31 | PASS |
| motion_33902_000_2C209BCA_single | single | 320 | 10.6333 | 8.43 | {'a': [0.789, 1.131]} | 0.022 | N/A single | PASS |
| motion_33902_001_2C209ACA_single | single | 17 | 0.5167 | 3.87 | {'a': [0.788, 1.066]} | 0.043 | N/A single | PASS |
| motion_33902_002_2C2099CA_single | single | 25 | 0.7833 | 7.57 | {'a': [0.797, 0.985]} | 0.041 | N/A single | PASS |
| motion_33902_005_2C209ECA_single | single | 96 | 3.1667 | 13.31 | {'a': [0.791, 1.089]} | 0.03 | N/A single | PASS |
| motion_33902_006_2C209DCA_single | single | 116 | 3.8333 | 11.3 | {'a': [0.806, 1.076]} | 0.024 | N/A single | PASS |
| motion_33965_000_B18BAE89_single | single | 119 | 3.9333 | 3.3 | {'a': [0.732, 1.016]} | 0.022 | N/A single | PASS |
| motion_33965_001_B18BAF89_single | single | 140 | 4.6333 | 2.28 | {'a': [0.726, 0.914]} | 0.019 | N/A single | PASS |
| motion_33965_002_B18BAC89_single | single | 64 | 2.1 | 2.24 | {'a': [0.732, 1.024]} | 0.023 | N/A single | PASS |
| motion_33965_005_B18BB389_single | single | 145 | 4.8 | 17.68 | {'a': [0.085, 1.242]} | -0.057 | N/A single | PASS |
Full per-guide metrics: `frame_proof_results.json`.
Contact sheet (12 pairs at contact frame, eye-checked; bodies
coherent, contact proximity visible except the flagged weak
33902_090): `proof/dec22-queue53-contact.png` / `.svg`,
regenerable via `make_contact_sheet.py`.

## FiveM adapter expansion (frame-proven only)

`build_adapter_expansion.py` (asserts the excluded set is exactly
the 3 quarantined pairs; frames copied exact, no resample/round):

- `adapter-fivem/guides_proven.json`: 2 existing (spear4, rev938,
  frames verified untouched) + 12 queue53 pairs = **14 pair
  guides**, 5,117,160 B.
- `adapter-fivem/guides_singles.json` (new): **9 queue53 singles**,
  attacker-only, no defender invented, 465,249 B.
- `adapter-fivem/client.lua`: loads singles, `frameAt` handles
  missing defender, `PlayGuide` resolves pairs + singles,
  `GetSingles` export. `fxmanifest.lua` v0.2.0 lists the singles
  file. `manifest.json` v0.2.0: 14 + 9 guide lists, quarantined
  exclusions named, SHA-256/bytes recomputed for all 5 pack files
  (this also fixes the pre-existing stale client.lua hash).
- Adapter copies verified frame-exact vs re-fetched source: 21/21.

## Verification re-run

- `frame_proof.py` source mode: 21/21 PASS; adapter mode: 21/21 PASS.
- `tools/fivem_harness.py`: **29 PASS / 0 FAIL** (14 pair guides,
  simulated; was 5/5 with 2 guides).
- `singles_harness.py` (this lane, tools harness covers pairs
  only): **9 PASS / 0 FAIL** simulated.
- `tools/gate_check.py`: adapter section **25/25 PASS** incl. all
  hashes and 14 guide checks. Overall 36 hard failures remain on
  this partial local checkout (37 before this lane), all
  pre-existing missing-file gates (playable3d registry scripts,
  demo/prototype entries, census, vendor manifest absent locally)
  — full-checkout CI is authoritative, as before. No new gate
  failure introduced.
- Live FiveM server run still owed: adapters remain **0/4
  live-proven**. Percentages do not move.
- Branch->CAM-name mapping for 22602 (7 names) and 33965
  (Spear/Spear 17) remains unknown; guides keep source names
  with suffix, no specific name asserted.

Files touched (lane B only): `lanes/dec22-queue53/` (this README,
frame_proof.py, frame_proof_results.json,
build_adapter_expansion.py, singles_harness.py,
make_contact_sheet.py), `lanes/dec22-all-lanes/adapter-fivem/`
(guides_proven.json, guides_singles.json, manifest.json,
client.lua, fxmanifest.lua), `proof/dec22-queue53-contact.{png,svg}`.
No push; coordinator merges.

— Muse Cape (lane B queue53)
