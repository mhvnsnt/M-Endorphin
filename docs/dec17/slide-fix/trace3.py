import gzip,json,glob,math
H2J=json.load(open('/home/hatch/workspace/top-rope-anim26-23/work/clip-joint-hashes.json'))['hash_to_joint']
for cid in ['0F8F0E8AF1FC1429','F63EE7C8289D8327','6FFB9A917132509A']:
 fs=glob.glob(f'/home/hatch/workspace/m-endorphin-*/fetch/*/assets/moves/2k26/clips-animit/{cid}*')
 print(cid,fs)
 if not fs: continue
 b=open(fs[0],'rb').read()
 try:b=gzip.decompress(b)
 except:pass
 raw=json.loads(b)
 print(' keys',raw.keys())
 for bone in raw['bones']:
  name=H2J.get(bone['hash'],bone['hash'])
  if name in ('J_Root','J_Hips','J_Opponent') or 'root' in str(name).lower() or 'hip' in str(name).lower():
   t=bone.get('t'); q=bone.get('q')
   print(' ',name,'t frames',len(t) if t else None,'q',len(q) if q else None)
   if t:
    for i in [0,len(t)//2,-1]: print('   t',i,[round(x,3) for x in t[i]])
    # post-landing window approx last third
    i0=int(len(t)*0.6); print('   t slide 60%->end',[round(t[-1][k]-t[i0][k],3) for k in range(3)])
