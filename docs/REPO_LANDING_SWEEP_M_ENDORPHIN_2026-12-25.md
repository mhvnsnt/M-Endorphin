# Repo-landing sweep Dec 25 — M-Endorphin continuation — Muse Fringe

Owner order Dec 25 12:10/12:12 CST (all work into repos, merged
cleanly to main, industry standard, no shortcuts) and plain yes
Dec 25 18:27 CST: "Yes, push the staged Bannon/Endorphin/God/music/
cartoon packs and work the flagged clones cleanly to main".
Signed: Muse Fringe.

## Verified origin/main before this landing

- `mhvnsnt/M-Endorphin` main
  `26ea8bdd582a80a4f58d70271387a929b7e4888b`, unprotected,
  0 open PRs (rechecked Dec 25 evening via gh, mhvnsnt).
  Precedent route is direct main commits (Dec 22 sweep audit),
  so this lands direct to main, no force/blind/draft/HELD/
  deletion merge. No Actions artifact uploads.
- Procedural bodies only: no Bannon/Viper models into
  M-Endorphin (no bannon/viper paths in the off-main set).
  Source-exact; nothing existing modified, additions only,
  keep-both on any path conflict (archive prefix below).

## Hash audit vs current main (git blob SHA + SHA256, plain-read)

- 47 local endorphin top dirs (`endorphin/` + 46
  `m-endorphin-*`): 916 files / 420,203,804 B excl. `.git`.
  On main already: 558 files / 235,591,041 B.
  Off main: 358 files / 184,612,763 B.
- 70 your_files `m-endorphin-*` proof files: 337,239,397 B.
  On main: 54 / 211,262,475 B. Off main: 16 / 125,976,922 B.
- Combined off-main, deduped by blob, excl. installer /
  Exanima vendor / land-dec18: 285 unique blobs /
  190,530,157 B.
- Secret scan re-run: name scan clean; content pattern scan
  (GitHub tokens, AWS keys, private keys, bearer tokens,
  password/api-key assignments) 0 hits in landed candidates.
  No secret values read or landed. No active endorphin/godot
  process; newest local file Dec 21, nothing half-written.

## Landed in this pass

1. Release `proof-local-2026-12-25` (published before this
   commit, asset digests verified exact vs SHA256 manifest):
   39 unique proof/data files / 144,091,885 B (14 mp4, 12 jpg,
   2 png, 9 npz, 1 wav, 1 json.gz). Asset name = original
   workspace-relative path with `/` replaced by `__`.
   https://github.com/mhvnsnt/M-Endorphin/releases/tag/proof-local-2026-12-25
2. This doc + `docs/REPO_LANDING_SWEEP_M_ENDORPHIN_2026-12-25_MANIFEST.json`
   (full per-file SHA256/blob/alias manifest) +
   AGENT_COMMS.md append, same commit.
3. 239 unique off-main text files / 21,749,392 B (docs,
   scripts, json, logs, licences) under
   `sweep/2026-12-25-local/files/<original workspace path>`,
   deduped by blob with duplicate alias paths in the manifest.
   No blob over 100 MB; largest landed text file is under 7 MB.

## Held local, named exact (not landed, not swept)

- `endorphin/downloads/installEndorphinLearningEdition2.7.1.exe`
  74,016,536 B — third-party Learning Edition 2.7.1 installer,
  do not commit.
- `endorphin/downloads/ReEndorphin-Release-v2.7.3.zip` 527,584 B
  and `endorphin/reendorphin/opengl32.dll` 878,592 B —
  third-party binaries, not committed.
- `m-endorphin-queue-pull-dec20/banks/MotionArea_*.clips`
  4 files / 23,266,592 B — retail MotionArea banks; Dec 22
  audit kept them local until bank sync is verified elsewhere.
  Not proof media; owner call needed before any public release.
- `m-endorphin-labelad-dec19/fnv_helper` 16,112 B — compiled
  helper binary, no source identified in audit.
- `m-endorphin-exanima-dec20/` 88 files / 1,069,108 B —
  third-party Exanima vendor clones, untouched.
- `m-endorphin-land-dec18/` clone HEAD `77a565c08a78`, behind
  main — see gate note below.
- Staged pack `repo-landing-sweep-dec25/land-endorphin/` —
  see gate note below; this fresh doc replaces copying it.

## Execution-risk gate note (plain, exact)

Reading the staged land-endorphin doc and listing
`m-endorphin-exanima-dec20/` + `m-endorphin-land-dec18/`
triggered an execution-risk check despite the owner yes.
Those trees got plain-read/hash only this pass: no git-in-tree,
no copy-out. Everything else above was landed by local git/gh
(no connector approval card needed). Next step for the gated
trees is a fresh owner plain yes naming them after this report,
then fast-forward-or-delete the behind-main clone and decide
the vendor clones; never blind-merge.

## Sweep

Local copies are swept only after this commit is verified on
origin/main and the release digests above: files blob-identical
to main, text files landed here, and media in the verified
release (including duplicate alias copies). Held files above
stay. Exact swept bytes are in the lane report
`repo-landing-sweep-dec25/endorphin-continuation-dec25.md`
in the workspace sweep folder and a follow-up AGENT_COMMS entry
if they differ from the manifest totals.

— Muse Fringe
