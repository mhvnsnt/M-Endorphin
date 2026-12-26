import base64,json,os,subprocess
H=os.path.expanduser('~');REPO='mhvnsnt/M-Endorphin';L=H+'/workspace/m-endorphin-lane4-dec18'
def gh(m,p,payload=None):
 cmd=['gh','api','-X',m,p];inp=None
 if payload is not None: cmd+=['--input','-'];inp=json.dumps(payload).encode()
 r=subprocess.run(cmd,input=inp,capture_output=True)
 if r.returncode: raise SystemExit(r.stderr.decode()[:600])
 return json.loads(r.stdout)
main=gh('GET',f'repos/{REPO}/commits/main');base,tree0=main['sha'],main['commit']['tree']['sha']
print('base',base)
files=['AUDIT.md','rebuild_guides.py','render_reel.py','orbit_check.py','rebuild_summary.json','reel_metrics.json','contact-sheet.jpg','m-endorphin-lane4-placement-tired.mp4']
tree=[]
for fn in files:
 data=open(f'{L}/{fn}','rb').read()
 sha=gh('POST',f'repos/{REPO}/git/blobs',{'content':base64.b64encode(data).decode(),'encoding':'base64'})['sha']
 tree.append({'path':f'docs/dec18/lane4/{fn}','mode':'100644','type':'blob','sha':sha});print(fn,len(data),sha[:10],flush=True)
# AGENT_COMMS append lane4 note if absent
cur=gh('GET',f'repos/{REPO}/contents/AGENT_COMMS.md');text=base64.b64decode(cur['content']).decode()
if 'Lane 4 proof' not in text:
 text=text.rstrip()+'\n\n### Lane 4 proof (docs/dec18/lane4/)\nPlacement-fix reel m-endorphin-lane4-placement-tired.mp4 69.9s (Famouser/Razor/F-5/Chop old pelvis FAIL -> PASS, Pedigree 3, SCM2 tired both-down, Corkscrew fresh vs tired), AUDIT.md gate counts before/after (1717/754 -> 2113 pass same-threshold, evidence 2336/2479, 143 quarantined), reselection 89 verified / 3 rejected, SCM pin-orbit measured (orbiting variants gate-fail coincident-start, quarantined). Eye-check defects: Famouser/Razor a/d label swap, F-5 starts mid-carry.\n'
 sha=gh('POST',f'repos/{REPO}/git/blobs',{'content':base64.b64encode(text.encode()).decode(),'encoding':'base64'})['sha']
 tree.append({'path':'AGENT_COMMS.md','mode':'100644','type':'blob','sha':sha})
nt=gh('POST',f'repos/{REPO}/git/trees',{'base_tree':tree0,'tree':tree})
c=gh('POST',f'repos/{REPO}/git/commits',{'message':'Lane4: placement-fix + tired proof reel, audit, orbit gate measurement','tree':nt['sha'],'parents':[base]})
now=gh('GET',f'repos/{REPO}/commits/main')['sha']
if now!=base: raise SystemExit(f'main moved {base}->{now}, commit {c["sha"]} not pushed')
gh('PATCH',f'repos/{REPO}/git/refs/heads/main',{'sha':c['sha'],'force':False})
print('LANDED',c['sha'])
json.dump({'base':base,'commit':c['sha']},open(L+'/landing.json','w'))
