import json,os,math
import numpy as np
HOME=os.path.expanduser('~');OUT=HOME+'/workspace/m-endorphin-orbit-fix-dec17'
JOINTS=['pelvis','chest','head','shL','elL','haL','shR','elR','haR','hipL','kneeL','footL','hipR','kneeR','footR']
JI={j:i for i,j in enumerate(JOINTS)}
CC=HOME+'/workspace/m-endorphin-exact-rebuild-dec17/clipcache/'
def axis_fix(P,yaw):
    """Rotate about body's OWN pelvis axis by relative root yaw.
    joints = pelvis(t) + R(-(yaw-yaw0)) * (joint - pelvis(t))  [XZ]
    Pelvis path = source hips translation, untouched. No orbit."""
    yaw=np.unwrap(np.asarray(yaw,float)); a=-(yaw-yaw[0])
    c=np.cos(a)[:,None];s=np.sin(a)[:,None]
    pel=P[:,JI['pelvis']]
    Q=P.copy();Q[...,[0,2]]-=pel[:,None,[0,2]]
    x,z=Q[...,0].copy(),Q[...,2].copy()
    Q[...,0]=c*x+s*z;Q[...,2]=-s*x+c*z
    Q[...,[0,2]]+=pel[:,None,[0,2]]
    return Q
def origin_fix(P,yaw):
    a=-np.asarray(yaw,float);c=np.cos(a)[:,None];s=np.sin(a)[:,None]
    o=P.copy();x,z=P[...,0].copy(),P[...,2].copy()
    o[...,0]=c*x+s*z;o[...,2]=-s*x+c*z;return o
def orbit_metrics(A,B):
    rel=A[:,JI['pelvis']]-B[:,JI['pelvis']]
    ang=np.unwrap(np.arctan2(rel[:,2],rel[:,0]))
    orbit=float(np.degrees(np.abs(np.diff(ang)).sum()))
    path=float(np.linalg.norm(np.diff(A[:,JI['pelvis']][:,[0,2]],axis=0),axis=1).sum())
    pathB=float(np.linalg.norm(np.diff(B[:,JI['pelvis']][:,[0,2]],axis=0),axis=1).sum())
    d=np.linalg.norm(A[:,:,None,:]-B[:,None,:,:],axis=3)
    return orbit,path,pathB,float(np.median(d.min(axis=(1,2))))
if __name__=='__main__':
    s=open(HOME+'/workspace/m-endorphin-fullanim-dec17/guides_fullanim.js').read()
    reg=json.loads(s[s.index('={')+1:s.rindex('}')+1])
    out={};audit=[]
    for k,g in reg.items():
        if g['name']=='School Boy 1': continue
        sc=g['source_clips']
        A=np.load(CC+sc['a']+'.npz');B=np.load(CC+sc['d']+'.npz')
        PA0,PB0=A['poses'].astype(float),B['poses'].astype(float)
        n=min(len(PA0),len(PB0));PA0,PB0=PA0[:n],PB0[:n]
        ya,yb=A['root_yaw'][:n],B['root_yaw'][:n]
        PA,PB=axis_fix(PA0,ya),axis_fix(PB0,yb)
        OA,OB=origin_fix(PA0,ya),origin_fix(PB0,yb)
        om=orbit_metrics(OA,OB);am=orbit_metrics(PA,PB);rm=orbit_metrics(PA0,PB0)
        origin=PA[0,JI['pelvis']].copy();origin[1]=0
        idx=list(range(0,n,2))
        if idx[-1]!=n-1:idx.append(n-1)
        frames=[{'t':round(f/60,4),
          'a':{j:[round(float(x),3) for x in (PA[f,JI[j]]-origin)] for j in JOINTS},
          'd':{j:[round(float(x),3) for x in (PB[f,JI[j]]-origin)] for j in JOINTS}} for f in idx]
        gg=dict(g);gg['frames']=frames;gg['alignment_mode']='exact_root_yaw_own_axis'
        out[k]=gg
        audit.append(dict(name=g['name'],key=k,frames=n,
          orbit_origin_deg=round(om[0]),orbit_axis_deg=round(am[0]),orbit_raw_deg=round(rm[0]),
          atk_path_origin_m=round(om[1],2),atk_path_axis_m=round(am[1],2),
          contact_origin_m=round(om[3],3),contact_axis_m=round(am[3],3)))
        print(audit[-1])
    json.dump(audit,open(OUT+'/picks_orbit_audit.json','w'),indent=1)
    with open(OUT+'/guides_axis.js','w') as f:
        f.write('window.GUIDES_AXIS='+json.dumps(out,separators=(',',':'))+';\n')
    print('wrote',len(out))
