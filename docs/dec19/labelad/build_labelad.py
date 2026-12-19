#!/usr/bin/env python3
"""Lane C Dec19: label audit (266 unknown + 104 conflicting) + a/d audit (1450 paired).
Only file-given or measured-outcome labels. Unknown stays UNKNOWN. No push."""
import csv, json, os, collections
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-labelad-dec19'
B = H + '/workspace/bannon/work/Bannon-game/assets/moves/2k26/'
labels = list(csv.DictReader(open(H + '/workspace/m-endorphin-labelaudit-dec18/corrected_labels.csv')))
signals = {r['key']: r for r in json.load(open(OUT + '/ad_signals.json'))}
fnv = json.load(open(OUT + '/fnv_clip_names.json'))
lib = collections.defaultdict(list)
for r in json.load(open(B + 'animit-move-map.json'))['rows']:
    lib[r['motion_id']].append(r)
mot = {r['motion_id']: r for r in json.load(open(B + 'animit-motion-map.json'))['rows']}
clip = {r['clip_id'].upper(): r for r in json.load(open(B + 'animit-clip-map.json'))['rows']}
bank = json.load(open(B + 'move-bank-index.json'))
cam = collections.defaultdict(list)
for rec, status, name, motion, f2, f4 in bank['records']:
    cam[motion].append((status, name))

def state(y): return 'up' if y >= 0.70 else 'down' if y < 0.45 else 'low'

def outcome(r):
    """Measured deliverer from end state / vote. Returns (deliverer, basis, score).
    deliverer: 'recorded_a' | 'recorded_d' | 'ambiguous'"""
    sa, sd = state(r['a_end_y']), state(r['d_end_y'])
    if (sa, sd) == ('up', 'down'): return 'recorded_a', 'end_up_down', None
    if (sa, sd) == ('down', 'up'): return 'recorded_d', 'end_down_up', None
    score = 0.0
    for feat, w, scale in [('end_y', 2, 0.3), ('pelvis_travel', 1, 1.0),
                           ('down_frames', -1, 30), ('max_pelvis_xz_speed', 0.5, 1.0),
                           ('ground_drop', -0.5, 0.5)]:
        d = max(-2.0, min(2.0, (r['a_' + feat] - r['d_' + feat]) / scale))
        score += w * d
    if abs(score) >= 1.5:
        return ('recorded_a' if score > 0 else 'recorded_d'), 'outcome_vote', round(score, 2)
    return 'ambiguous', 'outcome_vote_weak', round(score, 2)

# ---- a/d audit ----
ad_rows = []
for key, r in signals.items():
    deliverer, basis, score = outcome(r)
    fs = r['file_side']
    if fs == 'recorded_correct':
        verdict, prov = 'CORRECT', 'FILE-CLIP-NAME-SIDE'
        corr_a, corr_d = r['a_clip'], r['d_clip']
    elif fs == 'recorded_swapped':
        verdict, prov = 'SWAPPED', 'FILE-CLIP-NAME-SIDE'
        corr_a, corr_d = r['d_clip'], r['a_clip']
    else:
        # same_side / unrecovered: outcome only, no file flip asserted
        if basis in ('end_up_down', 'end_down_up'):
            verdict = 'CORRECT' if deliverer == 'recorded_a' else 'SWAPPED'
            prov = 'MEASURED-OUTCOME-END-STATE'
        elif deliverer != 'ambiguous':
            verdict = 'PROBABLE_CORRECT' if deliverer == 'recorded_a' else 'PROBABLE_SWAPPED'
            prov = 'MEASURED-OUTCOME-VOTE'
        else:
            verdict, prov = 'AMBIGUOUS', 'MEASURED-OUTCOME-WEAK'
        corr_a, corr_d = (r['d_clip'], r['a_clip']) if verdict == 'SWAPPED' else (r['a_clip'], r['d_clip'])
    # outcome conflict: decisive end state says other body delivered than file side
    conflict = ''
    if fs in ('recorded_correct', 'recorded_swapped') and basis in ('end_up_down', 'end_down_up'):
        file_deliverer = 'recorded_a' if fs == 'recorded_correct' else 'recorded_d'
        conflict = 'OUTCOME_CONFLICT' if deliverer != file_deliverer else ''
    ad_rows.append(dict(
        key=key, name=r['name'], motion_id=r['motion_id'],
        a_clip_recorded=r['a_clip'], d_clip_recorded=r['d_clip'],
        a_clip_name=r['a_clip_name'], d_clip_name=r['d_clip_name'],
        ad_verdict=verdict, ad_provenance=prov,
        a_clip_corrected=corr_a, d_clip_corrected=corr_d,
        outcome_deliverer=deliverer, outcome_basis=basis, outcome_score=score if score is not None else '',
        end_state=f"{state(r['a_end_y'])}/{state(r['d_end_y'])}",
        a_end_y=r['a_end_y'], d_end_y=r['d_end_y'], a_start_y=r['a_start_y'], d_start_y=r['d_start_y'],
        outcome_conflict=conflict, setup_verdict=r['setup_verdict'], mode=r['mode']))
ad_rows.sort(key=lambda x: x['key'])
with open(OUT + '/ad_audit_1450.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(ad_rows[0])); w.writeheader(); w.writerows(ad_rows)
ad_by_key = {r['key']: r for r in ad_rows}

# ---- 266 unknown name audit ----
unk_rows = []
for r in labels:
    if r['hud_label_name'] != 'UNKNOWN':
        continue
    mid = int(r['motion_id']) if r['motion_id'] else None
    cam_status = '/'.join(sorted({s for s, _ in cam.get(mid, [])})) if mid else ''
    if not r['a_clip'] and not r['d_clip']:
        reason = 'NO_SOURCE_CLIPS_NO_MOTION'
    elif r['name_provenance'] == 'MISMATCH-vs-file-names':
        reason = 'MULTI_CAM_NAMES_BRANCH_UNPROVEN'
    elif mid in mot and mot[mid]['kind'] == 'nonmove':
        reason = 'NONMOVE_MOTION_NO_CAM_NAME'
    elif cam_status == 'TBD':
        reason = 'CAM_NAME_IS_TBD_IN_FILE'
    else:
        reason = 'NO_FILE_NAME_HELD'
    clips = [clip[h.upper()] for h in (r['a_clip'], r['d_clip']) if h and h.upper() in clip]
    unk_rows.append(dict(
        key=r['key'], registry_name=r['name'], motion_id=r['motion_id'], paired=r['paired'],
        reason=reason, cam_names=r['cam_names'], cam_status=cam_status,
        a_clip=r['a_clip'], d_clip=r['d_clip'],
        a_clip_name=fnv.get((r['a_clip'] or '').upper(), ''),
        d_clip_name=fnv.get((r['d_clip'] or '').upper(), ''),
        adefs_names='|'.join(sorted({c['adefs_name'] for c in clips if c['adefs_name']})),
        moveset_slots=r['moveset_slots'], bank_cat=r['bank_cat'], cat_provenance=r['cat_provenance'],
        hud_label_name='UNKNOWN', hud_label_category='UNKNOWN'))
with open(OUT + '/label_unknown266_audit.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(unk_rows[0])); w.writeheader(); w.writerows(unk_rows)

# ---- 104 conflicting category audit ----
conf_rows = []
for r in labels:
    if 'CONFLICTING' not in r['cat_provenance']:
        continue
    mid = int(r['motion_id']) if r['motion_id'] else None
    rows = lib.get(mid, [])
    match = [x for x in rows if x['name'] == r['hud_label_name']
             or x['name'].removeprefix('2K26 ') == r['hud_label_name']]
    cats = sorted({x['cat'] for x in match})
    if len(cats) == 1:
        resolved, res_prov = cats[0], 'INFERRED-bank-library-cat-name-matched'
    elif len(cats) > 1:
        resolved, res_prov = '|'.join(cats), 'INFERRED-CONFLICTING-name-matched-rows'
    else:
        resolved, res_prov = 'UNKNOWN', 'UNKNOWN-no-name-matched-library-row'
    conf_rows.append(dict(
        key=r['key'], hud_label_name=r['hud_label_name'], motion_id=r['motion_id'],
        bank_cats_all=r['bank_cat'], library_rows='|'.join(f"{x['name']}={x['cat']}" for x in rows),
        name_matched_rows=len(match), inferred_cat_resolved=resolved,
        inferred_cat_provenance=res_prov, hud_label_category='UNKNOWN'))
with open(OUT + '/label_conflicting104_audit.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(conf_rows[0])); w.writeheader(); w.writerows(conf_rows)
conf_by_key = {r['key']: r for r in conf_rows}

# ---- corrected registry overlay (2480) ----
overlay = []
for r in labels:
    ad = ad_by_key.get(r['key'])
    conf = conf_by_key.get(r['key'])
    overlay.append(dict(
        key=r['key'], hud_label_name=r['hud_label_name'], name_provenance=r['name_provenance'],
        motion_id=r['motion_id'], paired=r['paired'],
        hud_label_category=r['hud_label_category'], cat_provenance=r['cat_provenance'],
        bank_cat=r['bank_cat'],
        inferred_cat_resolved=conf['inferred_cat_resolved'] if conf else '',
        a_clip_recorded=ad['a_clip_recorded'] if ad else r['a_clip'],
        d_clip_recorded=ad['d_clip_recorded'] if ad else r['d_clip'],
        a_clip_name=ad['a_clip_name'] if ad else fnv.get((r['a_clip'] or '').upper(), ''),
        d_clip_name=ad['d_clip_name'] if ad else fnv.get((r['d_clip'] or '').upper(), ''),
        ad_verdict=ad['ad_verdict'] if ad else '',
        ad_provenance=ad['ad_provenance'] if ad else '',
        a_clip_corrected=ad['a_clip_corrected'] if ad else r['a_clip'],
        d_clip_corrected=ad['d_clip_corrected'] if ad else r['d_clip'],
        outcome_deliverer=ad['outcome_deliverer'] if ad else '',
        outcome_conflict=ad['outcome_conflict'] if ad else '',
        moveset_slots=r['moveset_slots']))
with open(OUT + '/corrected_registry_overlay.csv', 'w', newline='') as f:
    w = csv.DictWriter(f, fieldnames=list(overlay[0])); w.writeheader(); w.writerows(overlay)

# signature-situation file-given count (slots 38-47 signatures/finishers, 179-180 tag)
sig_slots = set(range(38, 48)) | {179, 180}
sig_only = sig_any = 0
for r in labels:
    slots = [int(s) for s in r['moveset_slots'].split('|') if s]
    if slots and all(s in sig_slots for s in slots): sig_only += 1
    if slots and any(s in sig_slots for s in slots): sig_any += 1

summary = dict(
    registry=2480, paired_ad_audited=len(ad_rows),
    ad_verdict=dict(collections.Counter(r['ad_verdict'] for r in ad_rows)),
    ad_provenance=dict(collections.Counter(r['ad_provenance'] for r in ad_rows)),
    ad_file_side=dict(collections.Counter(signals[k]['file_side'] for k in signals)),
    outcome_conflicts=sum(1 for r in ad_rows if r['outcome_conflict']),
    reversal_paired_ad=dict(collections.Counter(
        r['ad_verdict'] for r in ad_rows if 'reversal' in r['name'].lower())),
    unknown266_reasons=dict(collections.Counter(r['reason'] for r in unk_rows)),
    unknown266_fnv_recovered=sum(1 for r in unk_rows if r['a_clip_name'] or r['d_clip_name']),
    conflicting104=dict(collections.Counter(r['inferred_cat_provenance'] for r in conf_rows)),
    conflicting104_resolved_cats=dict(collections.Counter(
        r['inferred_cat_resolved'] for r in conf_rows
        if r['inferred_cat_provenance'].endswith('name-matched'))),
    signature_situation_entries_any=sig_any, signature_situation_entries_only=sig_only,
    category_file_given=0,
)
json.dump(dict(summary=summary, overlay=overlay), open(OUT + '/corrected_registry_overlay.json', 'w'), indent=0)
json.dump(summary, open(OUT + '/summary.json', 'w'), indent=1)
print(json.dumps(summary, indent=1))
