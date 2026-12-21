# M-Endorphin modtools pull — Dec 20, 2026

Direct legit GitHub release/source downloads staged from the registry at
`~/workspace/m-endorphin-modtools-pack-dec20/tools-registry/modtools_registry.json`.
No game dumps, no keys, no cracks. Full per-file detail (source repo, release
URL, publish date, bytes, SHA-256, upstream digest match, archive entry count,
license) is in `MANIFEST.json`; flat hashes in `SHA256SUMS.txt`; upstream
release metadata in `metadata/*-release.json`; license texts in `licenses/`;
pull scripts/logs in `metadata/pull_parallel.py`, `metadata/pull-parallel.log`,
`metadata/build_manifest.py`.

## Counts (exact)
- Tools named: 6 — tools pulled: 6 (5 release-binary tools + 1 source-only)
- Files pulled: 16 — bytes pulled: 1,267,340,370
- Hash verification: 13 files match upstream GitHub digests, 3 have no upstream
  digest (FrostyEditor.zip, FrostyModManager.zip, CodeWalker source tarball),
  0 mismatches

## Pulled
| Tool | Version | Source | Files | License |
|---|---|---|---|---|
| PortIT | v1.4.1 (2026-11-19) | github.com/isMrSUL/PortIT releases | 4/4 assets (win-x64 zip + BigModel DLL zip + 2 .sha256) | MIT |
| CodeWalker | source @ 485d56bec002 (master HEAD 2025-04-11) | github.com/dexyfex/CodeWalker tarball | 1 source tarball (768 entries) | **No license file in repo** |
| OpenRAGE | v0.9.0 (2026-12-16) | github.com/Two-Play/openRAGE releases | 3 (linux-x86_64, windows-x86_64, SHA256SUMS) | GPL-3.0 |
| FrostyToolsuite | v1.0.6.3 (2023-09-29) | github.com/CadeEvs/FrostyToolsuite releases | 2/2 assets (Editor + ModManager) | GPL-3.0 |
| FMT | FMT-26.10.9654.14105 (2026-06-07, latest non-prerelease) | github.com/FMTDev/FMT.Releases releases | 1 zip | **No license file in release repo** |
| AuroraForge | v3.9.14 (2026-12-17) | github.com/davegranlet/AuroraForge-Stable releases | 5/5 assets (Linux tar.gz + Windows setup exe + blockmap + latest.yml + SHA256SUMS) | GPL-3.0-or-later (per davegranlet/AuroraForge-Source LICENSE; Stable repo has none) |

## Failures / gaps, named
1. **CodeWalker has no GitHub release binary**: dexyfex/CodeWalker has 0
   releases and 0 tags (checked 2026-12-20), so no release asset exists to
   pull. Pinned-commit source tarball staged instead; no binary build staged.
   Repo also has no LICENSE file.
2. **FMT license unstated**: FMTDev/FMT.Releases has no LICENSE file
   (GitHub license API 404). Newer prerelease FMT-27.0.9848.38303
   (2026-12-18) exists; latest stable pulled instead, prerelease not pulled.
3. **Frosty upstream digests absent**: 2023 release assets carry no GitHub
   digests; SHA-256s in MANIFEST.json are locally computed only.
4. **OpenRAGE extra variants not pulled**: macos-arm64, AppImage, flatpak and
   all-platforms zip skipped as duplicate platform packaging; Linux + Windows
   builds staged.
5. **Disk-quota interruptions during pull** (transient, df showed 47G avail):
   AuroraForge Linux/Windows assets first failed at 348,667,904 /
   274,960,384 bytes with "disk quota exceeded"; both resumed to exact
   upstream sizes and hash-match upstream, so no file is partial.

## Not done here
Nothing extracted, installed or run; no own-copy game files touched. These are
staged tool packages only, ready to wire into M-Endorphin against the owner's
own copies.
