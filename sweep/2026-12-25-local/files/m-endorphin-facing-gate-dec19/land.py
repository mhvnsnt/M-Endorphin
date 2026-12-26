#!/usr/bin/env python3
import base64,hashlib,json,os,subprocess
H=os.path.expanduser('~'); REPO='mhvnsnt/M-Endorphin'; D=H+'/workspace/m-endorphin-facing-gate-dec19'
def api(method,path,data=None):
    cmd=['gh','api','-X',method,path]; inp=None
    if data is not None: cmd+=['--input','-']; inp=json.dumps(data).encode()
    r=subprocess.run(cmd,input=inp,capture_output=True)
    if r.returncode: raise SystemExit(f"{method} {path}: {r.stderr.decode()[:400]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}
def sha1(d): return hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()
files={'docs/FACING_GATE.md':D+'/FACING_GATE.md',
 'docs/dec19/facing-gate/AUDIT.md':D+'/AUDIT.md',
 'docs/dec19/facing-gate/facing_gate.py':D+'/facing_gate.py',
 'docs/dec19/facing-gate/facing_audit.py':D+'/facing_audit.py',
 'docs/dec19/facing-gate/facing_audit.json':D+'/facing_audit.json',
 'docs/dec19/facing-gate/gate_results.json':D+'/gate_results.json',
 'docs/dec19/facing-gate/render_corrected.py':D+'/render_corrected.py',
 'docs/dec19/facing-gate/contact-sheet.jpg':D+'/contact-sheet.jpg',
 'docs/dec19/facing-gate/m-endorphin-facing-fixed.mp4':D+'/m-endorphin-facing-fixed.mp4'}
for rp,lp in files.items(): assert os.path.exists(lp),lp
appends={}
for rp in ['AGENT_COMMS.md','docs/VERBATIM_LOG_2026-12-18.md']:
    cur=api('GET',f'repos/{REPO}/contents/{rp}?ref=main')
    content=base64.b64decode(cur['content'])
    if rp=='AGENT_COMMS.md':
        if b'Dec 18 23:58 facing gate' in content: raise SystemExit('already landed')
        entry=("\n## Dec 18 23:58 facing gate — opponent facing corrected\n"
        "Owner: opponent facing wrong direction from source. Cause: J_Opponent yaw double-applied "
        "on exact-FK defender (Dropkick 11 face0 def 129.4deg, between 5.6 same-direction vs raw "
        "179.7 facing each other). Corrected translation-only exact-frame vector: face0 [24.7,25.0], "
        "defender falls away. Rocket beats were correct, untouched. Registry: recorded defender "
        "face0>90 in 306/1003 standing paired (J_Opponent yaw 249/422); corrected median 129.8->40.0deg "
        "on 596 J_Opponent entries, contact tradeoff named, per-entry choice next, no blanket switch. "
        "Permanent docs/FACING_GATE.md: pre-render facing check both bodies, FAIL blocks proof, "
        "facing never warn-only again. Video docs/dec19/facing-gate/m-endorphin-facing-fixed.mp4 43.4s.\n").encode()
        appends[rp]=content.rstrip(b'\n')+b'\n'+entry
    else:
        if b'23:58 CST' in content: raise SystemExit('verbatim already')
        appends[rp]=content.rstrip(b'\n')+b'\n'+open(D+'/VERBATIM_ADDITION.md','rb').read()
ref=api('GET',f'repos/{REPO}/git/ref/heads/main'); base=ref['object']['sha']
commit=api('GET',f'repos/{REPO}/git/commits/{base}'); base_tree=commit['tree']['sha']
print('base',base)
tree=[]
for rp in sorted(files):
    data=open(files[rp],'rb').read()
    d=api('POST',f'repos/{REPO}/git/blobs',{'content':base64.b64encode(data).decode(),'encoding':'base64'})
    assert d['sha']==sha1(data),rp
    tree.append({'path':rp,'mode':'100644','type':'blob','sha':d['sha']}); print('blob',rp,len(data),flush=True)
for rp,data in appends.items():
    d=api('POST',f'repos/{REPO}/git/blobs',{'content':base64.b64encode(data).decode(),'encoding':'base64'})
    assert d['sha']==sha1(data),rp
    tree.append({'path':rp,'mode':'100644','type':'blob','sha':d['sha']}); print('blob',rp,len(data),flush=True)
new_tree=api('POST',f'repos/{REPO}/git/trees',{'base_tree':base_tree,'tree':tree})
new_commit=api('POST',f'repos/{REPO}/git/commits',{'message':'Facing gate: opponent facing corrected from source (J_Opponent yaw double-applied), pre-render gate blocks facing-away proof','tree':new_tree['sha'],'parents':[base]})
api('PATCH',f'repos/{REPO}/git/refs/heads/main',{'sha':new_commit['sha'],'force':False})
print('COMMIT',new_commit['sha'])
ref2=api('GET',f'repos/{REPO}/git/ref/heads/main'); print('HEAD',ref2['object']['sha'])
assert ref2['object']['sha']==new_commit['sha']
json.dump({'base':base,'commit':new_commit['sha'],'files':sorted(list(files)+list(appends))},
          open(D+'/landing_result.json','w'),indent=1)
