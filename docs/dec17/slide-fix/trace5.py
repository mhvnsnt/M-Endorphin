import gzip,json,glob,math
H2J=json.load(open('/home/hatch/workspace/top-rope-anim26-23/work/clip-joint-hashes.json'))['hash_to_joint']
def load(cid):
 fs=glob.glob(f'/home/hatch/workspace/m-endorphin-*/fetch/*/assets/moves/2k26/clips-animit/{cid}*')
 b=open(fs[0],'rb').read()
 try:b=gzip.decompress(b)
 except:pass
 raw=json.loads(b); return {H2J.get(x['hash'],x['hash']):x for x in raw['bones']}
for name,cid in [('BodyBlow def','0F8F0E8AF1FC1429'),('Oklahoma def','F63EE7C8289D8327'),('SchoolBoy def','0D8FCDE9F14331E6'),('Facebuster def',None)]:
 if not cid: continue
 bones=load(cid); R=bones['J_Root']['t']; H=bones['J_Hips']['t']
 print('\n',name,'frames',len(R))
 for i in range(0,len(R),20):
  print(i,round(i/60,2),'rootXZcm',[round(R[i][0]),round(R[i][2])],'hipsYcm',round(H[i][1]))
