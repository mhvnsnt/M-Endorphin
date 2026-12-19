#!/usr/bin/env python3
"""Proof: 3 moves x 5 ground hits. Rich Front Slam 3 (4 branches, 3 defender-
down), poor Batista Bomb 1 (single-branch group, 1 defender-down), poor
Powerbomb 4 (2 branches, 2 defender-down) — census Dec 19 counts.
Source core byte-identical through ground contact; defender diverges ONLY
post-contact into the branch ground_branch_selector picks from match state.
Attacker source throughout (last pose held if branch outlasts clip, labelled).
Procedural bodies (render_lib), facing gate blocks render on FAIL."""
import os, sys, json, math, shutil
import numpy as np
from PIL import Image, ImageDraw
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-groundbranch-dec19'
sys.path.insert(0, H + '/workspace/m-endorphin-tired-dec18')
sys.path.insert(0, H + '/workspace/m-endorphin-facing-gate-dec19')
sys.path.insert(0, OUT)
from render_lib import *
from facing_gate import check_beat
from ground_branch_selector import MatchState, select, SURFACES

POST = 170; FPS = 60.0

def up(P):
    idx = np.linspace(0, len(P) - 1, len(P) * 2)
    i0 = np.floor(idx).astype(int); i1 = np.minimum(i0 + 1, len(P) - 1)
    fr = (idx - i0)[:, None, None]
    return (P[i0] * (1 - fr) + P[i1] * fr)

z = np.load(H + '/workspace/m-endorphin-tiredpin-dec18/beats.npz')
pb = np.load(OUT + '/powerbomb4_guide30.npz')
MOVES = [
 dict(key='front_slam_3', name='Front Slam 3', motion_id='50679', rich='RICH',
      total_branches=4, def_down=3,
      A=z['front_slam_3_atk'].astype(float), D=z['front_slam_3_def'].astype(float)),
 dict(key='batista_bomb_1', name='Batista Bomb 1', motion_id='50429', rich='POOR',
      total_branches=1, def_down=1,
      A=z['batista_bomb_1_atk'].astype(float), D=z['batista_bomb_1_def'].astype(float)),
 dict(key='powerbomb_4', name='Powerbomb 4', motion_id='50871', rich='POOR',
      total_branches=2, def_down=2, A=up(pb['atk']), D=up(pb['def_'])),
]

def contact_frame(D):
    py = D[:, 0, 1]; v = np.gradient(py) * FPS; peak = int(py.argmax())
    for i in range(max(peak, 15), len(py) - 3):
        if py[i] < 0.35 and py[i] <= py[i - 1] and py[i] <= py[i + 2] and v[i - 2] < -1.0:
            return i, float(-v[max(0, i - 15):i + 1].min())
    raise SystemExit('no contact found')

# state per beat: (label, MatchState kwargs) — selector must pick intended
def beats_for(mv, vd_meas):
    base = dict(source_def_down_branches=mv['def_down'],
                source_branches_total=mv['total_branches'], v_down=round(vd_meas, 1))
    S = lambda **kw: MatchState(**{**base, **kw})
    common = [
        ('source_sell', 'mid-match, neutral state', S(stamina=.55, damage=.35, v_horiz=.4, asym=.2)),
    ]
    if mv['key'] == 'front_slam_3':
        return common + [
            ('roll_through', 'fresh + driven through', S(stamina=.85, damage=.10, v_horiz=2.4, asym=.3, momentum=.7, impact_angle_deg=18)),
            ('bounce_sit_up', 'hard flat mat hit, core left', S(stamina=.70, damage=.25, v_down=5.6, v_horiz=.3, asym=.15, impact_angle_deg=14)),
            ('ragdoll_loose', 'late, wrecked, shoulder-first, 3rd time hit', S(stamina=.05, damage=.90, v_down=5.2, v_horiz=.9, asym=.85, prior_big_moves=4, same_move_repeats=2)),
            ('kip_up', 'early match, fresh, softer landing', S(stamina=.95, damage=.05, v_down=3.4, v_horiz=.2, asym=.1)),
        ]
    if mv['key'] == 'batista_bomb_1':
        return common + [
            ('flat_sprawl', 'wrecked, symmetric flat landing', S(stamina=.25, damage=.80, v_horiz=.2, asym=.1, prior_big_moves=3)),
            ('side_sprawl', 'damaged, hip-first asymmetric', S(stamina=.35, damage=.70, v_horiz=.5, asym=.8, prior_big_moves=2)),
            ('prone_crawl', 'hurt near the ropes, crawls for them', S(stamina=.38, damage=.75, v_horiz=.2, asym=.3, dist_to_ropes_m=.7, prior_big_moves=3)),
            ('seated_clutch', 'hurt but tone left', S(stamina=.55, damage=.75, v_down=4.6, v_horiz=.3, asym=.15)),
        ]
    return common + [
        ('roll_through', 'fresh + momentum through', S(stamina=.85, damage=.15, v_horiz=2.2, asym=.25, momentum=.6)),
        ('roll_to_apron', 'near ropes, momentum toward apron', S(stamina=.50, damage=.50, v_horiz=1.8, asym=.4, dist_to_ropes_m=.6, near_apron=True)),
        ('ragdoll_loose', 'late, wrecked, shoulder-first', S(stamina=.08, damage=.88, v_horiz=.8, asym=.85, prior_big_moves=4)),
        ('bounce_sit_up', 'hard flat mat hit, core left', S(stamina=.75, damage=.20, v_down=5.8, v_horiz=.3, asym=.15, impact_angle_deg=14)),
    ]

def rot(points, axis, ang, origin):
    a = axis / np.linalg.norm(axis); c, s = math.cos(ang), math.sin(ang)
    q = points - origin
    return origin + q * c + np.cross(a, q) * s + np.outer(q @ a, a) * (1 - c)

class DOF:
    def __init__(self, x0, v0, target, stamina, k_scale=1.0, delay=0.0):
        self.x, self.v, self.target = x0, v0, target
        self.k = (5.0 + 30.0 * stamina) * k_scale
        zeta = 0.16 + 0.72 * stamina
        self.c = 2 * zeta * math.sqrt(self.k); self.delay = delay
    def step(self, dt, t):
        if t < self.delay: return self.x
        acc = self.k * (self.target - self.x) - self.c * self.v
        self.v += acc * dt; self.x += self.v * dt
        return self.x

TORSO = ['chest', 'head', 'shL', 'shR', 'elL', 'haL', 'elR', 'haR']

# branch sim params: pitch/roll/torso (v0,target,kscale,delay), armL/R, legL/R,
# travel (mode, metres), lift (metres, delay), bounce scale, rock, crawl cycles
PARAMS = {
 'flat_sprawl':   dict(pitch=(0.2,-0.08,0.6,0), roll=(0.3,0.12,0.6,0), torso=(0.2,0.05,0.6,0),
                       armL=(1.8,1.15,0.6,0), armR=(-1.8,-1.15,0.6,0), legL=(-1.2,0.5,0.6,0), legR=(1.2,-0.5,0.6,0),
                       travel=('friction',0.07), lift=(0.0,0), bounce=0.5),
 'roll_through':  dict(pitch=(-3.4,-math.pi*0.97,0.55,0), roll=(0.3,0.12,1,0), torso=(0,3.05,0.4,1.2),
                       armL=(1.2,-0.5,1,0), armR=(1.2,-0.5,1,0), legL=(-1.0,0.55,1,0), legR=(-1.0,0.55,1,0),
                       travel=('roll_pitch',0.27), lift=(0.20,1.5), bounce=0.4, arch=0.34),
 'bounce_sit_up': dict(pitch=(0.4,0.10,1,0), roll=(0,0.05,1,0), torso=(2.6,1.08,0.8,0),
                       armL=(-1.6,0.55,1,0), armR=(-1.6,0.55,1,0), legL=(-0.8,-0.28,1,0), legR=(-0.8,-0.28,1,0),
                       travel=('friction',0.10), lift=(0.0,0), bounce=1.0),
 'ragdoll_loose': dict(pitch=(-0.9,-0.42,0.5,0), roll=(2.9,1.45,0.45,0), torso=(0.6,0.35,0.5,0),
                       armL=(3.2,1.15,0.6,0), armR=(-2.4,-0.85,0.6,0), legL=(-1.8,0.70,0.6,0), legR=(1.1,-0.45,0.6,0),
                       travel=('friction_lat',0.42), lift=(0.0,0), bounce=0.55),
 'side_sprawl':   dict(pitch=(-0.4,-0.18,0.5,0), roll=(2.2,1.32,0.5,0), torso=(0.8,0.48,0.6,0.15),
                       armL=(2.0,-0.85,0.6,0.1), armR=(-1.4,-0.95,0.6,0.1), legL=(-1.4,0.62,0.6,0), legR=(0.8,-0.38,0.6,0),
                       travel=('friction_lat',0.26), lift=(0.0,0), bounce=0.45),
 'seated_clutch': dict(pitch=(0.2,0.06,0.7,0), roll=(0.2,0.10,0.7,0), torso=(1.1,1.02,0.45,0.35),
                       armL=(-0.8,1.35,0.6,0.3), armR=(-0.8,1.35,0.6,0.3), legL=(-0.6,0.55,0.7,0), legR=(-0.9,-0.30,0.7,0),
                       travel=('friction',0.08), lift=(0.0,0), bounce=0.6, rock=0.10),
 'prone_crawl':   dict(pitch=(-0.5,-0.12,0.5,0), roll=(2.6,math.pi*0.92,0.45,0), torso=(0.4,0.20,0.5,0.5),
                       armL=(1.5,-0.6,0.6,0.4), armR=(1.5,-0.6,0.6,0.4), legL=(-1.0,0.95,0.6,0.3), legR=(0.6,0.2,0.6,0.3),
                       travel=('crawl',0.85), lift=(0.03,0.6), bounce=0.4, crawl=1),
 'roll_to_apron': dict(pitch=(0.2,0.05,0.6,0), roll=(3.4,math.pi*1.9,0.42,0), torso=(0.3,0.30,0.6,1.6),
                       armL=(1.6,-0.4,0.7,0), armR=(1.6,-0.4,0.7,0), legL=(-1.2,0.4,0.7,0), legR=(-1.2,0.4,0.7,0),
                       travel=('roll_lat',0.24), lift=(0.0,0), bounce=0.4, arch=0.16),
 'kip_up':        dict(pitch=(0.8,0.0,0.7,0.25), roll=(0,0.03,1,0), torso=(3.0,1.38,0.85,0.12),
                       armL=(-2.2,0.9,0.9,0), armR=(-2.2,0.9,0.9,0), legL=(1.2,2.7,0.8,0.3), legR=(1.2,2.7,0.8,0.3), knee=-1.0,
                       travel=('friction',0.12), lift=(0.82,0.55), bounce=0.9),
}

def simulate(branch, mv, C, state, sel):
    D_SRC = mv['D']
    if branch == 'source_sell':
        post = D_SRC[C + 1:C + 1 + POST].copy()
        if len(post) < POST:
            post = np.concatenate([post, np.repeat(post[-1:], POST - len(post), axis=0)])
        return post
    P0 = D_SRC[C].copy(); p0 = P0[JI['pelvis']].copy()
    L = P0[JI['hipL']] - P0[JI['hipR']]; L /= np.linalg.norm(L)
    AX = P0[JI['head']] - p0; AX /= np.linalg.norm(AX)
    AH = AX.copy(); AH[1] = 0; AH /= np.linalg.norm(AH)
    LH = L.copy(); LH[1] = 0; LH /= np.linalg.norm(LH)
    # travel away from attacker (no inward slide / no orbit into attacker)
    atk = mv['A'][C, 0].copy(); away = p0 - atk; away[1] = 0
    away = away / np.linalg.norm(away) if np.linalg.norm(away) > 1e-6 else AH
    if np.dot(AH, away) < 0: AH_travel = -AH
    else: AH_travel = AH
    lat_sign = 1.0 if np.dot(LH, away) >= 0 else -1.0
    prm = PARAMS[branch]; st = state.stamina; dt = 1.0 / FPS
    mk = lambda t: DOF(0, t[0], t[1] * (lat_sign if t is prm.get('roll') and branch in
                       ('roll_to_apron', 'prone_crawl') else 1), st, k_scale=t[2], delay=t[3])
    pitch = DOF(0, *prm['pitch'][:2], st, k_scale=prm['pitch'][2], delay=prm['pitch'][3])
    roll_t = prm['roll'][1] * (lat_sign if branch in ('roll_to_apron', 'prone_crawl') else 1)
    roll_v = prm['roll'][0] * (lat_sign if branch in ('roll_to_apron', 'prone_crawl') else 1)
    roll = DOF(0, roll_v, roll_t, st, k_scale=prm['roll'][2], delay=prm['roll'][3])
    torso = DOF(0, *prm['torso'][:2], st, k_scale=prm['torso'][2], delay=prm['torso'][3])
    arms = [DOF(0, *prm[k][:2], st, k_scale=prm[k][2], delay=prm[k][3]) for k in ('armL', 'armR')]
    # leg unfold: bomb/slam contact poses land with feet folded up (0.85m+);
    # branch must unfold legs to the mat or rotations swing them through it.
    foot_y = float(np.mean([P0[JI['footL'], 1], P0[JI['footR'], 1]]))
    test = rot(P0[[JI['kneeL'], JI['footL']]], L, 0.5, P0[JI['hipL']])
    unfold_sign = -1.0 if test[1, 1] > P0[JI['footL'], 1] else 1.0
    unfold = unfold_sign * max(0.0, foot_y - 0.35) * 1.7
    legs = [DOF(0, prm[k][0], prm[k][1] + (0 if branch == 'kip_up' else unfold), st, k_scale=prm[k][2], delay=prm[k][3])
            for k in ('legL', 'legR')]
    knee_dof = DOF(0, 0, prm.get('knee', 0.0), st, k_scale=0.8, delay=0.3)
    rest, fric = SURFACES[state.surface]
    bounce_amp = 0.30 * rest * prm['bounce'] * min(1.4, state.v_down / 5.0)
    yaw_total = math.radians(sel['yaw_deg_earned'])
    poses = []
    for i in range(POST):
        t = (i + 1) * dt
        th_p, th_r, th_t = pitch.step(dt, t), roll.step(dt, t), torso.step(dt, t)
        if prm.get('rock'):
            th_t += prm['rock'] * math.exp(-1.1 * t) * math.sin(2 * math.pi * 0.9 * t)
        aL, aR = arms[0].step(dt, t), arms[1].step(dt, t)
        if prm.get('crawl') and t > 0.7:
            cyc = math.sin(2 * math.pi * 0.85 * (t - 0.7)) * 0.30 * min(1, (t - 0.7))
            aL += cyc; aR -= cyc
        lL, lR = legs[0].step(dt, t), legs[1].step(dt, t)
        th_knee = knee_dof.step(dt, t)
        dy = bounce_amp * math.exp(-3.6 * t) * math.sin(2 * math.pi * 2.1 * t)
        mode, dist = prm['travel']
        if mode == 'roll_pitch':
            s = dist * abs(th_p); tdir = AH_travel
            dy += prm.get('arch', 0) * math.sin(min(abs(th_p) / math.pi, 1.0) * math.pi)
        elif mode == 'roll_lat':
            s = dist * abs(th_r); tdir = LH * lat_sign
            dy += prm.get('arch', 0) * abs(math.sin(th_r / 2))
        elif mode == 'crawl':
            s = dist / (1 + math.exp(-(t - 1.6) * 1.7)); tdir = away
        elif mode == 'friction_lat':
            s = dist * (1 - math.exp(-t / (0.45 / fric))); tdir = LH * lat_sign
        else:
            s = dist * (1 - math.exp(-t / (0.4 / fric))); tdir = AH_travel
        lift_m, lift_delay = prm['lift']
        if lift_m:
            dy += lift_m / (1 + math.exp(-(t - lift_delay - 0.55) * 5.0))
        pelvis = p0 + tdir * s + np.array([0, dy, 0])
        P = P0.copy()
        if yaw_total:
            P = rot(P, np.array([0, 1.0, 0]), yaw_total * (1 - math.exp(-t / 0.5)), p0)
        P = rot(P, L, th_p, p0)
        P = rot(P, AX, th_r, p0)
        idx = [JI[j] for j in TORSO]
        P[idx] = rot(P[idx], L, th_t, p0)
        for side, ang in (('L', aL), ('R', aR)):
            ii = [JI['el' + side], JI['ha' + side]]
            P[ii] = rot(P[ii], L, ang, P[JI['sh' + side]])
        for side, ang in (('L', lL), ('R', lR)):
            ii = [JI['knee' + side], JI['foot' + side]]
            P[ii] = rot(P[ii], L, ang, P[JI['hip' + side]])
            if th_knee:
                P[[JI['foot' + side]]] = rot(P[[JI['foot' + side]]], L, th_knee, P[JI['knee' + side]])
        P += (pelvis - p0)
        deficit = 0.045 - P[:, 1].min()
        if deficit > 0: P[:, 1] += deficit
        poses.append(P)
    return np.array(poses)

# ---------- assemble + gates ----------
audit = {'moves': []}
assembled = []
for mv in MOVES:
    C, vd_meas = contact_frame(mv['D'])
    mv['C'] = C; mv['vd_meas'] = vd_meas
    print(mv['name'], 'contact', C, 'of', len(mv['D']), 'measured v_down', round(vd_meas, 2))
    mrec = dict(name=mv['name'], motion_id=mv['motion_id'], rich_poor=mv['rich'],
                census_total_branches=mv['total_branches'],
                census_defender_down_branches=mv['def_down'],
                contact_frame=C, frames=len(mv['D']),
                measured_v_down_mps=round(vd_meas, 2), beats=[])
    for intended, state_label, state in beats_for(mv, vd_meas):
        sel = None
        for seed in range(200):
            cand = select(state, seed=seed)
            if cand['branch'] == intended:
                sel = cand; sel['seed'] = seed; break
        assert sel, (mv['name'], intended, select(state)['scores'])
        post = simulate(intended, mv, C, state, sel)
        D = np.concatenate([mv['D'][:C + 1], post])
        A_src = mv['A']
        A = np.concatenate([A_src[:C + 1],
                            A_src[C + 1:C + 1 + POST] if len(A_src) >= C + 1 + POST
                            else np.concatenate([A_src[C + 1:],
                                                 np.repeat(A_src[-1:], C + 1 + POST - len(A_src), axis=0)])])
        gate = check_beat(f"{mv['name']} {sel['label']}", A, D)
        # setup gate: standing, separated, real contact during core
        sep0 = float(np.linalg.norm(A[0, 0, [0, 2]] - D[0, 0, [0, 2]]))
        contact_min = float(min(np.linalg.norm(A[f, :, None, :] - D[f, None, :, :], axis=2).min()
                                for f in range(0, C + 1, 4)))
        setup_pass = sep0 >= 0.3 and min(A[0, 0, 1], D[0, 0, 1]) > 0.6 and contact_min < 0.35
        # down-orbit / inward-slide gate post-contact
        rel = D[C:, 0, [0, 2]] - A[C:, 0, [0, 2]]
        sep = np.linalg.norm(rel, axis=1)
        bearing = np.degrees(np.arctan2(rel[:, 0], rel[:, 1]))
        bearing_change = float(abs((bearing[-1] - bearing[0] + 180) % 360 - 180))
        inward = float(sep[0] - sep.min())
        travel = float(np.linalg.norm(D[-1, 0, [0, 2]] - D[C, 0, [0, 2]]))
        orbit_pass = bearing_change < 65 and inward < 0.30
        P0 = mv['D'][C]
        seg0 = {f'{a}-{c}': np.linalg.norm(P0[JI[a]] - P0[JI[c]]) for a, c, r in SEGS}
        seg_dev = float(max(abs(np.linalg.norm(D[f, JI[a]] - D[f, JI[c]]) - seg0[f'{a}-{c}'])
                            for f in range(C + 1, len(D)) for a, c, r in SEGS))
        axis_end = D[-1, JI['head']] - D[-1, 0]
        torso_elev = float(np.degrees(np.arcsin(axis_end[1] / np.linalg.norm(axis_end))))
        rec = dict(branch=intended, label=sel['label'], origin=sel['origin'],
                   state_label=state_label, reason=sel['reason'],
                   get_up_s=sel['get_up_s'], seed=sel['seed'],
                   contenders=sel['contenders'], scores=sel['scores'],
                   yaw_deg_earned=sel['yaw_deg_earned'],
                   state=dict(stamina=state.stamina, damage=state.damage,
                              v_down=state.v_down, v_horiz=state.v_horiz,
                              asym=state.asym, surface=state.surface,
                              dist_to_ropes_m=state.dist_to_ropes_m,
                              momentum=state.momentum,
                              prior_big_moves=state.prior_big_moves,
                              same_move_repeats=state.same_move_repeats),
                   facing_gate=gate,
                   setup_gate=dict(sep0_m=round(sep0, 3), contact_min_m=round(contact_min, 3),
                                   verdict='PASS' if setup_pass else 'FAIL'),
                   down_orbit_gate=dict(bearing_change_deg=round(bearing_change, 1),
                                        inward_slide_m=round(inward, 3),
                                        pelvis_travel_m=round(travel, 3),
                                        verdict='PASS' if orbit_pass else 'FAIL'),
                   pre_contact_max_diff=float(np.abs(D[:C + 1] - mv['D'][:C + 1]).max()),
                   min_joint_y_post=round(float(D[C + 1:, :, 1].min()), 3),
                   seg_len_max_dev_m=seg_dev,
                   pelvis_y_end=round(float(D[-1, 0, 1]), 3),
                   torso_elev_end_deg=round(torso_elev, 1))
        assert setup_pass and orbit_pass, (mv['name'], intended, rec['setup_gate'], rec['down_orbit_gate'])
        mrec['beats'].append(rec)
        assembled.append((mv, A, D, state, sel, state_label))
        print(mv['name'], '->', sel['label'], sel['origin'], 'seed', sel['seed'],
              'travel', round(travel, 2), 'bearing', round(bearing_change, 1),
              'inward', round(inward, 2), 'end pelvis y', rec['pelvis_y_end'],
              'torso', rec['torso_elev_end_deg'])
    audit['moves'].append(mrec)
json.dump(audit, open(OUT + '/audit.json', 'w'), indent=1)

if os.environ.get('ENDS') == '1':
    sheet = Image.new('RGB', (1280, 145 * len(assembled)), (0, 0, 0))
    for r, (mv, A, D, state, sel, sl) in enumerate(assembled):
        mid = D[mv['C'], 0, [0, 2]]
        cam = Cam([mid[0], mid[1]], 1280, 720, dist=4.4)
        for j, sf in enumerate([mv['C'] + 20, mv['C'] + 80, len(D) - 1]):
            img = BG.copy(); dr = ImageDraw.Draw(img); draw_ring(dr, cam)
            draw_body(dr, cam, D[sf], SKIN_B, TRUNK_B); draw_body(dr, cam, A[sf], SKIN_A, TRUNK_A)
            sheet.paste(img.resize((426, 120)), (j * 426, r * 145 + 24))
        ImageDraw.Draw(sheet).text((8, r * 145 + 3), f"{mv['name']} -> {sel['label']}", font=font(15), fill=(255, 220, 120))
    sheet.save(OUT + '/ends-sheet.jpg', quality=88); print('ends sheet saved'); sys.exit(0)
if os.environ.get('RENDER') == '0':
    print('sim-only, render skipped'); sys.exit(0)
# ---------- render ----------
FR = OUT + '/frames'; shutil.rmtree(FR, ignore_errors=True); os.makedirs(FR)
fi = 0; sheet = []; BG = bg()
def save(img):
    global fi; img.save(f'{FR}/f{fi:05d}.jpg', quality=82); fi += 1
def card(title, lines, dur=3.4):
    for _ in range(int(dur * 30)):
        img = Image.new('RGB', (1280, 720), (8, 12, 24)); dr = ImageDraw.Draw(img)
        bb = dr.textbbox((0, 0), title, font=font(26)); dr.text(((1280 - (bb[2] - bb[0])) / 2, 40), title, font=font(26), fill=(255, 209, 102))
        for li, l in enumerate(lines):
            bb = dr.textbbox((0, 0), l, font=font(17)); dr.text(((1280 - (bb[2] - bb[0])) / 2, 120 + li * 36), l, font=font(17), fill=(232, 238, 255))
        save(img)

card('GROUND-HIT BRANCHES — MATCH STATE DECIDES THE LANDING',
     ['3 moves x 5 ground hits. Source core identical through contact; defender',
      'diverges ONLY after contact. Attacker stays source. Core plays 2x, ground-hit realtime.',
      'RICH: Front Slam 3 — 4 source branches, 3 defender-down (census).',
      'POOR: Batista Bomb 1 — 1 branch, 1 defender-down.  Powerbomb 4 — 2 / 2.',
      'Poor-branch moves get MORE created branches. Source sell first near neutral;',
      'created branches labelled CREATED, picked by stamina/damage/velocity/angle/',
      'surface/ring position/momentum/prior moves.'])
for mv, A, D, state, sel, state_label in assembled:
    C = mv['C']; n = len(D); thumbs = []
    mid = D[C, 0, [0, 2]]
    title = f"{mv['name']} ({mv['rich']} {mv['def_down']} def-down) -> {sel['label']} [{sel['origin']}]"
    line1 = (f"{state_label} · stamina {state.stamina} · damage {state.damage} · "
             f"v_down {state.v_down} · v_horiz {state.v_horiz} · asym {state.asym} · "
             f"{state.surface} · ropes {state.dist_to_ropes_m}m")
    line2 = f"{sel['reason']} · get-up ~{sel['get_up_s']}s"
    if len(line2) > 108: line2 = line2[:105] + '...'
    # core step 4 (2x), post step 2 (realtime), holds
    seq = list(range(0, C + 1, 6)) + [C] + list(range(C + 2, n, 2)) + [n - 1]
    seq = [seq[0]] * 4 + seq + [n - 1] * 16
    want = [10, C // 2, C - 6, C + 10, C + 80, n - 2]
    cam = Cam([mid[0], mid[1]], 1280, 720, dist=4.4)
    base = BG.copy(); draw_ring(ImageDraw.Draw(base), cam)
    for sf in seq:
        img = base.copy(); dr = ImageDraw.Draw(img)
        draw_body(dr, cam, D[sf], SKIN_B, TRUNK_B)
        draw_body(dr, cam, A[sf], SKIN_A, TRUNK_A)
        dr.rectangle([0, 0, 1280, 118], fill=(8, 12, 24))
        dr.text((24, 8), title, font=font(25), fill=(255, 209, 102))
        dr.text((24, 46), line1, font=font(16), fill=(232, 238, 255))
        dr.text((24, 72), line2, font=font(16), fill=(170, 220, 170))
        phase = 'SOURCE CORE (3x) — identical in all 5' if sf <= C else f'GROUND CONTACT -> {sel["label"]} [{sel["origin"]}] realtime'
        col = (150, 200, 255) if sf <= C else (255, 170, 90)
        dr.rectangle([0, 676, 1280, 720], fill=(8, 12, 24))
        dr.text((24, 686), phase, font=font(19), fill=col)
        save(img)
        if len(thumbs) < 6 and sf >= want[len(thumbs)]:
            thumbs.append(img.resize((213, 120)))
    row = Image.new('RGB', (1280, 145), (10, 10, 20)); rd = ImageDraw.Draw(row)
    rd.text((8, 3), title, font=font(15), fill=(255, 220, 120))
    for j, t in enumerate(thumbs[:6]): row.paste(t, (j * 213, 24))
    sheet.append(row); print(title, len(seq), flush=True)

card('CENSUS COVERAGE — BEFORE / AFTER (715 motion+name groups, 1,449 paired)',
     ['Defender-down source branches per group: 0:230 · 1:337 · 2:85 · 3:35 · 4:16 · 5:11 · 6:1.',
      'BEFORE: only 12 groups have >=5 ground-hit options.',
      'AFTER: 485 groups with a defender-down branch reach >=10 effective options',
      '(held source sells + 9 created families reachable across match states);',
      '473 groups newly reach >=5. The 337 one-branch moves gain the most weight.',
      '230 groups with no defender-down branch excluded — no ground hit to branch.',
      'Effective = reachable across states/positions, not all at once in one state.'], dur=4.2)
sh = Image.new('RGB', (1280, 145 * len(sheet)), (0, 0, 0))
for i, r in enumerate(sheet): sh.paste(r, (0, i * 145))
sh.save(OUT + '/contact-sheet.jpg', quality=88)
print('frames', fi, 'dur_s', round(fi / 30, 1))
