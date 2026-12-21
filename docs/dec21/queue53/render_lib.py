import math
from PIL import Image, ImageDraw, ImageFont
JOINTS=['pelvis','chest','head','shL','elL','haL','shR','elR','haR','hipL','kneeL','footL','hipR','kneeR','footR']
JI={j:i for i,j in enumerate(JOINTS)}
SEGS=[('pelvis','chest',.155),('chest','head',.075),('shL','shR',.09),('shL','elL',.065),('elL','haL',.052),
('shR','elR',.065),('elR','haR',.052),('hipL','kneeL',.105),('kneeL','footL',.08),('hipR','kneeR',.105),
('kneeR','footR',.08),('hipL','hipR',.11),('pelvis','hipL',.11),('pelvis','hipR',.11),('chest','shL',.08),('chest','shR',.08)]
clamp=lambda v,a,b:max(a,min(b,v))
def shade(c,f): return tuple(int(clamp(x*f,0,255)) for x in c)
class Cam:
    def __init__(self,mid,W=1280,H=720,dist=3.9,height=None,target_y=.82):
        # Dec21 queue53 framing fix: target_y follows the pelvis midpoint
        # (render_guide camera track); camera height keeps the original
        # 1.03m offset above target (1.85 vs .82) unless height is given,
        # so the viewing angle is unchanged and only the framing rises.
        self.W,self.H=W,H
        if height is None: height=target_y+1.03
        self.pos=[mid[0]+0.75,height,mid[1]+dist]; tgt=[mid[0],target_y,mid[1]]
        fwd=[tgt[i]-self.pos[i] for i in range(3)]; fl=math.hypot(*fwd); self.fwd=[x/fl for x in fwd]
        right=[-self.fwd[2],0,self.fwd[0]]; rl=math.hypot(*right); self.right=[x/rl for x in right]
        self.up=[self.right[1]*self.fwd[2]-self.right[2]*self.fwd[1],
                 self.right[2]*self.fwd[0]-self.right[0]*self.fwd[2],
                 self.right[0]*self.fwd[1]-self.right[1]*self.fwd[0]]
        self.focal=(H/2)/math.tan(math.radians(21))
    def proj(self,p):
        d=[p[i]-self.pos[i] for i in range(3)]
        z=max(.2,sum(d[i]*self.fwd[i] for i in range(3)))
        x=sum(d[i]*self.right[i] for i in range(3)); y=sum(d[i]*self.up[i] for i in range(3))
        return (self.W/2+x/z*self.focal,self.H/2-y/z*self.focal,z,self.focal/z)
def facing_vec(pos):
    side=[pos['hipL'][i]-pos['hipR'][i] for i in range(3)]
    up=[pos['chest'][i]-pos['pelvis'][i] for i in range(3)]
    f=[side[1]*up[2]-side[2]*up[1],side[2]*up[0]-side[0]*up[2],side[0]*up[1]-side[1]*up[0]]
    l=math.hypot(*f) or 1e-9; return [x/l for x in f]
def draw_body(dr,cam,P,skin,trunks):
    pos={j:P[JI[j]] for j in JOINTS}
    sp=cam.proj([pos['pelvis'][0],0,pos['pelvis'][2]]); sr=.55*sp[3]
    dr.ellipse([sp[0]-sr,sp[1]-sr*.22,sp[0]+sr,sp[1]+sr*.22],fill=(140,160,200))
    items=[]
    for a,b,r in SEGS:
        pa,pb=cam.proj(pos[a]),cam.proj(pos[b])
        col=trunks if (a=='pelvis' or b=='pelvis') else skin
        items.append(((pa[2]+pb[2])/2,'seg',pa,pb,r,col))
    for j in JOINTS:
        p=cam.proj(pos[j]); r=.125 if j=='head' else .14 if j=='pelvis' else .13 if j=='chest' else .06 if j.startswith('foot') else .055
        col=trunks if j=='pelvis' else (30,30,36) if j.startswith('foot') else skin
        items.append((p[2],'joint',p,None,r,col))
    for _,kind,pa,pb,r,col in sorted(items,key=lambda x:-x[0]):
        if kind=='seg':
            w=max(2,int(r*2*(pa[3]+pb[3])/2))
            dr.line([pa[0],pa[1],pb[0],pb[1]],fill=shade(col,.72),width=w)
            dr.line([pa[0]-w*.14,pa[1]-w*.14,pb[0]-w*.14,pb[1]-w*.14],fill=shade(col,1.12),width=max(2,int(w*.55)))
        else:
            rp=r*pa[3]; dr.ellipse([pa[0]-rp,pa[1]-rp,pa[0]+rp,pa[1]+rp],fill=col,outline=shade(col,.6),width=1)
    f=facing_vec(pos); head=pos['head']; hp=cam.proj(head); rp=.14*hp[3]
    dr.pieslice([hp[0]-rp,hp[1]-rp*1.05,hp[0]+rp,hp[1]+rp*.95],start=180,end=360,fill=(28,20,16))
    np_=cam.proj([head[0]+f[0]*.16,head[1]+f[1]*.16-.01,head[2]+f[2]*.16]); nr=max(2.5,.035*np_[3])
    dr.ellipse([np_[0]-nr,np_[1]-nr,np_[0]+nr,np_[1]+nr],fill=shade(skin,.82))
def draw_ring(dr,cam):
    corners=[(-3.7,-3.7),(3.7,-3.7),(3.7,3.7),(-3.7,3.7)]
    pts=[cam.proj([x,0,z])[:2] for x,z in corners]; dr.polygon(pts,fill=(205,220,245))
    pts2=[cam.proj([x*1.16,-.12,z*1.16])[:2] for x,z in corners]
    dr.line(pts2+[pts2[0]],fill=(36,54,94),width=10)
    for x,z in corners:
        a=cam.proj([x*.96,0,z*.96]); b=cam.proj([x*.96,1.62,z*.96])
        dr.line([a[0],a[1],b[0],b[1]],fill=(57,73,110),width=7)
    rope_cols=[(216,58,58),(232,232,240),(58,106,216)]
    edges=[((-3.55,-3.55),(3.55,-3.55)),((3.55,-3.55),(3.55,3.55))]
    for ei,(p,q) in enumerate(edges):
        for r in range(3):
            y=.5+r*.42; a=cam.proj([p[0],y,p[1]]); b=cam.proj([q[0],y,q[1]])
            dr.line([a[0],a[1],b[0],b[1]],fill=rope_cols[r],width=3)
def bg(W=1280,H=720):
    img=Image.new('RGB',(W,H),(185,205,235)); dr=ImageDraw.Draw(img)
    for yy in range(0,H,4):
        t=yy/H; dr.rectangle([0,yy,W,yy+4],fill=(int(150+60*t),int(180+45*t),int(220+30*t)))
    return img
SKIN_A,TRUNK_A,SKIN_B,TRUNK_B=(245,180,120),(255,110,20),(170,115,75),(30,110,255)
FONT='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def font(sz): return ImageFont.truetype(FONT,sz)
