import os,sys,json,re,collections,math
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-fixbroken-dec19'
sys.path.insert(0,OUT);import fixlib as F
audit843=F.audit843
tri=json.load(open(H+'/workspace/m-endorphin-moreperfect-dec18/triage.json'))
by={r['key']:r for r in tri}
def motion(k):
    m=re.match(r'(?:motion_|lariat_motion|reversal_motion)(\d+)',k);return m.group(1) if m else None
def clip_of(r,side='a'):
    sc=r['source_clips'];return sc.get(side) or sc.get('a')
def similarity(r,c):
    # attacker clip trajectory overlap, yaw-aligned frame0, pelvis-anchored
    try:
        A=audit843.exact_poses(clip_of(r));B=audit843.exact_poses(clip_of(c))
    except Exception as e:return dict(error=repr(e)[:120])
    n=min(len(A),len(B));A,B=A[:n],B[:n]
    th,res=F.yaw_align(B,A)  # proto arg is just reference poses; maps B frame0 -> A frame0
    B2=F.proto_to_exact(B,th,B[0,0],A[0,0])
    idx=np.arange(0,n,5)
    err=np.linalg.norm(A[idx]-B2[idx],axis=2)
    # defender if both paired
    derr=None
    if r['paired'] and c['paired'] and r['source_clips'].get('d') and c['source_clips'].get('d'):
        try:
            DA=audit843.exact_poses(r['source_clips']['d']);DB=audit843.exact_poses(c['source_clips']['d'])
            dn=min(len(DA),len(DB));DA,DB=DA[:dn],DB[:dn]
            thd,_=F.yaw_align(DB,DA);DB2=F.proto_to_exact(DB,thd,DB[0,0],DA[0,0])
            didx=np.arange(0,dn,5);derr=round(float(np.median(np.linalg.norm(DA[didx]-DB2[didx],axis=2))),3)
        except Exception:pass
    return dict(overlap_frames=int(n),joint_err_med=round(float(np.median(err)),3),
                joint_err_p90=round(float(np.percentile(err,90)),3),
                pelvis_err_med=round(float(np.median(err[:,0])),3),def_joint_err_med=derr,
                start_pelvis_y=[round(float(A[0,0,1]),2),round(float(B[0,0,1]),2)],
                end_pelvis_y_fail=round(float(A[-1,0,1]),2))
def one(r):
    cands=[]
    for c in tri:
        if c['key']==r['key'] or c['evidence_fails']:continue
        same_motion=motion(c['key'])==motion(r['key']) and motion(r['key']) is not None
        same_name=c['name']==r['name']
        if not (same_motion or same_name):continue
        tier=0 if (same_motion and same_name and c['frames']>r['frames']) else \
             1 if (same_motion and same_name) else \
             2 if (same_name and c['frames']>r['frames']) else \
             3 if same_name else 4
        cands.append((tier,-c['frames'],c))
    cands.sort(key=lambda x:(x[0],x[1]))
    top=[]
    for tier,_,c in cands[:3]:
        top.append(dict(key=c['key'],name=c['name'],frames=c['frames'],paired=c['paired'],mode=c['mode'],
                        tier=tier,source_clips=c['source_clips'],similarity=similarity(r,c),
                        metrics={k:c['metrics'].get(k) for k in ('end_speed','d_end_speed','pelvis_y_end','d_pelvis_y_end','contact_min')}))
    return dict(key=r['key'],name=r['name'],paired=r['paired'],mode=r['mode'],frames=r['frames'],
                evidence_fails=r['evidence_fails'],classification=r['classification'],
                source_clips=r['source_clips'],reselect_candidate=r.get('reselect_candidate'),candidates=top)
if __name__=='__main__':
    fails=[r for r in tri if r['evidence_fails']]
    print('fails',len(fails),flush=True)
    with mp.Pool(6) as p:out=p.map(one,fails,chunksize=2)
    json.dump(out,open(OUT+'/reselect143.json','w'),indent=1)
    c=collections.Counter()
    for r in out:
        if not r['candidates']:c['no_candidate']+=1;continue
        t=r['candidates'][0];s=t['similarity']
        c[f"tier{t['tier']}"]+=1
        if 'joint_err_med' in s:
            c['err<0.15' if s['joint_err_med']<0.15 else 'err0.15-0.35' if s['joint_err_med']<0.35 else 'err>=0.35']+=1
    print(dict(c))
    for r in out[:15]:
        t=r['candidates'][0] if r['candidates'] else None
        print(r['key'],r['name'],r['frames'],r['evidence_fails'],'->',t['key'] if t else None,t['frames'] if t else None,t['similarity'] if t else None)
