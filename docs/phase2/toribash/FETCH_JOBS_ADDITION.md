# Fetch Jobs Addition — Toribash (Lane N, 2026-12-15)

- **TB-1 (blocked, owner go-ahead):** process clones → stage
  `vendor/torille/` (GPL-3.0, LICENSE preserved, `.git` and entire
  `torille/toribash/` binary subtree excluded), verify no `.exe`/`.dll`,
  file counts + tree hashes, finalise manifest. Blocked by system
  execution-risk flag on cloned content; owner must explicitly approve
  processing it. blahnumbers/Toribash is NOT vendored (no license).
- **TB-2:** extract Toribash Lua API surface from
  `script/system/system_defines.lua` + `docs/` in the blahnumbers clone
  (reference reading) → our Lua API defines doc skeleton. Needs TB-1
  approval if it requires processing clone files beyond plain reading.
- **TB-3:** clone + license-audit `trittimo/ToriScriptAPI`
  (community Lua API docs referenced by ToriLLE README) from actual files.
- **TB-4:** `.tbm` mod format spec — rule vocabulary (matchframes,
  turnframes, flags, thresholds, gravity, dojo, engagement) from mod files
  in clone + community docs → our mod-rules format.
- **TB-5:** replay (.rpl) spec full text (JOINT/GRIP/CRUSH/FRACT/NEWGAME)
  from Toribash forum → our replay format reference. Joint ID table with
  file-given names only.
- **TB-6:** Toribash game manual / rules reference (DQ, scoring, grip,
  fracture/dismemberment behaviour) for damage-model tuning values.
- **TB-7 (wiring, after TB-1):** per-joint control layer prototype
  (22 controllables) in engine + video proof; grab channels; damage
  thresholds; posing sandbox mode; Lua API; AI harness on our engine.
