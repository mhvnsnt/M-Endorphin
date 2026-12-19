import os,sys,json
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-lane4-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
import audit843 as A
A.EC=OUT+'/exactcache/'
for fp in os.listdir(H+'/workspace/m-endorphin-tired-dec18/fetch'):
 if fp.endswith('.json'): A.FETCH[fp[:-5]]=H+'/workspace/m-endorphin-tired-dec18/fetch/'+fp
def orbit(a,d,label):
 PA,PB=A.exact_poses(a),A.exact_poses(d);n=min(len(PA),len(PB));PA,PB=PA[:n],PB[:n]
 rel=PA[:,0]-PB[:,0]; sep=np.linalg.norm(rel,axis=1)
 ang=np.unwrap(np.arctan2(rel[:,2],rel[:,0]))
 # angular travel in last half (fall/pin phase) and total, weighted when sep<1.2
 for name,sl in [('total',slice(None)),('last_half',slice(n//2,None))]:
  da=np.abs(np.diff(ang[sl])); m=sep[sl][:-1]<1.2
  print(label,name,'ang_travel_deg',round(float(np.degrees(da[m].sum())),1),'sep0',round(float(sep[0]),3),'sep_min',round(float(sep.min()),3),'end_y',round(float(PA[-1,0,1]),3),round(float(PB[-1,0,1]),3),'frames',n)
orbit('D6FDDA5C314B91B3','21369644687C7750','SCM2 tired stay-down 192')
orbit('CF83355C2D652F69','2A645B446DD4A47A','SCM2 tired both-down 315')
orbit('D6E2EA5C3134E52B','2151A64468935A38','SCM2 fresh 182')
orbit('F84AF2D43031C793','D9398EB956ED76E0','Pedigree3 fresh')
