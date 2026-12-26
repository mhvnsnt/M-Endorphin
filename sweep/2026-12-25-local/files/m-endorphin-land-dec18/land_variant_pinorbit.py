#!/usr/bin/env python3
"""Land variant + pinorbit Dec18 packs on mhvnsnt/M-Endorphin main.
One commit via GitHub Git Data API, no force, blob sha1 verified,
HEAD/tree verified after. Token from gh auth, never printed."""
import base64, hashlib, json, os, subprocess, urllib.request, urllib.error

H = os.path.expanduser('~')
REPO = 'mhvnsnt/M-Endorphin'
token = subprocess.check_output(['gh', 'auth', 'token']).decode().strip()

def api(method, path, data=None):
    req = urllib.request.Request(
        'https://api.github.com' + path,
        data=json.dumps(data).encode() if data is not None else None,
        method=method,
        headers={'Authorization': f'Bearer {token}',
                 'Accept': 'application/vnd.github+json',
                 'User-Agent': 'm-endorphin-land-dec18-follow',
                 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f'API {method} {path} -> HTTP {e.code}: {e.read().decode()[:500]}')

def git_sha1(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()

def blob(data, label):
    st, d = api('POST', f'/repos/{REPO}/git/blobs',
                {'content': base64.b64encode(data).decode(), 'encoding': 'base64'})
    assert st == 201 and d['sha'] == git_sha1(data), (label, st)
    print('blob ok', label, len(data), d['sha'][:10], flush=True)
    return d['sha']

V = H + '/workspace/m-endorphin-variant-dec18'
P = H + '/workspace/m-endorphin-pinorbit-dec18'
files = {}
for n in ['VARIANT_SYSTEM.md', 'create_variants.py', 'render_reel.py', 'probe.py',
          'created_variants.json', 'candidates.json', 'contact-sheet.jpg',
          'm-endorphin-created-tired-variants.mp4',
          'created_33029.npz', 'created_50870.npz', 'created_50984.npz']:
    files['docs/dec18/variant/' + n] = f'{V}/{n}'
for n in ['AUDIT.md', 'DOWN_ORBIT_GATE.md', 'gate.py', 'gate_results.json',
          'render_reel.py', 'contact-sheet.jpg', 'm-endorphin-scm-pin-fixed.mp4',
          'place_test.py', 'place_test.json']:
    files['docs/dec18/pinorbit/' + n] = f'{P}/{n}'
files['docs/DOWN_ORBIT_GATE.md'] = P + '/DOWN_ORBIT_GATE.md'
for rp, lp in files.items():
    assert os.path.exists(lp), lp

# guard: not already landed
st, ref = api('GET', f'/repos/{REPO}/git/ref/heads/main')
base_sha = ref['object']['sha']
st, base_commit = api('GET', f'/repos/{REPO}/git/commits/{base_sha}')
base_tree = base_commit['tree']['sha']
try:
    api('GET', f'/repos/{REPO}/contents/docs/dec18/variant?ref=main')
    raise SystemExit('docs/dec18/variant already on main; stop')
except SystemExit as e:
    if 'HTTP 404' not in str(e):
        raise
print('base', base_sha, 'tree', base_tree, 'files', len(files) + 1)

# AGENT_COMMS append
st, cur = api('GET', f'/repos/{REPO}/contents/AGENT_COMMS.md?ref=main')
comms = base64.b64decode(cur['content'])
assert b'variant + pin-orbit' not in comms
entry = """
### Dec 18 follow: variant system + pin-orbit gate landed (docs/dec18/variant/, docs/dec18/pinorbit/)
Variant system labelled from held decoded material (docs/dec18/variant/VARIANT_SYSTEM.md):
variants are extra equal-length clip pairs inside a motion, no branch labels stored;
created tired variants for moves lacking them (German Suplex 6, Rocket Kick 1,
Brainbuster 5) via donor collapse-aftermath graft, reel
m-endorphin-created-tired-variants.mp4 + contact sheet; created_*.npz included
(small, 117-237K). SCM stay-down pin orbit fixed (docs/dec18/pinorbit/AUDIT.md):
dropped placement translation, defender translated by attacker J_anim_origin
frame0 C=(-z,x)m no yaw; sep_end 1.265->0.398m pin contact. Class audit
207 both-down paired: 192 PASS / 15 FAIL held not shown, 49 source-roll WARN.
Permanent standard docs/DOWN_ORBIT_GATE.md (also docs/dec18/pinorbit/).
Verbatim Dec 18 already landed (docs/VERBATIM_LOG_2026-12-18.md).
No Bannon models/binaries in this repo.
""".encode()
comms_new = comms.rstrip(b'\n') + b'\n' + entry

tree = [{'path': rp, 'mode': '100644', 'type': 'blob',
         'sha': blob(open(files[rp], 'rb').read(), rp)} for rp in sorted(files)]
tree.append({'path': 'AGENT_COMMS.md', 'mode': '100644', 'type': 'blob',
             'sha': blob(comms_new, 'AGENT_COMMS.md')})

st, new_tree = api('POST', f'/repos/{REPO}/git/trees',
                   {'base_tree': base_tree, 'tree': tree})
assert st == 201, new_tree
msg = ('Dec 18 follow: variant system + created tired variants '
       '(German Suplex 6/Rocket Kick 1/Brainbuster 5) + SCM pin-orbit fix '
       'and DOWN_ORBIT_GATE standard (207 audited, 192 pass/15 held)')
st, commit = api('POST', f'/repos/{REPO}/git/commits',
                 {'message': msg, 'tree': new_tree['sha'], 'parents': [base_sha]})
assert st == 201, commit
print('commit', commit['sha'])
st, upd = api('PATCH', f'/repos/{REPO}/git/refs/heads/main',
              {'sha': commit['sha'], 'force': False})
assert st == 200 and upd['object']['sha'] == commit['sha'], upd
print('ref updated', upd['object']['sha'])

# verify HEAD + tree entries on origin
st, ref2 = api('GET', f'/repos/{REPO}/git/ref/heads/main')
assert ref2['object']['sha'] == commit['sha']
expected = {t['path']: t['sha'] for t in tree}
for d in ['docs/dec18/variant', 'docs/dec18/pinorbit']:
    st, listing = api('GET', f'/repos/{REPO}/contents/{d}?ref=main')
    for item in listing:
        assert expected[item['path']] == item['sha'], item['path']
        print('verified', item['path'], item['size'])
st, gate = api('GET', f'/repos/{REPO}/contents/docs/DOWN_ORBIT_GATE.md?ref=main')
assert gate['sha'] == expected['docs/DOWN_ORBIT_GATE.md']
print('verified docs/DOWN_ORBIT_GATE.md', gate['size'])
json.dump({'base': base_sha, 'commit': commit['sha'], 'tree': new_tree['sha'],
           'files': sorted(expected)},
          open(H + '/workspace/m-endorphin-land-dec18/landing_result_follow.json', 'w'),
          indent=1)
print('DONE', commit['sha'], len(expected), 'files')
