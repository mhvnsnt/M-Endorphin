import json,os,sys,math
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-tired-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17');sys.path.insert(0,H+'/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
import audit843 as A, batch_pipeline as bp
A.EC=OUT+'/exactcache/'
for fp in os.listdir(OUT+'/fetch'):
    if fp.endswith('.json'): A.FETCH[fp[:-5]]=OUT+'/fetch/'+fp
MAPS=json.load(open(H+'/workspace/top-rope-anim26-22/tools/k26_universal_bone_maps.json'))
MS_OPP=np.array(MAPS['bones']['J_Opponent']); OPP='7297B62FB3E082CB'
def opp_of(cid):
    raw=json.load(open(OUT+'/fetch/'+cid+'.json')); bones={x['hash']:x for x in raw['bones']}
    ob=bones[OPP]; o=np.array(ob['t'][0],float)*0.01
    q=np.array(ob['q'][0],float)[[1,2,3,0]] @ MS_OPP.T
    return np.array([o[0],-o[1],-o[2]]),2*math.atan2(q[1],q[3]),ob['t'][0],ob['q'][0]
def c2proto(P): return np.stack([-P[...,0],P[...,1]-1.03597,-P[...,2]],axis=-1)
def proto2c(P): return np.stack([-P[...,0],P[...,1]+1.03597,-P[...,2]],axis=-1)
for atk,dfn in [('D6E2EA5C3134E52B','2151A64468935A38'),('2151A64468935A38','D6E2EA5C3134E52B'),
                ('D6FDDA5C314B91B3','21369644687C7750'),('21369644687C7750','D6FDDA5C314B91B3')]:
    CA,CB=A.exact_poses(atk),A.exact_poses(dfn)
    place,yaw,t0,q0=opp_of(atk)
    CBp=proto2c(bp.place_defender_jopp(c2proto(CB),(place,yaw)))
    n=min(len(CA),len(CBp));a,b=CA[:n],CBp[:n]
    d=np.linalg.norm(a[:,:,None,:]-b[:,None,:,:],axis=3);closest=d.min(axis=(1,2))
    sep=np.linalg.norm(a[:,0]-b[:,0],axis=1)
    to=b[0,0]-a[0,0];to[1]=0;nn=np.linalg.norm(to)
    fa=np.degrees(np.arccos(np.clip(np.dot(A.facing(a),to/nn),-1,1)));fd=np.degrees(np.arccos(np.clip(np.dot(A.facing(b),-to/nn),-1,1)))
    print(atk[:8],'->',dfn[:8],'opp_t0',t0,'place',place.round(3),'yaw',round(math.degrees(yaw),1),
          'sep0',round(float(sep[0]),3),'pelvis_sep_min',round(float(sep.min()),3),
          'contact_min',round(float(closest.min()),3),'contact_med',round(float(np.median(closest)),3),
          'face0',[round(float(fa),1),round(float(fd),1)],'Aend',round(float(a[-1,0,1]),3),'Dend',round(float(b[-1,0,1]),3))
