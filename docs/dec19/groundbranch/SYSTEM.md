# Ground-hit branch expansion — system (Dec 19, 2026)

Owner: expand ground-hit branches/physics/reactions beyond 2K26, unpredictable
by match state and how the hit lands; poor-branch moves get more.

## Rule of the system
The move's source core plays intact through ground contact. At contact, the
branch is chosen by match state + landing, not by a fixed per-move sell.
Source branches first: near neutral state the move's own held defender-down
sell wins. Created branches are labelled CREATED and take over only when
state pushes. Poor-branch moves get more: created-branch weight multiplier
`1 + 0.35 * max(0, 5 - source_def_down_branches)`, scaled by state extremity
so neutral state still plays source (1-branch move x2.4 at full extremity,
6-branch move x1.0 — rich moves stay source-led).

No retail stamina/damage/trigger values are held in any clip/file (census
Dec 19); all thresholds are our system, labelled CREATED. Surface
restitution/friction are labelled estimates (no 2K surface values held).

## Selector inputs (`ground_branch_selector.py`, `MatchState`)
- Defender: stamina, accumulated damage, prior big moves (60 s), same-move
  repeats, seconds since last knockdown.
- Landing: v_down, v_horiz (measured at contact when held), impact angle
  (tilt from flat), asymmetry (shoulder/hip-first torque), attacker
  follow-through momentum.
- Place: surface (mat/apron/floor/steps/table/barricade — restitution +
  friction), distance to ropes, near-apron flag.
- Move: held census branch counts (total + defender-down).

Scoring is physical, with hard gates (impossible branches are out, not just
unlikely): kip-up only fresh/low-damage/on mat; roll-through needs horizontal
momentum; roll-to-apron needs momentum + ropes close, else prone crawl;
bounce-sit needs a live surface + hard hit; ragdoll needs tone gone
(stamina <= 0.28) and torque (asymmetry or near-zero stamina) — with tone
left he catches into a side clutch instead; symmetric wrecked landing sprawls
flat, it does not flop. Near-ties (within 0.35) draw by seed so identical
states can still land differently; a clear state winner always wins.
Yaw/spin is earned only: ragdoll/side-sprawl yaw = 38deg x asym x (1-stamina),
never random.

## Branch catalogue (1 source + 9 created)
| branch | origin | state that earns it | get-up |
|---|---|---|---|
| SOURCE SELL | SOURCE | near-neutral state | ~4.5 s base |
| FLAT SPRAWL | CREATED | wrecked, symmetric, dead surface | ~6 s |
| ROLL-THROUGH | CREATED | horizontal momentum + fresh tuck | ~1.2 s, already moving |
| BOUNCE-SIT-UP | CREATED | hard flat mat hit, core left | seated, ~2.5 s |
| RAGDOLL LOOSE | CREATED | no tone + shoulder-first torque | ~8 s, longest |
| SIDE SPRAWL CLUTCH | CREATED | asymmetric + damaged, tone left | ~5 s |
| SEATED CLUTCH | CREATED | damage high, tone left, can't stand | ~4 s |
| PRONE CRAWL TO ROPES | CREATED | hurt near ropes, no momentum | trades time for position |
| ROLL TO APRON | CREATED | near ropes + momentum toward apron | out of pin range |
| KIP-UP GET-UP | CREATED | fresh, low damage, mat spring | immediate |

Get-up timing (`get_up_seconds`): branch base x (0.55 + 1.5 damage +
0.9 (1-stamina) + 0.12 prior big moves), x1.25 if knocked down again within
6 s of rising. Roll/bounce/sit/sprawl/kip are the timing ladder: fresh =
up in ~1 s, wrecked ragdoll = down ~8 s+ scaled.

## Physics of the branch (proof sim, `build_proof.py`)
Post-contact only. Damped-spring DOFs (whole-body pitch/roll, torso, arms,
legs); stiffness/damping from stamina = muscle tone. Mat bounce amplitude
from surface restitution x v_down. Travel is explained, never sliding:
roll-through/apron travel = R x theta (rolling-coupled), sprawl/ragdoll =
friction-decay flop (friction from surface), crawl = directed travel to
ropes away from attacker. Floor clamp: no joint below 0.045 m in created
branches. Segment lengths exact (rotations only).

## Census coverage before/after (`census_coverage.py`)
Universe 715 motion+name groups / 1,449 paired branches. Defender-down
source branches per group: 0:230, 1:337, 2:85, 3:35, 4:16, 5:11, 6:1
(148 groups >=2, 246 multi-branch — census Dec 19).

- BEFORE: **12 groups** have >=5 ground-hit options.
- AFTER: **485 groups** (every group with a defender-down branch) reach
  >=10 effective options — held source sells + 9 created families reachable
  across the match-state sweep. **473 groups newly reach >=5.**
- The 337 one-branch moves (poorest) gain the most weight and go 1 -> 10.
- 230 groups with no defender-down branch are excluded: no ground hit in
  source, branching there would change the move's outcome.
- Effective = reachable across states/positions/surfaces, not all at once in
  one state. Per-move proof: 3 moves in the video; the rest is
  selector-reachability projection assuming a defender-down contact pose,
  not per-move proof. a/d role audit still owed (census) — branch counts
  inherit any unproven swaps.

## Proof (video)
3 moves x 5 ground hits, reason-labelled on screen (state line + reason +
get-up time), core 3x, ground-hit realtime:
- RICH Front Slam 3 (50679): 4 branches, 3 defender-down. Contact f203,
  measured v_down 4.79 m/s. Source / roll-through / bounce-sit / ragdoll /
  kip-up.
- POOR Batista Bomb 1 (50429): single-branch group, 1 defender-down.
  Contact f423, v_down 4.69. Source / flat sprawl / side clutch / prone
  crawl / seated clutch.
- POOR Powerbomb 4 (50871): 2 branches, 2 defender-down. Contact f235
  (guide motion_50871_CECFE9A9_6D8435B2, 30 Hz upsampled x2), v_down 4.85.
  Source / roll-through / roll-to-apron / ragdoll / bounce-sit.

Gates, all 15 beats PASS (audit.json): facing (face0 <= 14.3deg, between
175-180deg), setup (sep0 1.03-1.26 m, both standing, core contact_min
0.058-0.065 m), down-orbit (bearing change <65deg incl. attacker source
motion, inward slide <=0.055 m), source core max diff 0.0 through contact,
created-branch min joint y 0.045 m, segment-length dev ~0 in created
branches (source sells carry the source clip's own 0.03-0.06 m variation and
its own -0.012..-0.020 m mat dip, named not hidden).

## Honest limits / defects
- Branch motion is spring-DOF on procedural bodies, not a full ragdoll
  solver; limb paths are authored targets, not contact-solved.
- State values in proof beats are branch conditions on the identical source
  core (labelled); only neutral-state v_down is the measured source value.
  A real match would feed live stamina/damage/position — that wiring is
  game-side, not in this lane.
- Attacker is source throughout; where a branch outlasts the clip the last
  attacker pose holds (Powerbomb 4 source sell defender pad likewise).
- Census after-count is reachability projection, not 485 proven moves.
- Repo not pushed (coordinator lands): mhvnsnt/M-Endorphin main e2d532c
  untouched by this lane.
