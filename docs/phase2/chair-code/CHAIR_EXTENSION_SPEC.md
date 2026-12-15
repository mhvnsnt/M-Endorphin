<!-- Lane L, phase 2 chair-code insight. Coordinator: land as
     docs/CHAIR_EXTENSION_SPEC.md in mhvnsnt/M-Endorphin; refines
     Lane K WEAPONS_PROPS_SYSTEM.md §7, Lane J ARENA_SYSTEM.md
     §4.6/§6. -->

# Chair Extension Spec — wire the base set-up state, extend past it

Date: 2026-12-15 (owner insight 11:48 CST, Lane L)

Basis: CHAIR_CODE_FINDINGS.md. The set-up chair state exists in
retail (owner observation: announce-table chairs sit up, slam onto
set-up chair knocks it down; held data: `Chair_o.hkt` open body on
all 7 chair variants, `9451_Chair_Open`, `0012_Commentators_chair`).
Missing in retail is the player side. This spec therefore has two
halves with separate board rows: **base wiring** (reproduce the
retail state faithfully) and **beyond-base extension** (player
set-up action mirroring the table-setup input family, step-up /
run-up / jump-off, knock down, pick up, re-set repeatedly).
Beyond-base never inflates base percentages. Status tags as Lane K:
[HELD] / [EXTRACT] / [FETCH] / [TUNE]. Every number not sourced
below is [TUNE] and labelled in code/data, never quoted as retail.

## 1. Base wiring (base-exact, lands first)

States, from held bodies (findings E1/E2/E12):

- `FOLDED` — `Chair.hkt` body: 1 body, 4.08 kg, 10 shapes [HELD].
  Carry/weapon/drop behaviour per Lane K §7 base (grab, swing,
  throw, dent). Dropped folded chair is a live rigid body.
- `SET_UP` — `Chair_o.hkt` body: 1 body, 4.08 kg, 3 shapes [HELD];
  open geometry [EXTRACT C1]. Standing on four feet, seat platform,
  backrest up. Spawns this way at announce area (placement
  [EXTRACT C2]; prop identity `0004`-open vs `0012` vs `9451` to
  confirm — wiring uses whichever C2 proves, geometry cross-checked
  against `9451_Chair_Open`).
- `KNOCKED_DOWN` — set-up chair tipped/fallen by impulse: body slam
  onto it (owner-observed retail behaviour), running body clipping
  it, thrown prop, kick. Solver decides fall direction and whether
  it lands open, folded shut, or on its side; no scripted fall.
  Hinge state preserved as physical state, not a flag reset.
- `DENTED/BROKEN` overlay — `Chair_b.hkt` (3 shapes) / `Chair_bb.hkt`
  (0 bodies) tiers [HELD files, semantics EXTRACT C4]: dent
  accumulation from chair shots and slams deforms collision, lowers
  remaining threshold; broken chair loses seat platform.
- Slam-onto: body landing on `SET_UP` chair = contact impulse vs
  support polygon + break record (749-record set, chair rows
  [EXTRACT C4]): chair tips, slides, folds, dents or breaks by
  numbers; receiver damage/stiffness effect from held damage
  presets [EXTRACT], [TUNE] scaling until decode. Same move can
  knock it down clean one time and break it the next (11:26
  unpredictability standard).

Base proof obligation: announce-area chairs sitting up at match
start exactly as retail placement (C2), slam onto one, it falls —
video, §8 item 1. That is the base row; nothing beyond-base counts
toward it.

## 2. State machine (base + extension, one machine)

`CARRIED_FOLDED → UNFOLDING → SET_UP → STEP_UP_PLATFORM →
KNOCKED_DOWN → PICKED_BACK_UP → (CARRIED_FOLDED | UNFOLDING …)`
with `DENTED/BROKEN` overlay on every state. Lane K §7.1 machine
stands; Lane L adds: `SET_UP` is reachable three ways — arena
placement (base), thrown chair landing open (emergent, solver),
player set-up action (beyond-base, §3) — and all three produce the
identical physical state. No "player chair" special case: a chair
set up by hand is indistinguishable from the announce-area chair,
can be slammed onto, knocked down, picked up and re-set by anyone,
repeatedly, until broken. Re-set loop is unlimited while the chair
survives; damage persists across cycles (never a fresh prop).

Transitions are physics + interaction, never timers: unfold
interrupted by a hit drops a half-open chair that clatters and may
land open or folded by solver; set-up on slope/debris/another prop
may rock, slide or collapse immediately (honest failure, same rule
as Lane K §5.2 table setup).

## 3. Beyond-base: player set-up action (mirror table setup)

- **Input family:** same interaction family as retail set-up-table:
  contextual prop-interaction prompt while holding/adjacent to the
  folded chair (exact retail record [EXTRACT C5]; if C5 finds the
  interaction is compiled-code-only, mirror the observed prompt/
  input pattern and label the mirror, never claim a decoded
  record). One input, context decides: holding folded chair →
  set up; adjacent to knocked-down chair → pick up / re-set;
  adjacent to set-up chair → fold-and-carry or knock down is
  physics, not a prompt. Prompt text labelled on HUD (controls
  stay readable — standing rule).
- **Unfold guide:** hand IK to grip slots (PropConfig 69 [HELD],
  chair slots [EXTRACT C3]) driving hinge open; guide clip from
  held chair-handling move data if C5/W4 finds one, else two-hand
  unfold built on the HFF grab layer, labelled beyond-base design.
  No teleport-to-standing: feet plant, chair stands only if the
  four feet land within support polygon on the surface.
- **Facing/placement:** chair faces away from player by default
  (seat toward opponent side is the spot setup), player can rotate
  during unfold by movement input [TUNE]; placement spot is where
  the player stands — set it up in the ring, on the apron, on a
  table, bridging chairs: solver judges all of it.
- **Counterplay:** opponent can kick/shove the chair mid-unfold,
  grab it, or hit the player; setup is a commitment with a window,
  same as table setup. AI uses the same action (combat AI track,
  Lane J) — set-up chair spots are AI-reachable, not player-only.

## 4. Beyond-base: step-up / run-up / jump-off (IK + physics)

Per Lane J §6 entry 1–2 and Lane K §7.2, tightened:

- **Foot plant:** run/walk at set-up chair → foot IK target = seat
  centre (geometry [EXTRACT C1]; seat height/footprint from
  `Chair_o` shapes, [TUNE] until C1). Plant quality from actual
  foot position vs seat polygon: centred = stable step, momentum
  preserved; off-centre/edge = chair tips or slides under the step,
  stumble/whiff behaviours (Lane I), chair ends knocked down.
- **Load:** body weight through seat vs chair stability: standing
  on seat = balance zone (small support polygon, backrest is a
  handhold/grab target); two bodies on/through one chair, jump
  landing on seat, or dented chair under step = collapse decision
  from numbers [TUNE bands until C4], never move-name scripted.
- **Jump-off entries:** from seat, dive/jump entry into destination
  move guide (Lane G catalogue: Swanton-class, splash, clothesline,
  rana, dropkick) with entry height/speed/angular momentum from
  actual physics; push-off impulse tips/slides the chair backward
  (honest cost — chair rarely survives its own spot standing).
  Chair-to-springboard chain (seat → rope foot plant → dive, Lane J
  §6 entry 2) included; mistimed plant = slip, chair down, bail.
- **Seated victim:** opponent seated/placed on set-up chair changes
  catch targets (Lane J §6.4); moves onto seated opponent drive
  chair tip/break by impulse; seated opponent can be whipped off,
  chair kicked out from under them (constraint release + fall
  behaviours), or chair folded onto them (trap, Lane K §7.2).
- **Run-up use:** chair as run-up step mid-sprint (no stop): plant
  window scales with speed [TUNE]; faster = more height carried,
  worse plant tolerance. Failed run-up is a trip over a knocked
  chair, not a canned fall.

## 5. Knock down, pick up, re-set loop

- Knock down: any impulse past tip threshold — slam onto, kick,
  thrown weapon/prop, body clipping at speed, opponent shake while
  someone stands/seated on it. Direction/landing from solver.
- Pick up: grab from knocked-down by any grip slot; re-fold to
  carry (weapon again) or straight to re-set (§3) without full
  carry. Broken debris (leg/seat fragment) grabbable as weapon
  with own mass (Lane K §3).
- Re-set repeatedly: loop §3→§4→knockdown→pickup→§3 with damage
  accumulation visible (bent legs = wobbly set-up, reduced tip
  threshold; cracked seat = step-up collapse risk). Match-long
  chair story is a feature: the same chair set up five times is
  not the same chair the fifth time.

## 6. Numbers: held vs tune

Held: chair mass 4.08 kg (motorcycle chair 10.0 kg); body/shape
counts per variant (findings E1); PropConfig raw fields (E7,
semantics unproven). [EXTRACT]: seat geometry/support polygon
(C1), placement (C2), grip slots (C3), break/dent thresholds (C4),
table-setup input record (C5). [TUNE] until extracts land: tip
thresholds, seat load limit, plant tolerance, unfold duration,
run-up window. All [TUNE] values labelled in data files with the
job that replaces them.

## 7. Board rows (replace Lane K §10 chair rows)

Pipeline: held → decoded → wired → video-proven; headline % =
video-proven / denominator; documents move nothing; rows seed 0%.

| Row | Denominator (100% =) | Held | Decoded | Wired | Video-proven |
|---|---|---|---|---|---|
| Chair base (grab/swing/throw/dent, folded) | 4 chair props (0004/4313/4323/4328) | 4 mapped | 0 | 0 | 0 |
| Chair set-up state (base: open body, announce placement, slam-onto knockdown) | 1 state + placement set (C1/C2 finalise count) | `Chair_o` ×7 variants, `9451`, `0012` | 0 | 0 | 0 |
| Chair player set-up + step-up/run-up + re-set (beyond-base) | 1 interaction system (§3–§5) | n/a | design only | 0 | 0 |

Lane K row "Chair setup (beyond-base) | 1 setup state machine" is
retired into rows 2–3 above; coordinator recomputes, change logged
(Lane F rule 5), never quietly edited.

## 8. Proof video spec

Video, checked by eye, conditions labelled on screen (prop, state
sequence, base vs beyond-base). Clean / degraded / failed /
interrupted runs — success-only proof does not count.

1. **Base:** match start, announce-area chairs sitting up; slam
   opponent onto set-up chair → chair falls (2 runs: tips clean /
   dents-or-breaks); running body clips set-up chair → knockdown.
2. **Base:** folded chair grab/swing/throw/dent (Lane K §11 item 2
   base half); thrown chair landing open standing (emergent) if
   it occurs, labelled emergent not scripted.
3. **Beyond-base set-up:** carry folded → player set-up action
   (prompt visible) → standing; interrupted unfold (hit mid-setup,
   half-open clatter); set-up on uneven surface fails honestly.
4. **Beyond-base step-up:** step-up dive clean / chair slides /
   chair tips (3 runs); run-up jump-off; chair-to-springboard
   clean + mistimed slip; seated-victim spot + chair kicked out.
5. **Re-set loop:** knock down → pick up → re-set → knock down →
   re-set, same chair, damage visible by final cycle; broken
   chair refuses platform (seat collapse under step).

## 9. Ranked next steps

1. C1 `Chair_o` geometry + C2 placement (findings §6) — base row
   denominator finalises, seat numbers stop being [TUNE].
2. Wire base states (§1) in prototype; §8 item 1 video.
3. C5 table-setup template → player set-up action (§3); §8 item 3.
4. Step-up/run-up IK (§4) on Lane J §6 entry system; §8 item 4.
5. Re-set loop + damage persistence (§5); §8 item 5; AI set-up use.
