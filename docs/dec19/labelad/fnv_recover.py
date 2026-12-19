#!/usr/bin/env python3
"""Recover retail clip names <motion_id zero-padded to 5><a|b><nnn> (e.g. 50734a000, 00100a000) by FNV-1a-64 hash match.
Pattern documented in Bannon-game assets/moves/2k26/k26-clip-roles.json _note:
'clip_name recovered by FNV-1a 64 brute force over <motion_id zero-padded to 5><a|b><nnn> (e.g. 50734a000, 00100a000) ...
the name side (a=attacker, b=receiver) is authoritative over the FK role'.
This script only recovers names; whether side==role is tested against
measured outcome in ad_audit.py, not assumed."""
import csv, json, os, subprocess, collections
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-labelad-dec19'
labels = list(csv.DictReader(open(H + '/workspace/m-endorphin-labelaudit-dec18/corrected_labels.csv')))
setup = json.load(open(H + '/workspace/m-endorphin-setup-audit-dec18/setup_audit_raw.json'))
motions = sorted({int(r['motion_id']) for r in labels if r['motion_id']})
# slingshot rebuilt paired entry not in label table with clips
extra = [s for s in setup if s['key'] not in {r['key'] for r in labels}]
print('motions', len(motions), 'extra setup entries', [s['key'] for s in extra])
name_by_hash = {}
# batch motions through the C helper
for i in range(0, len(motions), 200):
    batch = [str(m) for m in motions[i:i+200]]
    out = subprocess.run(['/tmp/fnv'] + batch, capture_output=True, text=True).stdout
    for line in out.splitlines():
        h, name = line.split()
        name_by_hash[h.upper()] = name
print('candidate names', len(name_by_hash))
rec = {}
for r in labels:
    for col in ('a_clip', 'd_clip'):
        h = (r[col] or '').upper()
        if h and h in name_by_hash:
            rec[h] = name_by_hash[h]
for s in setup:
    for h in s['source_clips'].values():
        if h.upper() in name_by_hash:
            rec[h.upper()] = name_by_hash[h.upper()]
json.dump(rec, open(OUT + '/fnv_clip_names.json', 'w'), indent=0, sort_keys=True)
paired = [r for r in labels if r['paired'] == 'True']
c = collections.Counter()
for r in paired:
    a = rec.get((r['a_clip'] or '').upper()); d = rec.get((r['d_clip'] or '').upper())
    c[(bool(a), bool(d))]+=1
    if a and d:
        c[('sides', a[-4], d[-4], 'suffix_eq', a[-3:] == d[-3:])] += 1
print('paired recovery', c)
print('suffixes', collections.Counter(v[-3:] for v in rec.values()).most_common(20))
