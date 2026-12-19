#!/usr/bin/env python3
"""M-Endorphin setup/world-space audit Dec18.
For every paired entry (1450) compare formulations of attacker/defender
placement in exact-FK space, scored by source evidence only:
 raw_exact_overlay | recorded_current (lane4 rebuilt) |
 jopp_def_at_atk (attacker clip J_Opponent frame0 pos+yaw rigid) |
 jopp_atk_at_def (defender clip J_Opponent) |
 jopp_def_translation_only (anim-origin translation to J_Opponent pelvis0, no yaw) |
 anim_origin_translation (defender pelvis0 XZ -> attacker pelvis0 XZ) |
 rot180_def_own_on_recorded (held correction, other held mode)
No blanket change: this only measures. Fix ONLY source-proven broken.
"""
import json, os, sys, collections, csv
import multiprocessing as mp
import numpy as np
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-setup-audit-dec18'
sys.path.insert(0, H + '/workspace/m-endorphin-moreperfect-dec18')
sys.path.insert(0, H + '/workspace/m-endorphin-regression-dec17')
import triage as T, audit843
os.makedirs(OUT + '/exactcache', exist_ok=True)
audit843.EC = OUT + '/exactcache/'
T.audit843.EC = audit843.EC
JOINTS = audit843.JOINTS; JI = audit843.JI

def face_deg(P, f, to):
    v = audit843.facing(P, f)
    t = np.array([to[0], 0, to[2]], float); n = np.linalg.norm(t)
    if n < 1e-9 or np.linalg.norm(v) < 1e-9: return None
    return round(float(np.degrees(np.arccos(np.clip(np.dot(v, t / n), -1, 1)))), 1)

def metrics(A, B):
    n = min(len(A), len(B)); A, B = A[:n], B[:n]
    sep = np.linalg.norm(A[:, 0] - B[:, 0], axis=1)
    sep_xz = np.linalg.norm((A[:, 0] - B[:, 0])[:, [0, 2]], axis=1)
    dist = np.linalg.norm(A[:, :, None, :] - B[:, None, :, :], axis=3)
    closest = dist.min(axis=(1, 2))
    cf, ai, di = np.unravel_index(int(np.argmin(dist)), dist.shape)
    # contact-frame relative pelvis in attacker facing frame
    rel = B[cf, 0] - A[cf, 0]
    fa = audit843.facing(A, int(cf))
    side = np.array([-fa[2], 0, fa[0]]) if np.linalg.norm(fa) > 1e-9 else np.zeros(3)
    to0 = B[0, 0] - A[0, 0]
    return dict(
        sep0=round(float(sep[0]), 3), sep0_xz=round(float(sep_xz[0]), 3),
        pelvis_sep_min=round(float(sep.min()), 3),
        pelvis_sep_min_frame=int(np.argmin(sep)),
        pelvis_y_at_sep_min=[round(float(A[np.argmin(sep), 0, 1]), 3),
                             round(float(B[np.argmin(sep), 0, 1]), 3)],
        frames_pelvis_lt018=int((sep < 0.18).sum()),
        frames_pelvis_lt010=int((sep < 0.10).sum()),
        contact_min=round(float(closest.min()), 3),
        contact_median=round(float(np.median(closest)), 3),
        contact_frame=int(cf),
        contact_pair=f"{JOINTS[ai]}->{JOINTS[di]}",
        contact_rel_pelvis=[round(float(x), 3) for x in rel],
        contact_rel_pelvis_fwd_lat=[round(float(np.dot(rel, fa)), 3),
                                    round(float(np.dot(rel, side)), 3)],
        contact_pelvis_sep=round(float(sep[cf]), 3),
        face0=[face_deg(A, 0, to0), face_deg(B, 0, -to0)],
        pelvis_y0=[round(float(A[0, 0, 1]), 3), round(float(B[0, 0, 1]), 3)],
        pelvis0_a=[round(float(x), 3) for x in A[0, 0]],
        pelvis0_d=[round(float(x), 3) for x in B[0, 0]],
    )

def one(r):
    try:
        sc = r['source_clips']; mode = r.get('mode') or ''
        CA = audit843.exact_poses(sc['a']); CB = audit843.exact_poses(sc['d'])
        n = min(len(CA), len(CB)); CA, CB = CA[:n], CB[:n]
        oppA, yawA, srcA = T.opp_of(sc['a'])
        oppD, yawD, srcD = T.opp_of(sc['d'])
        forms = {}
        forms['raw_exact_overlay'] = (CA, CB)
        # recorded current (lane4 rebuild_guides logic)
        if mode.startswith('defender_at_attacker_j_opponent') or mode.startswith('def_at_atk'):
            rec = (CA, T.place(CB, (oppA, yawA))) if oppA is not None else (CA, CB)
            rec_name = 'jopp_def_at_atk'
        elif mode.startswith('attacker_at_defender_j_opponent') or mode.startswith('atk_at_def'):
            rec = (T.place(CA, (oppD, yawD)), CB) if oppD is not None else (CA, CB)
            rec_name = 'jopp_atk_at_def'
        else:
            rec = (CA, CB); rec_name = 'raw_exact_overlay'
        forms['recorded_current'] = rec
        if oppA is not None:
            placed = T.place(CB, (oppA, yawA))
            forms['jopp_def_at_atk'] = (CA, placed)
            delta = placed[0, 0] - CB[0, 0]; delta[1] = 0
            forms['jopp_def_translation_only'] = (CA, CB + delta)
        if oppD is not None:
            forms['jopp_atk_at_def'] = (T.place(CA, (oppD, yawD)), CB)
        d0 = CA[0, 0] - CB[0, 0]; d0[1] = 0
        forms['anim_origin_translation'] = (CA, CB + d0)
        # held correction: defender rot180 about own pelvis0 XZ, on recorded
        A2, B2 = rec; piv = B2[0, 0].copy(); Br = B2.copy()
        Br[..., 0] = 2 * piv[0] - B2[..., 0]; Br[..., 2] = 2 * piv[2] - B2[..., 2]
        forms['rot180_def_own_on_recorded'] = (A2, Br)
        return dict(key=r['key'], name=r['name'], mode=mode, frames=n,
                    source_clips=sc, recorded_formulation=rec_name,
                    placement=r.get('placement'),
                    opp_a=dict(present=oppA is not None, source=srcA,
                               place=[round(float(x), 3) for x in oppA] if oppA is not None else None,
                               yaw=round(float(yawA), 4) if yawA is not None else None),
                    opp_d=dict(present=oppD is not None, source=srcD,
                               place=[round(float(x), 3) for x in oppD] if oppD is not None else None,
                               yaw=round(float(yawD), 4) if yawD is not None else None),
                    triage_evidence_fails=r.get('evidence_fails'),
                    triage_classification=r.get('classification'),
                    formulations={k: metrics(a, b) for k, (a, b) in forms.items()})
    except Exception as e:
        return dict(key=r['key'], name=r.get('name'), error=repr(e)[:300])

if __name__ == '__main__':
    tri = json.load(open(H + '/workspace/m-endorphin-moreperfect-dec18/triage.json'))
    paired = [r for r in tri if r['paired']]
    # +1 paired among the 8 rebuilt not-exact (Slingshot Backbreaker 3)
    paired.append(dict(key='slingshot_backbreaker_50411', name='Slingshot Backbreaker 3',
                       paired=True, mode='defender_at_attacker_j_opponent_frame0_yaw_rotated',
                       frames=441, source_clips={'a': '6CC6BD2C8634C120', 'd': '8BD821475F7911D3'},
                       placement='def_at_atk_jopp:guideconv_cache',
                       evidence_fails=[], classification={}))
    print('paired entries', len(paired), 'total registry 2479 (1029 singles not paired-audited)', flush=True)
    with mp.Pool(6) as p:
        out = p.map(one, paired, chunksize=8)
    err = [r for r in out if 'error' in r]
    print('done', len(out), 'errors', len(err), err[:5], flush=True)
    json.dump(out, open(OUT + '/setup_audit_raw.json', 'w'), indent=1)
    print('opp presence', collections.Counter(
        (r['mode'], r['opp_a']['present'], r['opp_d']['present']) for r in out if 'error' not in r))
