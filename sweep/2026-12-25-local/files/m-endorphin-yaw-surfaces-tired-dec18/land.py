#!/usr/bin/env python3
import base64, hashlib, json, os, subprocess, urllib.request, urllib.error
H = os.path.expanduser('~'); REPO = 'mhvnsnt/M-Endorphin'
token = subprocess.check_output(['gh','auth','token'], text=True).strip()
def api(method, path, data=None):
    req = urllib.request.Request('https://api.github.com'+path,
        data=json.dumps(data).encode() if data is not None else None, method=method,
        headers={'Authorization': f'Bearer {token}', 'Accept':'application/vnd.github+json',
                 'User-Agent':'m-endorphin-yaw-surfaces', 'Content-Type':'application/json'})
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
S = H+'/workspace/m-endorphin-yaw-surfaces-tired-dec18'
files = {}
for n in ['AUDIT.md','RESEARCH.md','SURFACES_INVENTORY.md','YAW_SURFACE_GATE.md',
          'yaw_physics.py','build_beats.py','render_reel.py','render_source_tired.py',
          'extract_source_tired.py','gate_results.json','beats.json','source_tired.json',
          'tired_census_by_family.json','audio_events.json','contact-sheet.jpg',
          'source-tired-contact.jpg','m-endorphin-yaw-surfaces-tired.mp4',
          'm-endorphin-source-tired.mp4']:
    files['docs/dec18/yaw-surfaces-tired/'+n] = f'{S}/{n}'
files['docs/YAW_SURFACE_GATE.md'] = S+'/YAW_SURFACE_GATE.md'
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
### Dec 18 late: yaw-from-impulse + surfaces + tired/velocity (docs/dec18/yaw-surfaces-tired/)
Owner 21:10 Rocket Kick spin yawed wrong direction; 21:12 surfaces/friction/
sound; 21:15 tired+velocity all families; 21:18 source tired lay-outs.
Root cause: spin direction was labelled +phi; measured foot geometry gives
L_y>0 => delta_phi negative. System yaw_physics.py: delta_L=r x J, sign gate,
trigger thresholds (no random spin), 360 only extreme inputs (355deg predicted
140kg/7.8m/s), surfaces mat/apron/floor/concrete/post/ropes/table/steps
(labelled estimates, no 2K values held), contact-impulse sound triggers +
footstep plants, synthesized surface audio in reel. Tired census 222 both-down
/132 gate-pass/14 full lay-out; created candidates 227. Source-tired reel
Slapjack/Corkscrew Axe Kick/Running Knee 6/Cave-In/Rolling Pin SOURCE.
Gate docs/YAW_SURFACE_GATE.md. All 12 beats PASS sign+magnitude+no-trigger.
""", 'yaw-from-impulse + surfaces')
verbatim = append_file('docs/VERBATIM_LOG_2026-12-18.md', """
## Dec 18, 2026 21:10-21:18 CST — yaw direction, surfaces, tired/velocity (owner, substance)
Rocket Kick spin yawed wrong direction: foot/angle he hit with should yaw
other way. Pull top industry/retail physics giving real reasons to yaw in
right direction: force, velocity, torque, speed, impact. 360 after German
suplex needs extreme velocity/torque; no reason = random = glitch not
feature. Same all yaw/rotation. Pull all surfaces/friction points from
2K26 files: mat, apron, floor, concrete, post metal, ropes, steps, table;
friction, zoning, impact sounds + timing, footstep sounds. Strikes/grapples/
dives/submissions all tired variations, deliveries, impacts, velocity
versions; moves that could be tired get tired, already-tired get diversity.
Rocket Kick tired really cool; dropkicks lay out instead of get up — pull
more source tired, show different moves, confirm ways 2K does tired.
""", 'yaw direction, surfaces, tired/velocity')
tree = [{'path':rp,'mode':'100644','type':'blob','sha':blob(open(files[rp],'rb').read(),rp)}
        for rp in sorted(files)]
tree.append({'path':'AGENT_COMMS.md','mode':'100644','type':'blob','sha':blob(comms,'AGENT_COMMS.md')})
tree.append({'path':'docs/VERBATIM_LOG_2026-12-18.md','mode':'100644','type':'blob',
             'sha':blob(verbatim,'VERBATIM_LOG_2026-12-18.md')})
st, nt = api('POST', f'/repos/{REPO}/git/trees', {'base_tree':base_tree,'tree':tree}); assert st==201
msg = ('Dec 18 late: yaw-from-impulse sign gate (Rocket Kick direction fixed), '
       'surface friction/sound system, tired census + source lay-outs, velocity variants')
st, commit = api('POST', f'/repos/{REPO}/git/commits',
                 {'message':msg,'tree':nt['sha'],'parents':[base_sha]}); assert st==201
st, upd = api('PATCH', f'/repos/{REPO}/git/refs/heads/main',
              {'sha':commit['sha'],'force':False}); assert st==200
print('commit', commit['sha'])
st, ref2 = api('GET', f'/repos/{REPO}/git/ref/heads/main')
assert ref2['object']['sha'] == commit['sha']
expected = {t['path']:t['sha'] for t in tree}
st, listing = api('GET', f'/repos/{REPO}/contents/docs/dec18/yaw-surfaces-tired?ref=main')
for item in listing:
    assert expected[item['path']] == item['sha'], item['path']
    print('verified', item['path'], item['size'])
json.dump({'base':base_sha,'commit':commit['sha'],'files':sorted(expected)},
          open(S+'/landing_result.json','w'), indent=1)
print('LANDED VERIFIED', commit['sha'])
