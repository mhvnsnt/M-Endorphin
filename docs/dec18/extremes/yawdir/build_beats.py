#!/usr/bin/env python3
"""Build general yaw-direction proof beats (lane 1/3, Dec 18 2026).
Every yaw sign/magnitude computed in yaw_general.py from contact geometry,
midair L conservation + tuck, sliding patch friction, opponent coupling
kappa, or directional-input release rotation. Nothing labelled-then-rotated,
no random spin. Source core before each physics start frame is byte-identical
to baseline (asserted). Procedural bodies only. No video, no repo landing:
parent integrates beats.npz + beats.json + gate_results.json.
"""
import os, sys, json, math
import numpy as np
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-yawdir-dec18'
VAR = H + '/workspace/m-endorphin-variant-dec18'
SRC = H + '/workspace/m-endorphin-source-physics-dec17'
sys.path.insert(0, OUT)
sys.path.insert(0, H + '/workspace/m-endorphin-german-spin-dec18')
from yaw_general import *
from build_spin import body_yaw, yaw_series, rotY_about, lock_orientation, extend

FPS = 60.0
JOINTS = ['pelvis','chest','head','shL','elL','haL','shR','elR','haR',
          'hipL','kneeL','footL','hipR','kneeR','footR']
EXTRA = 150

def load_created(motion):
    z = np.load(f'{VAR}/created_{motion}.npz')
    return (z['atk'].astype(float), z['def_'].astype(float),
            json.loads(str(z['meta'])))

def angle_series_air_contact(pred):
    """(t, theta_rad) from contact through air + mat-friction stop."""
    series = [(t, th) for t, th, _ in pred['air']['series']]
    t_air = series[-1][0]; th_air = series[-1][1]
    w = pred['phi_dot_land']; alpha = pred['alpha']
    T = abs(w)/alpha if alpha else 0.0
    for i in range(1, 121):
        tc = T*i/120
        series.append((t_air+tc, th_air + math.copysign(
            abs(w)*tc-0.5*alpha*tc*tc, w)))
    return series

def apply_series(P, start, series, slide=None):
    """Rotate frames >= start about own pelvis vertical axis by theta(t).
    slide=(world_dir_xz_unit, distance_m, stop_s, slide_start_frame)."""
    Q = extend(P, EXTRA)
    ts = np.array([s[0] for s in series]); ths = np.array([s[1] for s in series])
    for f in range(start, len(Q)):
        t = (f-start)/FPS
        ang = float(np.interp(t, ts, ths))
        Q[f] = rotY_about(Q[f], ang, Q[f,0,[0,2]])
        if slide:
            direction, dist, stop_s, s0 = slide
            ts_ = max(0.0, (f-s0)/FPS)
            frac = 1.0 if ts_ >= stop_s else (2*ts_/stop_s-(ts_/stop_s)**2)
            Q[f][:,[0,2]] += np.array(direction)*dist*frac
    return Q

def measured_yaw(P, baseline, start):
    """Physics-added yaw only: deviation vs baseline body-axis change."""
    Pb = extend(baseline, max(0, len(P)-len(baseline)))
    ys = yaw_series(P, start); bs = yaw_series(Pb, start)
    return math.degrees((ys[-1]-ys[0])-(bs[-1]-bs[0]))

beats, results = [], []

def add_beat(key, title, lines, PA, PB, baseA, baseB, startA, startB,
             predA, predB, trigA, trigB, LphiA=None, LphiB=None,
             blend=None, contact=None, vectors=None, extra=None):
    n = max(len(PA), len(PB))
    PA = extend(PA, n-len(PA)); PB = extend(PB, n-len(PB))
    measA = measured_yaw(PA, baseA, startA)
    measB = measured_yaw(PB, baseB, startB)
    gA, sA, eA = gate_verdict(predA, measA, trigA, LphiA)
    gB, sB, eB = gate_verdict(predB, measB, trigB, LphiB)
    gate = 'PASS' if gA.startswith('PASS') and gB.startswith('PASS') else 'FAIL'
    # source core intact before physics start (both bodies)
    coreA = bool(np.array_equal(PA[:startA], extend(baseA, EXTRA)[:startA]))
    coreB = bool(np.array_equal(PB[:startB], extend(baseB, EXTRA)[:startB]))
    assert coreA and coreB, (key, coreA, coreB)
    m = dict(key=key, title=title, frames=int(n), blend=blend, contact=contact,
             predicted_yaw_atk_deg=round(predA,1), measured_yaw_atk_deg=round(measA,1),
             predicted_yaw_def_deg=round(predB,1), measured_yaw_def_deg=round(measB,1),
             triggered_atk=bool(trigA), triggered_def=bool(trigB),
             sign_ok_atk=sA, sign_ok_def=sB,
             pred_err_atk_deg=round(eA,1), pred_err_def_deg=round(eB,1),
             gate_atk=gA, gate_def=gB, gate=gate,
             source_core_intact_atk=coreA, source_core_intact_def=coreB,
             first_modified_frame_atk=int(startA), first_modified_frame_def=int(startB),
             min_y_atk=round(float(PA[...,1].min()),3),
             min_y_def=round(float(PB[...,1].min()),3))
    if extra:
        m.update(extra)
    results.append(m); print(json.dumps(m))
    beats.append(dict(key=key, title=title, lines=lines, PA=PA, PB=PB,
                      blend=blend, contact=contact, vectors=vectors, metrics=m))
    return m

def receiver_pred(r_def, J_def, t_air=0.50):
    c = contact_yaw([dict(r=r_def, J=J_def, label='receiver chest')], I_YAW_EXTENDED)
    p = predict_air_to_rest(c['L_phi'], t_air, [(0, I_YAW_EXTENDED), (t_air, I_YAW_SUPINE)])
    return c, p

# ============================================================ ROCKET KICK
# Measured source contact f23 (prior lane): r=(0.82,0.33,0.15), foot vel
# xz=(5.34,1.51). Fast+glancing variant inputs below are labelled; the ONLY
# change between right/left beats is which side of the COM the foot line
# passes (mirror z of r and foot velocity) -> opposite yaw signs.
RA, RD, rmeta = load_created(33029)
rblend = rmeta['blend_frame']
R_locked = lock_orientation(RA, rblend)
TUCK = [(0, I_YAW_EXTENDED), (0.18, I_YAW_TUCKED), (0.35, I_YAW_TUCKED), (0.47, 20.0)]
rocket_cases = [
    ('rocket_foot_right_of_com', 'ROCKET KICK — FOOT RIGHT OF COM, YAW ONE WAY',
     (0.85,0.33,0.20), (6.5,4.5), 18, 0.60, -0.10),
    ('rocket_foot_left_of_com', 'ROCKET KICK — FOOT LEFT OF COM, YAW THE OTHER WAY',
     (0.85,0.33,-0.20), (6.5,-4.5), 18, 0.60, 0.10),
    ('rocket_centred_no_trigger', 'ROCKET KICK CENTRED — LINE THROUGH COM, NO YAW',
     (0.82,0.33,0.231), (5.34,1.51), 14, 0.50, 0.0),
]
for key, title, r, fv, m_eff, transfer, rdef_z in rocket_cases:
    r_def = (-0.15, 0.35, rdef_z)
    J_atk, J_def = strike_impulses(r, r_def, fv, m_eff, transfer)
    c = contact_yaw([dict(r=r, J=J_atk, label='footR')], I_YAW_EXTENDED)
    pred = predict_air_to_rest(c['L_phi'], 0.47, TUCK)
    PA = apply_series(R_locked, 23, angle_series_air_contact(pred))
    cB, predB = receiver_pred(r_def, J_def)
    PB = apply_series(RD, 23, angle_series_air_contact(predB))
    off = com_line_offset((r[0], r[2]), (J_atk[0], J_atk[2]))
    phi_tuck = c['L_phi']/I_YAW_TUCKED
    lines = [
        f"foot contact r=({r[0]},{r[2]})m from pelvis · foot vel xz={fv} m/s (fast+glancing variant; centred = measured source)",
        f"reaction J=({J_atk[0]:.0f},{J_atk[2]:.0f}) Ns · COM-line offset {off:+.3f}m · L_y=(r x J)_y={c['L_y']:+.1f} · sign(delta_phi)=-sign(L_y)",
        f"midair L conserved, tuck I {I_YAW_EXTENDED:.0f}->{I_YAW_TUCKED:.0f}: phi_dot {pred['phi_dot_start']:+.2f}->{phi_tuck:+.2f} tucked->{pred['phi_dot_land']:+.2f} rad/s at landing (opens out coming down)",
        f"predicted attacker yaw {pred['total_deg']:+.0f} deg (air {pred['theta_air_deg']:+.0f} + mat {pred['theta_contact_deg']:+.0f}) · "
        + ('TRIGGERED' if pred['triggered'] else 'BELOW THRESHOLD: settle only, no random spin')]
    add_beat(key, title, lines, PA, PB, R_locked, RD, 23, 23,
             pred['total_deg'], predB['total_deg'],
             pred['triggered'], predB['triggered'], c['L_phi'], cB['L_phi'],
             blend=rblend, contact=23,
             vectors=dict(frame=23, contacts=c['per_contact']),
             extra=dict(r=list(r), J_atk=[round(x,1) for x in J_atk],
                        L_y=round(c['L_y'],1), com_line_offset_m=round(off,3),
                        phi_dot_start=round(pred['phi_dot_start'],2),
                        phi_dot_tuck_peak=round(phi_tuck,2),
                        phi_dot_land=round(pred['phi_dot_land'],2),
                        theta_air_deg=round(pred['theta_air_deg'],1),
                        theta_contact_deg=round(pred['theta_contact_deg'],1)))

# =============================================================== DROPKICK
# Source guide extracted by name from registry: Dropkick 11 (paired,
# exact_source_fk_root_hierarchy), guides_source_all_part8.js, 30Hz -> 60Hz.
txt = open(f'{SRC}/guides_source_all_part8.js').read()
registry = json.loads(txt[txt.index('=')+1:].rstrip().rstrip(';'))
guide = registry['motion_50583_3EB55F8E_1FA3FB74']
assert guide['name'] == 'Dropkick 11'
A30 = np.array([[f['a'][j] for j in JOINTS] for f in guide['frames']], float)
D30 = np.array([[f['d'][j] for j in JOINTS] for f in guide['frames']], float)
def upsample(P):
    idx = np.arange(0, len(P)-0.5, 0.5)
    i0 = np.floor(idx).astype(int); i1 = np.minimum(i0+1, len(P)-1)
    fr = (idx-i0)[:,None,None]
    return P[i0]*(1-fr)+P[i1]*fr
DA, DD = upsample(A30), upsample(D30)
contact30, land30 = 52, 63          # max foot extension; pelvis y~0.12 landing
contact, land = contact30*2, land30*2
t_air_dk = (land-contact)/FPS
contacts_atk, contacts_def = [], []
for fi, label in [(11,'footL'), (14,'footR')]:
    r = tuple(A30[contact30,fi]-A30[contact30,0])
    fv = tuple((A30[contact30,fi]-A30[contact30-2,fi])[[0,2]]/(2/30))
    r_def = tuple(D30[contact30,1]-D30[contact30,0])
    J_atk, J_def = strike_impulses(r, r_def, fv, m_eff=9, transfer=0.5)
    contacts_atk.append(dict(r=r, J=J_atk, label=label))
    contacts_def.append(dict(r=r_def, J=J_def, label=label+' on chest'))
    print('dropkick', label, 'r', np.round(r,3), 'footvel_xz', np.round(fv,2),
          'J_atk', np.round(J_atk,1))
c_dk = contact_yaw(contacts_atk, I_YAW_EXTENDED)
air_dk = midair_yaw(c_dk['L_phi'], t_air_dk,
                    [(0, I_YAW_EXTENDED), (0.15, I_YAW_TUCKED), (t_air_dk, 20.0)])
cB_dk = contact_yaw(contacts_def, I_YAW_EXTENDED)
predB_dk = predict_air_to_rest(cB_dk['L_phi'], 0.53,
                               [(0, I_YAW_EXTENDED), (0.53, I_YAW_SUPINE)])
PB_dk = apply_series(DD, contact, angle_series_air_contact(predB_dk))
# sliding phase: labelled hard-slide variant input (faster entry momentum);
# source-measured pelvis slide speed is only ~0.7 m/s (see RESEARCH_YAW.md)
V_SLIDE = (-3.4, 0.3)
body_phi_land = body_yaw(DA, land)
slide_dir_world = rot_xz((V_SLIDE[0]/math.hypot(*V_SLIDE),
                          V_SLIDE[1]/math.hypot(*V_SLIDE)), body_phi_land)
PATCH_ASYM = [dict(r_xz=(0.55,0.25), load=0.55, mu=0.85, label='left shoulder catch'),
              dict(r_xz=(0.55,-0.25), load=0.05, mu=0.45, label='right shoulder'),
              dict(r_xz=(-0.55,0.18), load=0.20, mu=0.45, label='left hip'),
              dict(r_xz=(-0.55,-0.18), load=0.20, mu=0.45, label='right hip')]
PATCH_SYM = [dict(r_xz=p['r_xz'], load=0.25, label=p['label']) for p in PATCH_ASYM]
for key, title, patches, note in [
    ('dropkick_both_feet_slide_catch',
     'DROPKICK 11 — BOTH FEET CANCEL, SHOULDER-CATCH SLIDE YAWS', PATCH_ASYM,
     'left shoulder catches (load 0.55, mu 0.85): asymmetric patch torque yaws the slide'),
    ('dropkick_symmetric_slide',
     'DROPKICK 11 — SAME SLIDE, SYMMETRIC PATCHES, NO YAW', PATCH_SYM,
     'equal patch loads: friction torques cancel, slide stays straight')]:
    slide = sliding_yaw(patches, V_SLIDE, air_dk['phi_dot_land'])
    total = air_dk['theta_deg'] + slide['theta_deg']
    triggered = abs(total) >= THETA_TRIGGER_DEG
    series = [(t, th) for t, th, _ in air_dk['series']]
    series += [(t_air_dk+t, air_dk['theta_rad']+th) for t, th, _ in slide['series'][1:]]
    PA = apply_series(DA, contact, series,
                      slide=(slide_dir_world, slide['slide_m'], slide['stop_s'], land))
    lines = [
        f"source Dropkick 11 (motion_50583_3EB55F8E_1FA3FB74) 30Hz->60Hz · both-feet contact f{contact} · landing f{land}",
        f"both feet: L_y sum={c_dk['L_y']:+.1f} (per-foot " +
        ', '.join(f"{p['label']} {p['L_y']:+.1f}" for p in c_dk['per_contact']) +
        f") · phi_dot at landing {air_dk['phi_dot_land']:+.2f} rad/s — symmetric contact nearly cancels",
        f"hard-slide variant v={V_SLIDE} m/s · {note}",
        f"slide torque_y0={slide['tau_y_initial']:+.0f} Nm · slide yaw {slide['theta_deg']:+.0f} deg over {slide['stop_s']:.2f}s / {slide['slide_m']:.2f}m · total predicted {total:+.0f} deg · "
        + ('TRIGGERED' if triggered else 'BELOW THRESHOLD: no spin')]
    add_beat(key, title, lines, PA, PB_dk, DA, DD, contact, contact,
             total, predB_dk['total_deg'], triggered, predB_dk['triggered'],
             c_dk['L_phi'] if abs(c_dk['L_phi']) > 1 else None, cB_dk['L_phi'],
             blend=land, contact=contact,
             vectors=dict(frame=contact, contacts=c_dk['per_contact']),
             extra=dict(source='Dropkick 11 motion_50583_3EB55F8E_1FA3FB74 part8',
                        L_y_both_feet=round(c_dk['L_y'],1),
                        per_foot=c_dk['per_contact'],
                        theta_air_deg=round(air_dk['theta_deg'],1),
                        theta_slide_deg=round(slide['theta_deg'],1),
                        slide_m=round(slide['slide_m'],2),
                        slide_stop_s=round(slide['stop_s'],2),
                        tau_y_initial=round(slide['tau_y_initial'],1),
                        v_slide=list(V_SLIDE),
                        patches=[dict(label=p['label'], r_xz=list(p['r_xz']),
                                      load=p['load'], mu=p.get('mu', MU_K['mat']))
                                 for p in patches]))

# ============================================ OPPONENT COUPLING (kappa)
GA, GD, gmeta = load_created(50984); gblend = gmeta['blend_frame']
G_locked = lock_orientation(GA, gblend)
BA, BD, bmeta = load_created(50870); bblend = bmeta['blend_frame']
B_locked = lock_orientation(BA, bblend)
coupling_cases = [
    ('german_opponent_follows', 'GERMAN — OPPONENT YAW FOLLOWS THROWER (tight grip, aligned)',
     G_locked, GD, gblend, 0.90, 10, 5.7, 1.4, 0.45),
    ('german_opponent_no_yaw', 'GERMAN — OPPONENT DOES NOT YAW (early release, cross angle)',
     G_locked, GD, gblend, 0.15, 75, 3.2, 1.4, 0.45),
    ('brainbuster_opponent_partial', 'BRAINBUSTER — OPPONENT PARTIAL YAW (mid grip, 30 deg)',
     B_locked, BD, bblend, 0.75, 30, 5.0, 1.5, 0.45),
]
for key, title, baseA, baseB, blend, grip, ang, vel, thrower_phi_dot, t_air in coupling_cases:
    cp = opponent_coupling(grip, ang, vel)
    oy = opponent_yaw(thrower_phi_dot, cp)
    pred = predict_air_to_rest(oy['L_phi'], t_air,
                               [(0, I_YAW_EXTENDED), (t_air, I_YAW_SUPINE)])
    start = blend - int(t_air*FPS)
    PB = apply_series(baseB, start, angle_series_air_contact(pred))
    PA = extend(baseA, EXTRA)
    lines = [
        f"grip={grip} · throw angle vs opponent axis={ang} deg · rel velocity={vel} m/s -> kappa={cp['kappa']:.3f} "
        f"({'follows' if cp['follows'] else 'partial' if cp['partial'] else 'no follow'})",
        f"thrower release phi_dot={thrower_phi_dot:+.2f} rad/s (labelled) · opponent phi_dot=kappa*thrower={oy['phi_dot']:+.2f} rad/s",
        f"predicted opponent yaw {pred['total_deg']:+.0f} deg (air {pred['theta_air_deg']:+.0f} + mat {pred['theta_contact_deg']:+.0f}) · attacker source/locked, yaw 0 · "
        + ('TRIGGERED' if pred['triggered'] else 'BELOW THRESHOLD: opponent stays put')]
    add_beat(key, title, lines, PA, PB, baseA, baseB, blend, start,
             0.0, pred['total_deg'], False, pred['triggered'],
             None, oy['L_phi'], blend=blend, contact=start,
             vectors=dict(frame=start, contacts=[]),
             extra=dict(first_modified_frame_atk=None, kappa=round(cp['kappa'],3), grip=grip,
                        throw_angle_deg=ang, rel_velocity=vel,
                        thrower_phi_dot=thrower_phi_dot,
                        opponent_phi_dot=round(oy['phi_dot'],2),
                        theta_air_deg=round(pred['theta_air_deg'],1),
                        theta_contact_deg=round(pred['theta_contact_deg'],1)))

# ============================================ DIRECTIONAL-INPUT THROW
# Same German source; input vector left/right of throw direction rotates
# release velocity (authority 0.65). Defender trajectory rotates about the
# thrower pelvis from release to landing, ramped; landing side flips.
release = gblend - 36
throw_off = GD[gblend,0,[0,2]] - GA[gblend,0,[0,2]]
throw_dir = tuple(throw_off/np.linalg.norm(throw_off))
release_vel = (throw_dir[0]*3.2, throw_dir[1]*3.2)
pivot = GA[release,0,[0,2]].copy()
base_offset_end = GD[gblend+60,0,[0,2]] - GA[gblend+60,0,[0,2]]
for key, title, input_ang_deg in [
    ('directional_throw_left', 'GERMAN + INPUT LEFT — OPPONENT LANDS LEFT', 55),
    ('directional_throw_right', 'GERMAN + INPUT RIGHT — OPPONENT LANDS RIGHT', -55)]:
    input_vec = rot_xz(throw_dir, math.radians(input_ang_deg))
    dt_ = directional_throw(release_vel, input_vec, authority=0.65)
    rot = math.radians(dt_['rotation_deg'])
    PB = extend(GD, EXTRA)
    for f in range(release, len(PB)):
        u = min(1.0, max(0.0, (f-release)/(gblend-release)))
        ang = rot*(u*u*(3-2*u))
        PB[f] = rotY_about(PB[f], ang, pivot)
    PA = extend(G_locked, EXTRA)
    pred_end = np.array(pivot) + np.array(rot_xz(tuple(GD[gblend+60,0,[0,2]]-pivot), rot))
    pred_lat = landing_side(throw_dir, tuple(pred_end-G_locked[gblend+60,0,[0,2]]))
    meas_off = PB[gblend+60,0,[0,2]] - PA[gblend+60,0,[0,2]]
    meas_lat = landing_side(throw_dir, tuple(meas_off))
    side_ok = (pred_lat > 0) == (meas_lat > 0) and (meas_lat > 0) == (input_ang_deg > 0)
    lines = [
        f"same German Suplex 6 source · input {input_ang_deg:+d} deg from throw direction · authority 0.65",
        f"release velocity {tuple(round(x,2) for x in release_vel)} -> {tuple(round(x,2) for x in dt_['vel_xz'])} m/s (rotated {dt_['rotation_deg']:+.0f} deg, speed kept)",
        f"opponent landing lateral offset {meas_lat:+.2f}m ({'left' if meas_lat>0 else 'right'} of throw line) · opponent yaw {dt_['rotation_deg']:+.0f} deg · attacker unchanged"]
    m = add_beat(key, title, lines, PA, PB, G_locked, GD,
                 gblend, release, 0.0, dt_['rotation_deg'], False, True,
                 None, None, blend=gblend, contact=release,
                 vectors=dict(frame=release, contacts=[],
                              release_vel=list(release_vel),
                              steered_vel=list(dt_['vel_xz']),
                              input_vec=list(input_vec)),
                 extra=dict(first_modified_frame_atk=None, input_angle_deg=input_ang_deg, authority=0.65,
                            rotation_deg=round(dt_['rotation_deg'],1),
                            predicted_lateral_m=round(pred_lat,2),
                            measured_lateral_m=round(meas_lat,2),
                            landing_side='left' if meas_lat > 0 else 'right',
                            side_ok=bool(side_ok)))
    if not side_ok:
        m['gate'] = 'FAIL'; m['gate_def'] = 'FAIL (landing side)'

# ------------------------------------------------------------------ save
save = {}
for b in beats:
    save[b['key']+'_atk'] = b['PA'].astype(np.float32)
    save[b['key']+'_def'] = b['PB'].astype(np.float32)
np.savez(f'{OUT}/beats.npz', **save)
meta_out = [dict(key=b['key'], title=b['title'], lines=b['lines'],
                 blend=b['blend'], contact=b['contact'], vectors=b['vectors'],
                 metrics=b['metrics']) for b in beats]
json.dump(meta_out, open(f'{OUT}/beats.json', 'w'), indent=1)
json.dump(results, open(f'{OUT}/gate_results.json', 'w'), indent=1)
print('beats', len(beats), 'gates', [r['gate'] for r in results])
for r in results:
    print(r['key'], 'atk pred/meas', r['predicted_yaw_atk_deg'], r['measured_yaw_atk_deg'],
          '| def pred/meas', r['predicted_yaw_def_deg'], r['measured_yaw_def_deg'], r['gate'])
