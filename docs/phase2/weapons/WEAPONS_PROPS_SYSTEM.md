<!-- Lane K, phase 2 weapons/props. Coordinator: land as
     docs/WEAPONS_PROPS_SYSTEM.md in mhvnsnt/M-Endorphin,
     cross-reference ARENA_SYSTEM (Lane J) §4.3-4.6/§6/§8,
     REACTION_SYSTEM (Lane I), MOVE_IK_CATALOGUE / ROPE_ZONING
     (Lane G), SOURCE_COMPLETENESS_BOARD (Lane F). -->

# Weapons / Props System — state machines, break, fire, ladder climb, chair setup

Date: 2026-12-15 (owner detail 11:44 CST, Lane K)

Detail track under Lane J `ARENA_SYSTEM.md` §4.3–4.6. The owner's
list, as systems: how tables break; all weapons from WWE 2K; ladder
climbing and jumping off ladders; setting up tables, knocking them
down, breaking them, setting them on fire; how chairs sit up and
get knocked down — including chair setup, which the source game
does not allow and we build anyway (beyond-base, §7).

Every weapon/prop is a real physics object with a state machine.
No canned weapon-hit clip, no trigger-box table, no teleport to
ladder top. A setup landing exactly as planned is the rare Rube
Goldberg miracle (11:26 standard); physics decides the rest.

Status tags (project standard): **[HELD]** documented from held
data, **[EXTRACT]** in held material, not yet extracted per item,
**[FETCH]** named fetch job, **[TUNE]** proposed value, not retail
data, never quoted as such. File-given names only; unknown stays
unknown (hash/id only); missing = fetch job.

Order of work (owner, 11:29 CST): bases 100% first, base-exact —
held 2K prop/weapon data below is the base — then beyond-base
additions (chair setup §7, table fire §5.4 until a source lands,
prop-as-platform chains) labelled as such with their own board
rows. Beyond-base never inflates base percentages.

## 1. Held material, exact (base layer)

From `docs/HELD_MATERIAL_INVENTORY.md` (Lane E), Lane J
ARENA_SYSTEM §1, and the held crosswalk
`~/workspace/top-rope-crosswalks/prop_to_physics_body.csv`
(859 rows, read this round):

| Item | Held value [HELD] |
|---|---|
| Props catalogued | 859; 86 exact Havok-mapped, 773 unmapped |
| Weapons list | 59 entries (`in_weapons_59`, `K2K_*` ids); 57/59 exact Havok-mapped |
| Weapons unmapped | 2: `0003_Ringbell` (K2K_RING_BELL), `0072_Knuckle_duster` (K2K_BRASS_KNUCKLES) |
| PropConfigs | 69, with grip/hit slots |
| Break settings | 749 records / 259 props; damage presets held |
| Decoded Havok | 170 2K26 `.hkt` (SDK 20250100) → `havok_170_files_physics.json`, Bannon-game `top-rope/docs/decoded/2k-physics/` |
| Thumbtacks | `9426_Thumbtack` (K2K_THUMBTACK, 1 body), `9431_Thumbtacks_Pouch` (K2K_THUMBTACKS_POUCH, 2 bodies) — in the 59, mapped |
| Fire props (name only) | `0139_Fire_Extinguisher`, `3003_Seth_Rollins_Flamethrower`, `4003_Torch`, `6011_Fire_Stick` — in the 859, NOT in weapons 59, NOT Havok-mapped |

**Not held, stated plainly:** per-prop break-threshold semantics
(749 records held, units/meaning unproven until decode — job W2);
per-weapon mass/friction values in schema form (in decoded Havok
JSON for the 86 mapped, [EXTRACT] per prop — job W1); any held
flaming-table prop or table-fire state (searched the 859 by name
this round; fire props above are the whole fire list); chair
setup behaviour (does not exist in the source game per owner —
beyond-base design §7, no retail data claimed). Every number in
this doc not in the table above or §2 is [TUNE].

## 2. Weapon list — held 2K prop data first

The 59, file-given prop name + `K2K_*` id + held physics-body
count (crosswalk, exact). Body count is the fracture/debris seed:
multi-body props already ship as compound/breakable assemblies in
retail data. Grip/hit slots: PropConfig held for the 69-config
set; weapons outside it are marked cfg— ([EXTRACT] job W3).

| Prop (file-given) | Weapon id | Bodies | PropConfig in 69 |
|---|---|---|---|
| `0003_Ringbell` | K2K_RING_BELL | unmapped | yes |
| `0004_Dent_able_Chair_Black` | K2K_STEEL_CHAIR | 3 | yes |
| `0005_table` | K2K_TABLE | 13 | yes |
| `0006_Announcer_Table` | K2K_ANNOUNCE_TABLE | 15 | yes |
| `0011_Ladder` | K2K_LADDER | 4 | yes |
| `0013_Cart` | K2K_SHOPPING_CART | 1 | yes |
| `0021_Bat` | K2K_BAT | 2 | yes |
| `0032_silver_stair` | K2K_STEEL_STEPS | 2 | yes |
| `0072_Knuckle_duster` | K2K_BRASS_KNUCKLES | unmapped | yes |
| `0088_Shinai` | K2K_SHINAI | 2 | yes |
| `0102_Sledgehammer` | K2K_SLEDGEHAMMER | 2 | yes |
| `0151_2x4` | K2K_2X4 | 1 | yes |
| `0161_Ladder_12ft` | K2K_LADDER_12FT | 12 | yes |
| `0167_Trash_Can` | K2K_TRASH_CAN | 4 | yes |
| `2671_Big_BossMan_Knight_Stick` | K2K_BOSS_MAN_NIGHTSTICK | 2 | yes |
| `2741_S_Cane` | K2K_SINGAPORE_CANE | 1 | yes |
| `2953_HonkyT_Guitar` | K2K_GUITAR | 18 | yes |
| `2989_HHH_Sledgehammer` | K2K_SLEDGEHAMMER_HHH | 1 | yes |
| `4001_Tribal_Skull_Staff` | K2K_TRIBAL_SKULL_STAFF | 1 | cfg— |
| `4002_JackO_Lantern_Staff` | K2K_JACK_O_LANTERN_STAFF | 1 | cfg— |
| `4007_Crash_Dummy_Bat` | K2K_CRASH_DUMMY_BAT | 1 | cfg— |
| `4022_Aggro_Bat` | K2K_AGGRO_BAT | 1 | cfg— |
| `4029_Baseball_Bat` | K2K_BASEBALL_BAT | 1 | yes |
| `4033_Shock_Bat` | K2K_SHOCK_BAT | 1 | cfg— |
| `4038_Nightstick` | K2K_NIGHTSTICK | 1 | yes |
| `4108_Fish_Pole_Stick` | K2K_FISH_POLE_STICK | 1 | yes |
| `4109_Light_Stick` | K2K_LIGHT_STICK | 1 | cfg— |
| `4111_Battery_Stick` | K2K_BATTERY_STICK | 1 | cfg— |
| `4112_Kendo_Stick` | K2K_KENDO_STICK | 15 | yes |
| `4113_Shovel` | K2K_SHOVEL | 1 | yes |
| `4114_Hockey_Stick` | K2K_HOCKEY_STICK | 5 | yes |
| `4115_Crutch` | K2K_CRUTCH | 2 | yes |
| `4116_Light_Tube` | K2K_LIGHT_TUBE | 16 | yes |
| `4118_Barbed_Wire_Bat` | K2K_BARBED_WIRE_BAT | 1 | yes |
| `4127_Carnival_Hammer` | K2K_CARNIVAL_HAMMER | 1 | yes |
| `4210_JackHammer` | K2K_JACKHAMMER | 1 | cfg— |
| `4213_Tribal_Hammer` | K2K_TRIBAL_HAMMER | 1 | cfg— |
| `4217_Debris_Hammer` | K2K_DEBRIS_HAMMER | 1 | cfg— |
| `4219_Engine_Hammer` | K2K_ENGINE_HAMMER | 1 | cfg— |
| `4220_Boom_Box_Hammer` | K2K_BOOM_BOX_HAMMER | 1 | cfg— |
| `4313_Motorcycle_Chair` | K2K_MOTORCYCLE_CHAIR | 3 | cfg— |
| `4314_Cassette_Tape` | K2K_CASSETTE_TAPE | 2 | cfg— |
| `4322_Stop_Sign` | K2K_STOP_SIGN | 2 | yes |
| `4323_Steel_Chair_Mocap` | K2K_STEEL_CHAIR_MOCAP | 3 | cfg— |
| `4326_Trash_Lid` | K2K_TRASH_CAN_LID | 1 | yes |
| `4328_Royal_Rumble_Chair` | K2K_ROYAL_RUMBLE_CHAIR | 3 | yes |
| `4330_Cinderblock` | K2K_CINDERBLOCK | 10 | yes |
| `4410_Stackable_Table` | K2K_STACKABLE_TABLE | 13 | yes |
| `4412_Large_Door_Breakable` | K2K_BREAKABLE_DOOR | 7 | yes |
| `4418_Dynamic_Table` | K2K_DYNAMIC_TABLE | 3 | yes |
| `6072_Chainsaw` | K2K_CHAINSAW | 2 | yes |
| `6083_Cane` | K2K_CANE | 2 | yes |
| `6333_Elias_Samson_Guitar` | K2K_GUITAR_ELIAS | 20 | yes |
| `9016_Steam_Punk_Pipe` | K2K_STEAM_PUNK_PIPE | 2 | yes |
| `9149_Cyber_Calculator` | K2K_CYBER_CALCULATOR | 2 | cfg— |
| `9150_Game_Box` | K2K_GAME_BOX | 2 | cfg— |
| `9326_Ladder_Orange` | K2K_LADDER_ORANGE | 4 | yes |
| `9426_Thumbtack` | K2K_THUMBTACK | 1 | cfg— |
| `9431_Thumbtacks_Pouch` | K2K_THUMBTACKS_POUCH | 2 | yes |

Variants outside the 59 inherit family behaviour by shared
PropConfig/Havok files where the crosswalk says so — e.g.
`0152_Dent_able_Chair_Grey`, `4324_Chair_Beige`, `4325_Chair_Blue`,
`6504_Damians_Chair` point at `0004`'s PropConfig; `0170_table`,
`4411_Table_Mocap` at `0005_table`'s; `4120_CJ_Kendo_Stick`,
`4132_Kendo_Stick` at `4112`'s [HELD crosswalk]. Variant counts
join the family denominator when the catalogue extraction (W1)
finalises them; until then denominators are the 59 + named
families (§10), provisional where marked.

Families for state machines (§5–§8): **table** (0005, 0006, 4410,
4418 + door 4412 as breakable-panel kin), **chair** (0004, 4313,
4323, 4328), **ladder** (0011, 0161, 9326), **stick/bat** (0021,
0088, 0151, 2741, 4029, 4112, 4118 + staffs/sticks), **hammer**
(0102, 2989, 4127 + 4210/4213/4217/4219/4220), **trash can/lid**
(0167, 4326), **stop sign** (4322), **barbed wire bat** (4118,
own section — cutting/bleed behaviour differs), **thumbtacks**
(9426, 9431), **fire** (0139, 3003, 4003, 6011 + burning state),
**remainder of 59** (cart, steps, guitar, light tube, cinderblock,
chainsaw, etc. — generic weapon machine §4 + family notes §8.5).

## 3. Common state machine (every weapon/prop)

States: `AT_REST` (on mat/floor/apron, live rigid body — trip
hazard, step-on roll/slide) · `HELD` (grip constraint to hand(s)
at PropConfig grip slot) · `SWUNG` (held + swing guide driving,
§4) · `THROWN` (free tumbling body, spin from release) ·
`SET_UP` (standing/placed configuration: table up, ladder open,
chair unfolded §7) · `KNOCKED_DOWN` (set-up prop tipped/fallen,
still whole, re-set-up-able) · `BROKEN` (fracture joints failed;
debris bodies stay physical) · `BURNING` (fire state overlay,
§5.4 — combines with SET_UP/KNOCKED_DOWN/BROKEN, not a
replacement) · `CARRIED_FOLDED` (chair/table/ladder folded carry,
§5–§7).

Transitions are physics + interaction, never timers alone:

- `AT_REST → HELD`: grab input + hand IK reach to grip slot
  (HFF grab layer); two-hand grips where PropConfig says so
  [EXTRACT]; heavy props (steps, ladder, table) = two-hand carry
  with locomotion penalty from real mass (§4).
- `HELD → SWUNG → HELD/AT_REST`: swing guide + momentum (§4);
  whiff keeps follow-through, can stumble the swinger; connect
  transfers impulse both ways (weapon can be knocked from hands:
  grip force limit [TUNE] vs impact impulse).
- `HELD → THROWN → AT_REST/BROKEN`: release velocity + spin from
  hand motion at release frame; bounce/slide by held
  friction/restitution where mapped, [TUNE] where not.
- `AT_REST/CARRIED_FOLDED → SET_UP`: setup interaction (§5.2
  table, §6.1 ladder, §7 chair) — unfold animation guide from
  held prop-move data where it exists [EXTRACT W4], else fetch;
  setup interruptible (hit during setup = prop drops half-open,
  honest state, not reset).
- `SET_UP → KNOCKED_DOWN`: impulse/tip past support polygon;
  solver decides, no scripted fall direction.
- `any → BROKEN`: break threshold (§9) — impact energy + load
  distribution vs per-prop record; partial break where joints
  fail unevenly.
- `SET_UP/KNOCKED_DOWN/BROKEN → +BURNING`: ignition (§5.4).
- `KNOCKED_DOWN/BROKEN(debris) → HELD`: debris is grabbable —
  a broken table half / chair leg is a weapon with its own mass.

Damage state is continuous underneath: dent/bend accumulation
(chair `Chair_b/Chair_bb` Havok variants [HELD filenames] suggest
retail bent/broken states — semantics [EXTRACT W2]) deforms
collision + lowers remaining break threshold; never a fresh prop
after a hit.

## 4. Weapon hit physics

- **Mass/inertia:** from decoded Havok bodies where mapped
  (57/59) [EXTRACT per prop W1]; [TUNE] flagged where not
  (ring bell, knuckle duster). Heavy weapon = slower swing
  acceleration, longer follow-through, body carried by momentum;
  light weapon (kendo, cane) = fast, whippy, lower impulse.
- **Swing:** IK guide from held weapon-move data (bank search by
  file-given names [EXTRACT W4]) — grip point, arc, contact
  window; physics body follows guide with real inertia, so a
  blocked/parried swing deflects honestly. No hand-tooled swings
  (10:19 standard). Guide absent for a weapon = fetch job, weapon
  still grabbable/throwable meanwhile (labelled partial).
- **Contact:** hit slot (PropConfig [HELD 69]) vs body part;
  impulse = weapon momentum at contact point; damage from held
  damage presets / damage index (2,136 rows held; join to moves
  unproven per crosswalk summary — semantics job W2/W4, [TUNE]
  scaling until then). Contact point matters: head vs arm vs leg
  feed different reactions (Lane I), stiffness drop scaled by
  impulse + body part + receiver state (braced/blocking drops
  less; mid-move/airborne drops more, can knock out of a move).
- **Receiver stiffness effect:** impact pushes receiver down the
  stiffness spectrum (stiff-authored → dynamic-active → ragdoll)
  per joint near contact first, whole body past threshold
  [TUNE]; weapon hits never fire one canned sell (11:26).
- **Weapon vs weapon / weapon vs prop:** parry/clash = impulse
  exchange + possible grip loss; hitting a set-up table/chair/
  ladder damages/knocks it per its machine; hitting the mat/
  post/steps can bend/break the weapon (kendo splinter, chair
  dent) per §9.
- **Throw:** tumbling body; edge-on vs flat contact changes
  impulse/damage; thrown chair/table = area hazard, can knock
  down a third party, can break on landing.

## 5. Table

Props: `0005_table` (13 bodies), `4410_Stackable_Table` (13),
`0006_Announcer_Table` (15), `4418_Dynamic_Table` (3) [HELD].
Havok variants `Table_01/02/03.hkt` [HELD filenames] — intact/
broken state semantics [EXTRACT W2].

### 5.1 States
`CARRIED_FOLDED` (two-hand, legs folded, slow carry, can swing
clumsily / throw with effort) → `SET_UP` (standing, platform:
standable, load limit §9) → `KNOCKED_DOWN` (tipped, legs up or
sideways, still whole) → `BROKEN` (top splits / leg joints fail;
halves + debris stay physical) · `+BURNING` overlay (§5.4) ·
`LEANING/BRIDGED` placements (against apron/barricade, across
chairs/ladder — platform geometry from solver, Lane J §6).

### 5.2 Setup / knockdown
Setup interaction: unfold legs (guide from held table-setup move
data [EXTRACT W4]), place, release — table stands only if legs
plant within support polygon on the surface; on a slope/debris/
another prop it may rock, slide or collapse immediately (honest
failure). Knockdown: body/prop impulse, leg sweep, dragging by
one edge; a knocked-down table can be re-set-up, leaned, or
broken where it lies. Stacking (`4410_Stackable_Table`): second
table on first = combined platform, load path through both,
lower table breaks first past combined threshold [TUNE until W2].

### 5.3 Break
Body through table: impact energy + load distribution vs break
record (§9). Centre load = top splits, body continues to mat/
debris, stiffness drops through the break, brace/protect on
debris landing (Lane I). Off-centre = partial break: one leg
joint fails, table tilts/slides, body may roll off instead of
through. Standing load: one body standing = holds [TUNE band];
two bodies / jump landing / move impact (powerbomb-class through
table) = break decision from numbers, not move name. Debris:
halves are grabbable weapons + uneven landing surface; splinter
damage on bare landing [TUNE].

### 5.4 Fire — setting the table on fire [TUNE system, W6 source]
No held flaming-table state (§1); this is a built system on held
fire props, every number [TUNE] until W6 lands a source
(standing-list fire systems / modding-community material).

- **Ignition sources:** held fire props — `4003_Torch`,
  `6011_Fire_Stick`, `3003_Seth_Rollins_Flamethrower` [HELD
  names, unmapped bodies]; accelerant step (pour) is beyond-base
  design, labelled, no retail claim. Ignition needs contact time
  [TUNE: 1.5 s torch contact] — a passing touch does not light it;
  opponent can interrupt the lighter (spot tension, honest).
- **Burn:** `BURNING` overlay on SET_UP/KNOCKED_DOWN table; burn
  duration [TUNE: 20–30 s to structural weakening], flame zone =
  damage-over-time + stiffness panic behaviours (roll off, beat
  flames) for bodies in contact; burning table break threshold
  decays over burn time [TUNE curve] — through a burning table
  breaks easier and adds fire damage + ignite chance to receiver
  clothing/body state [TUNE].
- **Extinguishing:** `0139_Fire_Extinguisher` [HELD name] spray
  cone [TUNE range/duration], smothering (cover/blanket prop —
  beyond-base), burn-out to charred `BROKEN`-adjacent state
  (blackened, weakened, still physical). Water/CO2 behaviour
  differences only if a source supports them (W6), else one
  extinguisher system.
- **Spread:** adjacent flammable props (wood table/chair debris,
  thumbtack pouch no) ignite after contact time [TUNE]; ropes/
  mat do not burn (match must continue) unless owner directs
  otherwise — design choice, labelled.

## 6. Ladder

Props: `0011_Ladder` (4 bodies), `0161_Ladder_12ft` (12),
`9326_Ladder_Orange` (4) [HELD]. A-frame hinge articulation
(Lane J §4.5).

### 6.1 States
`CARRIED_FOLDED` (two-hand, long body, swing = wide arc, slow) →
`SET_UP` (A-frame open, climbable both sides) → `KNOCKED_DOWN`
(flat/sideways; flat = bridge/platform) → `BROKEN` (rung/rail
joints fail past threshold §9 — ladder breaks rarely, bends/
collapses first [TUNE]) · `BRIDGED` (flat across apron–barricade/
table–table = platform, load limit) · weapon use from any state
by grip slots.

### 6.2 Climb IK
- Rung targets from ladder geometry [EXTRACT dimensions W1]:
  hand grips alternate rail/rung, foot plants per rung; climb
  guide from held ladder-climb move data [EXTRACT W4] for IK
  signature (reach height, body pitch, one-hand reach at top),
  physics body follows with real weight transfer.
- Balance: climber centre of mass vs ladder support polygon;
  leaning/reaching shifts load, ladder rocks/slides on low
  friction, tips past polygon — climber rides it down, jumps
  clear, or is pushed (opponent shake/push = impulse at base,
  grip slip under load [TUNE]).
- Two climbers: combined load + opposing shifts; meeting at top
  = grapple/strike exchange on a moving platform, both can fall;
  ladder under two bodies near tip threshold is the spot.
- Top perch: stand/sit on top platform (12 ft ladder top =
  elevated zone, Lane G zoning), reach/grab objective, dive
  entry §6.3. No teleport-to-top; a knocked ladder mid-climb
  leaves climber holding a falling object.

### 6.3 Jump-off / dive entries
From any rung/top: jump/dive entry into destination move guide
(Swanton-class, splash, clothesline, rana — Lane G catalogue)
with entry height/speed/angular momentum from actual physics;
push-off impulse rocks/tips the ladder backward (honest cost);
target on table/mat/crowd of bodies = catch/break decisions from
contact, not script. Miss = bail behaviours, ladder falls where
physics puts it. Ladder-top weapon swing (chair/kendo from top)
= §4 with unstable base.

## 7. Chair — setup as named beyond-base feature

Props: `0004_Dent_able_Chair_Black` (3 bodies; Havok
`Chair.hkt / Chair_b.hkt / Chair_bb.hkt / Chair_o.hkt` [HELD
filenames]), `4328_Royal_Rumble_Chair` (3), `4313_Motorcycle_
Chair` (3), `4323_Steel_Chair_Mocap` (3) [HELD].

**Base (base-exact):** grab folded chair, swing, throw, dent/
bend/break per held variants + break records (§9), dropped chair
live on mat. This is what the source game does; it lands first.

**Beyond-base (owner 11:44: "you cannot set up chairs in the game
itself — we figure out a way anyway"):** chair as real physics
prop with setup state. Own board row (§10); never counted as base.

### 7.1 Full state machine
`CARRIED_FOLDED` → `UNFOLDING` (setup interaction: hinge opens,
guide from held chair-handling move data if present [EXTRACT
W4], else HFF-style two-hand unfold design labelled beyond-base;
interruptible — hit mid-unfold drops a half-open chair that
clatters, may land open or folded by solver) → `SET_UP_STANDING`
(seat platform, backrest up) → `STEP_UP_PLATFORM` (body weight
on seat, §7.2) → `KNOCKED_DOWN` (tipped any direction, hinge
state preserved — falls open or folds shut by impact) →
`PICKED_BACK_UP` (grab from knocked-down: re-fold to carry, or
re-set-up standing) · `BROKEN/DENTED` overlay from §9 (bent legs
= wobbly setup, reduced stability; broken seat = no platform).

### 7.2 Stability, weight, hit behaviour per state
- **Set-up standing:** support polygon = four feet; tip threshold
  from chair mass/COM [EXTRACT W1, TUNE until then]; slides on
  mat vs floor by friction; a running body clipping it knocks it
  down; a deliberate kick sends it sliding/tumbling.
- **Step-up platform:** foot plant on seat (Lane J §6 entry):
  centred plant + load within limit [TUNE] = stable step, run
  momentum preserved into jump/dive/springboard chain; off-centre
  plant = chair tips/slides under the step (honest failure,
  stumble/whiff behaviours); standing on seat = balance zone,
  opponent shake/kick breaks it. Seat load limit vs dented state:
  damaged chair collapses under step-up past reduced threshold.
- **Carried folded:** one-hand grip (PropConfig [HELD]), swing =
  §4 chair shot (flat vs edge contact, dent accumulation on
  chair + damage/stiffness effect on receiver); throw = tumbling,
  may land open — landing state from solver, and a chair landing
  open standing is a platform nobody set up (Rube Goldberg).
- **Knocked down:** trip hazard, ankle-height obstacle; body
  falling onto it takes prop damage + possible limb trap
  (constraint + struggle, beyond-base labelled, Lane J §4.6);
  picked back up by any grip, re-usable until broken.
- **Seated victim:** opponent placed/seated on set-up chair =
  catch target changes (Lane J §6.4); chair under seated body
  tips/breaks under move impact per §9.

## 8. Remaining families

### 8.1 Kendo stick / bat / stick family
`4112_Kendo_Stick` (15 bodies — splinter assembly [HELD count]),
`0021_Bat` (2), `4029_Baseball_Bat` (1), `0088_Shinai` (2),
`2741_S_Cane`, `6083_Cane`, `0151_2x4`, staffs/sticks (§2).
States: HELD/SWUNG/THROWN/AT_REST/BROKEN. Kendo/shinai/cane:
fast swing, flex on contact [TUNE stiffness], splinter break
past threshold — broken stub stays held as shorter weapon.
Bat/2x4: heavier, slower, rarely breaks, high impulse. Swing
guides per weapon class from held data [EXTRACT W4]; one-hand vs
two-hand grip by PropConfig.

### 8.2 Sledgehammer / hammer family
`0102_Sledgehammer` (2), `2989_HHH_Sledgehammer` (1), `4127_
Carnival_Hammer` (1) + 4210/4213/4217/4219/4220 hammers [HELD].
Head-heavy inertia: slow wind-up, huge follow-through, swinger
carried off-balance on whiff (stumble window — counterplay);
connect = largest stiffness drop of the melee set [TUNE scaling
until damage presets decode W2]; head vs shaft contact differs;
throw = slow tumble, devastating, hard to aim. Break: shaft
snap rare [TUNE]; hammer vs set-up prop = prop damage first.

### 8.3 Trash can / lid
`0167_Trash_Can` (4 bodies), `4326_Trash_Lid` (1) [HELD].
Can: carry (two-hand, bulky), swing (wide, denting — dent state
deforms can, lowers threshold), throw, place over opponent head/
torso (constraint + blinded struggle behaviours, beyond-base
labelled if no held move data), stand-on/invert as platform
[crush limit TUNE], break = crushed flat, still throwable. Lid:
light disc weapon, frisbee throw (spin stabilised flight),
shield-block surface [TUNE].

### 8.4 Stop sign / barbed wire bat
`4322_Stop_Sign` (2 bodies): flat-panel weapon — flat contact =
broad impulse, edge contact = concentrated; bend accumulation
(panel folds over impacts, `Stop_Sign_d.hkt` variant [HELD
filename]); plantable/leaning sign = thin platform/obstacle
[beyond-base placement]. `4118_Barbed_Wire_Bat` (1 body): bat
machine + cutting contact — bleed state on receiver [TUNE until
damage-preset decode], wire snag: contact can briefly stick/
drag (constraint release force [TUNE]), self-damage risk on
grab by wrong end (grip slot matters).

### 8.5 Thumbtacks, fire props, remainder of 59
- **Thumbtacks** `9431_Thumbtacks_Pouch` → pour interaction
  scatters `9426_Thumbtack` instances as a hazard patch (count/
  spread [TUNE]; instanced bodies, sleep until contact): body
  landing/rolling in patch = puncture damage + panic/roll-off
  behaviours, tacks stick to body briefly [TUNE]; patch persists,
  can be swept/scattered by bodies sliding through. Pouch thrown
  = burst scatter on impact.
- **Fire props** `4003_Torch` / `6011_Fire_Stick` (held ignition
  source + swing weapon, burn contact), `3003_Seth_Rollins_
  Flamethrower` (cone ignition + area denial [TUNE range/fuel]),
  `0139_Fire_Extinguisher` (spray extinguish §5.4 + swing/throw
  heavy canister). All unmapped bodies [EXTRACT/FETCH W6].
- **Remainder** (cart, steel steps, guitars 18/20 bodies, light
  tube 16, cinderblock 10, hockey stick 5, crutch, shovel,
  chainsaw, pipe, knuckle duster, ring bell, etc.): generic §3/§4
  machine + break profile from body count/break records; family
  notes added per prop as extraction lands (W1) — guitar/light-
  tube/cinderblock are break-first weapons (shatter on connect),
  steps/cart are heavy-platform weapons, chainsaw = held
  hazard state [TUNE, source check W6]. No prop is scenery.

## 9. Break thresholds / fracture

- **Source first:** 749 break records / 259 props held [HELD
  count]; decode semantics (threshold units, per-joint vs
  whole-prop, debris sets, damage presets) = job W2 (Lane J A3,
  same job, one owner). Until W2 lands, every threshold below is
  [TUNE] and labelled so in code/data — never quoted as retail.
- **Model:** fracture joints between held physics bodies (table
  13, kendo 15, ladder-12ft 12, guitar 18/20, light tube 16 —
  retail already ships the segmentation [HELD counts]); joint
  fails when impulse/load past threshold; damage accumulation
  lowers remaining threshold (dent/bend states §3).
- **Decision inputs:** impact energy, contact area/point, load
  distribution, prop state (set-up vs folded vs burning), prior
  damage. Same move can break or not break depending on numbers
  (11:26 unpredictability) — no move-name scripted breaks.
- **Post-break:** debris bodies stay in sim (grabbable, landing
  hazard, stackable); broken state is permanent for the match
  unless a fresh prop is fetched (under-ring retrieval = arena
  system, Lane J).

## 10. Board rows (denominators stated, seeded 2026-12-15)

Pipeline per Lane F rules: held → decoded → wired → video-proven;
headline % = video-proven / denominator. All rows seed 0%
video-proven; documents move nothing. Rows refine Lane J §8
"named prop systems / breakable props" — coordinator merges,
denominators here govern weapons/props detail.

| Row | Denominator (100% =) | Held | Decoded | Wired | Video-proven |
|---|---|---|---|---|---|
| Weapons catalogue (59 list) | 59 weapons | 59 named, 57 Havok-mapped | 0 in schema (W1) | 0 | 0 |
| PropConfig grip/hit (weapons subset) | 69 configs (all props) | 69 | 0 in schema (W3) | 0 | 0 |
| Breakable props | 259 props w/ break records (749 records) | 259 | 0 semantics (W2) | 0 | 0 |
| Table family (setup/knockdown/break) | 4 table props (0005/0006/4410/4418) | 4 mapped | 0 | 0 | 0 |
| Table fire (beyond-base until source) | 1 fire system (ignite/burn/extinguish) | fire props named only | 0 [TUNE] | 0 | 0 |
| Ladder family (climb/jump-off) | 3 ladder props (0011/0161/9326) | 3 mapped | 0 | 0 | 0 |
| Chair base (grab/swing/throw/dent) | 4 chair props (0004/4313/4323/4328) | 4 mapped | 0 | 0 | 0 |
| Chair setup (beyond-base) | 1 setup state machine (§7) | n/a | design only | 0 | 0 |
| Stick/bat + hammer + can/lid + sign + barbed bat | prov. 5 families (§8.1–8.4) | mapped (§2) | 0 | 0 | 0 |
| Thumbtacks | 2 props (9426/9431) | 2 mapped | 0 | 0 | 0 |
| Remainder of 59 (generic machine) | prov. 59 − named-family props, finalise W1 | named/mapped §2 | 0 | 0 | 0 |

Provisional denominators marked (prov.) finalise when W1 catalogue
extraction lands; changes logged, percentages recomputed, never
quietly edited (Lane F rule 5).

## 11. Video proof spec per family

Video, checked by eye, conditions stated (drivers, prop, state
sequence labelled on screen). Clean / degraded / failed /
interrupted runs per family — a proof that only shows success
does not count (11:26 standard).

1. **Table:** carry folded → set up → stand on it → dive through
   (break) → debris landing; off-centre partial break; knocked
   down → re-set-up; stacked tables load/break. Fire set:
   ignite (interrupted attempt + success) → burning table break
   with body through → extinguisher put-out.
2. **Chair base + setup (beyond-base labelled):** grab/swing/
   throw/dent; carried folded → unfold/set up standing → knocked
   down → picked back up → re-set-up; step-up dive clean / chair
   slides / chair tips (3 runs); seated-victim spot.
3. **Ladder:** set up → climb (rung IK visible) → top perch →
   dive entry clean + missed; tip ride-down; two-climber load;
   bridged platform; ladder as weapon.
4. **Kendo/bat:** swing connect/whiff, flex + splinter break,
   stub reuse, throw; bat heavy connect + grip loss.
5. **Sledgehammer:** wind-up/whiff stumble, connect stiffness
   drop, shaft vs head contact, throw.
6. **Trash can/lid:** swing dent, throw, over-head trap struggle,
   lid frisbee throw + block.
7. **Stop sign / barbed wire bat:** flat vs edge contact, panel
   bend; barbed contact bleed + snag release.
8. **Thumbtacks:** pouch pour → patch → body landing/roll in
   patch → scatter; thrown pouch burst.
9. **Fire props:** torch ignition, flamethrower cone, extinguisher
   spray — [TUNE] values stated on screen until W6 source lands.
10. **Generic/remainder:** one break-first (guitar or light tube
    shatter), one heavy (steps drag/throw), dropped-weapon trip.
