# Vendor boundary — PRIVATE USE (revised 2026-12-22, owner clarification)

Owner clarification 2026-12-22: this is NOT for redistribution or
sale. It is a private engine/tooling repo to help his animations
work correctly. On that private-use basis the previously fenced
vendor components are pulled in and wired up in this private repo.
Provenance labels and license notices are retained intact; nothing
is relicensed. If any part ever leaves private use (public release,
sale, redistribution), GPL-3.0 terms for PhySim / PhoriaSandbox /
ToriLLE and third-party asset rights must be satisfied first — the
old shipping boundary then applies in full.

Source of truth: vendor/VENDOR_MANIFEST.json + vendor/LICENSE_AUDIT.md
+ private-engine/vendor-registry.json (wiring map).

## Inventory + wiring
| Project | License | Wired where | Blocker |
|---|---|---|---|
| OpenDMS | MIT | solver capability table in private-engine/vendor_bridge.js, loaded by playable + playable3d; studio at vendor/opendms | node_modules/dist gitignored; npm install to run studio; public/models+motions unverified provenance, private use only |
| ReEndorphin | MIT | target descriptor in vendor_bridge.js | Windows 32-bit DLL for Endorphin LE 2.7.1.7332; LE binary not in tree, not pulled in; no browser wiring possible |
| PhySim | GPL-3.0-or-later | environment presets (vacuum/atmosphere/fluid) + per-bone ragdoll parameter model implemented in vendor_bridge.js, loaded by playable + playable3d | Godot 4 binary needed to run vendor/physim in-engine; ONNX models provenance unverified, not loaded |
| PhoriaSandbox | GPL-3.0 | private asset/component index (Skate3/GTA/OST/voices/skins paths only) in vendor_bridge.js + registry | prebuilt native Delirium libs cannot run in browser; needs native host |
| ToriLLE | GPL-3.0 (LICENSE read 2026-12-22; was unaudited) | joint action-space mapper in vendor_bridge.js | needs Toribash binary + Wine; Python 3.5/3.6 era |

## Rules enforced by tools/gate_check.py
- private-engine/vendor-registry.json declares private-use basis and
  a license + path for every component (hard FAIL if missing).
- vendor_bridge.js is script-wired into playable/index.html and
  playable3d/index.html (hard FAIL if unwired).
- Adapter pack carries PRIVATE_VENDOR.json provenance (hard FAIL).
- GPL projects (PhySim, PhoriaSandbox, ToriLLE) named here.
