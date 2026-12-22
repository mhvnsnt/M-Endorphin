# Lane 1 — Playable coverage proof (2026-12-22, main @ 939e448)

Honest denominators. Sources: AGENT_COMMS.md through Dec 21,
playable/README.md, playable3d/README.md + index.html script wiring
(read from main this session), docs/ROADMAP.md board (Dec 15 counts).

## Registry vs playable wiring
- Guide registry: 2,479 unique source-exact entries (Dec 18 rebuild;
  spear4 duplicate removed). Evidence gate: 2,336 pass / 143 quarantined.
- playable3d/index.html wires ALL 28 registry script files present in
  playable3d/ (guides.js, guides_wave1.js, guides_rope.js,
  guides_bulk_wave1.js, 11 wholebank parts, 12 verified-wave parts) —
  verified by reading the script tags on main; tools/gate_check.py
  re-verifies no-orphan/no-dangling wiring on every run.
- playable/index.html wires only guides.js = 2 guides (Spear 4
  motion_42596, reversal motion_938). That is the honest playable-match
  denominator: 2 real guides, rest prototype pose targets (labelled).
- playable3d demo.html: real-guide beats only (Spear 4 x4 physics
  variants, forearm/clothesline/grab/throw/reversal named motions);
  dive/Swanton removed, 0 real guides held for it.

## Gate state carried from Dec 19 fix-broken (not re-measured here)
- Facing quarantine 172 -> 2; setup unresolved 28 -> 6; evidence-gate
  fail 143 -> 5; down-orbit 15 -> 7 fixed + 1 reselect + 7 quarantine;
  union quarantine 21 keys.
- Setup audit paired: CLEAN 1,386 / 1,450; BROKEN_FIXABLE 36 (35/36
  gate pass after correction); UNRESOLVED 28 -> 6.
- Queue53 (Dec 21): 53/53 decoded; 24 guides landed, 21 pass /
  3 FAIL quarantined (15 pairs: 12 PASS/3 FAIL; 9 singles PASS).

## Runnable verification this session
- node --check playable3d/guides.js: PASS (syntax).
- Adapter guides parse + finite-frame + pelvis checks: see
  tools/gate_check.py output in README.md.
- Full in-browser visual proof was NOT re-run this session (no browser
  in this lane); existing proof videos on main stand as the visual
  record. Do not claim fresh visual proof from this lane.

## Gap, plainly
Registry-proven (2,336 evidence-pass) >> match-playable-proven (2 in
playable/, demo beats in playable3d). Wiring is complete; per-guide
playable proof is not. Next: scripted per-guide playable sweep with
facing/contact gates, quarantined 21 keys excluded by name.
