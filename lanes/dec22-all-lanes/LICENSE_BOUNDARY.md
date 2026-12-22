# Lane 4 — License-clean vendor boundary (2026-12-22)

Source of truth: vendor/VENDOR_MANIFEST.json + vendor/LICENSE_AUDIT.md
(Dec 15). This doc states the shipping boundary; it does not relicense
anything.

## Inventory
| Project | License | Files | Bytes | Ship boundary |
|---|---|---|---|---|
| OpenDMS | MIT | 102 | 44,371,463 | MIT-clean path, notices stay. EXCLUDE public/models + public/motions (50 files, 42,600,845 B, unverified provenance) until confirmed. |
| ReEndorphin | MIT | 61 | 2,111,846 | MIT-clean, notices stay. Endorphin LE binary NOT in tree, never ship it. |
| PhySim | GPL-3.0-or-later | 89 | 38,571,736 | GPL: any distributed integration must be GPL-3.0+ with source. ML/Models ONNX (37,107,220 B) provenance unverified — exclude. |
| PhoriaSandbox | GPL-3.0 | 3,215 | 294,373,646 | GPL as above. Skate 3 / GTA / OST / voices / skins assets: no rights granted — never redistribute. Prebuilt Delirium libs: source elsewhere — exclude from packs. |
| ToriLLE (vendor/torille) | see tree | — | — | Not in VENDOR_MANIFEST projects; treat as unaudited until its LICENSE is read and manifest updated. Do not ship. |

## Rules enforced by tools/gate_check.py
- Adapter/export packs contain zero vendor/ paths (hard FAIL).
- Every manifest project declares a license (hard FAIL if missing).
- GPL projects (PhySim, PhoriaSandbox) are named in this doc (hard FAIL).

## What can / cannot ship
- CAN (MIT-clean): own code + OpenDMS/ReEndorphin code with notices,
  proven guide data packs (this lane's adapter), excluding unverified
  assets named above.
- CANNOT as MIT/proprietary: anything integrating PhySim or
  PhoriaSandbox code; Skate3/GTA/OST/voice/skin assets; OpenDMS
  unverified FBX/BVH assets; Endorphin LE binary; ToriLLE until audited.
- Combined distribution integrating GPL parts = GPL-3.0 with source.
