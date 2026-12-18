import numpy as np,math
for name,ac,dc in [('BodyBlow','6FFB9A917132509A','0F8F0E8AF1FC1429'),('Oklahoma','EB8323ADEB9FD0D4','F63EE7C8289D8327'),('SchoolBoy','6EDB81E19C22DB15','0D8FCDE9F14331E6')]:
 print('\n',name)
 for role,cid in [('atk',ac),('def',dc)]:
  d=np.load(f'/home/hatch/workspace/m-endorphin-exact-rebuild-dec17/clipcache/{cid}.npz')
  P=d['poses'].astype(float); yaw=d['root_yaw']
  a=-yaw;c=np.cos(a)[:,None];s=np.sin(a)[:,None]
  R=P.copy(); R[...,0]=c*P[...,0]+s*P[...,2]; R[...,2]=-s*P[...,0]+c*P[...,2]
  for lab,X in [('raw',P),('rot',R)]:
   print(role,lab,'pelvis f0',[round(x,2) for x in X[0,0]],'mid',[round(x,2) for x in X[len(X)//2,0]],'end',[round(x,2) for x in X[-1,0]])
  print(role,'yaw deg f0/mid/end',[round(math.degrees(yaw[i])) for i in [0,len(yaw)//2,-1]])
