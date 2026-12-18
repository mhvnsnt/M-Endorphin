import json,glob,os,math,subprocess
ROOT=os.path.expanduser('~/workspace/m-endorphin-batch/playable3d')
def load_file(fp):
 s=open(fp).read(); s=s[s.index('={')+1:s.rindex('}')+1]; return json.loads(s)
def find(key):
 for fp in sorted(glob.glob(ROOT+'/guides*.js')):
  if key.encode() in open(fp,'rb').read():
   reg=load_file(fp)
   if key in reg: return reg[key],os.path.basename(fp)
 return None,None
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def norm(a):
 l=math.hypot(*a) or 1e-9; return [x/l for x in a]
def facing(p):
 side=sub(p['hipL'],p['hipR']); up=sub(p['chest'],p['pelvis'])
 return norm(cross(up,side))
keys=["spear4","clothesline_motion42556_64EC6B67","grapple_throw_motion50254_6A0FAF0D","grapple_throw_motion50024_D97DBDBF","motion_33029_EDA3F8A7_4E1770AD","motion_42602_C2BDE237_8E513A50","motion_50023_AB4DAD18_F623C10F","motion_50897_D802D320_386FBF26","motion_33005_2B0E4445_757D002D","lariat_motion42670_3B39B104","motion_33044_78A0DEB7_6E521C9D","motion_33002_ACF4DC60_4C88505A"]
for k in keys:
 g,fp=find(k); fr=g['frames']
 print('\n',g['name'],k,fp,{kk:g[kk] for kk in g if kk!='frames'})
 for idx in [0,len(fr)//3,2*len(fr)//3,len(fr)-1]:
  f=fr[idx]
  print(idx,'aPel',[round(x,2) for x in f['a']['pelvis']],'dPel',[round(x,2) for x in f['d']['pelvis']],
        'aFaceXZ',[round(x,2) for x in (facing(f['a'])[0],facing(f['a'])[2])],
        'dFaceXZ',[round(x,2) for x in (facing(f['d'])[0],facing(f['d'])[2])])

print("\n=== transform test: min joint dist median / lift proximity ===")
JOINTS=['pelvis','chest','head','shL','elL','haL','shR','elR','haR','hipL','kneeL','footL','hipR','kneeR','footR']
def mindist(A,D):
 return min(math.dist(A[j],D[k]) for j in JOINTS for k in JOINTS)
for k in keys:
 g,fp=find(k); fr=g['frames']; d0=fr[0]['d']['pelvis']
 orig=[]; rot=[]
 for f in fr:
  orig.append(mindist(f['a'],f['d']))
  D={j:[2*d0[0]-f['d'][j][0],f['d'][j][1],2*d0[2]-f['d'][j][2]] for j in JOINTS}
  rot.append(mindist(f['a'],D))
 orig_s=sorted(orig); rot_s=sorted(rot)
 med=lambda s:s[len(s)//2]
 print(g['name'],'align',g.get('alignment_mode'),'corr',(g.get('gate') or {}).get('correction_applied') or g.get('label','')[-40:],
       'orig med %.3f min %.3f'%(med(orig_s),orig_s[0]),'rotTraj med %.3f min %.3f'%(med(rot_s),rot_s[0]))
