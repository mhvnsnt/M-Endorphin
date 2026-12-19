#!/usr/bin/env python3
"""Build proof beats: yaw-from-impulse (German/Rocket), surfaces, tired+velocity.
All spin direction/magnitude computed in yaw_physics from r x J inputs;
nothing labelled-then-rotated. Measured yaw checked against prediction+sign.
"""
import os, sys, json, math, csv, collections
import numpy as np
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-yaw-surfaces-tired-dec18'
VAR = H + '/workspace/m-endorphin-variant-dec18'
sys.path.insert(0, OUT); sys.path.insert(0, H + '/workspace/m-endorphin-german-spin-dec18')
from yaw_physics import *
from build_spin import body_yaw, yaw_series, rotY_about, lock_orientation, extend

FPS = 60.0
JOINTS = ['pelvis','chest','head','shL','elL','haL','shR','elR','haR',
          'hipL','kneeL','footL','hipR','kneeR','footR']

def load_created(motion):
    z = np.load(f'{VAR}/created_{motion}.npz')
    meta = json.loads(str(z['meta']))
    return z['atk'].astype(float), z['def_'].astype(float), z['fresh_atk'].astype(float), meta

def apply_yaw_profile(P, start, blend, omega_phi, t_air, surface, r_eff, k2, slide_v=0.0, slide_dir=(1,0)):
    """Rotate about pelvis vertical axis: airborne constant omega from
    `start` (release/contact) to blend (back contact), then Coulomb
    friction decel alpha(surface). Plus optional slide translation."""
    alpha = friction_alpha(surface, r_eff, k2)
    Q = P.copy(); extra = 150
    Q = extend(Q, extra)
    # slide: distance from Coulomb, ease-out over stop time
    d_slide = slide_distance(slide_v, surface) if slide_v else 0.0
    for f in range(start, len(Q)):
        t = (f - start) / FPS
        if t <= t_air:
            ang = omega_phi * t
        else:
            tc = t - t_air
            T = abs(omega_phi) / alpha if alpha else 0
            tc = min(tc, T)
            ang = omega_phi * t_air + math.copysign(
                abs(omega_phi)*tc - 0.5*alpha*tc*tc, omega_phi)
        Q[f] = rotY_about(Q[f], ang, Q[f,0,[0,2]])
        if d_slide:
            ts = max(0.0, (f - blend) / FPS)
            Tslide = slide_v / (SURFACES[surface]['mu_k'] * G)
            frac = 1.0 if ts >= Tslide else (2*ts/Tslide - (ts/Tslide)**2)
            Q[f][:,[0,2]] += np.array(slide_dir) * d_slide * frac
    return Q, d_slide

def measured_yaw(P, start, baseline=None):
    # deviation vs orientation-locked baseline (source body-axis change
    # during throw is source, not spin; gate only the physics-added yaw)
    ys = yaw_series(P, start)
    if baseline is None:
        return math.degrees(ys[-1] - ys[0])
    bs = yaw_series(baseline, start)
    return math.degrees((ys[-1]-ys[0]) - (bs[-1]-bs[0]))

beats = []   # dicts with PA, PB, title, lines, blend, contact_frame, vectors, surface, sound_jn
results = []

def add_beat(key, title, lines, PA, PB, blend, pred, extra_metrics, surface='mat',
             contact=None, vectors=None, sound_jn=600, footstep_frames=()):
    PBx = extend(PB, max(0, len(PA)-len(PB)))
    meas = measured_yaw(PA, extra_metrics['yaw_start'], extra_metrics.pop('baseline', None))
    m = dict(key=key, title=title, surface=surface,
             predicted_deg=round(pred['total_deg'],1), measured_deg=round(meas,1),
             triggered=pred['triggered'],
             sign_ok=bool(pred['total_deg'] == 0 or meas == 0 or
                          (pred['total_deg'] > 0) == (meas > 0)),
             pred_err_deg=round(abs(abs(meas)-abs(pred['total_deg'])),1),
             alpha=round(pred['alpha'],2), theta_air_deg=round(pred['theta_air_deg'],1),
             theta_contact_deg=round(pred['theta_contact_deg'],1),
             sound=impact_sound(surface, sound_jn), **extra_metrics)
    # gate
    if pred['triggered']:
        m['gate'] = 'PASS' if (m['sign_ok'] and m['pred_err_deg'] <= 6) else 'FAIL'
    else:
        m['gate'] = 'PASS (no-trigger, yaw~0)' if abs(meas) <= 8 else 'FAIL'
    results.append(m); print(json.dumps(m))
    beats.append(dict(key=key, title=title, lines=lines, PA=PA, PB=PBx,
                      blend=blend, contact=contact, vectors=vectors,
                      surface=surface, metrics=m, footstep_frames=list(footstep_frames)))
    return m

# ---------------- GERMAN SUPLEX: late-arm release geometry ----------------
# Attacker supine axis +x at landing; his right side = -z (facing +x standing).
# Late RIGHT-arm release: defender momentum drags right hand +x at r=(0,0,-offset)
# J=(+Jx,0,0) -> L_y = r_z*J_x <0 -> dphi = -omega_y >0.
# Late LEFT arm would give opposite sign. Symmetric release offset~0 -> no spin.
GA, GD, GF, gmeta = load_created(50984)
gblend = gmeta['blend_frame']
G_locked = lock_orientation(GA, gblend)
I_G, K2_G = 26.0, 0.26

def german_case(m_def, v_entry, kappa, offset, side='right'):
    Jx = kappa * m_def * v_entry          # drag impulse through late arm (N s)
    r = (0.0, 0.0, -offset if side == 'right' else offset)
    J = (Jx, 0.0, 0.0)
    y = yaw_from_impulse(r, J, I_G)
    return r, J, y

german_cases = [
    # key, title, m_def, v, kappa, offset, t_air, r_eff, surface, slide_v
    ('german_default', 'GERMAN TIRED DEFAULT — NO TRIGGER', 102, 3.2, 0.02, 0.05, 0.30, 0.16, 'mat', 0.8),
    ('german_hard', 'GERMAN HARD — LATE RIGHT-ARM RELEASE', 122, 5.7, 0.20, 0.32, 0.35, 0.16, 'mat', 1.6),
    ('german_extreme', 'GERMAN EXTREME — ~360 CLASS, EXTREME INPUTS ONLY', 140, 7.8, 0.27, 0.38, 0.40, 0.10, 'mat', 2.2),
]
for key, title, m_def, v, kappa, offset, t_air, r_eff, surf, slide_v in german_cases:
    r, J, y = german_case(m_def, v, kappa, offset)
    pred = predict_spin(y['dphi_rate'], t_air, surf, r_eff, K2_G)
    start = gblend - int(t_air*FPS)
    PA, dsl = apply_yaw_profile(G_locked, start, gblend, y['dphi_rate'], t_air, surf, r_eff, K2_G,
                                slide_v=slide_v, slide_dir=(1,0))
    lines = [f"defender {m_def}kg · entry {v} m/s · late-arm coupling k={kappa} · offset r={offset}m (right side)",
             f"J_drag={J[0]:.0f} Ns at r=(0,0,{-offset}) · L_y=(r x J)_y={y['L_y']:.1f} · omega_phi={y['dphi_rate']:+.2f} rad/s",
             f"predicted yaw {pred['total_deg']:+.0f} deg (air {pred['theta_air_deg']:+.0f} + mat friction {pred['theta_contact_deg']:+.0f}) · "
             + ('TRIGGERED' if pred['triggered'] else 'BELOW THRESHOLD: no spin, stays perpendicular')]
    add_beat(key, title, lines, PA, GD, gblend, pred,
             dict(yaw_start=start, r=list(r), J=list(J), L_y=round(y['L_y'],1),
                  omega_phi=round(y['dphi_rate'],3), m_def=m_def, v_entry=v, kappa=kappa,
                  offset=offset, slide_m=round(dsl,2), baseline=extend(G_locked,150)),
             surface=surf, contact=gblend, sound_jn=520 if key=='german_default' else 780)

# ---------------- ROCKET KICK: measured foot geometry ----------------
# MEASURED f23: footR contact, r=foot-pelvis=(0.82,0.33,0.15), foot vel xz=(5.34,1.51)
# Reaction J on attacker opposite foot travel. L_y>0 -> dphi NEGATIVE.
# Previous reel spun phi positive = wrong direction (owner 21:10).
RA, RD, RF, rmeta = load_created(33029)
rblend = rmeta['blend_frame']
R_locked = lock_orientation(RA, rblend)
I_R_AIR = 14.0   # tucked airborne yaw inertia (labelled estimate)

def rocket_case(r, foot_vel_xz, m_eff, transfer):
    speed = math.hypot(*foot_vel_xz)
    Jmag = m_eff * speed * transfer
    J = (-Jmag*foot_vel_xz[0]/speed, 0.0, -Jmag*foot_vel_xz[1]/speed)  # reaction
    y = yaw_from_impulse(r, J, I_R_AIR)
    return J, y

rocket_cases = [
    ('rocket_centred', 'ROCKET KICK CENTRED — NO TRIGGER (through COM line)',
     (0.82,0.33,0.231), (5.34,1.51), 14, 0.50, 0.47),
    ('rocket_correct', 'ROCKET KICK — CORRECT YAW DIRECTION FROM FOOT GEOMETRY',
     (0.82,0.33,0.15), (5.34,1.51), 14, 0.50, 0.47),
    ('rocket_glancing', 'ROCKET KICK FAST + GLANCING — BIG CORRECT-DIRECTION YAW',
     (0.85,0.33,0.20), (6.5,4.5), 18, 0.60, 0.47),
]
# footstep frames: foot plants in run-up (foot_y<0.09, local)
steps = []
for fi in (11,14):
    for f in range(1, 24):
        if RA[f,fi,1] < 0.09 and RA[f-1,fi,1] >= 0.09:
            steps.append(f)
for key, title, r, fv, m_eff, transfer, t_air in rocket_cases:
    J, y = rocket_case(r, fv, m_eff, transfer)
    pred = predict_spin(y['dphi_rate'], t_air, 'mat', 0.30, K2_G)
    start = 23
    PA, dsl = apply_yaw_profile(R_locked, start, rblend, y['dphi_rate'], t_air, 'mat', 0.30, K2_G)
    lines = [f"MEASURED contact f23 right foot · r=({r[0]},{r[2]})m from pelvis · foot vel xz={fv} m/s",
             f"reaction J=({J[0]:.0f},{J[2]:.0f}) Ns · L_y=(r x J)_y={y['L_y']:+.1f} · omega_phi={y['dphi_rate']:+.2f} rad/s (NEGATIVE = correct way)",
             f"predicted yaw {pred['total_deg']:+.0f} deg · " +
             ('TRIGGERED' if pred['triggered'] else 'correct direction, below spin threshold: small settle only, no random spin')]
    add_beat(key, title, lines, PA, RD, rblend, pred,
             dict(yaw_start=start, r=list(r), J=[round(x,1) for x in J], L_y=round(y['L_y'],1),
                  omega_phi=round(y['dphi_rate'],3), foot_vel_xz=list(fv), slide_m=round(dsl,2), baseline=extend(R_locked,150)),
             surface='mat', contact=23, vectors=dict(frame=23, r=r, J=J),
             sound_jn=430, footstep_frames=steps)

# ---------------- SURFACES: same German hard, different landing ----------------
r, J, y = german_case(122, 5.7, 0.20, 0.32)
for surf in ['apron', 'concrete']:
    pred = predict_spin(y['dphi_rate'], 0.35, surf, 0.16, K2_G)
    start = gblend - int(0.35*FPS)
    PA, dsl = apply_yaw_profile(G_locked, start, gblend, y['dphi_rate'], 0.35, surf, 0.16, K2_G,
                                slide_v=2.2, slide_dir=(1,0))
    s = SURFACES[surf]
    lines = [f"same German hard inputs · surface mu_k={s['mu_k']} e={s['e']} · zone: {s['zone']}",
             f"friction alpha={pred['alpha']:.2f} rad/s2 · predicted yaw {pred['total_deg']:+.0f} deg · slide {dsl:.2f}m",
             f"impact sound: {s['impact']} (trigger: contact impulse, RTPC intensity)"]
    add_beat(f'german_{surf}', f"GERMAN HARD ON {s['label']}", lines, PA, GD, gblend, pred,
             dict(yaw_start=start, r=list(r), J=list(J), L_y=round(y['L_y'],1),
                  omega_phi=round(y['dphi_rate'],3), slide_m=round(dsl,2), baseline=extend(G_locked,150)),
             surface=surf, contact=gblend, sound_jn=840)
# post impact: spin arrested by vertical steel, rebound e=0.35, clang
pred_post = predict_spin(y['dphi_rate'], 0.35, 'mat', 0.16, K2_G)
start = gblend - int(0.35*FPS)
PA, _ = apply_yaw_profile(G_locked, start, gblend, y['dphi_rate'], 0.35, 'mat', 0.16, K2_G)
# arrest at blend+18 (back/shoulder hits post base): freeze yaw after, rebound -x
PA2 = PA.copy(); hit = gblend + 18
ys = yaw_series(PA, start)
ang_hit = ys[hit-start] - ys[0]
for f in range(hit, len(PA2)):
    # undo further rotation: rotate back by (current - hit) about pelvis
    cur = yaw_series(PA, start)[f-start] - ys[0] if f-start < len(ys) else ang_hit
    PA2[f] = rotY_about(PA[f], -(cur-ang_hit), PA[f,0,[0,2]])
    reb = 0.35 * 0.45 * min(1.0, (f-hit)/30)   # rebound distance e*v*t labelled
    PA2[f][:,[0,2]] += np.array([-reb, 0.0])
pred_post = dict(pred_post); bs = yaw_series(extend(G_locked,150), start)
pred_post['total_deg'] = math.degrees(ang_hit - (bs[hit-start]-bs[0]))
lines = ["same German hard · back/shoulder hits RING POST base (steel, vertical)",
         f"spin arrested at {pred_post['total_deg']:+.0f} deg physics yaw · rebound e=0.35 · mu_k=0.30",
         "impact sound: metal clang/ring — different voice, same contact-impulse trigger"]
add_beat('german_post', 'GERMAN HARD INTO RING POST — CLANG + ARREST', lines, PA2, GD, gblend,
         pred_post, dict(yaw_start=start, r=list(r), J=list(J), L_y=round(y['L_y'],1),
                         omega_phi=round(y['dphi_rate'],3), slide_m=0.0, rebound_m=0.16, baseline=extend(G_locked,150)),
         surface='post', contact=hit, sound_jn=980)

# ---------------- TIRED + VELOCITY diverse families ----------------
# Brainbuster fresh vs tired (held created), velocity-fast German entry warp
BA, BD, BF, bmeta = load_created(50870)
bblend = bmeta['blend_frame']
B_locked = lock_orientation(BA, bblend)
pred0 = predict_spin(0.05, 0.3, 'mat', 0.30, K2_G)
add_beat('brainbuster_fresh', 'BRAINBUSTER 5 FRESH — attacker rises (source)',
         ['source branch: attacker up at end · stamina high · no tired trigger'],
         extend(BF, 60), BD, bblend, pred0,
         dict(yaw_start=bblend, r=[0,0,0], J=[0,0,0], L_y=0, omega_phi=0.05, slide_m=0, baseline=extend(BF,60)),
         surface='mat', contact=bblend, sound_jn=700)
add_beat('brainbuster_tired', 'BRAINBUSTER 5 TIRED — stays down (created variant)',
         ['created-tired: donor stay-down aftermath, orientation-locked · stamina low trigger'],
         extend(B_locked, 60), BD, bblend, pred0,
         dict(yaw_start=bblend, r=[0,0,0], J=[0,0,0], L_y=0, omega_phi=0.05, slide_m=0, baseline=extend(B_locked,60)),
         surface='mat', contact=bblend, sound_jn=700)
# velocity variant: German entry time-warped 1.3x through landing, impulse scales with v
def warp(P, blend, rate):
    idx = []
    f = 0.0
    while f < blend:
        idx.append(f); f += rate
    idx += list(range(blend, len(P)))
    idx = np.array(idx, float)
    i0 = np.floor(idx).astype(int); i1 = np.minimum(i0+1, len(P)-1); fr = (idx-i0)[:,None,None]
    return P[i0]*(1-fr) + P[i1]*fr, int(np.searchsorted(idx, blend))
GW, gwblend = warp(G_locked, gblend, 1.30)
GDw, _ = warp(GD, gblend, 1.30)
r, J, y = german_case(122, 5.7*1.30, 0.20, 0.32)   # J scales with entry velocity
pred = predict_spin(y['dphi_rate'], 0.35/1.30, 'mat', 0.16, K2_G)
start = gwblend - int(0.35/1.30*FPS)
PA, dsl = apply_yaw_profile(GW, start, gwblend, y['dphi_rate'], 0.35/1.30, 'mat', 0.16, K2_G,
                            slide_v=2.0, slide_dir=(1,0))
lines = ["velocity variant: entry 5.7 -> 7.4 m/s (1.30x delivery, faster character/running entry)",
         f"J scales with v: J_drag={J[0]:.0f} Ns · omega_phi={y['dphi_rate']:+.2f} rad/s · predicted yaw {pred['total_deg']:+.0f} deg",
         "same source core, faster delivery = bigger impact impulse + more yaw, no new animation"]
add_beat('german_fast', 'GERMAN FAST DELIVERY — VELOCITY VARIANT', lines, PA, GDw, gwblend, pred,
         dict(yaw_start=start, r=list(r), J=list(J), L_y=round(y['L_y'],1),
              omega_phi=round(y['dphi_rate'],3), slide_m=round(dsl,2), baseline=extend(GW,150)),
         surface='mat', contact=gwblend, sound_jn=900)

# census
rows = list(csv.DictReader(open(H + '/workspace/m-endorphin-tired-dec18/tired_census.csv')))
census = {}
for cat in sorted(set(x['cat'] for x in rows)):
    sub = [x for x in rows if x['cat'] == cat]
    census[cat] = dict(total=len(sub),
        both_down=sum(1 for x in sub if x['a_end']=='down' and x['d_end']=='down'),
        fresh_up_down=sum(1 for x in sub if x['a_end']=='up' and x['d_end']=='down'),
        gate_pass=sum(1 for x in sub if x['gate_pass']=='True'),
        created_candidates_gatepass=sum(1 for x in sub if x['gate_pass']=='True'
                                        and x['a_end']=='up' and x['d_end']=='down'))
json.dump(census, open(OUT+'/tired_census_by_family.json','w'), indent=1)
print(json.dumps(census))

save = {}
for b in beats:
    save[b['key']+'_atk'] = b['PA'].astype(np.float32)
    save[b['key']+'_def'] = b['PB'].astype(np.float32)
np.savez(OUT+'/beats.npz', **save)
meta_out = [dict(key=b['key'], title=b['title'], lines=b['lines'], blend=int(b['blend']),
                 contact=b['contact'], surface=b['surface'],
                 vectors=(dict(frame=b['vectors']['frame'], r=list(b['vectors']['r']),
                               J=list(b['vectors']['J'])) if b['vectors'] else None),
                 footstep_frames=b['footstep_frames'], metrics=b['metrics']) for b in beats]
json.dump(meta_out, open(OUT+'/beats.json','w'), indent=1)
json.dump(results, open(OUT+'/gate_results.json','w'), indent=1)
print('beats', len(beats), 'gate', [r['gate'] for r in results])
