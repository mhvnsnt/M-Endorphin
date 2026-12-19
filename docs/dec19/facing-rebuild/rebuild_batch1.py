#!/usr/bin/env python3
"""M-Endorphin facing rebuild batch1 Dec19.
All 596 J_Opponent paired entries (same selection as facing-gate audit).
Per-entry formulation choice, NO blanket. Candidates (file-given only):
 recorded_rigid | translation_exactvec [opp_z,0,-opp_x] | translation_delta
 (to recorded pelvis0, setup-audit translation-only) | translation_place0
 place(opp,0) | alt_rigid (other clip's J_Opponent) | raw_overlay |
 rot180_def_own_on_recorded.
Score: facing (standing sep>=0.3, face0>90 fail; source-behind exempt when
raw pair itself faces away) + contact_min>0.35 fail + pelvis sustained +
sep0<0.05 + between-collapse vs raw + sell trajectory (defender post-contact
pelvis travel toward attacker penalised) + contact quality. Ties -> recorded.
Chosen still failing facing/contact/pelvis/sep => QUARANTINE (gate)."""
import os, sys, json, csv, collections
import multiprocessing as mp
import numpy as np
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-facing-rebuild-dec19'
sys.path.insert(0, H + '/workspace/m-endorphin-moreperfect-dec18')
sys.path.insert(0, H + '/workspace/m-endorphin-regression-dec17')
import triage as T, audit843
audit843.EC = H + '/workspace/m-endorphin-moreperfect-dec18/exactcache/'
JI = audit843.JI; JOINTS = audit843.JOINTS
PREF = ['recorded_rigid','alt_rigid','translation_exactvec','translation_delta',
        'translation_place0','raw_overlay','rot180_def_own_on_recorded']

def face(P, f=0):
    side = P[f, JI['hipL']] - P[f, JI['hipR']]; up = P[f, JI['chest']] - P[f, JI['pelvis']]
    v = np.cross(side, up); v[1] = 0; n = np.linalg.norm(v)
    return v/n if n > 1e-9 else np.zeros(3)
def ang(a, b):
    if not np.linalg.norm(a) or not np.linalg.norm(b): return None
    return round(float(np.degrees(np.arccos(np.clip(np.dot(a, b), -1, 1)))), 1)

def metrics(A, B, raw_between, raw_face_def):
    n = min(len(A), len(B)); A, B = A[:n], B[:n]
    to = B[0,0]-A[0,0]; to[1] = 0; sep = float(np.linalg.norm(to))
    tou = to/sep if sep else to
    d = np.linalg.norm(A[:,:,None,:]-B[:,None,:,:], axis=3)
    cl = d.min(axis=(1,2)); cf, ai, di = np.unravel_index(int(np.argmin(d)), d.shape)
    psep = np.linalg.norm(A[:,0]-B[:,0], axis=1)
    fa, fd = ang(face(A), tou), ang(face(B), -tou)
    between = ang(face(A), face(B))
    standing = bool(min(A[0,0,1], B[0,0,1]) > 0.6 and sep >= 0.3)
    source_behind = bool(raw_face_def is not None and raw_face_def > 90)
    facing_fail = bool(standing and not source_behind and
                       ((fa is not None and fa > 90) or (fd is not None and fd > 90)))
    contact_fail = bool(cl.min() > 0.35)
    pelvis_fail = bool(psep.min() < 0.10 and int((psep < 0.10).sum()) >= 12)
    sep_fail = bool(sep < 0.05)
    # sell trajectory: defender pelvis travel 30f post-contact vs away axis
    e = min(n-1, int(cf)+30)
    disp = B[e,0]-B[cf,0]; disp[1] = 0; travel = float(np.linalg.norm(disp))
    away = B[cf,0]-A[cf,0]; away[1] = 0; an = np.linalg.norm(away)
    sell_proj = round(float(np.dot(disp/travel, away/an)), 3) if travel > 0.05 and an > 1e-9 else None
    traj_pen = 1.5 if (sell_proj is not None and travel > 0.3 and sell_proj < -0.5) else 0.0
    collapse = bool(raw_between is not None and raw_between > 120 and between is not None and between < 60)
    maxface = max([x for x in (fa, fd) if x is not None], default=0)
    score = (100*facing_fail + 100*contact_fail + 50*pelvis_fail + 50*sep_fail
             + (max(0, maxface-65)/25 if standing and not source_behind else 0)
             + 2*float(cl.min()) + float(np.median(cl)) + traj_pen + (2.0 if collapse else 0))
    return dict(sep0=round(sep,3), face0=[fa, fd], between=between,
        contact_min=round(float(cl.min()),3), contact_median=round(float(np.median(cl)),3),
        contact_frame=int(cf), contact_pair=f"{JOINTS[ai]}->{JOINTS[di]}",
        pelvis_sep_min=round(float(psep.min()),3), frames_lt010=int((psep<0.10).sum()),
        pelvis_y0=[round(float(A[0,0,1]),2), round(float(B[0,0,1]),2)],
        standing=standing, source_behind=source_behind,
        facing_fail=facing_fail, contact_fail=contact_fail,
        pelvis_fail=pelvis_fail, sep_fail=sep_fail, between_collapse=collapse,
        sell_travel=round(travel,3), sell_proj=sell_proj, score=round(float(score),4))

def one(r):
    try:
        sc = r['source_clips']; mode = r.get('mode') or ''
        CA = audit843.exact_poses(sc['a']); CB = audit843.exact_poses(sc['d'])
        n = min(len(CA), len(CB)); CA, CB = CA[:n], CB[:n]
        oppA, yawA, _ = T.opp_of(sc['a']); oppD, yawD, _ = T.opp_of(sc['d'])
        # raw reference facing
        to = CB[0,0]-CA[0,0]; to[1] = 0; rs = np.linalg.norm(to)
        raw_between = ang(face(CA), face(CB))
        raw_face_def = ang(face(CB), -(to/rs)) if rs >= 0.3 else None
        forms = {}; params = {}
        def_atk = mode.startswith('defender_at_attacker') or mode.startswith('def_at_atk')
        atk_def = mode.startswith('attacker_at_defender') or mode.startswith('atk_at_def')
        if def_atk and oppA is not None:
            rec = (CA, T.place(CB, (oppA, yawA))); moved, opp, yaw, side = CB, oppA, yawA, 'd'
        elif atk_def and oppD is not None:
            rec = (T.place(CA, (oppD, yawD)), CB); moved, opp, yaw, side = CA, oppD, yawD, 'a'
        else:
            rec = (CA, CB); moved = opp = yaw = side = None
        forms['recorded_rigid'] = rec
        params['recorded_rigid'] = dict(side=side, opp=None if opp is None else [round(float(x),4) for x in opp],
                                        yaw=None if yaw is None else round(float(yaw),4))
        if opp is not None:
            vec = np.array([opp[2], 0, -opp[0]])
            delta = (rec[1][0,0]-CB[0,0]) if side=='d' else (rec[0][0,0]-CA[0,0]); delta = delta.copy(); delta[1] = 0
            cands = {
              'translation_exactvec': moved + vec,
              'translation_delta': moved + delta,
              'translation_place0': T.place(moved, (opp, 0.0)),
            }
            for k, M in cands.items():
                forms[k] = (CA, M) if side=='d' else (M, CB)
                params[k] = dict(side=side, opp=[round(float(x),4) for x in opp],
                                 vec=[round(float(x),4) for x in (vec if k=='translation_exactvec' else delta)] if k!='translation_place0' else None, yaw=0.0)
        if oppA is not None and not def_atk:
            forms['alt_rigid'] = (CA, T.place(CB, (oppA, yawA)))
            params['alt_rigid'] = dict(side='d', opp=[round(float(x),4) for x in oppA], yaw=round(float(yawA),4))
        elif oppD is not None and not atk_def:
            forms['alt_rigid'] = (T.place(CA, (oppD, yawD)), CB)
            params['alt_rigid'] = dict(side='a', opp=[round(float(x),4) for x in oppD], yaw=round(float(yawD),4))
        forms['raw_overlay'] = (CA, CB); params['raw_overlay'] = dict(side=None)
        # rot180_def_own dropped: not file-given, invented rotation (setup audit
        # aggregate contact>0.35 252/1450); not a source-proven formulation.
        mets = {k: metrics(a, b, raw_between, raw_face_def) for k, (a, b) in forms.items()}
        # sep-collapse guard: candidate collapsing sep0<0.30 (coincident overlay,
        # Dec17 defect) while recorded sep>=0.30 is disqualified, never chosen
        # to dodge the facing check. Raw shared-space only counts sep>=0.30.
        rec_sep = mets['recorded_rigid']['sep0']
        for k, m in mets.items():
            m['disqualified'] = bool(k != 'recorded_rigid' and m['sep0'] < 0.30 and rec_sep >= 0.30)
            if m['disqualified']: m['score'] = round(m['score'] + 1000, 4)
        chosen = min(mets, key=lambda k: (mets[k]['score'], PREF.index(k)))
        cm = mets[chosen]
        quarantine = bool(cm['facing_fail'] or cm['contact_fail'] or cm['pelvis_fail'] or cm['sep_fail'])
        return dict(key=r['key'], name=r['name'], mode=mode, source_clips=sc, frames=n,
                    raw_between=raw_between, raw_face_def=raw_face_def,
                    formulations=mets, chosen=chosen, chosen_params=params[chosen],
                    changed=chosen != 'recorded_rigid', quarantine=quarantine)
    except Exception as e:
        return dict(key=r.get('key'), name=r.get('name'), error=repr(e)[:200])

def counts(rows, form):
    ms = [r['formulations'][form] for r in rows if form in r['formulations']]
    return dict(n=len(ms), facing_fail=sum(m['facing_fail'] for m in ms),
        contact_fail=sum(m['contact_fail'] for m in ms),
        both_pass=sum(not m['facing_fail'] and not m['contact_fail'] for m in ms),
        either_fail=sum(m['facing_fail'] or m['contact_fail'] for m in ms),
        pelvis_fail=sum(m['pelvis_fail'] for m in ms), sep_fail=sum(m['sep_fail'] for m in ms),
        between_collapse=sum(m['between_collapse'] for m in ms),
        standing_n=sum(m['standing'] for m in ms),
        def_face_gt90_standing=sum(1 for m in ms if m['standing'] and m['face0'][1] is not None and m['face0'][1] > 90),
        atk_face_gt90_standing=sum(1 for m in ms if m['standing'] and m['face0'][0] is not None and m['face0'][0] > 90))

if __name__ == '__main__':
    res = json.load(open(H + '/workspace/m-endorphin-source-physics-dec17/gate_all_results.json'))
    paired = [r for r in res if r.get('status') == 'ok' and r.get('paired') and 'j_opponent' in (r.get('mode') or '')]
    print('paired', len(paired), flush=True)
    with mp.Pool(6) as p: out = p.map(one, paired, chunksize=8)
    ok = [r for r in out if 'error' not in r]; err = [r for r in out if 'error' in r]
    print('ok', len(ok), 'err', len(err), err[:3], flush=True)
    # after counts via chosen formulation metrics
    after = [dict(formulations={'chosen': r['formulations'][r['chosen']]}) for r in ok]
    summary = dict(total=len(paired), ok=len(ok), errors=len(err),
        before_recorded=counts(ok, 'recorded_rigid'),
        blanket_translation_exactvec=counts(ok, 'translation_exactvec'),
        blanket_translation_delta=counts(ok, 'translation_delta'),
        after_chosen=counts(after, 'chosen'),
        chosen_counts=dict(collections.Counter(r['chosen'] for r in ok)),
        changed=sum(r['changed'] for r in ok),
        quarantine=sum(r['quarantine'] for r in ok),
        quarantine_reasons=dict(collections.Counter(
            ('facing' if r['formulations'][r['chosen']]['facing_fail'] else '') +
            ('+contact' if r['formulations'][r['chosen']]['contact_fail'] else '') +
            ('+pelvis' if r['formulations'][r['chosen']]['pelvis_fail'] else '') +
            ('+sep' if r['formulations'][r['chosen']]['sep_fail'] else '')
            for r in ok if r['quarantine'])))
    print(json.dumps(summary, indent=1))
    json.dump(dict(summary=summary, entries=ok, errors=err),
              open(OUT + '/batch1_results.json', 'w'), indent=1)
    # corrected guides json for batch: chosen formulation spec per entry
    guides = {r['key']: dict(name=r['name'], mode_recorded=r['mode'], source_clips=r['source_clips'],
        frames=r['frames'], formulation=r['chosen'], params=r['chosen_params'],
        quarantine=r['quarantine'], metrics=r['formulations'][r['chosen']],
        recorded_metrics=r['formulations']['recorded_rigid']) for r in ok}
    json.dump(guides, open(OUT + '/guides_corrected_batch1.json', 'w'), indent=1)
    def write_csv(path, rows):
        with open(path, 'w', newline='') as f:
            w = csv.writer(f)
            w.writerow(['key','name','mode','chosen','changed','quarantine',
                'rec_face0_atk','rec_face0_def','rec_contact_min','rec_facing_fail','rec_contact_fail',
                'cho_face0_atk','cho_face0_def','cho_between','cho_sep0','cho_contact_min','cho_contact_pair',
                'cho_contact_frame','cho_pelvis_sep_min','cho_sell_proj','cho_sell_travel',
                'cho_facing_fail','cho_contact_fail','cho_score','raw_between'])
            for r in rows:
                rec, cho = r['formulations']['recorded_rigid'], r['formulations'][r['chosen']]
                w.writerow([r['key'], r['name'], r['mode'], r['chosen'], r['changed'], r['quarantine'],
                    rec['face0'][0], rec['face0'][1], rec['contact_min'], rec['facing_fail'], rec['contact_fail'],
                    cho['face0'][0], cho['face0'][1], cho['between'], cho['sep0'], cho['contact_min'],
                    cho['contact_pair'], cho['contact_frame'], cho['pelvis_sep_min'], cho['sell_proj'],
                    cho['sell_travel'], cho['facing_fail'], cho['contact_fail'], cho['score'], r['raw_between']])
    write_csv(OUT + '/batch1_all.csv', ok)
    write_csv(OUT + '/batch1_changed.csv', [r for r in ok if r['changed']])
    write_csv(OUT + '/batch1_quarantine.csv', [r for r in ok if r['quarantine']])
    json.dump(summary, open(OUT + '/summary.json', 'w'), indent=1)
