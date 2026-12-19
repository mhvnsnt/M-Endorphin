import os,sys,json,math
import numpy as np
H=os.path.expanduser('~')
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18');sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
sys.path.insert(0,H+'/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
import triage as T,audit843,batch_pipeline as bp
audit843.EC=H+'/workspace/m-endorphin-moreperfect-dec18/exactcache/'
def track(cid,name):
    clip=audit843.load(cid);tr=clip['performers'][0]['tracks'];F=clip['_retarget']['frames']
    if name not in tr: return None,None,F
    q,p=bp.sample_batched(tr[name],np.arange(F,dtype=float));return q,p,F
for key,a,d in [('Famouser','5266E34CE090F364','5D22A7671D8EA5B7'),('Dropkick','3EB55F8EF1C64013','1FA3FB741881EF60'),('TBD1283','21DB23386C852B0B','8173D73015F33FBA')]:
    print('\n',key)
    for side,cid,other in [('a',a,d),('d',d,a)]:
        q,p,F=track(cid,'J_Opponent');qa,pa,_=track(cid,'J_anim_origin');qr,pr,_=track(cid,'J_Root')
        clip=audit843.load(cid);perf=clip['performers'][0]
        rq,rp=bp.sample_batched(perf['_root'],np.arange(F,dtype=float))
        P=audit843.exact_poses(cid)
        print(side,cid,'F',F)
        if p is not None: print(' opp p f0/mid/end',np.round(p[0],3),np.round(p[F//2],3),np.round(p[-1],3),'range',np.round(p.max(0)-p.min(0),3),'opp q yaw f0/end',round(math.degrees(2*math.atan2(q[0,1],q[0,3])),1),round(math.degrees(2*math.atan2(q[-1,1],q[-1,3])),1))
        if pa is not None: print(' animorig p f0/mid/end',np.round(pa[0],3),np.round(pa[F//2],3),np.round(pa[-1],3),'range',np.round(pa.max(0)-pa.min(0),3))
        print(' root p f0/end',np.round(rp[0],3),np.round(rp[-1],3),'root yaw f0/end',round(math.degrees(2*math.atan2(rq[0,1],rq[0,3])),1),round(math.degrees(2*math.atan2(rq[-1,1],rq[-1,3])),1),'pelvis f0/end',np.round(P[0,0],3),np.round(P[-1,0],3))
