import json,os,sys,glob,zipfile,math
sys.path.insert(0,os.path.expanduser('~/workspace/m-endorphin-phase3/guide-bulk/scripts'))
from guide_lib import Rig,pose_at,to_proto
import numpy as np
from PIL import Image,ImageDraw,ImageFont
BONES=[("pelvis","chest"),("chest","head"),("chest","shL"),("shL","elL"),("elL","haL"),("chest","shR"),("shR","elR"),("elR","haR"),("pelvis","hipL"),("hipL","kneeL"),("kneeL","footL"),("pelvis","hipR"),("hipR","kneeR"),("kneeR","footR")]
try: F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",16); Fs=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",13)
except: F=Fs=ImageFont.load_default()
rig=Rig()
def load(p):
 if '!' in p:
  z,e=p.split('!',1); return json.loads(zipfile.ZipFile(z).read(e))
 return json.load(open(p))
def poses(clip):
 n=clip['_retarget']['frames']; out=[]
 for f in range(n):
  p,_=pose_at(rig,clip,f); out.append({j:to_proto(p[j]) for j in p})
 return out
def sheet(items,outpath,cols=4):
 # items: (label, poses)
 rows=[]
 for label,ps in items:
  idx=[round(i*(len(ps)-1)/7) for i in range(8)]
  xs=[p[j][0]+0.45*p[j][2] for p in ps for j in p]; ys=[p[j][1] for p in ps for j in p]
  x0,x1,y1=min(xs)-.2,max(xs)+.2,max(2.2,max(ys)+.2)
  W,H=320,300; row=Image.new('RGB',(cols*2*W//2,0),(0,0,0))
  tiles=[]
  for i in idx:
   img=Image.new('RGB',(W,H),(13,16,24)); dr=ImageDraw.Draw(img); p=ps[i]
   def pr(q): return (20+(q[0]+0.45*q[2]-x0)/(x1-x0)*(W-40), H-30-q[1]/y1*(H-70))
   gy=pr([0,0,0])[1]; dr.line([(10,gy),(W-10,gy)],fill=(110,120,140),width=2)
   for h in (0.4531,0.9031,1.3531):
    y=pr([0,h,0])[1]; dr.line([(10,y),(W-10,y)],fill=(70,60,40),width=1)
   for a,b in BONES: dr.line([pr(p[a]),pr(p[b])],fill=(255,170,60),width=3)
   hx,hy=pr(p['head']); dr.ellipse([hx-9,hy-9,hx+9,hy+9],outline=(255,170,60),width=3)
   dr.text((8,6),f"f{i} pelvY={p['pelvis'][1]:.2f}",fill=(255,255,255),font=Fs)
   tiles.append(img)
  sheet_img=Image.new('RGB',(4*W,2*H+28),(20,20,28)); dr=ImageDraw.Draw(sheet_img)
  dr.text((10,5),label,fill=(255,209,102),font=F)
  for k,t in enumerate(tiles): sheet_img.paste(t,((k%4)*W,28+(k//4)*H))
  rows.append(sheet_img)
 big=Image.new('RGB',(rows[0].width,sum(r.height for r in rows)),(0,0,0)); y=0
 for r in rows: big.paste(r,(0,y)); y+=r.height
 big.save(outpath,quality=85); print(outpath,big.size)
if __name__=='__main__':
 items=[]
 for p in sorted(glob.glob('/tmp/rope-setups/converted/*.json')):
  c=load(p); r=c['_retarget']; ps=poses(c)
  pelv=np.array([q['pelvis'] for q in ps])
  label=f"motion {r['source_motion_id']} {r['move_name']} clip {r['source_clip']} {r['frames']}f pelvY {pelv[:,1].min():.2f}-{pelv[:,1].max():.2f} travel {np.linalg.norm(pelv-pelv[0],axis=1).max():.2f}m endY {pelv[-1,1]:.2f}"
  print(label); items.append((label,ps))
  json.dump({'label':label,'frames':[{'t':round(i/60,4),'a':ps[i]} for i in range(0,len(ps),2)]},open(f"/tmp/rope-setups/guides/pose_{r['source_clip']}.json",'w'))
 for i in range(0,len(items),4): sheet(items[i:i+4],f'/tmp/rope-setups/proof/sheet_{i//4}.jpg')
