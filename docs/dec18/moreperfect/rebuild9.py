#!/usr/bin/env python3
"""Rebuild 8/9 not-exact entries source-exact from source_clip_attacker/
defender fields gate_all.py never read; spear4 = duplicate of held pair."""
import json, os, sys, math
import numpy as np
H = os.path.expanduser('~'); OUT = H + '/workspace/m-endorphin-moreperfect-dec18'
sys.path.insert(0, H + '/workspace/m-endorphin-regression-dec17')
sys.path.insert(0, H + '/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
import audit843, batch_pipeline as bp
from triage import opp_of, place, deep
audit843.EC = OUT + '/exactcache/'
JOINTS = audit843.JOINTS

ENTRIES = [
    ('reach_grab_top_rope_corner_4852', 'Reach - Grab Top Rope (Corner) with Both Hands', 'DC9580F1106F5C69', None, 'single_actor'),
    ('reach_corner_grab_rope_left_4848', 'Reach - Corner - Grab Rope To Left', '2809AE4EA71ADF0E', None, 'single_actor'),
    ('reach_grab_top_rope_near_corner_4763', 'Reach - Grab top rope near corner', '68011C7C30BA0CEC', None, 'single_actor'),
    ('rope_climb_154', 'IYO SKY Rope Climb 2', 'ACD3D17531176647', None, 'single_actor'),
    ('rope_climb_155', 'Five Star Rope Climb', 'DC96AF867A58C565', None, 'single_actor'),
    ('slingshot_dropkick_42565', 'Slingshot Single Leg Dropkick', '82E3E8EED3394A3A', None, 'single_actor'),
    ('slingshot_backbreaker_50411', 'Slingshot Backbreaker 3', '6CC6BD2C8634C120', '8BD821475F7911D3',
     'defender_at_attacker_j_opponent_frame0_yaw_rotated'),
    ('middle_rope_draped_recovery_250', 'Middle Rope Draped Recovery', '775F47F29596C8DE', None, 'single_actor'),
]

guides = {}; report = []
for key, name, a, d, mode in ENTRIES:
    CA = audit843.exact_poses(a)
    CB = audit843.exact_poses(d) if d else None
    placement = 'raw_single'
    if CB is not None:
        n = min(len(CA), len(CB)); CA, CB = CA[:n], CB[:n]
        opp, yaw, src = opp_of(a)
        if opp is not None:
            CB = place(CB, (opp, yaw)); placement = 'def_at_atk_jopp:' + src
        else:
            placement = 'opp_missing:' + src
    m = deep(CA)
    if CB is not None:
        m.update(deep(CB, 'd_'))
        sep = np.linalg.norm(CA[:, 0] - CB[:, 0], axis=1)
        dist = np.linalg.norm(CA[:, :, None, :] - CB[:, None, :, :], axis=3).min(axis=(1, 2))
        m.update(sep0=round(float(sep[0]), 3), pelvis_sep_min=round(float(sep.min()), 3),
                 contact_min=round(float(dist.min()), 3),
                 contact_median=round(float(np.median(dist)), 3))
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
    n = len(CA); origin = CA[0, 0].copy(); origin[1] = 0
    idx = list(range(0, n, 2))
    if idx[-1] != n - 1: idx.append(n - 1)
    frames = []
    for f in idx:
        fr = {'t': round(f / 60, 4),
              'a': {j: [round(float(x), 3) for x in (CA[f, i] - origin)] for i, j in enumerate(JOINTS)}}
        if CB is not None:
            fr['d'] = {j: [round(float(x), 3) for x in (CB[f, i] - origin)] for i, j in enumerate(JOINTS)}
        frames.append(fr)
    guides[key] = dict(name=name, move_id=key, alignment_mode='exact_source_fk_root_hierarchy',
                       recorded_mode=mode, placement=placement,
                       source_clips={'a': a, 'd': d}, frames=frames,
                       gate_pass=not fails, gate_fails=fails, metrics=m)
    report.append(dict(key=key, name=name, frames=n, placement=placement, fails=fails, metrics=m))
    print(key, name, 'frames', n, placement, 'fails', fails,
          {k: m[k] for k in m if k in ('sep0', 'pelvis_sep_min', 'contact_min', 'min_y', 'd_min_y', 'end_speed', 'max_joint_speed')})

report.append(dict(key='spear4', name='Spear 4', status='duplicate_no_source_fields',
                   held_pair_key='motion_42596_9136324C_457A6A64',
                   held_pair_clips={'a': '9136324C8228224D', 'd': '457A6A6449AEB78E'},
                   action='retire duplicate entry, map to held pair; do not rebuild as separate move'))
with open(OUT + '/guides_notexact9_rebuilt.js', 'w') as f:
    f.write('window.GUIDES_NOTEXACT9_REBUILT=' + json.dumps(guides, separators=(',', ':')) + ';\n')
json.dump(report, open(OUT + '/notexact9.json', 'w'), indent=1)
print('guides written', len(guides))
