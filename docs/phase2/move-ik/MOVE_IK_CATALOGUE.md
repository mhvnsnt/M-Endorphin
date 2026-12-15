<!-- Lane G, phase 2 move-ik. Coordinator: land as docs/MOVE_IK_CATALOGUE.md
     in mhvnsnt/M-Endorphin. Extends DYNAMIC_MOVE_LAYER.md §2/§3A,
     MOVE_CREATION_SYSTEM.md recipes, Lane E stiffness, Lane F spear spec. -->

# Move IK Catalogue — per-move IK signatures

Date: 2026-12-15 (owner expansion 11:24 CST, Lane G)
Repo home when landed: `mhvnsnt/M-Endorphin` `docs/MOVE_IK_CATALOGUE.md`

## 0. The law this catalogue exists for

**IK is per-move; it is the identity of the move** (owner, 2026-12-15
11:24 CST). Same entry, different IK signature = different move. The
proof case: a sprint dive with arms **forked forward and wrapping**
around the opponent is a **spear**; the same dive with arms **back and
down at the sides** is a **shoulder block**. Physics quality cannot
rescue a wrong signature — it has shown the wrong move.

Timing correction (owner, 2026-12-15, recorded in AGENTS.md): the
wrap matters **during the tackle/entry/contact**. A push-up/catch
stance **after** impact is fine and fun — self-preservation behaviour,
never engineered away. (This supersedes Lane F's blanket push-up ban;
what remains banned is arms-down/push-up shape *instead of* the wrap
during contact, and hand-placed placeholder targeting.)

Every catalogue entry declares: arm/hand targets + paths, head/spine
line, leg scissor/tuck, contact points, paired alignment, zoning
(distance/angle/height windows; ring zone centre/ropes/apron/
turnbuckle/outside), entry states (running/diving/springboard/
grounded/clinch), stiffness profile through phases (Lane E spectrum:
**stiff-authored / dynamic-active / ragdoll**, §3A), interrupt/
counter windows, and **source-data status**.

### Source-data status — read this before trusting any number

| Tag | Meaning |
|---|---|
| **[HELD]** | Documented from held data (inventory Lane E): 2K bank 14,999 CAMMoveData records (8,526 named, 5,596 TBD, 877 empty), ~32k converted clips, `J_Opponent` paired alignment exact (976 moves carry p-track, 679 offset in `_root`, 33 neither; verified 0.0 cm/frame on motions 50161 + 15409/4022), contact-timing data, hand rule (arm IK within 5 cm of partner), foot rule (toe <3 cm, <0.15 m/s → two-bone solve), 174-joint rig, decoded Havok ring/rope/mat. |
| **[EXTRACT]** | Source clips/records are in the held bank, but this move's per-effector IK curves have **not yet been extracted**. Signature below is the qualitative shape (owner verdict + recipe + move read) the extraction must confirm frame-by-frame. Fetch/extraction job in `FETCH_JOBS_ADDITION.md`. |
| **[FETCH]** | No held source identified yet; named fetch job from standing source list. |
| **[TUNE]** | Tuning range proposed for the physics layer. **Not retail data.** Never presented as such. |

No entry below invents retail IK numbers. Where a distance/angle/
height window appears, it is [TUNE] unless tagged [HELD]. File-given
names only; unknown motions stay hash/motion-id until watched and
labelled. Standing source list (permanent, owner never repeats it):
WWE 2K, FiveM, GTA 5 (GTA 6 class), UFC (UFC 6 class, incl. Pride-era),
Endorphin, Euphoria, Human Fall Flat, Gang Beasts, MDickie/Wrestling
Empire, other top ragdoll-combat/movement games.

Phases used throughout (DYNAMIC_MOVE_LAYER §2): approach → contact →
lift/drive → peak → impact → recovery. Stiffness `s` regions [TUNE,
from §3A.3]: stiff-authored 0.85–1.00, dynamic-active 0.35–0.84,
ragdoll 0.00–0.34 (weighted per body; per-joint in sim).

---

## 1. Contrast table first: shoulder block vs spear vs clothesline

Same family (running strike/tackle), three identities. This table is
the catalogue's reference example and the first proof
(`PROOF_ORDER.md`).

| Signature element | **Shoulder block** | **Spear** | **Clothesline** |
|---|---|---|---|
| Arm/hand targets + path | Arms **back and down at sides** through dive/contact; hands trail behind hips, no reach toward opponent; after impact arms may catch/brace (self-preservation, allowed) | Arms **fork forward** before/at contact, elbows out-forward, forearms close **around sides toward back**, hands reach behind/grip waist-hips; wrap held through drive + landing; release per source timing | Striking arm **extended stiff, level, shoulder height**, elbow locked, forearm/upper-arm is the weapon; off-arm counter-swings or grabs (short-arm variant) |
| Head/spine line | Head up/turned away from contact shoulder, spine more upright, chest/shoulder presented as a wall | Head **driven in beside torso**, pointing at/through opponent, spine horizontal drive line, hips low | Head up, eyes on target, spine upright, slight rotation into striking side |
| Legs | Running stride into contact; feet plant/drive or leave ground in dive, legs trail extended | Drive legs churn through contact, knees driving, feet keep pushing after shoulder lands | Stride continues **through** contact; attacker runs past, turns back |
| Contact points | Shoulder/upper-arm → opponent chest/shoulder; **no grip forms** | Shoulder → midsection **plus** forearm/hand wrap contacts (grip, breakable) | Forearm/upper-arm → neck/upper chest; no grip (short-arm: wrist/shirt grip) |
| Paired alignment | Chest-to-chest offset, attacker centreline on opponent shoulder line [EXTRACT] | Attacker centreline through opponent midsection, `J_Opponent` placement where present [HELD mechanism, EXTRACT per-move] | Attacker line passes **beside** opponent centreline by ~half body width so arm crosses neck [TUNE] |
| Zoning window | Running entry, distance to build sprint, opponent standing/rising, centre/ropes (ropes = rebound entry); angle frontal ±~30° [TUNE] | Same, frontal ±~25° [TUNE]; best vs turning/unaware opponent; corner/ropes behind defender = environmental drive | Frontal/crossing angle, opponent upright; rope-rebound return is classic entry; duck-under space below arm is the counter zone |
| Entry states | Running, diving (bail dive = this signature by default), springboard variant | Running primarily; diving/springboard spear variants keep wrap signature | Running, diving/bail flip, springboard, rope-rebound |
| Stiffness profile | Approach dynamic-active; contact stiff-authored shoulder/spine/hips; arms dynamic-active trailing; impact defender dynamic→ragdoll; recovery dynamic (catch/brace allowed) | Approach dynamic; contact/drive stiff-authored spine/hips/legs/neck, arms dynamic-active grip stiffness around wrap; defender impact-drop dynamic→ragdoll; landing still wrapped, then release | Approach dynamic; striking arm/shoulder/spine stiff-authored at extension; defender neck/spine dynamic→ragdoll; attacker stays dynamic through follow-through |
| Interrupt/counter | Sidestep (attacker sails past), brace shoulder-to-shoulder (heavier man wins), duck (contact over head) | Sidestep, leapfrog, sprawl (hands on head/shoulders, hips back), knee lift into drive line, brace/grab struggle (Lane F run 4) | Duck under arm, catch arm → arm-drag, sidestep → ropes/corner whiff |
| Read (silhouette test) | A wall hitting a wall; arms visibly **not** involved | Horizontal attacker, folded receiver, arms visibly **around** him | Horizontal arm, receiver turning inside out |
| Source status | [EXTRACT] tackle/block family in held bank; owner-named identity 11:24 | [EXTRACT] spear/tackle family; wrap shape owner-verified 11:22/11:24; alignment/contact rules [HELD] | [EXTRACT]; recipe MOVE_CREATION §2.1; arm rule [HELD] |

**Failure identity check:** if a "spear" run shows arms back/down
during contact, it is logged as a shoulder block run, not a failed
spear. The catalogue name follows the signature actually shown.

---

## 2. Hurricanrana

- **Arm/hand:** Attacker hands reach to opponent head/shoulders (or
  one hand head, one posting) as legs come up; hands guide, legs do
  the throw. Defender hands brace/grab at attacker's legs/hips.
- **Head/spine:** Attacker spine arches then flexes into backward
  roll; head tucked through roll, never posted. Defender head forced
  down/forward by leg clamp.
- **Legs (the signature):** Both legs scissor around opponent
  neck/shoulders — thighs clamp sides of head, calves cross/behind;
  attacker swings body weight backward/down, leg torque flips
  defender forward over. Scissor tightness is a grip-class contact
  (breakable by defender hand-fight).
- **Contacts:** Thigh/calf → neck/shoulder sides; optional hand →
  head; attacker back/shoulders → mat on roll-through.
- **Paired alignment:** Attacker hips at defender head height, facing
  defender, centreline aligned; `J_Opponent` where present [HELD
  mechanism / EXTRACT move].
- **Zoning:** Standing defender, frontal; attacker entry distance
  short (jump/scissor range ~0.5–1.2 m [TUNE]); centre ring or
  ropes/apron variants (apron rana = defender thrown to floor, zone
  changes sell/damage); height window: defender head reachable by
  attacker hips — tall defender needs elevated/springboard entry.
- **Entry states:** Running jump, springboard, top-rope, counter to
  powerbomb lift (defender-held entry), grounded defender rising.
- **Stiffness:** Approach dynamic; scissor clamp stiff-authored legs/
  hips, spine dynamic; flip: defender dynamic→ragdoll through
  rotation, attacker dynamic roll; recovery both dynamic, get-up race.
- **Interrupt/counter:** Defender catches legs → powerbomb counter
  (classic), blocks scissor with forearms, sits down/dead-weights;
  attacker grip/scissor tears → lands on back at defender's feet.
- **Source status:** [EXTRACT] held 2K bank rana family; leg-clamp
  effector curves + defender hand-fight targets pending extraction.

## 3. Dragonrana

- **Distinguishing signature vs hurricanrana:** attacker flips
  **forward** (front-flip entry, usually elevated) and catches
  defender head between legs mid-flip, momentum of flip drives
  defender down/back; landing is attacker seated/roll with defender
  spiked/driven, often pinning position. Entry rotation direction
  and catch timing are the identity — a backward-swing catch is a
  hurricanrana, not a dragonrana.
- **Arm/hand:** Arms tucked/spread for flip control, reach to
  defender head/shoulders only at catch; no early grab (early grab
  kills flip).
- **Head/spine:** Forward tuck through flip, spine flexes at catch,
  head protected on landing roll.
- **Legs:** Scissor catch around head/neck at flip apex/descent;
  legs clamp and pull defender down with attacker's falling mass.
- **Contacts:** Thighs → head/neck sides; defender head/shoulders →
  mat (high damage); attacker hips/back → mat.
- **Paired alignment:** Defender below/in front of elevated attacker,
  facing attacker; alignment tolerance tighter than rana [TUNE] —
  off-line catch = glancing legs, both crash.
- **Zoning:** Turnbuckle/top-rope/apron/springboard height required
  for flip; defender standing in landing zone; centre vs apron-to-
  floor variant; distance set by flip travel.
- **Entry states:** Diving (top rope), springboard, apron dive.
- **Stiffness:** Flight dynamic-active (shape control only, bail
  grammar); catch instant legs/hips stiff-authored; defender
  dynamic→ragdoll at spike; attacker dynamic recovery/pin hold.
- **Interrupt/counter:** Defender steps out of landing zone (attacker
  flips to mat), catches legs mid-flip → powerbomb, ducks catch.
- **Source status:** [EXTRACT] if dragonrana records exist in held
  bank under file-given names — verify by record search first;
  otherwise [FETCH] named job. Do not assume presence.

## 4. Swanton (Swanton bomb)

- **Arm/hand:** Arms spread wide in flight (rotation control +
  silhouette), no grab; last-instant reach is desperation save only.
- **Head/spine:** Forward flip, spine extended at landing — back
  flat across defender; chin tucked.
- **Legs:** Extended/slight tuck to manage rotation rate
  (tuck = faster, spread = slower; conservation of angular momentum);
  legs land past defender, knees soft.
- **Contacts:** Attacker back/torso → defender torso (large area);
  table variant breaks above threshold.
- **Paired alignment:** Defender down (mat/table) or standing below;
  attacker travel line over defender centre; rotation completes
  exactly at contact.
- **Zoning:** Height zones: top rope / ladder / apron / stage /
  sprint-jump (owner bail version: run, jump, tap B, flip);
  horizontal distance matched to height; defender down-zone must be
  inside flip travel window.
- **Entry states:** Diving, bail-created, springboard variant.
- **Stiffness:** Flight dynamic-active shape control; pre-impact
  spine/hips stiffen briefly for flat landing; impact both
  dynamic→ragdoll sell scaled by height; missed = attacker full
  ragdoll self-damage sell.
- **Interrupt/counter:** Defender rolls away (window scales with
  height), knees up (damage reversed), standing catch → powerbomb.
- **Source status:** [EXTRACT] held bank aerial family; recipe
  MOVE_CREATION §2.4. Rotation-rate vs tuck targets pending.

## 5. 450 splash

- **Distinguishing signature vs Swanton:** 1¼ forward flips
  (450°), landing **front-first** (chest/stomach across defender),
  not back-first. Rotation count + landing face are the identity;
  under-rotate = knees/feet, over-rotate = back (becomes Swanton-
  shaped crash, logged as such).
- **Arm/hand:** Arms tucked during rotation, spread late to brake
  rotation and brace landing; hands may post beside defender.
- **Head/spine:** Tight tuck early (fast rotation), open to extended
  front landing; head turned/tucked at contact.
- **Legs:** Tucked through flips, extend late; legs trail behind
  landing line.
- **Contacts:** Attacker chest/abdomen → defender torso; forearms/
  knees secondary mat contact.
- **Paired alignment:** Defender down, attacker directly above at
  rotation completion; tighter height/distance window than Swanton
  [TUNE] — needs enough airtime for 450°.
- **Zoning:** Top-rope/turnbuckle primary; springboard 450 variant;
  apron-to-floor variant; defender must be down and stationary zone.
- **Entry states:** Diving, springboard.
- **Stiffness:** Flight dynamic; tuck stiff-authored hips/spine
  briefly; opening dynamic; impact defender dynamic→ragdoll,
  attacker dynamic bounce/roll.
- **Interrupt/counter:** Roll away, knees up, defender raises legs
  to catch; attacker rotation misjudge = self-damage.
- **Source status:** [EXTRACT] held bank; verify file-given records;
  rotation/tuck curves pending extraction.

## 6. Springboard entries (family signature)

Springboard is an **entry system** that feeds many moves; its own
signature must be right or every move off it is wrong. Full rope
mechanics: `ROPE_ZONING_SYSTEMS.md`.

- **Arm/hand:** Hands grip top rope for balance/load (grip contact,
  breakable), release at launch; or no-hand variant arms swing for
  lift. In flight arms take the destination move's signature.
- **Head/spine:** Upright load crouch on rope, extension at launch,
  eyes on target zone.
- **Legs/feet (the signature):** Feet plant **on** rope (one or both,
  foot-IK targets on rope line, held foot rule adapted: toe contact
  + low relative speed), knees flex loading rope deflection, extend
  timing with rope rebound = launch. Foot slip = honest failure
  (crotch on rope / fall to apron), never magnetised.
- **Contacts:** Feet → rope capsule [HELD geometry: r=0.099 m,
  heights 0.4531/0.9031/1.3531 m]; hands → top rope optional.
- **Paired alignment:** Attacker on ropes/apron edge, defender in
  ring centre-side landing zone, facing attacker for rana/
  clothesline, down for splash variants.
- **Zoning:** Ropes zone (inside, facing in) or apron zone (facing
  in/out); defender distance from ropes sets flight length;
  turnbuckle-adjacent springboard = corner variant.
- **Entry states:** Springboard → clothesline, rana/dragonrana,
  Swanton/450, spear (wrap signature preserved), dropkick family.
- **Stiffness:** Load dynamic-active balance; launch stiff-authored
  legs/hips extension; flight dynamic; destination move profile
  takes over at catch/contact.
- **Interrupt/counter:** Defender shakes ropes (rope impulse breaks
  foot plant), steps out of zone, catches attacker mid-flight,
  pushes attacker off apron before load.
- **Source status:** Rope geometry [HELD]; rope stiffness/tension
  **not in held data files** (compiled-code behaviour, inventory) —
  [TUNE] + fetch job; springboard clip effectors [EXTRACT].

## 7. Apron maneuvers (family signature)

- **Zone identity:** Apron is the narrow strip outside ropes;
  balance margin is small, fall = floor. Every apron signature
  includes edge awareness: feet near edge, hand on rope/post for
  balance, body angled to ring.
- **Arm/hand:** One hand rope/post grip as balance anchor during
  setup; destination move signature in flight/contact; defender
  apron grapples: grips on head/arm, suplex/DDT setups on edge.
- **Head/spine:** Upright, centre of mass kept over apron strip;
  lean-in toward ropes.
- **Legs/feet:** Feet along apron edge line, short steps; launch
  foot plants on edge/apron surface, not rope (unless springboard
  variant).
- **Contacts:** Feet → apron; hand → rope/post; destination contacts
  (defender in ring, on apron, or floor below).
- **Paired alignment:** Attacker apron / defender ring-side,
  apron-side (both on edge = highest risk), or floor below.
- **Zoning:** Apron zone only; distance to turnbuckle/post, ropes
  between bodies as obstacle/rebound; outside/floor landing zone
  changes damage/sell.
- **Entry states:** Apron dive (clothesline/rana/Swanton to floor),
  apron springboard, apron grapple (suplex to floor, DDT on edge),
  running apron strike.
- **Stiffness:** Setup dynamic-active balance (narrow support);
  launch/contact stiff-authored per destination move; fall to floor
  ragdoll + brace/protect behaviours.
- **Interrupt/counter:** Defender knocks attacker off apron (fall to
  floor), shakes ropes, catches dive, drags attacker back inside.
- **Source status:** Arena/rope geometry [HELD] (arena GLB 14 MB in
  old Bannon; missing in Bannon-game — sync job on record); apron
  move clips [EXTRACT]; apron dimensions from held arena data —
  cite exact values at extraction, not guessed here.

## 8. Running / diving / grounded / clinch — entry-state index

Catalogue entries above plus held recipe set (MOVE_CREATION §2:
clothesline, spear, RKO, Swanton, Attitude Adjustment, tombstone,
chokeslam, Rock Bottom/uranagi) cover the first signature set.
Expansion order by entry state, each new entry added with full
signature + status tag, never name-only:

| Entry state | Next signatures to catalogue | Source first |
|---|---|---|
| Running | Running knee, running dropkick, pounce, running bulldog, suicide dive (through ropes) | Held 2K bank [EXTRACT] |
| Diving | Diving clothesline, missile dropkick, diving elbow, moonsault (backflip, front landing — contrast 450) | Held 2K bank [EXTRACT] |
| Springboard | Springboard dropkick, springboard rana, springboard 450, springboard spear | Held 2K + rope system |
| Grounded | Ground strikes, mounted punches, leg lock entries, pinning combinations; UFC ground positions (guard/half/side/mount/back) | Held 2K submissions + UFC layer positions |
| Clinch | Collar-and-elbow, waistlock, front headlock, UFC clinch (single/double collar, over-under), Pride-era clinch knees | Held 2K grapples + UFC_LAYER |
| Turnbuckle | Corner strikes, top-rope suplex/rana, tree-of-woe, corner splash | Held 2K bank [EXTRACT] |

UFC/Pride note: clinch/ground position signatures (where hands lock,
head position, hip line, leg hooks) follow the same catalogue format;
position graph in `UFC_LAYER.md`. No EA UFC retail material is held —
UFC signatures are [FETCH] via named legitimate sources until then,
seeded by held 2K grapple/submission clips and XXXSL BJJ mode.

## 9. Catalogue rules

1. Name follows signature shown; wrong signature = different move
   logged, not a pass.
2. Every entry: full signature fields + status tag + fetch job if
   [EXTRACT]/[FETCH]. No name-only entries.
3. [TUNE] numbers never quoted as retail data in proof logs.
4. Extraction lands guide data (DYNAMIC_MOVE_LAYER §2 schema) with
   source record/clip/motion ids, manifest/hash, side-by-side check.
5. Stiffness profile per phase mandatory; a signature without its
   spectrum profile is incomplete.
6. Zoning window mandatory; a move available everywhere is a bug,
   not a feature — position gates identity.
