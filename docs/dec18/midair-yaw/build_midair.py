#!/usr/bin/env python3
"""M-Endorphin midair-yaw lane (Dec 18, 2026).

Owner: yaw computed DURING impact / off impact / midair, not only landing.
Physics (yaw_general.py, prior lane): angular impulse at contact
dL = sum r_i x J_i (normal + Coulomb-capped friction impulse opposing
measured foot slip), airborne L conserved (gravity acts at COM, drag
negligible), limb-tuck inertia profile I(t) modulates phi_dot = L_phi/I(t)
(tuck speeds, opening out brakes), landing mat friction arrests.
Source core pre-contact byte-identical (asserted). Procedural bodies only.
No render, no repo landing: parent renders beats.npz + beats.json.

Dropkick 11 CORRECT placement: exact_poses (regression audit843) +
triage place() defender at attacker J_Opponent frame0 (sep0=1.373),
NOT raw part8 overlay (sep0=0).
"""
import os, sys, json, math
import numpy as np
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-midair-yaw-dec18'
sys.path.insert(0, H + '/workspace/m-endorphin-yawdir-dec18')
sys.path.insert(0, H + '/workspace/m-endorphin-german-spin-dec18')
sys.path.insert(0, H + '/workspace/m-endorphin-moreperfect-dec18')
from yaw_general import *
from build_spin import body_yaw, yaw_series, rotY_about, lock_orientation, extend
import triage, audit843   # triage sets audit843.EC to moreperfect exactcache

FPS = 60.0
EXTRA = 90

def angle_series_air_contact(pred):
    series = [(t, th) for t, th, _ in pred['air']['series']]
    t_air, th_air = series[-1]
    w, alpha = pred['phi_dot_land'], pred['alpha']
    T = abs(w)/alpha if alpha else 0.0
    for i in range(1, 121):
        tc = T*i/120
        series.append((t_air+tc, th_air + math.copysign(abs(w)*tc-0.5*alpha*tc*tc, w)))
    return series

def apply_series(P, start, series):
    Q = extend(P, EXTRA)
    ts = np.array([s[0] for s in series]); ths = np.array([s[1] for s in series])
    for f in range(start, len(Q)):
        ang = float(np.interp((f-start)/FPS, ts, ths))
        Q[f] = rotY_about(Q[f], ang, Q[f,0,[0,2]])   # about own pelvis: no orbit
    return Q

def dev_series(P, base, start):
    """Physics-added yaw deviation (deg) vs baseline, per frame from start."""
    Pb = extend(base, max(0, len(P)-len(base)))
    ys = yaw_series(P, start); bs = yaw_series(Pb, start)
    return np.degrees((ys-ys[0])-(bs-bs[0]))

beats, results = [], []

def add_beat(key, title, lines, PA, PB, baseA, baseB, contact, land,
             predA, predB, cA, cB, blend=None, vectors=None, extra=None):
    n = max(len(PA), len(PB))
    PA = extend(PA, n-len(PA)); PB = extend(PB, n-len(PB))
    devA = dev_series(PA, baseA, contact)
    devB = dev_series(PB, baseB, contact)
    arrest_f = min(n-1, land + int(math.ceil(predA['contact']['stop_s']*FPS)))
    meas_air = float(devA[land-contact])          # yaw already accumulated airborne
    meas_total = float(devA[arrest_f-contact])    # after friction arrest
    meas_def = float(devB[min(n-1, arrest_f)-contact])
    trig = predA['triggered']
    g, sign_ok, err = gate_verdict(predA['total_deg'], meas_total, trig, cA['L_phi'])
    air_frac = abs(meas_air)/abs(meas_total) if abs(meas_total) > 1e-9 else 0.0
    midair_ok = (abs(meas_air) >= 15.0 and air_frac >= 0.60) if trig else abs(meas_air) <= 8.0
    tuck_ok = (abs(cA['L_phi']/I_YAW_TUCKED) > abs(predA['phi_dot_start'])
               > abs(predA['phi_dot_land'])) if trig else True
    coreA = bool(np.array_equal(PA[:contact], extend(baseA, EXTRA)[:contact]))
    coreB = bool(np.array_equal(PB[:contact], extend(baseB, EXTRA)[:contact]))
    assert coreA and coreB, (key, coreA, coreB)
    gate = 'PASS' if (g.startswith('PASS') and midair_ok and tuck_ok) else 'FAIL'
    phases = []
    for name, f in [('impact', contact), ('air_early_+6f', contact+6),
                    ('air_mid', (contact+land)//2), ('landing', land),
                    ('friction_arrest_end', arrest_f)]:
        t = (f-contact)/FPS
        if f <= land:
            # model phi_dot = L/I(t) from air series
            ser = predA['air']['series']
            pd = float(np.interp(t, [s[0] for s in ser], [s[2] for s in ser]))
        elif f < arrest_f:
            pd = predA['phi_dot_land'] - math.copysign(predA['alpha']*(t-(land-contact)/FPS),
                                                      predA['phi_dot_land'])
        else:
            pd = 0.0
        phases.append(dict(phase=name, frame=int(f), t_from_impact_s=round(t,3),
                           measured_yaw_deg=round(float(devA[f-contact]),1),
                           phi_dot_rad_s=round(pd,2)))
    m = dict(key=key, title=title, frames=int(n), contact_frame=int(contact),
             landing_frame=int(land), arrest_end_frame=int(arrest_f),
             triggered=bool(trig),
             L_y=round(cA['L_y'],2), L_phi=round(cA['L_phi'],2),
             phi_dot_impact=round(predA['phi_dot_start'],2),
             phi_dot_tuck_peak=round(cA['L_phi']/I_YAW_TUCKED,2),
             phi_dot_landing=round(predA['phi_dot_land'],2),
             predicted_air_deg=round(predA['theta_air_deg'],1),
             predicted_arrest_deg=round(predA['theta_contact_deg'],1),
             predicted_total_deg=round(predA['total_deg'],1),
             measured_air_deg=round(meas_air,1),
             measured_total_deg=round(meas_total,1),
             measured_def_deg=round(meas_def,1),
             predicted_def_deg=round(predB['total_deg'],1),
             air_fraction_of_total=round(air_frac,2),
             pred_err_deg=round(err,1), sign_ok=bool(sign_ok),
             midair_begin_ok=bool(midair_ok), tuck_order_ok=bool(tuck_ok),
             gate=gate, source_core_intact_atk=coreA, source_core_intact_def=coreB,
             min_y_atk=round(float(PA[...,1].min()),3),
             min_y_def=round(float(PB[...,1].min()),3), phases=phases)
    if extra: m.update(extra)
    results.append(m); print(json.dumps(m))
    beats.append(dict(key=key, title=title, lines=lines, PA=PA, PB=PB,
                      blend=blend if blend is not None else land,
                      contact=contact, vectors=vectors, metrics=m))
    return m

# ================================================================ DROPKICK
A = audit843.exact_poses('3EB55F8EF1C64013')
D_raw = audit843.exact_poses('1FA3FB741881EF60')
opp, opp_yaw, opp_src = triage.opp_of('3EB55F8EF1C64013')
D = triage.place(D_raw, (opp, opp_yaw))
sep0 = float(np.linalg.norm(A[0,0]-D[0,0])); sep0_raw = float(np.linalg.norm(A[0,0]-D_raw[0,0]))
assert abs(sep0-1.373) < 0.01 and sep0_raw < 0.01, (sep0, sep0_raw)
CONTACT, LAND = 101, 126     # f101 min foot-chest dist; f126 atk pelvis y min
t_air = (LAND-CONTACT)/FPS
TUCK_DK = [(0, I_YAW_EXTENDED), (0.14, I_YAW_TUCKED), (0.28, I_YAW_TUCKED), (t_air, 20.0)]
feet = []
for fi, lab in [(11,'footL'), (14,'footR')]:
    r = tuple(A[CONTACT,fi]-A[CONTACT,0])
    v = tuple((A[CONTACT,fi]-A[CONTACT-4,fi])[[0,2]]*15)   # approach vel, 4f avg
    feet.append((lab, r, v))
    print('dropkick', lab, 'r', np.round(r,3), 'approach_v_xz', np.round(v,2))
r_def = tuple(D[CONTACT,1]-D[CONTACT,0])
v_n = float(np.mean([v[0] for _,_,v in feet]))              # normal approach speed
slip_z = float(np.mean([v[1] for _,_,v in feet]))           # tangential slip at chest
M_EFF, TRANSFER, MU_CONTACT = 16.0, 0.60, 0.45              # labelled estimates
Jn = M_EFF*v_n*TRANSFER                                     # total normal impulse

def dropkick_case(slip_sign, label):
    """J on attacker per foot: normal -x (chest reaction) + friction
    -sign(slip)*mu_c*Jn in z, Coulomb-capped |Jt|<=mu_c*Jn. slip_sign=0
    is the square/centred contact (no tangential slip, line ~through COM)."""
    Jt = -slip_sign*MU_CONTACT*Jn
    csA, csB = [], []
    for lab, r, v in feet:
        J = (-Jn/2, 0.0, Jt/2)
        csA.append(dict(r=r, J=J, label=lab))
        csB.append(dict(r=r_def, J=tuple(-x for x in J), label=lab+' on chest'))
    return csA, csB, Jt

for key, title, slip_sign, note in [
    ('dropkick_midair_yaw',
     'DROPKICK 11 — YAW BEGINS MIDAIR (glancing contact, friction impulse)', +1,
     'feet slip +z across chest: friction impulse -z at r_x~0.85m torques attacker in the air'),
    ('dropkick_midair_yaw_mirror',
     'DROPKICK 11 MIRROR — SLIP OTHER WAY, MIDAIR YAW FLIPS SIGN', -1,
     'same move, slip -z: friction impulse +z, yaw sign flips (geometry, not random)'),
    ('dropkick_centred_no_trigger',
     'DROPKICK 11 CENTRED — SQUARE BOTH FEET, NO MIDAIR YAW', 0,
     'square contact, no slip, impulse line through COM: L~0, no trigger')]:
    csA, csB, Jt = dropkick_case(slip_sign, key)
    cA = contact_yaw(csA, I_YAW_EXTENDED)
    predA = predict_air_to_rest(cA['L_phi'], t_air, TUCK_DK)
    cB = contact_yaw(csB, I_YAW_EXTENDED)
    predB = predict_air_to_rest(cB['L_phi'], 23/FPS, [(0,I_YAW_EXTENDED),(23/FPS,I_YAW_SUPINE)])
    PA = apply_series(A, CONTACT, angle_series_air_contact(predA))
    PB = apply_series(D, CONTACT, angle_series_air_contact(predB))
    lines = [
        f"Dropkick 11 exact_poses + triage place() sep0={sep0:.3f}m (raw overlay sep0={sep0_raw:.3f} rejected) · impact f{CONTACT} · landing f{LAND} · air {t_air:.2f}s",
        f"measured r footL/footR xz=({feet[0][1][0]:.2f},{feet[0][1][2]:+.2f})/({feet[1][1][0]:.2f},{feet[1][1][2]:+.2f})m · approach v_n={v_n:.1f} slip_z={slip_z:+.1f} m/s",
        f"Jn={Jn:.0f} Ns (m_eff {M_EFF:.0f}kg x transfer {TRANSFER}, labelled) · Jt={Jt:+.0f} Ns (mu_c {MU_CONTACT} cap) · {note}",
        f"IMPACT L_y=(r x J)_y={cA['L_y']:+.1f} -> phi_dot {predA['phi_dot_start']:+.2f} rad/s at impact, yaw starts NOW not at landing",
        f"AIR L conserved, tuck I {I_YAW_EXTENDED:.0f}->{I_YAW_TUCKED:.0f} speeds phi_dot to {cA['L_phi']/I_YAW_TUCKED:+.2f}, opens to {predA['phi_dot_land']:+.2f} coming down · air yaw {predA['theta_air_deg']:+.0f} deg",
        f"LAND f{LAND} mat friction alpha={predA['alpha']:.1f} rad/s2 arrests in {predA['contact']['stop_s']:.2f}s adding {predA['theta_contact_deg']:+.0f} deg · total {predA['total_deg']:+.0f} deg · "
        + ('TRIGGERED' if predA['triggered'] else 'NO-TRIGGER: settle only')]
    add_beat(key, title, lines, PA, PB, A, D, CONTACT, LAND, predA, predB, cA, cB,
             vectors=dict(frame=CONTACT, contacts=cA['per_contact']),
             extra=dict(source='Dropkick 11 a=3EB55F8EF1C64013 d=1FA3FB741881EF60 exact_poses+triage.place',
                        sep0_m=round(sep0,3), sep0_raw_m=round(sep0_raw,3),
                        opp_src=opp_src, Jn_Ns=round(Jn,1), Jt_Ns=round(Jt,1),
                        mu_contact=MU_CONTACT, m_eff_kg=M_EFF, transfer=TRANSFER,
                        v_n_mps=round(v_n,2), slip_z_mps=round(slip_z,2),
                        per_foot=cA['per_contact']))

# ================================================================== ROCKET
z = np.load(f'{H}/workspace/m-endorphin-variant-dec18/created_33029.npz')
RA, RD = z['atk'].astype(float), z['def_'].astype(float)
rmeta = json.loads(str(z['meta'])); blend = rmeta['blend_frame']
R_locked = lock_orientation(RA, blend)
RCONTACT, RLAND = 23, blend
t_air_r = (RLAND-RCONTACT)/FPS
TUCK_R = [(0, I_YAW_EXTENDED), (0.18, I_YAW_TUCKED), (0.35, I_YAW_TUCKED), (t_air_r, 20.0)]
for key, title, r, fv, m_eff, transfer, rdef_z, note in [
    ('rocket_midair_yaw', 'ROCKET KICK — YAW BEGINS MIDAIR (foot right of COM)',
     (0.85,0.33,0.20), (6.5,4.5), 18, 0.60, -0.10,
     'fast+glancing variant (labelled): reaction line misses COM, L set at impact'),
    ('rocket_centred_no_trigger', 'ROCKET KICK CENTRED — LINE THROUGH COM, NO YAW',
     (0.82,0.33,0.231), (5.34,1.51), 14, 0.50, 0.0,
     'measured source contact geometry: line through COM, L~0 however hard')]:
    r_def_r = (-0.15, 0.35, rdef_z)
    J_atk, J_def = strike_impulses(r, r_def_r, fv, m_eff, transfer)
    cA = contact_yaw([dict(r=r, J=J_atk, label='footR')], I_YAW_EXTENDED)
    predA = predict_air_to_rest(cA['L_phi'], t_air_r, TUCK_R)
    cB = contact_yaw([dict(r=r_def_r, J=J_def, label='receiver chest')], I_YAW_EXTENDED)
    predB = predict_air_to_rest(cB['L_phi'], 0.50, [(0,I_YAW_EXTENDED),(0.50,I_YAW_SUPINE)])
    PA = apply_series(R_locked, RCONTACT, angle_series_air_contact(predA))
    PB = apply_series(RD, RCONTACT, angle_series_air_contact(predB))
    off = com_line_offset((r[0], r[2]), (J_atk[0], J_atk[2]))
    lines = [
        f"Rocket Kick 1 variant · impact f{RCONTACT} · landing/blend f{RLAND} · air {t_air_r:.2f}s · {note}",
        f"foot r=({r[0]},{r[2]})m · foot vel xz={fv} m/s · reaction J=({J_atk[0]:.0f},{J_atk[2]:.0f}) Ns · COM-line offset {off:+.3f}m",
        f"IMPACT L_y={cA['L_y']:+.1f} -> phi_dot {predA['phi_dot_start']:+.2f} rad/s immediately, before any landing",
        f"AIR L conserved, tuck I {I_YAW_EXTENDED:.0f}->{I_YAW_TUCKED:.0f} speeds to {cA['L_phi']/I_YAW_TUCKED:+.2f}, opens to {predA['phi_dot_land']:+.2f} · air yaw {predA['theta_air_deg']:+.0f} deg",
        f"LAND mat friction arrests adding {predA['theta_contact_deg']:+.0f} deg · total {predA['total_deg']:+.0f} deg · "
        + ('TRIGGERED' if predA['triggered'] else 'NO-TRIGGER: settle only')]
    add_beat(key, title, lines, PA, PB, R_locked, RD, RCONTACT, RLAND,
             predA, predB, cA, cB, blend=blend,
             vectors=dict(frame=RCONTACT, contacts=cA['per_contact']),
             extra=dict(source='Rocket Kick 1 created_33029 variant',
                        com_line_offset_m=round(off,3), r=list(r), foot_vel_xz=list(fv),
                        J_atk=[round(x,1) for x in J_atk]))

# -------------------------------------------------------------------- save
save = {}
for b in beats:
    save[b['key']+'_atk'] = b['PA'].astype(np.float32)
    save[b['key']+'_def'] = b['PB'].astype(np.float32)
np.savez(f'{OUT}/beats.npz', **save)
json.dump([dict(key=b['key'], title=b['title'], lines=b['lines'], blend=b['blend'],
                contact=b['contact'], vectors=b['vectors'], metrics=b['metrics'])
           for b in beats], open(f'{OUT}/beats.json','w'), indent=1)
json.dump(results, open(f'{OUT}/gate_results.json','w'), indent=1)
print('beats', len(beats), 'gates', [r['gate'] for r in results])
for r in results:
    print(r['key'], 'air pred/meas', r['predicted_air_deg'], r['measured_air_deg'],
          '| total pred/meas', r['predicted_total_deg'], r['measured_total_deg'],
          '| air_frac', r['air_fraction_of_total'], r['gate'])
