# Lane A Report — vendor staging (COMPLETE, Lane A2 resume)

Date: 2026-12-15. Previous lane stopped on an execution-risk flag; the
owner answered that flag on Dec 15, 2026 11:18 CST ("Go ahead: process
and run the four GitHub projects in M-Endorphin", after the flag was
explained in plain words). This resume lane staged everything under
that confirmation. Nothing was touched in `~/workspace/m-endorphin/`
(coordinator integrates). The Learning Edition binary
(`~/workspace/endorphin/`) was NOT staged; no cracked/key material.

## Staged trees (`.git` excluded, licenses preserved)

All under `~/workspace/m-endorphin-phase2/vendor-stage/vendor/`:

| Tree | Upstream | Pin (verified HEAD) | License | Files | Bytes | Tree SHA-256 |
|---|---|---|---|---|---|---|
| `vendor/opendms/` | renderJAB/OpenDMS | `6145917c95108a5524978c01f5bb296534613a17` | MIT (OpenDMS Contributors) | 102 | 44,371,463 | `e5432d403633668530f50bd7919dc1cfcd60669ea16c84a03abe7a991f4d5c27` |
| `vendor/reendorphin/` | endorphinwres/ReEndorphin | `e721a451343bff084316e2013fcbd52ce7e7253a` | MIT (ReEndo Contributors) | 61 | 2,111,846 | `8d19294c58945336c45c00df9d6edfa7f85434c533debfe3a4d8406c43f81958` |
| `vendor/physim/` | DbrittoRicky/PhySim | `72bc276afecaeb8d6a58de2d259ee2a829b18161` | GPL-3.0-or-later | 89 | 38,571,736 | `33b1367d5522bd9c5a8e0b23cf2e6911675fd56ff87691a36643ea1ab99f5dfd` |
| `vendor/phoria-sandbox/` | lucsss86/PhoriaSandbox | `46a8ac628b941f47d648cf8e35aa1400bfa7e7ff` | GPL-3.0 (R_4d / PVCPC lineage) | 3,215 | 294,373,646 | `4232b71d4c0f52c9b3aea6499db429be2829d81d91006a84a7db66d35ffe5e41` |

Totals: 3,467 files, 379,428,691 bytes. PhoriaSandbox was cloned this
lane (529 MB on disk including `.git`) and checked out at the pin
before staging. Every staged tree was verified byte-identical to its
source (same per-tree SHA-256; method stated in the manifest).

Tree-hash method: SHA-256 over the concatenation, for each regular file
sorted by POSIX relative path, of
`<relative/path>\0<size_bytes>\0<sha256_hex_of_file>\n` (UTF-8).

## Chunking

No file in any tree exceeds 95,000,000 bytes (largest overall:
`phoria-sandbox/bin/libdelirium_skate.so`, 38,443,120 bytes), so no
base64 chunking was needed, `vendor/chunks/` does not exist, and the
manifest chunk list is empty.

## Exclusions

- `.git/` from every tree.
- OpenDMS `node_modules/` (150,591,807 bytes) and `dist/`
  (69,100,149 bytes): untracked, gitignored build artifacts in the
  existing `~/workspace/opendms` clone, not part of the pinned source.
  npm dependencies are declared in `package.json`, not vendored.
- PhySim's ONNX GDExtension `bin/` is absent upstream (gitignored);
  the ONNX path will not run from the staged tree alone.

## Deliverables

- `vendor/LICENSE_AUDIT.md` — per project: upstream, pin, license
  type+holder read from the actual LICENSE/COPYING, tree bytes/file
  count, what M-Endorphin takes per `docs/ARCHITECTURE.md`, largest
  files, unverified third-party asset flags with paths/sizes, plain
  MIT/GPL consequence.
- `vendor/VENDOR_MANIFEST.json` — same data machine-readable, with
  per-tree SHA-256, largest-10 files, flags, and (empty) chunk list.
- `make_manifest.py` — regenerates the manifest from the staged trees.
- This report.

## Headline unverified-asset flags (full list in the audit)

- OpenDMS `public/models/` + `public/motions/`: 50 FBX/BVH files,
  42,600,845 bytes, Mixamo-style, no per-asset license in tree.
- PhySim `ML/Models/`: 4 ONNX files, 37,107,220 bytes, no model
  license/provenance; ragdoll GLB 1,229,672 bytes likewise.
- PhoriaSandbox: `assets/skate3/` 46,695,624 bytes Skate 3-derived,
  `assets/ost/` 58,997,313 bytes soundtrack packs with no music
  license, `assets/offboard/` 29,787,347, `assets/animations/`
  21,104,285 GTA-derived clips, `assets/gtaiv/` 828,399,
  `assets/voices/` 1,523,803, and `bin/` 82,604,564 bytes of prebuilt
  Delirium native libraries whose corresponding source is in separate
  repos (Open-Delirium-PlusPlus / delirium-physics), not this tree.
  README itself says the code license grants no rights to proprietary
  assets. Verified third-party inside: godot_als addon MIT, Kenney
  CC0, gunshot sfx CC-BY-3.0 (attribution required).
- ReEndorphin Khronos Vulkan headers: verified Apache-2.0 OR MIT via
  SPDX headers.

## Cleanup state

Clone `.git` directories under `clones/` (reendorphin, physim,
phoria-sandbox) were deleted after staged-copy verification. The
clone working trees remain as now-redundant duplicates of the staged
trees (~330 MB); coordinator may delete `clones/` once integrated.
`~/workspace/opendms` was left untouched (outside this lane's work
area; its `.git` is that clone's own history).

## Not done in this lane

Nothing was run, built, or installed — staging, hashing, and license
reading only. Integration into `~/workspace/m-endorphin/` (including
the ARCHITECTURE.md capitalised folder spelling, if wanted) is the
coordinator's step.
