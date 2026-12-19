import os,sys,json,math,collections
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-fixbroken-dec19'
sys.path.insert(0,H+'/workspace/m-endorphin-facing-rebuild-dec19')
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18');sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
sys.path.insert(0,H+'/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
import rebuild_batch1 as RB,triage as T,audit843,batch_pipeline as bp
audit843.EC=H+'/workspace/m-endorphin-moreperfect-dec18/exactcache/'
JI=audit843.JI;GC=H+'/workspace/m-endorphin-guideconv-dec17/cache/'
def proto(cid):
    for f in (GC+cid+'.npz',OUT+'/protocache/'+cid+'.npz'):
        if os.path.exists(f): return np.load(f)['poses'].astype(float)
    return None
def yaw_align(Pproto,Pexact):
    # yaw+translation mapping proto frame0 -> exact frame0, pelvis anchored xz, y pelvis
    a=Pproto[0][:,[0,2]]-Pproto[0,0,[0,2]];b=Pexact[0][:,[0,2]]-Pexact[0,0,[0,2]]
    # rotation R(theta) in xz: [c -s? ] use complex: b ~= a * exp(i theta) with coords (x,z)
    ca=a[:,0]+1j*a[:,1];cb=b[:,0]+1j*b[:,1]
    theta=float(np.angle(np.sum(cb*np.conj(ca))))
    c,s=math.cos(theta),math.sin(theta)
    R=np.array([[c,-s],[s,c]])  # applied to (x,z) column: x'=c x - s z; z'=s x + c z ; complex mult check
    pred=(R@a.T).T;resid=float(np.sqrt(np.mean(np.sum((pred-b)**2,axis=1))))
    return theta,resid
def apply_yaw_trans(P,theta,trans):
    c,s=math.cos(theta),math.sin(theta);Q=P.copy()
    x,z=P[...,0].copy(),P[...,2].copy()
    Q[...,0]=c*x-s*z+trans[0];Q[...,2]=s*x+c*z+trans[2];Q[...,1]=P[...,1]+trans[1]
    return Q
def proto_to_exact(P,theta,pproto0,pexact0):
    # rotate about proto pelvis0 then translate to exact pelvis0
    Q=P.copy();Q[...,[0,2]]-=pproto0[[0,2]];Q[...,1]-=pproto0[1]
    return apply_yaw_trans(Q,theta,pexact0)
def exact_to_proto(P,theta,pproto0,pexact0):
    Q=P.copy();Q[...,[0,2]]-=pexact0[[0,2]];Q[...,1]-=pexact0[1]
    Q=apply_yaw_trans(Q,-theta,np.zeros(3))
    Q[...,[0,2]]+=pproto0[[0,2]];Q[...,1]+=pproto0[1];return Q
def one(r):
    try:
        sc=r['source_clips']
        CA=audit843.exact_poses(sc['a']);CB=audit843.exact_poses(sc['d'])
        n=min(len(CA),len(CB));CA,CB=CA[:n],CB[:n]
        PA,PB=proto(sc['a']),proto(sc['d'])
        if PA is None or PB is None:return dict(key=r['key'],name=r['name'],quarantine=r['quarantine'],error='proto_missing')
        PA,PB=PA[:n],PB[:n]
        thA,resA=yaw_align(PA,CA);thD,resD=yaw_align(PB,CB)
        oppA,yawA,srcA=T.opp_of(sc['a']);oppD,yawD,srcD=T.opp_of(sc['d'])
        # raw reference for metrics
        to=CB[0,0]-CA[0,0];to[1]=0;rs=np.linalg.norm(to)
        raw_between=RB.ang(RB.face(CA),RB.face(CB));raw_face_def=RB.ang(RB.face(CB),-(to/rs)) if rs>=0.3 else None
        forms={}
        if oppA is not None:
            def_proto=exact_to_proto(CB,thD,PB[0,0],CB[0,0])
            placed=bp.place_defender_jopp(def_proto,(oppA,yawA))
            forms['proto_aligned_def_at_atk']=(CA,proto_to_exact(placed,thA,PA[0,0],CA[0,0]))
        if oppD is not None:
            atk_proto=exact_to_proto(CA,thA,PA[0,0],CA[0,0])
            placed=bp.place_defender_jopp(atk_proto,(oppD,yawD))
            forms['proto_aligned_atk_at_def']=(proto_to_exact(placed,thD,PB[0,0],CB[0,0]),CB)
        mets={k:RB.metrics(a,b,raw_between,raw_face_def) for k,(a,b) in forms.items()}
        return dict(key=r['key'],name=r['name'],mode=r['mode'],quarantine=r['quarantine'],chosen=r['chosen'],
                    frames=n,source_clips=sc,thetaA_deg=round(math.degrees(thA),1),thetaD_deg=round(math.degrees(thD),1),
                    residA=round(resA,4),residD=round(resD,4),opp_src=[srcA,srcD],forms=mets,
                    batch_chosen_metrics=r['formulations'][r['chosen']])
    except Exception as e:return dict(key=r['key'],error=repr(e)[:200])
if __name__=='__main__':
    batch=json.load(open(H+'/workspace/m-endorphin-facing-rebuild-dec19/batch1_results.json'))['entries']
    with mp.Pool(6) as p:out=p.map(one,batch,chunksize=4)
    json.dump(out,open(OUT+'/aligned596.json','w'),indent=1)
    ok=[r for r in out if 'error' not in r];err=[r for r in out if 'error' in r]
    print('ok',len(ok),'err',len(err),collections.Counter(r['error'] for r in err))
    for label,rows in [('quarantine172',[r for r in ok if r['quarantine']]),('pass424',[r for r in ok if not r['quarantine']])]:
        print(label,len(rows))
        for form in ('proto_aligned_def_at_atk','proto_aligned_atk_at_def'):
            ms=[r['forms'][form] for r in rows if form in r['forms']]
            if ms:print(' ',form,'n',len(ms),'facing_fail',sum(m['facing_fail'] for m in ms),'contact_fail',sum(m['contact_fail'] for m in ms),
                         'both_pass',sum(not m['facing_fail'] and not m['contact_fail'] for m in ms),
                         'pelvis_fail',sum(m['pelvis_fail'] for m in ms),'sep_fail',sum(m['sep_fail'] for m in ms))
        # best of aligned forms
        both=0;either=0
        for r in rows:
            ms=list(r['forms'].values())
            if any(not m['facing_fail'] and not m['contact_fail'] and not m['pelvis_fail'] and not m['sep_fail'] for m in ms):both+=1
            if any(not m['facing_fail'] or not m['contact_fail'] for m in ms):either+=1
        print('  any_aligned_both_pass',both)
        print('  thetaA buckets',sorted(collections.Counter(int(round(r['thetaA_deg']/30)*30) for r in rows).items()))
        print('  residA med',round(float(np.median([r['residA'] for r in rows])),4),'residD med',round(float(np.median([r['residD'] for r in rows])),4))
