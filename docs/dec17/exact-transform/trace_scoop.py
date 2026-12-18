import json,math,copy,os
g=json.load(open(os.path.expanduser('~/workspace/m-endorphin-phase4/anim-wave1/guides/guide_grapple_throw_motion50024_scoop-slam-7_276f_D97DBDBF-CEC1F9A5.json')))
print({k:v for k,v in g.items() if k!='frames'})
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def norm(v):
    n=math.sqrt(sum(x*x for x in v)); return [x/n for x in v] if n>1e-9 else None
def facing(p): return norm(cross(sub(p['hipL'],p['hipR']),[0,1,0]))
def ang(u,v):
    u=norm([u[0],0,u[2]]); v=norm([v[0],0,v[2]])
    d=max(-1,min(1,sum(u[i]*v[i] for i in range(3))))
    return round(math.degrees(math.acos(d)),1)
def report(fr,label):
    print(label)
    for i in [0,10,20,30,40,50,60,len(fr)-1]:
        f=fr[i]; to=sub(f['d']['pelvis'],f['a']['pelvis'])
        cd=min(math.dist(f['a'][j],f['d'][k]) for j in f['a'] for k in f['d'])
        print(i,round(f['t'],2),'aPel',[round(x,2) for x in f['a']['pelvis']],
              'dPel',[round(x,2) for x in f['d']['pelvis']],
              'faceA->D',ang(facing(f['a']),to),'faceD->A',ang(facing(f['d']),[-x for x in to]),
              'sep',round(math.dist(f['a']['pelvis'],f['d']['pelvis']),2),'closest',round(cd,3),
              'faceA',[round(x,2) for x in facing(f['a'])],'faceD',[round(x,2) for x in facing(f['d'])])
report(g['frames'],'AS IN GUIDE FILE')
fr=copy.deepcopy(g['frames']); piv=fr[0]['d']['pelvis']
for f in fr:
    for j,p in f['d'].items(): f['d'][j]=[2*piv[0]-p[0],p[1],2*piv[2]-p[2]]
report(fr,'D ROT180 OWN PELVIS (toggle)')
# also reflect A instead
fr=copy.deepcopy(g['frames']); piv=fr[0]['a']['pelvis']
for f in fr:
    for j,p in f['a'].items(): f['a'][j]=[2*piv[0]-p[0],p[1],2*piv[2]-p[2]]
report(fr,'A ROT180 OWN PELVIS')
