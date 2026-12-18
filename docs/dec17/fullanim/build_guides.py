import json,glob,os,math
import numpy as np
HOME=os.path.expanduser('~'); OUT=HOME+'/workspace/m-endorphin-fullanim-dec17'
JOINTS=['pelvis','chest','head','shL','elL','haL','shR','elR','haR','hipL','kneeL','footL','hipR','kneeR','footR']
JI={j:i for i,j in enumerate(JOINTS)}
PICKS=[
 ('GRAPPLE','2K26 Oklahoma Stampede','motion_50476_EB8323AD_F63EE7C8'),
 ('STRIKE','Body Blow & Uppercut','motion_50467_6FFB9A91_0F8F0E8A'),
 ('PIN','School Boy 1','motion_50480_6EDB81E1_0D8FCDE9'),
 ('STRIKE','Leg Drop 5','motion_33000_EE8284CC_B8D668E4'),
 ('AERIAL','Low-Angle Crossbody','motion_33012_AF702E6D_E3D5CC55'),
 ('GRAPPLE','Facebuster 2','motion_50544_2C9AB3CC_7770C7C3'),
 ('STRIKE','Running Knee Strike 6','motion_33039_DF26DC0E_E9DB9428'),
 ('GRAPPLE',"Hangman's Neckbreaker 4",'motion_50672_9A1657A6_F9AF0B9E'),
 ('REVERSAL','Kick Reversal - Holding Foot','motion_825_FFD2E47A_07367460'),
 ('ROPE','Drag Lean on Ropes','motion_842_2187BBA2_2BF1EFBC'),
]
reg={}
for fp in glob.glob(HOME+'/workspace/m-endorphin-batch/playable3d/guides*.js'):
 s=open(fp).read()
 try: reg.update(json.loads(s[s.index('={')+1:s.rindex('}')+1]))
 except Exception: pass
rb=open(HOME+'/workspace/m-endorphin-exact-rebuild-dec17/guides_exact_rebuilt.js').read()
rebuilt=json.loads(rb[rb.index('={')+1:rb.rindex('}')+1])
CC=HOME+'/workspace/m-endorphin-exact-rebuild-dec17/clipcache/'
def rot(P,yaw):
 a=-np.asarray(yaw,float);c=np.cos(a)[:,None];s=np.sin(a)[:,None];o=P.copy();x=P[...,0];z=P[...,2]
 o[...,0]=c*x+s*z;o[...,2]=-s*x+c*z;return o
out={};audit=[]
for fam,name,k in PICKS:
 if k in rebuilt:
  g=dict(rebuilt[k]); mode='already exact rebuilt'
 else:
  g0=reg[k];sc=g0['source_clips'];print(name,'rebuild exact from',sc,flush=True)
  A=np.load(CC+sc['a']+'.npz');B=np.load(CC+sc['d']+'.npz')
  PA=rot(A['poses'].astype(float),A['root_yaw']);PB=rot(B['poses'].astype(float),B['root_yaw'])
  n=min(len(PA),len(PB));PA,PB=PA[:n],PB[:n]
  origin=PA[0,JI['pelvis']].copy();origin[1]=0
  idx=list(range(0,n,2))
  if idx[-1]!=n-1:idx.append(n-1)
  frames=[{'t':round(f/60,4),
    'a':{j:[round(float(x),3) for x in (PA[f,JI[j]]-origin)] for j in JOINTS},
    'd':{j:[round(float(x),3) for x in (PB[f,JI[j]]-origin)] for j in JOINTS}} for f in idx]
  g=dict(g0);g['frames']=frames;g['alignment_mode']='exact_per_frame_root_yaw'
  mode='exact rebuilt now (per-frame root yaw)'
 fr=g['frames']
 # source frames from validation or duration
 src=int(round(fr[-1]['t']*60))+1
 audit.append(dict(name=name,key=k,mode=mode,source_frames=src,dur_s=fr[-1]['t'],
   guide_frames=len(fr),def_pelvis_y_end=fr[-1]['d']['pelvis'][1],atk_pelvis_y_end=fr[-1]['a']['pelvis'][1]))
 out[k]=g;print(name,k,mode,'srcframes',src,'dur',fr[-1]['t'])
json.dump(audit,open(OUT+'/picks_audit.json','w'),indent=1)
with open(OUT+'/guides_fullanim.js','w') as f:
 f.write('window.GUIDES_FULLANIM='+json.dumps(out,separators=(',',':'))+';\n')
print('wrote',len(out))
