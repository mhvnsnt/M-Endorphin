<!-- Lane J, phase 2 arena. Coordinator: land as docs/ARENA_SYSTEM.md
     in mhvnsnt/M-Endorphin, cross-reference MOVE_CREATION_SYSTEM,
     ROPE_ZONING_SYSTEMS (Lane G), REACTION_SYSTEM (Lane I),
     SOURCE_COMPLETENESS_BOARD (Lane F). -->

# Arena System — create-an-arena, arena physics, props as platforms

Date: 2026-12-15 (owner expansion 11:29 CST, Lane J)

The arena is not a backdrop. It is a build track: parts you assemble
into arenas, and every part a physics object a body can climb,
stand on, break, throw, spring off and be thrown through. Set up
anything, Endorphin-style; physics decides whether the spot works.
A setup landing exactly as planned is the rare Rube Goldberg miracle
(11:26 standard), never the default.

Status tags (project standard): **[HELD]** documented from held data,
**[EXTRACT]** in held material, not yet extracted per item,
**[FETCH]** named fetch job, **[TUNE]** proposed value, not retail
data, never quoted as such.

Order of work (owner, 11:29 CST): bases 100% first, base-exact —
the held 2K arena/rope/mat/prop data below is the base — then
beyond-base additions (six-sided switch, prop-as-platform entries,
chair-to-springboard chains) labelled as such with their own board
rows. Beyond-base never inflates base percentages.

## 1. Held material, exact (base layer)

From docs/HELD_MATERIAL_INVENTORY.md (Lane E) and Lane G
ROPE_ZONING_SYSTEMS.md §1. Decoded Havok: 170 2K26 `.hkt` files
(SDK 20250100) → `havok_170_files_physics.json`, Bannon-game
`top-rope/docs/decoded/2k-physics/` (+ 443 2K22 files; crosswalk
CSVs in `~/workspace/top-rope-crosswalks/`).

| Item | Held value [HELD] |
|---|---|
| Ring mat | 50 kg slider, ±0.08 m travel, friction 1.75 |
| Ring posts | ±2.118 m |
| Ring layout | 12 ropes / 12 turnbuckles |
| Rope collision capsule | r = 0.099 m × 5.8 m, friction 0, restitution 0.3984 (2K22 `ring_break` value) |
| Rope rig (2K26) | 25 bones, 0.208 m apart |
| Rope heights | 0.4531 / 0.9031 / 1.3531 m (bottom / middle / top) |
| Broken-rope droop | Measured in decoded set |
| Props | 859 props catalogued; 86 exact Havok-mapped, 773 unmapped |
| PropConfigs | 69, with grip/hit slots |
| Break settings | 749 records / 259 props; damage presets held |
| Arena model | `arena2k26.glb` 14 MB in old Bannon; missing in Bannon-game (404 → procedural fallback, root cause on record; sync job exists) |

**Not held, stated plainly:** rope stiffness / damping / tension are
not in any held data file (searched; list in
`rope_physics_summary.json`) — compiled-code behaviour in retail.
BANNON measured stand-in kit: 17-node chains, 0.056 m sag, 0.2 m bow
[TUNE starting values]. Apron exact dimensions: from held arena GLB
at sync/extraction, not guessed. Per-prop break thresholds: break
settings records are held [EXTRACT per prop], threshold semantics
unproven until decoded — every threshold number in this doc is
[TUNE] until that extraction lands.

## 2. Create-an-arena parts catalogue (design)

Every part is one catalogue entry with the same schema, so the
builder, the physics spawner, the AI setup planner and the board
all read one source of truth:

```
part_id            file-given name where a source gives one, else
                   descriptive id + source tag; never invented
                   retail names
category           ring | rope-set | post/turnbuckle | apron |
                   ramp/stage | barricade | table | ladder |
                   chair | weapon | steps | scaffold/platform |
                   crowd-prop | lighting/truss | other-prop
source             [HELD] 2K prop/arena data | [EXTRACT] held,
                   unmapped | [FETCH] named job | beyond-base own
geometry           mesh ref, dimensions (m), mass (kg), centre of mass
collision          shapes (box/capsule/compound), friction,
                   restitution — held Havok values where mapped
                   (86/859), [TUNE] flagged where not
articulation       none | hinge (chair fold, ladder A-frame) |
                   chain (ropes) | breakable (fracture joints)
grip_slots         from PropConfigs where held (69): hand anchors,
                   hit slots; else [EXTRACT]/[TUNE] labelled
platform           standable surfaces: height, area, support polygon,
                   load limit before tip/slide/break [TUNE]
break              breakable y/n, threshold, debris parts, post-break
                   state (splintered table halves stay physical)
states             set-up / knocked-down / folded / broken / carried
zoning_tags        zones this part creates or modifies (Lane G §5:
                   centre, ropes, apron, corner, outside/floor,
                   elevated, prop-platform)
```

Catalogue denominator: the 859 held props are the base catalogue
seed (86 exact-mapped first), plus arena structural parts (ring,
posts, ropes, apron, ramp, barricade) from held arena data. A part
counts decoded when its schema row is filled from held/extracted
data; wired when it spawns and behaves in a run; video-proven when
seen behaving in a checked proof. [TUNE]-only rows are catalogued
but never count as decoded retail data.

Categories the owner named, minimum catalogue coverage: ring
(four-sided base + six-sided beyond-base), rope sets, turnbuckles/
posts, tables, ladders, chairs, weapons, plus apron, ramp/stage,
barricades, steps, platforms/scaffold. "Set up anything" means the
catalogue is open: any part with a schema row can be placed, stacked
and combined; no whitelist of allowed spots.

## 3. Arena builder

- **Placement:** grid + free placement, snap to ring geometry
  (posts at ±2.118 m [HELD] four-sided; §5 six-sided), stack/bridge
  validation by physics preview (does it stand? load test in sim,
  not a scripted yes).
- **Presets:** retail-style arenas from held arena data first
  (base-exact), then owner/custom presets; every preset is a parts
  list + transforms, saved/loaded/shared as data.
- **Live edit / setup mode:** parts can be set up, moved, knocked
  down mid-match by bodies (chair unfolded by hand, table dragged,
  ladder bridged between apron and barricade) — the builder and the
  match use the same part/state system; no separate "editor physics".
- **Validation:** spawn overlap, unsupported stack, rope-span check;
  failures shown plainly, never silently auto-fixed into a different
  arena.
- **Proof:** build an arena from parts on video, then wrestle in it;
  parts behave identically in builder preview and match.

## 4. Physics per prop

Common rules: real mass/friction/restitution from held data where
mapped; bodies and props exchange impulses both ways (a thrown chair
knocks a man down; a falling man knocks the chair over); stiffness
spectrum applies at contact (body stiffens to brace on a platform,
goes ragdoll through a breaking table); reactions computed live
(Lane I), never a canned "table break sell".

### 4.1 Ropes — climbable, springboard, breakable
Chain model per Lane G §2–3: nodes (17/rope [TUNE] start, 25-bone
rig visual [HELD]), capsule r=0.099 m friction 0 restitution 0.3984
[HELD], heights 0.4531/0.9031/1.3531 m [HELD], sag 0.056 m / bow
0.2 m [TUNE]. Arena additions:
- **Climbing ropes:** hand grips on chain nodes (grip constraint,
  slip under load [TUNE]), feet on lower rope, climb to top rope /
  turnbuckle perch; rope deflects under climber weight, opponent
  shaking the rope breaks grip/plant (Lane G rope shake).
- **Rope break:** node force past threshold [TUNE] → break, measured
  droop state [HELD], zoning changes that side until reset.
- Irish whip rebound, lean/drape, springboard launch: Lane G §2–3,
  unchanged; arena system owns the part/state, Lane G owns timing.

### 4.2 Turnbuckles / posts
Post bodies at ±2.118 m [HELD] four-sided (six posts six-sided, §5);
pads as soft contact (restitution/friction [EXTRACT] from Havok set,
[TUNE] until then); turnbuckle physics: rope anchor compliance
(chain endpoint spring [TUNE] — retail tension not held), pad
detachable as prop (grab/throw) beyond-base, corner perch platform
(top rope at anchor, chain stiffer near anchor — solver gives this),
post climb to perch, head-into-post impact reaction via Lane I.

### 4.3 Weapons
From held props/PropConfigs first (grip/hit slots, 69 configs
[HELD]): grab by grip slot (one/two hand, HFF grab layer), swing
with real mass/inertia (heavy weapon slows the swing, follow-through
carries the body), throw (tumbling rigid body, bounce/slide),
impact = contact point/force into reaction system, bend/break where
break settings say so [EXTRACT], dropped weapon stays live on the
mat (trip hazard, step-on roll/slide). No canned weapon-hit clip;
the swing guide IK comes from held weapon-move data where it exists
[EXTRACT], else fetch job — never hand-tooled (10:19 standard).

### 4.4 Breakable tables
Rigid body + fracture joints: standable platform (load limit
[TUNE] until break-settings extraction), set up / fold / lean /
bridge states, break threshold = impact energy + load distribution
[TUNE: starting band to be replaced by decoded 749-record break
settings semantics], break produces physical halves/debris that
stay in the sim (landing on debris differs from landing on mat),
partial break (one leg joint fails, table tilts/slides instead of
splitting) when load is off-centre. Body through table: stiffness
drops through break, brace/protect behaviours on debris landing.

### 4.5 Ladders — climbable
A-frame hinge articulation, rung grips + foot plants (climb states:
hands on rails/rungs, feet on rungs, body weight shifts ladder
balance), tip-over when centre of mass passes support polygon
(climber can ride it down, jump off, or be pushed), bridge mode
(flat across apron/barricade/table = platform), ladder as weapon
(carry/swing/throw by grip slots), two climbers = combined load and
opposing shifts. Heights catalogue per part; no teleport-to-top.

### 4.6 Chairs — set up, knock down, step up
Hinge-fold articulation: folded (carry/weapon), set-up (unfold by
hand interaction or placed), knocked-down (any impulse past tip
threshold; stays down, can be re-set-up), seat = platform (support
polygon, load/tip limits [TUNE]), chair shot = weapon rules §4.3,
chair trapped on limb/head = constraint + struggle behaviours
(beyond-base, labelled). Step-up entry §6.

### 4.7 Mat, apron, floor, barricade, ramp, steps
Mat 50 kg slider ±0.08 m friction 1.75 [HELD] — landing energy
absorbed over travel, bodies bounce/roll honestly; apron narrow
balance zone (Lane G §4, dimensions [EXTRACT] from arena GLB);
floor harder surface (surface table), barricade climbable/vaultable
platform + crowd boundary, ramp slope locomotion + rolling props/
bodies, steel steps heavy prop (drag/climb/throw-with-effort).
Each surface feeds reaction/landing grading; none is a trigger box.

## 5. Six-sided ⇄ four-sided ring switch

Beyond-base (retail base is four-sided; six-sided is the owner's
addition — labelled, own board row).

- **Geometry:** four-sided: posts ±2.118 m [HELD], side span from
  rope capsule 5.8 m [HELD]. Six-sided: regular hexagon, six posts;
  two sizing options to prototype and owner-judge on video:
  (a) same post radius as four-sided corner distance, shorter sides;
  (b) same side span 5.8 m, larger ring. [TUNE/design choice, not
  retail data.] Apron follows ring outline; mat slider model
  unchanged, travel/friction [HELD] values carried over.
- **Rope layout:** 3 heights unchanged (0.4531/0.9031/1.3531 m
  [HELD]); four-sided 12 ropes/12 turnbuckles [HELD] → six-sided
  18 ropes/18 turnbuckles, one span per side per height, chain
  model identical per span (shorter spans = stiffer feel from the
  solver, honest consequence, tuned via [TUNE] stiffness per span
  length if owner wants matched rebound).
- **Zoning:** Lane G zones recomputed from geometry: six corners,
  corner angle wider (120° vs 90°) changes corner-trap advantage,
  whip rebound angles multiply (defender can rebound off angled
  side into new lines) — zoning layer reads geometry, no special
  cases. Move guides unchanged; alignment windows adapt through
  anchors.
- **Switch:** builder/match setup toggle; parts placed relative to
  ring re-validate (apron props, bridged ladders) and failures are
  shown, not silently moved.
- **Proof:** same whip-rebound-clothesline and springboard in both
  rings on video, differences labelled.

## 6. Prop-as-platform move entries

The owner's examples, as systems (not scripted spots):

1. **Chair step-up dive:** run at set-up chair → foot plant on seat
   (platform check: support polygon + load; chair may slide/tip if
   plant is off-centre or speed too high — honest failure) → step-up
   preserves run momentum (no speed reset) → jump/dive entry into
   destination move guide (clothesline, rana, Swanton-class bail)
   with entry height/speed from actual physics. Miss the seat =
   stumble/whiff behaviours, chair knocked down.
2. **Chair-to-springboard:** step up on chair → jump to rope foot
   plant (Lane G §3 plant rules on moving chain) → load + launch
   timing → destination guide. Extra height/energy from chair is
   real; mistimed plant slips to apron/floor.
3. **Generalised:** table/ladder/barricade/steps/apron/post as
   launch platforms; ladder-top dive; table-bridge springboard;
   weapon-assisted entries (chair in hand through a dive). Any
   platform + any aerial guide = entry exists if geometry/momentum
   allow; zoning layer (Lane G §5) declares availability live,
   degraded at window edge, never teleport into alignment.
4. **Setup interplay:** defender placed on table / draped on ropes /
   seated on chair changes catch targets through body-relative
   anchors; attacker entry from platform vs defender state is the
   spot; third party can knock the chair/table/ladder mid-entry —
   interrupt at any phase, bodies keep momentum.

Proof per entry: clean, degraded (off-centre plant, chair slides),
failed (tip/whiff), interrupted (prop knocked away) — video,
labelled drivers, owner-judged.

## 7. Fetch / extraction jobs (ranked)

Held first; legit routes only (owner's copies, held decoded data,
modding-community material/tools, open sources). Each job names the
board cells it moves (§8).

1. **A1 — Arena GLB sync + apron/structural dimensions [EXTRACT].**
   `arena2k26.glb` (14 MB, old Bannon) into wired home; extract
   apron/ramp/barricade/steps dimensions. Moves: structural parts
   decoded. (Also kills the known 404→procedural fallback.)
2. **A2 — Prop Havok mapping completion [EXTRACT].** 773 unmapped
   props → mapped or explicitly [TUNE]-flagged, priority: chairs,
   tables, ladders, weapons. Moves: catalogue decoded.
3. **A3 — Break-settings semantics [EXTRACT].** Decode 749 records /
   259 props: threshold units, debris, damage presets → replace
   every [TUNE] break threshold. Moves: tables/weapons decoded.
4. **A4 — PropConfig grip/hit completion [EXTRACT].** 69 configs →
   per-weapon/chair/ladder grip slots in catalogue schema.
5. **A5 — Rope tension/stiffness extraction** (Lane G R1): compiled-
   code behaviour, modding-community research + measured matching;
   until then [TUNE] labelled. Moves: ropes decoded.
6. **A6 — Create-an-arena retail data [FETCH/EXTRACT].** 2K create-
   an-arena parts/presets from held CAK material first (Oracle/
   WWE-2k-repo), then modding sources. Moves: builder base catalogue.
7. **A7 — Six-sided reference [FETCH, research].** Published
   six-sided ring dimensions/geometry (TNA-class) as research note;
   design choice §5 owner-judged. Beyond-base row only.
8. **A8 — Weapon/table/ladder move guides [EXTRACT].** Held bank
   weapon/prop moves → IK guides (no hand-tooled swings).
9. **A9 — Standing-source arena material [FETCH].** FiveM/GTA
   prop-physics resources, HFF/Gang Beasts prop interaction,
   MDickie/Wrestling Empire arena/weapon systems — per source
   completeness board, held-check first.

## 8. Board rows (denominators stated, seeded 2026-12-15)

Pipeline per Lane F rules: held → decoded → wired → video-proven;
headline % = video-proven / denominator. All rows seed 0%
video-proven; documents move nothing.

| Row | Denominator (100% =) | Held | Decoded | Wired | Video-proven |
|---|---|---|---|---|---|
| Arena structural parts (ring/posts/ropes/apron/ramp/barricade/steps) | 7 part families | 7 (Havok + GLB, record) | 4 (ring/posts/ropes/mat values exact; apron/ramp/barricade dims pending A1) | 0 | 0 |
| Rope system (climb/springboard/rebound/break) | 4 behaviours | data held (§1) | 0 (tension [TUNE], A5) | 0 | 0 |
| Prop catalogue | 859 props | 859 | 86 exact Havok-mapped | 0 | 0 |
| PropConfigs grip/hit | 69 configs | 69 | 0 in schema (A4) | 0 | 0 |
| Breakable props | 259 props w/ break records | 259 (749 records) | 0 semantics (A3) | 0 | 0 |
| Named prop systems (table/ladder/chair/weapon/turnbuckle) | 5 systems | parts held | 0 | 0 | 0 |
| Create-an-arena builder | 1 builder + preset set (prov.) | 0 | design only | 0 | 0 |
| Six-sided ring (beyond-base) | 1 switch + geometry/rope/zoning | n/a | design only | 0 | 0 |
| Prop-as-platform entries | prov. 6 entries (chair dive, chair→springboard, table, ladder, barricade, post) | 0 | design only | 0 | 0 |

Provisional denominators marked (prov.) finalise when catalogue/
preset counts land; changes logged, percentages recomputed, never
quietly edited (Lane F rule 5).

## 9. Proof specs (video, checked by eye, conditions stated)

1. Chair: set up → knock down → re-set-up → step-up dive clean /
   chair slides / chair tips (3 runs, labelled).
2. Chair-to-springboard: clean launch; mistimed plant slip.
3. Table: stand on it, dive through it (break), off-centre partial
   break; debris landing.
4. Ladder: climb, tip ride-down, bridge platform, two-climber load.
5. Weapon: grab, swing connect/whiff, throw, bend/break, dropped-
   weapon trip.
6. Ropes: climb to top, perch, rope shake breaks plant, rope break
   droop + zoning change.
7. Six vs four: same whip/springboard both rings, differences
   labelled.
8. Builder: assemble arena from parts, wrestle in it, mid-match
   setup change (table dragged, ladder bridged) used in a spot.
