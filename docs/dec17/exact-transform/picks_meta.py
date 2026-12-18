import json,glob,os,collections
ROOT=os.path.expanduser('~/workspace/m-endorphin-batch/playable3d')
reg={}; src={}
for fp in sorted(glob.glob(ROOT+'/guides*.js')):
    s=open(fp).read()
    try: d=json.loads(s[s.index('={')+1:s.rindex('}')+1])
    except Exception: continue
    for k,v in d.items(): reg[k]=v; src[k]=os.path.basename(fp)
print('total',len(reg))
c=collections.Counter()
for v in reg.values():
    c[(v.get('alignment_mode'), (v.get('gate') or {}).get('correction_applied'), 'corr=' in (v.get('label') or ''))]+=1
for k,n in c.most_common(30): print(n,k)
picks=["grapple_throw_motion50024_D97DBDBF","motion_50549_BF2A5348_1F96DF4F","motion_50226_E35F3FB7_19785B9F","motion_50897_D802D320_386FBF26","motion_50047_64E248CA_2F362CE3","motion_42602_C2BDE237_8E513A50","motion_50023_AB4DAD18_F623C10F","motion_33005_2B0E4445_757D002D","lariat_motion42670_3B39B104","motion_33002_ACF4DC60_4C88505A"]
for k in picks:
    v=reg[k]
    print(k,v.get('name'),src[k],'align',v.get('alignment_mode'),'gate',v.get('gate'),'label',v.get('label'),'clips',v.get('source_clips'))
