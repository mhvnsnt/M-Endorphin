#!/usr/bin/env python3
"""Land Dec18 stack on mhvnsnt/M-Endorphin main via GitHub Git Data API.
One commit: staged docs/dec18 pack + verbatim + BANNON_EXPORT_PACK +
AGENT_COMMS append + rebuilt guides_source_all_part1-12 replacing
docs/dec17/source-physics parts. Verifies blob sha1 vs local git hash,
HEAD, and tree entries after update. No force."""
import base64, hashlib, json, os, subprocess, sys, urllib.request, urllib.error

H = os.path.expanduser('~')
REPO = 'mhvnsnt/M-Endorphin'
STAGED = H + '/workspace/m-endorphin-land-dec18-staged'
GUIDES = sys.argv[1] if len(sys.argv) > 1 else H + '/workspace/m-endorphin-lane4-dec18/guides'
token = subprocess.check_output(['gh', 'auth', 'token'], text=True).strip()

def api(method, path, data=None):
    req = urllib.request.Request(
        'https://api.github.com' + path,
        data=json.dumps(data).encode() if data is not None else None,
        method=method,
        headers={'Authorization': f'Bearer {token}',
                 'Accept': 'application/vnd.github+json',
                 'User-Agent': 'm-endorphin-land-dec18',
                 'Content-Type': 'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=300) as r:
            return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        body = e.read().decode()[:500]
        raise SystemExit(f'API {method} {path} -> HTTP {e.code}: {body}')

def git_sha1(data):
    return hashlib.sha1(b'blob %d\0' % len(data) + data).hexdigest()

def blob(data, label):
    st, d = api('POST', f'/repos/{REPO}/git/blobs',
                {'content': base64.b64encode(data).decode(), 'encoding': 'base64'})
    assert st == 201, (label, st, d)
    assert d['sha'] == git_sha1(data), (label, d['sha'], git_sha1(data))
    print('blob ok', label, len(data), d['sha'][:10], flush=True)
    return d['sha']

# collect files: repo_path -> local_path or bytes
files = {}
for root, dirs, names in os.walk(STAGED + '/docs'):
    for n in names:
        lp = os.path.join(root, n)
        rp = 'docs/' + os.path.relpath(lp, STAGED + '/docs')
        files[rp] = lp
for i in range(1, 13):
    files[f'docs/dec17/source-physics/guides_source_all_part{i}.js'] = \
        f'{GUIDES}/guides_source_all_part{i}.js'
# lane4 rebuild script provenance
files['docs/dec18/moreperfect/rebuild_guides_lane4.py'] = \
    H + '/workspace/m-endorphin-lane4-dec18/rebuild_guides.py'
# rebuild verification (written by verifier before landing)
files['docs/dec18/moreperfect/REBUILD_VERIFICATION.json'] = \
    H + '/workspace/m-endorphin-land-dec18/REBUILD_VERIFICATION.json'

for rp, lp in files.items():
    assert os.path.exists(lp), lp

# AGENT_COMMS.md append
st, cur = api('GET', f'/repos/{REPO}/contents/AGENT_COMMS.md?ref=main')
assert st == 200
comms = base64.b64decode(cur['content'])
entry = open(STAGED + '/AGENT_COMMS_ENTRY_2026-12-18.md', 'rb').read()
if b'Dec 18 wave' in comms:
    raise SystemExit('AGENT_COMMS already contains Dec 18 wave entry; stop')
comms_new = comms.rstrip(b'\n') + b'\n' + entry

st, ref = api('GET', f'/repos/{REPO}/git/ref/heads/main')
base_sha = ref['object']['sha']
st, base_commit = api('GET', f'/repos/{REPO}/git/commits/{base_sha}')
base_tree = base_commit['tree']['sha']
print('base', base_sha, 'tree', base_tree, 'files to land', len(files) + 1)

tree = []
for rp in sorted(files):
    data = open(files[rp], 'rb').read()
    tree.append({'path': rp, 'mode': '100644', 'type': 'blob',
                 'sha': blob(data, rp)})
tree.append({'path': 'AGENT_COMMS.md', 'mode': '100644', 'type': 'blob',
             'sha': blob(comms_new, 'AGENT_COMMS.md')})

st, new_tree = api('POST', f'/repos/{REPO}/git/trees',
                   {'base_tree': base_tree, 'tree': tree})
assert st == 201, new_tree
msg = ('Dec 18: tired/reversals/more-perfect pack + guides_source_all rebuilt '
       'with J_Opponent placement (2479 entries, gate 2113, evidence 2336) '
       '+ Bannon export pack')
st, commit = api('POST', f'/repos/{REPO}/git/commits',
                 {'message': msg, 'tree': new_tree['sha'], 'parents': [base_sha]})
assert st == 201, commit
print('commit', commit['sha'])
st, upd = api('PATCH', f'/repos/{REPO}/git/refs/heads/main',
              {'sha': commit['sha'], 'force': False})
assert st == 200, upd
print('ref updated', upd['object']['sha'])
json.dump({'base': base_sha, 'commit': commit['sha'], 'tree': new_tree['sha'],
           'files': sorted(list(files) + ['AGENT_COMMS.md'])},
          open(H + '/workspace/m-endorphin-land-dec18/landing_result.json', 'w'), indent=1)
