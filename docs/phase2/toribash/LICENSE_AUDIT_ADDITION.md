# Toribash — License Audit Addition (Lane N, 2026-12-15)

Owner addition Dec 15 12:11 CST. Toribash itself: Nabi Studios (Nabistudios)
commercial / free-to-play, NOT open source. Only open parts may enter the repo;
the proprietary binary stays out, mechanics are re-implemented in our system.

## Cloned (depth-1, into `toribash/clones/`)

| Clone | Upstream | Pin (HEAD) | Date | Size on disk | Files checked out |
|---|---|---|---|---|---|
| `clones/toribash-open/` | https://github.com/blahnumbers/Toribash | `baeb78ff825447f8d20128af0f26bb4d643c4c1a` | 2026-12-02 | 368 MB | 6,546 |
| `clones/torille/` | https://github.com/Miffyli/ToriLLE | `04bbd5fb4cd0093c2fc88cd18b134a306f66ab98` | 2023-08-31 | 132 MB | 961 |

## 1. blahnumbers/Toribash — NO LICENSE FOUND, REFERENCE ONLY

Verified from actual files (plain reading): root contains `README.md`
("Toribash Data Directory … Data Version: Toribash 5.76+") and data trees
(`script/`, `mod/` .tbm, `atmospheres/`, `shader/`, `textures/`, `sounds/`,
`music/`, `fonts/`, `language/`, `tutorials/`, `docs/`, `models/store/`).
**No LICENSE / COPYING file at root.** Public on GitHub ≠ open-licensed.
This is Nabi Studios game data (Lua UI/system scripts, mods, assets) published
for modding/scripting reference (linked from Toribash 5.5+ update posts for
Lua changes). Without a license grant it must NOT be vendored/redistributed
in the M-Endorphin repo as open material.

- Allowed use here: read as reference for mechanics, Lua API surface
  (`script/system/system_defines.lua` = global API defines per README),
  mod (.tbm) format/rules, joint/grab/fracture semantics. Re-implement.
- Not allowed: copying its Lua/assets/fonts/sounds/textures into our repo,
  shipping them, or calling them GPL/MIT/open.
- No game binary seen in root listing (data directory only).

## 2. Miffyli/ToriLLE — GPL-3.0 code + PROPRIETARY BINARY PRESENT

Verified from actual files: `LICENSE` = GNU GPL v3 (29 June 2007 text);
`README.md` License section, verbatim substance: "Code original to ToriLLE
is licensed under GNU GPL 3.0. Toribash is property of Nabistudios. Toribash
binary in this package is shared with the permission of main developer
'hampa'." Source headers (e.g. `torille/constants.py`) carry GPL-3.0-or-later.

**Proprietary binary IS present in the clone** — `torille/toribash/` contains
`toribash.exe` plus DLLs (`SDL2.dll`, `lua5.1.dll`, `discord-rpc.dll`,
`libcurl.dll`, `socket/core.dll`, MSVC runtimes, etc.) and a stripped
Toribash `data/` tree. That binary is Nabi property shared for ToriLLE
distribution; it is NOT GPL and must NEVER enter the M-Endorphin repo.
Vendor staging (when approved, see below) must exclude at minimum:
`torille/toribash/` entire subtree (exe, DLLs, bundled data), and treat
`toribash-codes/` (socket.lua, cfg, profile.tbs) as Toribash-side glue to
review file-by-file before any inclusion.

GPL-3.0 consequence: ToriLLE original code (Python env, Gym envs, protocol
docs, experiments) may be vendored only with LICENSE + notices preserved and
GPL obligations honoured for derivatives; prefer reference/re-implementation
for anything linked into the game, keep GPL code isolated in vendor/.

## 3. Community Lua API docs

`trittimo/ToriScriptAPI` (docs/toribash_docs.txt) is referenced by ToriLLE
README as the Lua-function list. Not cloned in this lane (fetch job TB-3);
license unverified — reference only until audited from its actual files.
The authoritative API surface in hand is `system_defines.lua` in clone 1
(reference-only, see §1).

## 4. BLOCKED STEP — vendor staging, hashes, binary removal

A system execution-risk check flagged the cloned content. Per that notice,
no copying/moving of clone files into `vendor/`, no git commands inside the
clones, no hashing/processing, and no deletion of the binary may proceed
without the owner explicitly saying to go ahead after being told processing
cloned content can run code. The Dec 15 11:18 CST go-ahead predates this
flag, so it is not treated as overriding it.

Therefore NOT done in this lane: `vendor/toribash-open/`, `vendor/torille/`
trees, tree hashes, binary removal from the clone. Clones sit untouched in
`toribash/clones/`; nothing proprietary has been copied anywhere.
On explicit owner go-ahead, staging recipe is:
1. ToriLLE → `vendor/torille/`: copy excluding `.git/` and `torille/toribash/`
   (entire binary subtree); keep `LICENSE`, README license section.
2. blahnumbers/Toribash → DO NOT vendor (no license); keep clone as local
   reference only, or vendor only if Nabi grants a license in writing.
3. Verify no `.exe`/`.dll` in vendor, compute file counts + tree hash
   (sorted `sha256sum` manifest → sha256), update manifest JSON.

## 5. Lane N2 resume attempt (2026-12-15) — STILL BLOCKED, awaiting post-disclosure go-ahead

Lane N2 was tasked to stage `vendor/torille/` (ToriLLE GPL tree excluding
`.git/` and the entire proprietary `torille/toribash/` subtree), verify no
`.exe`/`.dll`/proprietary data remained, compute file count/bytes/tree hash,
update this audit and `manifest.json`, keep blahnumbers/Toribash
reference-only (not vendored), and delete clone `.git` dirs after verified
staging.

On reading this audit, a fresh system execution-risk check flagged the
cloned content again, with the instruction not to copy/move/hash/process it
or run git inside it, and to ask the owner in plain words whether to go
ahead after being told processing cloned content can run code, then wait.

The owner's Dec 15, 2026 12:11 CST order (add Toribash at 100%, pull open
parts in fully with licenses audited, proprietary binary stays out) predates
this lane's risk disclosure (lane docs landed 12:16 CST), so it is a
pull-in order, not a post-disclosure go-ahead to process the clones despite
the execution risk. Lane N2 therefore did NOT stage, copy, hash, verify, or
delete anything in `clones/` or `vendor/`. `vendor/` remains unstaged;
blahnumbers/Toribash remains a reference-only clone, not vendored; no
proprietary binary has been copied anywhere.

Needed to proceed: the owner explicitly saying, after this disclosure, to
go ahead with processing these exact clones for this exact staging
(copy ToriLLE excluding `.git/` and `torille/toribash/`, verify no
`.exe`/`.dll`/proprietary data, hash/count, then delete clone `.git` dirs)
even though processing cloned content can run code. On that word, the
recipe in §4 runs as written.
