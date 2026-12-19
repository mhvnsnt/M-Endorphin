#!/usr/bin/env python3
import json,math,os,subprocess
from PIL import Image,ImageDraw,ImageFont
ROOT=os.path.expanduser('~/workspace/m-endorphin-reversals-dec18')
G=json.load(open(ROOT+'/chain_guides.json'))
CHAINS=[
 ('motion_50713_B0104562_79F7297B','motion_50871_CECFE9A9_6D8435B2'),
 ('motion_50983_97408759_CBA6A340','motion_50536_3A230F38_84254B20'),
 ('motion_50402_5917546B_8D107053','motion_50023_AB4DAD18_F623C10F')]
J=['pelvis','chest','head','shL','elL','haL','shR','elR','haR','hipL','kneeL','footL','hipR','kneeR','footR']
SEGS=[('pelvis','chest',.16),('chest','head',.075),('shL','shR',.09),('shL','elL',.065),('elL','haL',.052),
('shR','elR',.065),('elR','haR',.052),('hipL','kneeL',.105),('kneeL','footL',.08),('hipR','kneeR',.105),
('kneeR','footR',.08),('hipL','hipR',.11),('pelvis','hipL',.11),('pelvis','hipR',.11)]
INTERRUPT=0.45; BLEND=0.45; HOLD0=0.8; HOLD1=1.0; FPS=30
clamp=lambda v,a,b:max(a,min(b,v)); smooth=lambda t:(lambda u:u*u*(3-2*u))(clamp(t,0,1))
def sample(g,t):
 fr=g['frames']
 if t<=fr[0]['t']: return fr[0]
 if t>=fr[-1]['t']: return fr[-1]
 import bisect; ts=g.setdefault('_ts',[f['t'] for f in fr]); i=bisect.bisect_right(ts,t)-1; i=max(0,min(i,len(fr)-2))
 A,B=fr[i],fr[i+1]; u=(t-A['t'])/max(1e-6,B['t']-A['t'])
 return {s:{j:[A[s][j][k]+(B[s][j][k]-A[s][j][k])*u for k in range(3)] for j in J} for s in ('a','d')}
def align_transform(Apose,Bpose):
 # B attacker(a)=blue=A.d ; B defender(d)=orange=A.a ; rigid yaw+XZ translation, Y untouched
 src=[Bpose['a']['pelvis'],Bpose['d']['pelvis']]; dst=[Apose['d']['pelvis'],Apose['a']['pelvis']]
 sm=[(src[0][i]+src[1][i])/2 for i in (0,2)]; dm=[(dst[0][i]+dst[1][i])/2 for i in (0,2)]
 sv=[src[1][0]-src[0][0],src[1][2]-src[0][2]]; dv=[dst[1][0]-dst[0][0],dst[1][2]-dst[0][2]]
 yaw=math.atan2(dv[1],dv[0])-math.atan2(sv[1],sv[0])
 return yaw,sm,dm
def tf(p,tr):
 yaw,sm,dm=tr; c,s=math.cos(yaw),math.sin(yaw); x,z=p[0]-sm[0],p[2]-sm[1]
 return [dm[0]+c*x-s*z,p[1],dm[1]+s*x+c*z]
def chain_pose(ga,gb,tr,t):
 """t seconds from A start. Returns orange,blue,phase. A until interrupt, crossfade BLEND (both advance), then B full."""
 if t<INTERRUPT:
  f=sample(ga,t); return f['a'],f['d'],'A'
 bt=t-INTERRUPT
 fb=sample(gb,bt)
 blueB={j:tf(fb['a'][j],tr) for j in J}; orangeB={j:tf(fb['d'][j],tr) for j in J}
 if bt>=BLEND: return orangeB,blueB,'B'
 fa=sample(ga,t); w=smooth(bt/BLEND)
 orange={j:[fa['a'][j][k]+(orangeB[j][k]-fa['a'][j][k])*w for k in range(3)] for j in J}
 blue={j:[fa['d'][j][k]+(blueB[j][k]-fa['d'][j][k])*w for k in range(3)] for j in J}
 return orange,blue,'BLEND'
# ---- metrics ----
metrics=[]
for ka,kb in CHAINS:
 ga,gb=G[ka],G[kb]
 tr=align_transform(sample(ga,INTERRUPT),sample(gb,0))
 fa=sample(ga,INTERRUPT); fb=sample(gb,0)
 errs=[]
 for roleB,roleA in [('a','d'),('d','a')]:
  for j in J: errs.append(math.dist(fa[roleA][j],tf(fb[roleB][j],tr)))
 dur=INTERRUPT+gb['frames'][-1]['t']
 prev=None; maxstep_blend=0; maxstep_out=0; minsep=9; miny=9; maxpelvstep=0
 n=int(dur*FPS)
 for i in range(n+1):
  t=i/FPS; o,b,ph=chain_pose(ga,gb,tr,t)
  minsep=min(minsep,math.dist(o['pelvis'],b['pelvis']))
  miny=min(miny,min(o[j][1] for j in J),min(b[j][1] for j in J))
  if prev:
   po,pb,pph=prev
   for cur,old in [(o,po),(b,pb)]:
    for j in J:
     st=math.dist(cur[j],old[j])
     if ph=='BLEND' or pph=='BLEND': maxstep_blend=max(maxstep_blend,st)
     else: maxstep_out=max(maxstep_out,st)
    maxpelvstep=max(maxpelvstep,math.dist(cur['pelvis'],old['pelvis']))
  prev=(o,b,ph)
 o,b,_=chain_pose(ga,gb,tr,dur)
 metrics.append(dict(A=ga['name'],B=gb['name'],A_key=ka,B_key=kb,A_clips=ga['source_clips'],B_clips=gb['source_clips'],
  interrupt_s=INTERRUPT,blend_s=BLEND,B_duration_s=round(gb['frames'][-1]['t'],3),chain_duration_s=round(dur,3),
  align_yaw_deg=round(math.degrees(tr[0]),1),
  discontinuity_at_interrupt_mean_m=round(sum(errs)/len(errs),3),discontinuity_max_joint_m=round(max(errs),3),
  max_joint_step_per_frame_blend_m=round(maxstep_blend,3),max_joint_step_per_frame_outside_blend_m=round(maxstep_out,3),
  pelvis_sep_min_m=round(minsep,3),min_joint_y_m=round(miny,3),
  end_orange_pelvis_y=round(o['pelvis'][1],3),end_blue_pelvis_y=round(b['pelvis'][1],3)))
 print(metrics[-1])
json.dump(metrics,open(ROOT+'/blend_metrics.json','w'),indent=1)
# ---- render ----
W,H=1280,720
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(s): return ImageFont.truetype(FONT,s)
class Cam:
 def __init__(self,mid):
  self.pos=[mid[0]+0.6,1.9,mid[1]+3.9]; tgt=[mid[0],0.85,mid[1]]
  f=[tgt[i]-self.pos[i] for i in range(3)]; l=math.hypot(*f); self.fwd=[x/l for x in f]
  r=[-self.fwd[2],0,self.fwd[0]]; l=math.hypot(*r); self.right=[x/l for x in r]
  self.up=[self.right[1]*self.fwd[2]-self.right[2]*self.fwd[1],self.right[2]*self.fwd[0]-self.right[0]*self.fwd[2],self.right[0]*self.fwd[1]-self.right[1]*self.fwd[0]]
  self.focal=(H/2)/math.tan(math.radians(21))
 def proj(self,p):
  d=[p[i]-self.pos[i] for i in range(3)]; z=max(.2,sum(d[i]*self.fwd[i] for i in range(3)))
  x=sum(d[i]*self.right[i] for i in range(3)); y=sum(d[i]*self.up[i] for i in range(3))
  return (W/2+x/z*self.focal,H/2-y/z*self.focal,z,self.focal/z)
def shade(c,f): return tuple(int(clamp(x*f,0,255)) for x in c)
def draw_body(dr,cam,pos,skin,trunks):
 sp=cam.proj([pos['pelvis'][0],0,pos['pelvis'][2]]); sr=.55*sp[3]
 dr.ellipse([sp[0]-sr,sp[1]-sr*.22,sp[0]+sr,sp[1]+sr*.22],fill=(140,160,200))
 items=[]
 for a,b,r in SEGS:
  pa,pb=cam.proj(pos[a]),cam.proj(pos[b])
  col=trunks if a=='pelvis' or b=='pelvis' else skin
  items.append(((pa[2]+pb[2])/2,'seg',pa,pb,r,col))
 for j in J:
  p=cam.proj(pos[j]); r=.125 if j=='head' else .14 if j=='pelvis' else .13 if j=='chest' else .06 if j.startswith('foot') else .055
  col=trunks if j=='pelvis' else (30,30,36) if j.startswith('foot') else skin
  items.append((p[2],'joint',p,None,r,col))
 for _,kind,pa,pb,r,col in sorted(items,key=lambda x:-x[0]):
  if kind=='seg':
   wpx=max(2,int(r*2*(pa[3]+pb[3])/2))
   dr.line([pa[0],pa[1],pb[0],pb[1]],fill=shade(col,.72),width=wpx)
   dr.line([pa[0]-wpx*.14,pa[1]-wpx*.14,pb[0]-wpx*.14,pb[1]-wpx*.14],fill=shade(col,1.12),width=max(2,int(wpx*.55)))
  else:
   rp=r*pa[3]; dr.ellipse([pa[0]-rp,pa[1]-rp,pa[0]+rp,pa[1]+rp],fill=col,outline=shade(col,.6),width=2)
def center(dr,y,text,fnt,fill):
 bb=dr.textbbox((0,0),text,font=fnt); dr.text(((W-(bb[2]-bb[0]))/2,y),text,font=fnt,fill=fill)
frames_dir=ROOT+'/frames'; os.makedirs(frames_dir,exist_ok=True)
idx=0; cam_mid=[0.55,0.0]
FF=subprocess.Popen(['ffmpeg','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','30','-i','-','-c:v','libx264','-pix_fmt','yuv420p','-crf','18',ROOT+'/m-endorphin-reversal-chains.mp4'],stdin=subprocess.PIPE,stderr=subprocess.DEVNULL)
SHEET_EVERY=45
def emit(img):
 global idx
 if idx%SHEET_EVERY==0: img.save(f'{frames_dir}/sheet{idx:05d}.jpg',quality=85)
 FF.stdin.write(img.tobytes()); idx+=1
# title card 2s
for i in range(60):
 img=Image.new('RGB',(W,H),(10,16,32)); dr=ImageDraw.Draw(img)
 center(dr,240,'M-ENDORPHIN — ANY-TO-ANY REVERSALS',font(40),(255,209,102))
 center(dr,310,'Orange attempts a move. Blue reverses into a different move.',font(22),(232,238,255))
 center(dr,350,'Source-exact paired guides · role swap · rigid alignment · 0.45s blend',font(20),(180,200,235))
 emit(img)
for ci,(ka,kb) in enumerate(CHAINS):
 ga,gb=G[ka],G[kb]; tr=align_transform(sample(ga,INTERRUPT),sample(gb,0))
 dur=INTERRUPT+gb['frames'][-1]['t']; total=HOLD0+dur+HOLD1
 for i in range(int(total*FPS)):
  t=i/FPS-HOLD0; tc=clamp(t,0,dur)
  orange,blue,ph=chain_pose(ga,gb,tr,tc)
  mid=[(orange['pelvis'][0]+blue['pelvis'][0])/2,(orange['pelvis'][2]+blue['pelvis'][2])/2]
  cam_mid=[cam_mid[0]+(mid[0]-cam_mid[0])*.04,cam_mid[1]+(mid[1]-cam_mid[1])*.04]
  cam=Cam(cam_mid)
  img=Image.new('RGB',(W,H),(185,205,235)); dr=ImageDraw.Draw(img)
  corners=[(-3.7,-3.7),(3.7,-3.7),(3.7,3.7),(-3.7,3.7)]
  dr.polygon([cam.proj([x,0,z])[:2] for x,z in corners],fill=(205,220,245))
  for (p,q) in [((-3.55,-3.55),(3.55,-3.55)),((3.55,-3.55),(3.55,3.55))]:
   for r,col in enumerate([(216,58,58),(232,232,240),(58,106,216)]):
    a=cam.proj([p[0],.5+r*.42,p[1]]); b=cam.proj([q[0],.5+r*.42,q[1]])
    dr.line([a[0],a[1],b[0],b[1]],fill=col,width=3)
  draw_body(dr,cam,blue,(170,115,75),(30,110,255))
  draw_body(dr,cam,orange,(245,180,120),(255,110,20))
  dr.rectangle([0,0,W,104],fill=(8,12,24))
  center(dr,10,f"CHAIN {ci+1}: {ga['name'].upper()}  ->  REVERSAL  ->  {gb['name'].upper()}",font(27),(255,209,102))
  center(dr,52,'ORANGE = original attacker   ·   BLUE = reverser (becomes attacker)',font(18),(232,238,255))
  if t<0: label='SETUP — both standing, source frame 0'
  elif ph=='A': label=f"ORANGE ATTEMPTS: {ga['name']}  (entry window open)"
  elif ph=='BLEND': label='REVERSAL! Blue interrupts at entry/contact — blending to Blue\u2019s move'
  else: label=f"BLUE REVERSES INTO: {gb['name']}  (full source segment)"
  dr.rectangle([0,H-58,W,H],fill=(8,12,24))
  center(dr,H-44,label,font(21),(255,170,80) if ph=='BLEND' else (232,238,255))
  emit(img)
FF.stdin.close(); FF.wait(); print('frames',idx,'dur',idx/FPS,'ffmpeg',FF.returncode)
