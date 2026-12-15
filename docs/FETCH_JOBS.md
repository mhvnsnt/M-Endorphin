# Lane E — Fetch jobs for missing M-Endorphin base systems

Date: 2026-12-15. Every missing system gets a named source and an exact next
step. Rules honoured: no pirated retail dumps, no cracked Endorphin, no
key/dongle bypass. Top-level industry-standard decoder named per format.
Benchmark note: GTA 6 / UFC 6 class feel is the owner's quality bar only;
nothing here claims or seeks their unreleased internals.

## 1. FiveM match code (owner's own, preservation-critical)
- **Source:** the game disk named in the Dec 7 XXXSL audit (60%-rated FiveM match
  code, no Lua in repo). Verified Dec 15: still no FiveM repo/dir on this machine.
- **Next step:** owner/other crew locates the disk folder; copy the resource
  folder(s) (fxmanifest.lua + client/server Lua) into mhvnsnt/XXXSL (or M-Endorphin
  `reference/fivem/`) with a manifest + hashes, same session. Then inventory its
  natives/anim-dict calls as the GTA-side combat/movement reference.
- **Tools:** none needed (plain Lua); FiveM docs (docs.fivem.net natives reference)
  for native signatures.

## 2. GTA V / FiveM combat, movement, ragdoll, bail reference
- **Source (legitimate):** FiveM/Cfx.re open ecosystem — docs.fivem.net native
  reference, Cfx.re GitHub (citizenfx/fivem), community animation-dictionary
  databases (e.g. DurtyFree/gta-v-data-dumps anim dicts, root-cause/anim dict
  lists), GTAForums/rageMP wiki for task/ragdoll natives. Owner's own GTA V
  install (if owned) via OpenIV/CodeWalker for his own files.
- **Next step:** pull (a) natives list for TASK_*, SET_PED_RAGDOLL_*, bail/vehicle
  exit, (b) anim dict names for melee/grapple/fall/get-up, (c) any open-source
  FiveM wrestling/combat resources on GitHub (search `fivem wrestling`,
  `fivem ragdoll`, `fivem melee`) with licences checked. Land as reference data
  + licence notes, not game dumps.
- **Decoders:** CodeWalker (RPF/ymap/ytyp, .ycd anim clips) and OpenIV are the
  standard tools for owner-held GTA V files; .ycd → FBX via CodeWalker export.
- **Wiring:** bail state machine + ragdoll handoff timings into OpenDMS/
  PhoriaSandbox behaviour graph; anim dict clips as extra ghost-pose reference.

## 3. Human Fall Flat grabbing/positioning
- **Source (legitimate):** owner's own Steam copy if owned (check
  mhvnsnt/steam-games-list — 88 owned games, teardown status recorded; contents
  not re-read this lane due to API rate limit) + Unity modding community
  (BepInEx HFF mods, Steam Workshop levels). No retail dump pull.
- **Next step:** confirm ownership from steam-games-list; if owned, extract with
  AssetStudio/AssetRipper (standard Unity asset tools) the character prefab,
  grab/arm IK setup and physics materials from his own install; if not owned,
  fetch job = purchase decision for owner, meanwhile build grab layer from
  OpenDMS mutual grabs + 2K J_Opponent anchors (already held).
- **Decoders:** AssetRipper (Unity serialized assets → FBX/YAML), dnSpyEx/ILSpy
  for managed DLL reading of his own copy.
- **Wiring:** two-hand grab constraint, arm reach IK, climb/positioning states
  on top of OpenDMS grab system; feeds tombstone/chokeslam lift positioning.

## 4. bakedfile01-only 2K26 items (already owner-held source, extraction job)
Items: `Havok/CharHavokNS/new_rig_proto.hkt` (2K26 ragdoll bodies/limits),
body-type skeletons (`skel_male_std/wide`, `skel_fem_std`,
`skel_fem_lyra_valkyria`), `MirrorMoves.jsfb` (460 B stored/1,356 B expanded).
- **Source:** Oracle VM `/data/2k` fg-01.bin (61.9 GB, already held) — streaming
  extraction exactly as bf01/bf03 subsets were done before; CAK deleted after
  verify. Blocked only by runners oracle-ppp/oracle-bannon being offline and no
  SSH key on this machine (record Dec 14).
- **Next step:** other crew starts runner service on bannon-oracle-vm (or shares
  access), re-dispatch `oracle-staged-clips-pull.yml` in
  mhvnsnt/physics-playground-pwa, extract the named paths only, land decoded
  JSON + hashes. Also pull the 290 staged bf03 `.clips` in the same run.
- **Decoders:** AuroraForge NT100 / cak-foundry `cak-reader.js` (held,
  Linux-verified) for CAK; own `hkt_extract.py` for Havok TAG0; FlatBuffer
  walker for jsfb; AnimIT for `.clips` conversion.

## 5. CakeView current version + CAS catalogue completion
- **Source:** PWMods / Smacktalks CakeTools releases (Steam-gated PWMods access
  already signed in via Steam account vil3m, record). Held: CakeView
  v1.0.0.52224 in WWE-2k-repo `tools/cakeview/`; v1.92 zip not held, v1.14.1
  bundle link-only (255.6 MB).
- **Next step:** browser lane re-downloads current CakeView from PWMods, lands
  in `tools/cakeview/` with hash; run on Windows/Wine to open character CAKs
  from Oracle extraction for full CAS parts. (Browser job for parent — generic
  subagent cannot drive the live browser.)
- **Decoders:** CakeView/CakeTools (CAK browse/bake, material editor),
  AuroraForge as second reader.

## 6. Endorphin full-version export route (legitimate only)
- **State:** Learning Edition 2.7.1 held locally, behaviours complete, export
  disabled, activation service gone. Permission ask to NaturalMotion/Zynga
  drafted at `~/workspace/endorphin/ENDORPHIN_PERMISSION_ASK.md` (minimal
  version), not sent — owner decision.
- **Next step:** owner approves sending the minimal ask, or not. Either way
  M-Endorphin does not wait on it: OpenDMS (MIT, BVH/GLB export) is the
  exportable runtime, LE + ReEndorphin is the behaviour reference. No cracked
  copy, no keygen, no unlabelled GitHub copy — closed route, not a fetch job.

## 7. OpenDMS run approval (blocks tackle/export proof)
- **State:** cloned `~/workspace/opendms/`, MIT, inspected by reading only;
  execution-risk flag requires owner's explicit go-ahead to install/run.
- **Next step:** owner says go; lane runs `npm install && npm run dev`, captures
  two-character grab/tackle video + BVH/GLB export proof. (Flagged here because
  every wiring step in the inventory plugs into it.)

## 8. Tekken 8 moveset landing confirmation + WWE victory pack
- **Source:** already downloaded Dec 14 (browser downloads): Tekken 8 Bruce
  Irvin Final Rev.2 moveset 13.3 MB, Kazuya 9.8 MB, WWE 2K26 AFTER THE BELL
  victory pack 33.1 MB/4 animations (record; landing unconfirmed).
- **Next step:** check browser_downloads/XXXSL main for these three; land
  chunked with manifest if still loose, per nothing-in-downloads rule.
- **Decoders:** Tekken 8 modding standard = UE4SS/UAssetGUI + FModel for
  .uasset/.umap; moveset .bin editors from TekkenMods community.

## 9. Rope stiffness behaviour (not in any data file)
- **State:** exhaustive search Dec 14: stiffness/damping/tension/break force
  are compiled-code values in 2K, not data. Held numbers (capsule, material,
  droop, rig) are in the inventory.
- **Next step:** no fetch can get code values from data; tune M-Endorphin rope
  chain against BANNON's measured kit (17-node, 0.056 m sag, 0.2 m bow,
  ~1 s snap-back) and owner video verdict. Named as tuning job, not a pull.

## Priority order (ranked)
1. Oracle runner online → bakedfile01 items + 290 staged clips (unblocks 2K26
   ragdoll bodies, female/wide skeletons, MirrorMoves, 3,310 clips).
2. FiveM disk recovery (owner's own code, preservation-critical since Dec 7).
3. OpenDMS run approval → grab/tackle/export proof video.
4. GTA/FiveM open reference pull (natives + anim dicts + licensed resources).
5. Human Fall Flat ownership check → AssetRipper extract of own copy, else
   build grab layer from held OpenDMS + J_Opponent data.
6. CakeView current version via PWMods (browser lane).
7. Tekken 8 / victory pack landing confirmation.
