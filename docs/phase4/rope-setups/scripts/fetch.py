import json,os,subprocess,hashlib
link=json.load(open('/home/hatch/workspace/top-rope-savi-batch1/move-clip-linkage.json'))
want={155:None,154:None,33008:['57C7E35029BF0012','A23D2B386122CEB1'],42565:None,50411:None,250:None}
out='/tmp/rope-setups/raw'; os.makedirs(out,exist_ok=True)
for mid,only in want.items():
 for c in link[str(mid)]['clips']:
  h=c['clip_id'][2:]
  if only and h not in only: continue
  p=os.path.join(out,h+'.json')
  if os.path.exists(p) and os.path.getsize(p)>1000: print('have',mid,h); continue
  r=subprocess.run(['gh','api',f'repos/mhvnsnt/Bannon/contents/assets/moves/2k26/clips-animit/{h}.json','-H','Accept: application/vnd.github.raw'],capture_output=True)
  print(mid,h,r.returncode,len(r.stdout),r.stderr[:200])
  if r.returncode==0 and len(r.stdout)>1000:
   open(p,'wb').write(r.stdout)
   d=json.loads(r.stdout); print('  keys',list(d.keys())[:8],str(d)[:300])
