import json,math,os,sys,statistics
sys.path.insert(0,os.path.expanduser('~/workspace/m-endorphin-batch/docs/phase4/anim-wave1/scripts'))
from guide_lib import Rig,pose_at,to_proto,sample_track
rig=Rig()
def load(cid):
    return json.load(open(os.path.expanduser(f'~/workspace/m-endorphin-phase3/real-spear/converted/{cid}.json')))
def root_yaw(clip,frame):
    r=clip['performers'][0]['_root']
    qs,_=sample_track({'_root':r},frame) if False else (None,None)
    # manual interp
    t=r['t']
    import bisect
    i=min(max(bisect.bisect_right(t,frame)-1,0),len(t)-1)
    q=[x/1000 for x in r['q'][i*4:i*4+4]]
    return 2*math.atan2(q[1],q[3])
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def norm(v):
    n=math.sqrt(sum(x*x for x in v)); return [x/n for x in v]
def facing(p): return norm(cross(sub(p['hipL'],p['hipR']),[0,1,0]))
def ang(u,v):
    if math.hypot(v[0],v[2])<1e-6: return None
    u=norm([u[0],0,u[2]]); v=norm([v[0],0,v[2]])
    d=max(-1,min(1,sum(u[i]*v[i] for i in range(3))))
    return round(math.degrees(math.acos(d)),1)
def rotY(p,a):
    c,s=math.cos(a),math.sin(a)
    return [c*p[0]+s*p[2],p[1],-s*p[0]+c*p[2]]
A=load('9136324C8228224D'); B=load('457A6A6449AEB78E')
n=A['_retarget']['frames']
for label,sign in [('as-is local',0),('root yaw origin -1',-1),('root yaw origin +1',1)]:
    cds=[]; face0=None; sep0=None
    for f in range(0,n,4):
        pa,_=pose_at(rig,A,f); pb,_=pose_at(rig,B,f)
        Apose={j:to_proto(pa[j]) for j in pa}; Bpose={j:to_proto(pb[j]) for j in pb}
        if sign:
            Apose={j:rotY(p,sign*root_yaw(A,f)) for j,p in Apose.items()}
            Bpose={j:rotY(p,sign*root_yaw(B,f)) for j,p in Bpose.items()}
        if face0 is None:
            to=sub(Bpose['pelvis'],Apose['pelvis'])
            face0=(ang(facing(Apose),to),ang(facing(Bpose),[-x for x in to]))
            sep0=round(math.dist(Apose['pelvis'],Bpose['pelvis']),3)
        cds.append(min(math.dist(Apose[j],Bpose[k]) for j in Apose for k in Bpose))
    print(label,'face0',face0,'sep0',sep0,'closest med',round(statistics.median(cds),3),'min',round(min(cds),3))
g=json.load(open(os.path.expanduser('~/workspace/m-endorphin-phase3/real-spear/guide_spear-4_motion42596.json')))
print('guide meta',{k:v for k,v in g.items() if k!='frames'})
