#!/usr/bin/env python3
"""Created tired variants: source core intact through impact (attacker landing
frame), then tired stay-down aftermath from a real donor tired-branch segment,
yaw-aligned + pelvis-anchored at the matched down-state, 50f smoothstep blend
from the frozen landing pose. Defender = full source branch untouched.
Labelled CREATED-VARIANT; trigger (stamina) is OUR system, not file-given."""
import os,sys,json,math
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-variant-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17');sys.path.insert(0,H+'/workspace/m-endorphin-tired-dec18')
import audit843 as A
A.EC=OUT+'/exactcache/'; os.makedirs(A.EC,exist_ok=True)
for fp in os.listdir(H+'/workspace/m-endorphin-tired-dec18/fetch'):
    if fp.endswith('.json'): A.FETCH[fp[:-5]]=H+'/workspace/m-endorphin-tired-dec18/fetch/'+fp

MOVES=[
 dict(name='German Suplex 6',motion=50984,a='A2715F09EDF3C026',d='03BD130198D36955',
      donor='Sweet Chin Music 2 TIRED collapse-prone attacker',donor_a='D6FDDA5C314B91B3',donor_d='21369644687C7750',donor_start=105),
 dict(name='Rocket Kick 1',motion=33029,a='EDA3F8A7069815A0',d='4E1770AD85D44EC3',
      donor='Sweet Chin Music 2 TIRED both-down attacker',donor_a='CF83355C2D652F69',donor_d='2A645B446DD4A47A'),
 dict(name='Brainbuster 5',motion=50870,a='89045097CCF91AF6',d='E89C848F76665625',
      donor='Pedigree 2 TIRED stay-down attacker',donor_a='5AE7C62DA52A4DED',donor_d='A1732C154952EE3E'),
]
def body_yaw(P,f):
    # horizontal pelvis->chest axis; fallback hip line
    v=P[f,1]-P[f,0]; v=np.array([v[0],0,v[2]])
    if np.linalg.norm(v)<0.08:
        v=P[f,9]-P[f,12]; v=np.array([v[0],0,v[2]])
    return math.atan2(v[2],v[0])
def rotY(P,ang,pivot):
    c,s=math.cos(ang),math.sin(ang); Q=P.copy(); Q[...,[0,2]]-=pivot[[0,2]]
    x,z=Q[...,0].copy(),Q[...,2].copy(); Q[...,0]=c*x+s*z; Q[...,2]=-s*x+c*z
    Q[...,[0,2]]+=pivot[[0,2]]; return Q
results=[]
for m in MOVES:
    PA,PB=A.exact_poses(m['a']),A.exact_poses(m['d']); n=min(len(PA),len(PB)); PA,PB=PA[:n],PB[:n]
    DA,DB=A.exact_poses(m['donor_a']),A.exact_poses(m['donor_d']); dn=min(len(DA),len(DB)); DA,DB=DA[:dn],DB[:dn]
    ay=PA[:,0,1]
    # impact/landing: attacker pelvis minimum in middle 20-90% (all three land down then rise fresh)
    lo,hi=int(n*.15),int(n*.9); blend=int(np.argmin(ay[lo:hi]))+lo
    # donor down segment: first frame pelvis<0.30 sustained 30f
    dy=DA[:,0,1]; dstart=None
    for thr in (0.16,0.22,0.30):
        for i in range(dn-30):
            if (dy[i:i+30]<thr).all(): dstart=i;break
        if dstart is not None: break
    if m.get('donor_start') is not None: dstart=m['donor_start']
    seg=DA[dstart:]
    total=n  # defender full source length; aftermath fills blend..n
    after=total-blend
    # resample donor segment to `after` frames (time-stretch labelled)
    idx=np.linspace(0,len(seg)-1,after); i0=np.floor(idx).astype(int); i1=np.minimum(i0+1,len(seg)-1); fr=(idx-i0)[:,None,None]
    donor=seg[i0]*(1-fr)+seg[i1]*fr
    # yaw-align donor body axis to target landing body axis, anchor pelvis to target landing pelvis
    ang=body_yaw(PA,blend)-body_yaw(DA,dstart)
    donor=rotY(donor,ang,DA[dstart,0])
    off=PA[blend,0]-donor[0,0]; off[1]=0.0  # keep donor natural pelvis height (floor-safe)
    donor=donor+off
    # blend 50f smoothstep from frozen landing pose into donor segment
    CA=PA.copy(); BL=50
    for i in range(after):
        t=min(1.0,i/BL); w=t*t*(3-2*t)
        CA[blend+i]=PA[blend]*(1-w)+donor[i]*w
    # bone-length correction during blend: enforce donor segment lengths pelvis-outward
    PARENT={1:0,2:1,3:1,4:3,5:4,6:1,7:6,8:7,9:0,10:9,11:10,12:0,13:12,14:13}
    for i in range(BL):
        f=blend+i
        for j in range(1,15):
            p=PARENT[j]; v=CA[f,j]-CA[f,p]; L=np.linalg.norm(v)
            want=np.linalg.norm(donor[i,j]-donor[i,p])
            if L>1e-6: CA[f,j]=CA[f,p]+v/L*want
    CA[blend:,...,1]=np.maximum(CA[blend:,...,1],-0.05)  # floor clamp, created aftermath only
    # metrics
    sep=np.linalg.norm(CA[:,0]-PB[:,0],axis=1)
    js=np.linalg.norm(np.diff(CA,axis=0),axis=2).max()*60
    js_blend=np.linalg.norm(np.diff(CA[blend-1:blend+BL+1],axis=0),axis=2).max()*60
    # limb-length deviation during blend vs source landing pose
    pairs=[(1,2),(3,4),(4,5),(6,7),(7,8),(9,10),(10,11),(12,13),(13,14)]
    dev=max(abs(np.linalg.norm(CA[blend+i,p]-CA[blend+i,q])-np.linalg.norm(PA[blend,p]-PA[blend,q]))
            for i in range(BL) for p,q in pairs)
    r=dict(name=m['name'],motion=m['motion'],a=m['a'],d=m['d'],frames=n,blend_frame=blend,
           atk_pelvis_y_landing=round(float(ay[blend]),3),atk_pelvis_y_fresh_end=round(float(ay[-1]),3),
           atk_pelvis_y_created_end=round(float(CA[-1,0,1]),3),def_pelvis_y_end=round(float(PB[-1,0,1]),3),
           donor=m['donor'],donor_a=m['donor_a'],donor_seg_start=dstart,donor_seg_frames=len(seg),
           aftermath_frames=after,donor_time_stretch=round(after/len(seg),2),
           pelvis_sep_min_aftermath=round(float(sep[blend:].min()),3),
           max_joint_speed_created=round(float(js),2),max_joint_speed_blend=round(float(js_blend),2),
           max_limb_len_dev_blend_m=round(float(dev),3),min_y_created=round(float(CA[...,1].min()),3))
    results.append(r); print(json.dumps(r))
    np.savez(f"{OUT}/created_{m['motion']}.npz",atk=CA.astype(np.float32),def_=PB.astype(np.float32),
             fresh_atk=PA.astype(np.float32),meta=json.dumps(r))
json.dump(results,open(OUT+'/created_variants.json','w'),indent=1)
