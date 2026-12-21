# The Move-Creation System

How wrestling moves are **created through physics** — momentum, grabbing and positioning — instead of fired as canned animations. This is the heart of M-Endorphin. Read [../VISION.md](../VISION.md) for why, and [ARCHITECTURE.md](ARCHITECTURE.md) for the behaviour model (states, triggers, grabs, constraints, sells) this document builds on.

**These recipes sit on the actual systems being combined** (owner correction, Dec 15, 2026, 10:10 CST — verbatim in [../VISION.md](../VISION.md)): GTA/Euphoria behaviour and bail/ragdoll provide the body, balance, protective reactions and bail grammar; WWE 2K engine/mechanics/move systems provide move staging, grapple states and what makes each named move read; Human Fall Flat grabbing/positioning provides the two-hand grip control scheme; the four GitHub projects (OpenDMS studio/export, PhySim + PhoriaSandbox Godot runtime, ReEndorphin running the real Endorphin) are where the combination is authored, run and proven. Source order: owner's held material first (`docs/HELD_MATERIAL_INVENTORY.md`, inventory lane E), then decoded modding-community material/top decoders as fetch jobs with named sources. See the combination map in [ARCHITECTURE.md](ARCHITECTURE.md).

| Recipe ingredient | Sits on |
|---|---|
| Locomotion momentum, jump, tap-B bail, tumbling, landing | GTA bail/ragdoll + Euphoria behaviour data, running in PhoriaSandbox/OpenDMS |
| Balance, brace, stagger, protective reactions, sells, get-up | GTA/Euphoria behaviour sets, tuned in OpenDMS, live in Godot runtime |
| Move staging, grapple states, ring/rope interaction, move read | WWE 2K mechanics/move systems (decoded), mapped onto recipes |
| Two-hand grips, positioning, lift/throw control | Human Fall Flat grabbing, wired through PhySim runtime grabbing |
| Authoring, tuning, BVH/GLB bake | OpenDMS studio; real Endorphin scenes via ReEndorphin |

A move recipe in this system is **not a clip and not a timeline**. It is a physics setup: an entry state, a way of arriving with momentum, grips to take, constraints to hold, a release moment, and an impact the receiving body answers honestly. Set it up well and the move reads instantly. Set it up badly and you get the whiff, the slip, or the counter — also honestly. Every recipe below is written that way.

---

## Part 1 — The core systems every move is built from

### 1.1 Locomotion and the momentum model

Momentum is the move's fuel, so locomotion is simulated, not faked:

- The character is a simulated body driven by a balance-and-stepping behaviour (state `LOCOMOTION`). Player input sets a desired velocity and facing; legs step to achieve it, the torso leans into acceleration, arms swing. The body's actual velocity — including every bit of speed built up over a run-up — is real physics state, carried into whatever happens next. Nothing resets it.
- Speed bands matter and are tuned as physical thresholds, not animation states: walk (~1.5 m/s), jog (~3.5 m/s), run (~6 m/s), sprint (~8–9 m/s, stamina-gated). Move recipes declare the band they need. A spear below run speed is a tackle that gets stuffed; the system knows because the momentum is genuinely not there.
- Turning costs speed. A hard direction change at sprint bleeds velocity through foot placement and lean, so lining up a clothesline is a skill: arrive fast *and* on line, or arrive slower and straighter. Ropes, apron and ring geometry are physical: bouncing off ropes is a real elastic contact that returns speed in the opposite direction — the classic Irish whip and rope-run clothesline fall out of this for free.
- Mass is per-character. Momentum is mass × velocity, so a heavy wrestler at run speed hits like a truck and turns like one; a light wrestler arrives faster, stops quicker, and gets stopped harder. No stat table fakes this; it is in the equations.

### 1.2 Run, jump, bail — the GTA grammar

Three verbs, exactly as the owner described them:

- **Run** builds momentum (above).
- **Jump** converts some forward speed into height. The character enters `AIRBORNE_CONTROLLED`: still steering, limbs positionable, preparing the landing or the grab. Jump height and airtime are physical — off the top rope is a different move from off the mat because gravity says so.
- **Bail (tap B in the air)** is the signature verb. The character stops being a controlled runner and becomes a committed tumbling body (state `BAILED`), keeping **all** inherited velocity and adding whatever spin the player inputs at the bail moment (forward flip, back flip, twist, or dead-weight drop). From the bail instant, the player no longer steers the trajectory — physics owns it — but still controls the body's shape: extend an arm, tuck, reach for a grab, spread for a splash. That split — trajectory committed, shape controlled — is what makes a bail-created Swanton or clothesline feel earned: you chose the line and the speed, then you shaped the weapon.

Bail is also available from the ground as a dive (running dive through ropes, suicide dive) and from any height. Landing from a bail is an impact event (1.8), never a canned roll — unless the protective behaviour earns the roll (1.7).

### 1.3 Air control and its limits

Air control is deliberately weak, because strong air control kills momentum honesty:

- In `AIRBORNE_CONTROLLED`, the player can lean and shift facing modestly and position limbs freely. Trajectory correction is small (a fraction of a metre over a jump) — enough to line up a grab, not enough to fix a bad line.
- In `BAILED`, trajectory correction is zero. Angular control remains: tuck to spin faster, spread to slow rotation (real conservation of angular momentum — the same reason a diver tucks), reach to grab. A Swanton's rotation speed is therefore a player skill with physical rules, not a timed button press.
- Grabbing in the air is allowed and is the RKO's whole existence: if a hand reaches a grip point with relative speed the grip can survive, the grab holds and the two bodies become one physical system mid-flight.

### 1.4 Grab points and two-hand positioning (Human Fall Flat style)

Each hand is an independent grabber. This is the control scheme for every lift, throw and hold:

- **Grip points** are named, physical locations: wrist, forearm, bicep, shoulder, neck/throat (special-cased, see chokeslam), head/hair, chest strap/attire, waistband/belt line, hip, knee, ankle, boot. World grip points: top/middle/bottom rope, apron edge, table edge, ladder rung, chair back. Each point has a hold-strength rating, allowed pull directions, and a "comfort" cone — pull outside the cone and the grip weakens fast.
- **Taking a grip** requires the hand to physically arrive within reach at survivable relative speed. Reach is arm length plus lean; there is no magnetic snap. A whiffed grab is a whiff, with recovery time while the arm comes back.
- **Holding** is a constraint with a force limit: grip strength (character stat × stamina × grip-point rating) versus actual load (held mass, leverage, opponent struggle). Under the limit, the grip is rigid enough to lift and throw. Over it, the grip slips progressively — fingers sliding is a readable warning — then breaks. Slipping is information: the player feels the lift failing before it fails.
- **Two-hand positioning** is where moves are made. Two grips on one body give orientation control: lift the waistband hand and pull the neck hand down and you have folded him for the Attitude Adjustment setup; one hand on the ankle, one on the waistband, and you can turn him, drag him, or start the tombstone inversion. Differential force between hands is the throw: push with one, pull with the other, and torque does the rest. Human Fall Flat proved players learn this in minutes and master it for years; wrestling gives it stakes.
- **The opponent's hands work too.** A grabbed wrestler can grip back — your wrist, the ropes, your head — and those counter-grips are real constraints the move must overcome. Rope breaks are literal: his hand on the rope is a grip the referee rule observes.

### 1.5 Contact constraints between bodies

Not everything is a grip. Shoulders under a carried body, a forearm across a throat, chest-to-chest in a collar-and-elbow, legs scissored around a waist, a back pressed to the ropes: these are sustained contacts with friction, simulated as ordinary physics. Recipes specify which contacts they need and the friction/stiffness tuning that makes them hold when set up well. A fireman's carry is grips (wrist + leg) **plus** contact (his torso across your shoulders) **plus** your balance behaviour; remove any leg of that tripod and he slides off. No invisible paired-animation lock ever substitutes for the tripod — that lock is the canned-clip world.

Self-collision and body-to-body collision use capsule approximations per bone with continuous collision detection on fast limbs (forearm in a clothesline, boot in a spear follow-through), so strikes register at speed instead of tunnelling through.

### 1.6 Behaviour triggers

Triggers watch the simulation every step and fire behaviour/state changes. The move-relevant trigger families:

- **Contact triggers**: named body part contacts named body part above a relative-speed/force threshold (forearm→neck = clothesline impact; shoulder→midsection = spear impact; back→mat above force = down sell + damage).
- **Grip triggers**: grip made, grip slipping, grip broken, both-hands-on-one-body (positioning mode), counter-grip made.
- **Balance triggers**: centre of mass outside support polygon beyond recovery margin → stagger or fall behaviour; carried load shifting beyond carrier's balance margin → collapse risk.
- **Height/air triggers**: apex reached, falling speed above threshold (brace/protect), height above opponent (top-rope moves arm their triggers).
- **State triggers**: stamina/damage crossing lines (stunned, limp-in-carry, slow get-up), down-time elapsed (get-up attempts), pin shoulders-down contact (referee rule observes).

A recipe is mostly a trigger table plus grip/contact requirements plus sell parameters. That is what makes recipes portable across solvers and adapters: thresholds and setups travel; solver quirks get tuned locally.

### 1.7 Sell and reaction behaviours

The sell is the receiver's honest answer, parameterised — never a clip:

- **Impact sell**: driven by impact location, force, and receiver state. Head/neck impacts snap the head and kill balance first; midsection impacts fold the waist and drive breath out (stamina hit); back impacts spread force and start the down sequence. Stiffness drops in the struck chain for a beat — a man clotheslined does not keep a braced neck.
- **Protective reactions**: hands come up to a falling threat, arms brace a landing, the body rolls through when momentum allows, chin tucks on back bumps. Protection scales with awareness (facing the threat), stamina and damage: a fresh wrestler protects himself and takes less damage; a stunned one takes the full bump. This single rule creates the difference between a move on a ready opponent and a move on a beaten one, with no extra clips.
- **Stagger and balance recovery**: after non-felling impacts, the balance behaviour fights to stay upright with wobble proportional to damage — the classic stunned sway is weak balance plus loose arms, simulated.
- **Down sells**: clutching the damaged part, rolling to a side, breathing rate visible in torso motion, reaching for ropes. Get-up speed and style (push-up, roll-to-feet, kip-up for the athletic and fresh) come from stamina/damage parameters.
- **Carried sells**: struggle (active counter-grips, weight shifting against the carrier's balance) versus limp (damage/stamina exhausted). Struggle is gameplay for both players: the carrier fights balance, the carried fights the grip.

### 1.8 Landing and impact resolution

Every landing and major contact resolves the same way, so players can learn the physics once:

1. Compute impact: relative velocity, mass involved, contact area/part, surface (mat gives, concrete does not, table breaks above threshold, apron edge is the worst address in wrestling).
2. Apply damage/stamina by part; check thresholds for state changes (stunned, down, knocked out cold for counts).
3. Fire the sell behaviour with those parameters; protective reactions reduce damage if they were in position.
4. Resolve grips: impacts can break grips (yours on him, his on you, his on the ropes) if load exceeds hold strength.
5. Emit events adapters and rules observe: impact part/force, down, shoulders-down, rope contact, table break. Commentary, crowd, camera shake and referee counts all read these events; none of them puppet the bodies.

### 1.9 Camera and readability

Physics chaos that cannot be read is just chaos. Readability rules:

- The camera frames both bodies and the contact point during any grab/carry/impact sequence, with a slight push-in on impact triggers and pull-back on bails from height. It never cuts mid-move; cuts destroy the cause-and-effect the whole system exists to show.
- Impact emphasis is physical first (head snap, mat bounce, rope shake from real contact), effects second (sound, crowd, brief hit-stop measured in milliseconds). Hit-stop is a tuning knob with a hard cap; overuse makes physics feel canned.
- Silhouette discipline in tuning: a move is not done until it reads from the hard-camera angle at gameplay distance, in silhouette, without commentary. Each recipe below states what makes it read; that statement is its test.
- HUD stays: names, life/stamina bars, labelled controls (standing owner rule — text dumps off never meant HUD off). Grip state (holding / slipping / broken) is shown on the control prompt, because grip is the control scheme.

### 1.10 Tuning knobs (the dials, named once)

Every recipe references these; values live in recipe data files, not code:

| Knob | What it controls |
|---|---|
| `run_speed_bands` | Walk/jog/run/sprint speeds and stamina drain |
| `bail_spin_input` | How much rotation a bail input adds; tuck/spread effect strength |
| `air_lean_authority` | Trajectory correction in controlled air (kept small) |
| `grip_strength` (per character, per point) | Hold force limit before slipping |
| `grip_slip_rate` | How fast a failing grip slides before breaking (the warning window) |
| `muscle_stiffness` (per joint, per state) | Braced vs limp; the core sell dial |
| `balance_recovery` | How hard/fast balance fights back; stagger wobble |
| `protective_reaction` | Speed/strength of bracing, rolling, chin tuck; awareness scaling |
| `impact_damage_scale` | Force → damage/stamina conversion, per surface |
| `sell_intensity` | Stiffness drop and reaction amplitude after impact (the showmanship dial) |
| `carry_balance_assist` | How much the carrier's balance behaviour helps under load (reliability vs honesty) |
| `counter_window` | Timing/force conditions under which counter-grips and escapes can fire |
| `hit_stop_ms` | Impact emphasis pause, hard-capped |

Global tuning philosophy: **reliable when set up well, fragile when set up badly.** Assists exist (grip strength, balance help, trigger thresholds) and are tuned so a correct setup succeeds essentially always, a sloppy setup succeeds sometimes, and a wrong setup fails instructively. Assists never teleport bodies into alignment.

---

## Part 2 — The eight recipes

Each recipe: entry state, approach/momentum, grabs, constraints, release timing, impact, what makes it read, failure modes, counters/escapes.

### 2.1 Clothesline

- **Entry state**: Attacker `LOCOMOTION` at run/sprint, or `BAILED` in a forward flip/dive (the owner's bail-created clothesline). Opponent standing, any facing; best read when he is upright and moving toward or across the attacker.
- **Approach/momentum**: The run-up is the move. Sprint band preferred; rope-bounce return speed counts and is the classic setup. Attacker extends the striking arm stiff and level (shoulder height, elbow locked by muscle stiffness) in the last strides — arm extension timing is player skill: too early and the arm tires/drops (stiffness cost), too late and contact is a shoulder shove.
- **Grabs**: None. This is a strike created by geometry. Optional off-hand grab (wrist/shirt) converts it to a short-arm clothesline: less speed, more control, opponent pulled into the arm.
- **Constraints**: Forearm/upper-arm contact across neck/upper chest. Contact trigger: forearm→neck above relative-speed threshold fires the impact sell; below threshold it is a shove/stagger.
- **Release timing**: N/A — follow-through matters instead. Attacker keeps running through the contact (momentum conservation): a clothesline that stops dead looks fake; running through and turning back is the read.
- **Impact**: Force scales with attacker mass × closing speed, applied at neck height — maximum torque on the receiver's balance. Head snap sell, feet leave ground at full sprint (the flip sell emerges when torque + stiffness drop rotate him), back bump.
- **What makes it read**: Stiff straight arm at neck height, attacker running *through*, receiver's head snapping back before his feet leave the mat, full rotation sell at speed. In silhouette: a horizontal arm, a body turning inside out.
- **Failure modes**: Arm too low → chest shove, he staggers but stays up. Arm too high/late → glancing blow off the forehead, attacker spins past off-balance. Too slow → he absorbs it, grabs the arm. Bail version mistimed → attacker lands on his own back next to a standing opponent.
- **Counters/escapes**: Duck under the arm (crouch state drops the neck below the line — timing skill), catch the arm into an arm-drag setup (counter-grip on the striking wrist), sidestep so the arm whiffs and momentum carries the attacker into ropes/corner.

### 2.2 Spear

- **Entry state**: Attacker `LOCOMOTION` sprint, crouched drive posture in final strides. Opponent standing or rising; classic read is opponent turning into it unaware.
- **Approach/momentum**: Full sprint, line through the opponent's midsection. Attacker lowers level (hips drop, shoulder forward) without losing speed — level change at sprint is the skill input. Closing speed plus attacker mass is the entire damage equation.
- **Grabs**: Optional wrap: both arms around the waist/thighs on contact converts impact into a drive-through tackle (extra metres of carry before the down). No-wrap version is pure impact: shoulder through, opponent folded and driven back.
- **Constraints**: Shoulder→midsection contact trigger above speed threshold. With wrap grips (waistband/hips), attacker and opponent become one system until ground impact breaks or holds the grips.
- **Release timing**: Wrap release on ground impact (or held for a mount/cover transition). Releasing early mid-drive dumps him short; holding through drives him into ropes/corner if geometry allows — environmental spears are free content.
- **Impact**: Waist fold sell (breath driven out, stamina crash), driven backward off feet, back/shoulders bump. Attacker lands on top or slides through by momentum.
- **What makes it read**: Level change at speed, shoulder buried in the midsection, opponent folded *around* the shoulder, both bodies travelling backward together. Silhouette: a horizontal attacker, a folded receiver.
- **Failure modes**: Too upright → chest-to-chest collision, both stagger (or attacker bounces off a heavier man). Too low → shoulder into thighs, a double-leg that becomes a scramble. Too slow → stuffed: he sprawls, hips back, attacker face-down under him.
- **Counters/escapes**: Sidestep (momentum carries attacker past into post/ropes), leapfrog (jump state over the drive line), sprawl counter-grip (hands on attacker's head/shoulders, hips back), knee lift into the drive line (contact trigger punishes the attacker).

### 2.3 RKO

- **Entry state**: Attacker `LOCOMOTION` run or standing jump; opponent standing, ideally bent forward or rising (head at grab height). Airborne version: attacker jumps, grabs head mid-air.
- **Approach/momentum**: Short run or standing leap; the momentum that matters is the attacker's falling body weight after the grab, plus any forward speed dragging the opponent off balance. Approach from front-side angle so the grab arm reaches the head without crossing his guard.
- **Grabs**: One arm wraps the head/neck (head grip point, forearm across the side of the neck — a headlock grip taken in the air). The grip must survive the catch: relative speed at grab moment versus grip strength is the make-or-break check. Second hand optional on the wrist to lock it (two-hand head control, stronger hold, slower setup).
- **Constraints**: Head grip + attacker's body falling to seated/back position. The constraint chain is arm→neck→opponent's spine: as the attacker drops, the opponent's head is pulled down and forward beyond his balance, and his own forward momentum (if chasing) adds to it.
- **Release timing**: The skill input. Hold through the drop: his face/chin drives into the mat beside the attacker's shoulder. Release early: he stumbles forward, head free, attacker lands alone. Release is also forced if grip load exceeds strength during the drop (heavier opponent, weak grip, bad angle).
- **Impact**: Face/chin→mat contact trigger; head snap and full-body collapse sell; attacker seated bump. Damage concentrated on head/neck.
- **What makes it read**: The airborne catch, attacker falling *away* while holding the head, opponent's head driven down in an arc, both landing in the same beat — attacker seated, opponent face-down. Silhouette: two bodies falling as one hinged shape.
- **Failure modes**: Grab whiff (hand past the head) → attacker lands on his back, exposed. Grip slips mid-drop → opponent stumbles over the falling attacker. Opponent too upright/tall → grab reaches shoulder, becomes a neckbreaker-ish drag or nothing. Attacker jumps too far → sails past, head grip tears free.
- **Counters/escapes**: Shove the attacker off mid-air (counter contact before grip sets), catch the grabbing wrist (counter-grip, prevents the wrap), stand tall and step back so the grab falls short, roll through on landing if protective reaction is fast (reduces damage, keeps him moving).

### 2.4 Swanton

- **Entry state**: Attacker elevated (top rope, ladder, apron, stage) or sprinting jump; opponent down on mat/table, or standing below. The owner's bail-created version: run, jump, tap B, flip onto the character.
- **Approach/momentum**: Height is stored momentum. Attacker jumps outward (not straight up — horizontal travel must cover the distance to the target), then bails with forward-flip spin input. Rotation speed managed by tuck/spread (1.3): full flip, land back-first across the opponent.
- **Grabs**: None during flight. Optional last-instant grab (his arm, the ropes) to adjust landing point slightly — a desperation save, grip load usually breaks it, which is correct.
- **Constraints**: Attacker's back/torso contact across opponent's torso. Contact area is large; force spreads. Table underneath breaks above threshold, absorbing force and changing both sells.
- **Release timing**: N/A. The timing skill is bail moment and tuck: bail too early, over-rotate to stomach landing; too late, under-rotate to feet/knees. Rotation is conserved — the player owns the landing orientation.
- **Impact**: Torso→torso contact trigger; opponent crushed sell (breath out, limbs splay), attacker back bump with roll-through if momentum remains. Missed Swanton = attacker back→mat/table full force, the classic self-destruction sell, damage to attacker.
- **What makes it read**: The flip silhouette against the lights, rotation completing exactly as the back lands across him, both bodies bouncing once together. From height it reads from anywhere in the building; that is the point of the move.
- **Failure modes**: Over/under-rotation (stomach or feet landing), short travel (lands on his legs/edge of table), long travel (overshoots, lands beyond him), opponent rolls away (empty mat, full self-damage). Standing-opponent version: he catches or sidesteps.
- **Counters/escapes**: Roll away (down-state roll, timing window scales with height — more height, more warning), knees up (down-state protective reaction: attacker lands on knees, damage reversed), catch into powerbomb position (standing, strong opponent, grip on attacker's torso mid-flip — rare, spectacular, physically earned).

### 2.5 Attitude Adjustment (fireman's carry throw)

- **Entry state**: Attacker standing, opponent standing bent or lifted from a waistlock. Setup grip phase is part of the move.
- **Approach/momentum**: Low speed; this is a positioning move. Attacker ducks under opponent's arm, drives shoulder into midsection (short lift), and stands up with opponent across shoulders. Momentum is vertical: leg drive lifting combined mass.
- **Grabs**: Two-hand positioning showcase: one hand grips wrist/forearm (controlling his upper body), other hand grips thigh/waistband (controlling his legs). Differential pull keeps him balanced across the shoulders; adjusting either hand repositions him for the throw direction.
- **Constraints**: Contact tripod (1.5): his torso across attacker's shoulders/neck, both grips holding, attacker's balance behaviour under offset load. `carry_balance_assist` tuned so a centred carry is stable, an off-centre carry wobbles visibly — the wobble is the drama and the warning.
- **Release timing**: Throw = push up with legs + pull down with wrist hand + release leg grip, rotating him off the shoulders to land back-first beside/behind attacker. Release order matters: leg grip first, wrist grip guides rotation, final release at apex of his arc. Holding too long dumps him on the attacker.
- **Impact**: Back→mat contact, full spread sell; attacker drops to knee/seated from effort (stamina cost scales with carried mass).
- **What makes it read**: The lift onto shoulders (he is horizontal, high, helpless), a beat of balance, then the rotation off and flat back bump. Silhouette: a T shape, then a falling plank.
- **Failure modes**: Lift fails (too heavy, grip slips) → he slides down attacker's back, both stumble. Carry unbalanced → attacker staggers, forced to dump him early or collapse under him. Throw mistimed → he lands on feet behind attacker (counter position) or on top of attacker.
- **Counters/escapes**: Elbow strikes to head during carry (counter contacts weakening grip/balance), slide down the back into a sunset-flip position, grip the ropes (world grip point — carry cannot move until broken), shift weight violently (struggle sell fighting `carry_balance_assist`).

### 2.6 Tombstone

- **Entry state**: Attacker standing, opponent bent forward or lifted from waistlock; the most positioning-heavy recipe.
- **Approach/momentum**: Slow, deliberate. Attacker lifts opponent inverted: head down at attacker's knees, legs up, held vertical. The lift is a two-stage physics problem: hoist to waist height, then rotate to inverted while grips walk to their final points.
- **Grabs**: Both arms wrap opponent's waist/hips (waistband + hip grip points), opponent's head secured between attacker's knees by contact, opponent's legs controlled against attacker's chest/shoulder by contact and one forearm. Grip strength versus inverted load is the central check; this is the hardest hold in the set and should feel like it.
- **Constraints**: Inverted vertical balance: combined centre of mass over attacker's feet, opponent's body a vertical column. Small balance margin by design — the held pause before the drop is tension the physics creates for free. Opponent struggle directly attacks the margin.
- **Release timing**: Drop = attacker falls to knees, driving opponent's head/shoulders toward mat, grips holding through impact to control depth. The controlled version stops his head short (worked impact, shoulders take it); the shoot version is a damage event the rules layer can flag. Release after impact for the cover.
- **Impact**: Head/shoulder→mat trigger, maximum head/neck damage in the set, full collapse sell, arms folded cover position emerges from attacker still holding the waist.
- **What makes it read**: The inversion, the vertical hold (he is upside down, still, doomed), the kneeling drop. Silhouette unmistakable: two bodies, one inverted, forming a single column that kneels.
- **Failure modes**: Inversion fails → he slides down attacker's front, both collapse in a heap. Balance lost during hold → attacker topples backward/forward with him (catastrophic, spectacular). Grip slip at drop → he crumples sideways instead of driving down.
- **Counters/escapes**: Kick legs to shift balance (struggle with leverage — his legs are the high mass), grip attacker's leg/ankle and pull (counter-grip attacking the base), slide down into a headscissors position, reverse the lift at waist height before inversion completes (strength contest on grip loads).

### 2.7 Chokeslam

- **Entry state**: Attacker standing, opponent standing; height/reach advantage helps and is physical (longer arm, higher grip point).
- **Approach/momentum**: Minimal approach; a step-in. The drama is vertical: lift by one hand, hold at height, slam. Attacker strength stat is a real input — grip and lift force limits scale with it, so a small wrestler attempting this on a giant fails physically, not by animation lockout.
- **Grabs**: One hand throat grip (special grip point: high hold strength for the attacker, stamina drain and struggle trigger for the opponent — he is being choked, his free hands claw at the gripping arm). Second hand optional on his back/waistband for the lift assist (two-hand version: easier lift, less iconic).
- **Constraints**: Throat grip + opponent's feet leaving ground as attacker extends arm and stands tall. Opponent's weight hangs from the grip constraint; load check runs continuously. His counter-grips on attacker's wrist/forearm reduce effective hold.
- **Release timing**: Slam = attacker drives arm down and steps in, adding his body weight to opponent's fall, release at or just after impact. Holding the grip through impact keeps him down for the cover; releasing at apex lets him bounce/roll away.
- **Impact**: Back→mat from full height, spread sell, breath-out stamina crash. Height is the damage: lift height is measured, not assumed.
- **What makes it read**: One hand, feet dangling, the held beat at the top, then the straight-down slam. Silhouette: a vertical line of two bodies, then a falling plank.
- **Failure modes**: Grip breaks during lift → he drops to feet, attacker exposed. Lift stalls at half height (too heavy) → struggle on the ground, grip fight. Opponent too tall → grip point unreachable, hand slides to chest (becomes a shove).
- **Counters/escapes**: Two-hand grip break (both his hands on attacker's wrist, force contest), kick to midsection during lift (contact weakening grip), eye rake/headbutt at close range (rule-flagged), drop weight suddenly (dead-weight sell increasing grip load past limit).

### 2.8 Rock Bottom / uranagi

- **Entry state**: Attacker side-on to opponent, both standing; classic setup from a waistlock or after ducking a strike.
- **Approach/momentum**: Short step-in and hip placement: attacker's hip against opponent's side, then lift-and-sweep. Momentum is rotational: opponent rotates backward over attacker's hip as his legs are swept.
- **Grabs**: Two-hand positioning: one arm wraps neck/head (head grip, forearm across chest), other hand grips waistband/back. The neck hand controls his upper body arc; the waist hand lifts.
- **Constraints**: Hip contact as fulcrum, both grips, attacker's leg sweep contact behind opponent's legs removing his base. Remove the sweep and he steps out; remove the neck grip and he rotates free.
- **Release timing**: Drive through: attacker falls backward/sideward with him, grips holding through impact for the cover, or release at impact for the roll-away sell. Uranagi variant: higher lift (opponent fully airborne, horizontal) before the drive — same recipe, more lift force, later release.
- **Impact**: Back/shoulders→mat with attacker's weight following through on top; spread sell, head whiplash from the arc.
- **What makes it read**: Side-by-side stance, the sudden lift-and-arc, both falling backward together with attacker on top. Silhouette: two bodies hinged at the hip, rotating as one.
- **Failure modes**: Hip too far → lift becomes a drag, he stumbles but stays up. Sweep missed → he plants feet, both wrestle in the clinch. Neck grip slips → he rotates out to his feet behind attacker.
- **Counters/escapes**: Elbow to head in the clinch, grip the ropes, hip block (drop weight, widen base — balance behaviour), counter-grip on attacker's neck arm converting to a DDT position (both falling forward instead).

---

## Part 3 — Implementation order and test criteria

### Order (which moves first, and why)

1. **Clothesline** — No grips, pure momentum + contact trigger + sell. Proves locomotion momentum, strike contact, head-snap sell and balance kill. If this does not read, nothing else will.
2. **Spear** — Adds level change, wrap grips, drive-through. Proves closing-speed damage and two bodies travelling as one system.
3. **Swanton** — Proves jump, bail, spin control, height-as-momentum, landing resolution, and the missed-move self-damage sell. The owner's signature example; also the purest bail test.
4. **RKO** — Adds airborne grab and release timing. Proves grip catch at relative speed and falling-weight leverage.
5. **Rock Bottom / uranagi** — First standing two-hand positioning move, but low lift. Proves clinch grips, hip fulcrum, leg sweep.
6. **Attitude Adjustment** — First full carry. Proves lift, shoulder contact tripod, carry balance, throw release order.
7. **Chokeslam** — One-hand lift with strength gating. Proves throat grip special-case, hanging load, height-measured damage.
8. **Tombstone** — Hardest hold, smallest balance margin, inversion. Built last because it needs every system above tuned: grips, carry balance, struggle, controlled drop.

Each step adds exactly one new system demand, so when something breaks, the new demand is the suspect. Striking before grabbing, grabbing before carrying, carrying before inverting.

### Test criteria per move (video proof standard)

A move is **prototyped** when all of the following are on video, checked by eye before sending, movement shown as video never still frames:

1. **Clean execution** at correct setup: reads in silhouette from hard-camera distance, no interpenetration, no floating, feet/ground contact honest, sell matches impact.
2. **Speed/height scaling**: the same recipe at low and high momentum (or height) producing visibly different, physically sensible outcomes — stagger versus flip, stuffed versus driven through.
3. **Failure mode**: at least one honest failure (whiff, slip, stuffed, missed) with its sell and recovery — failure must look like wrestling, not like a bug.
4. **Counter/escape**: at least one counter from the recipe list, executed by the receiving body.
5. **Repeatability without sameness**: three consecutive executions that all read as the move and are visibly not identical — proof it is created, not replayed.
6. **Weight-class check** where relevant (lifts/carries): success on a light opponent, struggle or failure on a heavy one, from mass alone.

A move is **done** when the owner has seen the video and approved the read. Percentages on the board move only then, with denominators stated (moves prototyped x/8). Tuning values that produced the approved video are committed with the recipe; a video without its recipe parameters is not proof, it is a trailer.
