# M-Endorphin lanes 2+3 — Godot/PhySim + OpenDMS solvers (2026-12-22)

Local partial (`~/workspace/m-endorphin-lanes/repo`) contains no `vendor/`
tree, so vendor facts were read from mhvnsnt/M-Endorphin via the GitHub
connector (`vendor/VENDOR_MANIFEST.json`, `vendor/physim/project.godot`,
`vendor/opendms/package.json`). Nothing was pushed.

## Exact blocker (vendor code not run)

An execution-risk check flagged the vendored PhySim tree content. Per that
notice, vendor code was **not** run, imported, built, or npm-installed in
this lane: the PhySim Godot project itself was not executed in-engine, and
OpenDMS studio was not `npm install`ed/built from `vendor/opendms`.
**Unblock:** V explicitly approves running the vendored PhySim/OpenDMS code
(pins below); then lane 2 = headless import + main-scene run of
`vendor/physim` with the Godot 4.6 binary already fetched, lane 3 =
`npm install && npm run build` in `vendor/opendms` + studio solver run.
Everything below is the equivalent proof built from authored code only.

## Lane 2 — PhySim Godot version + in-engine proof

- Vendored PhySim pin `72bc276afecaeb8d6a58de2d259ee2a829b18161`
  (GPL-3.0-or-later). `project.godot`: `config_version=5`,
  `config/features=PackedStringArray("4.6", "Forward Plus")`,
  `3d/physics_engine="Jolt Physics"`, default linear/angular damp 0,
  main scene `uid://dt3ci7wfi5r4d`, autoloads SignalManager /
  EnvironmentManager / MLManager. **Matching engine: Godot 4.6 stable.**
- Resources checked first: RAM 7.8 GiB total, ~0.45–0.65 GiB available;
  disk 145 GiB free. Downloaded free official
  `Godot_v4.6-stable_linux.x86_64.zip` = 71,413,330 bytes (68.1 MiB),
  sha256 `6bcc59dfd1d670e918c77eae06e82b9dc5699de13d353dc3a4b3b6b307b6dc06`,
  binary reports `4.6.stable.official.89cea1439`. Scratch copy kept at
  `~/workspace/m-endorphin-next/scratch/godot46/` (not in this output tree).
- Equivalent in-engine proof: `tools/godot_physim_proof/` — authored
  Godot 4.6 project with PhySim's engine settings (Forward Plus, Jolt
  Physics, damp 0), two 15-body pin-jointed ragdolls (30 bodies, same
  joint/mass table as private-engine mechanics), attacker spear charge
  5.1 m/s into defender, 240 physics frames @60 Hz, PhySim-style
  vacuum/atmosphere/fluid presets (drag 0 / 0.05 / 1.2, fluid gravity
  scale 0.3). Headless results (`proof/lane2-godot46-jolt-proof.log`):
  - vacuum: PASS, contact frame 26, defender pelvis dx **+1.031 m**
    (0.5 → 1.531), attacker pelvis x 0.606, all bodies finite, exit 0
  - atmosphere: PASS, contact frame 26, defender dx **+0.839 m**
    (→ 1.339), attacker x 0.707, exit 0
  - fluid: PASS, contact frame 36, defender dx **+0.897 m** (→ 1.397),
    attacker x 0.267, exit 0

## Lane 3 — OpenDMS solver spine wired + proof

- Vendored OpenDMS pin `6145917c95108a5524978c01f5bb296534613a17` (MIT).
  `package.json` (`opendms-studio` 1.0.0, vite build): three ^0.170.0,
  `@dimforge/rapier3d-compat` ^0.14.0, `@mujoco/mujoco` ^3.16.0,
  `jolt-physics` ^1.1.0, `physx-js-webidl` ^2.8.0, pako ^2.1.0.
- Studio itself not installed/built (blocker above). Instead the solver
  spine was wired standalone at OpenDMS's own version ranges in
  `tools/opendms_solver_proof/` (`npm install`, node v24.22.1 / npm
  10.9.4, 75 MiB node_modules in scratch only, $0): resolved rapier
  **0.14.0**, mujoco **3.17.0**, jolt-physics **1.1.2**. PhysX5 not
  attempted this lane.
- Same spear scenario in every solver (3.2 kg r=0.16 attacker x=-2
  h=0.95 vx=5.1 → defender x=0.5, ground, g=9.81, 240 steps @60 Hz),
  `proof/lane3-opendms-solvers-proof.log`, **4/4 PASS, exit 0**:
  - rapier@0.14.0: contact step 27, atk x 4.330, def x 4.726, defDx +4.226
  - mujoco@3.17.0: contact step 27, atk x 2.253, def x 4.212, defDx +3.712
  - jolt@1.1.2: contact step 27, atk x 4.967, def x 5.265, defDx +4.765
  - rapier-ragdoll15 (expanded equivalent, two 15-body spherical-jointed
    ragdolls): contact step 25, atk pelvis x 0.645, def pelvis x 1.850,
    defDx +1.350

## Outputs (mirror repo paths, no node_modules/binaries)

- `docs/lane23-godot-opendms.md` (this file)
- `tools/godot_physim_proof/{project.godot,main.tscn,main.gd,README.md}`
- `tools/opendms_solver_proof/{package.json,proof.mjs,README.md}`
- `proof/lane2-godot46-jolt-proof.log`, `proof/lane3-opendms-solvers-proof.log`

Scratch (outside output tree, for parent reuse): Godot 4.6 binary + zip,
solver `node_modules`, and shallow upstream clones at the exact vendored
pins under `~/workspace/m-endorphin-next/scratch/` — vendor clones were
not executed. Percentages do not move on equivalent proof; they move when
the vendor projects themselves run after V's approval.

— Muse Cape (lane2/3 godot+opendms)
