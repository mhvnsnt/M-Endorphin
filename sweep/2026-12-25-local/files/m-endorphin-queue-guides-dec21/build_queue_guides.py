#!/usr/bin/env python3
"""M-Endorphin queue 53 -> source-exact guide JSON (Dec 21, 2026).

Pipeline (proven local routes only; nothing run inside
~/workspace/m-endorphin-modtools-dec20):
  banks (queue-pull-dec20) -> K26Decode --decodebank-hashes (raw/)
  -> fast_convert.convert_fast (decode-dec19, k26c/2 keyframed) -> converted/
  -> dense-packed convert_fast variant (guideconv-dec17 dense_track precedent)
     -> exact FK (audit843.exact_poses math verbatim; batch_pipeline/guide_lib
        clone swept, so sample/qmul/qrot are batched equivalents of
        guide_lib.sample_track/qmul/qrot, Rig/JOINT_MAP imported from
        m-endorphin-phase4/anim-wave1/scripts/guide_lib.py)
  -> pairing ONLY from source file data:
     FNV-1a-64 clip name <motion:05d><a|b><nnn> (labelad-dec19: a=attacker,
     b=receiver authoritative), same suffix = pair; J_Opponent track
     frame-0 pos+yaw for placement formulations; track counts/joint names
     for non-body clips. Unknown stays UNKNOWN, never guessed.
  -> placement formulations + facing/contact/trajectory judge/score verbatim
     from facing-rebuild-dec19/rebuild.py; triage.place reconstructed and
     PROVEN exact (sep0/contact_min/pelvis_y0 match to 0.000 on 14 recorded
     batch1 entries): place(P,(opp,yaw)) =
       mir(rot_yaw(mir(P)) + [opp_z, opp_y, -opp_x]),
       rot_yaw: x'=c*x+s*z, z'=-s*x+c*z, mir flips z.
     Raw exact overlay always a candidate; chosen only by gates.
Guide entry format = wholebank/source-all precedent: 30Hz frames (step 2
from 60fps, last frame kept), origin = attacker pelvis frame0 (y=0),
15 joints, source_clips {a,d}, alignment_mode, gate metrics.
Singles (a-only suffix, no b clip in bank entries) exported as single_actor
guides with role from FNV side. Non-body clips (no J_Root/J_Hips) exported
converted-only, labelled non_body_unknown, no guide frames invented.
"""
import collections, glob, hashlib, json, math, os, sys, zipfile
import numpy as np

H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-queue-guides-dec21'
DEC = H + '/workspace/top-rope-oracle-clips/decode-dec19'
sys.path.insert(0, DEC)
sys.path.insert(0, H + '/workspace/m-endorphin-phase4/anim-wave1/scripts')
import fast_convert as fc
from guide_lib import Rig, JOINT_MAP

JOINTS = ['pelvis','chest','head','shL','elL','haL','shR','elR','haR',
          'hipL','kneeL','footL','hipR','kneeR','footR']
JI = {j: i for i, j in enumerate(JOINTS)}
_rig = Rig()

# ---------- batched equivalents of guide_lib qmul/qrot/sample_track ----------
def qmul_b(a, b):
    x1,y1,z1,w1 = a[...,0],a[...,1],a[...,2],a[...,3]
    x2,y2,z2,w2 = b[...,0],b[...,1],b[...,2],b[...,3]
    return np.stack([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2,
                     w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2], axis=-1)
def qrot_b(q, v):
    q = q / np.linalg.norm(q, axis=-1, keepdims=True)
    u = q[..., :3]
    return v + 2*np.cross(u, np.cross(u, v) + q[..., 3:]*v)
def sample_batched(tr, frames):
    """guide_lib.sample_track semantics (nlerp q, lerp p) at integer frames."""
    t = np.asarray(tr['t'], float)
    idx = np.clip(np.searchsorted(t, frames, side='right') - 1, 0, len(t)-1)
    nxt = np.clip(idx+1, 0, len(t)-1)
    span = t[nxt] - t[idx]
    a = np.where(span > 0, (frames - t[idx]) / np.where(span > 0, span, 1), 0.0)
    Q = P = None
    if 'q' in tr:
        q = np.asarray(tr['q'], float).reshape(-1, 4) / 1000.0
        q2 = q[nxt].copy(); q1 = q[idx]
        flip = np.sum(q1*q2, axis=1) < 0; q2[flip] *= -1
        Q = q1*(1-a)[:,None] + q2*a[:,None]
        Q = Q / np.linalg.norm(Q, axis=1, keepdims=True)
    if 'p' in tr:
        p = np.asarray(tr['p'], float).reshape(-1, 3) / 10000.0
        P = p[idx]*(1-a)[:,None] + p[nxt]*a[:,None]
    return Q, P

def exact_poses(clip):
    """audit843.exact_poses verbatim (FK through source hierarchy)."""
    F = clip['_retarget']['frames']; frames = np.arange(F, dtype=float)
    tr = clip['performers'][0]['tracks']
    needed = {j['clip_track'] for j in _rig.joints}
    sampled = {k: sample_batched(tr[k], frames) for k in needed if k in tr}
    rq, rp = sample_batched(clip['performers'][0]['_root'], frames)
    _, hl = sample_batched(clip['performers'][0]['_hipsLocal'], frames)
    world = {}
    for j in _rig.joints:
        lq = np.tile(np.asarray(j['local_q_xyzw'], float), (F, 1))
        lt = np.tile(np.asarray(j['local_t'], float), (F, 1))
        if j['name'] == 'J_Root': lq = qmul_b(lq, rq); lt = rp.copy()
        elif j['name'] == 'J_Hips': lt = hl.copy()
        cq = sampled.get(j['clip_track'], (None, None))[0]
        if cq is not None and j['name'] != 'J_Root': lq = qmul_b(lq, cq)
        if j['parent'] is None: wt, wq = lt, lq
        else:
            pt, pq = world[j['parent']]
            wt, wq = pt + qrot_b(pq, lt), qmul_b(pq, lq)
        world[j['name']] = (wt, wq)
    p2k = np.stack([world[JOINT_MAP[j]][0] for j in JOINTS], axis=1)
    proto = np.stack([p2k[...,2], p2k[...,1], -p2k[...,0]], axis=-1)
    return np.stack([-proto[...,0], proto[...,1]+1.03597, -proto[...,2]], axis=-1)

# ---------- placement (triage.place, proven reconstruction) ----------
def mir(P):
    Q = P.copy(); Q[..., 2] *= -1; return Q
def place(P, opp_yaw):
    opp, yaw = opp_yaw
    Q = mir(P); c, s = math.cos(yaw), math.sin(yaw)
    x, z = Q[...,0].copy(), Q[...,2].copy()
    Q[...,0] = c*x + s*z; Q[...,2] = -s*x + c*z
    Q = Q + np.array([opp[2], opp[1], -opp[0]])
    return mir(Q)

# ---------- facing-rebuild rebuild.py metrics/judge/score verbatim ----------
def face(P, f=0):
    side = P[f,JI['hipL']] - P[f,JI['hipR']]; up = P[f,JI['chest']] - P[f,JI['pelvis']]
    v = np.cross(side, up); v[1] = 0; n = np.linalg.norm(v)
    return v/n if n > 1e-9 else np.zeros(3)
def ang(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if not na or not nb: return None
    return float(np.degrees(np.arccos(np.clip(np.dot(a,b)/(na*nb), -1, 1))))
def r1(x): return None if x is None else round(float(x), 1)
def r3(x): return round(float(x), 3)
def signed_ang(a, b):
    return float(np.degrees(np.arctan2(a[2]*b[0]-a[0]*b[2], np.dot(a,b))))
def rot_y(v, deg):
    t = math.radians(deg); c, s = math.cos(t), math.sin(t)
    return np.array([c*v[0]+s*v[2], 0, -s*v[0]+c*v[2]])
def metrics(A, B, raw_between, raw_atk_face, raw_def_face, raw_CB):
    n = len(A)
    to = B[0,0]-A[0,0]; to[1] = 0; sep = float(np.linalg.norm(to)); tou = to/sep if sep > 1e-9 else to
    fa, fd = face(A), face(B)
    face0 = [ang(fa,tou), ang(fd,-tou)]; between = ang(fa,fd)
    d = np.linalg.norm(A[:,:,None,:]-B[:,None,:,:], axis=3)
    cl = d.min(axis=(1,2)); cf = int(np.argmin(cl))
    ii, jj = np.unravel_index(np.argmin(d[cf]), d[cf].shape)
    psep = np.linalg.norm(A[:,0]-B[:,0], axis=1)
    e = min(n-1, cf+90)
    sell = B[e,0]-B[cf,0]; sell = sell.copy(); sell[1] = 0; sell_mag = float(np.linalg.norm(sell))
    raw_sell = raw_CB[e,0]-raw_CB[cf,0]; raw_sell = raw_sell.copy(); raw_sell[1] = 0
    traj_ang = None
    if sell_mag >= 0.2 and np.linalg.norm(raw_sell) >= 0.2 and np.linalg.norm(fa) > 0:
        intended_def = rot_y(fa, signed_ang(raw_atk_face, raw_def_face))
        delta = signed_ang(raw_def_face, intended_def)
        traj_ang = ang(sell, rot_y(raw_sell, delta))
    return dict(sep0_xz=r3(sep), face0=[r1(face0[0]), r1(face0[1])],
        between=r1(between), between_dev=r1(None if between is None or raw_between is None
            else abs(between-raw_between)),
        pelvis_y0=[round(float(A[0,0,1]),2), round(float(B[0,0,1]),2)],
        contact_min=r3(cl.min()), contact_frame=cf,
        contact_pair=f"{JOINTS[ii]}->{JOINTS[jj]}",
        contact_median=r3(np.median(cl)),
        pelvis_sep_min=r3(psep.min()), frames_pelvis_lt010=int((psep<0.10).sum()),
        sell_mag=r3(sell_mag), traj_ang=r1(traj_ang))
def judge(m, raw_between):
    fails = []
    standing = m['sep0_xz'] >= 0.3 and min(m['pelvis_y0']) > 0.6
    if m['between_dev'] is not None and m['between_dev'] > 45: fails.append('facing_between_dev')
    if standing and raw_between is not None and raw_between > 120:
        if m['face0'][0] is not None and m['face0'][0] > 90: fails.append('facing_atk_away')
        if m['face0'][1] is not None and m['face0'][1] > 90: fails.append('facing_def_away')
    if m['sep0_xz'] < 0.05: fails.append('coincident_start')
    if m['contact_min'] > 0.35: fails.append('no_contact')
    if m['pelvis_sep_min'] < 0.10 and m['frames_pelvis_lt010'] >= 12: fails.append('pelvis_sustained')
    if m['traj_ang'] is not None and m['traj_ang'] > 60: fails.append('trajectory_reversed')
    return fails
def score(m):
    return (m['contact_min']*2 + (m['between_dev'] or 0)/180.0
            + (m['traj_ang'] or 0)/180.0 + max(0.0, 0.3-m['sep0_xz']))
def formulations(CA, CB, opp_a, yaw_a, opp_d, yaw_d):
    F = {'raw_exact_overlay': (CA, CB)}
    if opp_a is not None:
        F['jopp_def_at_atk'] = (CA, place(CB, (opp_a, yaw_a)))
        F['jopp_def_translation_only'] = (CA, place(CB, (opp_a, 0.0)))
        F['exactvec_def_translation'] = (CA, CB + np.array([opp_a[2], 0, -opp_a[0]]))
    if opp_d is not None:
        F['jopp_atk_at_def'] = (place(CA, (opp_d, yaw_d)), CB)
        F['jopp_atk_translation_only'] = (place(CA, (opp_d, 0.0)), CB)
        F['exactvec_atk_translation'] = (CA + np.array([opp_d[2], 0, -opp_d[0]]), CB)
    return F

def dense_track(Q=None, P=None):
    n = len(Q) if Q is not None else len(P)
    d = {'t': list(range(n))}
    if Q is not None: d['q'] = np.rint(np.asarray(Q,float)*1000).astype(int).ravel().tolist()
    if P is not None: d['p'] = np.rint(np.asarray(P,float)*10000).astype(int).ravel().tolist()
    return d

def validate_fk():
    """Reconstructed exact FK vs cached exactcache poses (keyframed zip clip)."""
    EC = H + '/workspace/m-endorphin-moreperfect-dec18/exactcache/'
    for zp in sorted(glob.glob(H + '/workspace/top-rope-anim26-*/anim26_*_base.zip')):
        with zipfile.ZipFile(zp) as z:
            for n in z.namelist():
                if n.startswith('anim26/') and n.endswith('.json'):
                    cid = os.path.basename(n)[:-5]
                    if os.path.exists(EC + cid + '.npz'):
                        clip = json.loads(z.read(n))
                        mine = exact_poses(clip)
                        ref = np.load(EC + cid + '.npz')['poses'].astype(float)
                        k = min(len(mine), len(ref))
                        diff = float(np.abs(mine[:k] - ref[:k]).max())
                        return dict(clip=cid, zip=os.path.basename(zp), frames=k,
                                    max_abs_diff_m=diff)
    return None

def main():
    print('FK validation:', validate_fk(), flush=True)
    q = json.load(open(H + '/workspace/m-endorphin-queue-pull-dec20/queue_entries.json'))
    fnv = json.load(open(OUT + '/fnv_clip_names.json'))
    link = {int(k): v for k, v in json.load(open(DEC + '/inputs/move-clip-linkage.json')).items()}
    H2J = json.load(open(DEC + '/inputs/clip-joint-hashes.json'))['hash_to_joint']
    raw_by_hash = {}
    for fp in glob.glob(OUT + '/raw/*/*.json'):
        if fp.endswith('manifest.json'): continue
        raw_by_hash[os.path.basename(fp)[:-5]] = fp
    clips = {}   # hash -> record
    for mid_s, m in sorted(q['motions'].items(), key=lambda kv: int(kv[0])):
        mid = int(mid_s)
        names = [n for n in (link.get(mid, {}).get('names') or []) if n and n != 'TBD']
        for e in m['entries']:
            h = e['hash']; raw = json.load(open(raw_by_hash[h]))
            assert raw['clip_hash'].upper() == h and raw['motion_id'] == mid
            joints = [H2J.get(b['hash'], b['hash']) for b in raw['bones']]
            cname = fnv.get(h)
            side = cname[5] if cname else None
            suffix = cname[6:] if cname else None
            role = {'a': 'attacker', 'b': 'receiver'}.get(side)
            body = 'J_Root' in joints and 'J_Hips' in joints
            raw2 = dict(raw)
            raw2['source_file'] = 'bakedfile03/' + e['bank']
            raw2['move_name'] = names[0] if len(names) == 1 else None
            conv = fc.convert_fast(raw2, role)
            conv['_queue'] = dict(motion_id=mid, queue_name=m['name'],
                cam_names=names, cam_name_status=('named' if len(names) == 1 else
                    'named-multiple-branch-unknown' if names else 'unknown'),
                clip_name=cname, clip_name_evidence=('FNV-1a-64 exact hash match '
                    '<motion:05d><a|b><nnn>' if cname else 'no FNV a/b name match: UNKNOWN'),
                side=side, suffix=suffix, role=role,
                role_evidence=('clip name side a=attacker/b=receiver (k26-clip-roles note)'
                    if role else 'UNKNOWN: no clip-name side, role not guessed'),
                bank=e['bank'], bank_index=e['index'], bank_entry_size=e['size'],
                raw_tracks=len(joints), raw_joints=joints, body_clip=body,
                has_j_opponent='J_Opponent' in joints,
                decoded_where_prior=e.get('decoded_where'))
            cpath = f"{OUT}/converted/{h}.json"
            json.dump(conv, open(cpath, 'w'), separators=(',', ':'))
            rec = dict(hash=h, motion=mid, queue_name=m['name'], cam_names=names,
                       clip_name=cname, side=side, suffix=suffix, role=role,
                       frames=raw['frames'], fps=raw['fps'], tracks=len(joints),
                       joints=joints, body=body, bank=e['bank'], bank_index=e['index'],
                       converted_file=f'converted/{h}.json',
                       converted_sha256=hashlib.sha256(open(cpath,'rb').read()).hexdigest(),
                       opp=None, opp_yaw=None, opp_evidence=None, poses=None)
            if body:
                # dense-packed conversion for FK (guideconv precedent)
                orig_track = fc.track; fc.track = dense_track
                try: dense = fc.convert_fast(raw2, role)
                finally: fc.track = orig_track
                poses = exact_poses(dense)
                np.savez(f"{OUT}/poses/{h}.npz", poses=poses.astype(np.float32))
                rec['poses'] = poses
                tr = dense['performers'][0]['tracks']
                if 'J_Opponent' in tr and 'p' in tr['J_Opponent']:
                    o = np.array(tr['J_Opponent']['p'][:3], float) / 10000.0
                    qq = np.array(tr['J_Opponent']['q'][:4], float) / 1000.0
                    if np.abs(o).max() > 1e-9:
                        rec['opp'] = np.array([o[0], -o[1], -o[2]])
                        rec['opp_yaw'] = 2*math.atan2(float(qq[1]), float(qq[3]))
                        rec['opp_evidence'] = 'J_Opponent track frame0 p/q (converted dense)'
                    else:
                        rec['opp_evidence'] = 'J_Opponent track present but frame0 p all-zero: no placement'
                elif 'J_Opponent' in joints:
                    rec['opp_evidence'] = 'J_Opponent bone present, converted track has no p (all-zero): no placement'
                else:
                    rec['opp_evidence'] = 'no J_Opponent track in source clip'
                rec['pelvis_y0'] = round(float(poses[0,0,1]), 3)
                rec['pelvis_y_end'] = round(float(poses[-1,0,1]), 3)
                rec['min_y'] = round(float(poses[...,1].min()), 3)
                rec['max_joint_speed'] = round(float(
                    np.linalg.norm(np.diff(poses, axis=0), axis=2).max()*60), 2) if len(poses) > 1 else 0.0
            clips[h] = rec
            print(mid, cname or 'UNKNOWN', h, 'frames', rec['frames'], 'tracks', rec['tracks'],
                  'body', body, 'opp', None if rec['opp'] is None else np.round(rec['opp'],3).tolist(),
                  flush=True)

    # ---------- pairing: same motion + same FNV suffix, a+b ----------
    guides = {}; registry = []
    paired_hashes = set()
    groups = collections.defaultdict(dict)
    for rec in clips.values():
        if rec['clip_name'] and rec['body']:
            groups[(rec['motion'], rec['suffix'])][rec['side']] = rec
    for (mid, suffix), g in sorted(groups.items()):
        if set(g) != {'a', 'b'}: continue
        A, B = g['a'], g['b']; paired_hashes |= {A['hash'], B['hash']}
        CA, CB = A['poses'], B['poses']
        n = min(len(CA), len(CB)); CA, CB = CA[:n], CB[:n]
        raw_between = ang(face(CA), face(CB))
        F = formulations(CA, CB, A['opp'], A['opp_yaw'], B['opp'], B['opp_yaw'])
        forms = {}
        for fname, (FA, FB) in F.items():
            mm = metrics(FA, FB, raw_between, face(CA), face(CB), CB)
            mm['fails'] = judge(mm, raw_between); mm['score'] = round(score(mm), 4)
            forms[fname] = mm
        passing = [k for k, v in forms.items() if not v['fails']]
        if 'raw_exact_overlay' in passing:
            chosen, verdict = 'raw_exact_overlay', 'PASS_RAW_EXACT'
        elif passing:
            chosen = min(passing, key=lambda k: forms[k]['score']); verdict = 'PASS_PLACED'
        else:
            chosen = min(forms, key=lambda k: (len(forms[k]['fails']), forms[k]['score']))
            verdict = 'QUARANTINED_GATE_FAIL'
        FA, FB = F[chosen]
        key = f"motion_{mid}_{suffix}_{A['hash'][:8]}_{B['hash'][:8]}"
        name = A['cam_names'][0] if len(A['cam_names']) == 1 else A['queue_name']
        origin = FA[0,0].copy(); origin[1] = 0
        idx = list(range(0, n, 2))
        if idx[-1] != n-1: idx.append(n-1)
        frames = [{'t': round(i/60, 4),
                   'a': {j: [round(float(x),3) for x in (FA[i,k]-origin)] for k,j in enumerate(JOINTS)},
                   'd': {j: [round(float(x),3) for x in (FB[i,k]-origin)] for k,j in enumerate(JOINTS)}}
                  for i in idx]
        entry = dict(name=name, move_id=f'motion_{mid}', motion_id=mid, suffix=suffix,
            cam_names=A['cam_names'],
            cam_name_status=('named' if len(A['cam_names']) == 1 else 'named-multiple-branch-unknown'),
            alignment_mode='exact_source_fk_root_hierarchy+' + chosen,
            verdict=verdict, gate_fails=forms[chosen]['fails'],
            source_clips={'a': A['hash'], 'd': B['hash']},
            clip_names={'a': A['clip_name'], 'd': B['clip_name']},
            roles={'a': 'attacker', 'd': 'receiver'},
            role_evidence='FNV clip-name side (a=attacker, b=receiver), same suffix pair',
            frames_source=n, frames_a=A['frames'], frames_d=B['frames'],
            fps=30, source_fps=60, guide_hz=30, raw_between_deg=r1(raw_between),
            opp={'a': None if A['opp'] is None else [round(float(x),4) for x in A['opp']],
                 'a_yaw': A['opp_yaw'], 'a_evidence': A['opp_evidence'],
                 'd': None if B['opp'] is None else [round(float(x),4) for x in B['opp']],
                 'd_yaw': B['opp_yaw'], 'd_evidence': B['opp_evidence']},
            formulations=forms, chosen_formulation=chosen, frames=frames)
        guides[key] = entry
        registry.append(dict(key=key, kind='pair', motion_id=mid, suffix=suffix,
            name=name, cam_names=A['cam_names'], a_clip=A['hash'], d_clip=B['hash'],
            a_clip_name=A['clip_name'], d_clip_name=B['clip_name'],
            frames=n, frames_a=A['frames'], frames_d=B['frames'],
            verdict=verdict, chosen_formulation=chosen,
            gate_fails=forms[chosen]['fails'], metrics=forms[chosen],
            guide_file=f'guides/{key}.json'))
        print('PAIR', key, verdict, chosen, forms[chosen]['fails'],
              'sep0', forms[chosen]['sep0_xz'], 'contact', forms[chosen]['contact_min'],
              'face0', forms[chosen]['face0'], flush=True)

    # ---------- singles: body clips not in an a+b suffix pair ----------
    for rec in sorted(clips.values(), key=lambda r: (r['motion'], r['clip_name'] or 'zzz')):
        if not rec['body'] or rec['hash'] in paired_hashes: continue
        P = rec['poses']; n = len(P)
        origin = P[0,0].copy(); origin[1] = 0
        idx = list(range(0, n, 2))
        if idx[-1] != n-1: idx.append(n-1)
        actor = 'a' if rec['side'] == 'a' else 'd' if rec['side'] == 'b' else 'a'
        frames = [{'t': round(i/60, 4),
                   actor: {j: [round(float(x),3) for x in (P[i,k]-origin)] for k,j in enumerate(JOINTS)}}
                  for i in idx]
        key = f"motion_{rec['motion']}_{rec['suffix'] or 'unknown'}_{rec['hash'][:8]}_single"
        name = rec['cam_names'][0] if len(rec['cam_names']) == 1 else rec['queue_name']
        entry = dict(name=name, move_id=f"motion_{rec['motion']}", motion_id=rec['motion'],
            suffix=rec['suffix'], cam_names=rec['cam_names'],
            cam_name_status=('named' if len(rec['cam_names']) == 1 else 'named-multiple-branch-unknown'),
            alignment_mode='single_actor_exact_source_fk_root_hierarchy',
            verdict='SINGLE_NO_PAIR_CLIP_IN_QUEUE',
            source_clips={'a': rec['hash'] if actor == 'a' else None,
                          'd': rec['hash'] if actor == 'd' else None},
            clip_names={actor: rec['clip_name']}, roles={actor: rec['role']},
            role_evidence=('FNV clip-name side' if rec['role'] else 'UNKNOWN'),
            frames_source=n, fps=30, source_fps=60, guide_hz=30,
            opp={'evidence': rec['opp_evidence'],
                 'opp': None if rec['opp'] is None else [round(float(x),4) for x in rec['opp']],
                 'yaw': rec['opp_yaw']},
            pelvis_y0=rec['pelvis_y0'], pelvis_y_end=rec['pelvis_y_end'],
            min_y=rec['min_y'], max_joint_speed=rec['max_joint_speed'], frames=frames)
        guides[key] = entry
        registry.append(dict(key=key, kind='single', motion_id=rec['motion'],
            suffix=rec['suffix'], name=name, cam_names=rec['cam_names'],
            a_clip=rec['hash'] if actor == 'a' else None,
            d_clip=rec['hash'] if actor == 'd' else None,
            clip_name=rec['clip_name'], role=rec['role'], frames=n,
            verdict='SINGLE_NO_PAIR_CLIP_IN_QUEUE', guide_file=f'guides/{key}.json'))
        print('SINGLE', key, rec['clip_name'], rec['role'], 'frames', n, flush=True)

    # ---------- non-body clips ----------
    # 22602 suffix groups by frame count (exact match; 1857 duplicated 020/030)
    group_frames = {}
    for (mid, suffix), g in groups.items():
        if mid == 22602:
            group_frames[suffix] = (g['a']['frames'], g['b']['frames'])
    for rec in sorted(clips.values(), key=lambda r: (r['motion'], r['hash'])):
        if rec['body']: continue
        cand = []
        if rec['motion'] == 22602:
            for suffix, (fa, fb) in sorted(group_frames.items()):
                delta = min(abs(rec['frames']-fa), abs(rec['frames']-fb))
                if delta <= 6:
                    cand.append(dict(suffix=suffix, a_frames=fa, b_frames=fb,
                                     frame_delta=delta))
        registry.append(dict(key=f"motion_{rec['motion']}_{rec['hash'][:8]}_nonbody",
            kind='non_body', motion_id=rec['motion'], suffix=None,
            name=rec['queue_name'], cam_names=rec['cam_names'],
            clip=rec['hash'], clip_name=None, role=None, frames=rec['frames'],
            tracks=rec['tracks'], joints=rec['joints'],
            verdict='NON_BODY_UNKNOWN_NO_GUIDE',
            evidence=('no J_Root/J_Hips/body joints in source tracks; '
                      'no FNV a/b clip name; role UNKNOWN not guessed'),
            suffix_group_candidates_by_frame_count=cand,
            suffix_group_evidence=('frame-count proximity (delta<=6) to a/b suffix '
                'group(s) only; NOT an assignment - ambiguous where counts '
                'duplicate (020/030 both 1857) or nearly coincide (1345 vs '
                '000:1346 and 040:1351/1345)' if cand else 'no frame match'),
            converted_file=rec['converted_file']))
        print('NONBODY', rec['motion'], rec['hash'], 'tracks', rec['tracks'],
              'frames', rec['frames'], 'group_candidates', cand, flush=True)

    for key, entry in guides.items():
        json.dump(entry, open(f'{OUT}/guides/{key}.json', 'w'), separators=(',', ':'))
    with open(f'{OUT}/guides_queue_dec21.js', 'w') as fh:
        fh.write('window.GUIDES_QUEUE_DEC21=' + json.dumps(guides, separators=(',', ':')) + ';\n')
    clip_rows = [{k: v for k, v in rec.items() if k not in ('poses', 'opp')} |
                 {'opp': None if rec['opp'] is None else [round(float(x),4) for x in rec['opp']]}
                 for rec in sorted(clips.values(), key=lambda r: (r['motion'], r['clip_name'] or 'zzz', r['hash']))]
    json.dump(clip_rows, open(f'{OUT}/clips.json', 'w'), indent=1)
    json.dump(registry, open(f'{OUT}/registry.json', 'w'), indent=1)
    counts = dict(clips_total=len(clips),
        body_clips=sum(r['body'] for r in clips.values()),
        non_body_clips=sum(not r['body'] for r in clips.values()),
        fnv_recovered=sum(bool(r['clip_name']) for r in clips.values()),
        pairs=sum(r['kind'] == 'pair' for r in registry),
        pairs_pass=sum(r['kind'] == 'pair' and r['verdict'].startswith('PASS') for r in registry),
        pairs_quarantined=sum(r['kind'] == 'pair' and r['verdict'].startswith('QUARANTINED') for r in registry),
        singles=sum(r['kind'] == 'single' for r in registry),
        guides=len(guides),
        by_motion={str(mid): dict(
            clips=sum(r['motion'] == mid for r in clips.values()),
            pairs=sum(r['kind'] == 'pair' and r['motion_id'] == mid for r in registry),
            singles=sum(r['kind'] == 'single' and r['motion_id'] == mid for r in registry),
            non_body=sum(r['kind'] == 'non_body' and r['motion_id'] == mid for r in registry))
            for mid in sorted({r['motion'] for r in clips.values()})})
    json.dump(counts, open(f'{OUT}/counts.json', 'w'), indent=1)
    print(json.dumps(counts, indent=1))

if __name__ == '__main__':
    main()
