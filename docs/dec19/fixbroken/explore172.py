import os,sys,json,math,collections
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-fixbroken-dec19'
sys.path.insert(0,H+'/workspace/m-endorphin-facing-rebuild-dec19')
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18');sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
import rebuild_batch1 as RB, triage as T, audit843
audit843.EC=H+'/workspace/m-endorphin-moreperfect-dec18/exactcache/'
JI=audit843.JI
def face_at(P,f):
    side=P[f,JI['hipL']]-P[f,JI['hipR']];up=P[f,JI['chest']]-P[f,JI['pelvis']]
    v=np.cross(side,up);v[1]=0;n=np.linalg.norm(v);return v/n if n>1e-9 else np.zeros(3)
def ang(a,b):
    if not np.linalg.norm(a) or not np.linalg.norm(b):return None
    return round(float(np.degrees(np.arccos(np.clip(np.dot(a,b),-1,1)))),1)
def forms_of(r):
    # replicate RB.one forms
    sc=r['source_clips'];mode=r['mode']
    CA=audit843.exact_poses(sc['a']);CB=audit843.exact_poses(sc['d'])
    n=min(len(CA),len(CB));CA,CB=CA[:n],CB[:n]
    oppA,yawA,_=T.opp_of(sc['a']);oppD,yawD,_=T.opp_of(sc['d'])
    def_atk=mode.startswith('defender_at_attacker') or mode.startswith('def_at_atk')
    atk_def=mode.startswith('attacker_at_defender') or mode.startswith('atk_at_def')
    forms={}
    if def_atk and oppA is not None:
        forms['recorded_rigid']=(CA,T.place(CB,(oppA,yawA)));moved,opp,yaw,side=CB,oppA,yawA,'d'
    elif atk_def and oppD is not None:
        forms['recorded_rigid']=(T.place(CA,(oppD,yawD)),CB);moved,opp,yaw,side=CA,oppD,yawD,'a'
    else:
        forms['recorded_rigid']=(CA,CB);moved=opp=yaw=side=None
    if opp is not None:
        vec=np.array([opp[2],0,-opp[0]])
        rec=forms['recorded_rigid']
        delta=(rec[1][0,0]-CB[0,0]) if side=='d' else (rec[0][0,0]-CA[0,0]);delta=delta.copy();delta[1]=0
        for k,M in {'translation_exactvec':moved+vec,'translation_delta':moved+delta,'translation_place0':T.place(moved,(opp,0.0))}.items():
            forms[k]=(CA,M) if side=='d' else (M,CB)
    if oppA is not None and not def_atk: forms['alt_rigid']=(CA,T.place(CB,(oppA,yawA)))
    elif oppD is not None and not atk_def: forms['alt_rigid']=(T.place(CA,(oppD,yawD)),CB)
    forms['raw_overlay']=(CA,CB)
    return forms,CA,CB,(oppA,yawA,oppD,yawD)
def engage(A,B):
    n=min(len(A),len(B));A,B=A[:n],B[:n]
    sep=np.linalg.norm((A[:,0]-B[:,0])[:,[0,2]],axis=1)
    d=np.linalg.norm(A[:,:,None,:]-B[:,None,:,:],axis=3);cl=d.min(axis=(1,2));cf=int(np.argmin(cl))
    out={}
    cand={'f0':0,'contact':cf,'minsep':int(np.argmin(sep))}
    for th in (1.2,1.0,0.8,0.6):
        idx=np.flatnonzero(sep<th);cand[f'first_sep_lt{th}']=int(idx[0]) if len(idx) else None
    for k,f in cand.items():
        if f is None: out[k]=None;continue
        to=B[f,0]-A[f,0];to[1]=0;s=np.linalg.norm(to);tou=to/s if s>1e-9 else to
        out[k]=dict(frame=int(f),sep=round(float(sep[f]),3),face=[ang(face_at(A,f),tou),ang(face_at(B,f),-tou)],
                    between=ang(face_at(A,f),face_at(B,f)),pelvis_y=[round(float(A[f,0,1]),2),round(float(B[f,0,1]),2)],
                    contact=round(float(cl[f]),3))
    out['contact_min']=round(float(cl.min()),3);out['contact_frame']=cf
    out['sep_min']=round(float(sep.min()),3);out['sep_end']=round(float(sep[-1]),3)
    # best engagement: frame in first 60% minimizing max face where sep>=0.3 both pelvis_y>0.6
    best=None
    for f in range(n):
        if sep[f]<0.3 or min(A[f,0,1],B[f,0,1])<=0.6: continue
        to=B[f,0]-A[f,0];to[1]=0;tou=to/np.linalg.norm(to)
        fa,fd=ang(face_at(A,f),tou),ang(face_at(B,f),-tou)
        if fa is None or fd is None: continue
        m=max(fa,fd)
        if best is None or m<best[0]: best=(m,f,fa,fd,round(float(sep[f]),3),round(float(cl[f]),3))
    out['best_standing_face']=best
    return out
def one(r):
    try:
        forms,CA,CB,opps=forms_of(r)
        res={k:engage(a,b) for k,(a,b) in forms.items()}
        return dict(key=r['key'],name=r['name'],mode=r['mode'],chosen=r['chosen'],frames=r['frames'],
                    source_clips=r['source_clips'],forms=res,
                    oppA=None if opps[0] is None else [round(float(x),4) for x in opps[0]],yawA=opps[1],
                    oppD=None if opps[2] is None else [round(float(x),4) for x in opps[2]],yawD=opps[3])
    except Exception as e: return dict(key=r['key'],error=repr(e)[:200])
if __name__=='__main__':
    batch=json.load(open(H+'/workspace/m-endorphin-facing-rebuild-dec19/batch1_results.json'))['entries']
    q=[r for r in batch if r['quarantine']]; passed=[r for r in batch if not r['quarantine']]
    with mp.Pool(6) as p: out=p.map(one,q, chunksize=4)
    json.dump(out,open(OUT+'/explore172.json','w'),indent=1)
    ok=[r for r in out if 'error' not in r];print('ok',len(ok),'err',len(out)-len(ok),[r for r in out if 'error' in r][:3])
    def summ(rows,label):
        c=collections.Counter()
        for r in rows:
            e=r['forms'][r['chosen']]
            cf=e['contact'];bf=e['best_standing_face']
            if cf and max([x for x in cf['face'] if x is not None] or [999])<=90: c['contact_face_both<=90']+=1
            if bf and bf[0]<=90: c['best_standing_face<=90']+=1
            if bf and bf[0]<=65: c['best_standing_face<=65']+=1
            b0=e['f0']['between'] if e['f0'] else None
            if b0 is not None and b0<=45: c['between0<=45_same_dir']+=1
            if b0 is not None and b0>=135: c['between0>=135_face_to_face']+=1
            if e['contact_min']<=0.35: c['contact_ok']+=1
        print(label,len(rows),dict(c))
    summ(ok,'quarantine172 chosen')
    # any formulation engagement pass?
    c=collections.Counter()
    for r in ok:
        good=[]
        for k,e in r['forms'].items():
            bf=e['best_standing_face']
            if e['contact_min']<=0.35 and bf and bf[0]<=90: good.append(k)
        c['any_form_engage_pass' if good else 'none']+=1
        if good and r['chosen'] not in good: c['other_form_only']+=1
    print(dict(c))
