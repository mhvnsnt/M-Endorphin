import json,numpy as np,math,os
reg=json.load(open('/home/hatch/workspace/m-endorphin-exact-rebuild-dec17/rebuild_registry.json'))
JOINTS=['pelvis','chest','head','shL','elL','haL','shR','elR','haR','hipL','kneeL','footL','hipR','kneeR','footR']
# verify joint order from bp
import sys; sys.path.insert(0,'/home/hatch/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
try:
 import batch_pipeline as bp; print('JOINTS',bp.JOINTS)
except Exception as e: print('bp err',e)
for name in ['Body Blow & Uppercut','2K26 Oklahoma Stampede','School Boy 1']:
 r=[x for x in reg if x['name']==name][0]
 print('\n',name,r['a_clip'],r['d_clip'],r.get('mode'))
 for role,cid in [('atk',r['a_clip']),('def',r['d_clip'])]:
  cf=f"/home/hatch/workspace/m-endorphin-exact-rebuild-dec17/clipcache/{cid}.npz"
  print(role,cid,os.path.exists(cf))
  if not os.path.exists(cf): continue
  d=np.load(cf); P=d['poses']; print(' poses',P.shape,'has_root',bool(d['has_root']),'has_opp',bool(d['has_opp']),'source',str(d['source']))
  pel=P[:,0,:]
  if bool(d['has_root']):
   yaw=d['root_yaw']; print(' root_yaw deg start/mid/end',*[round(math.degrees(yaw[i]),1) for i in [0,len(yaw)//2,-1]],'range',round(math.degrees(yaw.max()-yaw.min()),1))
   a=-yaw;c=np.cos(a);s=np.sin(a)
   rx=c*pel[:,0]+s*pel[:,2]; rz=-s*pel[:,0]+c*pel[:,2]
  else:
   rx,rz=pel[:,0],pel[:,2]
  # landing: first frame pelvisY<0.25 after t>0.5s (frame30)
  idx=[i for i in range(30,len(pel)) if pel[i,1]<0.25]
  if idx:
   i0=idx[0]
   for lab,X,Z in [('raw',pel[:,0],pel[:,2]),('rotyaw',rx,rz)]:
    dx=X[-1]-X[i0]; dz=Z[-1]-Z[i0]
    print(f"  {lab} land f{i0} t={i0/60:.2f} pelvis=({X[i0]:.2f},{pel[i0,1]:.2f},{Z[i0]:.2f}) end=({X[-1]:.2f},{pel[-1,1]:.2f},{Z[-1]:.2f}) slideXZ={math.hypot(dx,dz):.3f}m d=({dx:.2f},{dz:.2f})")
    # velocity in windows after landing
    for w in [(i0,min(i0+30,len(pel)-1)),(min(i0+30,len(pel)-1),len(pel)-1)]:
     if w[1]>w[0]: print(f"    f{w[0]}-{w[1]} vel={math.hypot(X[w[1]]-X[w[0]],Z[w[1]]-Z[w[0]])/((w[1]-w[0])/60):.2f} m/s")
