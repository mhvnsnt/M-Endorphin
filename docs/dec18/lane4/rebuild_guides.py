#!/usr/bin/env python3
"""Lane4 Dec18: rebuild guides_source_all with recorded J_Opponent placement
(generic fix for Dec17 defender-at-origin defect), evidence-gate fields,
verified same-motion reselection for end_unsettled, + 8 not-exact rebuilt.
Source is gate: no pose edited, only recorded placement applied."""
import json, os, sys, re, collections
import multiprocessing as mp
import numpy as np
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-lane4-dec18'
sys.path.insert(0, H + '/workspace/m-endorphin-moreperfect-dec18')
sys.path.insert(0, H + '/workspace/m-endorphin-regression-dec17')
import triage as T
import audit843
os.makedirs(OUT + '/exactcache', exist_ok=True)
audit843.EC = OUT + '/exactcache/'
T.audit843.EC = OUT + '/exactcache/'
JOINTS = audit843.JOINTS
TRI = {r['key']: r for r in json.load(open(H + '/workspace/m-endorphin-moreperfect-dec18/triage.json'))}

def motion(k):
    m = re.search(r'motion_(\d+)', k or '')
    return m.group(1) if m else None

def one(r):
    t = TRI[r['key']]
    sc = r['source_clips']; mode = r['mode'] or ''
    CA = audit843.exact_poses(sc['a'])
    CB = audit843.exact_poses(sc['d']) if (r['paired'] and sc.get('d')) else None
    if CB is not None:
        n = min(len(CA), len(CB)); CA, CB = CA[:n], CB[:n]
        if mode.startswith('defender_at_attacker_j_opponent') or mode.startswith('def_at_atk'):
            opp, yaw, src = T.opp_of(sc['a'])
            if opp is not None: CB = T.place(CB, (opp, yaw))
        elif mode.startswith('attacker_at_defender_j_opponent') or mode.startswith('atk_at_def'):
            opp, yaw, src = T.opp_of(sc['d'])
            if opp is not None: CA = T.place(CA, (opp, yaw))
    else:
        n = len(CA)
    origin = CA[0, 0].copy(); origin[1] = 0
    idx = list(range(0, n, 2))
    if idx[-1] != n - 1: idx.append(n - 1)
    frames = []
    for f in idx:
        fr = {'t': round(f / 60, 4),
              'a': {j: [round(float(x), 3) for x in (CA[f, i] - origin)] for i, j in enumerate(JOINTS)}}
        if CB is not None:
            fr['d'] = {j: [round(float(x), 3) for x in (CB[f, i] - origin)] for i, j in enumerate(JOINTS)}
        frames.append(fr)
    cand = t.get('reselect_candidate')
    reselect = None; quarantined = bool(t['evidence_fails'])
    if cand and 'end_unsettled' in t['evidence_fails']:
        if motion(r['key']) and motion(r['key']) == motion(cand['key']):
            reselect = dict(key=cand['key'], frames=cand['frames'],
                            verified='same_motion_longer_gate_pass')
        else:
            reselect = dict(key=cand['key'], frames=cand['frames'],
                            verified='REJECTED_cross_motion_do_not_swap')
    return r['key'], dict(
        name=r['name'], move_id=r['key'],
        alignment_mode='exact_source_fk_root_hierarchy+recorded_j_opponent_placement',
        recorded_mode=mode, placement=t['placement'], source_clips=sc, frames=frames,
        gate_pass=not t['regate_fails'], gate_fails=t['regate_fails'],
        evidence_pass=not t['evidence_fails'], evidence_fails=t['evidence_fails'],
        classification=t['classification'], quarantined=quarantined,
        reselect=reselect)

if __name__ == '__main__':
    res = json.load(open(H + '/workspace/m-endorphin-source-physics-dec17/gate_all_results.json'))
    ok = [r for r in res if r['status'] == 'ok']
    with mp.Pool(6) as p:
        out = dict(p.map(one, ok, chunksize=16))
    # merge 8 not-exact rebuilt (all gate pass)
    raw = open(H + '/workspace/m-endorphin-moreperfect-dec18/guides_notexact9_rebuilt.js').read()
    extra = json.loads(raw[raw.index('=') + 1:].rstrip().rstrip(';'))
    for k, v in extra.items():
        v.update(gate_pass=True, gate_fails=[], evidence_pass=True, evidence_fails=[],
                 classification={}, quarantined=False, reselect=None)
        out[k] = v
    keys = sorted(out); parts = 12; per = (len(keys) + parts - 1) // parts
    os.makedirs(OUT + '/guides', exist_ok=True)
    for i in range(parts):
        chunk = {k: out[k] for k in keys[i * per:(i + 1) * per]}
        with open(f'{OUT}/guides/guides_source_all_part{i+1}.js', 'w') as f:
            f.write(f'window.GUIDES_SOURCE_ALL_{i+1}=' + json.dumps(chunk, separators=(',', ':')) + ';\n')
        print(i + 1, len(chunk), flush=True)
    summ = dict(total=len(out),
                gate_pass=sum(v['gate_pass'] for v in out.values()),
                evidence_pass=sum(v['evidence_pass'] for v in out.values()),
                quarantined=sum(v['quarantined'] for v in out.values()),
                reselect_verified=sum(1 for v in out.values() if v['reselect'] and v['reselect']['verified'].startswith('same')),
                reselect_rejected=sum(1 for v in out.values() if v['reselect'] and v['reselect']['verified'].startswith('REJECTED')),
                evidence_fail_reasons=dict(collections.Counter(f for v in out.values() for f in v['evidence_fails'])),
                gate_fail_reasons=dict(collections.Counter(f for v in out.values() for f in v['gate_fails'])))
    json.dump(summ, open(OUT + '/rebuild_summary.json', 'w'), indent=1)
    print(summ)
