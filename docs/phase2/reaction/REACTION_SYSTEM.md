<!-- Lane I, phase 2 reaction. Coordinator: land as docs/REACTION_SYSTEM.md
     in mhvnsnt/M-Endorphin. Core system addition; extends
     DYNAMIC_MOVE_LAYER.md §3A stiffness, §4 variation, §5 interrupts,
     §6 behaviours; MOVE_IK_CATALOGUE.md signatures;
     MOVE_CREATION_SYSTEM.md §1.7 sells. -->

# Reaction System — the receiver's answer is computed, never canned

Date: 2026-12-15 (owner expansion 11:26 CST, Lane I)
Repo home when landed: `mhvnsnt/M-Endorphin` `docs/REACTION_SYSTEM.md`

## 0. The law this system exists for

**No move has one reaction.** A clothesline does not fire "the
clothesline sell." The receiver's body answers the actual contact:
where it landed, how hard, from which direction, how stiff or loose
he was, how balanced, how tired or hurt, and where he was standing.
Change any driver and the reaction changes — continuously, not by
swapping to a different canned clip. Build target, owner's terms:
real unpredictability, where a perfectly planned sequence playing
out exactly as intended feels like a miracle / Rube Goldberg moment
of skill, planning, randomness or luck.

Two hard rules inherited, unchanged:

1. **No hand-tooled targeting.** Reaction IK targets (brace hands,
   catch grips, head tuck, clutch points) come from real source
   data — held 2K sell/role clips, Endorphin behaviour catalogue,
   standing-source fetch jobs — checked side by side. The reaction
   system decides *how hard and how long* the body follows those
   targets; it never invents where hands go.
2. **No random clip pick.** Variation is continuous physics
   parameters and thresholds. The only randomness allowed is the
   honest kind already in the sim: exact contact geometry, timing,
   and solver detail. If two identical setups produce different
   outcomes, the log must show which driver differed; unexplained
   difference is a bug, same class as an unlogged stiffness slide
   (§3A.6).

Status tags as in MOVE_IK_CATALOGUE: **[HELD]** documented from held
data, **[EXTRACT]** in the held bank but not yet extracted per-move,
**[FETCH]** named fetch job, **[TUNE]** proposed tuning range, not
retail data, never quoted as such.

## 1. Inputs: the five driver groups

Every reaction is computed from these, sampled at contact and
updated through the reaction (drivers keep moving; the reaction is
a live negotiation, not a decision made once at impact).

| Driver group | Measured from | What it changes |
|---|---|---|
| **Contact** | Contact point on receiver (body part + offset from centreline), force/impulse, direction vs. receiver facing, contact area (forearm bar vs. shoulder vs. boot), duration (strike vs. sustained drive) | Which chain breaks first (neck/spine/hips/legs), torque on balance, spin vs. fold vs. drive-back |
| **Momentum** | Closing speed, attacker mass, receiver velocity (running into it / retreating / stationary), angular momentum already on receiver | Total energy the reaction must absorb; flip vs. stagger vs. absorbed |
| **Stiffness state** | Receiver per-joint `s` on §3A spectrum at contact (stiff-authored 0.85–1.00 / dynamic-active 0.35–0.84 / ragdoll 0.00–0.34 [TUNE]), brace anticipation (saw it coming or not) | Whether force transmits through a braced body (driven back, stays up) or folds a loose one (crumple, flip) |
| **Balance** | Centre of mass vs. support polygon, foot placement, base width, one foot planted vs. both, mid-step vs. set | Recovery margin: catch/stumble window vs. already falling |
| **Fatigue / damage** | Stamina, accumulated damage by body part, sell state, consciousness (§3A.2 ceiling: `s_max` 1.0 fresh → ~0.65 gassed → ~0.35 rocked → 0 KO [TUNE]) | Caps stiffness, balance recovery rate, protect speed; same hit late in a match sells bigger |
| **Position / zone** | Ring zone (centre / ropes / corner / apron / outside), distance to ropes/post/floor edge, height (standing / kneeling / grounded / airborne), nearby bodies/props | What the reaction can hit, catch, rebound off or fall from; apron/floor changes damage and outcome set |

## 2. The outcome spectrum

Outcomes are regions of one continuous response, named for design,
tuning and on-screen proof labels — same convention as §3A states.
A single reaction usually passes through several (brace → stumble →
catch → recover; or spin sell → ragdoll → writhe → get-up race).
Blends are normal; a reaction that jumps regions without passing
through the physics between them is a glitch.

| Outcome | Physical signature | Typical driver shape |
|---|---|---|
| **Brace / absorb** | Receiver stiffens into contact, feet plant, body gives centimetres, stays in place or steps back under control | Low–mid impulse, saw it coming, fresh, set base, contact on chest/shoulder (not neck) |
| **Catch** | Hands/arms intercept: catch the striking arm, grab ropes, post a hand on mat/apron, catch self on attacker | Reachable grip/support inside reaction window, enough stiffness left in arms, awareness high |
| **Stumble / stagger** | Balance lost but recoverable: backward/sideways steps, arm windmill, rope grab, stunned sway (weak balance + loose arms) | Mid impulse or off-centre contact, balance margin exceeded but recovery rate still wins |
| **Spin sell** | Off-centre torque rotates receiver around vertical axis; he turns out, falls side/back or staggers around | Contact offset from centreline, glancing angle, one foot planted as pivot |
| **Flip sell** | Torque at neck/upper body + feet leaving mat rotates receiver backward (inside-out); full rotation at speed | High impulse at neck height, attacker running through, receiver loose or caught mid-step |
| **Fold / crumple** | Struck chain collapses in place: waist fold (midsection), knees buckle, drops to knees/seated without travelling | Contact low (midsection/legs) or stiffness ceiling collapsed by fatigue/damage; momentum absorbed by folding, not travel |
| **Drive-back / launch** | Receiver travels: driven into ropes/corner, launched off feet, thrown body in flight | High momentum, braced body transmits force, or grip/drive sustains contact |
| **Ragdoll** | Guide released whole-body; fall behaviours (brace/protect/writhe) at low strength scaled by consciousness; pure limp only KO/dead-weight | Impulse past KO threshold, or accumulated damage; §3A ragdoll region |
| **Recover** | Stiffness ramps back up (§3A recovery slide): shake-off, roll-through, kip-up (fresh/athletic), push-up get-up, rope-assisted rise | Balance regained, fatigue/damage allow; speed/style from stamina parameters [HELD role clips: get-ups/sells/stumbles in anim26_20_roles] |

### 2.1 Selection physics (continuous, thresholded)

The response is computed per joint chain, then summarised — same
per-joint-first rule as §3A.1. Working model [TUNE until source
data seeds it; held seeds noted]:

1. **Impulse per chain.** Contact impulse `J` (closing speed ×
   effective mass) is distributed to the struck chain (neck/spine,
   midsection, legs) by contact point. Each chain has a stiffness
   drop response: `Δs ∝ J / (chain mass × current s)` — a braced
   chain dents, a loose chain collapses.
2. **Torque vs. balance margin.** Contact height × horizontal force
   = overturning torque. Compare against balance margin (CoM to
   support-polygon edge × weight) and recovery torque (balance
   controller strength × fatigue ceiling). Torque < margin →
   brace/absorb. Margin exceeded briefly → stumble, recovery race.
   Torque sustained / feet leave mat → flip, spin (if offset) or
   drive-back (if centred and braced).
3. **Offset decides spin.** Lateral offset of contact from
   centreline × impulse = yaw torque. Past [TUNE] threshold with a
   planted pivot foot → spin sell; centred contact → fold/flip/
   drive-back family instead.
4. **Fatigue/damage scale everything.** `s_max` ceiling (§3A.3)
   caps brace stiffness and recovery torque; part damage lowers
   that chain's collapse threshold (a worked-over neck folds to a
   clothesline a fresh neck braces against).
5. **Zone truncates and redirects.** Ropes behind receiver convert
   drive-back into rebound (reaction continues off the ropes);
   corner converts to trapped sell; apron edge converts stumble
   into floor fall; grounded receiver removes brace/stumble from
   the set entirely (see grounded family, MOVE_FAMILY_COVERAGE).
6. **KO threshold.** Head/neck impulse past threshold, or damage
   total past limit → whole-body ragdoll release (0.03–0.10 s ramp,
   §3A.3), behaviours scaled by consciousness. Threshold values
   [TUNE]; damage-side reference held: move-damage index 2,136 rows
   with head/body/arm/leg damage, KO chance fields (crosswalks,
   unjoined to CAM records — join key does not exist in files,
   stated plainly, never fuzzy-joined).

Every threshold crossing is logged with its drivers in proof runs.
A reaction outcome with no logged driver path is a bug.

## 3. Reference case: Clothesline / Clothesline From Hell

Attacker signature per MOVE_IK_CATALOGUE §1: striking arm extended
stiff, level, shoulder height, elbow locked, forearm/upper-arm is
the weapon; attacker line passes beside receiver centreline;
attacker runs **through** contact. Clothesline From Hell = same
signature at maximum entry speed/momentum (sprint band, rope-rebound
return, heavier attacker) with the arm at full stiffness — the
difference is driver magnitude, not a different move or a different
canned sell. That is the whole point of the reference case.

### 3.1 Worked spectrum (same move, drivers varied)

| Run shape | Entry speed | Arm height / contact point | Receiver stiffness / fatigue | Computed reaction |
|---|---|---|---|---|
| A. Clean full-speed (From Hell shape) | Sprint, rope rebound | Neck height, centred on neck | Dynamic-active, mid-step, fresh | Neck chain drops first, spine/hips lag a beat (inside-out read), feet leave mat, **flip sell** → ragdoll through landing, protect scaled by awareness, writhe/get-up race |
| B. Same speed, receiver braced | Sprint | Neck/upper chest | Stiff-authored brace, set base, saw it coming, fresh | Force transmits: **drive-back** into ropes, rebound, stumble recovery; attacker arm/shoulder dented into dynamic-active, follow-through bent. Big sell, no flip — he was ready |
| C. Arm slightly low | Run | Upper chest/sternum | Dynamic-active | Torque lower, contact area bigger: **stagger/stumble** backward, arms windmill, catches ropes or recovers; shove-class sell, counter window opens |
| D. Arm high / glancing | Sprint | Forehead / side of head, offset from centreline | Any | Yaw torque dominates: **spin sell**, receiver turns out and falls side-on or staggers around; attacker momentum carries past, balance catch, both recover facing changed directions |
| E. Late match, receiver gassed | Jog–run (attacker tired too) | Neck height, centred | `s_max` ~0.65 ceiling, damage accumulated | Same contact that braced in run B now **crumples**: knees buckle, fold to mat, slow protect, long down sell. Fatigue is visible in the reaction, not a stat popup |
| F. Receiver catches the arm | Run | Forearm arrives, receiver hands up | Stiff arms, awareness high, fresh | **Catch**: grip forms on striking wrist/forearm (breakable constraint), clothesline converts to arm-drag / armbar entry / short-arm struggle; attacker momentum now works against his own shoulder |
| G. Ducked | Sprint | Arm passes over head | Receiver crouch drops neck below line | **Whiff**: no contact, attacker runs through into ropes/corner stumble; receiver recover-to-counter window (§5). The miss is a reaction outcome too |
| H. Apron/ropes variant | Run along apron or receiver at ropes | Neck height | Balance margin tiny (apron) or ropes at back | Stumble truncates into **floor fall** (apron) or rebound sell (ropes); zone, not force, decides the ending |

No row is a clip. Each is the same computation with different
driver values, and intermediate values give intermediate reactions
(half-flip to seated, spin into rope catch, brace that fails late
into crumple). Source-data state: clothesline family clips
[EXTRACT] in held 2K bank; sell/role reaction clips [HELD] in
anim26_20_roles (451 role clips: sells, stumbles, knockdowns,
get-ups — verified in local zip, ANIMATION_BANK_COUNT.md);
per-effector reaction IK curves [EXTRACT]; GTA/Euphoria
brace/stagger/protect behaviour reference [FETCH] via standing
jobs; Endorphin LE behaviour catalogue [HELD local, catalogue job
open].

### 3.2 Reaction IK signatures (receiver side)

Per outcome, the receiver's IK signature — the mirror of the
attacker's move signature. Targets from source data; stiffness
profile from §3A.

| Outcome | Head/neck | Arms/hands | Spine/hips | Legs/feet |
|---|---|---|---|---|
| Brace | Chin tuck, neck stiffens into contact | Forearms up guarding, or post on attacker | Spine stiff-authored, hips drop, lean into force | Feet plant wide, stagger step back under control |
| Catch | Head turns toward grip | Hands target striking wrist/forearm, ropes, or mat post (hand rule: arm IK within 5 cm of partner [HELD]) | Rotates toward caught side | Pivot step, base widens |
| Stumble | Head loose, gaze searching | Windmill / reach for ropes (grab-for-support behaviour) | Dynamic-active sway, CoM chasing support | Recovery steps, toe-plant rule [HELD: toe <3 cm, <0.15 m/s → two-bone solve] |
| Spin sell | Head whips with rotation | Arms trail/flail by angular momentum | Yaw rotation, spine twists then releases | Pivot foot planted, other foot leaves mat |
| Flip sell | Head snaps back first, chin tuck late for landing | Arms splay, late protect | Spine arches, hips lag then follow (inside-out) | Feet leave mat, legs trail over |
| Crumple | Head drops | Clutch struck part (damage sell) or post to mat | Waist fold or knees buckle, vertical collapse | Knees/seated, no travel |
| Ragdoll | Behaviour guide only: tuck/protect scaled by consciousness | Brace/protect at low strength, or limp (KO) | Released; joint limits + contacts dominate [HELD 2K22 ragdoll limits/motors as seed] | Released; landing shape from momentum |
| Recover | Head up, gaze to opponent | Post, push-up, rope pull, kip-up arm swing | Stiffness ramp ragdoll→dynamic→stiff (§3A) | Roll to feet / push-up / rope-assisted rise by fatigue |

## 4. Interrupt and chain: reactions are not dead time

A reaction is a live state with exits, per DYNAMIC_MOVE_LAYER §5:

- **Counter out of reaction:** catch (run F) is already a counter
  entry; stumble recovery can convert to strike/grapple as soon as
  stiffness ramps back through dynamic-active with a grip or
  contact available; duck (run G) opens the whiff-punish window.
- **Chain into next move:** attacker reads the reaction outcome and
  chains — flip sell → cover/pin attempt or grounded follow-up
  (stomp/elbow drop family); drive-back to ropes → rebound
  clothesline again or corner trap; crumple to knees → headlock/
  DDT-class entry; catch struggle → arm-drag, short-arm
  clothesline, or grip tear-out. Chain availability is computed
  from the actual end state (positions, grips, stiffness), never
  from a combo table alone.
- **Reaction interrupted:** a second contact during stumble/flip
  recomputes from current drivers (mid-air catch into powerbomb,
  stumble into ropes rebound into spear). No reaction locks the
  body out of physics.
- **Grip reactions:** in grapple/lock-up families the same system
  runs on grip force instead of strike impulse: grip tear, slip,
  dead-weight drop, and struggle are reaction outcomes of the
  lock-up (MOVE_FAMILY_COVERAGE §1).

## 5. Proof spec (what counts as proven)

Movement proof is video, checked by eye, drivers labelled on
screen from actual sim values (not hand-typed captions):

1. **Same clothesline, 5+ runs, visibly different reactions.**
   Minimum set: flip sell (A), braced drive-back (B), low-arm
   stumble (C), glancing spin sell (D), gassed crumple (E). Catch
   (F) and duck/whiff (G) as runs 6–7 when grip/duck inputs land.
   Each run labelled with its drivers: entry speed band, contact
   point, receiver stiffness state + fatigue, zone.
2. **Continuity check:** one sweep run series varying a single
   driver in small steps (e.g. arm height neck→chest, or receiver
   fatigue fresh→gassed) showing the reaction morphing through
   intermediate blends, not snapping between canned sells.
3. **Repeatability without sameness:** three near-identical setups
   read as the same move, visibly not identical in detail, driver
   logs showing why.
4. **Chain proof:** one reaction chained live (catch → arm-drag, or
   crumple → grounded follow-up) and one reaction interrupted
   (stumble → ropes rebound → counter), no state reset.
5. **Side-by-side source check:** reaction shapes compared against
   held sell/role clips (anim26_20_roles) and extracted clothesline
   receiver clips; differences named, not hidden.

Percentages for the reaction system move only on this video proof,
denominators stated (outcomes proven x/9, reference runs x/7).
Until then the system is design-complete, 0% video-proven — stated
plainly on the board.
