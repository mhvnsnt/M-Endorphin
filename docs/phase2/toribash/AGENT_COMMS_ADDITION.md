# AGENT_COMMS Addition — Lane N Toribash (2026-12-15)

Lane N (Toribash addition) worked only in
`~/workspace/m-endorphin-phase2/toribash/`; `~/workspace/m-endorphin/`
untouched.

DONE:
- Cloned blahnumbers/Toribash @ baeb78ff825447f8d20128af0f26bb4d643c4c1a
  (2026-12-02, 368 MB, 6,546 files) → `clones/toribash-open/`.
- Cloned Miffyli/ToriLLE @ 04bbd5fb4cd0093c2fc88cd18b134a306f66ab98
  (2023-08-31, 132 MB, 961 files) → `clones/torille/`.
- License audit from actual files (LICENSE_AUDIT_ADDITION.md):
  ToriLLE original code GPL-3.0; **proprietary `toribash.exe` + DLLs are
  inside the ToriLLE clone** (`torille/toribash/`, Nabi property, shared
  with hampa's permission) — must never enter the repo.
  blahnumbers/Toribash has **no license file** — Nabi game data, reference
  only, do not vendor/redistribute as open material.
- TORIBASH_SYSTEM.md (joint states→stiffness-spectrum control layer,
  grab hands→grab system, fracture/dismemberment→damage options,
  turn/frame reference-only, mods/Lua→our scripting, ToriLLE→AI harness,
  board denominators), VISION_ADDITION.md (playable vs posing),
  SOURCE_LIST_UPDATE.md (Toribash on standing list + board row),
  VERBATIM_LOG_ADDITION.md, FETCH_JOBS_ADDITION.md, manifest JSON.

BLOCKED / NEEDS OWNER:
- Vendor staging (`vendor/torille/`, hashes, binary exclusion/removal)
  stopped by a system execution-risk flag on the cloned content. Needs
  owner's explicit go-ahead to process the clones. Nothing proprietary
  copied anywhere; clones untouched since clone + plain reading.
- Correction to the Dec 15 check: blahnumbers/Toribash is public data
  without an open license, not an open part that can be vendored.
  Mechanics/API/mod-format knowledge transfers; files do not.

NEXT: TB-1 on go-ahead, then TB-2..TB-6 fetch/spec, TB-7 wiring + video.
