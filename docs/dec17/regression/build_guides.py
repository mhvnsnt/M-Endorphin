import json,os,sys
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-regression-dec17'
sys.path.insert(0,OUT)
from audit843 import exact_poses,JOINTS
s=open(H+'/workspace/m-endorphin-fullanim-dec17/guides_fullanim.js').read()
reg=json.loads(s[s.index('={')+1:s.rindex('}')+1])
out={}
for k,g in reg.items():
    if g['name']=='School Boy 1':continue
    sc=g['source_clips'];CA,CB=exact_poses(sc['a']),exact_poses(sc['d'])
    n=min(len(CA),len(CB));CA,CB=CA[:n],CB[:n]
    origin=CA[0,0].copy();origin[1]=0
    idx=list(range(0,n,2))
    if idx[-1]!=n-1:idx.append(n-1)
    frames=[{'t':round(f/60,4),
      'a':{j:[round(float(x),3) for x in (CA[f,i]-origin)] for i,j in enumerate(JOINTS)},
      'd':{j:[round(float(x),3) for x in (CB[f,i]-origin)] for i,j in enumerate(JOINTS)}} for f in idx]
    gg=dict(g);gg['frames']=frames;gg['alignment_mode']='exact_source_fk_root_hierarchy'
    out[k]=gg;print(g['name'],n)
with open(OUT+'/guides_source.js','w') as f:
    f.write('window.GUIDES_SOURCE='+json.dumps(out,separators=(',',':'))+';\n')
print('wrote',len(out))
