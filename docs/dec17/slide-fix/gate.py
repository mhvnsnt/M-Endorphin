import json,math
s=open('/home/hatch/workspace/m-endorphin-exact-rebuild-dec17/guides_exact_rebuilt.js').read()
reg=json.loads(s[s.index('={')+1:s.rindex('}')+1])
rr=json.load(open('/home/hatch/workspace/m-endorphin-exact-rebuild-dec17/rebuild_registry.json'))
clean=[r for r in rr if r.get('clean')]
print('clean',len(clean))
def analyze(fr):
 # landing: first pelvisY<0.25 after frame where pelvisY was >0.6 (was up) ; settle: after landing, speed<0.2m/s sustained
 pel=[f['d']['pelvis'] for f in fr]; t=[f['t'] for f in fr]
 up=any(p[1]>0.6 for p in pel)
 idx=[i for i,p in enumerate(pel) if p[1]<0.25 and t[i]>0.3]
 if not up or not idx: return None
 i0=idx[0]
 slide=math.hypot(pel[-1][0]-pel[i0][0],pel[-1][2]-pel[i0][2])
 # settle index
 si=None
 for i in range(i0,len(pel)-1):
  dt=t[i+1]-t[i]
  if dt>0 and math.hypot(pel[i+1][0]-pel[i][0],pel[i+1][2]-pel[i][2])/dt<0.2:
   si=i; break
 post=math.hypot(pel[-1][0]-pel[si][0],pel[-1][2]-pel[si][2]) if si is not None else slide
 return slide,post,t[i0]
res=[]
for r in clean:
 g=reg.get(r['key'])
 if not g: continue
 a=analyze(g['frames'])
 if a: res.append((r['name'],)+a)
print('with landing',len(res))
for th in (0.1,0.2,0.3):
 print(f"post-landing slide <={th}m: {sum(1 for x in res if x[1]<=th)}/{len(res)}  post-settle <={th}: {sum(1 for x in res if x[2]<=th)}/{len(res)}")
res.sort(key=lambda x:-x[1])
print('worst post-landing:'); [print(' ',x[0],round(x[1],3),'post-settle',round(x[2],3)) for x in res[:10]]
json.dump(res,open('/home/hatch/workspace/m-endorphin-slide-fix-dec17/gate335.json','w'))
