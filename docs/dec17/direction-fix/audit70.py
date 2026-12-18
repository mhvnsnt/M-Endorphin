import json,glob,os,math
ROOT=os.path.expanduser('~/workspace/m-endorphin-batch/playable3d')
reg={}
for fp in sorted(glob.glob(ROOT+'/guides*.js')):
 s=open(fp).read(); s=s[s.index('={')+1:s.rindex('}')+1]
 try: reg.update(json.loads(s))
 except Exception as e: print('skip',fp,e)
print('guides',len(reg))
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def norm(a):
 l=math.hypot(*a) or 1e-9; return [x/l for x in a]
def facing(p): # true anatomical facing: cross(side L-R, up)?? verify: attacker facing +x, hipL z=-0.1 hipR z=+0.1 side=(0,0,-0.2) up=(0,1,0) cross(side,up)=(0.2,0,0)=+x correct
 return norm(cross(sub(p['hipL'],p['hipR']),sub(p['chest'],p['pelvis'])))
def xz(a): 
 l=math.hypot(a[0],a[2]) or 1e-9; return (a[0]/l,a[2]/l)
def dot2(a,b): return a[0]*b[0]+a[1]*b[1]
clean=json.load(open(os.path.expanduser('~/workspace/m-endorphin-clean-reel-dec17/full_clean.json')))
rows=[]
for fam,name,key,dur,spd,contact in clean:
 g=reg.get(key)
 if not g or not g['frames'][0].get('d'): rows.append(dict(name=name,key=key,missing=True)); continue
 fr=g['frames']
 f0,fe=fr[0],fr[-1]
 fa0=xz(facing(f0['a'])); rel0=xz(sub(f0['d']['pelvis'],f0['a']['pelvis']))
 fae=xz(facing(fe['a'])); rele_vec=sub(fe['d']['pelvis'],fe['a']['pelvis']); rele=xz(rele_vec)
 # lift = defender pelvis max y frame
 li=max(range(len(fr)),key=lambda i:fr[i]['d']['pelvis'][1])
 fl=fr[li]; fal=xz(facing(fl['a']))
 throw=sub(fe['d']['pelvis'],fl['d']['pelvis']); throw_xz=xz(throw) if math.hypot(throw[0],throw[2])>0.05 else (0,0)
 sep_lift=math.hypot(fl['d']['pelvis'][0]-fl['a']['pelvis'][0],fl['d']['pelvis'][2]-fl['a']['pelvis'][2])
 # defender path clearance to attacker pelvis (xz) after lift
 clear=min(math.hypot(fr[i]['d']['pelvis'][0]-fr[i]['a']['pelvis'][0],fr[i]['d']['pelvis'][2]-fr[i]['a']['pelvis'][2]) for i in range(li,len(fr)))
 # facing continuity max step deg (xz, only when facing xz magnitude decent)
 steps=[]
 prev=None
 for f in fr:
  fv=facing(f['a'])
  if math.hypot(fv[0],fv[2])<0.3: continue
  cur=xz(fv)
  if prev: steps.append(math.degrees(math.acos(max(-1,min(1,dot2(prev,cur))))))
  prev=cur
 rows.append(dict(name=name,key=key,fam=fam,align=g.get('alignment_mode'),
   corr=(g.get('gate') or {}).get('correction_applied') or ('defender_rot180_own_pelvis' if 'defender_rot180' in str(g.get('label')) else 'identity' if 'identity' in str(g.get('label')) else None),
   startFaceDot=round(dot2(fa0,rel0),2), endRelDot=round(dot2(fae,rele),2),
   endSep=round(math.hypot(rele_vec[0],rele_vec[2]),2),
   liftY=round(fl['d']['pelvis'][1],2), liftSep=round(sep_lift,2),
   throwDotFaceLift=round(dot2(fal,throw_xz),2), throwDist=round(math.hypot(throw[0],throw[2]),2),
   clearAfterLift=round(clear,2), maxFaceStep=round(max(steps) if steps else 0,1)))
json.dump(rows,open(os.path.expanduser('~/workspace/m-endorphin-direction-fix-dec17/audit70.json'),'w'),indent=1)
for r in rows: print(r)
from collections import Counter
print('endRelDot>0.2 front',sum(1 for r in rows if r.get('endRelDot',0)>0.2),
      'side',sum(1 for r in rows if -0.2<=r.get('endRelDot',0)<=0.2),
      'behind<-0.2',sum(1 for r in rows if r.get('endRelDot',0)<-0.2))
print('throwDot>0.2',sum(1 for r in rows if r.get('throwDotFaceLift',0)>0.2),'throwDot<-0.2',sum(1 for r in rows if r.get('throwDotFaceLift',0)<-0.2))
print(Counter((r.get('align'),r.get('corr')) for r in rows))
