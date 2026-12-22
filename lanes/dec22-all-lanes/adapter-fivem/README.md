# Adapter #1 (FiveM) — lane5 expansion (2026-12-22, v0.2.0)

Private use only. Expansion rule: ONLY guides passing the lane1 visual
proof sweep WITH real frame data enter this pack.

- In pack (2): spear4 (Spear 4, motion_42596, 34 frames), rev938
  (Reversal - Running Spear to Opp on Apron, motion_938, 67 frames).
  Both PASS lane1 gates; contact proof in
  proof/dec22-lane15-queue53-sweep/.
- NOT added (21): queue53 pass set (12 pair PASS + 9 singles PASS, Dec 21).
  Identities/frame data not in local copy; GitHub reads stopped on
  HTTP 429 this session, so docs/dec21/queue53 was not fetched. All 21
  FAIL/QUARANTINE in lane1 until frames are fetched and swept — adding
  them now would be faking proof. Expansion this session: +0 guides.
- client.lua: PlayGuide bone-driving (15-bone map, interpolation, world
  transform), unchanged from Dec 22 working lane. fxmanifest v0.2.0.
- Verification: tools/fivem_harness.py (adapted: manifest hashes, census,
  quarantine exclusion + simulated bone application). Simulated only.
- Live-proven: 0/4 adapters. A live FiveM server run is still owed;
  percentages do not move on harness proof.

— Muse Cape (lane1/5 visual-proof+adapter)
