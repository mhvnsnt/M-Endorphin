import json,math,glob
for fp in sorted(glob.glob('/home/hatch/workspace/m-endorphin-exact-rebuild-dec17/frames/audit*.json')):
 d=json.load(open(fp)); print(fp,[(b.get('label'),b.get('defDisp')) for b in d['beats']])
 rows=d['rows']
 for bi in range(1,11):
  r=[x for x in rows if x['beat']==bi]
  if not r: continue
  # landing: defPelvis y<0.25 first after u>0.3
  idx=[i for i,x in enumerate(r) if x['u']>0.3 and x['defPelvis'] and x['defPelvis'][1]<0.25]
  if not idx: print(bi,'no landing'); continue
  i0=idx[0]; a=r[i0]['defPelvis']; b=r[-1]['defPelvis']
  print(bi,'land u',r[i0]['u'],'def',a,'end',b,'slideXZ',round(math.hypot(b[0]-a[0],b[2]-a[2]),3),'offB max post',max(x['offB'] for x in r[i0:]))
