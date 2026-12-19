#!/usr/bin/env python3
"""M-Endorphin ground-hit branch expansion (owner Dec 19, 2026).

Beyond-2K26 ground-hit system: when a defender hits the ground, WHICH branch
plays is decided by match state + how the hit lands, not by a fixed per-move
sell. Source branches first (the move's own held defender-down branches win
near neutral state); created branches are labelled CREATED and only take over
when state pushes (fresh + momentum -> roll, wrecked -> ragdoll/sprawl,
near ropes -> crawl/apron, hard flat mat hit + core -> bounce-sit).

Poor-branch moves get more: the created-branch weight multiplier grows as the
move's held defender-down branch count shrinks, so a 1-branch move gains the
full catalogue while a 6-branch move mostly plays its own source sells.

No retail stamina/damage/trigger values are held in any clip or file (census
Dec 19); every threshold here is our system, labelled CREATED. Surface
restitution/friction are labelled estimates (no 2K surface values held).
Deterministic given (state, seed): unpredictability comes from state, the
seed only breaks near-ties inside a small band so identical states can still
vary the way a real landing varies. Yaw/spin is earned: only asymmetric
torque branches yaw, magnitude from asym, never random.
"""
import math, random
from dataclasses import dataclass, field

# surface: (restitution, friction) ESTIMATES, labelled; no 2K values held.
SURFACES = {
    'mat':    (0.42, 0.85),
    'apron':  (0.30, 0.90),
    'floor':  (0.18, 0.95),
    'steps':  (0.12, 0.80),
    'table':  (0.08, 0.70),   # break absorbs energy
    'barricade': (0.15, 0.75),
}

BRANCHES = [
    # key, label, origin
    ('source_sell',    'SOURCE SELL',        'SOURCE'),
    ('flat_sprawl',    'FLAT SPRAWL',        'CREATED'),
    ('roll_through',   'ROLL-THROUGH',       'CREATED'),
    ('bounce_sit_up',  'BOUNCE-SIT-UP',      'CREATED'),
    ('ragdoll_loose',  'RAGDOLL LOOSE',      'CREATED'),
    ('side_sprawl',    'SIDE SPRAWL CLUTCH', 'CREATED'),
    ('seated_clutch',  'SEATED CLUTCH',      'CREATED'),
    ('prone_crawl',    'PRONE CRAWL TO ROPES', 'CREATED'),
    ('roll_to_apron',  'ROLL TO APRON',      'CREATED'),
    ('kip_up',         'KIP-UP GET-UP',      'CREATED'),
]
# Owner Dec 19 05:08 CST: kip-up is a NO-SELL / RESILIENT reaction, not a
# knockdown reaction. It is NOT in the automatic ground-hit pool at any
# stamina/damage. Separate class, explicit trigger only (see resilient_check).
AUTOMATIC_BRANCHES = [k for k, _, _ in BRANCHES if k != 'kip_up']
RESILIENT_BRANCHES = ['kip_up']  # no-sell class; audit Dec 19: only kip-up qualifies
# bounce_sit_up ends SEATED (sell continues), roll_through needs real
# horizontal momentum and ends moving/prone-to-stand via roll: both are
# physical knockdown reactions, not no-sells. seated/flat/side/prone/apron/
# ragdoll/source all stay down. Only kip-up returns straight to feet
# ignoring the knockdown = no-sell.
ORIGIN = {k: o for k, _, o in BRANCHES}
LABEL = {k: l for k, l, _ in BRANCHES}


@dataclass
class MatchState:
    stamina: float = 0.6        # defender 0..1 (1 fresh)
    damage: float = 0.3         # defender accumulated 0..1
    v_down: float = 4.0         # impact downward velocity m/s (measured at contact when held)
    v_horiz: float = 0.5        # impact horizontal velocity m/s
    impact_angle_deg: float = 10.0  # body tilt from flat at contact
    asym: float = 0.2           # landing asymmetry 0..1 (shoulder/hip-first torque)
    surface: str = 'mat'
    dist_to_ropes_m: float = 2.5    # ring position: distance to nearest ropes
    near_apron: bool = False
    momentum: float = 0.0       # signed follow-through momentum -1..1 (attacker drive)
    prior_big_moves: int = 0    # big moves taken in last 60 s
    same_move_repeats: int = 0  # times this move already hit this match
    secs_since_knockdown: float = 30.0
    source_def_down_branches: int = 1   # held census count for this move
    source_branches_total: int = 1
    # --- resilient / no-sell trigger inputs (all default OFF) ---
    resilient_flag: bool = False    # explicit gate: kip impossible without this
    resilience: float = 0.0         # character resilience stat 0..1
    no_sell_input: bool = False     # player/AI explicitly spends no-sell
    comeback_state: bool = False    # comeback/hot-tag style state active
    resilient_trait: bool = False   # character trait: resilient/no-sell artist


def poor_branch_boost(source_def_down):
    """Poor-branch moves get more created weight. 1 branch -> x2.4, 6 -> x1.0."""
    return 1.0 + 0.35 * max(0, 5 - source_def_down)


def _scores(s):
    rest, fric = SURFACES[s.surface]
    fresh = s.stamina * (1 - s.damage)
    wrecked = (1 - s.stamina) * 0.6 + s.damage * 0.7 + 0.08 * s.prior_big_moves
    near_ropes = max(0.0, 1.0 - s.dist_to_ropes_m / 1.6)
    repeat = min(0.5, 0.18 * s.same_move_repeats)  # same move again: sell changes
    sc = {}
    # SOURCE first: strong near neutral, fades as state gets extreme/repeated.
    extreme = abs(s.stamina - 0.55) + abs(s.damage - 0.35) + repeat
    sc['source_sell'] = 2.2 - 2.4 * extreme + 0.10 * s.source_def_down_branches
    sc['flat_sprawl'] = 0.4 + 1.5 * wrecked - 1.2 * fresh + 0.3 * (1 - rest)
    sc['roll_through'] = (-0.6 + 0.85 * s.v_horiz + 1.6 * fresh
                          + 0.7 * max(0.0, s.momentum) - 1.4 * wrecked)
    sc['bounce_sit_up'] = (-1.6 + 0.42 * s.v_down + 2.2 * rest + 0.7 * fresh
                           + 0.03 * s.impact_angle_deg - 1.6 * s.damage)
    sc['ragdoll_loose'] = (-0.8 + 2.6 * wrecked + 1.8 * s.asym
                           + 0.25 * s.v_down - 2.0 * fresh)
    sc['side_sprawl'] = 0.1 + 1.6 * s.asym + 1.1 * s.damage + 0.5 * (1 - s.stamina)
    sc['seated_clutch'] = -0.2 + 1.2 * s.damage + 0.8 * s.stamina + 0.25 * s.v_down - 0.8 * s.asym
    sc['prone_crawl'] = -1.1 + 3.6 * near_ropes + 1.2 * wrecked + 0.6 * s.damage
    sc['roll_to_apron'] = -1.6 + 2.8 * near_ropes + 0.9 * s.v_horiz + (0.8 if s.near_apron else 0.0)
    # kip_up deliberately ABSENT from automatic scores (no-sell class).
    # hard gates: physically/state impossible branches are out, not just unlikely
    if s.dist_to_ropes_m > 1.6:
        sc['prone_crawl'] = -99; sc['roll_to_apron'] = -99
    if s.stamina > 0.28:
        sc['ragdoll_loose'] = -99          # tone left: catches into side clutch, no loose flop
    if s.v_horiz < 0.9:
        sc['roll_through'] = -99           # no horizontal momentum, no roll
    if s.v_horiz < 0.8:
        sc['roll_to_apron'] = -99          # rolling out needs momentum; else crawl
    if s.asym < 0.3 and s.stamina > 0.2:
        sc['ragdoll_loose'] = -99          # symmetric landing: no flop torque, sprawls flat
    if rest < 0.25 or s.v_down < 3.2:
        sc['bounce_sit_up'] = -99          # dead surface / soft hit: no bounce
    # Poor-branch boost scales with state extremity: at neutral state the
    # source sell still wins (source first); as state pushes, poor-branch
    # moves get the full created catalogue weight, rich moves stay source-led.
    boost = 1.0 + (poor_branch_boost(s.source_def_down_branches) - 1.0) \
        * min(1.0, extreme * 1.7)
    for k in sc:
        if ORIGIN[k] == 'CREATED' and sc[k] > -90:
            sc[k] *= boost
    return sc


REASONS = {
    'source_sell': 'near-neutral state: the move\'s own source sell plays (source first)',
    'flat_sprawl': 'wrecked + low restitution: energy absorbed, stays flat sprawled',
    'roll_through': 'horizontal momentum + fresh tone to tuck: angular momentum carries through',
    'bounce_sit_up': 'hard flat mat hit: restitution returns energy, core snaps to seated',
    'ragdoll_loose': 'no tone left + shoulder-first torque: nothing catches the flop',
    'side_sprawl': 'asymmetric landing + damage: rolls to side clutching',
    'seated_clutch': 'damage high but tone left: sits up clutching, cannot stand yet',
    'prone_crawl': 'near ropes + wrecked: prone crawl for the ropes instead of rising',
    'roll_to_apron': 'near ropes + horizontal momentum: rolls out toward the apron',
    'kip_up': 'RESILIENT NO-SELL (explicit trigger only): kip straight back to feet',
}


def get_up_seconds(s, branch):
    """Down time before a get-up attempt: stamina/damage/prior moves decide.
    Kip/roll are already up; crawl/apron trade time for position."""
    base = {'kip_up': 0.0, 'roll_through': 1.2, 'bounce_sit_up': 2.5,
            'seated_clutch': 4.0, 'side_sprawl': 5.0, 'flat_sprawl': 6.0,
            'source_sell': 4.5, 'prone_crawl': 5.5, 'roll_to_apron': 4.0,
            'ragdoll_loose': 8.0}[branch]
    scale = 0.55 + 1.5 * s.damage + 0.9 * (1 - s.stamina) + 0.12 * s.prior_big_moves
    if s.secs_since_knockdown < 6:
        scale *= 1.25          # just got up, knocked down again: slower
    return round(base * scale, 1)


def resilient_check(s, seed=0):
    """No-sell gate. Returns dict(triggered, probability, conditions, blocked).
    Kip fires ONLY if resilient_flag AND an explicit source (no_sell_input OR
    comeback_state OR resilient_trait) AND physical state allows (mat,
    stamina>=0.45, damage<=0.55) AND seeded draw < probability.
    Probability labelled: base from resilience stat + comeback/input boosts,
    cut by damage. Never automatic: flag off => probability 0, blocked."""
    cond = []
    if not s.resilient_flag:
        return dict(triggered=False, probability=0.0, conditions=[],
                    blocked='resilient_flag off (automatic pool has no kip-up)')
    cond.append('resilient_flag')
    sources = [n for n, v in (('no_sell_input', s.no_sell_input),
               ('comeback_state', s.comeback_state),
               ('resilient_trait', s.resilient_trait)) if v]
    if not sources:
        return dict(triggered=False, probability=0.0, conditions=cond,
                    blocked='no explicit source (input/comeback/trait)')
    cond += sources
    if s.surface != 'mat':
        return dict(triggered=False, probability=0.0, conditions=cond,
                    blocked=f'surface {s.surface}: no mat spring for kip')
    if s.stamina < 0.45:
        return dict(triggered=False, probability=0.0, conditions=cond,
                    blocked=f'stamina {s.stamina} < 0.45: body cannot kip')
    if s.damage > 0.55:
        return dict(triggered=False, probability=0.0, conditions=cond,
                    blocked=f'damage {s.damage} > 0.55: too hurt to no-sell')
    cond += [f'stamina {s.stamina}', f'damage {s.damage}', 'mat']
    p = 0.15 + 0.55 * s.resilience + (0.20 if s.comeback_state else 0) \
        + (0.15 if s.no_sell_input else 0) + (0.10 if s.resilient_trait else 0) \
        - 0.45 * s.damage
    p = round(max(0.05, min(0.95, p)), 3)
    draw = random.Random(seed * 7919 + 104729).random()
    return dict(triggered=draw < p, probability=p, draw=round(draw, 3),
                conditions=cond,
                blocked=None if draw < p else f'draw {draw:.3f} >= p {p}: sells normally')


def select(s, seed=0):
    """Returns dict(branch, label, origin, reason, get_up_s, scores).
    Near-tie band: branches within 0.35 of the top score are drawn by seed,
    so the same state does not always land identically; a clear state winner
    always wins. Spin/yaw only from asym (earned), returned for the sim."""
    rc = resilient_check(s, seed=seed)
    if rc['triggered']:
        return dict(branch='kip_up', label=LABEL['kip_up'], origin=ORIGIN['kip_up'],
                    branch_class='RESILIENT_NO_SELL',
                    reason=' + '.join(rc['conditions']) +
                           f" | p={rc['probability']} draw={rc['draw']}",
                    get_up_s=0.0, contenders=['kip_up'], scores={},
                    resilient=rc, yaw_deg_earned=0.0)
    sc = _scores(s)
    assert 'kip_up' not in sc, 'GATE: kip-up leaked into automatic pool'
    top = max(sc.values())
    contenders = [k for k, v in sc.items() if v >= top - 0.35]
    rng = random.Random(seed)
    weights = [math.exp(sc[k] - top) for k in contenders]
    branch = rng.choices(contenders, weights=weights)[0]
    return dict(branch=branch, label=LABEL[branch], origin=ORIGIN[branch],
                branch_class='AUTOMATIC_KNOCKDOWN',
                reason=REASONS[branch], get_up_s=get_up_seconds(s, branch),
                resilient=rc,
                contenders=contenders,
                scores={k: round(v, 2) for k, v in sorted(sc.items(), key=lambda x: -x[1])},
                yaw_deg_earned=round(38.0 * s.asym * (1 - s.stamina)
                                     if branch in ('ragdoll_loose', 'side_sprawl') else 0.0, 1))


def reachable_branches(source_def_down, source_total):
    """Effective ground-hit options across the plausible match-state space:
    sweep state grid, collect branches the selector can pick. Source sell
    counts once per held defender-down source branch (they are distinct
    held sells); created families count once each when reachable."""
    seen = set()
    seed = 0
    for stamina in (0.05, 0.3, 0.55, 0.8, 0.95):
        for damage in (0.05, 0.4, 0.75, 0.95):
            for v_horiz in (0.2, 1.4, 2.6):
                for ropes in (0.6, 3.0):
                    for surface in ('mat', 'floor'):
                     for v_down in (3.4, 5.2):
                        for asym in (0.1, 0.8):
                            s = MatchState(stamina=stamina, damage=damage, v_down=v_down,
                                           v_horiz=v_horiz, asym=asym, surface=surface,
                                           dist_to_ropes_m=ropes, near_apron=ropes < 1,
                                           momentum=0.6, prior_big_moves=2,
                                           source_def_down_branches=source_def_down,
                                           source_branches_total=source_total)
                            for sd in range(6):
                                seen.add(select(s, seed=seed + sd)['branch'])
                            seed += 6
    created = sorted(k for k in seen if ORIGIN[k] == 'CREATED')
    return dict(created_reachable=created,
                effective_options=source_def_down + len(created))


if __name__ == '__main__':
    for name, dd in [('1-branch poor move', 1), ('2-branch poor move', 2),
                     ('3-branch rich move', 3), ('6-branch richest move', 6)]:
        r = reachable_branches(dd, dd)
        print(name, '-> effective', r['effective_options'],
              'created reachable', len(r['created_reachable']), r['created_reachable'])
