#!/usr/bin/env python3
import base64,hashlib,json,os,subprocess
H=os.path.expanduser('~'); REPO='mhvnsnt/M-Endorphin'
def api(method,path,data=None):
    cmd=['gh','api','-X',method,path]
    inp=None
    if data is not None:
        cmd+=['--input','-']; inp=json.dumps(data).encode()
    r=subprocess.run(cmd,input=inp,capture_output=True)
    if r.returncode: raise SystemExit(f"{method} {path}: {r.stderr.decode()[:400]}")
    return json.loads(r.stdout) if r.stdout.strip() else {}
def sha1(d): return hashlib.sha1(b'blob %d\0'%len(d)+d).hexdigest()
files={
 'docs/SETUP_GATE.md':H+'/workspace/m-endorphin-midair-setup-dec18/SETUP_GATE.md',
 'docs/dec18/midair-setup/AUDIT.md':H+'/workspace/m-endorphin-midair-setup-dec18/AUDIT.md',
 'docs/dec18/midair-setup/render_reel.py':H+'/workspace/m-endorphin-midair-setup-dec18/render_reel.py',
 'docs/dec18/midair-setup/build_corrected.py':H+'/workspace/m-endorphin-midair-setup-dec18/build_corrected.py',
 'docs/dec18/midair-setup/corrected36_report.json':H+'/workspace/m-endorphin-midair-setup-dec18/corrected36_report.json',
 'docs/dec18/midair-setup/guides_setup_corrected36.js':H+'/workspace/m-endorphin-midair-setup-dec18/guides_setup_corrected36.js',
 'docs/dec18/midair-setup/contact-sheet.jpg':H+'/workspace/m-endorphin-midair-setup-dec18/contact-sheet.jpg',
 'docs/dec18/midair-setup/m-endorphin-midair-yaw-dropkick-setup.mp4':H+'/workspace/m-endorphin-midair-setup-dec18/m-endorphin-midair-yaw-dropkick-setup.mp4',
 'docs/dec18/midair-yaw/RESEARCH.md':H+'/workspace/m-endorphin-midair-yaw-dec18/RESEARCH.md',
 'docs/dec18/midair-yaw/build_midair.py':H+'/workspace/m-endorphin-midair-yaw-dec18/build_midair.py',
 'docs/dec18/midair-yaw/beats.json':H+'/workspace/m-endorphin-midair-yaw-dec18/beats.json',
 'docs/dec18/midair-yaw/beats.npz':H+'/workspace/m-endorphin-midair-yaw-dec18/beats.npz',
 'docs/dec18/midair-yaw/gate_results.json':H+'/workspace/m-endorphin-midair-yaw-dec18/gate_results.json',
 'docs/dec18/setup-audit/AUDIT.md':H+'/workspace/m-endorphin-setup-audit-dec18/AUDIT.md',
 'docs/dec18/setup-audit/setup_audit.py':H+'/workspace/m-endorphin-setup-audit-dec18/setup_audit.py',
 'docs/dec18/setup-audit/classify_setup.py':H+'/workspace/m-endorphin-setup-audit-dec18/classify_setup.py',
 'docs/dec18/setup-audit/setup_audit.json':H+'/workspace/m-endorphin-setup-audit-dec18/setup_audit.json',
 'docs/dec18/setup-audit/setup_audit.csv':H+'/workspace/m-endorphin-setup-audit-dec18/setup_audit.csv',
}
for rp,lp in files.items(): assert os.path.exists(lp),lp
# appends
appends={}
for rp,add in [('AGENT_COMMS.md',None),('docs/VERBATIM_LOG_2026-12-18.md',H+'/workspace/m-endorphin-midair-setup-dec18/VERBATIM_ADDITION.md')]:
    cur=api('GET',f'repos/{REPO}/contents/{rp}?ref=main')
    content=base64.b64decode(cur['content'])
    if rp=='AGENT_COMMS.md':
        entry=("\n## Dec 18 22:56 midair yaw + Dropkick 11 setup audit\n"
        "Yaw begins at impact, 87-90% airborne before landing (Dropkick -33.9deg air / -37.9 total, "
        "Rocket -56.4 air / -64.9 total, centred no-trigger). Setup audit 1450 paired: CLEAN 1386, "
        "BROKEN_FIXABLE 36 fixed per-entry (guides_setup_corrected36.js, 35/36 gate pass, Triple Hip "
        "Attack contact 0.350 borderline), UNRESOLVED 28 quarantined. Dropkick 11 recorded placement "
        "clean sep0=1.373 untouched; old raw part8 guide was the defect. Gate docs/SETUP_GATE.md. "
        "Video docs/dec18/midair-setup/m-endorphin-midair-yaw-dropkick-setup.mp4 43.6s.\n").encode()
        if b'Dec 18 22:56 midair yaw' in content: raise SystemExit('already landed')
        appends[rp]=content.rstrip(b'\n')+b'\n'+entry
    else:
        addb=open(add,'rb').read()
        if b'22:56 CST' in content: raise SystemExit('verbatim already')
        appends[rp]=content.rstrip(b'\n')+b'\n'+addb
ref=api('GET',f'repos/{REPO}/git/ref/heads/main'); base=ref['object']['sha']
commit=api('GET',f'repos/{REPO}/git/commits/{base}'); base_tree=commit['tree']['sha']
print('base',base)
tree=[]
allf=dict(files)
for rp in sorted(allf):
    data=open(allf[rp],'rb').read()
    d=api('POST',f'repos/{REPO}/git/blobs',{'content':base64.b64encode(data).decode(),'encoding':'base64'})
    assert d['sha']==sha1(data),rp
    tree.append({'path':rp,'mode':'100644','type':'blob','sha':d['sha']}); print('blob',rp,len(data),flush=True)
for rp,data in appends.items():
    d=api('POST',f'repos/{REPO}/git/blobs',{'content':base64.b64encode(data).decode(),'encoding':'base64'})
    assert d['sha']==sha1(data),rp
    tree.append({'path':rp,'mode':'100644','type':'blob','sha':d['sha']}); print('blob',rp,len(data),flush=True)
new_tree=api('POST',f'repos/{REPO}/git/trees',{'base_tree':base_tree,'tree':tree})
new_commit=api('POST',f'repos/{REPO}/git/commits',{'message':'Midair yaw from impact + Dropkick 11 setup audit: 1386 clean, 36 fixed per-entry, 28 quarantined, SETUP_GATE','tree':new_tree['sha'],'parents':[base]})
api('PATCH',f'repos/{REPO}/git/refs/heads/main',{'sha':new_commit['sha'],'force':False})
print('COMMIT',new_commit['sha'])
# verify
ref2=api('GET',f'repos/{REPO}/git/ref/heads/main'); print('HEAD',ref2['object']['sha'])
assert ref2['object']['sha']==new_commit['sha']
json.dump({'base':base,'commit':new_commit['sha'],'files':sorted(list(files)+list(appends))},
          open(H+'/workspace/m-endorphin-midair-setup-dec18/landing_result.json','w'),indent=1)
