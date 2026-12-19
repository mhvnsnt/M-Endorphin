import json,os,sys,math,collections
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~')
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17');sys.path.insert(0,H+'/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
import audit843 as A
A.EC=H+'/workspace/m-endorphin-pinorbit-dec18/exactcache/'
import importlib.util
spec=importlib.util.spec_from_file_location('triage',H+'/workspace/m-endorphin-moreperfect-dec18/triage.py')
tr=importlib.util.module_from_spec(spec); spec.loader.exec_module(tr)
A.EC=H+'/workspace/m-endorphin-pinorbit-dec18/exactcache/'; tr.audit843.EC=A.EC
def met(CA,CB):
    n=min(len(CA),len(CB));a,b=CA[:n],CB[:n]
    d=np.linalg.norm(a[:,:,None,:]-b[:,None,:,:],axis=3);cl=d.min(axis=(1,2))
    sep=np.linalg.norm(a[:,0]-b[:,0],axis=1)
    rel=a[:,0]-b[:,0];ang=np.unwrap(np.arctan2(rel[:,2],rel[:,0]))
    return [float(cl.min()),float(np.median(cl)),float(sep[0]),float(sep.min()),float(np.degrees(np.abs(np.diff(ang)).sum()))]
def one(r):
    try:
        sc=r['source_clips']; opp,yaw,src=tr.opp_of(sc['a'])
        if opp is None: return None
        CA,CB=A.exact_poses(sc['a']),A.exact_poses(sc['d'])
        B=CB.copy(); B[...,0]+=opp[2]; B[...,2]+=opp[0]
        return dict(name=r['name'],yaw=yaw,src=src,raw=met(CA,CB),tri=met(CA,tr.place(CB,(opp,yaw))),ton=met(CA,B))
    except Exception as e: return dict(name=r['name'],error=repr(e)[:120])
if __name__=='__main__':
    res=json.load(open(H+'/workspace/m-endorphin-source-physics-dec17/gate_all_results.json'))
    ok=[r for r in res if r['status']=='ok' and r['paired'] and (r['mode'] or '').startswith(('defender_at_attacker','def_at_atk'))]
    print('entries',len(ok),flush=True)
    sample=ok[::max(1,len(ok)//150)][:150]
    with mp.Pool(6) as p: rows=[x for x in p.map(one,sample,chunksize=4) if x]
    json.dump(rows,open(H+'/workspace/m-endorphin-pinorbit-dec18/place_test.json','w'),indent=1)
    good=[r for r in rows if 'error' not in r]
    print('tested',len(good),'errors',len(rows)-len(good))
    for k in ('raw','tri','ton'):
        cm=np.array([r[k][0] for r in good]);med=np.array([r[k][1] for r in good]);sep0=np.array([r[k][2] for r in good]);orb=np.array([r[k][4] for r in good])
        print(k,'contact_min med',round(float(np.median(cm)),3),'<=.35',int((cm<=.35).sum()),'/',len(good),'contact_med med',round(float(np.median(med)),3),'sep0 med',round(float(np.median(sep0)),3),'orbit med',round(float(np.median(orb))))
    print('yaw buckets',collections.Counter(round(math.degrees(r['yaw']))//30*30 for r in good))
    print('ton contact < tri',sum(r['ton'][0]<r['tri'][0]-0.02 for r in good),'tri < ton',sum(r['tri'][0]<r['ton'][0]-0.02 for r in good))
    for r in good[:12]: print(r['name'][:42],'yaw',round(math.degrees(r['yaw'])),'raw',np.round(r['raw'],3),'tri',np.round(r['tri'],3),'ton',np.round(r['ton'],3))
