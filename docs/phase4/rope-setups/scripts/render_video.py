#!/usr/bin/env python3
"""Proof video: REAL held 2K guide skeletons, labelled file-exact.
Ring ropes drawn at held heights 0.4531/0.9031/1.3531 m. Red tick=facing."""
import json,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
guides=json.load(open('/tmp/rope-setups/guides/guides.json'))
order=sys.argv[1].split(','); out=sys.argv[2]; sheetp=sys.argv[3]
BONES=[("pelvis","chest"),("chest","head"),("chest","shL"),("shL","elL"),("elL","haL"),("chest","shR"),("shR","elR"),("elR","haR"),("pelvis","hipL"),("hipL","kneeL"),("kneeL","footL"),("pelvis","hipR"),("hipR","kneeR"),("kneeR","footR")]
W,H=1280,720
F=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",26)
Fs=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",19)
def render(g,fr):
 img=Image.new('RGB',(W,H),(13,16,24)); dr=ImageDraw.Draw(img)
 dr.text((24,16),f"{g['name']}  ({g['move_id']})",fill=(255,255,255),font=F)
 dr.text((24,52),g['label'][:118],fill=(170,180,200),font=Fs)
 dr.text((24,80),f"REAL held 2K clip {g['source_clip_attacker']}"+(f" + {g['source_clip_defender']}" if 'source_clip_defender' in g else '')+f"  t={fr['t']:.2f}s  red tick=facing",fill=(255,209,102),font=Fs)
 pts=[p for a in ('a','d') if a in fr for p in fr[a].values()]
 xs=[p[0]+0.45*p[2] for p in pts]; ys=[p[1] for p in pts]
 # fixed-ish bounds per guide precomputed in g['_bounds']
 x0,x1,y1=g['_bounds']
 def pr(q): return (60+(q[0]+0.45*q[2]-x0)/(x1-x0)*(W-120), H-70-q[1]/y1*(H-220))
 gy=pr([0,0,0])[1]; dr.line([(40,gy),(W-40,gy)],fill=(110,120,140),width=3)
 for h,lab in [(0.4531,'bottom rope 0.4531m'),(0.9031,'middle rope 0.9031m'),(1.3531,'top rope 1.3531m')]:
  y=pr([0,h,0])[1]; dr.line([(40,y),(W-40,y)],fill=(90,75,45),width=2); dr.text((W-300,y-24),lab,fill=(150,130,80),font=Fs)
 for actor,color in [('a',(255,170,60)),('d',(80,190,255))]:
  if actor not in fr: continue
  p=fr[actor]
  for a,b in BONES: dr.line([pr(p[a]),pr(p[b])],fill=color,width=6)
  hx,hy=pr(p['head']); dr.ellipse([hx-16,hy-16,hx+16,hy+16],outline=color,width=5)
  lx=p['shL'][0]-p['shR'][0]; lz=p['shL'][2]-p['shR'][2]; fx,fz=-lz,lx; n=(fx*fx+fz*fz)**.5
  if n>1e-6: dr.line([(hx,hy),(hx+(fx+0.45*fz)/n*42,hy)],fill=(255,70,70),width=5)
  for j in ('haL','haR','footL','footR'):
   x,y=pr(p[j]); dr.ellipse([x-6,y-6,x+6,y+6],fill=color)
 dr.text((24,H-40),'orange=actor A  blue=actor B (paired clips only)  source skeleton FK, no hand-tooling',fill=(220,226,240),font=Fs)
 return img
proc=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','15','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',out],stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
sheet=[]; total=0
for key in order:
 g=guides[key]; pts=[p for fr in g['frames'] for a in ('a','d') if a in fr for p in fr[a].values()]
 xs=[p[0]+0.45*p[2] for p in pts]; g['_bounds']=[min(xs)-.4,max(xs)+.4,max(2.4,max(p[1] for p in pts)+.3)]
 picks={round(i*(len(g['frames'])-1)/5) for i in range(6)}
 for i,fr in enumerate(g['frames']):
  img=render(g,fr); proc.stdin.write(img.tobytes()); total+=1
  if i in picks: sheet.append((key,img.resize((640,360))))
 for _ in range(8): proc.stdin.write(img.tobytes()); total+=1
proc.stdin.close(); proc.wait(); print('frames',total,'dur',total/15)
cols=3; rows=(len(sheet)+cols-1)//cols
cs=Image.new('RGB',(cols*640,rows*360),(0,0,0))
for i,(k,im) in enumerate(sheet): cs.paste(im,((i%cols)*640,(i//cols)*360))
cs.save(sheetp,quality=85); print(sheetp,cs.size,len(sheet))
