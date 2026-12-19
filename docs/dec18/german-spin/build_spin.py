#!/usr/bin/env python3
"""German Suplex 6 created-tired: orientation-locked default + coded spin variants.

Owner verdict Dec 18 20:48 CST: liked tired German, but attacker rotated on
his back when he should stay perpendicular; spin only with enough force/torque.

Root cause: donor tired segment (SCM2 collapse) itself yaws ~101deg during
aftermath; create_variants.py aligned donor yaw only at segment start.

Fix (default): per-frame counter-rotation of aftermath about attacker pelvis
vertical axis, locking body long-axis yaw to the SOURCE landing-frame yaw.
Source core (f<blend) untouched byte-for-byte.

Spin variants: angular momentum about vertical axis through pelvis, added
only after back contact (blend frame). Coulomb mat friction: constant angular
deceleration alpha=1.10 rad/s^2 (friction torque I*alpha, I=26 kg m^2 supine
body about vertical axis => 28.6 Nm). Initial omega0 = sqrt(2*alpha*theta),
stop time T=omega0/alpha, angle theta=omega0^2/(2 alpha). Same friction for
every variant; only release angular impulse differs. Default omega0=0.15
rad/s => 0.6deg, i.e. no visible rotation (insufficient torque, as owner said).
"""
import os, json, math
import numpy as np

H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-german-spin-dec18'
VAR = H + '/workspace/m-endorphin-variant-dec18'
ALPHA = 1.10          # rad/s^2 mat friction angular deceleration
INERTIA = 26.0        # kg m^2, supine body about vertical pelvis axis
FPS = 60.0

def body_yaw(P, f):
    v = P[f,1] - P[f,0]; v = np.array([v[0],0,v[2]])
    if np.linalg.norm(v) < 0.08:
        v = P[f,9] - P[f,12]; v = np.array([v[0],0,v[2]])
    return math.atan2(v[2], v[0])

def yaw_series(P, start):
    return np.unwrap([body_yaw(P,f) for f in range(start, len(P))])

def rotY_about(P, ang, pivot_xz):
    """Rotate joints (...,3) about vertical axis through pivot_xz by ang.
    Sign convention matches body_yaw increase: yaw' = yaw + ang.
    yaw=atan2(z,x); rotating vector by +ang in atan2 sense:
    x' = cos*x - sin*z ; z' = sin*x + cos*z."""
    c, s = math.cos(ang), math.sin(ang)
    Q = P.copy()
    x = Q[...,0] - pivot_xz[0]; z = Q[...,2] - pivot_xz[1]
    Q[...,0] = pivot_xz[0] + c*x - s*z
    Q[...,2] = pivot_xz[1] + s*x + c*z
    return Q

def lock_orientation(P, blend):
    """Counter-rotate aftermath so body yaw stays at landing yaw, and anchor
    pelvis XZ at landing (mat stiction: downed body stays where source puts
    it; donor pelvis drift removed)."""
    Q = P.copy()
    ys = yaw_series(P, blend)
    anchor = P[blend,0,[0,2]].copy()
    for i, f in enumerate(range(blend, len(P))):
        Q[f] = rotY_about(P[f], -(ys[i]-ys[0]), P[f,0,[0,2]])
        Q[f][:,[0,2]] += anchor - Q[f][0,[0,2]]
    return Q

def spin_angle(t, omega0):
    """Angle turned by time t under Coulomb friction decel ALPHA."""
    T = omega0 / ALPHA
    if t <= 0: return 0.0
    if t >= T: return omega0*omega0/(2*ALPHA)
    return omega0*t - 0.5*ALPHA*t*t

def apply_spin(P, blend, omega0, direction=+1):
    Q = P.copy()
    for f in range(blend, len(P)):
        t = (f-blend)/FPS
        Q[f] = rotY_about(P[f], direction*spin_angle(t, omega0), P[f,0,[0,2]])
    return Q

def extend(P, extra):
    if extra <= 0: return P
    return np.concatenate([P, np.repeat(P[-1:], extra, axis=0)], axis=0)

def metrics(PA, PB, blend, target_deg):
    ys = yaw_series(PA, blend)
    yaw_change = math.degrees(ys[-1]-ys[0])
    # min joint-joint distance attacker vs defender after blend
    d = np.linalg.norm(PA[blend:, :, None, :] - PB[blend:, None, :, :], axis=3)
    pelvis_slide = float(np.linalg.norm(PA[-1,0,[0,2]]-PA[blend,0,[0,2]]))
    return dict(
        yaw_change_deg=round(yaw_change,2),
        target_deg=target_deg,
        yaw_error_deg=round(abs(abs(yaw_change)-abs(target_deg)),2),
        max_yaw_dev_from_final_deg=round(float(math.degrees(np.max(np.abs(ys-ys[-1])))),2) if target_deg==0 else None,
        min_joint_dist_aftermath_m=round(float(d.min()),3),
        pelvis_slide_m=round(pelvis_slide,3),
        min_y_m=round(float(PA[...,1].min()),3),
        atk_pelvis_y_end=round(float(PA[-1,0,1]),3),
    )

# variant definitions: (key,label,target_deg,entry_mps,def_mass,atk_stamina,reason)
VARIANTS = [
    ('default','DEFAULT TIRED — NO SPIN',0,   3.2,102,32,'normal release, torque below mat friction: stays perpendicular'),
    ('spin45','SPIN 45°',45,  4.0,108,48,'harder snap, off-centre release gives angular impulse'),
    ('spin90','SPIN 90°',90,  4.8,115,55,'running entry + heavy defender momentum carries through release'),
    ('spin180','SPIN 180°',180,5.7,122,62,'full-speed entry, late one-arm release = strong torque'),
    ('spin360','SPIN 360°',360,6.8,130,70,'max velocity + heaviest defender + whip release, full turn on back'),
]

def build(motion, variants, extra=120):
    z = np.load(f'{VAR}/created_{motion}.npz')
    meta = json.loads(str(z['meta'])); blend = meta['blend_frame']
    atk_created = z['atk'].astype(float); PB0 = z['def_'].astype(float)
    locked = lock_orientation(atk_created, blend)
    # verify source core untouched
    assert np.array_equal(locked[:blend], atk_created[:blend])
    PAx = extend(locked, extra); PBx = extend(PB0, extra)
    out = {}
    for key,label,target,entry,dmass,stam,reason in variants:
        if target == 0:
            omega0 = 0.15
        else:
            omega0 = math.sqrt(2*ALPHA*math.radians(target))
        PA = apply_spin(PAx, blend, omega0)
        m = metrics(PA, PBx, blend, target)
        m.update(key=key,label=label,motion=motion,blend_frame=blend,
                 frames=len(PA),entry_mps=entry,def_mass_kg=dmass,
                 atk_stamina=stam,reason=reason,
                 omega0_rad_s=round(omega0,3),
                 omega0_deg_s=round(math.degrees(omega0),1),
                 angular_impulse_Nms=round(INERTIA*omega0,1),
                 friction_torque_Nm=round(INERTIA*ALPHA,1),
                 spin_stop_s=round(omega0/ALPHA,2),
                 alpha_rad_s2=ALPHA,inertia_kgm2=INERTIA)
        out[key] = (PA, PBx, m)
        print(json.dumps(m))
    return out, meta

if __name__ == '__main__':
    german, gmeta = build(50984, VARIANTS)
    # second animation: Rocket Kick 1, default-locked vs 180 spin (system generalises)
    rocket_vars = [
        ('default','DEFAULT TIRED — NO SPIN',0,4.5,105,30,'normal landing, stays put'),
        ('spin180','SPIN 180°',180,6.5,125,60,'full-speed kick, off-axis landing torque'),
    ]
    rocket, rmeta = build(33029, rocket_vars)
    save = {}
    results = {'german':[], 'rocket':[]}
    for k,(PA,PB,m) in german.items():
        save[f'german_{k}_atk']=PA.astype(np.float32); save[f'german_{k}_def']=PB.astype(np.float32)
        results['german'].append(m)
    for k,(PA,PB,m) in rocket.items():
        save[f'rocket_{k}_atk']=PA.astype(np.float32); save[f'rocket_{k}_def']=PB.astype(np.float32)
        results['rocket'].append(m)
    np.savez(OUT+'/spin_variants.npz', **save)
    json.dump(results, open(OUT+'/spin_results.json','w'), indent=1)
    # gate verdicts
    print('--- GATE ---')
    for group in results.values():
        for m in group:
            ok = m['yaw_error_deg'] <= 3.0 and m['min_y_m'] >= -0.06
            print(m['motion'], m['label'], 'PASS' if ok else 'FAIL',
                  'yaw', m['yaw_change_deg'], 'target', m['target_deg'],
                  'minJointDist', m['min_joint_dist_aftermath_m'],
                  'pelvisSlide', m['pelvis_slide_m'])
