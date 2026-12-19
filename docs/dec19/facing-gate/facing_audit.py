#!/usr/bin/env python3
import os,sys,math,json,collections
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~')
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18'); sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
import triage as T, audit843
audit843.EC=H+'/workspace/m-endorphin-moreperfect-dec18/exactcache/'
JI=audit843.JI
def face(P,f=0):
    side=P[f,JI['hipL']]-P[f,JI['hipR']]; up=P[f,JI['chest']]-P[f,JI['pelvis']]
    v=np.cross(side,up); v[1]=0; n=np.linalg.norm(v); return v/n if n>1e-9 else np.zeros(3)
def ang(a,b):
    if not np.linalg.norm(a) or not np.linalg.norm(b): return None
    return round(float(np.degrees(np.arccos(np.clip(np.dot(a,b),-1,1)))),1)
def metrics(A,B):
    to=B[0,0]-A[0,0]; to[1]=0; nn=np.linalg.norm(to); to=to/nn if nn else to
    d=np.linalg.norm(A[:,:,None,:]-B[:,None,:,:],axis=3); cl=d.min(axis=(1,2))
    return dict(sep0=round(float(nn),3),face0=[ang(face(A),to),ang(face(B),-to)],
      between=ang(face(A),face(B)),contact_min=round(float(cl.min()),3),
      contact_median=round(float(np.median(cl)),3),
      pelvis_y0=[round(float(A[0,0,1]),2),round(float(B[0,0,1]),2)])
def one(r):
    try:
        sc=r['source_clips']; mode=r['mode'] or ''
        CA=audit843.exact_poses(sc['a']); CB=audit843.exact_poses(sc['d'])
        n=min(len(CA),len(CB)); CA,CB=CA[:n],CB[:n]
        out=dict(key=r['key'],name=r['name'],mode=mode)
        if mode.startswith('defender_at_attacker_j_opponent') or mode.startswith('def_at_atk'):
            opp,yaw,src=T.opp_of(sc['a'])
            if opp is None: out['error']='opp_missing'; return out
            out['recorded']=metrics(CA,T.place(CB,(opp,yaw)))
            out['corrected']=metrics(CA,CB+np.array([opp[2],0,-opp[0]]))
            out['trans_place']=metrics(CA,T.place(CB,(opp,0.)))
        elif mode.startswith('attacker_at_defender_j_opponent') or mode.startswith('atk_at_def'):
            opp,yaw,src=T.opp_of(sc['d'])
            if opp is None: out['error']='opp_missing'; return out
            out['recorded']=metrics(T.place(CA,(opp,yaw)),CB)
            out['corrected']=metrics(CA+np.array([opp[2],0,-opp[0]]),CB)
            out['trans_place']=metrics(T.place(CA,(opp,0.)),CB)
        else:
            out['recorded']=metrics(CA,CB); out['corrected']=out['recorded']
        return out
    except Exception as e:
        return dict(key=r['key'],name=r['name'],error=repr(e)[:160])
if __name__=='__main__':
    res=json.load(open(H+'/workspace/m-endorphin-source-physics-dec17/gate_all_results.json'))
    paired=[r for r in res if r.get('status')=='ok' and r.get('paired') and 'j_opponent' in (r.get('mode') or '')]
    print('paired',len(paired),flush=True)
    with mp.Pool(6) as p: out=p.map(one,paired,chunksize=8)
    json.dump(out,open(H+'/workspace/m-endorphin-facing-gate-dec19/facing_audit.json','w'),indent=1)
    ok=[r for r in out if 'error' not in r]; err=[r for r in out if 'error' in r]
    print('ok',len(ok),'err',len(err),err[:3])
    jopp=[r for r in ok if 'j_opponent' in r['mode'] or 'jopp' in r['mode']]
    print('jopp entries',len(jopp))
    for form in ['recorded','corrected','trans_place']:
        rows=[r for r in jopp if form in r]
        for who,i in [('atk',0),('def',1)]:
            f=[r[form]['face0'][i] for r in rows if r[form]['face0'][i] is not None and r[form]['sep0']>=0.3 and min(r[form]['pelvis_y0'])>0.6]
            print(form,who,'n',len(f),'face0>90',sum(x>90 for x in f),'>65',sum(x>65 for x in f),'median',round(float(np.median(f)),1))
        cm=[r[form]['contact_median'] for r in rows]; cmin=[r[form]['contact_min'] for r in rows]
        print(form,'contact_median med',round(float(np.median(cm)),3),'contact_min>0.35',sum(x>0.35 for x in cmin))
    # all paired recorded facing
    for who,i in [('atk',0),('def',1)]:
        f=[r['recorded']['face0'][i] for r in ok if r['recorded']['face0'][i] is not None and r['recorded']['sep0']>=0.3 and min(r['recorded']['pelvis_y0'])>0.6]
        print('ALL recorded',who,'n',len(f),'>90',sum(x>90 for x in f),'>65',sum(x>65 for x in f))
