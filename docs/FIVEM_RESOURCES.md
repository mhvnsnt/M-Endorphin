# Lane F — FiveM combat / wrestling / movement / ragdoll resources for M-Endorphin

Research only. Nothing was cloned or run. Repos, HEAD commits, stars and
licenses below were checked read-only with `gh api` on 2026-12-15 (CST),
plus web search for docs and code snippets. GitHub API rate-limit stopped
the per-repo native scan partway, so native claims are labelled honestly:

- **Seen** = the native/dictionary was actually seen in that repo's code,
  README, docs, or a search snippet quoting that code.
- **Unverified** = likely from the description/genre, but not seen. Check it
  on the vendor pull before wiring anything. Do not quote it as fact.

Plain-language summary first: FiveM has almost no real wrestling. A GitHub
search for "fivem wrestling" returned 3 repos, all arm-wrestling. What FiveM
does have, in quantity, is the exact plumbing M-Endorphin needs around the
physics: paired two-player animations with request/accept flow, attach-to-bone
carries and hostage grabs, tackle-into-ragdoll, crouch/prone/crawl movement
clipsets, a real IK native (`SetIkTarget`), bone-level targeting, and huge
catalogues of GTA V animation dictionaries. The move itself still has to be
created by our physics (OpenDMS behaviours / PhoriaSandbox active ragdoll /
PhySim grabbing); FiveM resources show how GTA's own systems stage, sync and
interrupt those moments, and the GTA mod adapter can drive the same natives
back inside the host game.

## Ranked table (15 resources)

Rank = value to M-Endorphin, not stars. HEAD = default-branch commit checked
2026-12-15. License = SPDX read from the repo's LICENSE file via the GitHub
license endpoint, unless noted.

| # | Resource | Category | Stars / last push | License | HEAD |
|---|---|---|---|---|---|
| 1 | [alberttheprince/rpemotes-reborn](https://github.com/alberttheprince/rpemotes-reborn) | Paired/shared anims, props, walks, ragdoll, crouch/crawl | 163 / 2026-12-04 | GPL-3.0 | `888e6258009dd71c29be21a961bfd150d7c3700c` |
| 2 | [qbcore-fivem/qb-smallresources](https://github.com/qbcore-fivem/qb-smallresources) | Tackle + crouch/prone (framework bundle) | 63 / 2026-08-26 | GPL-3.0 | `e69a95786ef29e53d962e4e0ec57eef36e195561` |
| 3 | [overextended/ox_lib](https://github.com/overextended/ox) (redirects to overextended/ox) | Anim-dict loading/play helpers, framework | 425 / 2026-12-11 | LGPL-3.0 | `7c496276d67143b61a575618d5ab52863ee24768` |
| 4 | [overextended/ox_target](https://github.com/overextended/ox_target) | Bone/entity targeting helper | 171 / 2026-12-10 | MIT | `986d4d67e35216e633b7f97cd4c6cf65b4968d0b` |
| 5 | [Ademo93/qb-hostage](https://github.com/Ademo93/qb-hostage) | Grab/hostage paired hold | 67 / 2022-02-15 | MIT | `6a06308687ea40455fd641591f967a62b37d78d7` |
| 6 | [syno-sy/SY_Carry-QBCore](https://github.com/syno-sy/SY_Carry-QBCore) | Shoulder carry, request system (archived) | 32 / 2024-04-23 | GPL-3.0 | `82f00fa49c386bad2e265ccbbb1cb430d01c5ad8` |
| 7 | [FULLYCRX/crx_dragncarry](https://github.com/FULLYCRX/crx_dragncarry) | Drag + shoulder carry via target | 1 / 2026-07-17 | GPL-3.0 | `f4b883c2a7fa67f678bea8082f234a940763cabc` |
| 8 | [VZN-Scripts/vzn-tackle](https://github.com/VZN-Scripts/vzn-tackle) | Tackle with fail chance | 6 / 2025-03-12 | GPL-3.0 | `65c8820c305e67efe509abd217441ceda94da40e` |
| 9 | [Blumlaut/crouch-n-prone](https://github.com/Blumlaut/crouch-n-prone) | Crouch/prone movement | 32 / 2021-12-20 | MIT | `ebf548b3c22afb97b9c55b22b174ce64566931ed` |
| 10 | [nimoalr/fivem-webcam-ik](https://github.com/nimoalr/fivem-webcam-ik) | IK native proof of concept | 1 / 2026-04-01 | MIT | `8d2ed62f26c3caa912dad1a652e61d9901c51739` |
| 11 | [fruitmob/murderface-skate](https://github.com/fruitmob/murderface-skate) | Physics riding, ragdoll wipeouts | 10 / 2026-04-02 | MIT | `0a701d8fad3787161f2c52f2e6b328587bc58a6c` |
| 12 | [fmininno/pz-grapple](https://github.com/fmininno/pz-grapple) | Rope grab / climb movement | 0 / 2026-08-02 | Apache-2.0 | `4414347967aa4395a9bc11955667afc62a33b84a` |
| 13 | [Dinnyemagxd/dinnyemag_combattweaks](https://github.com/Dinnyemagxd/dinnyemag_combattweaks) | Melee/damage tuning | 1 / 2026-08-24 | MIT (LICENSE.md text; GitHub SPDX = NOASSERTION) | `387f411bbe1fbc3fef4f064c129dadfce485f2f3` |
| 14 | [dan0666/knockout](https://github.com/dan0666/knockout) | Melee knockout → ragdoll | 2 / 2024-09-10 | MIT | `bdfb84159cd97943c3118c512510185104d66515` |
| 15 | [JGCdev/xex_armwrestling](https://github.com/JGCdev/xex_armwrestling) | Arm wrestling (only wrestling found) | 1 / 2026-11-20 | MIT | `8f5828e005ec363ae9c342511e516584403f9810` |

Also checked, not ranked: JustTheMartin/fivem_anims (23 stars, ragdoll/
handsup/crouch/pointing, HEAD `5fc4b99a14ce718082bce51b35d2bb31e7015c47`,
**no license file** — reference only, never vendor), andristum/dpemotes
(144 stars, GPL-3.0, the ancestor rpemotes-reborn descends from),
MadsLeander/crouch_crawl (23 stars, no license seen in search metadata),
Corrypted/corry-escort (GPL-3.0 escort), Kanayu-u/kn_mantle (GPL-3.0 ledge
grab), Giana/g-animationtest (GPL-3.0 anim-dict tester). Paid/escrow tackle
and hostage scripts dominate the Cfx forum results; they are not open source
and are excluded.

## Per-resource entries

### 1. rpemotes-reborn — the paired-animation catalogue
- URL / HEAD / license: table above. Default branch `master`, HEAD commit
  2026-11-12. License file `license`, GPL-3.0 text read.
- What it does: community emote menu — human/animal/prop emotes, shared
  (two-player) emotes and dances, walk styles, expressions, plus crouching,
  crawling, finger pointing, ragdoll and hands-up (README feature list seen
  in search snippet). A third-party count (var-fivem, unverified against
  HEAD) put it at ~1,803 entries including 93 shared emotes and 139 walks.
- Natives/dicts seen: `TaskPlayAnimAdvanced`, `PlayFacialAnim`,
  `GetEntityAnimCurrentTime` in quoted client code; emote entries are
  dictionary+clip+label tables (`client/AnimationList.lua`,
  `client/AnimationListCustom.lua`, `CustomDP.Shared` for two-player);
  custom animations are streamed `.ycd` files whose filename is the
  dictionary name, loaded with `RequestAnimDict` and played with
  `TaskPlayAnim`. Shared-emote flow seen described: aim at player, server
  checks distance (~3 m) and permission, forwards request, partner accepts.
  Prop attach via `AttachEntityToEntity` to a bone (28422 right hand,
  60309 left hand) is the documented dpemotes-family pattern (guide-level,
  not read in this repo's code).
- M-Endorphin mapping: **GTA mod adapter + OpenDMS behaviour authoring.**
  Its shared-emote tables are a ready-made index of GTA's paired clips
  (attacker/victim halves, offsets, facing) — exactly the staging data a
  grapple entry needs before physics takes over, and the request/accept/
  distance-check flow is the consent/interrupt shell around a grab. Walk
  styles map to locomotion clipsets; ragdoll/crouch/crawl entries map to
  `BAILED`/`DOWN`/`GETTING_UP` state exits.
- Recommendation: **reference + data pull, do not vendor code into the MIT
  studio.** GPL-3.0: vendoring into the GPL Godot/GTA-adapter side is
  license-clean with source + notices; copying into OpenDMS (MIT) is not.
  Pull the AnimationList tables as data with manifest/hash and cite GPL.

### 2. qb-smallresources — framework tackle and crouch/prone
- URL / HEAD / license: table above. `main`, HEAD 2026-08-26, GPL-3.0 read.
- What it does: QBCore's bundle of small resources; the relevant files are
  `client/tackle.lua` and the crouch/prone walk-set code.
- Natives/dicts seen (tackle.lua quoted in search): attacker plays
  `swimming@first_person@diving` / `dive_run_fwd_-45_loop` via
  `TaskPlayAnim(..., 49, ...)`, then `ClearPedTasksImmediately` +
  `SetPedToRagdoll(ped, 150, 150, 0, ...)`; victim event
  `tackle:client:GetTackled` does `SetPedToRagdoll(PlayerPedId(),
  math.random(1000,6000), math.random(1000,6000), 0, ...)`; guard via
  `IsEntityPlayingAnim`. Code search also found `SetPedToRagdoll` in
  `client/seatbelt.lua` and `client/consumables.lua`. Crouch/prone code
  quoted on the Cfx forum from smallresources: `RequestAnimSet`,
  `SetPedMovementClipset(ped, "move_ped_crouched", ...)`,
  `SetPedWeaponMovementClipset`, `ResetPedMovementClipset`,
  `TaskPlayAnimAdvanced` for prone entry, `GetEntitySpeed` gating
  (forum-quoted, treat as seen-with-caveat).
- Mapping: **GTA mod adapter tackle/bail grammar; PhoriaSandbox sell
  timing.** This is the canonical FiveM spear/tackle: dive clip → short
  attacker ragdoll → long victim ragdoll. In M-Endorphin the dive clip is
  replaced by momentum + bail state, but the timing split (attacker
  recovers fast, victim stays down 1–6 s) is a sell parameter worth keeping.
- Recommendation: **reference; vendor only into GPL side.** GPL-3.0.

### 3. ox_lib — animation loading helpers (note the move)
- URL / HEAD / license: `overextended/ox_lib` now redirects to
  https://github.com/overextended/ox (425 stars, `main`, HEAD 2026-12-11).
  License is **LGPL-3.0**, read from LICENSE — not MIT.
- What it does: FiveM development framework (Lua/TypeScript), modular
  runtime, UI, zones, streaming helpers.
- Natives/helpers seen in docs snippets: `lib.requestAnimDict(dict)`
  (wraps `RequestAnimDict` + wait), `lib.playAnim(ped, dict, clip)`
  shorthand over `TaskPlayAnim`, `lib.progressBar` accepting `anim` and
  `prop` options, `cache.ped`.
- Mapping: **GTA mod adapter plumbing.** Dictionary streaming with timeout
  is the boring part every paired action needs; ox_lib is the standard
  way FiveM resources do it, so the adapter should depend on it rather
  than reinvent it.
- Recommendation: **depend on it as a separate resource; do not copy code
  into MIT folders.** LGPL-3.0 obligations apply to the library itself;
  using it unmodified as a library is the intended route. Re-check the
  exact LGPL terms at vendor time because the repo has been restructured.

### 4. ox_target — bone-level targeting
- URL / HEAD / license: table above, MIT read, `main`, HEAD 2026-12-10.
- What it does: "third-eye" targeting — hold a key, camera raycast,
  options appear for the ped/vehicle/object/zone/bone aimed at.
- Natives/API seen in docs: `exports.ox_target:addGlobalPed /
  addGlobalPlayer / addGlobalVehicle / addGlobalObject / addModel /
  addLocalEntity / addSphereZone`; option field `bones` (bone names,
  resolved via `GetEntityBoneIndexByName`, native hash
  `0xFB71170B7E76ACBA` in docs link); `canInteract(entity, distance,
  coords, name, bone)` and `onSelect` receive the exact aimed point,
  distance and bone. Client-only; server validation still required.
- Mapping: **targeting helper for grabs.** "Aim at the wrist/neck/ankle,
  get entity + bone + distance" is the input half of a grip point. In
  Godot/OpenDMS terms this is the raycast-to-grip-point resolver; in the
  GTA adapter it can be used as-is to start a grapple.
- Recommendation: **vendor candidate (MIT)** for the GTA adapter, notices
  intact. Depends on ox_lib (LGPL) — keep that boundary separate.

### 5. qb-hostage — grab and hold a player
- URL / HEAD / license: table above, MIT read, `main`, HEAD 2022-02-15
  (old, small, stable genre example; 67 stars).
- What it does: take a player hostage from the QBCore radial menu —
  victim attached in front of the captor with a gun animation, walk
  together, release/execute keys (genre behaviour; exact keys unverified
  in this repo).
- Natives seen: `AttachEntityToEntity` in `client/main.lua` (GitHub code
  search, 1 hit). Dictionary names **unverified** — the genre commonly
  uses `anim@gangops@hostage@` (that dictionary's existence is seen in
  animation-browser listings, not in this repo).
- Mapping: **GRABBING/GRABBED state shell.** Attach offset + paired anim +
  disabled controls + release shove is the standing-grapple hold before
  physics grips replace the hard attach. PhySim grabbing is where the
  honest version lives; this shows the staging players already understand.
- Recommendation: **vendor candidate (MIT)** as adapter reference code,
  after reading the full client file on pull (natives beyond attach are
  unverified).

### 6. SY_Carry-QBCore — shoulder carry with request system
- URL / HEAD / license: table above, GPL-3.0 read (`License.md`), `main`,
  HEAD commit 2024-02-12, **repo archived** — no upstream fixes coming.
- What it does: carry another player (fireman's/shoulder carry) with a
  request/accept system for QBCore.
- Natives/dicts: **unverified in this repo** (rate limit). The carry genre
  pattern, seen in a free carry resource's docs and a dev.to post-mortem:
  carried player's client runs `AttachEntityToEntity` to the carrier,
  both play GTA's paired clips — `missfinale_c2mcs_1` and `nm`
  (`firemans_carry`) for shoulder carry, `anim@arena@celeb@flat@paired@no_props@`
  for piggyback. The same post-mortem warns ped-to-ped attach fights
  network ownership and some implementations fall back to per-frame
  repositioning on the carried player's client — a real constraint for
  the GTA adapter's `CARRIED` state.
- Mapping: **CARRIED state + Attitude Adjustment/tombstone lift staging.**
  Request/accept, attach bone/offset, paired clip halves, put-down exit.
- Recommendation: **reference only** (archived + GPL). Pull the pattern,
  not the code, unless it lands on the GPL side.

### 7. crx_dragncarry — drag or shoulder-carry via target
- URL / HEAD / license: table above, GPL-3.0 read, `main`, HEAD 2026-07-17,
  1 star (new, unproven).
- What it does (description): standalone drag or shoulder-carry other
  players via target interaction, anti-glitch protection so victims
  cannot break out of animations.
- Natives/dicts: **unverified.**
- Mapping: **GRABBED drag + CARRIED**, and the anti-breakout problem is
  our interrupt/escape tuning in reverse — in M-Endorphin escape must be
  possible but earned (grip strength vs load), so read how they lock it
  down to know what to deliberately not lock.
- Recommendation: **reference only** until code is read; GPL-3.0 if vendored
  to the GPL side.

### 8. vzn-tackle — tackle with fail chance
- URL / HEAD / license: table above, GPL-3.0 read, `main`, HEAD 2025-03-12.
- What it does (description): simple player tackle with random chance to
  fail.
- Natives/dicts: **unverified.** Compare against qb-smallresources tackle
  (entry 2) on pull: same dive+ragdoll shape is expected, not confirmed.
- Mapping: **spear/clothesline entry + failure as content.** A whiffed/
  failed tackle that leaves the attacker down is exactly the honest
  failure mode the vision wants; the fail-chance knob becomes grip/
  balance physics instead of a dice roll.
- Recommendation: **reference only**; GPL-3.0.

### 9. crouch-n-prone — movement clipsets
- URL / HEAD / license: table above, MIT read, `master`, HEAD commit
  2021-04-16, single `client.lua` + old `__resource.lua` manifest.
- What it does: crouch and prone stances; credited as the origin of later
  lay/crawl scripts (Cfx forum). Known wart seen on forum: exiting crouch
  resets the player's walk style — the clipset save/restore problem.
- Natives: **unverified in this repo.** The movement-clipset pattern is
  verified from smallresources quotes (entry 2): `RequestAnimSet` /
  `SetPedMovementClipset` / `ResetPedMovementClipset`, crouched set
  `move_ped_crouched`.
- Mapping: **LOCOMOTION stance layer + DOWN/get-up transitions** in the
  GTA adapter; in Godot it is the stance state machine (stand/crouch/
  prone/crawl) feeding balance and foot placement.
- Recommendation: **vendor candidate (MIT)** for adapter reference; fix
  walk-style save/restore if used.

### 10. fivem-webcam-ik — the IK native, driven live
- URL / HEAD / license: table above, MIT read, `main`, HEAD 2026-04-01.
- What it does (description): proof of concept moving the ped's limbs
  using the inverse-kinematics native and MediaPipe webcam tracking.
- Natives seen: repo description says "the inverse kinematics native";
  the native itself is verified from native docs: `SetIkTarget(ped,
  ikIndex, entityLookAt, boneLookAt, offsetX, offsetY, offsetZ,
  ikTargetFlags, blendInDuration, blendOutDuration)`, hash
  `0xC32779C16FCEECD9`, IK parts include head (1) and spine (2), target
  is valid for one update so it must be re-set every frame while needed.
  Exact calls inside this repo are **unverified**.
- Mapping: **exact IK/targeting layer.** This is the GTA-side proof that
  a hand/head/spine can be driven to a target point every frame on top
  of locomotion — the same contract M-Endorphin needs for grip reach,
  head-grab aim (RKO) and brace reactions, implemented in Godot/OpenDMS
  with joint motors and in the GTA adapter with `SetIkTarget`.
- Recommendation: **vendor candidate (MIT)** as IK reference; MediaPipe
  part is irrelevant, the per-frame IK driving is the value.

### 11. murderface-skate — physics momentum + ragdoll wipeouts
- URL / HEAD / license: table above, MIT read, `master`, HEAD 2026-04-02.
  License credits MurderFace (2024) and Apex Studios' astudios-skating
  (2023) — keep both notices if vendored.
- What it does (description): physics-based skateboarding, charge jumps,
  ragdoll wipeouts, Qbox/ox stack.
- Natives: **unverified.**
- Mapping: **momentum inheritance + BAILED sells.** Charge-jump → airborne
  → wipeout ragdoll is the bail grammar with a board; wipeout triggers
  (impact angle/speed) map to our impact-sell thresholds.
- Recommendation: **reference; vendor candidate (MIT)** after code read.

### 12. pz-grapple — rope grab movement
- URL / HEAD / license: table above, Apache-2.0 read, `main`, HEAD
  2026-08-02, single initial commit, 0 stars.
- What it does (description): grab onto a rope and move around.
- Natives: **unverified.**
- Mapping: **GRABBING on world grip points** (ropes, apron edge, ladder —
  our grip-point list includes ropes). Rope-as-grip is the ring-rope
  interaction in miniature.
- Recommendation: **reference only** (unproven); Apache-2.0 is clean if a
  later read justifies vendoring, with NOTICE obligations.

### 13. dinnyemag_combattweaks — melee/damage tuning
- URL / HEAD / license: table above; `LICENSE.md` text is MIT (read),
  GitHub SPDX detection says NOASSERTION — treat as MIT with the file as
  evidence, re-confirm on pull. HEAD 2026-08-24.
- What it does (description): tunes down insta-kill exploits and
  unbalanced melee/damage mechanics for ESX servers.
- Natives: **unverified in this repo.** The genre's damage-modifier
  pattern is seen in Cfx forum code (an unnamed native hash call with
  weapon hashes to reduce melee damage) — pattern only, not this repo.
- Mapping: **damage/stamina readability layer.** Which melee hits GTA
  over-rewards and how servers rebalance them is tuning data for sell
  thresholds: a punch should stagger before it drops, every time.
- Recommendation: **reference only** until read.

### 14. knockout — melee KO into ragdoll
- URL / HEAD / license: table above, MIT read, `main`, HEAD 2024-09-10.
- What it does (description): simple knock-out script. Genre behaviour
  seen on Cfx forum: punches below a health threshold (or after N hits)
  put the victim into timed ragdoll unconsciousness, then recovery.
- Natives: **unverified in this repo.** Classic forum implementation
  pattern seen: `IsPedInMeleeCombat`, health check, `SetPedToRagdoll`
  loop with `ResetPedRagdollTimer`, `SetPlayerInvincible`,
  `DisablePlayerFiring` while down.
- Mapping: **IMPACT → DOWN → GETTING_UP sell chain** and the stunned/
  wobble state. KO duration and recovery are stamina-layer parameters.
- Recommendation: **vendor candidate (MIT)** after code read; the pattern
  matters more than this specific script.

### 15. xex_armwrestling — the only "wrestling" FiveM has
- URL / HEAD / license: table above, MIT read, `main`, HEAD 2026-11-20,
  ESX/QBCore/Qbox on ox_lib (description).
- What it does: arm wrestling with stamina, bets, rated ranking, seasons,
  tournaments, decided on the server.
- Natives/dicts: **unverified.**
- Mapping: **paired contest state machine** — two players locked into one
  contest with a stamina tug-of-war and a server-decided result. That is
  the grapple-lock minigame shape (collar-and-elbow, test of strength)
  before physics strength replaces the meter.
- Recommendation: **reference**; MIT if vendored. Honest note for the
  board: no open-source FiveM resource does pro-wrestling moves. That
  space is empty, which is the opportunity — M-Endorphin is not
  duplicating an existing FiveM wrestling system.

## FiveM official docs / native reference routes

- **Native reference (official):** https://docs.fivem.net/natives/ —
  grouped by namespace (PED, TASK, ENTITY, NETWORK, STREAMING, CFX…),
  client vs server side marked. Source repo: citizenfx/natives
  (https://github.com/citizenfx/natives, 732 stars, `master`, HEAD
  `5a6e26227fc5e2f981e523605a51cdc44b73d326`, pushed 2026-12-15, **no
  license file** — read/reference, do not vendor). Tooling repo:
  citizenfx/native-doc-tooling (HEAD `1428b91864bc763b4036cae8fb57f94cca8615bf`).
- **Ragdoll:** client `SET_PED_TO_RAGDOLL` (docs hash route
  `?_0xAE99FB955581844A` seen in forum links); server RPC equivalent
  `SetPedToRagdoll(ped, minTime, maxTime, ragdollType, ...)` with types
  0 = CTaskNMRelax, 1 = CTaskNMScriptControl (hardcoded not to work
  networked), else CTaskNMBalance — NM is NaturalMotion, i.e. GTA's
  Euphoria behaviour tasks are literally what this native starts.
  Related natives named in forum/docs snippets: `SetPedToRagdollWithFall`,
  `SetPedRagdollForceFall`, `SetPedCanRagdoll`, `ResetPedRagdollTimer`,
  `SetPedRagdollOnCollision` (last one unverified this lane).
- **Animation:** `RequestAnimDict` → wait `HasAnimDictLoaded` →
  `TaskPlayAnim(ped, dict, clip, blendIn, blendOut, duration, flag,
  playbackRate, lockX, lockY, lockZ)`. Flags seen documented:
  1 loop, 2 hold last frame, 4 reposition when finished, 8 not
  interruptable, 16 upper body, 32 secondary/keep control, 128 abort on
  movement, 256 additive, 512 turn off collision, 262144 use kinematic
  physics, 4194304 activate ragdoll on collision. That last flag is
  gold for us: a clip that hands over to ragdoll on contact is the
  canned-to-physics handoff in one bit. Cleanup: `StopAnimTask`,
  `ClearPedTasks`, `ClearPedTasksImmediately`, `RemoveAnimDict`.
  Scenarios: `TaskStartScenarioInPlace`. Movement: `RequestAnimSet`,
  `SetPedMovementClipset`, `ResetPedMovementClipset`.
- **Paired/synchronised scenes:** `NetworkCreateSynchronisedScene`,
  `NetworkAddPedToSynchronisedScene`, `NetworkAddEntityToSynchronisedScene`,
  `NetworkStartSynchronisedScene`, `NetworkStopSynchronisedScene`,
  `GetAnimDuration`, `GetSynchronizedScenePhase` (Cfx forum how-to:
  https://forum.cfx.re/t/how-to-working-with-networked-synchronised-scenes/5146522).
  This is GTA's authored two-body timeline — the thing our dynamic system
  replaces, and the staging reference for how the two halves line up.
- **IK/targeting:** `SetIkTarget` (hash `0xC32779C16FCEECD9`, per-frame,
  head/spine/arm parts), `GetPedBoneIndex`, `GetPedBoneCoords`,
  `GetEntityBoneIndexByName` (`0xFB71170B7E76ACBA`). Bone IDs seen in
  guides: pelvis 11816, head 31086, IK head 12844, right hand 57005,
  left hand 18905, right-hand attach (PH_R_Hand) 28422.
- **Physics/attach:** `AttachEntityToEntity` (bone index + offset +
  rotation), `DetachEntity` (genre-standard, unverified this lane),
  `ApplyForceToEntity` / `SetEntityVelocity` / `GetEntityForwardVector`
  (named in tackle discussions; exact use in ranked repos unverified).

## Decoded GTA V animation / move-data sources (fetch jobs)

No pirated retail dumps, no cracked anything. These are named community
sources and tools; each is a fetch job with a manifest/hash on landing.
Retail animation data itself stays organised by source under
`retail-systems/` per ARCHITECTURE.md.

1. **DurtyFree/gta-v-data-dumps** — https://github.com/DurtyFree/gta-v-data-dumps
   (1,074 stars, `master`, HEAD `b65684e00f689fdec405c5f1055322c802d3c895`,
   pushed 2026-09-17, **no license file** — data reference, cite source,
   do not claim a license). README (seen in search): data current to GTA V
   v3717.0 / Online 1.72; `animDictsCompact.json` = 20,179 animation
   dictionaries / 269,414 animations usable with TASK_PLAY_ANIM;
   movement clipsets file for SET_PED_MOVEMENT_CLIPSET; scenarios file.
   **Fetch job:** pull `animDictsCompact.json` + movement clipsets +
   scenarios, index the combat families (`melee@…`, `anim@gangops@hostage@`,
   paired dicts), land organised with hash.
2. **Pleb Masters: Forge** — https://forge.plebmasters.de/animations/
   (searchable animation browser with renders/hashes/DLC; site claims
   272,597 animation entries indexed Sep 2026 — site claim, unverified).
   Same team as DurtyFree. **Fetch job:** use Forge to identify paired/
   grapple/carry clips visually before pulling names into recipes.
3. **dexyfex/CodeWalker** — https://github.com/dexyfex/CodeWalker
   (803 stars, `master`, HEAD `485d56bec00262ed7fa472261cce7bbc6202b96e`,
   pushed 2025-04-11, **no license file** — tool reference only). RPF
   explorer, ped + animation viewer, YCD inspector, XML export of game
   formats; requires the user's own PC GTA V install. This is the
   top-level decoder route for reading `.ycd` clip dictionaries from
   held game files. GTA5-Mods page: https://www.gta5-mods.com/tools/codewalker-gtav-interactive-3d-map
4. **alloc8or/gta5-nativedb-data** — https://github.com/alloc8or/gta5-nativedb-data
   (278 stars, `master`, HEAD `424fb51b089049a9fbcebcc641500b1d44d255b4`,
   no license file, "strictly for educational purposes" per description).
   Native database behind https://alloc8or.re/gta5/nativedb/ — cross-check
   for native hashes/enums (e.g. eIkPart, ragdoll types).
5. **Animation browsers (visual identification):** fivemad Animation
   Browser https://www.fivemad.com/tools/animations (claims 11,273
   in-game dictionaries / 97,204 clips plus a synchronised-scenes tab —
   site claim) and GTA Explorer / gtax.dev dictionary pages. Use to
   *see* a clip before naming it in a recipe — file-given names only.
6. **OpenIV + Menyoo route (single-player):** custom `.ycd` files install
   into `mods/update/x64/dlcpacks/…/x64/anim/ingame/clip_*.rpf` via
   OpenIV edit mode and play through Menyoo's animation favourites
   (seen in GTA5-Mods install instructions). This is how custom paired
   clips get tested in the retail game; FiveM equivalent is streaming
   the `.ycd` in a resource (rpemotes-reborn pattern, entry 1).
7. **Combat dictionary families already verified by name** (from
   dictionary-browser listings, clip names are file-given):
   `melee@unarmed@streamed_core` (79 clips: `plyr_takedown_front_elbow`,
   `victim_takedown_front_elbow`, `plyr_takedown_rear_lefthook`,
   `hit_heavy_finishing_move`, `ground_attack_0/-90/-180`, `dodge_generic_r`,
   walking/short/long punches by angle), `melee@unarmed@streamed_core_fps`
   (117 clips), `melee@unarmed@streamed_variations`, `melee@unarmed@base`,
   `melee@small_wpn@streamed_core` (`plyr_stealth_kill` /
   `victim_stealth_kill` pair, seen in a knockout script config),
   `anim@gangops@hostage@`, `missfinale_c2mcs_1` + `nm`/`firemans_carry`
   (carry pair), `anim@arena@celeb@flat@paired@no_props@` (piggyback),
   `swimming@first_person@diving`/`dive_run_fwd_-45_loop` (tackle dive).
   Attacker/victim clip pairs with matched durations (e.g. takedown
   elbow 3.23 s both halves) are the exact IK/timing reference the
   dynamic versions must match or beat.

## Combination-map rows (paste-ready for docs/ARCHITECTURE.md)

| Retail/commercial system | What it contributes | Plugs into | Adapter / wiring step |
|---|---|---|---|
| **FiveM paired-animation resources** (rpemotes-reborn shared emotes, qb-hostage, SY_Carry/crx_dragncarry carries) | Two-player staging: request/accept flow, attach bone/offset, attacker/victim clip halves, release exits | GTA mod adapter first; OpenDMS studio for recipe staging data; PhySim grabbing for the honest grip version | Pull shared-emote/carry tables as data (GPL cited, manifest/hash); map each pair to a move recipe entry state + grips; replace hard `AttachEntityToEntity` with grip constraints + contact in Godot, keep attach only in the GTA adapter |
| **FiveM tackle/knockout** (qb-smallresources tackle, vzn-tackle, knockout) | Dive-into-ragdoll timing split, fail/whiff outcomes, KO → down → recovery chain | PhoriaSandbox active ragdoll + shared behaviour model sells; GTA mod adapter | Convert attacker-short/victim-long ragdoll timings into IMPACT/DOWN sell parameters; fail chance becomes balance/grip physics, never a dice roll |
| **FiveM movement clipsets** (crouch-n-prone, qb-smallresources crouch/prone, rpemotes walks) | Stance layer: crouch/prone/crawl/walk styles via `SetPedMovementClipset`, prone entry/exit clips | Godot runtime locomotion (PhySim/Phoria) + GTA mod adapter | Stance state machine feeds balance/foot placement; save/restore walk style around stance changes (known FiveM wart, fixed in ours) |
| **GTA IK native via FiveM** (`SetIkTarget`, fivem-webcam-ik proof) | Per-frame hand/head/spine target driving on top of locomotion | GTA mod adapter directly; OpenDMS/Godot joint-motor IK contract mirrors it | One IK contract everywhere: target point + part + blend in/out, re-set every frame; grip reach and head-grab aim use it, physics decides if the grip holds |
| **ox_target / ox_lib** (targeting + anim-dict streaming) | Bone-level aim resolution (entity+bone+distance+point) and standard dictionary loading | GTA mod adapter (depend, don't copy); Godot raycast-to-grip resolver mirrors the API | Grapple starts from aimed bone; server validates distance/permission before any paired state starts |
| **GTA V animation dictionaries** (DurtyFree dumps, Pleb Masters Forge, CodeWalker YCD reading) | The full move-data index: 20,179 dicts / 269,414 clips, combat families with attacker/victim pairs and matched durations | OpenDMS recipe authoring (timing/IK reference) + retail-systems/ organised by source | Fetch jobs land indexes with manifest/hash; recipes cite file-given dict/clip names only; dynamic version must match the pair's timing/positions, then physics varies it |

## Honest gaps

- No open-source FiveM pro-wrestling resource exists in what was searched
  (3 "wrestling" repos, all arm-wrestling). Grapple/tackle/carry/hostage
  is as close as FiveM gets; the wrestling layer is ours to build.
- Native-level verification inside several small repos is **unverified**
  due to the GitHub API rate limit mid-lane. Every "unverified" above
  needs a code read on the vendor pull before wiring claims are made.
- No-license repos (fivem_anims, DurtyFree dumps, citizenfx/natives,
  CodeWalker, alloc8or) are reference/data sources only. Absence of a
  license is not permission to vendor.
- GPL resources (rpemotes-reborn, qb-smallresources, carries, tackle)
  can only land on the GPL side of the combination (Godot runtime / GTA
  adapter distribution), never copied into MIT OpenDMS/ReEndorphin code.
  ox_lib is LGPL-3.0: depend on it, don't absorb it.
