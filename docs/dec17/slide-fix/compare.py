import json,math
for lab,fp in [('before','/home/hatch/workspace/m-endorphin-exact-rebuild-dec17/frames/audit-0.json'),('after','/home/hatch/workspace/m-endorphin-slide-fix-dec17/frames/audit-0.json')]:
 d=json.load(open(fp)); print(lab)
 for b in d['beats'][1:]:
  r=[x for x in d['rows'] if x['beat']==b['i']]
  idx=[i for i,x in enumerate(r) if x['u']>0.3 and x['defPelvis'] and x['defPelvis'][1]<0.25]
  if idx:
   a=r[idx[0]]['defPelvis']; e=r[-1]['defPelvis']
   # last 1s slide
   a1=r[max(idx[0],len(r)-30)]['defPelvis']
   print(' ',b['label'],'post-land',round(math.hypot(e[0]-a[0],e[2]-a[2]),3),'last1s',round(math.hypot(e[0]-a1[0],e[2]-a1[2]),3),'offBmax',max(x['offB'] for x in r[idx[0]:]))
  else: print(' ',b['label'],'no down landing')
