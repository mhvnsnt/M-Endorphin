#!/usr/bin/env python3
"""M-Endorphin procedural body UPGRADE renderer (Dec 18 lane 3/3).

Extends render_lib.draw_body (15 joints, capsule segments, orange/blue
identity) with muscle-belly tapered segments derived ONLY from the same
15 joints (+ elbow/knee flexion derived from those joints). Same colours,
same head/trunks identity, same camera. No Bannon/Viper models: this is
the Endorphin-shell procedural body, upgraded going forward.

API:
  draw_body2(dr, cam, P, skin, trunks, flex=1.0, bones=False,
             organs=False, damage=None, joint_states=None)
    P            (15,3) joint positions in render_lib.JOINTS order. Never mutated.
    flex         0..1.5 multiplier on auto flexion bulge (elbow/knee angle
                 derived from the joints drives biceps/quad/calf belly).
    bones        visible bone/joint structure overlay (spine, ribs, skull,
                 pelvis ring, long bones, joint knobs).
    organs       schematic organ overlay inside torso (heart/lungs/liver/
                 gut as labelled shapes; system diagram, not gore).
    damage       dict region -> {'bruise':0..3,'swell':0..1} from damage.py
                 regions: head torso armL armR legL legR
    joint_states dict joint -> 'intact'|'strained'|'dislocated'|'separated'
                 dislocated = small offset + ring; separated = distal chain
                 offset with gap, wireframe outline only (system-proof,
                 no gore). Separation is a state-machine proof, gated in
                 damage.py behind extremes_enabled.
Gate: with no joint_states, every projected joint is bit-identical to
render_lib (same Cam, same P); silhouette grows via muscle bellies only.
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # dec21 adapter: sibling render_lib.py (verbatim tired-dec18)
from render_lib import JOINTS, JI, Cam, shade, clamp, facing_vec, bg, font, SKIN_A, TRUNK_A, SKIN_B, TRUNK_B  # noqa

def _v(a, b): return [a[i] - b[i] for i in range(3)]
def _len(v): return math.hypot(*v) or 1e-9
def _n(v):
    l = _len(v); return [x / l for x in v]
def _add(a, v, s=1.0): return [a[i] + v[i] * s for i in range(3)]
def _lerp3(a, b, t): return [a[i] + (b[i] - a[i]) * t for i in range(3)]
def _angle(a, b, c):  # angle at b, degrees; 180 = straight
    u, w = _n(_v(a, b)), _n(_v(c, b))
    return math.degrees(math.acos(clamp(sum(u[i] * w[i] for i in range(3)), -1, 1)))
def _flexion(a, b, c): return clamp((180.0 - _angle(a, b, c)) / 130.0, 0.0, 1.0)

DISTAL = {  # joint -> chain that moves with it when dislocated/separated
    'elL': ['elL', 'haL'], 'elR': ['elR', 'haR'],
    'shL': ['shL', 'elL', 'haL'], 'shR': ['shR', 'elR', 'haR'],
    'kneeL': ['kneeL', 'footL'], 'kneeR': ['kneeR', 'footR'],
    'hipL': ['hipL', 'kneeL', 'footL'], 'hipR': ['hipR', 'kneeR', 'footR'],
    'head': ['head'],
}
REGION_SEGS = {
    'armL': [('shL', 'elL'), ('elL', 'haL')], 'armR': [('shR', 'elR'), ('elR', 'haR')],
    'legL': [('hipL', 'kneeL'), ('kneeL', 'footL')], 'legR': [('hipR', 'kneeR'), ('kneeR', 'footR')],
    'torso': [('pelvis', 'chest')], 'head': [('chest', 'head')],
}
BRUISE_COLS = [None, (196, 120, 110), (150, 80, 120), (105, 60, 130)]

def _belly_poly(cam, a, b, r0, r1, belly, peak):
    """Tapered muscle-belly polygon (screen pts) along a->b.
    Radius profile peaks near `peak` (0..1 along segment): biceps ~0.38,
    calf ~0.30, forearm ~0.25, quad ~0.42."""
    pts_l, pts_r, N = [], [], 14
    for i in range(N + 1):
        t = i / N
        c = _lerp3(a, b, t)
        # warped sine belly: 0 at both ends, max at peak
        tw = t ** (math.log(0.5) / math.log(max(peak, 0.05))) if 0 < t < 1 else t
        prof = math.sin(math.pi * clamp(tw, 0, 1)) ** 1.15
        r = (r0 + (r1 - r0) * t) * (1.0 + belly * prof)
        p = cam.proj(c)
        # screen-space direction from neighbours
        pa, pb = cam.proj(_lerp3(a, b, max(0, t - 0.04))), cam.proj(_lerp3(a, b, min(1, t + 0.04)))
        dx, dy = pb[0] - pa[0], pb[1] - pa[1]; dl = math.hypot(dx, dy) or 1e-9
        nx, ny = -dy / dl, dx / dl
        rp = r * p[3]
        pts_l.append((p[0] + nx * rp, p[1] + ny * rp))
        pts_r.append((p[0] - nx * rp, p[1] - ny * rp))
    return pts_l + pts_r[::-1]

def _rot_ellipse(cam, c3, rx, ry, ang_deg, n=20):
    p = cam.proj(c3); a = math.radians(ang_deg)
    return [(p[0] + (math.cos(t) * rx * math.cos(a) - math.sin(t) * ry * math.sin(a)) * p[3],
             p[1] + (math.cos(t) * rx * math.sin(a) + math.sin(t) * ry * math.cos(a)) * p[3])
            for t in [2 * math.pi * i / n for i in range(n)]]

def _screen_ang(cam, a, b):
    pa, pb = cam.proj(a), cam.proj(b)
    return math.degrees(math.atan2(pb[1] - pa[1], pb[0] - pa[0]))

def draw_body2(dr, cam, P, skin, trunks, flex=1.0, bones=False, organs=False,
               damage=None, joint_states=None):
    damage = damage or {}; joint_states = joint_states or {}
    pos = {j: [float(P[JI[j]][i]) for i in range(3)] for j in JOINTS}  # copy; P untouched
    # --- joint state offsets (dislocation / separation system-proof) ---
    separated = set()
    for j, st in joint_states.items():
        if st not in ('dislocated', 'separated') or j not in DISTAL:
            continue
        chain = DISTAL[j]
        end = pos[chain[-1]]
        parent = {'elL': 'shL', 'elR': 'shR', 'shL': 'chest', 'shR': 'chest',
                  'kneeL': 'hipL', 'kneeR': 'hipR', 'hipL': 'pelvis', 'hipR': 'pelvis',
                  'head': 'chest'}[j]
        d = _n(_v(end, pos[parent]))
        off = 0.16 if st == 'separated' else 0.055
        for cj in chain:
            pos[cj] = _add(pos[cj], d, off)
        if st == 'separated':
            separated.update(chain)
    # shadow (identical to render_lib)
    sp = cam.proj([pos['pelvis'][0], 0, pos['pelvis'][2]]); sr = .55 * sp[3]
    dr.ellipse([sp[0] - sr, sp[1] - sr * .22, sp[0] + sr, sp[1] + sr * .22], fill=(140, 160, 200))

    f = facing_vec(pos)
    side = _n(_v(pos['hipL'], pos['hipR']))
    sh_side = _n(_v(pos['shL'], pos['shR']))
    flex_el = {s: _flexion(pos['sh' + s], pos['el' + s], pos['ha' + s]) for s in 'LR'}
    flex_kn = {s: _flexion(pos['hip' + s], pos['knee' + s], pos['foot' + s]) for s in 'LR'}
    swell = lambda reg: 1.0 + 0.28 * float(damage.get(reg, {}).get('swell', 0))
    items = []  # (depth, draw_fn) painter-sorted far->near like render_lib
    def add(a, b, fn):
        pa, pb = cam.proj(pos[a]), cam.proj(pos[b])
        items.append((((pa[2] + pb[2]) / 2), fn))

    def muscle(a, b, r0, r1, belly, peak, col, reg):
        def fn():
            poly = _belly_poly(cam, pos[a], pos[b], r0 * swell(reg), r1 * swell(reg), belly, peak)
            if b in separated or a in separated:
                dr.polygon(poly, fill=shade(col, 1.25), outline=(40, 40, 60), width=2)
                return
            dr.polygon(poly, fill=shade(col, .78), outline=shade(col, .55), width=1)
            hi = _belly_poly(cam, pos[a], pos[b], r0 * .52, r1 * .52, belly * .8, peak)
            # shift highlight toward light (up-left), same trick as render_lib
            hi = [(x - 3, y - 3) for x, y in hi]
            dr.polygon(hi, fill=shade(col, 1.10))
        add(a, b, fn)

    for s in 'LR':
        fe, fk = flex_el[s] * flex, flex_kn[s] * flex
        # upper arm: deltoid shoulder -> biceps belly (bulges with elbow flexion)
        muscle('sh' + s, 'el' + s, .082, .052, .55 + 1.05 * fe, .38, skin, 'arm' + s)
        # forearm: brachioradialis belly near elbow, taper to wrist
        muscle('el' + s, 'ha' + s, .058, .034, .50 + .35 * fe, .26, skin, 'arm' + s)
        # thigh: quad belly (bulges with knee flexion/load)
        muscle('hip' + s, 'knee' + s, .118, .072, .42 + .40 * fk, .42, skin, 'leg' + s)
        # calf: gastrocnemius high belly, long taper to ankle
        muscle('knee' + s, 'foot' + s, .078, .036, .62 + .30 * fk, .30, skin, 'leg' + s)
        # deltoid cap
        def delt(s=s):
            c = _add(pos['sh' + s], sh_side, .03 if s == 'L' else -.03)
            poly = _rot_ellipse(cam, c, .095 * swell('arm' + s), .105 * swell('arm' + s),
                                _screen_ang(cam, pos['sh' + s], pos['el' + s]) + 90)
            dr.polygon(poly, fill=shade(skin, .88), outline=shade(skin, .55), width=1)
        add('sh' + s, 'sh' + s, delt)
        # trunks leg: top 30% of thigh in trunks colour, flush over quad
        def trunk_leg(s=s):
            a = pos['hip' + s]; b = _lerp3(pos['hip' + s], pos['knee' + s], .30)
            poly = _belly_poly(cam, a, b, .132, .118, .18, .5)
            dr.polygon(poly, fill=shade(trunks, .85), outline=shade(trunks, .55), width=1)
        add('hip' + s, 'knee' + s, trunk_leg)
        # hand / foot
        def hand(s=s):
            p = cam.proj(pos['ha' + s]); r = .052 * p[3]
            dr.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], fill=skin, outline=shade(skin, .6))
        add('ha' + s, 'ha' + s, hand)
        def foot(s=s):
            c = _add(pos['foot' + s], f, .05); c[1] = max(c[1], .035)
            poly = _rot_ellipse(cam, c, .105, .045, _screen_ang(cam, pos['knee' + s], pos['foot' + s]))
            dr.polygon(poly, fill=(30, 30, 36), outline=(10, 10, 14), width=1)
        add('foot' + s, 'foot' + s, foot)

    # --- torso: tapered lat wedge pelvis->chest, pecs, abs, traps, neck ---
    def torso():
        pel, ch = pos['pelvis'], pos['chest']
        w_p, w_c = .165 * swell('torso'), .225 * swell('torso')
        quad = [cam.proj(_add(pel, side, w_p))[:2], cam.proj(_add(pel, side, -w_p))[:2],
                cam.proj(_add(ch, sh_side, -w_c))[:2], cam.proj(_add(ch, sh_side, w_c))[:2]]
        dr.polygon(quad, fill=shade(skin, .80), outline=shade(skin, .55), width=1)
        # trunks waistband over pelvis
        wb = [cam.proj(_add(_lerp3(pel, ch, .16), side, w_p * 1.04))[:2],
              cam.proj(_add(_lerp3(pel, ch, .16), side, -w_p * 1.04))[:2],
              cam.proj(_add(pel, side, -w_p * 1.10))[:2], cam.proj(_add(pel, side, w_p * 1.10))[:2]]
        dr.polygon(wb, fill=shade(trunks, .88), outline=shade(trunks, .55), width=1)
        low = _add(pel, _v(pel, ch), .22)  # pelvis block down to trunk legs
        pb = [cam.proj(_add(pel, side, w_p * 1.10))[:2], cam.proj(_add(pel, side, -w_p * 1.10))[:2],
              cam.proj(_add(low, side, -w_p * .95))[:2], cam.proj(_add(low, side, w_p * .95))[:2]]
        dr.polygon(pb, fill=shade(trunks, .82), outline=shade(trunks, .55), width=1)
        # pecs: two slabs on chest front
        for sgn in (1, -1):
            c = _add(_add(_lerp3(pel, ch, .86), sh_side, sgn * .105), f, .055)
            poly = _rot_ellipse(cam, c, .100, .068, _screen_ang(cam, pos['shL'], pos['shR']))
            dr.polygon(poly, fill=shade(skin, 1.02), outline=shade(skin, .62), width=1)
        # abs: 3 stacked segments down the front midline
        for i, t in enumerate((.62, .47, .32)):
            c = _add(_lerp3(pel, ch, t), f, .070 - .008 * i)
            poly = _rot_ellipse(cam, c, .072, .046, _screen_ang(cam, pel, ch) + 90)
            dr.polygon(poly, fill=shade(skin, .96), outline=shade(skin, .65), width=1)
        # traps: chest->shoulders thick wedge
        for s in 'LR':
            poly = _belly_poly(cam, _add(ch, f, -.02), pos['sh' + s], .085, .075, .35, .5)
            dr.polygon(poly, fill=shade(skin, .86), outline=shade(skin, .55), width=1)
        # neck
        poly = _belly_poly(cam, ch, pos['head'], .062, .052, .15, .5)
        dr.polygon(poly, fill=shade(skin, .84), outline=shade(skin, .55), width=1)
    add('pelvis', 'chest', torso)

    # --- head: identical identity to render_lib ---
    def head():
        hp = cam.proj(pos['head']); rp = .14 * hp[3]
        dr.ellipse([hp[0] - rp * .92, hp[1] - rp, hp[0] + rp * .92, hp[1] + rp],
                   fill=skin, outline=shade(skin, .6), width=1)
        dr.pieslice([hp[0] - rp, hp[1] - rp * 1.05, hp[0] + rp, hp[1] + rp * .95],
                    start=180, end=360, fill=(28, 20, 16))
        np_ = cam.proj([pos['head'][0] + f[0] * .16, pos['head'][1] + f[1] * .16 - .01,
                        pos['head'][2] + f[2] * .16])
        nr = max(2.5, .035 * np_[3])
        dr.ellipse([np_[0] - nr, np_[1] - nr, np_[0] + nr, np_[1] + nr], fill=shade(skin, .82))
        # jaw hint
        jaw = _add(pos['head'], f, .055); jaw[1] -= .10
        poly = _rot_ellipse(cam, jaw, .048, .030, 0)
        dr.polygon(poly, fill=shade(skin, .92))
    add('head', 'head', head)

    for _, fn in sorted(items, key=lambda x: -x[0]):
        fn()

    # --- bruise overlay (blended patches; level 1 faint -> 3 deep) ---
    for reg, d in damage.items():
        lvl = int(d.get('bruise', 0))
        if lvl <= 0 or reg not in REGION_SEGS:
            continue
        base = BRUISE_COLS[clamp(lvl, 0, 3)]; col = tuple(int(skin[i]*.45 + base[i]*.55) for i in range(3))
        for a, b in REGION_SEGS[reg]:
            for t in (.35, .62):
                c = _add(_lerp3(pos[a], pos[b], t), f, .055)
                r = .038 + .014 * lvl
                poly = _rot_ellipse(cam, c, r, r * .72, _screen_ang(cam, pos[a], pos[b]))
                dr.polygon(poly, fill=col)
    # --- joint state markers: strained amber ring, dislocated red ring + gap line ---
    for j, st in joint_states.items():
        if st not in ('strained', 'dislocated', 'separated'):
            continue
        p = cam.proj(pos[j]); r = max(7, .075 * p[3])
        col = (240, 170, 30) if st == 'strained' else (225, 45, 45)
        dr.ellipse([p[0] - r, p[1] - r, p[0] + r, p[1] + r], outline=col, width=3)
        if st in ('dislocated', 'separated'):
            # dashed connector back toward the parent joint (system diagram)
            parent = {'elL': 'shL', 'elR': 'shR', 'shL': 'chest', 'shR': 'chest',
                      'kneeL': 'hipL', 'kneeR': 'hipR', 'hipL': 'pelvis', 'hipR': 'pelvis',
                      'head': 'chest'}.get(j)
            if parent:
                q = cam.proj(pos[parent])
                for i in range(6):
                    t0, t1 = i / 6, i / 6 + .08
                    dr.line([q[0] + (p[0] - q[0]) * t0, q[1] + (p[1] - q[1]) * t0,
                             q[0] + (p[0] - q[0]) * t1, q[1] + (p[1] - q[1]) * t1],
                            fill=col, width=2)
    if organs:
        _draw_organs(dr, cam, pos, f, side)
    if bones:
        _draw_bones(dr, cam, pos, f, side)
    return pos

def _draw_organs(dr, cam, pos, f, side):
    """Schematic organs inside torso: lungs, heart, liver, gut.
    Diagram shapes only - what is modelled is position/volume, not tissue."""
    pel, ch = pos['pelvis'], pos['chest']
    for sgn, col in ((1, (235, 150, 160)), (-1, (235, 150, 160))):  # lungs
        c = _add(_add(_lerp3(pel, ch, .80), side, sgn * .095), f, .07)
        dr.polygon(_rot_ellipse(cam, c, .075, .115, _screen_ang(cam, pel, ch) + 90),
                   fill=col, outline=(170, 90, 105), width=2)
    c = _add(_add(_lerp3(pel, ch, .76), side, .035), f, .10)  # heart
    dr.polygon(_rot_ellipse(cam, c, .052, .062, 20), fill=(200, 45, 60), outline=(140, 25, 40), width=2)
    c = _add(_add(_lerp3(pel, ch, .52), side, -.06), f, .09)  # liver
    dr.polygon(_rot_ellipse(cam, c, .095, .045, 0), fill=(150, 70, 60), outline=(110, 45, 40), width=2)
    c = _add(_lerp3(pel, ch, .30), f, .09)  # gut
    dr.polygon(_rot_ellipse(cam, c, .085, .070, 0), fill=(240, 190, 150), outline=(190, 140, 105), width=2)

def _draw_bones(dr, cam, pos, f, side):
    BONE, EDGE = (245, 240, 220), (120, 110, 85)
    def line(a, b, w=5):
        pa, pb = cam.proj(a), cam.proj(b)
        dr.line([pa[0], pa[1], pb[0], pb[1]], fill=EDGE, width=w + 3)
        dr.line([pa[0], pa[1], pb[0], pb[1]], fill=BONE, width=w)
    def knob(c, r):
        p = cam.proj(c); rp = r * p[3]
        dr.ellipse([p[0] - rp, p[1] - rp, p[0] + rp, p[1] + rp], fill=BONE, outline=EDGE, width=2)
    for a, b in [('shL', 'elL'), ('elL', 'haL'), ('shR', 'elR'), ('elR', 'haR'),
                 ('hipL', 'kneeL'), ('kneeL', 'footL'), ('hipR', 'kneeR'), ('kneeR', 'footR'),
                 ('shL', 'shR'), ('hipL', 'hipR')]:
        line(pos[a], pos[b], 6 if 'hip' in a or 'knee' in a else 5)
    # spine: segmented pelvis->chest->head
    for i in range(7):
        c = _lerp3(pos['pelvis'], pos['chest'], i / 6)
        knob(c, .038)
    line(pos['chest'], pos['head'], 5)
    # ribs: arcs across torso, width follows lat wedge
    for i, t in enumerate((.92, .80, .68, .56, .45)):
        c = _lerp3(pos['pelvis'], pos['chest'], t)
        w = .13 + .075 * t
        pts = []
        for k in range(13):
            ang = math.pi * k / 12  # front arc side->front->side
            off = [side[j] * math.cos(ang) * w + f[j] * math.sin(ang) * w * .72 for j in range(3)]
            pts.append(cam.proj(_add(c, off))[:2])
        dr.line(pts, fill=BONE, width=4)
    # pelvis ring + skull
    c = pos['pelvis']; pts = []
    for k in range(21):
        ang = 2 * math.pi * k / 20
        off = [side[j] * math.cos(ang) * .155 + f[j] * math.sin(ang) * .105 for j in range(3)]
        pts.append(cam.proj(_add(c, off))[:2])
    dr.line(pts, fill=BONE, width=5)
    hp = cam.proj(pos['head']); rp = .125 * hp[3]
    dr.ellipse([hp[0] - rp * .9, hp[1] - rp, hp[0] + rp * .9, hp[1] + rp], outline=BONE, width=5)
    for j in JOINTS:
        if j not in ('head', 'pelvis', 'chest'):
            knob(pos[j], .040)
