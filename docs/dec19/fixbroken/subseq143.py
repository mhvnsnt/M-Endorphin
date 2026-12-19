import os,sys,json,math,collections
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-fixbroken-dec19'
sys.path.insert(0,OUT);import fixlib as F
audit843=F.audit843
res=json.load(open(OUT+'/reselect143.json'))
def pose_rel(P):return P-P[:,0:1,:]
def best_offset(A,B):
    # A fail segment, B candidate complete; pose-only (pelvis-relative), yaw from frame0 align at offset
    nA,nB=len(A),len(B)
    if nB<nA: # still compare overlap at offsets of A
        pass
    best=None
    step=5
    offs=list(range(0,max(1,nB-nA+1),step)) if nB>=nA else [0]
    if offs[-1]!=max(0,nB-nA):offs.append(max(0,nB-nA))
    for off in offs:
        Bb=B[off:off+nA];m=min(nA,len(Bb))
        if m<10:continue
        th,_=F.yaw_align(Bb,A)
        B2=F.proto_to_exact(Bb,th,Bb[0,0],A[0,0])
        idx=np.arange(0,m,5)
        err=np.linalg.norm(pose_rel(A[idx])-pose_rel(B2[idx]),axis=2)
        med=float(np.median(err))
        if best is None or med<best[0]:best=(med,off,float(np.percentile(err,90)))
    # refine around best
    if best and nB>=nA:
        for off in range(max(0,best[1]-4),min(nB-nA,best[1]+4)+1):
            Bb=B[off:off+nA];th,_=F.yaw_align(Bb,A);B2=F.proto_to_exact(Bb,th,Bb[0,0],A[0,0])
            idx=np.arange(0,nA,5);err=np.linalg.norm(pose_rel(A[idx])-pose_rel(B2[idx]),axis=2)
            med=float(np.median(err))
            if med<best[0]:best=(med,off,float(np.percentile(err,90)))
    return dict(pose_err_med=round(best[0],3),offset=best[1],pose_err_p90=round(best[2],3)) if best else None
def one(r):
    out=[]
    for c in r['candidates'][:2]:
        try:
            A=audit843.exact_poses(r['source_clips'].get('a'));B=audit843.exact_poses(c['source_clips'].get('a'))
            s=best_offset(A,B)
            ds=None
            if r['paired'] and c['paired'] and r['source_clips'].get('d') and c['source_clips'].get('d'):
                DA=audit843.exact_poses(r['source_clips']['d']);DB=audit843.exact_poses(c['source_clips']['d'])
                ds=best_offset(DA,DB)
            out.append(dict(key=c['key'],tier=c['tier'],frames=c['frames'],subseq=s,def_subseq=ds))
        except Exception as e:out.append(dict(key=c['key'],error=repr(e)[:120]))
    return dict(key=r['key'],name=r['name'],frames=r['frames'],evidence_fails=r['evidence_fails'],cands=out)
if __name__=='__main__':
    with mp.Pool(6) as p:out=p.map(one,res,chunksize=2)
    json.dump(out,open(OUT+'/subseq143.json','w'),indent=1)
    c=collections.Counter()
    for r in out:
        if not r['cands'] or 'subseq' not in r['cands'][0] or not r['cands'][0]['subseq']:c['none']+=1;continue
        e=r['cands'][0]['subseq']['pose_err_med']
        c['err<0.12' if e<0.12 else 'err0.12-0.25' if e<0.25 else 'err0.25-0.4' if e<0.4 else 'err>=0.4']+=1
    print(dict(c))
    for r in out[:20]:print(r['key'],r['name'],r['frames'],r['cands'][:1])
