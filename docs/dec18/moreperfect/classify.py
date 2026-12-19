#!/usr/bin/env python3
"""Evidence classification of placement-corrected re-gate fails.
Threshold changes only where source distributions justify; see AUDIT.md."""
import json, os, sys, collections
import numpy as np
H = os.path.expanduser('~'); OUT = H + '/workspace/m-endorphin-moreperfect-dec18'
sys.path.insert(0, H + '/workspace/m-endorphin-regression-dec17')
sys.path.insert(0, H + '/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
import audit843, batch_pipeline as bp
audit843.EC = OUT + '/exactcache/'

def proto_poses(cid):
    p = f'{H}/workspace/m-endorphin-guideconv-dec17/cache/{cid}.npz'
    if os.path.exists(p):
        d = np.load(p)
        opp = (d['opp_place'].astype(float), float(d['opp_yaw'])) if bool(d['has_opp']) else None
        return d['poses'].astype(float), opp, 'cache'
    clip = audit843.load(cid)
    poses, opp = bp.clip_poses(clip)
    return poses.astype(float), opp, 'recomputed_source'

def proto_contact(r):
    a, d = r['source_clips']['a'], r['source_clips'].get('d')
    if not d:
        return None
    PA, oppa, sa = proto_poses(a); PB, oppd, sd = proto_poses(d)
    mode = r['mode'] or ''
    if mode.startswith('defender_at_attacker') and oppa:
        PB = bp.place_defender_jopp(PB, oppa)
    elif mode.startswith('attacker_at_defender') and oppd:
        PA = bp.place_defender_jopp(PA, oppd)
    n = min(len(PA), len(PB)); PA, PB = PA[:n], PB[:n]
    sep = np.linalg.norm(PA[:, 0] - PB[:, 0], axis=1)
    dist = np.linalg.norm(PA[:, :, None, :] - PB[:, None, :, :], axis=3).min(axis=(1, 2))
    return dict(proto_contact_min=round(float(dist.min()), 3),
                proto_sep_min=round(float(sep.min()), 3), proto_source=sa + '/' + sd)

out = json.load(open(OUT + '/regate_results.json'))
byname = collections.defaultdict(list)
for r in out:
    byname[r['name']].append(r)

def worst_below(r):
    m = r['metrics']
    return min((m['min_y'], m['frames_below_m010'], m['pelvis_y_min'], m['min_y_joint']),
               (m.get('d_min_y', 9), m.get('d_frames_below_m010', 0),
                m.get('d_pelvis_y_min', 9), m.get('d_min_y_joint')))

def worst_speed(r):
    m = r['metrics']
    return max((m['max_joint_speed'], m['speed_second_spike'], m['frames_speed_gt20'], m['speed_joint']),
               (m.get('d_max_joint_speed', 0), m.get('d_speed_second_spike', 0),
                m.get('d_frames_speed_gt20', 0), m.get('d_speed_joint')))

def worst_end(r):
    return max(r['metrics']['end_speed'], r['metrics'].get('d_end_speed', 0))

rows = []
for r in out:
    m = r['metrics']; cls = {}; ev_fails = []
    if 'pelvis_penetration' in r['fails']:
        if m['sep0'] < 0.05:
            cls['pelvis_penetration'] = 'placement_defect_coincident_start'
            ev_fails.append('pelvis_penetration')
        elif m['pelvis_sep_min'] < 0.10 and m['frames_pelvis_lt018'] >= 12:
            cls['pelvis_penetration'] = 'sustained_close_penetration_or_mispair'
            ev_fails.append('pelvis_penetration')
        else:
            cls['pelvis_penetration'] = 'source_close_grapple_brief_or_mild_warn'
    if 'no_contact' in r['fails']:
        pc = proto_contact(r); r['proto'] = pc
        if pc and pc['proto_contact_min'] <= 0.35:
            cls['no_contact'] = 'exact_fk_vs_proto_limb_divergence_warn'
        else:
            cls['no_contact'] = 'real_no_contact_pairing_or_segment'
            ev_fails.append('no_contact')
    if 'below_floor' in r['fails']:
        wy, wf, wp, wj = worst_below(r)
        if wp < -0.15 or wy < -0.30:
            cls['below_floor'] = 'deep_below_floor_wrong_height_segment'
            ev_fails.append('below_floor')
        elif wy >= -0.15 and wf <= 10:
            cls['below_floor'] = 'mild_limb_dip_source_warn'
        else:
            cls['below_floor'] = 'mid_limb_below_floor_warn_eye_check'
    if 'end_unsettled' in r['fails']:
        alts = [x for x in byname[r['name']] if x['key'] != r['key'] and not x['fails']]
        longer = [x for x in alts if x['frames'] > r['frames']]
        cls['end_unsettled'] = 'incomplete_segment_reselect_complete_branch'
        ev_fails.append('end_unsettled')
        r['reselect_candidate'] = (dict(key=max(longer, key=lambda x: x['frames'])['key'],
                                        frames=max(x['frames'] for x in longer))
                                   if longer else None)
    if 'joint_speed' in r['fails']:
        ws, w2, wf, wj = worst_speed(r)
        if ws > 32:
            cls['joint_speed'] = 'teleport_or_splice_defect'
            ev_fails.append('joint_speed')
        else:
            cls['joint_speed'] = 'source_strike_snap_20_32_warn'
    rows.append(dict(key=r['key'], name=r['name'], paired=r['paired'], mode=r['mode'],
                     frames=r['frames'], source_clips=r['source_clips'],
                     placement=r['placement'], old_fails=r['old_fails'],
                     regate_fails=r['fails'], evidence_fails=ev_fails,
                     classification=cls, metrics=m,
                     proto=r.get('proto'), reselect_candidate=r.get('reselect_candidate')))

json.dump(rows, open(OUT + '/triage.json', 'w'), indent=1)
print('placement-corrected same thresholds: pass', sum(not r['regate_fails'] for r in rows),
      'fail', sum(bool(r['regate_fails']) for r in rows),
      collections.Counter(f for r in rows for f in r['regate_fails']))
print('evidence gate: pass', sum(not r['evidence_fails'] for r in rows),
      'fail', sum(bool(r['evidence_fails']) for r in rows),
      collections.Counter(f for r in rows for f in r['evidence_fails']))
print('evidence fail combos', collections.Counter(tuple(sorted(r['evidence_fails'])) for r in rows if r['evidence_fails']).most_common())
print('classifications')
for k, v in collections.Counter(c for r in rows for c in r['classification'].values()).most_common():
    print(' ', k, v)
print('reselect candidates for end_unsettled:',
      sum(1 for r in rows if r.get('reselect_candidate')), '/', sum('end_unsettled' in r['regate_fails'] for r in rows))
for f in ['pelvis_penetration', 'no_contact', 'below_floor', 'joint_speed']:
    print(f, 'evidence-fail entries:')
    for r in rows:
        if f in r['evidence_fails']:
            print('  ', r['name'], r['classification'].get(f), r['metrics'].get('pelvis_sep_min'),
                  r['metrics'].get('contact_min'), r.get('proto'))
