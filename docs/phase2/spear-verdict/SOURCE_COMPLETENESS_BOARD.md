<!-- Lane F design, phase 2. Coordinator: land as
     docs/SOURCE_COMPLETENESS_BOARD.md in mhvnsnt/M-Endorphin and fold the
     summary table into docs/ROADMAP.md board section. Counts seeded
     2026-12-15 from docs/HELD_MATERIAL_INVENTORY.md + Lane E fetch jobs
     S1-S12 (docs-feedback). Coordinator merges/verifies counts from
     origin/main; seeded numbers marked (record) are not re-verified here. -->

# Source completeness board — 100% of everything from everything

Owner standing direction (2026-12-15 11:22 CST): the source list is
permanent — **WWE 2K, FiveM, GTA 5 (GTA 6 class benchmark), UFC
(UFC 6 class benchmark), Endorphin, Euphoria, Human Fall Flat, Gang
Beasts, MDickie/Wrestling Empire, other top ragdoll-combat/movement
games** — every "pull more" means more from ALL of them until 100% of
everything from everything is in and wired, and the owner never
repeats the titles. This board makes that countable. Fetch jobs
(`FETCH_JOBS.md`, incl. Lane E S1–S12) are how counts move; this file
is where movement is recorded.

## How counting works (binding rules)

1. **Unit = one catalogued item.** Per source, 100% is defined below
   as a denominator of countable items: move guides, behaviours,
   mechanics/systems, bodies/rigs, resources, research notes. An item
   enters the denominator when it is catalogued by name (file-given
   name where a file gives one) in that source's item list. No item,
   no count; no catalogue, no percentage.
2. **Four pipeline columns.** Every item is in exactly one furthest
   state: **held** (in owner repos/machine, verified location) →
   **decoded** (readable data: guide targets, parameters, behaviour
   catalogue entry with triggers/timings) → **wired** (plugged into
   the M-Endorphin runtime/authoring stack and exercised in a run) →
   **video-proven** (visible working in a checked, labelled proof
   video the owner can judge). Columns report cumulative counts at or
   past each stage.
3. **The headline % is video-proven / denominator.** Held-deep-but-
   unwired must read as a low number, because that is the truth the
   owner acts on. Pipeline percentages (held %, decoded %, wired %)
   are shown beside it so progress that is real but unproven is still
   visible — they never substitute for the headline.
4. **Percentages move only on proof**, denominators stated on every
   line, same rule as the ROADMAP board. A count rises on a verified
   file on main, a passing run, or a checked video — never on a plan,
   a download in progress, or a research claim.
5. **Provisional denominators are marked (prov.).** Where a source's
   full catalogue does not exist yet (not held, not catalogued), the
   denominator below is the defined target catalogue shape — the list
   of item families the catalogue job must enumerate — and the first
   fetch job for that source is fixing the real denominator. When the
   catalogue lands, the denominator is replaced by the item count and
   (prov.) comes off; the change is logged, percentages recomputed,
   never quietly edited.
6. **Benchmarks are not sources.** GTA 6 / UFC 6 class is a feel
   benchmark only; their internals are not held, not claimed, not in
   any denominator. The GTA row counts GTA 5/FiveM-ecosystem material;
   the UFC row counts UFC systems from legit sources (held feeders,
   open grappling data, published docs, licence-checked mocap).
7. **Legit routes only** (unchanged): owner's own copies, held
   material, modding-community decoded material/tools, open-source
   resources, published research. No pirated retail dumps, no cracked
   anything. An item that can only be obtained illegitimately is
   recorded as blocked-with-reason and its denominator slot is
   replaced by the legit-route equivalent (research note / own-copy
   extract) by coordinator decision, logged here.
8. **Coordinator merges counts** from origin/main and lane reports;
   lanes propose count changes with evidence links (commit, manifest,
   video path) in AGENT_COMMS.md. This file's seeded counts are
   2026-12-15 honest states, not aspirations.

## Summary board (seeded 2026-12-15)

| Source | Denominator (100% =) | Held | Decoded | Wired | Video-proven | Headline % |
|---|---|---|---|---|---|---|
| WWE 2K | 14,999 move records as guides + 6 system items (rig, ragdoll bodies, arena/ropes/mat, props, paired alignment, contact timing) = 15,005 | 14,999 records + ~32k clips + 5/6 systems (record) | 8,526 named records; alignment/timing/rig decoded (record) | 1,635/14,999 bound in Top Rope (record); 0 wired in M-Endorphin runtime | 0 (spear proof failed arm-IK standard, 11:22 CST) | **0%** |
| FiveM | 15 ranked open resources + owner's match-code resource set (count TBD on recovery) (prov.) | 0/15 cloned; match code on game disk only (record) | 15/15 researched/catalogued (`FIVEM_RESOURCES.md`) | 0 | 0 | **0%** |
| GTA 5 | Behaviour/system catalogue (prov. 12 families, §GTA below) | 0 (no GTA files/natives/anim dicts held) | 0 | 0 | 0 | **0%** |
| UFC | System catalogue (prov. 8 systems, §UFC below) | 0 EA UFC material; feeders held (XXXSL BJJ, 2K grapple clips) | Design-level catalogue in `UFC_LAYER.md` | 0 | 0 | **0%** |
| Endorphin | 95 behaviour files in held Learning Edition 2.7.1 `Resources/Behaviours/` | 95/95 local (record) | 0 (compiled `.nmb`, catalogue job open) | 0 | 0 | **0%** |
| Euphoria | Behaviour catalogue (prov. 9 named in own layer + GTA-side set TBD) | Own `BANNON_EUPHORIA.js`: 4 live + 5 catalogue-only (record) | 4/9 implemented as own code (record) | Partly in Bannon (record); 0 in M-Endorphin | 0 | **0%** |
| Human Fall Flat | System catalogue (prov. 6 systems, §HFF below) | 0 (ownership unconfirmed) | 0 | 0 | 0 | **0%** |
| Gang Beasts | System catalogue (prov. 5 systems) | No held record found; held-check open (S5) | 0 | 0 | 0 | **0%** |
| MDickie / Wrestling Empire | System catalogue (prov. 4 systems) | No held record found; held-check open (S7) | 0 | 0 | 0 | **0%** |
| Other ragdoll games (S8–S12) | 5 research notes (Exanima, Overgrowth, Toribash, Party Animals, Stick Fight) | 0 | 0 | n/a until a note promotes a system into a source row | 0 | **0%** |

Reading the board honestly: the project holds one source deep (WWE
2K) and one behaviour library in hand (Endorphin LE), and has proven
**0% of any source to the current standard in the M-Endorphin
runtime**. That is the starting line the owner set at 11:22 CST, not
a failure to hide: every fetch job S1–S12 and every proof now moves a
named cell in this table.

## Per-source denominator definitions

### WWE 2K — denominator 15,005 (14,999 records + 6 systems)
100% means: every CAMMoveData record (14,999; 8,526 named, 5,596 TBD,
877 empty — record) extracted as a dynamic-move guide (IK targets,
contact points, `J_Opponent` paired alignment where present — 976
moves carry the p-track, 679 offset-baked, 33 neither, record —
timing, phases), plus six system items each wired and proven:
(1) 174-joint rig, (2) character ragdoll bodies/limits/motors
(2K22 stand-in held decoded; 2K26 `new_rig_proto.hkt` in
bakedfile01, fetch job §4), (3) arena/ropes/mat physics,
(4) prop physics/grips, (5) paired-alignment system, (6) contact-
timing system. Held evidence: ~32k converted clips, decoded Havok
sets, CAK toolchain (inventory). Count movement: S1 stiffness pass
moves decoded counts; each move guide wired + shown in a passing
proof video moves video-proven by 1 (spear first, to the
`NEXT_SPEAR_PROOF_SPEC.md` standard — the 11:19 proof does not count,
arm IK failed). TBD/empty records count in the denominator; naming
them (watch + label, owner identifies unknowns) is part of decoded.

### FiveM — denominator 15 + match-code set (prov.)
100% means: the 15 ranked open-source resources in
`FIVEM_RESOURCES.md` each licence-checked, vendored or reimplemented,
their ragdoll/tackle/grab/IK-handoff mechanics wired into the
GTA/FiveM adapter and video-proven, **plus** the owner's own FiveM
match code recovered from the game disk (FETCH_JOBS §1,
preservation-critical), catalogued by resource, and wired the same
way. Denominator finalises when the match code is recovered and
counted. Count movement: S2.

### GTA 5 — denominator prov. 12 behaviour/system families
100% means a catalogued, wired, video-proven set covering:
(1) locomotion/momentum, (2) jump + bail grammar, (3) ragdoll
handoff (task/native timings), (4) brace, (5) head/body protect,
(6) stagger/balance recovery, (7) clutch injured limb,
(8) grab-for-support, (9) get-up, (10) melee hit reactions,
(11) grapple/tackle staging, (12) fall/land/roll. Families are the
catalogue shape from `DYNAMIC_MOVE_LAYER.md` §6.2–6.3; the S3 job
replaces them with the enumerated catalogue (anim-dict families,
native sets, behaviour triggers/timings from legit routes: owner's
own install if owned, FiveM/Cfx.re open ecosystem, published
Euphoria/DMS research). Held now: none of the above as GTA material;
own `BANNON_MOVEMENT.js`/`BANNON_ACTIVERAGDOLL.js` are own code, not
GTA counts. Count movement: S3 (with S2 plumbing).

### UFC — denominator prov. 8 systems
100% means, from `UFC_LAYER.md`: (1) clinch game, (2) takedown
entries vs sprawl/drive, (3) ground position-transition graph
(guard/half/side/mount/back as catalogued nodes), (4) ground-and-
pound, (5) staged submissions, (6) grapple advantage, (7) stamina/
damage movement modulation, (8) hit-reaction/knockdown grading —
each wired into the dynamic layer and video-proven (denial early/
late/completed, chain denied mid-way, gassed vs fresh). Sources:
held XXXSL BJJ + 2K submission/grapple guides first, GrappleMap/
BJJGraph, EA public docs, licence-checked mocap (S4). No EA UFC
retail material held or sought as dumps.

### Endorphin — denominator 95 behaviour files
100% means: every file in the held Learning Edition 2.7.1
`Resources/Behaviours/` (95 files, `.nmb` modules + BehaviourPoses
`.elp`, record) catalogued by file-given name with trigger/timing/
parameter notes, its behaviour reimplemented as an M-Endorphin
behaviour guide, wired, and shown in a checked proof. Export from LE
is disabled and the activation service is gone; LE is the behaviour
reference, OpenDMS/ReEndorphin the runnable/exportable route
(FETCH_JOBS §6). Catalogue job is the first count movement: decoded
rises as files are catalogued, not before. Tackle/grab/fall/get-up
class behaviours catalogue first (they feed the spear proof).

### Euphoria — denominator prov. 9 + GTA-side catalogue TBD
Euphoria-the-system (NaturalMotion DMS in GTA) is tracked separately
from Endorphin-the-tool: same lineage, different held state. 100%
means the behaviour set catalogued from legit sources (published
DMS/Euphoria research, GTA-side observation via S3, held LE
catalogue as cross-reference) and each behaviour wired + proven.
Seeded from own layer (record): live — CatchFall/ArmsBrace, Writhe,
Stagger, HeadDodge (4); catalogue-only — Tackle, FreeFall, Protect,
Shield, Reach (5). Those 9 are the provisional denominator floor;
S3 enumeration replaces/extends it with file-given or
research-given names, logged. Whiff/stumble/brace/grab/recover
(owner, 11:22 CST) map onto this row + GTA row and are proven in the
next spear proof first.

### Human Fall Flat — denominator prov. 6 systems
100% means: (1) two-hand grab constraint, (2) arm reach IK,
(3) grip force/slip/tear under load, (4) climb/positioning states,
(5) soft-body give around grips, (6) throw/lift-by-grips — wired
through the grab layer and video-proven (lift/throw a body by grips
alone). Route: held-check Steam ownership first (S6/FETCH_JOBS §3);
own-copy extract if owned, owner purchase decision if not, interim
grab layer from OpenDMS mutual grabs + held `J_Opponent` anchors
(counts as wired only when proven; source attribution stays honest).

### Gang Beasts — denominator prov. 5 systems
100% means: (1) floppy active-ragdoll middle state, (2) grip
strength vs load, (3) knockout limp, (4) wake stiffness ramp,
(5) punch/headbutt drive — catalogued from own copy if owned
(held-check first, S5) or published dev/research material labelled
as research, wired, video-proven.

### MDickie / Wrestling Empire — denominator prov. 4 systems
100% means: (1) contact+leverage grappling, (2) holds/throws with
minimal authored staging, (3) loose-limbed struggle, (4) ragdoll
falls/sells — same held-check-first route (S7; owner flagged
"maybe", confirm before any purchase).

### Other top ragdoll-combat/movement games — denominator 5 notes
Exanima (S8), Overgrowth (S9), Toribash (S10), Party Animals (S11),
Stick Fight (S12): 100% means one landed spectrum/behaviour note
each (where stiff, where it gives, where it lets go, what flips it,
timings observed), research-labelled. If a note promotes a system
worth wiring, that game graduates to its own source row with a
defined denominator — the standing list grows by evidence, never by
agent enthusiasm. Tekken material is held deep (inventory) but is
not on the owner's standing list; it stays a secondary reference
until the owner puts it on the list.

## How this folds into ROADMAP / FETCH_JOBS

- **ROADMAP board:** add one row per source above (headline % +
  pipeline counts) under the existing board; overall % stays computed
  from stated denominators and is reported beside, never instead of,
  the per-source rows. "Retail/commercial systems wired in 0/4" is
  superseded by these rows once coordinator merges (the 4 becomes
  the 10 standing sources).
- **FETCH_JOBS:** every job S1–S12 (and §§1–9) names the board cells
  it moves (source, column, expected item count). A job with no cell
  to move is not a fetch job; a cell with no job is a gap to name.
- **Proofs:** every proof spec names the items it will move to
  video-proven if it passes (next spear proof: WWE 2K spear guide
  +1, Euphoria/GTA whiff-stumble-brace-grab-recover behaviours as
  catalogued, stiffness system per §3A). Failed proofs move nothing
  and say why — the 11:22 arm-IK verdict is the model.

## Ranked count-moving steps (from seeded state)

1. **Spear guide extraction from held 2K bank + next spear proof**
   (WWE decoded→wired→proven +1, Euphoria/GTA behaviour cells) —
   answers the owner's named defect with real data; first non-zero
   headline anywhere.
2. **S1 WWE stiffness pass** (held data, no fetch) — decoded counts
   and §3A.3 source numbers.
3. **Endorphin LE behaviour catalogue** (95 files, held) — decoded
   column for the behaviour layer the owner says is missing.
4. **S2 FiveM disk recovery + ranked resources** — preservation +
   adapter plumbing; finalises FiveM denominator.
5. **S3 GTA/Euphoria reference + S4 UFC held/open systems** — fixes
   GTA/UFC denominators, starts decoded counts.
6. **S5/S6/S7 held-checks** (Gang Beasts / HFF / MDickie) — one
   session, converts three unknown rows into known routes.
7. **S8–S12 research notes** in rank order — cheapest denominator
   to close, feeds spectrum tuning.
