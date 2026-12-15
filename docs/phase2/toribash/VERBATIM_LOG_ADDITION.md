# Verbatim Log Addition — Toribash (Lane N, 2026-12-15)

## 2026-12-15 12:11 CST — owner adds Toribash to standing sources

Recorded substance (owner message as relayed to this lane; parent holds the
exact original wording — replace this entry with the verbatim text on merge
if it differs): add Toribash to the standing source list at 100%; pull in
and wire up its joint-control system (per-joint contract/extend/relax/hold
states, grab hands, dismemberment/fracture, turn/frame structure as
reference), mods and Lua scripting layer. Checked same day: Toribash is
Nabi Studios commercial/free-to-play, not open source; open parts are
GitHub blahnumbers/Toribash (Lua/scripts/data), the ToriLLE learning
environment (GPL-3.0 code, binary shared with developer permission), and
community Lua API docs. Pull open parts fully, licenses audited;
proprietary binary stays out of the repo, mechanics wired into our system.

Design point in same direction: owner doesn't like that Endorphin/Toribash
aren't actually playable — you spend all your time posing/setting up IK for
moves to make a video, animating; satisfying, but not making a game.
M-Endorphin takes that depth and makes a playable game in real time.
(Stated in VISION_ADDITION.md.)

## Lane N reply substance (2026-12-15)

Cloned both open parts, audited licenses from actual files: ToriLLE code
GPL-3.0 with proprietary toribash.exe present in clone (excluded from any
repo landing); blahnumbers/Toribash has no license file — Nabi data,
reference only, not vendored as open. Vendor staging/hashing/binary
removal blocked by a system execution-risk flag on the cloned content,
needs owner's explicit go-ahead to process it. System mapping, vision
contrast, source-list update, fetch jobs and board rows written.
