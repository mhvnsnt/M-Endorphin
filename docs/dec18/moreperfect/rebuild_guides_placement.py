#!/usr/bin/env python3
"""Dec 18 lane 1: rebuild guides_source_all_part1-12 WITH recorded
J_Opponent placement applied.

Dec 17 build_all_guides.py overlaid attacker/defender exact-FK clips raw,
dropping placement on 590 paired entries (defender misplaced at origin).
This rebuild applies the exact transform proven in triage.py (mirror-Z to
proto, place_defender_jopp frame-0 pos+yaw, mirror back), then the same
origin normalisation / 30 Hz frame subsample / 3-dec rounding as Dec 17.
gate_fails come from the placement-corrected re-gate (regate_results.json,
same thresholds: 2,105/2,471 pass). Verification: rebuilt frame-0 pelvis
separation must match regate metrics sep0 for every paired entry.
"""
import json, os, sys, collections, hashlib
import multiprocessing as mp
import numpy as np

H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-land-dec18-rebuilt'
sys.path.insert(0, H + '/workspace/m-endorphin-regression-dec17')
sys.path.insert(0, H + '/workspace/m-endorphin-moreperfect-dec18')
sys.path.insert(0, H + '/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
import audit843
from triage import opp_of, place
audit843.EC = OUT + '/exactcache/'
os.makedirs(audit843.EC, exist_ok=True)
JOINTS = audit843.JOINTS


def one(r):
    sc = r['source_clips']; mode = r['mode'] or ''
    CA = audit843.exact_poses(sc['a'])
    CB = audit843.exact_poses(sc['d']) if (r['paired'] and sc.get('d')) else None
    placement = 'raw'
    if CB is not None:
        n = min(len(CA), len(CB)); CA, CB = CA[:n], CB[:n]
        if mode.startswith('defender_at_attacker_j_opponent') or mode.startswith('def_at_atk'):
            opp, yaw, src = opp_of(sc['a'])
            assert opp is not None, (r['key'], src)
            CB = place(CB, (opp, yaw)); placement = 'def_at_atk_jopp:' + src
        elif mode.startswith('attacker_at_defender_j_opponent') or mode.startswith('atk_at_def'):
            opp, yaw, src = opp_of(sc['d'])
            assert opp is not None, (r['key'], src)
            CA = place(CA, (opp, yaw)); placement = 'atk_at_def_jopp:' + src
    assert placement == r['placement'], (r['key'], placement, r['placement'])
    sep0 = None
    if CB is not None:
        sep0 = float(np.linalg.norm(CA[0, 0] - CB[0, 0]))
    n = len(CA)
    origin = CA[0, 0].copy(); origin[1] = 0
    idx = list(range(0, n, 2))
    if idx[-1] != n - 1:
        idx.append(n - 1)
    frames = []
    for f in idx:
        fr = {'t': round(f / 60, 4),
              'a': {j: [round(float(x), 3) for x in (CA[f, i] - origin)] for i, j in enumerate(JOINTS)}}
        if CB is not None:
            fr['d'] = {j: [round(float(x), 3) for x in (CB[f, i] - origin)] for i, j in enumerate(JOINTS)}
        frames.append(fr)
    guide = dict(name=r['name'], move_id=r['key'],
                 alignment_mode='exact_source_fk_root_hierarchy_placement_applied',
                 registry_mode=mode, placement=placement,
                 source_clips=sc, frames=frames,
                 gate_pass=not r['fails'], gate_fails=r['fails'])
    return r['key'], guide, sep0


if __name__ == '__main__':
    reg = json.load(open(H + '/workspace/m-endorphin-moreperfect-dec18/regate_results.json'))
    assert len(reg) == 2471 and all('error' not in r for r in reg)
    with mp.Pool(4) as p:
        results = p.map(one, reg, chunksize=8)
    out = {k: g for k, g, s in results}
    # verification vs regate metrics
    bad = []
    for r, (k, g, sep0) in zip(reg, results):
        if r['paired']:
            if abs(sep0 - r['metrics']['sep0']) > 0.002:
                bad.append((k, sep0, r['metrics']['sep0']))
    counts = dict(
        total=len(out),
        paired=sum(1 for r in reg if r['paired']),
        singles=sum(1 for r in reg if not r['paired']),
        placement=collections.Counter(g['placement'].split(':')[0] for g in out.values()),
        gate_pass=sum(1 for g in out.values() if g['gate_pass']),
        gate_fail=sum(1 for g in out.values() if not g['gate_pass']),
        fail_reasons=collections.Counter(f for g in out.values() for f in g['gate_fails']),
        sep0_mismatches=len(bad),
    )
    print(json.dumps(counts, indent=1, default=dict))
    assert not bad, bad[:5]
    assert counts['gate_pass'] == 2105 and counts['total'] == 2471
    assert counts['placement']['def_at_atk_jopp'] == 583
    assert counts['placement']['atk_at_def_jopp'] == 7
    keys = sorted(out); parts = 12; per = (len(keys) + parts - 1) // parts
    manifest = []
    for i in range(parts):
        chunk = {k: out[k] for k in keys[i * per:(i + 1) * per]}
        path = f'{OUT}/guides_source_all_part{i + 1}.js'
        with open(path, 'w') as f:
            f.write(f'window.GUIDES_SOURCE_ALL_{i + 1}=' +
                    json.dumps(chunk, separators=(',', ':')) + ';\n')
        h = hashlib.sha256(open(path, 'rb').read()).hexdigest()
        manifest.append(dict(part=i + 1, entries=len(chunk),
                             bytes=os.path.getsize(path), sha256=h))
        print(i + 1, len(chunk), os.path.getsize(path), h)
    json.dump(dict(counts={k: (dict(v) if isinstance(v, collections.Counter) else v)
                           for k, v in counts.items()},
                   parts=manifest),
              open(OUT + '/REBUILD_VERIFICATION.json', 'w'), indent=1)
    print('DONE total', len(out))
