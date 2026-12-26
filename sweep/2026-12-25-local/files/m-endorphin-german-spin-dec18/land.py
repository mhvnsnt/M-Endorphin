#!/usr/bin/env python3
"""Land German spin pack on mhvnsnt/M-Endorphin main via Git Data API."""
import base64, hashlib, json, os, subprocess, urllib.request, urllib.error
H = os.path.expanduser('~'); REPO = 'mhvnsnt/M-Endorphin'
token = subprocess.check_output(['gh','auth','token'], text=True).strip()
def api(method, path, data=None):
    req = urllib.request.Request('https://api.github.com'+path,
        data=json.dumps(data).encode() if data is not None else None, method=method,
        headers={'Authorization': f'Bearer {token}', 'Accept':'application/vnd.github+json',
                 'User-Agent':'m-endorphin-german-spin', 'Content-Type':'application/json'})
    try:
        with urllib.request.urlopen(req, timeout=300) as r: return r.status, json.load(r)
    except urllib.error.HTTPError as e:
        raise SystemExit(f'API {method} {path} -> HTTP {e.code}: {e.read().decode()[:500]}')
def git_sha1(d): return hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()
def blob(data, label):
    st,d = api('POST', f'/repos/{REPO}/git/blobs',
               {'content': base64.b64encode(data).decode(), 'encoding':'base64'})
    assert st==201 and d['sha']==git_sha1(data), label
    print('blob ok', label, len(data), flush=True); return d['sha']

S = H+'/workspace/m-endorphin-german-spin-dec18'
files = {}
for n in ['AUDIT.md','SPIN_ORIENTATION_GATE.md','build_spin.py','render_reel.py',
          'spin_results.json','contact-sheet.jpg','m-endorphin-german-spin.mp4']:
    files['docs/dec18/german-spin/'+n] = f'{S}/{n}'
files['docs/SPIN_ORIENTATION_GATE.md'] = S+'/SPIN_ORIENTATION_GATE.md'
for lp in files.values(): assert os.path.exists(lp), lp

st, ref = api('GET', f'/repos/{REPO}/git/ref/heads/main'); base_sha = ref['object']['sha']
st, bc = api('GET', f'/repos/{REPO}/git/commits/{base_sha}'); base_tree = bc['tree']['sha']
print('base', base_sha)

def append_file(path, entry, guard):
    st, cur = api('GET', f'/repos/{REPO}/contents/{path}?ref=main')
    data = base64.b64decode(cur['content'])
    assert guard.encode() not in data, path
    return data.rstrip(b'\n') + b'\n' + entry.encode()

comms = append_file('AGENT_COMMS.md', """
### Dec 18 late: German Suplex tired orientation fixed + coded spin (docs/dec18/german-spin/)
Owner verdict 20:48 CST: liked tired German, attacker rotated on back when
should stay perpendicular; spin 45/90/180/360 only with enough force/torque.
Root cause: donor tired segment yaws +101deg in aftermath, aligned only at
start. Fix: per-frame orientation lock to source landing yaw + pelvis anchor;
default yaw change 0.59deg, pelvis slide 0. Spin variants coded angular
momentum, Coulomb friction alpha 1.10 rad/s2, I=26, friction torque 28.6Nm
identical all variants, only release impulse varies; measured 45.0/90.0/
180.0/360.0deg. Rocket Kick 1 same system default/180. Permanent standard
docs/SPIN_ORIENTATION_GATE.md. Reel m-endorphin-german-spin.mp4 64.3s.
""", 'German Suplex tired orientation fixed')

verbatim = append_file('docs/VERBATIM_LOG_2026-12-18.md', """
## Dec 18, 2026 20:48 CST — German Suplex tired orientation + spin (owner)
Okay I like the tired variant of the German suplex but you gotta pull in how
WWE 2K does their rotation and orientation and stuff from their sources
because you kind of rotated when he got tired you kind of rotated him a
little bit while he was on his back when he should have kind of stayed
perpendicular. It's some moves where yeah the force and velocity of what
they were doing might spin them or turn them. Like it's some possibility
somebody might German suplex somebody so hard they hit a 45 degree 90 degree
180 or even 360 or more degree spin once they land on their back on the
ground after releasing but in that moment he didn't look like he had enough
torque to do that but you can code in all that stuff where it's possible and
where it actually looks realistic. And has that variant and dynamic stuff.
But in that one you need to show it to me again where he doesn't rotate once
he hits his back. But then show me ones where it has real code and industry
standard and retail game code of how their moves and IK and positioning
work. That shows him doing a version a variation of it with enough force
that gives him all those different degrees of spinning on different
animations like show me each one like That I named and name how many degrees
you rotated him right there and make one that gives him reason to rotate
that much and show it to me but at default he shouldn't be rotating.
""", 'German Suplex tired orientation + spin (owner)')

tree = [{'path':rp,'mode':'100644','type':'blob','sha':blob(open(files[rp],'rb').read(),rp)}
        for rp in sorted(files)]
tree.append({'path':'AGENT_COMMS.md','mode':'100644','type':'blob','sha':blob(comms,'AGENT_COMMS.md')})
tree.append({'path':'docs/VERBATIM_LOG_2026-12-18.md','mode':'100644','type':'blob',
             'sha':blob(verbatim,'VERBATIM_LOG_2026-12-18.md')})
st, nt = api('POST', f'/repos/{REPO}/git/trees', {'base_tree':base_tree,'tree':tree}); assert st==201
msg = ('Dec 18 late: German Suplex tired orientation lock (default 0.59deg, '
       'stays perpendicular) + coded spin variants 45/90/180/360 exact, '
       'SPIN_ORIENTATION_GATE standard, Rocket Kick same system')
st, commit = api('POST', f'/repos/{REPO}/git/commits',
                 {'message':msg,'tree':nt['sha'],'parents':[base_sha]}); assert st==201
st, upd = api('PATCH', f'/repos/{REPO}/git/refs/heads/main',
              {'sha':commit['sha'],'force':False}); assert st==200
print('commit', commit['sha'])
st, ref2 = api('GET', f'/repos/{REPO}/git/ref/heads/main')
assert ref2['object']['sha'] == commit['sha']
expected = {t['path']:t['sha'] for t in tree}
st, listing = api('GET', f'/repos/{REPO}/contents/docs/dec18/german-spin?ref=main')
for item in listing:
    assert expected[item['path']] == item['sha'], item['path']
    print('verified', item['path'], item['size'])
json.dump({'base':base_sha,'commit':commit['sha'],'files':sorted(expected)},
          open(S+'/landing_result.json','w'), indent=1)
print('LANDED VERIFIED', commit['sha'])
