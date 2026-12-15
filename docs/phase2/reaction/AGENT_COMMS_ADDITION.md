<!-- Lane I, phase 2 reaction. Coordinator: append to AGENT_COMMS.md in
     mhvnsnt/M-Endorphin as-is. -->

## Owner expansion — dynamic reactions, every move family, animation bank (2026-12-15 11:26 CST)

Owner direction, in substance: the **Clothesline and Clothesline From
Hell need dynamic reactions, not one canned reaction** — many ways to
react depending on contact, momentum, stiffness and position. The
system is already showing dynamic; build toward **real
unpredictability**: setting something up perfectly and having it play
out exactly as planned should feel like a **miracle / Rube Goldberg
moment** requiring skill, planning, randomness or luck, because it is
that dynamic. **All grapple moves, lock-up IK, grounded moves (stomp,
elbow drop), every move type** gets IK/targeting from the standing
source list games, made dynamic, not canned. Owner estimates
**20,000+ wrestling/combat animations already in hand** across repos;
verify the real count with denominators and keep pulling more from all
standing sources.

Standing source list (permanent, owner never repeats it): WWE 2K,
FiveM, GTA 5 (GTA 6 class benchmark), UFC (UFC 6 class, incl.
Pride-era), Endorphin, Euphoria, Human Fall Flat, Gang Beasts,
MDickie/Wrestling Empire, other top ragdoll-combat/movement games.

### Lane I deliverables (this expansion)

- `docs/REACTION_SYSTEM.md` — reaction computed live from contact
  point/force/direction, stiffness state (§3A spectrum), balance,
  fatigue/damage, position/zone. Outcome spectrum (flip sell / spin
  sell / stumble / brace / catch / crumple / ragdoll / recover)
  selected by continuous physics parameters, never a random clip
  pick. Clothesline / Clothesline From Hell worked reference case.
  Proof: same clothesline, 5+ runs, visibly different reactions with
  labelled drivers, on video.
- `docs/MOVE_FAMILY_COVERAGE.md` — family board: lock-up/grapple,
  grounded (stomp, elbow drop + family), running, diving,
  springboard, apron, clinch/ground UFC, submissions, striking.
  Per-family IK signature summary, source-data state
  [HELD]/[EXTRACT]/[FETCH], denominator definition per family,
  tracked toward 100% on the source completeness board rules.
- `docs/ANIMATION_BANK_COUNT.md` — verified count. Headline: owner
  estimate **confirmed and exceeded on raw held clips** — 31,521 raw
  2K26 AnimIT clips in old Bannon (measured record, Dec 14 brief);
  14,999 CAMMoveData records re-verified Dec 15 (8,526 named /
  5,596 TBD / 877 empty); **9,837 unique converted clips**
  (8,298 sent-set anim26_01–21 + 1,539 anim26_22–25, locally
  zip-verified). Correction logged: the "~32k converted clips" line
  double-counts the 451 role clips (4,315 + 451 + 27,206 = 31,972;
  27,206 already includes the roles; correct raw pool is 31,521 and
  converted is 9,837, not ~32k). Bound/wired stays small and stated
  plainly: Bannon-game file-present 252/14,999 records,
  code-referenced 77/14,999 (Dec 15 index); M-Endorphin wired 0.
  Percentages move only on video proof, denominators stated.
