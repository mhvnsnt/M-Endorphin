import os,sys,json,math,collections
import numpy as np
H=os.path.expanduser('~')
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18');sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
sys.path.insert(0,H+'/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
import audit843,batch_pipeline as bp,triage as T
audit843.EC=H+'/workspace/m-endorphin-moreperfect-dec18/exactcache/'
JI=audit843.JI;GC=H+'/workspace/m-endorphin-guideconv-dec17/cache/'
def proto(cid):
    f=GC+cid+'.npz'
    if os.path.exists(f): return np.load(f)['poses'].astype(float)
    return None
def face_proto(P,f=0):
    left=P[f,JI['hipL']]-P[f,JI['hipR']];v=np.cross(left,[0,1,0]);v[1]=0;n=np.linalg.norm(v);return v/n if n>1e-9 else np.zeros(3)
def face_exact(P,f=0):
    side=P[f,JI['hipL']]-P[f,JI['hipR']];up=P[f,JI['chest']]-P[f,JI['pelvis']];v=np.cross(side,up);v[1]=0;n=np.linalg.norm(v);return v/n if n>1e-9 else np.zeros(3)
def ang(a,b):
    if not np.linalg.norm(a) or not np.linalg.norm(b):return None
    return round(float(np.degrees(np.arccos(np.clip(np.dot(a,b),-1,1)))),1)
def metrics(A,B,facefn):
    n=min(len(A),len(B));A,B=A[:n],B[:n]
    to=B[0,0]-A[0,0];to[1]=0;sep=np.linalg.norm(to);tou=to/sep if sep else to
    d=np.linalg.norm(A[:,:,None,:]-B[:,None,:,:],axis=3);cl=d.min(axis=(1,2))
    return dict(sep0=round(float(sep),3),face0=[ang(facefn(A),tou),ang(facefn(B),-tou)],
                between=ang(facefn(A),facefn(B)),contact_min=round(float(cl.min()),3),
                pelvis_y0=[round(float(A[0,0,1]),2),round(float(B[0,0,1]),2)])
batch=json.load(open(H+'/workspace/m-endorphin-facing-rebuild-dec19/batch1_results.json'))['entries']
out=[]
for r in batch:
    sc=r['source_clips'];PA,PB=proto(sc['a']),proto(sc['d'])
    if PA is None or PB is None: out.append(dict(key=r['key'],quarantine=r['quarantine'],proto_missing=True));continue
    oppA,yawA,_=T.opp_of(sc['a']);oppD,yawD,_=T.opp_of(sc['d'])
    forms={'proto_raw':(PA,PB)}
    if oppA is not None: forms['proto_def_at_atk']=(PA,bp.place_defender_jopp(PB,(oppA,yawA)))
    if oppD is not None: forms['proto_atk_at_def']=(bp.place_defender_jopp(PA,(oppD,yawD)),PB)
    out.append(dict(key=r['key'],name=r['name'],quarantine=r['quarantine'],chosen=r['chosen'],
                    forms={k:metrics(a,b,face_proto) for k,(a,b) in forms.items()},
                    forms_exactface={k:metrics(a,b,face_exact) for k,(a,b) in forms.items()}))
json.dump(out,open(H+'/workspace/m-endorphin-fixbroken-dec19/proto596.json','w'),indent=1)
for label,rows in [('quarantine',[r for r in out if r['quarantine']]),('pass',[r for r in out if not r['quarantine']])]:
    ok=[r for r in rows if not r.get('proto_missing')];print(label,len(rows),'proto_ok',len(ok))
    for form in ('proto_raw','proto_def_at_atk','proto_atk_at_def'):
        ms=[r['forms'][form] for r in ok if form in r['forms']]
        if ms:print(' ',form,'n',len(ms),'face_both<=90',sum(max([x for x in m['face0'] if x is not None] or [999])<=90 for m in ms),
                     'contact<=.35',sum(m['contact_min']<=0.35 for m in ms),
                     'both',sum(max([x for x in m['face0'] if x is not None] or [999])<=90 and m['contact_min']<=0.35 for m in ms),
                     'between<=45',sum((m['between'] or 999)<=45 for m in ms),'between>=135',sum((m['between'] or 0)>=135 for m in ms))
