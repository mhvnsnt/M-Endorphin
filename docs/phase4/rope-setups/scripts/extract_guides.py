#!/usr/bin/env python3
"""Extract playable3d/guides.js-format guides from REAL held 2K clips only.
Singles: frames[{t,a}]. Pairs: defender placed by attacker J_Opponent
frame-0 p [x,-y,-z] + yaw rotation (Lane E facing fix), frames[{t,a,d}].
15 Hz downsample like playable3d/guides.js. No hand-tooled poses."""
import json,os,sys,math,hashlib
sys.path.insert(0,os.path.expanduser('~/workspace/m-endorphin-phase3/guide-bulk/scripts'))
from guide_lib import Rig,pose_at,to_proto,opp_placement_yaw,rotate_yaw,sample_track
import numpy as np
rig=Rig(); CONV='/tmp/rope-setups/converted'; OUT='/tmp/rope-setups/guides'
def load(stem): return json.load(open(f'{CONV}/{stem}.json'))
def poses(clip):
 return [pose_at(rig,clip,f)[0] for f in range(clip['_retarget']['frames'])]
def facing(p):
 left=p['shL']-p['shR']; left[1]=0; n=np.linalg.norm(left)
 if n<1e-6: return np.array([0.,0,1])
 return np.cross(left/n,[0,1,0])
def ang(a,b):
 return round(float(np.degrees(np.arccos(np.clip(np.dot(a/np.linalg.norm(a),b/np.linalg.norm(b)),-1,1)))),1)
def guide(key,atk_stem,def_stem,label):
 atk=load(atk_stem); pa=poses(atk); fps=atk['fps']; n=len(pa)
 entry={'name':atk['_retarget']['move_name'],'move_id':f"motion_{atk['_retarget']['source_motion_id']}",
  'label':label,'source_clip_attacker':atk_stem,'source_file':atk['_retarget']['source_file'],
  'frames_source':n,'fps_source':fps}
 transforms={'a':(np.zeros(3),0.0)}; allposes={'a':pa}
 if def_stem:
  dfn=load(def_stem); pd=poses(dfn); assert len(pd)==n,(len(pd),n)
  placement,yaw=opp_placement_yaw(atk)
  mode='defender_at_attacker_j_opponent_frame0_yaw_rotated'
  if placement is None:
   placement,yaw=opp_placement_yaw(dfn); mode='attacker_at_defender_j_opponent_frame0_yaw_rotated'
   transforms={'a':(-placement,yaw),'d':(np.zeros(3),0.0)}
  else: transforms['d']=(placement,yaw)
  entry.update(source_clip_defender=def_stem,alignment_mode=mode,
   relative_pos=[round(float(x),4) for x in placement],relative_yaw_deg=round(math.degrees(yaw),1))
  allposes['d']=pd
  # facing check frame0 placed
  A=rotate_yaw(pa[0],*transforms['a']); D=rotate_yaw(pd[0],*transforms['d'])
  entry['facing_check']={'attacker_facing_vs_direction_to_defender_deg':ang(facing(A),D['pelvis']-A['pelvis']),
   'defender_facing_vs_direction_to_attacker_deg':ang(facing(D),A['pelvis']-D['pelvis']),
   'basis':'shoulder-axis facing at source frame 0 after J_Opponent yaw rotation'}
  # closest contact
  best=(9e9,None,None)
  for f in range(n):
   A=rotate_yaw(pa[f],*transforms['a']); D=rotate_yaw(pd[f],*transforms['d'])
   for aj in ('head','chest','haL','haR','kneeL','kneeR','footL','footR'):
    for dj in ('pelvis','chest','head'):
     d=float(np.linalg.norm(A[aj]-D[dj]))
     if d<best[0]: best=(d,f,f'{aj}->{dj}')
  entry['contact']={'min_dist_m':round(best[0],4),'min_frame':best[1],'pair':best[2]}
 frames=[]
 for f in list(range(0,n,4))+([] if (n-1)%4==0 else [n-1]):
  fr={'t':round(f/fps,4)}
  for actor,ps in allposes.items():
   placed=rotate_yaw(ps[f],*transforms[actor])
   fr[actor]={j:to_proto(placed[j]) for j in placed}
  frames.append(fr)
 entry['frames']=frames
 pelv=np.array([to_proto(p['pelvis']) for p in pa])
 entry['measured']={'attacker_pelvis_y_min':round(float(pelv[:,1].min()),3),
  'attacker_pelvis_y_max':round(float(pelv[:,1].max()),3),
  'attacker_pelvis_y_end':round(float(pelv[-1,1]),3),
  'attacker_travel_m':round(float(np.linalg.norm(pelv-pelv[0],axis=1).max()),3)}
 return key,entry
if __name__=='__main__':
 spec=json.load(open('/tmp/rope-setups/scripts/guide_spec.json'))
 guides={}
 for s in spec:
  k,e=guide(s['key'],s['atk'],s.get('def'),s['label']); guides[k]=e
  print(k,e['name'],e['move_id'],'frames',len(e['frames']),e['measured'],e.get('contact'),e.get('facing_check'))
 os.makedirs(OUT,exist_ok=True)
 json.dump(guides,open(f'{OUT}/guides.json','w'))
 js='// REAL held WWE 2K26 clips only (file-given names, motion ids in each entry).\n// Extracted '+ '2026-12-15 rope-setups lane; 15 Hz; guide space x forward, y up, z right.\nwindow.ROPE_GUIDES='+json.dumps(guides,separators=(',',':'))+';\n'
 open(f'{OUT}/rope_guides.js','w').write(js)
 print('wrote',len(guides),'guides',len(js),'bytes sha256',hashlib.sha256(js.encode()).hexdigest())
