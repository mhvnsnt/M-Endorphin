# Lane A — vendor execution (PhySim + OpenDMS), 2026-12-22

Owner-approved vendor execution. Vendor trees ran from scratch checkouts
(`~/workspace/m-endorphin-next/scratch/{physim,opendms}`); no vendor code,
`node_modules/`, or `dist/` copied into this repo. Logs in `proof/dec22-vendor-*.log`.

## PhySim (DbrittoRicky/PhySim, GPL-3.0) — Godot 4.6 in-engine

- Engine: `4.6.stable.official.89cea1439` headless. Project declares
  `config/features 4.6`, physics `Jolt Physics`, gravity 9.8.
- Import pass required first (`--headless --editor --quit`, exit 0, 2 assets
  reimported incl. `RagdollFinalBackup.glb`); without it main-scene UID
  `uid://dt3ci7wfi5r4d` does not resolve (exit 1).
- Main scene run: `--headless --quit-after 600 --fixed-fps 60` → **exit 0**,
  `[MLSceneManager] Ready. ML is OFF by default`.
- **Honest failure:** `Globals/MLManager.gd:34/48` parse-errors —
  `ONNXLoader` type absent (addon not in vendor tree), ML autoload fails to
  instantiate. The 4 ONNX models (`opus_i_best`, `opus_i_best_fp16`,
  `sonata1`, `sonata2`) therefore do **not** run as shipped.
- Ragdoll probe (`physim_probe.gd`, this folder): vendor floor + ragdoll
  scenes load; **15 PhysicalBone3D bodies** (spine y0=4.140 … spine_004
  y0=4.892 at drop height +3); after `physical_bones_start_simulation()`
  (vendor triggers this on `ui_accept`) and 240 physics frames:
  **finite 15/15, y_min=0.061, y_median=0.129, y_max=0.393** — settled on ground.
- **Vendor bug found:** `Physics Objects/Floor/floor.tscn` CSGBox3D has no
  `use_collision`, so without the probe's static ground the ragdoll falls
  through (y≈−74.4 after 240 frames). Any in-engine scene must add collision.
- Census: 26 `.gd`, 19 `.tscn`.

## OpenDMS (renderJAB/OpenDMS, MIT) — studio build + solver

- `npm install` → **28 packages in 13s, exit 0** (node v24.22.1, npm 10.9.4).
- `npm run build` (vite 6.4.4) → **exit 0, 49 modules, built in 17.26s**;
  `dist/` 66 MB: `index.html` 187.48 kB, JS bundle 9,976.23 kB,
  `mujoco-*.wasm` 10,927.84 kB, `physx-js-webidl-*.wasm` 5,407.75 kB.
  Warnings only: `node:module`/`module` externalized (jolt/mujoco), chunk size.
- Solver proof (`opendms_solver_proof.mjs`, uses OpenDMS's own installed
  `@dimforge/rapier3d-compat`): 15 capsule bodies dropped y=3.0–4.82,
  240 steps → **finite 15/15, y_min=0.119, y_median=0.119, y_max=0.319,
  sleeping 1/15**, exit 0. Cross-checks PhySim's 15-body settle band.
- Census: 28 JS files under `src/` (core solvers Rapier/Jolt/MuJoCo/PhysX),
  `src/main.js` 11,942 lines.

## Mechanics wiring

- `private-engine/vendor-registry.json`: PhySim/OpenDMS `blocker` fields
  updated from "needs binary / npm install" to executed-with-numbers above.
- Takeaways for mechanics: per-bone ragdoll settle works in both Jolt
  (PhySim) and Rapier (OpenDMS) at 15 bodies/240 steps; ML motion models are
  blocked on the missing ONNXLoader addon, not on the models; floor collision
  must be authored, vendor CSG floor is visual-only.

## Gate

`tools/gate_check.py` on this partial checkout: exit 1, 37 hard failures —
all pre-existing partial-tree gaps (missing guides*.js/vendor/demo/prototype,
adapter client.lua hash, vendor manifest), none in lane-A files; all
`private:*` registry checks PASS incl. updated PhySim/OpenDMS entries.
Log: `proof/dec22-vendor-gate.log`. Re-run on full tree at merge.

— Muse Cape (lane A vendor)
