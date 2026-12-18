import json,os,sys
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-source-physics-dec17'
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
from audit843 import exact_poses,JOINTS
res=json.load(open(OUT+'/gate_all_results.json'))
def one(r):
 if r['status']!='ok': return None
 sc=r['source_clips'];CA=exact_poses(sc['a']);CB=exact_poses(sc['d']) if r['paired'] else None
 n=min(len(CA),len(CB)) if CB is not None else len(CA);CA=CA[:n];CB=CB[:n] if CB is not None else None
 origin=CA[0,0].copy();origin[1]=0
 idx=list(range(0,n,2))
 if idx[-1]!=n-1:idx.append(n-1)
 frames=[]
 for f in idx:
  fr={'t':round(f/60,4),'a':{j:[round(float(x),3) for x in (CA[f,i]-origin)] for i,j in enumerate(JOINTS)}}
  if CB is not None: fr['d']={j:[round(float(x),3) for x in (CB[f,i]-origin)] for i,j in enumerate(JOINTS)}
  frames.append(fr)
 return r['key'],dict(name=r['name'],move_id=r['key'],alignment_mode='exact_source_fk_root_hierarchy',
  source_clips=sc,frames=frames,gate_pass=not r['fails'],gate_fails=r['fails'])
if __name__=='__main__':
 with mp.Pool(6) as p: out=dict(x for x in p.map(one,res,chunksize=16) if x)
 keys=sorted(out);parts=12;per=(len(keys)+parts-1)//parts
 for i in range(parts):
  chunk={k:out[k] for k in keys[i*per:(i+1)*per]}
  with open(f'{OUT}/guides_source_all_part{i+1}.js','w') as f:
   f.write(f'window.GUIDES_SOURCE_ALL_{i+1}='+json.dumps(chunk,separators=(',',':'))+';\n')
  print(i+1,len(chunk))
 print('total',len(out))
