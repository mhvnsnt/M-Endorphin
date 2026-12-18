#!/usr/bin/env python3
"""Regression audit: A origin / B own-axis-relative / C true source FK.
C = FK through source hierarchy: J_Root _root q+p, J_Hips _hipsLocal,
all track quats, universal rig; proto = rot180Y + y-offset (global rigid).
Source is gate: formulation chosen by joint error vs C only."""
import json,os,glob,zipfile,gzip,sys,math,collections
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-regression-dec17'
sys.path.insert(0,H+'/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
sys.path.insert(0,H+'/workspace/m-endorphin-batch/docs/phase4/anim-wave1/scripts')
import batch_pipeline as bp
from guide_lib import Rig,JOINT_MAP
JOINTS=bp.JOINTS;JI=bp.JI
CC=H+'/workspace/m-endorphin-exact-rebuild-dec17/clipcache/'
EC=OUT+'/exactcache/'
ZIPS={};FETCH={}
for zp in sorted(glob.glob(H+'/workspace/top-rope-anim26-*/anim26_*_base.zip'))+[H+'/workspace/top-rope-savi-batch1/anim26_20_roles.zip']:
    z=zipfile.ZipFile(zp)
    for n in z.namelist():
        if n.startswith('anim26/') and n.endswith('.json'): ZIPS[os.path.basename(n)[:-5]]=(zp,n)
for pat in ('workspace/m-endorphin-guideconv-dec17/fetch/*/assets/moves/2k26/clips-animit/*',
            'workspace/m-endorphin-exact-rebuild-dec17/fetch/*/assets/moves/2k26/clips-animit/*'):
    for fp in glob.glob(H+'/'+pat):
        if os.path.getsize(fp)>1000 and not fp.endswith('.tmp'): FETCH[os.path.basename(fp).split('.')[0]]=fp
_rig=None;_k26=None
def load(cid):
    global _k26
    if cid in ZIPS:
        zp,n=ZIPS[cid]
        with zipfile.ZipFile(zp) as z: return json.loads(z.read(n))
    b=open(FETCH[cid],'rb').read()
    raw=json.loads(gzip.decompress(b) if b[:2]==b'\x1f\x8b' else b)
    if _k26 is None:
        src=open(H+'/workspace/m-endorphin-batch/docs/phase4/anim-wave1/scripts/k26conv.py').read().replace(
            '/tmp/anim-wave1/clip-joint-hashes.json',H+'/workspace/top-rope-anim26-23/work/clip-joint-hashes.json')
        _k26=type(sys)('k26conv');exec(compile(src,'k26conv.py','exec'),_k26.__dict__)
        def dense(Q=None,P=None):
            n=len(Q) if Q is not None else len(P);d={'t':list(range(n))}
            if Q is not None:d['q']=np.round(np.asarray(Q,float)*1000).astype(int).ravel().tolist()
            if P is not None:d['p']=np.round(np.asarray(P,float)*10000).astype(int).ravel().tolist()
            return d
        _k26.track=dense
    return _k26.convert(raw,None)
def exact_poses(cid):
    cf=EC+cid+'.npz'
    if os.path.exists(cf): return np.load(cf)['poses'].astype(float)
    global _rig
    if _rig is None:_rig=Rig()
    clip=load(cid);F=clip['_retarget']['frames'];frames=np.arange(F,dtype=float)
    tr=clip['performers'][0]['tracks']
    needed={j['clip_track'] for j in _rig.joints}
    sampled={k:bp.sample_batched(tr[k],frames) for k in needed if k in tr}
    rq,rp=bp.sample_batched(clip['performers'][0]['_root'],frames)
    _,hl=bp.sample_batched(clip['performers'][0]['_hipsLocal'],frames)
    world={}
    for j in _rig.joints:
        lq=np.tile(np.asarray(j['local_q_xyzw'],float),(F,1));lt=np.tile(np.asarray(j['local_t'],float),(F,1))
        if j['name']=='J_Root': lq=bp.qmul_b(lq,rq);lt=rp.copy()
        elif j['name']=='J_Hips': lt=hl.copy()
        cq=sampled.get(j['clip_track'],(None,None))[0]
        if cq is not None and j['name']!='J_Root': lq=bp.qmul_b(lq,cq)
        if j['parent'] is None: wt,wq=lt,lq
        else:
            pt,pq=world[j['parent']];wt,wq=pt+bp.qrot_b(pq,lt),bp.qmul_b(pq,lq)
        world[j['name']]=(wt,wq)
    p2k=np.stack([world[JOINT_MAP[j]][0] for j in JOINTS],axis=1)
    proto=np.stack([p2k[...,2],p2k[...,1],-p2k[...,0]],axis=-1)
    C=np.stack([-proto[...,0],proto[...,1]+1.03597,-proto[...,2]],axis=-1).astype(np.float32)
    np.savez(cf,poses=C);return C.astype(float)
def rot(P,a,pivot=None):
    c=np.cos(a)[:,None];s=np.sin(a)[:,None];Q=P.copy()
    if pivot is not None:Q[...,[0,2]]-=pivot[:,None,[0,2]]
    x,z=Q[...,0].copy(),Q[...,2].copy();Q[...,0]=c*x+s*z;Q[...,2]=-s*x+c*z
    if pivot is not None:Q[...,[0,2]]+=pivot[:,None,[0,2]]
    return Q
def facing(P,f=0):
    side=P[f,JI['hipL']]-P[f,JI['hipR']];up=P[f,JI['chest']]-P[f,JI['pelvis']]
    v=np.cross(side,up);v[1]=0;n=np.linalg.norm(v);return v/n if n>1e-9 else np.zeros(3)
def metrics(A,B,CA,CB):
    d=np.linalg.norm(A[:,:,None,:]-B[:,None,:,:],axis=3);closest=d.min(axis=(1,2))
    err=np.linalg.norm(np.concatenate([A-CA,B-CB]),axis=2)
    rel=A[:,0]-B[:,0];ang=np.unwrap(np.arctan2(rel[:,2],rel[:,0]))
    to=B[0,0]-A[0,0];to[1]=0;nn=np.linalg.norm(to);to=to/nn if nn>1e-9 else to
    fa=float(np.degrees(np.arccos(np.clip(np.dot(facing(A),to),-1,1)))) if nn>1e-9 else None
    fd=float(np.degrees(np.arccos(np.clip(np.dot(facing(B),-to),-1,1)))) if nn>1e-9 else None
    return dict(joint_err_med_m=round(float(np.median(err)),3),joint_err_p90_m=round(float(np.percentile(err,90)),3),
        contact_median_m=round(float(np.median(closest)),3),contact_min_m=round(float(closest.min()),3),
        orbit_deg=round(float(np.degrees(np.abs(np.diff(ang)).sum()))),
        atk_path_m=round(float(np.linalg.norm(np.diff(A[:,0][:,[0,2]],axis=0),axis=1).sum()),2),
        face0=[round(fa,1) if fa is not None else None,round(fd,1) if fd is not None else None],
        sep0_m=round(float(nn),3))
def audit_one(r):
    try:
        CA,CB=exact_poses(r['a_clip']),exact_poses(r['d_clip'])
        A=np.load(CC+r['a_clip']+'.npz');B=np.load(CC+r['d_clip']+'.npz')
        PA,PB=A['poses'].astype(float),B['poses'].astype(float)
        n=min(len(PA),len(PB),len(CA),len(CB));PA,PB,CA,CB=PA[:n],PB[:n],CA[:n],CB[:n]
        ya,yb=np.unwrap(A['root_yaw'][:n]),np.unwrap(B['root_yaw'][:n])
        forms={
         'A_origin':(rot(PA,-ya),rot(PB,-yb)),
         'B_axis_rel':(rot(PA,-(ya-ya[0]),PA[:,0]),rot(PB,-(yb-yb[0]),PB[:,0])),
         'C_source_fk':(CA,CB),
         'G_axis_180_yaw':(rot(PA,np.pi-ya,PA[:,0]),rot(PB,np.pi-yb,PB[:,0]))}
        m={k:metrics(v[0],v[1],CA,CB) for k,v in forms.items()}
        # facing regression vs source face0
        for k in m:
            m[k]['face0_err_deg']=[round(abs(m[k]['face0'][i]-m['C_source_fk']['face0'][i]),1) if m[k]['face0'][i] is not None else None for i in (0,1)]
        win=min(m,key=lambda k:m[k]['joint_err_med_m'])
        return dict(key=r['key'],name=r['name'],frames=n,a_clip=r['a_clip'],d_clip=r['d_clip'],
                    a_source=r['a_source'],b_source=r['b_source'],metrics=m,winner=win,status='ok')
    except Exception as e:
        return dict(key=r['key'],name=r['name'],status='error',error=repr(e))
if __name__=='__main__':
    reg=json.load(open(H+'/workspace/m-endorphin-exact-rebuild-dec17/rebuild_registry.json'))
    r843=[r for r in reg if r.get('mode')=='exact_per_frame_root_yaw']
    print('auditing',len(r843),flush=True)
    with mp.Pool(6) as pool:
        results=pool.map(audit_one,r843,chunksize=8)
    json.dump(results,open(OUT+'/audit843.json','w'),indent=1)
    ok=[r for r in results if r['status']=='ok']
    print('ok',len(ok),'errors',len(results)-len(ok))
    print('wins',collections.Counter(r['winner'] for r in ok))
    for form in ['A_origin','B_axis_rel','C_source_fk','G_axis_180_yaw']:
        je=[r['metrics'][form]['joint_err_med_m'] for r in ok]
        cm=[r['metrics'][form]['contact_median_m'] for r in ok]
        fe=[max([x for x in r['metrics'][form]['face0_err_deg'] if x is not None] or [0]) for r in ok]
        print(form,'jointErr med-of-med',round(float(np.median(je)),3),'contact med-of-med',round(float(np.median(cm)),3),
              'face0err>30deg',sum(1 for x in fe if x>30),'face0err med',round(float(np.median(fe)),1))
    # A vs B head-to-head (excluding C)
    print('A beats B jointErr',sum(1 for r in ok if r['metrics']['A_origin']['joint_err_med_m']<r['metrics']['B_axis_rel']['joint_err_med_m']),
          'B beats A',sum(1 for r in ok if r['metrics']['B_axis_rel']['joint_err_med_m']<r['metrics']['A_origin']['joint_err_med_m']))
    print('B facing regression >30 vs source',sum(1 for r in ok if max(r['metrics']['B_axis_rel']['face0_err_deg'])>30),
          'A',sum(1 for r in ok if max(r['metrics']['A_origin']['face0_err_deg'])>30))
    for r in ok:
        if r['name'] in ('2K26 Oklahoma Stampede',"Hangman's Neckbreaker 4") and r['frames'] in (326,265):
            print(r['name'],r['frames'],json.dumps(r['metrics']))
