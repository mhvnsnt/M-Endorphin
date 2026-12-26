#!/usr/bin/env python3
"""Land facing rebuild on M-Endorphin main: one batched git-plumbing
commit via gh api (fewest taps, no per-chunk connector approvals)."""
import base64,hashlib,json,os,subprocess,glob
H=os.path.expanduser('~'); REPO='mhvnsnt/M-Endorphin'
D=H+'/workspace/m-endorphin-facing-rebuild-dec19'
def api(method,path,data=None):
    cmd=['gh','api','-X',method,path]; inp=None
    if data is not None: cmd+=['--input','-']; inp=json.dumps(data).encode()
    r=subprocess.run(cmd,input=inp,capture_output=True)
    if r.returncode: raise SystemExit(f"{method} {path}: {r.stderr.decode()[:500]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}
def sha1(d): return hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()
files={}
for name in ['AUDIT_REBUILD_ALL1450.md','rebuild.py','build_guides.py','render_reel.py',
             'rebuild_results.json','gate_results.json','reel_picked.json',
             'contact-sheet.jpg','m-endorphin-facing-rebuilt.mp4']:
    files[f'docs/dec19/facing-rebuild/{name}']=f'{D}/{name}'
for p in sorted(glob.glob(D+'/guides_facing_rebuilt_part*.js')):
    files['docs/dec19/facing-rebuild/'+os.path.basename(p)]=p
for rp,lp in files.items(): assert os.path.exists(lp),lp
# appends: AGENT_COMMS + docs/FACING_GATE.md new counts
appends={}
cur=api('GET',f'repos/{REPO}/contents/AGENT_COMMS.md?ref=main')
content=base64.b64decode(cur['content'])
if b'facing rebuild all-1450' in content: raise SystemExit('already landed')
entry=("\n## Dec 19 facing rebuild all-1450 — per-entry formulation choice\n"
"Owner Dec 18 23:58 facing order, registry wave owed by 177790c done: all 1,450 paired "
"entries scored facing (both bodies vs raw source) + contact (named pair) + sell trajectory "
"together, file-given formulations only, no blanket switch, poses never edited. Recorded "
"pass 906/1,450 -> after 1,426 pass (906 recorded untouched + 520 rebuilt overlay "
"guides_facing_rebuilt_part1..8.js), 24 quarantined named with exact reasons "
"(no_contact 9, coincident 8, pelvis 2+2, facing 3). Defender face0>90 standing "
"306/1,003 -> 65/983 (63 source side/behind raw evidence, 2 quarantined); contact>0.35 "
"58 -> 9 quarantined; rebuilt contact median 0.054 -> 0.036 (blanket tradeoff resolved "
"per entry). Dropkick 11 rebuilt exactvec face0 [24.7,25.0] between 179.7=raw. "
"docs/dec19/facing-rebuild/ AUDIT_REBUILD_ALL1450.md + rebuild_results.json + proof video "
"m-endorphin-facing-rebuilt.mp4, gate-checked before/after beats.\n").encode()
appends['AGENT_COMMS.md']=content.rstrip(b'\n')+b'\n'+entry
cur=api('GET',f'repos/{REPO}/contents/docs/FACING_GATE.md?ref=main')
content=base64.b64decode(cur['content'])
if b'All-1450 rebuild counts' not in content:
    add=("\n## All-1450 rebuild counts (Dec 19, 2026)\n"
    "Per-entry formulation choice by facing+contact+trajectory together "
    "(docs/dec19/facing-rebuild/AUDIT_REBUILD_ALL1450.md): recorded pass 906/1,450 paired, "
    "after 1,426 pass (906 untouched + 520 rebuilt), 24 quarantined named. Defender "
    "face0>90 standing 306/1,003 -> 65/983, of which 63 carry raw_between<=120 source "
    "side/behind file evidence (source_behind label) and 2 are quarantined facing fails. "
    "Facing pass also requires between-facings deviation from raw source <=45deg and sell "
    "trajectory within 60deg of source. Quarantined entries never proof-shown as pass.\n").encode()
    appends['docs/FACING_GATE.md']=content.rstrip(b'\n')+b'\n'+add
ref=api('GET',f'repos/{REPO}/git/ref/heads/main'); base=ref['object']['sha']
commit=api('GET',f'repos/{REPO}/git/commits/{base}'); base_tree=commit['tree']['sha']
print('base',base,flush=True)
tree=[]
for rp in sorted(files):
    data=open(files[rp],'rb').read()
    d=api('POST',f'repos/{REPO}/git/blobs',{'content':base64.b64encode(data).decode(),'encoding':'base64'})
    assert d['sha']==sha1(data),rp
    tree.append({'path':rp,'mode':'100644','type':'blob','sha':d['sha']})
    print('blob',rp,len(data),flush=True)
for rp,data in appends.items():
    d=api('POST',f'repos/{REPO}/git/blobs',{'content':base64.b64encode(data).decode(),'encoding':'base64'})
    assert d['sha']==sha1(data),rp
    tree.append({'path':rp,'mode':'100644','type':'blob','sha':d['sha']})
    print('blob',rp,len(data),flush=True)
new_tree=api('POST',f'repos/{REPO}/git/trees',{'base_tree':base_tree,'tree':tree})
new_commit=api('POST',f'repos/{REPO}/git/commits',
  {'message':'Facing rebuild all-1450: per-entry formulation by facing+contact+trajectory, 906 untouched + 520 rebuilt, 24 quarantined named',
   'tree':new_tree['sha'],'parents':[base]})
api('PATCH',f'repos/{REPO}/git/refs/heads/main',{'sha':new_commit['sha'],'force':False})
print('COMMIT',new_commit['sha'])
ref2=api('GET',f'repos/{REPO}/git/ref/heads/main'); print('HEAD',ref2['object']['sha'])
assert ref2['object']['sha']==new_commit['sha']
json.dump({'base':base,'commit':new_commit['sha'],'files':sorted(list(files)+list(appends))},
          open(D+'/landing_result.json','w'),indent=1)
