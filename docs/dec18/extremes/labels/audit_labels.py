#!/usr/bin/env python3
"""M-Endorphin label audit Dec 18: provenance of every registry label.
Retail-file-given = CAMMoveData name/motion (move-bank-index), decoded clip
move_name/motion_id/source_file (animit-clip-map), CharMoveSet slot assignment
(animit-move-slots). Bank-library cat (animit-move-map 'cat') has NO documented
retail derivation in held docs -> INFERRED, never HUD-shown as file-given.
Owner correction Dec 18 21:49 CST: Slapjack = standing front grapple."""
import json, os, re, csv, collections
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-labelaudit-dec18'
B = H + '/workspace/bannon/work/Bannon-game/assets/moves/2k26/'
gate = json.load(open(H + '/workspace/m-endorphin-source-physics-dec17/gate_all_results.json'))
mm = json.load(open(B + 'animit-move-map.json'))
bank = json.load(open(B + 'move-bank-index.json'))
slots_idx = json.load(open(B + 'animit-move-slots.json'))['index']
cm = json.load(open(B + 'animit-clip-map.json'))['rows']

lib_by_motion = collections.defaultdict(list)
for r in mm['rows']:
    lib_by_motion[r['motion_id']].append(r)
cam_by_motion = collections.defaultdict(list)
for rec, status, name, motion, f2, f4 in bank['records']:
    if name:
        cam_by_motion[motion].append(name)
clip_by_id = {r['clip_id'].upper(): r for r in cm}

OWNER_CORRECTIONS = {  # motion_id -> (corrected label, authority)
    50788: ('standing front grapple (grapple_front)',
            'owner Dec 18 21:49 CST; bank cat strike_stand struck'),
}

def motion_of(key):
    m = re.search(r'motion_(\d+)_', key) or re.search(r'motion(\d+)_', key)
    return int(m.group(1)) if m else None

rows = []
for g in gate:
    key, name = g['key'], g['name']
    motion = motion_of(key)
    sc = g.get('source_clips') or {}
    # clip-record motion cross-check (file-given)
    clip_motions, clip_names = set(), set()
    for h in sc.values():
        if h and h.upper() in clip_by_id:
            c = clip_by_id[h.upper()]
            if c['motion_id'] is not None:
                clip_motions.add(c['motion_id'])
            if c['move_name']:
                clip_names.add(c['move_name'])
    if motion is None and len(clip_motions) == 1:
        motion = next(iter(clip_motions))
    cam_names = cam_by_motion.get(motion, []) if motion else []
    lib = lib_by_motion.get(motion, []) if motion else []
    lib_cats = sorted({r['cat'] for r in lib})
    lib_names = sorted({r['name'] for r in lib})
    # name provenance
    if name in cam_names:
        name_prov = 'FILE-CAM'
    elif name in clip_names:
        name_prov = 'FILE-CLIP'
    elif name in lib_names:
        name_prov = 'BANK-LIBRARY'
    elif motion is not None and (cam_names or lib_names):
        name_prov = 'MISMATCH-vs-file-names'
    else:
        name_prov = 'UNKNOWN-no-file-name-held'
    # category provenance: cat exists only as bank-library field
    if motion in OWNER_CORRECTIONS:
        cat_label, cat_prov = OWNER_CORRECTIONS[motion][0], 'OWNER-CORRECTED'
        hud_cat = cat_label
    elif len(lib_cats) == 1:
        cat_label, cat_prov = lib_cats[0], 'INFERRED-bank-library-cat'
        hud_cat = 'UNKNOWN'  # not file-given: omit/UNKNOWN on HUD per gate
    elif len(lib_cats) > 1:
        cat_label, cat_prov = '|'.join(lib_cats), 'INFERRED-CONFLICTING-bank-cats'
        hud_cat = 'UNKNOWN'
    else:
        cat_label, cat_prov = 'UNKNOWN', 'UNKNOWN-no-bank-cat'
        hud_cat = 'UNKNOWN'
    slot_assign = slots_idx.get(str(motion), []) if motion else []
    rows.append(dict(
        key=key, name=name, name_provenance=name_prov,
        motion_id=motion if motion is not None else '',
        status=g['status'], paired=g.get('paired', ''),
        a_clip=sc.get('a', ''), d_clip=sc.get('d', ''),
        cam_names='|'.join(sorted(set(cam_names))),
        clip_move_names='|'.join(sorted(clip_names)),
        library_names='|'.join(lib_names),
        bank_cat=cat_label if cat_prov != 'OWNER-CORRECTED' else 'strike_stand (STRUCK)',
        cat_provenance=cat_prov,
        hud_label_name=(name.strip() if name_prov.startswith('FILE')
                        else (sorted(set(cam_names))[0].strip()
                              if len(set(cam_names)) == 1 else 'UNKNOWN')),
        name_corrected=(name_prov == 'MISMATCH-vs-file-names'
                        and len(set(cam_names)) == 1),
        hud_label_category=hud_cat,
        moveset_slots='|'.join(str(s) for _, s in slot_assign),
        slot_assignments=len(slot_assign),
    ))

with open(OUT + '/corrected_labels.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
summary = dict(
    registry_total=len(rows),
    name_provenance=dict(collections.Counter(r['name_provenance'] for r in rows)),
    cat_provenance=dict(collections.Counter(r['cat_provenance'] for r in rows)),
    bank_cat_counts=dict(collections.Counter(r['bank_cat'] for r in rows)),
    hud_category=dict(collections.Counter(r['hud_label_category'] for r in rows)),
    motion_known=sum(1 for r in rows if r['motion_id'] != ''),
    motion_unknown=sum(1 for r in rows if r['motion_id'] == ''),
    slapjack=[r for r in rows if r['motion_id'] == 50788],
    name_mismatch_sample=[r for r in rows if r['name_provenance'] == 'MISMATCH-vs-file-names'][:15],
    unknown_name_sample=[r for r in rows if r['name_provenance'].startswith('UNKNOWN')][:15],
    conflicting_cat_sample=[r for r in rows if 'CONFLICTING' in r['cat_provenance']][:15],
)
json.dump(dict(summary=summary, rows=rows), open(OUT + '/corrected_labels.json', 'w'), indent=1)
print(json.dumps(summary, indent=1)[:6000])
