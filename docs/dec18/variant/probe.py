import os,sys,json
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-variant-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17');sys.path.insert(0,H+'/workspace/m-endorphin-tired-dec18')
import audit843 as A
A.EC=OUT+'/exactcache/'; os.makedirs(A.EC,exist_ok=True)
for fp in os.listdir(H+'/workspace/m-endorphin-tired-dec18/fetch'):
    if fp.endswith('.json'): A.FETCH[fp[:-5]]=H+'/workspace/m-endorphin-tired-dec18/fetch/'+fp
MOVES=[('German Suplex 6','A2715F09','03BD1301'),('Powerbomb 4','CECFE9A9','6D8435B2'),('Rocket Kick 1','EDA3F8A7','4E1770AD'),
('Brainbuster 5','89045097','E89C848F'),('Chokeslam 6','DB3E4EA4','91AE3AAD'),('Falcon Arrow 2','6862B15C','1DF3F573'),
('DONOR Pedigree2 tired atk','5AE7C62DA52A4DED','A1732C154952EE3E'),('DONOR SCM2 bothdown','CF83355C2D652F69','2A645B446DD4A47A'),
('DONOR SCM2 collapse','D6FDDA5C314B91B3','21369644687C7750')]
# full hashes from census
import csv
rows=list(csv.DictReader(open(H+'/workspace/m-endorphin-tired-dec18/tired_census.csv')))
by={}
for r in rows: by[r['a_clip'][:8]]=r
for name,ap,dp in MOVES:
 r=by.get(ap); a=r['a_clip'] if r else ap; d=r['d_clip'] if r else dp
 try:
  PA,PB=A.exact_poses(a),A.exact_poses(d)
 except Exception as e:
  print(name,'ERR',repr(e)[:200]); continue
 n=min(len(PA),len(PB)); PA,PB=PA[:n],PB[:n]
 ay,byy=PA[:,0,1],PB[:,0,1]
 # defender impact: first frame after frame30 where by<0.45 sustained 20
 imp=None
 for i in range(30,n-20):
  if (byy[i:i+20]<0.5).all(): imp=i;break
 amin=int(np.argmin(ay[max(0,(imp or 0)-30):(imp or 0)+90]))+max(0,(imp or 0)-30) if imp else int(np.argmin(ay))
 print(f"{name}: n={n} a={a} d={d} def_down@{imp} atk_pelvisY start={ay[0]:.2f} min={ay.min():.2f}@{int(np.argmin(ay))} nearImpactMin={ay[amin]:.2f}@{amin} end={ay[-1]:.2f} | defY start={byy[0]:.2f} end={byy[-1]:.2f} min={byy.min():.2f}")
 print('  atkY every30:',[round(float(x),2) for x in ay[::30]])
 print('  defY every30:',[round(float(x),2) for x in byy[::30]])
