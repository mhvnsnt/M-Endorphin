#!/usr/bin/env python3
"""Measured a/d signals for all 1450 paired entries from exact-FK cache poses.
Placement-invariant signals (pelvis height/speed/travel, limb speed).
JOINTS: pelvis chest head shL elL haL shR elR haR hipL kneeL footL hipR kneeR footR."""
import csv, json, os, collections
import multiprocessing as mp
import numpy as np
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-labelad-dec19'
CACHES = [H + '/workspace/m-endorphin-moreperfect-dec18/exactcache/',
          H + '/workspace/m-endorphin-setup-audit-dec18/exactcache/']

def clip_sig(cid):
    P = None
    for c in CACHES:
        p = c + cid.upper() + '.npz'
        if os.path.exists(p):
            P = np.load(p)['poses'].astype(float); break
    if P is None:
        return cid, None
    py = P[:, 0, 1]; n = len(P)
    vel = np.linalg.norm(np.diff(P, axis=0), axis=2) * 60 if n > 1 else np.zeros((1, 15))
    # biggest fall ending below 0.45: running peak minus py where py<0.45
    peak = np.maximum.accumulate(py)
    drops = np.where(py < 0.45, peak - py, 0.0)
    return cid, dict(
        frames=n, py=[round(float(x), 3) for x in py],
        max_y=round(float(py.max()), 3), max_y_frame=int(py.argmax()),
        min_y=round(float(py.min()), 3),
        ground_drop=round(float(drops.max()), 3), ground_drop_frame=int(drops.argmax()),
        pelvis_travel=round(float(np.linalg.norm(np.diff(P[:, 0][:, [0, 2]], axis=0), axis=1).sum()), 2),
        max_pelvis_xz_speed=round(float((np.linalg.norm(np.diff(P[:, 0][:, [0, 2]], axis=0), axis=1) * 60).max()) if n > 1 else 0, 2),
        max_limb_speed=round(float(vel[:, [5, 8, 11, 14]].max()), 2),
        airborne_frames=int((py > 1.25).sum()), down_frames=int((py < 0.45).sum()))

if __name__ == '__main__':
    labels = {r['key']: r for r in csv.DictReader(open(H + '/workspace/m-endorphin-labelaudit-dec18/corrected_labels.csv'))}
    setup = json.load(open(H + '/workspace/m-endorphin-setup-audit-dec18/setup_audit_raw.json'))
    verdict = {e['key']: e for e in json.load(open(H + '/workspace/m-endorphin-setup-audit-dec18/setup_audit.json'))['entries']}
    fnv = json.load(open(OUT + '/fnv_clip_names.json'))
    clips = sorted({c for s in setup for c in s['source_clips'].values()})
    with mp.Pool(12) as pool:
        sigs = dict(pool.map(clip_sig, clips, chunksize=16))
    print('clips', len(clips), 'missing', sum(v is None for v in sigs.values()))
    rows = []
    for s in setup:
        key = s['key']; lab = labels.get(key, {})
        a_clip, d_clip = s['source_clips']['a'], s['source_clips']['d']
        sa, sd = sigs[a_clip], sigs[d_clip]
        if sa is None or sd is None:
            continue
        n = min(sa['frames'], sd['frames']); k = max(3, min(15, n // 4))
        def end(sig): return round(float(np.mean(sig['py'][n-k:n])), 3)
        def start(sig): return round(float(np.mean(sig['py'][:5])), 3)
        a_name = fnv.get(a_clip.upper()); d_name = fnv.get(d_clip.upper())
        if a_name and d_name and a_name[-4] != d_name[-4]:
            file_side = 'recorded_correct' if a_name[-4] == 'a' else 'recorded_swapped'
        elif a_name and d_name:
            file_side = 'same_side'
        else:
            file_side = 'unrecovered'
        v = verdict.get(key, {})
        row = dict(key=key, name=lab.get('hud_label_name') or s['name'], registry_name=s['name'],
                   motion_id=lab.get('motion_id', ''), a_clip=a_clip, d_clip=d_clip,
                   a_clip_name=a_name or '', d_clip_name=d_name or '', file_side=file_side,
                   setup_verdict=v.get('verdict', ''), setup_class=v.get('class', ''), mode=s['mode'],
                   pair_frames=n)
        for pre, sig in (('a', sa), ('d', sd)):
            row[f'{pre}_start_y'] = start(sig); row[f'{pre}_end_y'] = end(sig)
            for f in ('frames', 'max_y', 'max_y_frame', 'min_y', 'ground_drop', 'ground_drop_frame',
                      'pelvis_travel', 'max_pelvis_xz_speed', 'max_limb_speed', 'airborne_frames', 'down_frames'):
                row[f'{pre}_{f}'] = sig[f]
        rows.append(row)
    print('rows', len(rows), collections.Counter(r['file_side'] for r in rows))
    json.dump(rows, open(OUT + '/ad_signals.json', 'w'), indent=0)
    with open(OUT + '/ad_signals.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
