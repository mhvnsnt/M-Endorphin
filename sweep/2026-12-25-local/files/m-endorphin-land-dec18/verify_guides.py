#!/usr/bin/env python3
"""Verify rebuilt guides_source_all parts before landing: counts, gate,
placement, frame-0 pelvis sep vs triage metrics, hashes."""
import collections, hashlib, json, math, os, sys
H = os.path.expanduser('~')
GUIDES = sys.argv[1] if len(sys.argv) > 1 else H + '/workspace/m-endorphin-lane4-dec18/guides'
triage = {r['key']: r for r in json.load(open(H + '/workspace/m-endorphin-moreperfect-dec18/triage.json'))}
total = gate = evid = paired = 0
placement = collections.Counter(); fail_r = collections.Counter(); evid_r = collections.Counter()
sep_bad = []; parts = []; keys = set()
for i in range(1, 13):
    p = f'{GUIDES}/guides_source_all_part{i}.js'
    raw = open(p).read()
    assert raw.startswith(f'window.GUIDES_SOURCE_ALL_{i}='), p
    d = json.loads(raw[raw.index('=') + 1:].rstrip().rstrip(';'))
    assert not (keys & set(d)), 'duplicate keys across parts'
    keys |= set(d)
    for k, g in d.items():
        total += 1
        gate += bool(g['gate_pass']); evid += bool(g['evidence_pass'])
        placement[g['placement'].split(':')[0]] += 1
        fail_r.update(g['gate_fails']); evid_r.update(g['evidence_fails'])
        assert g['frames'], k
        if 'd' in g['frames'][0]:
            paired += 1
            a = g['frames'][0]['a']['pelvis']; b = g['frames'][0]['d']['pelvis']
            sep = math.dist(a, b)
            if k in triage and abs(sep - triage[k]['metrics']['sep0']) > 0.003:
                sep_bad.append((k, round(sep, 3), triage[k]['metrics']['sep0']))
    parts.append(dict(part=i, entries=len(d), bytes=os.path.getsize(p),
                      sha256=hashlib.sha256(open(p, 'rb').read()).hexdigest()))
    print(i, len(d), os.path.getsize(p))
res = dict(total=total, paired=paired, singles=total - paired,
           gate_pass=gate, gate_fail=total - gate,
           evidence_pass=evid, evidence_fail=total - evid,
           placement=dict(placement), gate_fail_reasons=dict(fail_r),
           evidence_fail_reasons=dict(evid_r),
           sep0_mismatches=len(sep_bad), sep0_bad_sample=sep_bad[:5],
           parts=parts,
           source='lane4 rebuild_guides.py (placement applied) verified by lane1')
print(json.dumps({k: v for k, v in res.items() if k != 'parts'}, indent=1))
json.dump(res, open(H + '/workspace/m-endorphin-land-dec18/REBUILD_VERIFICATION.json', 'w'), indent=1)
assert total == 2479 and gate == 2113 and evid == 2336, res
assert placement['def_at_atk_jopp'] >= 583 and not sep_bad
print('VERIFY PASS')
