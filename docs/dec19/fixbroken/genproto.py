import os,sys,json
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-fixbroken-dec19/protocache'
os.makedirs(OUT,exist_ok=True)
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18');sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
sys.path.insert(0,H+'/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
import audit843,batch_pipeline as bp
def one(cid):
    f=OUT+'/'+cid+'.npz'
    if os.path.exists(f):return cid,'cached'
    try:
        clip=audit843.load(cid);poses,opp=bp.clip_poses(clip)
        np.savez_compressed(f,poses=poses,has_opp=np.array(opp is not None),
                            opp_place=opp[0] if opp else np.zeros(3),opp_yaw=np.array(opp[1] if opp else 0.0))
        return cid,'ok'
    except Exception as e:return cid,'err:'+repr(e)[:120]
if __name__=='__main__':
    batch=json.load(open(H+'/workspace/m-endorphin-facing-rebuild-dec19/batch1_results.json'))['entries']
    GC=H+'/workspace/m-endorphin-guideconv-dec17/cache/'
    cids=sorted({c for r in batch for c in r['source_clips'].values() if not os.path.exists(GC+c+'.npz')})
    # also setup28/down15/gate143 paired clips
    import csv
    for fn in ('broken_setup_unresolved28','broken_down_orbit_fail','broken_evidence_gate_fail143'):
        for row in csv.DictReader(open(H+f'/workspace/m-endorphin-census-dec19/{fn}.csv')):
            for k in ('a_clip','d_clip'):
                c=row.get(k)
                if c and not os.path.exists(GC+c+'.npz'):cids.append(c)
    cids=sorted(set(cids));print('clips',len(cids),flush=True)
    with mp.Pool(6) as p:out=p.map(one,cids,chunksize=2)
    import collections;print(collections.Counter(s.split(':')[0] for _,s in out))
    print([x for x in out if x[1].startswith('err')][:10])
