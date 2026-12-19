#!/usr/bin/env python3
"""Permanent LABEL GATE (owner Dec 18 21:49 CST, Slapjack strike_stand error).
Usage: label_gate.py <labels.csv>  columns: key,hud_label_name,hud_label_category
(or corrected_labels.csv). FAIL (exit 1) if any HUD/proof label:
 - shows a category that is not OWNER-CORRECTED/file-given in corrected_labels
   (bank-library cat is INFERRED: must render UNKNOWN or 'INFERRED: <cat>'),
 - labels Slapjack (motion 50788) strike_stand/standing strike in any form,
 - shows TBD/motion <id> as a move name, or a name != corrected hud_label_name.
Unknown stays UNKNOWN. No guessing, no name-keyword categories."""
import csv, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__))
ref = {r['key']: r for r in json.load(open(HERE + '/corrected_labels.json'))['rows']}
path = sys.argv[1] if len(sys.argv) > 1 else HERE + '/corrected_labels.csv'
fails = []
for row in csv.DictReader(open(path)):
    key = row.get('key', '')
    name = (row.get('hud_label_name') or '').strip()
    cat = (row.get('hud_label_category') or '').strip()
    r = ref.get(key)
    if r is None:
        fails.append(f'{key}: not in corrected label table (unlabelled entry)')
        continue
    if name != r['hud_label_name']:
        fails.append(f"{key}: HUD name {name!r} != file-given {r['hud_label_name']!r}")
    if cat != r['hud_label_category'] and not (
            cat.startswith('INFERRED: ') and r['cat_provenance'].startswith('INFERRED')):
        fails.append(f"{key}: HUD category {cat!r} not file-given "
                     f"(provenance {r['cat_provenance']}, must be "
                     f"{r['hud_label_category']!r} or INFERRED:-prefixed)")
    if str(r['motion_id']) == '50788' and 'strike' in cat.lower():
        fails.append(f'{key}: Slapjack labelled strike - struck Dec 18, '
                     'standing front grapple')
print(f'label gate: {len(fails)} FAIL')
for f in fails[:50]:
    print(' FAIL', f)
sys.exit(1 if fails else 0)
