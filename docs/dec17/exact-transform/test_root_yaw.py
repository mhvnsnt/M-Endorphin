import json,math,copy,os,zipfile,statistics
g=json.load(open(os.path.expanduser('~/workspace/m-endorphin-phase4/anim-wave1/guides/guide_grapple_throw_motion50024_scoop-slam-7_276f_D97DBDBF-CEC1F9A5.json')))
# root yaw tracks
def root_yaw(cid):
    zpath=os.path.expanduser('~/workspace/top-rope-anim26-22/anim26_22_base.zip')
    with zipfile.ZipFile(zpath) as z:
        c=json.loads(z.read(f'anim26/{cid}.json'))
    r=c['performers'][0]['_root']
    out=[]
    for i,t in enumerate(r['t']):
        q=[x/1000 for x in r['q'][i*4:i*4+4]]
        out.append((t,2*math.atan2(q[1],q[3])))
    return out
YA=root_yaw('D97DBDBFEEF55D37'); YD=root_yaw('CEC1F9A5B1F7AAE4')
def yaw_at(track,frame):
    # nearest / interp with unwrap
    if frame<=track[0][0]: return track[0][1]
    for (t0,y0),(t1,y1) in zip(track,track[1:]):
        if t0<=frame<=t1:
            while y1-y0>math.pi: y1-=2*math.pi
            while y1-y0<-math.pi: y1+=2*math.pi
            return y0+(y1-y0)*(frame-t0)/max(1,t1-t0)
    return track[-1][1]
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def norm(v):
    n=math.sqrt(sum(x*x for x in v)); return [x/n for x in v] if n>1e-9 else None
def facing(p): return norm(cross(sub(p['hipL'],p['hipR']),[0,1,0]))
def ang(u,v):
    u=norm([u[0],0,u[2]]); v=norm([v[0],0,v[2]])
    d=max(-1,min(1,sum(u[i]*v[i] for i in range(3))))
    return round(math.degrees(math.acos(d)),1)
def rotY(p,piv,a):
    c,s=math.cos(a),math.sin(a); x,z=p[0]-piv[0],p[2]-piv[2]
    return [piv[0]+c*x+s*z,p[1],piv[2]-s*x+c*z]
for sa,sd in [(0,0),(1,1),(-1,-1),(1,0),(0,1),(-1,0),(0,-1)]:
    fr=copy.deepcopy(g['frames'])
    for f in fr:
        frame=f['t']*60
        if sa:
            piv=f['a']['pelvis']; a=sa*yaw_at(YA,frame)
            f['a']={j:rotY(p,piv,a) for j,p in f['a'].items()}
        if sd:
            piv=f['d']['pelvis']; a=sd*yaw_at(YD,frame)
            f['d']={j:rotY(p,piv,a) for j,p in f['d'].items()}
    cds=[]; 
    for f in fr:
        cds.append(min(math.dist(f['a'][j],f['d'][k]) for j in f['a'] for k in f['d']))
    f0=fr[0]; to=sub(f0['d']['pelvis'],f0['a']['pelvis'])
    # contact phase until defender down
    print(f"signA={sa} signD={sd} face0 A->D {ang(facing(f0['a']),to)} D->A {ang(facing(f0['d']),[-x for x in to])} "
          f"closest median {statistics.median(cds):.3f} max {max(cds):.3f} frame20closest {cds[20]:.3f} frame30 {cds[30]:.3f}")
