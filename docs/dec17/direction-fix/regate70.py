import json,glob,os,math
import numpy as np
ROOT=os.path.expanduser('~/workspace/m-endorphin-batch/playable3d')
reg={}
for fp in sorted(glob.glob(ROOT+'/guides*.js')):
 s=open(fp).read(); s=s[s.index('={')+1:s.rindex('}')+1]
 try: reg.update(json.loads(s))
 except Exception: pass
JOINTS=['pelvis','chest','head','shL','elL','haL','shR','elR','haR','hipL','kneeL','footL','hipR','kneeR','footR']
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def norm(a):
 l=math.hypot(*a) or 1e-9; return [x/l for x in a]
def facing(p): return norm(cross(sub(p['hipL'],p['hipR']),[0,1,0]))
def xz(a):
 l=math.hypot(a[0],a[2]) or 1e-9; return (a[0]/l,a[2]/l)
def metrics(fr):
 # contact phase: until defender first down after frame5
 down=next((i for i,f in enumerate(fr) if i>5 and f['d']['pelvis'][1]<0.4),len(fr)-1)
 ds=[]
 for f in fr[:down+1]:
  A=np.array([f['a'][j] for j in JOINTS]); D=np.array([f['d'][j] for j in JOINTS])
  ds.append(np.sqrt(((A[:,None,:]-D[None,:,:])**2).sum(-1)).min())
 fe=fr[-1]; fa=xz(facing(fe['a'])); rel=sub(fe['d']['pelvis'],fe['a']['pelvis']); rx=xz(rel)
 li=max(range(len(fr)),key=lambda i:fr[i]['d']['pelvis'][1])
 liftsep=math.hypot(fr[li]['d']['pelvis'][0]-fr[li]['a']['pelvis'][0],fr[li]['d']['pelvis'][2]-fr[li]['a']['pelvis'][2])
 return dict(contactMed=round(float(np.median(ds)),3),endRelDot=round(fa[0]*rx[0]+fa[1]*rx[1],2),
             endSep=round(math.hypot(rel[0],rel[2]),2),liftY=round(fr[li]['d']['pelvis'][1],2),liftSep=round(liftsep,2))
def toggle(fr):
 d0=fr[0]['d']['pelvis']; out=[]
 for f in fr:
  nf=dict(f); nf['d']={j:[2*d0[0]-f['d'][j][0],f['d'][j][1],2*d0[2]-f['d'][j][2]] for j in JOINTS}; out.append(nf)
 return out
clean=json.load(open(os.path.expanduser('~/workspace/m-endorphin-clean-reel-dec17/full_clean.json')))
rows=[]
for fam,name,key,dur,spd,contact in clean:
 g=reg[key]; fr=g['frames']
 m0=metrics(fr); m1=metrics(toggle(fr))
 # choose toggle only on clear contact improvement without wrecking landing direction
 choose = (m1['contactMed'] <= m0['contactMed']-0.03) and (m1['endRelDot'] >= m0['endRelDot']-0.3)
 rows.append(dict(name=name,key=key,align=g.get('alignment_mode'),before=m0,after=m1 if choose else m0,toggle=choose,toggleMetrics=m1))
 print(name,'TOGGLE' if choose else 'keep  ',m0,'->',m1 if choose else '')
def counts(k):
 return dict(front=sum(1 for r in rows if r[k]['endRelDot']>0.2),side=sum(1 for r in rows if -0.2<=r[k]['endRelDot']<=0.2),
             behind=sum(1 for r in rows if r[k]['endRelDot']<-0.2),
             contactMedAvg=round(sum(r[k]['contactMed'] for r in rows)/len(rows),3))
print('BEFORE',counts('before')); print('AFTER',counts('after'))
print('toggles',sum(r['toggle'] for r in rows),[r['name'] for r in rows if r['toggle']])
json.dump(rows,open(os.path.expanduser('~/workspace/m-endorphin-direction-fix-dec17/regate70.json'),'w'),indent=1)
