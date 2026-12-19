#!/usr/bin/env python3
"""Dec18 lane C: re-gate 2471 source-exact entries with recorded alignment
placement applied (gate_all.py Dec17 overlaid raw clips, dropping
J_Opponent placement for 596 entries). Same thresholds first; deep
metrics per fail for evidence-based triage. No threshold loosened here."""
import json, os, sys, math, glob, gzip, collections
import multiprocessing as mp
import numpy as np
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-moreperfect-dec18'
sys.path.insert(0, H + '/workspace/m-endorphin-regression-dec17')
sys.path.insert(0, H + '/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
import audit843, batch_pipeline as bp
audit843.EC = OUT + '/exactcache/'
os.makedirs(audit843.EC, exist_ok=True)
JOINTS = audit843.JOINTS; JI = audit843.JI
H2J = json.load(open(H + '/workspace/top-rope-anim26-23/work/clip-joint-hashes.json'))['hash_to_joint']
OPP_HASH = [k for k, v in H2J.items() if v == 'J_Opponent'][0]
MAPS = json.load(open(H + '/workspace/top-rope-anim26-22/tools/k26_universal_bone_maps.json'))
MS_OPP = np.array(MAPS['bones']['J_Opponent'])

def opp_of(cid):
    cf = f'{H}/workspace/m-endorphin-guideconv-dec17/cache/{cid}.npz'
    if os.path.exists(cf):
        d = np.load(cf)
        if bool(d['has_opp']):
            return d['opp_place'].astype(float), float(d['opp_yaw']), 'guideconv_cache'
        return None, None, 'cache_no_opp'
    # extract from source clip (zip tracks or fetch bones), rebuild.py method
    try:
        if cid in audit843.ZIPS:
            clip = audit843.load(cid)
            tr = clip['performers'][0]['tracks']
            if 'J_Opponent' not in tr:
                return None, None, 'zip_no_opp_track'
            o = np.array(tr['J_Opponent']['p'][:3], float) / 10000
            q = np.array(tr['J_Opponent']['q'][:4], float) / 1000
            return np.array([o[0], -o[1], -o[2]]), 2 * math.atan2(q[1], q[3]), 'zip_track'
        if cid in audit843.FETCH:
            b = open(audit843.FETCH[cid], 'rb').read()
            raw = json.loads(gzip.decompress(b) if b[:2] == b'\x1f\x8b' else b)
            bones = {x['hash']: x for x in raw['bones']}
            if OPP_HASH not in bones:
                return None, None, 'fetch_no_opp_bone'
            ob = bones[OPP_HASH]
            if 't' not in ob or np.abs(np.array(ob['t'], float)).max() <= 1e-6:
                return None, None, 'fetch_opp_zero'
            o = np.array(ob['t'][0], float) * 0.01
            q = np.array(ob['q'][0], float)[[1, 2, 3, 0]] @ MS_OPP.T
            return np.array([o[0], -o[1], -o[2]]), 2 * math.atan2(q[1], q[3]), 'fetch_bone'
    except Exception as e:
        return None, None, 'opp_err:' + repr(e)[:80]
    return None, None, 'clip_not_held'

def mir(C):
    P = C.copy(); P[..., 2] *= -1; return P

def place(P, opp):
    return mir(bp.place_defender_jopp(mir(P), opp))

def deep(P, prefix=''):
    vel = np.linalg.norm(np.diff(P, axis=0), axis=2) * 60 if len(P) > 1 else np.zeros((1, 15))
    fi, ji = np.unravel_index(np.argmax(vel), vel.shape)
    # second spike >10 frames away from max
    mask = np.ones(len(vel), bool); mask[max(0, fi - 10):fi + 11] = False
    vel2 = float(vel[mask].max()) if mask.any() else 0.0
    miny_i = np.unravel_index(np.argmin(P[..., 1]), P[..., 1].shape)
    endv = (P[-1, 0] - P[-6, 0]) * 12 if len(P) > 6 else np.zeros(3)
    return {
        prefix + 'max_joint_speed': round(float(vel.max()), 2),
        prefix + 'speed_joint': JOINTS[ji], prefix + 'speed_frame': int(fi),
        prefix + 'speed_second_spike': round(vel2, 2),
        prefix + 'frames_speed_gt16': int((vel.max(axis=1) > 16).sum()),
        prefix + 'frames_speed_gt20': int((vel.max(axis=1) > 20).sum()),
        prefix + 'min_y': round(float(P[..., 1].min()), 3),
        prefix + 'min_y_joint': JOINTS[miny_i[1]], prefix + 'min_y_frame': int(miny_i[0]),
        prefix + 'frames_below_m010': int((P[..., 1].min(axis=1) < -0.10).sum()),
        prefix + 'pelvis_y_min': round(float(P[:, 0, 1].min()), 3),
        prefix + 'pelvis_y0': round(float(P[0, 0, 1]), 3),
        prefix + 'pelvis_y_end': round(float(P[-1, 0, 1]), 3),
        prefix + 'end_speed': round(float(np.linalg.norm(endv)), 2),
        prefix + 'end_vel': [round(float(x), 2) for x in endv],
        prefix + 'pelvis_travel_m': round(float(np.linalg.norm(P[-1, 0] - P[0, 0])), 3),
    }

def one(r):
    try:
        sc = r['source_clips']; mode = r['mode'] or ''
        CA = audit843.exact_poses(sc['a'])
        CB = audit843.exact_poses(sc['d']) if (r['paired'] and sc.get('d')) else None
        placement = 'raw'
        if CB is not None:
            n = min(len(CA), len(CB)); CA, CB = CA[:n], CB[:n]
            if mode.startswith('defender_at_attacker_j_opponent') or mode.startswith('def_at_atk'):
                opp, yaw, src = opp_of(sc['a'])
                if opp is not None:
                    CB = place(CB, (opp, yaw)); placement = 'def_at_atk_jopp:' + src
                else:
                    placement = 'opp_missing:' + src
            elif mode.startswith('attacker_at_defender_j_opponent') or mode.startswith('atk_at_def'):
                opp, yaw, src = opp_of(sc['d'])
                if opp is not None:
                    CA = place(CA, (opp, yaw)); placement = 'atk_at_def_jopp:' + src
                else:
                    placement = 'opp_missing:' + src
        m = deep(CA)
        if CB is not None:
            m.update(deep(CB, 'd_'))
            sep = np.linalg.norm(CA[:, 0] - CB[:, 0], axis=1)
            dist = np.linalg.norm(CA[:, :, None, :] - CB[:, None, :, :], axis=3)
            closest = dist.min(axis=(1, 2))
            m.update(sep0=round(float(np.linalg.norm(CA[0, 0] - CB[0, 0])), 3),
                     pelvis_sep_min=round(float(sep.min()), 3),
                     pelvis_sep_min_frame=int(np.argmin(sep)),
                     frames_pelvis_lt018=int((sep < 0.18).sum()),
                     frames_pelvis_lt010=int((sep < 0.10).sum()),
                     contact_min=round(float(closest.min()), 3),
                     contact_median=round(float(np.median(closest)), 3))
            fails = []
            if m['contact_min'] > 0.35: fails.append('no_contact')
            if max(m['max_joint_speed'], m['d_max_joint_speed']) > 20: fails.append('joint_speed')
            if min(m['min_y'], m['d_min_y']) < -0.10: fails.append('below_floor')
            if max(m['end_speed'], m['d_end_speed']) > 3: fails.append('end_unsettled')
            if m['pelvis_sep_min'] < 0.18: fails.append('pelvis_penetration')
        else:
            fails = []
            if m['max_joint_speed'] > 20: fails.append('joint_speed')
            if m['min_y'] < -0.10: fails.append('below_floor')
            if m['end_speed'] > 3: fails.append('end_unsettled')
        return dict(key=r['key'], name=r['name'], paired=r['paired'], mode=r['mode'],
                    frames=r['frames'], source_clips=sc, placement=placement,
                    old_fails=r['fails'], fails=fails, metrics=m)
    except Exception as e:
        return dict(key=r['key'], name=r['name'], error=repr(e)[:200])

if __name__ == '__main__':
    res = json.load(open(H + '/workspace/m-endorphin-source-physics-dec17/gate_all_results.json'))
    ok = [r for r in res if r['status'] == 'ok']
    with mp.Pool(6) as p:
        out = p.map(one, ok, chunksize=16)
    json.dump(out, open(OUT + '/regate_results.json', 'w'), indent=1)
    err = [r for r in out if 'error' in r]
    good = [r for r in out if 'error' not in r]
    print('total', len(out), 'errors', len(err), err[:5])
    print('placement', collections.Counter(r['placement'].split(':')[0] for r in good))
    print('opp sources', collections.Counter(r['placement'] for r in good if 'jopp' in r['placement'] or 'missing' in r['placement']))
    print('OLD pass', sum(not r['old_fails'] for r in good), 'fail', sum(bool(r['old_fails']) for r in good),
          collections.Counter(f for r in good for f in r['old_fails']))
    print('NEW pass', sum(not r['fails'] for r in good), 'fail', sum(bool(r['fails']) for r in good),
          collections.Counter(f for r in good for f in r['fails']))
    print('new fail combos', collections.Counter(tuple(sorted(r['fails'])) for r in good if r['fails']).most_common())
    print('old fail -> new pass', sum(bool(r['old_fails']) and not r['fails'] for r in good))
    print('old pass -> new fail', sum(not r['old_fails'] and bool(r['fails']) for r in good))
    for r in good:
        if not r['old_fails'] and r['fails']:
            print(' REGRESS', r['name'], r['mode'], r['fails'], r['placement'])
