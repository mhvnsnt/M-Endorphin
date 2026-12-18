#!/usr/bin/env python3
import json,glob,os,sys,math,collections
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-source-physics-dec17'
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
from audit843 import exact_poses,JOINTS,JI,facing
def load_reg():
 reg={}
 for fp in sorted(glob.glob(H+'/workspace/m-endorphin-batch/playable3d/guides*.js')):
  s=open(fp).read(); reg.update(json.loads(s[s.index('={')+1:s.rindex('}')+1]))
 return reg
def quality(P):
 # P frames x joints x3 at 60Hz
 vel=np.linalg.norm(np.diff(P,axis=0),axis=2)*60
 pelvis=P[:,0]
 return dict(max_joint_speed=round(float(vel.max()) if len(vel) else 0,2),
  min_y=round(float(P[...,1].min()),3),
  end_speed=round(float(np.linalg.norm(P[-1,0]-P[-6,0])*12) if len(P)>6 else 0,2),
  pelvis_y0=round(float(pelvis[0,1]),3),pelvis_y_end=round(float(pelvis[-1,1]),3))
def one(item):
 k,g=item
 try:
  sc=g.get('source_clips') or {}
  if not sc.get('a'): return dict(key=k,name=g.get('name'),status='no_source_clips',mode=g.get('alignment_mode'))
  CA=exact_poses(sc['a']); CB=exact_poses(sc['d']) if sc.get('d') else None
  paired=CB is not None and bool(g['frames'] and g['frames'][0].get('d'))
  if paired:
   n=min(len(CA),len(CB));CA,CB=CA[:n],CB[:n]
   d=np.linalg.norm(CA[:,:,None,:]-CB[:,None,:,:],axis=3);closest=d.min(axis=(1,2))
   rel=CA[:,0]-CB[:,0];ang=np.unwrap(np.arctan2(rel[:,2],rel[:,0]))
   to=CB[0,0]-CA[0,0];to[1]=0;nn=np.linalg.norm(to);to=to/nn if nn>1e-9 else to
   fa=float(np.degrees(np.arccos(np.clip(np.dot(facing(CA),to),-1,1)))) if nn>1e-9 else None
   fd=float(np.degrees(np.arccos(np.clip(np.dot(facing(CB),-to),-1,1)))) if nn>1e-9 else None
   q=dict(quality(CA),**{'d_'+x:y for x,y in quality(CB).items()})
   m=dict(contact_median=round(float(np.median(closest)),3),contact_min=round(float(closest.min()),3),
    orbit_deg=round(float(np.degrees(np.abs(np.diff(ang)).sum()))),face0=[round(fa,1) if fa is not None else None,round(fd,1) if fd is not None else None],
    sep0=round(float(nn),3),pelvis_sep_min=round(float(np.linalg.norm(CA[:,0]-CB[:,0],axis=1).min()),3),**q)
   fails=[]
   if m['contact_min']>0.35:fails.append('no_contact')
   if max(m['max_joint_speed'],m['d_max_joint_speed'])>20:fails.append('joint_speed')
   if min(m['min_y'],m['d_min_y'])<-0.10:fails.append('below_floor')
   if max(m['end_speed'],m['d_end_speed'])>3:fails.append('end_unsettled')
   if m['pelvis_sep_min']<0.18:fails.append('pelvis_penetration')
   return dict(key=k,name=g.get('name'),status='ok',paired=True,frames=int(n),mode=g.get('alignment_mode'),metrics=m,fails=fails,source_clips=sc)
  else:
   q=quality(CA);fails=[]
   if q['max_joint_speed']>20:fails.append('joint_speed')
   if q['min_y']<-0.10:fails.append('below_floor')
   if q['end_speed']>3:fails.append('end_unsettled')
   return dict(key=k,name=g.get('name'),status='ok',paired=False,frames=int(len(CA)),mode=g.get('alignment_mode'),metrics=q,fails=fails,source_clips=sc)
 except Exception as e:
  return dict(key=k,name=g.get('name'),status='error',error=repr(e)[:200],mode=g.get('alignment_mode'),source_clips=g.get('source_clips'))
if __name__=='__main__':
 reg=load_reg();print('registry',len(reg),flush=True)
 with mp.Pool(6) as p: res=p.map(one,list(reg.items()),chunksize=16)
 json.dump(res,open(OUT+'/gate_all_results.json','w'),indent=1)
 ok=[r for r in res if r['status']=='ok'];err=[r for r in res if r['status']=='error'];nos=[r for r in res if r['status']=='no_source_clips']
 paired=[r for r in ok if r['paired']];sing=[r for r in ok if not r['paired']]
 print('ok',len(ok),'paired',len(paired),'singles',len(sing),'errors',len(err),'no_source',len(nos))
 print('pass',sum(1 for r in ok if not r['fails']),'fail',sum(1 for r in ok if r['fails']))
 print('paired pass',sum(1 for r in paired if not r['fails']),'singles pass',sum(1 for r in sing if not r['fails']))
 print('fail reasons',collections.Counter(f for r in ok for f in r['fails']))
 print('errors sample',err[:10]);print('no_source',[r['name'] for r in nos])
