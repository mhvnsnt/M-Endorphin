import os,sys,json,math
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
    a=Pproto[0][:,[0,2]]-Pproto[0,0,[0,2]];b=Pexact[0][:,[0,2]]-Pexact[0,0,[0,2]]
    ca=a[:,0]+1j*a[:,1];cb=b[:,0]+1j*b[:,1]
    theta=float(np.angle(np.sum(cb*np.conj(ca))))
    c,s=math.cos(theta),math.sin(theta);R=np.array([[c,-s],[s,c]])
    pred=(R@a.T).T;resid=float(np.sqrt(np.mean(np.sum((pred-b)**2,axis=1))))
    return theta,resid
def apply_yaw_trans(P,theta,trans):
    c,s=math.cos(theta),math.sin(theta);Q=P.copy()
    x,z=P[...,0].copy(),P[...,2].copy()
    Q[...,0]=c*x-s*z+trans[0];Q[...,2]=s*x+c*z+trans[2];Q[...,1]=P[...,1]+trans[1]
    return Q
def proto_to_exact(P,theta,pproto0,pexact0):
    Q=P.copy();Q[...,[0,2]]-=pproto0[[0,2]];Q[...,1]-=pproto0[1]
    return apply_yaw_trans(Q,theta,pexact0)
def exact_to_proto(P,theta,pproto0,pexact0):
    Q=P.copy();Q[...,[0,2]]-=pexact0[[0,2]];Q[...,1]-=pexact0[1]
    Q=apply_yaw_trans(Q,-theta,np.zeros(3))
    Q[...,[0,2]]+=pproto0[[0,2]];Q[...,1]+=pproto0[1];return Q
def anim_origin(cid):
    # J_anim_origin frame0 p (track space, metres) from zip track or fetch bone via load; cached by caller if slow
    try:
        clip=audit843.load(cid);tr=clip['performers'][0]['tracks']
        if 'J_anim_origin' in tr and 'p' in tr['J_anim_origin']:
            p=np.array(tr['J_anim_origin']['p'][:3],float)/10000
            q=np.array(tr['J_anim_origin']['q'][:4],float)/1000 if 'q' in tr['J_anim_origin'] else None
            return p,(2*math.atan2(q[1],q[3]) if q is not None else None)
    except Exception: pass
    return None,None
def all_forms(r,need_anim=False):
    sc=r['source_clips'];mode=r.get('mode') or ''
    CA=audit843.exact_poses(sc['a']);CB=audit843.exact_poses(sc['d'])
    n=min(len(CA),len(CB));CA,CB=CA[:n],CB[:n]
    PA,PB=proto(sc['a']),proto(sc['d'])
    oppA,yawA,srcA=T.opp_of(sc['a']);oppD,yawD,srcD=T.opp_of(sc['d'])
    forms={'raw_overlay':(CA,CB)};params={'raw_overlay':dict(side=None)}
    def_atk=mode.startswith('defender_at_attacker') or mode.startswith('def_at_atk')
    atk_def=mode.startswith('attacker_at_defender') or mode.startswith('atk_at_def')
    if def_atk and oppA is not None:
        forms['recorded_rigid']=(CA,T.place(CB,(oppA,yawA)));moved,opp,yaw,side=CB,oppA,yawA,'d'
    elif atk_def and oppD is not None:
        forms['recorded_rigid']=(T.place(CA,(oppD,yawD)),CB);moved,opp,yaw,side=CA,oppD,yawD,'a'
    else:
        forms['recorded_rigid']=(CA,CB);moved=opp=yaw=side=None
    params['recorded_rigid']=dict(side=side,opp=None if opp is None else [round(float(x),4) for x in opp],
                                  yaw=None if yaw is None else round(float(yaw),4))
    if opp is not None:
        vec=np.array([opp[2],0,-opp[0]]);vec_root=np.array([opp[2],0,opp[0]])
        rec=forms['recorded_rigid']
        delta=(rec[1][0,0]-CB[0,0]) if side=='d' else (rec[0][0,0]-CA[0,0]);delta=delta.copy();delta[1]=0
        cands={'translation_exactvec':moved+vec,'translation_rootmap':moved+vec_root,
               'translation_delta':moved+delta,'translation_place0':T.place(moved,(opp,0.0))}
        for k,M in cands.items():
            forms[k]=(CA,M) if side=='d' else (M,CB)
            params[k]=dict(side=side,opp=[round(float(x),4) for x in opp],
                           vec=[round(float(x),4) for x in (vec if k=='translation_exactvec' else vec_root if k=='translation_rootmap' else delta)] if k!='translation_place0' else None,yaw=0.0)
    if oppA is not None and not def_atk:
        forms['alt_rigid']=(CA,T.place(CB,(oppA,yawA)));params['alt_rigid']=dict(side='d',opp=[round(float(x),4) for x in oppA],yaw=round(float(yawA),4))
    elif oppD is not None and not atk_def:
        forms['alt_rigid']=(T.place(CA,(oppD,yawD)),CB);params['alt_rigid']=dict(side='a',opp=[round(float(x),4) for x in oppD],yaw=round(float(yawD),4))
    # proto-aligned (opp frame derivation): exact->proto per clip (frame0 yaw align), J_Opponent place in proto, ->exact via other clip
    thA=thD=resA=resD=None
    if PA is not None and PB is not None:
        PA,PB=PA[:n],PB[:n]
        thA,resA=yaw_align(PA,CA);thD,resD=yaw_align(PB,CB)
        if oppA is not None:
            placed=bp.place_defender_jopp(exact_to_proto(CB,thD,PB[0,0],CB[0,0]),(oppA,yawA))
            forms['proto_aligned_def_at_atk']=(CA,proto_to_exact(placed,thA,PA[0,0],CA[0,0]))
            params['proto_aligned_def_at_atk']=dict(side='d',opp=[round(float(x),4) for x in oppA],yaw=round(float(yawA),4),
                theta_atk_deg=round(math.degrees(thA),2),theta_def_deg=round(math.degrees(thD),2),
                resid_atk=round(resA,4),resid_def=round(resD,4),
                proto_pelvis0_atk=[round(float(x),4) for x in PA[0,0]],exact_pelvis0_atk=[round(float(x),4) for x in CA[0,0]],
                proto_pelvis0_def=[round(float(x),4) for x in PB[0,0]],exact_pelvis0_def=[round(float(x),4) for x in CB[0,0]])
        if oppD is not None:
            placed=bp.place_defender_jopp(exact_to_proto(CA,thA,PA[0,0],CA[0,0]),(oppD,yawD))
            forms['proto_aligned_atk_at_def']=(proto_to_exact(placed,thD,PB[0,0],CB[0,0]),CB)
            params['proto_aligned_atk_at_def']=dict(side='a',opp=[round(float(x),4) for x in oppD],yaw=round(float(yawD),4),
                theta_atk_deg=round(math.degrees(thA),2),theta_def_deg=round(math.degrees(thD),2),
                resid_atk=round(resA,4),resid_def=round(resD,4),
                proto_pelvis0_atk=[round(float(x),4) for x in PA[0,0]],exact_pelvis0_atk=[round(float(x),4) for x in CA[0,0]],
                proto_pelvis0_def=[round(float(x),4) for x in PB[0,0]],exact_pelvis0_def=[round(float(x),4) for x in CB[0,0]])
    if need_anim:
        for side,cid,other in (('a',sc['a'],CB),('d',sc['d'],CA)):
            p,yawao=anim_origin(cid)
            if p is not None and np.linalg.norm(p[[0,2]])>0.05:
                # root mapping track->exact: (-p_z, y, p_x); translate other body by it
                vec=np.array([-p[2],0,p[0]])
                k=f'anim_origin_{side}_translate_other'
                forms[k]=(CA,CB+vec) if side=='a' else (CA+vec,CB)
                params[k]=dict(side='d' if side=='a' else 'a',anim_origin_track=[round(float(x),4) for x in p],
                               vec=[round(float(x),4) for x in vec])
    meta=dict(frames=n,thetaA_deg=None if thA is None else round(math.degrees(thA),1),
              thetaD_deg=None if thD is None else round(math.degrees(thD),1),
              residA=None if resA is None else round(resA,4),residD=None if resD is None else round(resD,4),
              opp_src=[srcA,srcD],proto_missing=PA is None or PB is None)
    return forms,params,meta,CA,CB
def down_metrics(a,b):
    n=min(len(a),len(b));a,b=a[:n],b[:n]
    d=np.linalg.norm(a[:,:,None,:]-b[:,None,:,:],axis=3);cl=d.min(axis=(1,2))
    sep=np.linalg.norm(a[:,0]-b[:,0],axis=1);hsep=np.linalg.norm((a[:,0]-b[:,0])[:,[0,2]],axis=1)
    rel=a[:,0]-b[:,0];ang=np.unwrap(np.arctan2(rel[:,2],rel[:,0]))
    up=np.where(b[:,0,1]>0.6)[0];down=int(up[-1]+1) if len(up) and up[-1]+1<n else 0
    if b[-1,0,1]>=0.45:down=n-1
    idx=np.arange(down,n);m=hsep[idx]>0.35
    an=np.unwrap(np.arctan2(rel[idx[m],2],rel[idx[m],0])) if m.sum()>1 else np.array([0.])
    return dict(sep0=round(float(sep[0]),3),sep_end=round(float(sep[-1]),3),
        contact_min=round(float(cl.min()),3),contact_down_med=round(float(np.median(cl[down:])),3),
        orbit_all=round(float(np.degrees(np.abs(np.diff(ang)).sum())),1),
        orbit_down=round(float(np.degrees(np.abs(np.diff(an)).sum())),1),down_frame=int(down),
        a_y0=round(float(a[0,0,1]),3),d_y0=round(float(b[0,0,1]),3),
        a_y_end=round(float(a[-1,0,1]),3),d_y_end=round(float(b[-1,0,1]),3))
def down_fails(m):
    f=[]
    if m['a_y0']>0.6 and m['d_y0']>0.6 and m['sep0']<0.30:f.append('overlap_start_sep0')
    if m['sep_end']>1.15:f.append('down_apart_sep_end')
    if m['contact_min']>0.35:f.append('no_contact')
    if m['contact_down_med']>0.45:f.append('no_down_contact')
    if m['orbit_down']>90 and (m['sep_end']>0.85 or m['contact_down_med']>0.30):f.append('down_orbit_no_arrival')
    if m['sep0']<0.30 and m['orbit_all']>180 and m['a_y0']>0.6 and m['d_y0']>0.6:f.append('overlap_orbit')
    return f
def evidence_metrics(A,B=None):
    # triage.deep + evidence rules (moreperfect classify)
    m=T.deep(A)
    if B is not None:
        m.update(T.deep(B,'d_'))
        sep=np.linalg.norm(A[:,0]-B[:,0],axis=1)
        dist=np.linalg.norm(A[:,:,None,:]-B[:,None,:,:],axis=3);closest=dist.min(axis=(1,2))
        m.update(sep0=round(float(np.linalg.norm(A[0,0]-B[0,0])),3),pelvis_sep_min=round(float(sep.min()),3),
                 frames_pelvis_lt018=int((sep<0.18).sum()),frames_pelvis_lt010=int((sep<0.10).sum()),
                 contact_min=round(float(closest.min()),3),contact_median=round(float(np.median(closest)),3))
    fails=[]
    if B is not None and m['contact_min']>0.35:fails.append('no_contact_raw')  # proto divergence check separate
    if max(m['max_joint_speed'],m.get('d_max_joint_speed',0))>32:fails.append('joint_speed')
    if m['pelvis_y_min']<-0.15 or m.get('d_pelvis_y_min',0)<-0.15 or min(m['min_y'],m.get('d_min_y',0))<-0.30:fails.append('below_floor')
    if max(m['end_speed'],m.get('d_end_speed',0))>3:fails.append('end_unsettled')
    if B is not None and ((m['pelvis_sep_min']<0.10 and m['frames_pelvis_lt010']>=12) or m['sep0']<0.05):fails.append('pelvis_penetration')
    return m,fails
