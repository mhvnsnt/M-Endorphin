import numpy as np,math
JOINTS=['pelvis','chest','head','shL','elL','haL','shR','elR','haR','hipL','kneeL','footL','hipR','kneeR','footR']
for name,cid in [('BodyBlow def','0F8F0E8AF1FC1429'),('Oklahoma def','F63EE7C8289D8327'),('SchoolBoy def','0D8FCDE9F14331E6')]:
 d=np.load(f'/home/hatch/workspace/m-endorphin-exact-rebuild-dec17/clipcache/{cid}.npz')
 P=d['poses'].astype(float); yaw=d['root_yaw']
 a=-yaw;c=np.cos(a)[:,None];s=np.sin(a)[:,None]
 R=P.copy(); R[...,0]=c*P[...,0]+s*P[...,2]; R[...,2]=-s*P[...,0]+c*P[...,2]
 pel=P[:,0,1]; idx=[i for i in range(30,len(P)) if pel[i]<0.25]; i0=idx[0]
 print('\n',name,'land f',i0,'yaw land->end deg',round(math.degrees(yaw[i0]),1),round(math.degrees(yaw[-1]),1))
 for lab,X in [('raw world',P),('rootyaw-rot',R)]:
  cent=X.mean(axis=1)
  print(lab,'centroid slide',round(math.hypot(*(cent[-1,[0,2]]-cent[i0,[0,2]])),3),
        'pelvis',round(math.hypot(*(X[-1,0,[0,2]]-X[i0,0,[0,2]])),3),
        'head',round(math.hypot(*(X[-1,2,[0,2]]-X[i0,2,[0,2]])),3),
        'footL',round(math.hypot(*(X[-1,11,[0,2]]-X[i0,11,[0,2]])),3),
        'footR',round(math.hypot(*(X[-1,14,[0,2]]-X[i0,14,[0,2]])),3))
  # lowest joints contact patch centroid
  def patch(f):
   ys=X[f,:,1]; sel=ys<ys.min()+0.15; return X[f,sel][:,[0,2]].mean(axis=0)
  print('  contact-patch slide',round(math.hypot(*(patch(-1)-patch(i0))),3))
