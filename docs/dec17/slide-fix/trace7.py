import numpy as np,math,json
JOINTS=['pelvis','chest','head','shL','elL','haL','shR','elR','haR','hipL','kneeL','footL','hipR','kneeR','footR']; JI={j:i for i,j in enumerate(JOINTS)}
def load(cid):
 d=np.load(f'/home/hatch/workspace/m-endorphin-exact-rebuild-dec17/clipcache/{cid}.npz')
 return d['poses'].astype(float), d['root_yaw']
def rot_origin(P,yaw):
 a=-yaw;c=np.cos(a)[:,None];s=np.sin(a)[:,None]; R=P.copy()
 R[...,0]=c*P[...,0]+s*P[...,2]; R[...,2]=-s*P[...,0]+c*P[...,2]; return R
def rot_pelvis(P,yaw):
 pel=P[:,[0],:].copy(); Q=P-pel; a=-yaw;c=np.cos(a)[:,None];s=np.sin(a)[:,None]; R=Q.copy()
 R[...,0]=c*Q[...,0]+s*Q[...,2]; R[...,2]=-s*Q[...,0]+c*Q[...,2]; return R+pel
def facing(pose):
 side=pose[JI['hipL']]-pose[JI['hipR']]; up=pose[JI['chest']]-pose[JI['pelvis']]
 f=np.cross(side,up); f[1]=0; n=np.linalg.norm(f); return f/n if n>1e-9 else f
def ang(u,v):
 v=np.array([v[0],0,v[2]],float); return round(float(np.degrees(np.arccos(np.clip(np.dot(u,v/np.linalg.norm(v)),-1,1)))),1)
def metrics(A,B):
 n=min(len(A),len(B)); A,B=A[:n],B[:n]
 d=np.linalg.norm(A[:,:,None,:]-B[:,None,:,:],axis=3); closest=d.min(axis=(1,2))
 sep=np.linalg.norm(A[:,0]-B[:,0],axis=1)
 to0=B[0,0]-A[0,0]
 idx=[i for i in range(30,n) if B[i,0,1]<0.25]
 slide=None
 if idx:
  i0=idx[0]; slide=round(float(np.linalg.norm(B[-1,0,[0,2]]-B[i0,0,[0,2]])),3)
 return dict(face0=[ang(facing(A[0]),to0),ang(facing(B[0]),-to0)],contact_med=round(float(np.median(closest)),3),contact_min=round(float(closest.min()),3),sep0=round(float(sep[0]),2),sep_end=round(float(sep[-1]),2),def_slide_postland=slide)
reg=json.load(open('/home/hatch/workspace/m-endorphin-exact-rebuild-dec17/rebuild_registry.json'))
for name in ['Body Blow & Uppercut','2K26 Oklahoma Stampede','School Boy 1','Facebuster 2',"Hangman's Neckbreaker 4"]:
 r=[x for x in reg if x['name']==name][0]
 A,ya=load(r['a_clip']); B,yb=load(r['d_clip'])
 print('\n',name)
 print(' raw        ',metrics(A,B))
 print(' rot-origin ',metrics(rot_origin(A,ya),rot_origin(B,yb)))
 print(' rot-pelvis ',metrics(rot_pelvis(A,ya),rot_pelvis(B,yb)))

print('\n--- sign variants ---')
def rot_origin_s(P,yaw,sign):
 a=sign*yaw;c=np.cos(a)[:,None];s=np.sin(a)[:,None]; R=P.copy()
 R[...,0]=c*P[...,0]+s*P[...,2]; R[...,2]=-s*P[...,0]+c*P[...,2]; return R
for name in ['Body Blow & Uppercut','2K26 Oklahoma Stampede','School Boy 1']:
 r=[x for x in reg if x['name']==name][0]
 A,ya=load(r['a_clip']); B,yb=load(r['d_clip'])
 for sa in (-1,1):
  for sb in (-1,1):
   print(name,'signs',sa,sb,metrics(rot_origin_s(A,ya,sa),rot_origin_s(B,yb,sb)))

print('\n--- constant frame0 yaw vs per-frame ---')
for name in ['Body Blow & Uppercut','2K26 Oklahoma Stampede','School Boy 1','Facebuster 2',"Hangman's Neckbreaker 4",'Leg Drop 5']:
 r=[x for x in reg if x['name']==name][0]
 A,ya=load(r['a_clip']); B,yb=load(r['d_clip'])
 print(name,'per-frame',metrics(rot_origin(A,ya),rot_origin(B,yb)))
 print(name,'const-f0 ',metrics(rot_origin(A,np.full_like(ya,ya[0])),rot_origin(B,np.full_like(yb,yb[0]))))
