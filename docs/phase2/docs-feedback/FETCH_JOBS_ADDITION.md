<!-- Ready to append to docs/FETCH_JOBS.md in mhvnsnt/M-Endorphin.
     Append as-is. Supersedes nothing above; re-ranks source expansion
     per owner feedback 2026-12-15 11:19 CST. -->

## Source expansion — stiffness spectrum (owner, 2026-12-15 11:19 CST)

Owner direction, in substance: pretty close on the spear proof, but
more mechanics, systems and physics are needed from **WWE 2K, FiveM,
GTA 5, UFC 6 mainly**, and other ragdoll-combat / ragdoll-movement
games — stiff-and-dynamic and ragdoll-and-dynamic sliding, visible in
those games' code when pulled in decoded/decrypted/extracted and wired
up, and in the **Human Fall Flat** code, the **Gang Beasts** code, and
maybe **MDickie** too.

Rules unchanged and binding on every job below: held material first
(search owner repos/workspace records before fetching); legit source
routes only — owner's own copies, held material, modding-community
decoded material/tools, open-source resources/reimplementations,
published research/design docs; **no pirated retail dumps, no cracked
anything, no key/dongle bypass**. GTA 6 / UFC 6 class is a feel
benchmark only — their internals are not held, not claimed, not sought.
Each job states what it contributes to the **stiffness spectrum**
(DYNAMIC_MOVE_LAYER §3A: stiff-authored ↔ dynamic-active ↔ ragdoll).

### Held / not-held evidence as of 2026-12-15 (checked records)

- **WWE 2K: HELD DEEP.** 14,999 CAMMoveData records (8,526 named),
  ~32k converted clips, exact `J_Opponent` paired alignment (976
  moves), decoded 174-joint rig, decoded Havok ring/rope/mat/prop and
  2K22 character ragdoll (22 bodies, 21 joints, motor max force 100,
  tau 0.8); 2K26 ragdoll body file + body-type skeletons +
  MirrorMoves only in bakedfile01 on Oracle (access-blocked).
  Source: `docs/HELD_MATERIAL_INVENTORY.md`.
- **FiveM: NOT RECOVERED.** No FiveM/GTA/CFX repo among 198 owner
  repos, no local FiveM dir; owner's 60%-rated FiveM match code only
  on the game disk (Dec 7 audit, record). 15 open-source FiveM
  resources ranked in `docs/FIVEM_RESOURCES.md` (research only,
  nothing cloned/run yet).
- **GTA 5 / Euphoria: NOT HELD.** No GTA game files, natives or anim
  dictionaries in repos/local dirs; held instead: own
  `BANNON_MOVEMENT.js` / `BANNON_ACTIVERAGDOLL.js` /
  `BANNON_EUPHORIA.js`, and real Endorphin Learning Edition 2.7.1
  behaviours locally (export disabled). Source: inventory.
- **UFC-class: NOT HELD.** No EA UFC retail material (no UFC/MMA repo
  among 198, no EA UFC files); held feeders: XXXSL BJJ mode + 2K
  submission/grapple clips. Source: `docs/UFC_LAYER.md` §1.
- **Human Fall Flat: NOT HELD.** No repo, no local dir, no files
  found. Ownership unconfirmed (owner Steam list repo
  `mhvnsnt/steam-games-list`, 88 owned games, contents not re-read in
  the inventory lane due to API rate limit). Source: inventory +
  FETCH_JOBS §3.
- **Gang Beasts: NO HELD RECORD FOUND in checked records.** Not named
  in `HELD_MATERIAL_INVENTORY.md`, no local workspace dir, no mention
  in M-Endorphin docs before this addition. That is absence of a
  record, not proof of non-ownership: first step of its job is the
  held-check (Steam list + repo search) before any fetch.
- **MDickie / Wrestling Empire: NO HELD RECORD FOUND in checked
  records.** Same evidence scope as Gang Beasts: not in the inventory,
  no local dir, no prior doc mention. Owner said "maybe MDickie does
  something like it too" — held-check first, then research.

### Ranked jobs — main four first

**S1. WWE 2K stiffness data pass (held material; do first, no fetch).**
- Route: held material only — move bank, clips, `J_Opponent`/contact
  timing, decoded Havok ragdoll (2K22 stand-in until Oracle
  bakedfile01 lands, FETCH_JOBS §4).
- Work: extract per-move phase baselines for the stiffness spectrum
  from real clips (where the paired staging is rigid, where sells
  loosen, where ragdoll takes over — sell/impact frames from contact
  timing); seed §3A.3 ranges with decoded motor/limit numbers;
  side-by-side check against source clips, recorded.
- Contributes: the stiff-authored end + ragdoll body numbers, from
  real mocap data. No hand-tooled targeting.

**S2. FiveM recovery + ranked resources pull.**
- Route: (a) owner's own game disk — recover the FiveM match code
  into repo with manifest/hashes (FETCH_JOBS §1, preservation-
  critical since Dec 7); (b) open-source resources ranked in
  `FIVEM_RESOURCES.md`, licences checked before vendoring (GPL stays
  GPL); (c) FiveM/Cfx.re docs + native reference (docs.fivem.net).
- Work: inventory natives/anim-dict calls for ragdoll handoff
  (`SET_PED_RAGDOLL_*` family), tackle→ragdoll, knockout→ragdoll,
  paired holds/carries, `SetIkTarget`; record state-handoff timings
  as spectrum transition references.
- Contributes: dynamic-active ↔ ragdoll handoff plumbing + interrupt
  staging in the GTA/FiveM adapter.

**S3. GTA 5 / Euphoria behaviour reference.**
- Route: owner's own GTA V install if owned (OpenIV/CodeWalker on his
  own files — standard decoders); FiveM/Cfx.re open ecosystem
  (citizenfx/fivem, anim-dictionary databases e.g. DurtyFree
  gta-v-data-dumps); published Euphoria/Dynamic Motion Synthesis
  research + held Endorphin LE behaviour catalogue as the behaviour
  reference. No retail dump pull.
- Work: catalogue bail state machine, brace/protect/stagger/get-up
  triggers and timings, melee/grapple/fall anim-dict families as
  guide-extraction index; map each behaviour to its spectrum region
  and driver (impact/grab/input).
- Contributes: the ragdoll-end behaviour layer + bail grammar +
  impact-driven stiffness drops.

**S4. UFC-class systems (benchmark feel; systems from legit sources).**
- Route: `UFC_LAYER.md` fetch jobs — XXXSL BJJ mode (held) + 2K
  submission/grapple guides (held) first; GrappleMap/BJJGraph open
  grappling data; EA public controls/design documentation;
  licence-checked mocap. No EA UFC retail files, no dumps.
- Work: clinch/position-graph node stiffness, denial/reversal window
  timings, hit-reaction grading, stamina/damage ceilings mapped onto
  §3A.2–3A.3 parameters.
- Contributes: stiff transitions + dynamic hit reactions +
  fatigue/damage spectrum ceilings.

### Then: Gang Beasts, Human Fall Flat, MDickie

**S5. Gang Beasts — floppy active ragdoll, grip strength, knockout.**
- Held-check first: `mhvnsnt/steam-games-list` + owner repo search
  for Gang Beasts; state result on record either way.
- Route if owned: owner's own install, Unity asset tools
  (AssetStudio/AssetRipper, dnSpyEx/ILSpy for managed code of his own
  copy) — character prefab, joint/motor setup, grip and knockout
  logic. If not owned: purchase decision is the owner's; meanwhile
  published dev talks/postmortems + observable-behaviour research
  only, labelled as research, never claimed as code.
- Contributes: dynamic-active as a home state, grip-strength vs.
  load, knockout limp → wake stiffness ramp timing (§3A.1 recovery).

**S6. Human Fall Flat — soft-body grab stiffness.**
- Held-check first: Steam list ownership (FETCH_JOBS §3); currently
  not held per inventory.
- Route if owned: owner's own copy via AssetRipper/dnSpyEx —
  character prefab, arm/grab IK, physics materials, grip force/slip
  values. If not owned: owner purchase decision; interim grab layer
  from OpenDMS mutual grabs + held 2K `J_Opponent` anchors.
  BepInEx modding community + Steam Workshop as modding-community
  reference.
- Contributes: grip-formed stiffening, load-based slip/tear,
  two-hand positioning stiffness (§3A.2 grabs driver).

**S7. MDickie / Wrestling Empire — simple physics grappling.**
- Held-check first: Steam list + repo search (no held record found,
  see evidence above); owner flagged this as "maybe" — confirm
  ownership/interest before any purchase.
- Route if owned/obtained legitimately: owner's own copy, standard
  Unity tools as S5/S6; else published material/research only.
- Contributes: low-stiffness grapple reference — holds/throws reading
  as wrestling from contact + leverage with minimal authored staging;
  sanity floor for how loose dynamic-active can go before a move
  stops reading.

### Then: research-ranked ragdoll-combat / movement references

Ranked by spectrum value, research/open routes only unless the owner
already owns a copy (held-check applies to each; no dumps, no cracks):

| Rank | Reference | Spectrum contribution | Legit route |
|---|---|---|---|
| S8 | **Exanima** | Physics-driven melee: weapon/body momentum, balance loss, stagger-to-fall grading | Published dev material/research; owner's own copy if owned |
| S9 | **Overgrowth** | Active-ragdoll combat: authored strikes blending into ragdoll reactions, recovery | Open-source/modding community material + published dev blog research (Wolfire's public tech writing) |
| S10 | **Toribash** | Per-joint stiffness as direct control (contract/relax/hold states per joint) — the spectrum made literal | Published research/community material; free-to-play client if owner chooses |
| S11 | **Party Animals** | Gang Beasts-lineage floppy brawling: grip, knockout, wake ramps at party scale | Research/observable behaviour; owner's own copy if owned |
| S12 | **Stick Fight: The Game** | Minimal active ragdoll + weapon recoil: stiffness contrast on a stick body | Research; owner's own copy if owned |

Each S8–S12 job delivers a short spectrum note (where it is stiff,
where it gives, where it lets go, what flips it, timings observed)
landed in repo — research notes, clearly labelled, never presented as
decoded retail code.

### Priority order (this expansion)

1. S1 WWE 2K stiffness pass (held, unblocks tuning numbers now).
2. S2 FiveM disk recovery + ranked resources (preservation + plumbing).
3. S3 GTA 5/Euphoria reference (bail + behaviours).
4. S4 UFC-class systems from held/open sources.
5. S5 Gang Beasts held-check → own-copy extract or research.
6. S6 Human Fall Flat held-check → own-copy extract or interim grab layer.
7. S7 MDickie/Wrestling Empire held-check → confirm, then extract/research.
8. S8–S12 research notes in rank order.

Nothing above waits on a purchase or an unheld game to start: S1, S2
(disk + open resources), S4 (held feeders) and every held-check can
run immediately, in parallel, and land same session with manifests/
hashes where files land.
