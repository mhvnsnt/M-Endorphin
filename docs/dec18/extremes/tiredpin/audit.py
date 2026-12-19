#!/usr/bin/env python3
"""Re-audit the 222 both-down (A-down/D-down) census branches + 5 source-tired
reel moves by measured end-window geometry. Owner correction Dec 18 21:48 CST:
both-down != tired. A normal pin cover is not a tired animation.

Classes (see TIRED_PIN_GATE.md for thresholds/rationale):
  TRUE-TIRED        attacker down, no pin cover (clear separation, no chest cover)
  NORMAL-PIN-COVER  chest-on-chest cover + leg-hook pin posture, attacker propped
  TIRED-PIN         pin cover + collapsed attacker (flat, head down, no leg hook-up)
  AMBIGUOUS         everything else: near-contact intertwined, seated upright,
                    draped-but-hooking, invalid/below-floor geometry, transitions
Metrics are medians over the final 15% of frames (min 8) of the 30Hz guides.
"""
import csv, json, glob, os, collections
import numpy as np
H = os.path.expanduser('~'); OUT = H + '/workspace/m-endorphin-tiredpin-dec18'
JOINTS = ['pelvis','chest','head','shL','elL','haL','shR','elR','haR',
          'hipL','kneeL','footL','hipR','kneeR','footR']
REEL = ['motion_33033_2E01D4E2_8D7BF2DA','motion_50788_DBAB25B0_FA8609CA',
        'motion_33039_DF3EC60E_E9C40A28','motion_42564_B4085200_68FC3E09',
        'motion_50522_97D8E0AB_E2AEF4A2']

def load_poses(keys):
    cache = OUT + '/poses_cache.npz'
    if os.path.exists(cache):
        d = np.load(cache)
        if all(k in d.files for k in keys):
            return {k: (d[k][0].astype(float), d[k][1].astype(float)) for k in keys}
    found = {}
    for fp in sorted(glob.glob(H + '/workspace/m-endorphin-source-physics-dec17/guides_source_all_part*.js')):
        txt = open(fp).read(); data = json.loads(txt[txt.index('=')+1:].rstrip().rstrip(';'))
        for k, g in data.items():
            if k in keys and k not in found:
                fr = g['frames']
                found[k] = (np.array([[f['a'][j] for j in JOINTS] for f in fr], float),
                            np.array([[f['d'][j] for j in JOINTS] for f in fr], float))
    np.savez(cache, **{k: np.stack(v).astype(np.float32) for k, v in found.items()})
    return found

def metrics(A, B):
    n = len(A); w = max(8, int(n * 0.15)); a, b = A[-w:], B[-w:]
    xz = lambda p, q: np.linalg.norm(p[..., [0,2]] - q[..., [0,2]], axis=-1)
    med = lambda x: float(np.median(x))
    # lateral/along offset of attacker pelvis in defender body-axis frame (XZ)
    axis = b[:,1,[0,2]] - b[:,0,[0,2]]; ln = np.linalg.norm(axis, axis=1, keepdims=True)
    axis = np.where(ln > 1e-6, axis / np.maximum(ln, 1e-6), np.array([1.0, 0.0]))
    rel = a[:,0,[0,2]] - b[:,0,[0,2]]
    along = np.sum(rel * axis, axis=1); lateral = np.sum(rel * axis[:, ::-1] * np.array([-1,1]), axis=1)
    return dict(
        pelvis_sep_xz=med(xz(a[:,0], b[:,0])), chest_sep_xz=med(xz(a[:,1], b[:,1])),
        atk_chest_to_def_pelvis_xz=med(xz(a[:,1], b[:,0])),
        atk_pelvis_to_def_chest_xz=med(xz(a[:,0], b[:,1])),
        lateral_offset=med(np.abs(lateral)), along_offset=med(along),
        hook_hand_to_def_leg=med(np.min([np.linalg.norm(a[:,h]-b[:,k], axis=1)
                                          for h in (5,8) for k in (10,13,11,14)], axis=0)),
        def_knee_raise=med(np.max(b[:,[10,13],1], axis=1) - b[:,0,1]),
        atk_pelvis_y=med(a[:,0,1]), atk_chest_y=med(a[:,1,1]), atk_head_y=med(a[:,2,1]),
        def_pelvis_y=med(b[:,0,1]), def_chest_y=med(b[:,1,1]),
        atk_torso_dy=med(a[:,1,1] - a[:,0,1]),
        atk_end_speed_mps=float(np.linalg.norm(A[-1,0]-A[-w,0]) / max(w-1,1) * 30))

def classify(m):
    cover = (m['chest_sep_xz'] <= 0.40 and m['pelvis_sep_xz'] <= 0.90
             and m['atk_chest_y'] >= m['def_chest_y'] + 0.05)
    pin_posture = m['def_knee_raise'] >= 0.20 and m['hook_hand_to_def_leg'] <= 0.40
    collapsed = (m['atk_head_y'] <= 0.35 and m['atk_chest_y'] <= 0.30
                 and abs(m['atk_torso_dy']) <= 0.15)
    if m['def_pelvis_y'] < -0.15 or m['def_chest_y'] < -0.15:
        return 'AMBIGUOUS', 'invalid geometry: defender below floor / label-swap suspect'
    if cover:
        if pin_posture and not collapsed:
            return 'NORMAL-PIN-COVER', 'chest cover + defender leg hooked up + attacker propped'
        if collapsed and not pin_posture:
            return 'TIRED-PIN', 'chest cover + attacker collapsed flat, no leg hook-up'
        if collapsed and pin_posture:
            return 'AMBIGUOUS', 'draped flat but leg hooked: tired-pin not proven'
        return 'AMBIGUOUS', 'chest cover without clear pin posture or collapse evidence'
    if (m['chest_sep_xz'] >= 0.55 and m['pelvis_sep_xz'] >= 0.45
            and m['atk_chest_to_def_pelvis_xz'] >= 0.50):
        if m['atk_torso_dy'] >= 0.25 and m['atk_head_y'] >= 0.65:
            return 'AMBIGUOUS', 'no cover but attacker seated upright, not a lay-out'
        if m['atk_pelvis_y'] <= 0.40 and m['atk_chest_y'] <= 0.50:
            note = 'attacker down separated, no chest cover'
            if m['atk_end_speed_mps'] > 0.25: note += '; still settling at clip end'
            return 'TRUE-TIRED', note
        return 'AMBIGUOUS', 'separated but attacker not down flat'
    return 'AMBIGUOUS', 'near-contact intertwined: neither clear cover nor clear separation'

def main():
    rows = list(csv.DictReader(open(H + '/workspace/m-endorphin-tired-dec18/tired_census.csv')))
    dd = [r for r in rows if r['a_end'] == 'down' and r['d_end'] == 'down']
    assert len(dd) == 222, len(dd)
    poses = load_poses([r['key'] for r in dd])
    out = []
    for r in dd:
        A, B = poses[r['key']]; m = metrics(A, B); cls, why = classify(m)
        out.append(dict(key=r['key'], name=r['name'], motion_id=r['motion_id'], cat=r['cat'],
                        frames=r['frames'], a_clip=r['a_clip'], d_clip=r['d_clip'],
                        start_state=r['a_start'] + '/' + r['d_start'],
                        branch_kind=('full' if r['a_start'] == 'up' and r['d_start'] == 'up'
                                     else 'segment'),
                        gate_pass=r['gate_pass'], fails=r['fails'],
                        classification=cls, reason=why,
                        in_source_tired_reel=r['key'] in REEL,
                        **{k: round(v, 3) for k, v in m.items()}))
    with open(OUT + '/tired_pin_audit.csv', 'w', newline='') as f:
        w = csv.DictWriter(f, fieldnames=list(out[0])); w.writeheader(); w.writerows(out)
    def counts(sel): return dict(collections.Counter(r['classification'] for r in out if sel(r)))
    summary = dict(
        total=len(out), counts=counts(lambda r: True),
        gate_pass_counts=counts(lambda r: r['gate_pass'] == 'True'),
        full_branch_counts=counts(lambda r: r['branch_kind'] == 'full'),
        full_branch_total=sum(1 for r in out if r['branch_kind'] == 'full'),
        segment_counts=counts(lambda r: r['branch_kind'] == 'segment'),
        start_state_counts=dict(collections.Counter(r['start_state'] for r in out)),
        reel_verdicts=[{k: r[k] for k in ('name','key','classification','reason','pelvis_sep_xz',
                        'chest_sep_xz','hook_hand_to_def_leg','def_knee_raise','atk_pelvis_y',
                        'atk_chest_y','atk_head_y','def_chest_y','atk_torso_dy','atk_end_speed_mps')}
                       for r in out if r['in_source_tired_reel']])
    json.dump(summary, open(OUT + '/summary.json', 'w'), indent=1)
    print(json.dumps(summary, indent=1))
    return out, poses

if __name__ == '__main__':
    main()
