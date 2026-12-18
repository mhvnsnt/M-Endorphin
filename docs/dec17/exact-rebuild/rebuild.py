#!/usr/bin/env python3
"""Exact paired rebuild of heuristic guides (owner Dec 17 13:31 CST).
Modes by file data only:
 - attacker clip has J_Opponent: defender placed at attacker J_Opponent
   frame0 pos+yaw rigid (place_defender_jopp, validated Spear 4).
 - else: per-frame _root yaw about origin both bodies (validated Scoop Slam 7).
No heuristic toggles/corrections. Missing source -> not-exact, quarantined.
"""
import json, glob, os, math, gzip, zipfile, collections, sys
import numpy as np
HOME=os.path.expanduser('~'); OUT=os.path.join(HOME,'workspace/m-endorphin-exact-rebuild-dec17')
sys.path.insert(0, os.path.join(HOME,'workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts'))
sys.path.insert(0, os.path.join(HOME,'workspace/m-endorphin-batch/docs/phase4/anim-wave1/scripts'))
import batch_pipeline as bp
JOINTS=bp.JOINTS; JI=bp.JI
ROOT=os.path.join(HOME,'workspace/m-endorphin-batch/playable3d')
reg={}
for fp in sorted(glob.glob(ROOT+'/guides*.js')):
    s=open(fp).read(); reg.update(json.loads(s[s.index('={')+1:s.rindex('}')+1]))
EXACT={'defender_at_attacker_j_opponent_frame0_yaw','defender_at_attacker_j_opponent_frame0_yaw_rotated'}
heur={k:g for k,g in reg.items() if g['frames'] and g['frames'][0].get('d') and g.get('alignment_mode') not in EXACT}
singles=sum(1 for g in reg.values() if not (g['frames'] and g['frames'][0].get('d')))
exact_before=len(reg)-len(heur)-singles
print('registry',len(reg),'exact_before',exact_before,'heuristic',len(heur),'singles',singles,flush=True)

# source indexes
zips={}
for zp in sorted(glob.glob(HOME+'/workspace/top-rope-anim26-*/anim26_*_base.zip'))+[HOME+'/workspace/top-rope-savi-batch1/anim26_20_roles.zip']:
    z=zipfile.ZipFile(zp)
    for n in z.namelist():
        if n.startswith('anim26/') and n.endswith('.json'): zips[os.path.basename(n)[:-5]]=(zp,n)
fetch={}
for pat in ('workspace/m-endorphin-guideconv-dec17/fetch/*/assets/moves/2k26/clips-animit/*',
            'workspace/m-endorphin-exact-rebuild-dec17/fetch/*/assets/moves/2k26/clips-animit/*'):
    for fp in glob.glob(os.path.join(HOME,pat)):
        if os.path.getsize(fp)>1000 and not fp.endswith('.tmp'): fetch[os.path.basename(fp).split('.')[0]]=fp
CACHE=os.path.join(HOME,'workspace/m-endorphin-guideconv-dec17/cache')
H2J=json.load(open(HOME+'/workspace/top-rope-anim26-23/work/clip-joint-hashes.json'))['hash_to_joint']
ROOT_HASH=[k for k,v in H2J.items() if v=='J_Root'][0]
OPP_HASH=[k for k,v in H2J.items() if v=='J_Opponent'][0]
MAPS=json.load(open(HOME+'/workspace/top-rope-anim26-22/tools/k26_universal_bone_maps.json'))
MS_OPP=np.array(MAPS['bones']['J_Opponent'])

_clipcache={}
CC=os.path.join(OUT,'clipcache'); os.makedirs(CC,exist_ok=True)
def clip_info(cid):
    if cid in _clipcache: return _clipcache[cid]
    cf=os.path.join(CC,cid+'.npz')
    if os.path.exists(cf):
        d=np.load(cf)
        info=dict(poses=d['poses'],opp_place=d['opp_place'] if bool(d['has_opp']) else None,
                  opp_yaw=float(d['opp_yaw']) if bool(d['has_opp']) else None,
                  root_yaw=d['root_yaw'] if bool(d['has_root']) else None,source=str(d['source']))
        _clipcache[cid]=info; return info
    info=None
    poses=None; opp_place=None; opp_yaw=None; root_yaw=None
    npz=os.path.join(CACHE,cid+'.npz')
    if os.path.exists(npz):
        d=np.load(npz); poses=d['poses'].astype(float)
        if bool(d['has_opp']): opp_place=d['opp_place'].astype(float); opp_yaw=float(d['opp_yaw'])
    if cid in zips:
        zp,n=zips[cid]
        with zipfile.ZipFile(zp) as z: clip=json.loads(z.read(n))
        tr=clip['performers'][0]['tracks']
        if poses is None:
            poses,opp=bp.clip_poses(clip)
            if opp: opp_place,opp_yaw=opp
        elif 'J_Opponent' in tr and opp_place is None:
            o=np.array(tr['J_Opponent']['p'][:3],float)/10000; q=np.array(tr['J_Opponent']['q'][:4],float)/1000
            opp_place=np.array([o[0],-o[1],-o[2]]); opp_yaw=2*math.atan2(q[1],q[3])
        r=clip['performers'][0].get('_root')
        if r and 'q' in r:
            F=clip['_retarget']['frames']; frames=np.arange(F,dtype=float)
            q,_=bp.sample_batched(r,frames); root_yaw=2*np.arctan2(q[:,1],q[:,3])
    elif cid in fetch:
        b=open(fetch[cid],'rb').read()
        try: b=gzip.decompress(b)
        except Exception: pass
        raw=json.loads(b)
        bones={x['hash']:x for x in raw['bones']}
        if ROOT_HASH in bones:
            Q=np.array(bones[ROOT_HASH]['q'],float)[:,[1,2,3,0]]; Q[:,2]*=-1  # MROOT
            root_yaw=2*np.arctan2(Q[:,1],Q[:,3])
        if poses is None:
            # convert via k26 (dense) like guideconv wave
            src=open(os.path.join(HOME,'workspace/m-endorphin-batch/docs/phase4/anim-wave1/scripts/k26conv.py')).read()
            src=src.replace('/tmp/anim-wave1/clip-joint-hashes.json',HOME+'/workspace/top-rope-anim26-23/work/clip-joint-hashes.json')
            k26=type(sys)('k26conv'); exec(compile(src,'k26conv.py','exec'),k26.__dict__)
            def dense(Q=None,P=None):
                n=len(Q) if Q is not None else len(P); d={'t':list(range(n))}
                if Q is not None: d['q']=np.round(np.asarray(Q,float)*1000).astype(int).ravel().tolist()
                if P is not None: d['p']=np.round(np.asarray(P,float)*10000).astype(int).ravel().tolist()
                return d
            k26.track=dense
            clip=k26.convert(raw,None); poses,opp=bp.clip_poses(clip)
            if opp: opp_place,opp_yaw=opp
        elif opp_place is None and OPP_HASH in bones:
            ob=bones[OPP_HASH]
            if 't' in ob and np.abs(np.array(ob['t'],float)).max()>1e-6:
                o=np.array(ob['t'][0],float)*0.01
                q=np.array(ob['q'][0],float)[[1,2,3,0]] @ MS_OPP.T
                opp_place=np.array([o[0],-o[1],-o[2]]); opp_yaw=2*math.atan2(q[1],q[3])
    if poses is not None:
        info=dict(poses=poses,opp_place=opp_place,opp_yaw=opp_yaw,root_yaw=root_yaw,
                  source='zip' if cid in zips else 'fetch' if cid in fetch else 'cache_only')
    if info is not None:
        np.savez(cf,poses=info['poses'],has_opp=np.array(info['opp_place'] is not None),
                 opp_place=info['opp_place'] if info['opp_place'] is not None else np.zeros(3),
                 opp_yaw=np.array(info['opp_yaw'] or 0.0),
                 has_root=np.array(info['root_yaw'] is not None),
                 root_yaw=info['root_yaw'] if info['root_yaw'] is not None else np.zeros(1),
                 source=np.array(info['source']))
    _clipcache[cid]=info
    return info

def rot_yaw_frames(P,yaw):
    # proto space, rotate about origin by -yaw per frame (render_exact validated)
    a=-np.asarray(yaw,float); c=np.cos(a)[:,None]; s=np.sin(a)[:,None]
    x=P[...,0]; z=P[...,2]
    out=P.copy(); out[...,0]=c*x+s*z; out[...,2]=-s*x+c*z
    return out

def facing(pose):
    side=pose[JI['hipL']]-pose[JI['hipR']]; up=pose[JI['chest']]-pose[JI['pelvis']]
    f=np.cross(side,up); f[1]=0; n=np.linalg.norm(f)
    return f/n if n>1e-9 else None
def ang(u,v):
    if u is None or v is None: return None
    v=np.array([v[0],0,v[2]],float); n=np.linalg.norm(v)
    if n<1e-9: return None
    return round(float(np.degrees(np.arccos(np.clip(np.dot(u,v/n),-1,1)))),1)

def validate(A,B):
    n=min(len(A),len(B)); A,B=A[:n],B[:n]
    d=np.linalg.norm(A[:,:,None,:]-B[:,None,:,:],axis=3)  # F,15,15
    closest=d.min(axis=(1,2))
    sep=np.linalg.norm(A[:,JI['pelvis']]-B[:,JI['pelvis']],axis=1)
    lift=int(np.argmax(B[:,JI['pelvis'],1]))
    to0=B[0,JI['pelvis']]-A[0,JI['pelvis']]
    fa0,fd0=ang(facing(A[0]),to0),ang(facing(B[0]),-to0)
    # landing: defender end rel attacker end vs attacker facing at end (fallback frame0)
    fe=facing(A[-1]) if A[-1,JI['pelvis'],1]>0.5 else facing(A[0])
    rel=B[-1,JI['pelvis']]-A[-1,JI['pelvis']]; rel[1]=0
    dot=round(float(np.dot(fe,rel/np.linalg.norm(rel))),3) if fe is not None and np.linalg.norm(rel)>1e-6 else None
    speed=0.0
    if n>1:
        speed=float(max(np.linalg.norm(np.diff(A,axis=0),axis=2).max(),
                        np.linalg.norm(np.diff(B,axis=0),axis=2).max())*60)
    return dict(face0=[fa0,fd0],contact_median_m=round(float(np.median(closest)),3),
        contact_min_m=round(float(closest.min()),3),sep0_m=round(float(sep[0]),3),
        lift_frame=lift,lift_sep_m=round(float(sep[lift]),3),
        def_pelvis_y=[round(float(B[:,JI['pelvis'],1].min()),3),round(float(B[:,JI['pelvis'],1].max()),3)],
        atk_pelvis_y=[round(float(A[:,JI['pelvis'],1].min()),3),round(float(A[:,JI['pelvis'],1].max()),3)],
        landing_dot=dot,max_joint_speed_mps=round(speed,2),
        floor_min_y=round(float(min(A[...,1].min(),B[...,1].min())),3),frames=n)

def clean_gate(v,name):
    reasons=[]
    if v['contact_min_m']>0.35: reasons.append('no contact')
    if v['contact_median_m']>0.45: reasons.append('contact median >0.45')
    if v['max_joint_speed_mps']>16: reasons.append('joint speed >16')
    if v['floor_min_y']<-0.12: reasons.append('below floor')
    if v['atk_pelvis_y'][0]<-0.15 or v['def_pelvis_y'][0]<-0.15: reasons.append('pelvis below floor')
    return reasons

results=[]; rebuilt={}
for i,(k,g) in enumerate(sorted(heur.items())):
    sc=g.get('source_clips') or {}
    rec=dict(key=k,name=g.get('name'),move_id=g.get('move_id'),family=g.get('family'),
             old_mode=g.get('alignment_mode'),a_clip=sc.get('a'),d_clip=sc.get('d'))
    ia=clip_info(sc['a']) if sc.get('a') else None
    idf=clip_info(sc['d']) if sc.get('d') else None
    if ia is None or idf is None:
        rec.update(status='not_exact_missing_source',
                   missing=[r for r,x in (('a',ia),('d',idf)) if x is None])
        results.append(rec); continue
    A,B=ia['poses'].copy(),idf['poses'].copy()
    n=min(len(A),len(B)); A,B=A[:n],B[:n]
    if ia['opp_place'] is not None:
        B=bp.place_defender_jopp(B,(ia['opp_place'],ia['opp_yaw']))
        mode='exact_j_opponent_frame0'
    elif ia['root_yaw'] is not None and idf['root_yaw'] is not None:
        A=rot_yaw_frames(A,ia['root_yaw'][:n]); B=rot_yaw_frames(B,idf['root_yaw'][:n])
        mode='exact_per_frame_root_yaw'
    else:
        rec.update(status='not_exact_no_pairing_data',
                   a_opp=ia['opp_place'] is not None,b_opp=idf['opp_place'] is not None,
                   a_root=ia['root_yaw'] is not None,b_root=idf['root_yaw'] is not None,
                   a_source=ia['source'],b_source=idf['source'])
        results.append(rec); continue
    v=validate(A,B); reasons=clean_gate(v,g.get('name'))
    rec.update(status='exact_rebuilt',mode=mode,validation=v,gate_reasons=reasons,
               clean=not reasons,a_source=ia['source'],b_source=idf['source'],
               defender_has_j_opponent=idf['opp_place'] is not None)
    results.append(rec)
    # guide frames step4, origin attacker pelvis frame0 (guide_frames convention)
    origin=A[0,JI['pelvis']].copy(); origin[1]=0
    idx=list(range(0,n,4))
    if idx[-1]!=n-1: idx.append(n-1)
    frames=[]
    for f in idx:
        frames.append({'t':round(f/60,4),
            'a':{j:[round(float(x),3) for x in (A[f,JI[j]]-origin)] for j in JOINTS},
            'd':{j:[round(float(x),3) for x in (B[f,JI[j]]-origin)] for j in JOINTS}})
    ng=dict(g); ng['frames']=frames; ng['alignment_mode']=mode
    ng['label']=f"exact paired rebuild Dec17: {mode}, no heuristic correction; was {g.get('alignment_mode')}"
    ng['exact_validation']=v
    rebuilt[k]=ng
    if i%100==0: print(i,k,mode,v,flush=True)

cnt=collections.Counter(r['status'] for r in results)
modes=collections.Counter(r.get('mode') for r in results if r['status']=='exact_rebuilt')
clean=sum(1 for r in results if r.get('clean'))
print('RESULTS',cnt,modes,'clean',clean)
summary=dict(registry=len(reg),exact_before=exact_before,heuristic_before=len(heur),singles=singles,
    rebuilt_exact=cnt['exact_rebuilt'],modes=dict(modes),clean_gate_pass=clean,
    not_exact=len(heur)-cnt['exact_rebuilt'],
    exact_after=exact_before+cnt['exact_rebuilt'],
    heuristic_after=len(heur)-cnt['exact_rebuilt'])
print(json.dumps(summary,indent=1))
json.dump(summary,open(OUT+'/summary.json','w'),indent=1)
json.dump(results,open(OUT+'/rebuild_registry.json','w'),indent=1)
with open(OUT+'/guides_exact_rebuilt.js','w') as f:
    f.write('window.GUIDES_EXACT_REBUILT='+json.dumps(rebuilt,separators=(',',':'))+';\n')
print('wrote',len(rebuilt),'guides')
