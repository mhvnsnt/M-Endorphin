#!/usr/bin/env python3
"""Pair + source-exact gate Pedigree/SCM clips fetched from mhvnsnt/Bannon.
FK = audit843.exact_poses (file hierarchy root+hipsLocal+tracks). Joint err 0 by construction.
Pairing: same motion+frames; assignment scored by contact_min + face0 + end-state sanity.
Gate: same thresholds as gate_all.py."""
import json, os, sys, itertools, math
import numpy as np
H=os.path.expanduser('~'); OUT=H+'/workspace/m-endorphin-tired-dec18'
os.makedirs(OUT+'/exactcache',exist_ok=True)
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
import audit843 as A
A.EC=OUT+'/exactcache/'
for fp in os.listdir(OUT+'/fetch'):
    if fp.endswith('.json'): A.FETCH[fp[:-5]]=OUT+'/fetch/'+fp
# F749 local held copy (.jgz in exact-rebuild fetch) already in A.FETCH
JOINTS=A.JOINTS; JI=A.JI

def quality(P):
    vel=np.linalg.norm(np.diff(P,axis=0),axis=2)*60
    return dict(max_joint_speed=round(float(vel.max()),2),min_y=round(float(P[...,1].min()),3),
      end_speed=round(float(np.linalg.norm(P[-1,0]-P[-6,0])*12),2),
      pelvis_y0=round(float(P[0,0,1]),3),pelvis_y_end=round(float(P[-1,0,1]),3),
      head_y0=round(float(P[0,JI['head'],1]),3),head_y_end=round(float(P[-1,JI['head'],1]),3),
      foot_max_y=round(float(max(P[:,JI['footL'],1].max(),P[:,JI['footR'],1].max())),3),
      pelvis_min_y=round(float(P[:,0,1].min()),3))

def pair_metrics(CA,CB):
    n=min(len(CA),len(CB)); CA,CB=CA[:n],CB[:n]
    d=np.linalg.norm(CA[:,:,None,:]-CB[:,None,:,:],axis=3); closest=d.min(axis=(1,2))
    rel=CA[:,0]-CB[:,0]; ang=np.unwrap(np.arctan2(rel[:,2],rel[:,0]))
    to=CB[0,0]-CA[0,0]; to[1]=0; nn=np.linalg.norm(to); tou=to/nn if nn>1e-9 else to
    fa=float(np.degrees(np.arccos(np.clip(np.dot(A.facing(CA),tou),-1,1)))) if nn>1e-9 else None
    fd=float(np.degrees(np.arccos(np.clip(np.dot(A.facing(CB),-tou),-1,1)))) if nn>1e-9 else None
    q=dict(quality(CA),**{'d_'+k:v for k,v in quality(CB).items()})
    m=dict(contact_median=round(float(np.median(closest)),3),contact_min=round(float(closest.min()),3),
      orbit_deg=round(float(np.degrees(np.abs(np.diff(ang)).sum()))),
      face0=[round(fa,1) if fa is not None else None,round(fd,1) if fd is not None else None],
      sep0=round(float(nn),3),pelvis_sep_min=round(float(np.linalg.norm(CA[:,0]-CB[:,0],axis=1).min()),3),**q)
    fails=[]
    if m['contact_min']>0.35: fails.append('no_contact')
    if max(m['max_joint_speed'],m['d_max_joint_speed'])>20: fails.append('joint_speed')
    if min(m['min_y'],m['d_min_y'])<-0.10: fails.append('below_floor')
    if max(m['end_speed'],m['d_end_speed'])>3: fails.append('end_unsettled')
    if m['pelvis_sep_min']<0.18: fails.append('pelvis_penetration')
    return m,fails

MOTIONS={50051:'Sweet Chin Music 2',50334:'Pedigree 2',50416:'Pedigree 4',50734:'Pedigree 3'}
B=H+'/workspace/bannon/work/Bannon-game/assets/moves/2k26/'
cm=json.load(open(B+'animit-clip-map.json'))['rows']
results=[]
for mot,name in MOTIONS.items():
    clips=[r for r in cm if r['motion_id']==mot]
    poses={}
    for r in clips:
        cid=r['clip_id'].upper()
        try:
            poses[cid]=A.exact_poses(cid)
            print(mot,cid,'frames',len(poses[cid]),quality(poses[cid]),flush=True)
        except Exception as e:
            print(mot,cid,'ERROR',repr(e)[:200],flush=True)
    # all same-frame pairings, score contact_min (pairing evidence)
    byf={}
    for r in clips: byf.setdefault(r['frames'],[]).append(r['clip_id'].upper())
    for frames,ids in sorted(byf.items()):
        for x,y in itertools.combinations(ids,2):
            if x not in poses or y not in poses: continue
            m,fails=pair_metrics(poses[x],poses[y])
            m2,fails2=pair_metrics(poses[y],poses[x])
            results.append(dict(motion_id=mot,name=name,frames=frames,a=x,d=y,metrics=m,fails=fails,
                                swapped_face0=m2['face0']))
            print(' PAIR',mot,frames,x[:8],y[:8],'contact_min',m['contact_min'],'face0',m['face0'],
                  'Aend',m['pelvis_y_end'],'Dend',m['d_pelvis_y_end'],'fails',fails,flush=True)
json.dump(results,open(OUT+'/pair_gate_results.json','w'),indent=1)
print('pairs evaluated',len(results))
