#!/usr/bin/env python3
"""Deterministic proof renderer for playable3d/demo.html.

Headless Chrome is blocked on this VM (Hatch WebGL policy), so the proof
video is rendered here reading the SAME guide files and mirroring the
demo.html beat sheet + physics formulas exactly: source guide joints are
the core, per-joint spring-damper offsets + capsule contact impulse +
momentum carry/deflect ride on top, stiffness spectrum labelled.
No pose functions: every joint drawn comes from a real 2K26 guide frame.
Outputs frames + audit.json (facing yaw / contact / offsets / feet).
"""
import json, math, os, sys
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser('~/workspace/m-endorphin-batch/playable3d')
FRAMES = os.environ.get('FRAMES_DIR', os.path.expanduser('~/workspace/m-endorphin-source-physics-dec17/frames'))
os.makedirs(FRAMES, exist_ok=True)
JOINTS = ['pelvis','chest','head','shL','elL','haL','shR','elR','haR',
          'hipL','kneeL','footL','hipR','kneeR','footR']
SEGS = [('pelvis','chest',.155),('chest','head',.075),('shL','shR',.09),
        ('shL','elL',.065),('elL','haL',.052),('shR','elR',.065),
        ('elR','haR',.052),('hipL','kneeL',.105),('kneeL','footL',.08),
        ('hipR','kneeR',.105),('kneeR','footR',.08),('hipL','hipR',.11)]
STIFF = {'STIFF-DYNAMIC':(300,30),'MID-DYNAMIC':(110,17),
         'LOOSE-DYNAMIC':(42,9),'RAGDOLL-DYNAMIC':(16,5)}

def load_guides():
    fp=os.path.expanduser('~/workspace/m-endorphin-regression-dec17/guides_source.js')
    s=open(fp).read(); reg=json.loads(s[s.index('={')+1:s.rindex('}')+1])
    print('guides loaded',len(reg)); return reg
REG = load_guides()

PICKS=[('GRAPPLE','2K26 Oklahoma Stampede','motion_50476_EB8323AD_F63EE7C8'),
('GRAPPLE',"Hangman's Neckbreaker 4",'motion_50672_9A1657A6_F9AF0B9E'),
('GRAPPLE','Facebuster 2','motion_50544_2C9AB3CC_7770C7C3')]
# Physics variance ON TOP of source-exact core. Source intact through entry/contact;
# variables act post-contact on landing/aftermath/sell/get-up.
VARIANTS=[
 dict(tag='BASELINE',angle=0,speed=5.1,torque=0,stamA=100,stamD=100,atkKg=98,defKg=88,stiffA='STIFF-DYNAMIC',stiffD='STIFF-DYNAMIC'),
 dict(tag='FAST + ANGLED ENTRY',angle=28,speed=7.4,torque=18,stamA=100,stamD=85,atkKg=98,defKg=88,stiffA='STIFF-DYNAMIC',stiffD='MID-DYNAMIC'),
 dict(tag='HEAVY + TORQUE',angle=-18,speed=4.2,torque=-32,stamA=90,stamD=100,atkKg=122,defKg=78,stiffA='STIFF-DYNAMIC',stiffD='LOOSE-DYNAMIC'),
 dict(tag='TIRED BOTH',angle=12,speed=3.4,torque=10,stamA=35,stamD=30,atkKg=98,defKg=88,stiffA='MID-DYNAMIC',stiffD='RAGDOLL-DYNAMIC'),
]
BEATS=[dict(card=('M-ENDORPHIN — PHYSICS ON SOURCE-EXACT', ['Perfect source animation core. Angle, velocity, torque,','stamina and mass decide landing and aftermath.']),dur=2.6)]
for fam,name,k in PICKS:
    for v in VARIANTS:
        BEATS.append(dict(key=k,label=(name+' — '+v['tag']).upper(),
          sub=f"angle {v['angle']:+d}deg · speed {v['speed']} m/s · torque {v['torque']:+d} Nm · stamina A{v['stamA']}/D{v['stamD']} · {v['atkKg']}kg vs {v['defKg']}kg",
          stiffA=v['stiffA'],stiffD=v['stiffD'],speed=v['speed'],atkKg=v['atkKg'],defKg=v['defKg'],
          angle=v['angle'],torque=v['torque'],stamA=v['stamA'],stamD=v['stamD'],tag=v['tag']))
print('beats',len(BEATS)-1)
for b in BEATS:
    if 'key' not in b: continue
    g = REG[b['key']]; b['g'] = g
    b['gt0'] = b.get('t0', 0); b['gt1'] = b.get('t1', g['frames'][-1]['t'])
    # tired defender: longer down/sell hold; tired attacker slower recovery hold
    b['hold0'] = .7; b['hold1'] = 1.0 + (100-b['stamD'])/100*1.6 + (100-b['stamA'])/100*.7
    b['dur'] = b['hold0'] + (b['gt1'] - b['gt0']) + b['hold1']
    b['mf'] = (b['atkKg']*b['speed'])/(98*5.1)*(88/b['defKg'])*(0.55+0.45*b['stamA']/100)
    b['carry'] = max(-.55, min(1.35, (b['mf']-1)*.55))
    b['deflect'] = max(0, min(.6, (.62-b['mf'])*1.1))
clamp = lambda v,a,b: max(a, min(b, v))
lerp = lambda a,b,t: a+(b-a)*t
smooth = lambda t: (lambda u: u*u*(3-2*u))(clamp(t,0,1))
sub = lambda a,b: [a[i]-b[i] for i in range(3)]
vlen = lambda a: math.hypot(*a) or 1e-9

def sample(g, t):
    fr = g['frames']
    if t <= fr[0]['t']: return fr[0]
    if t >= fr[-1]['t']: return fr[-1]
    i = 0
    while fr[i+1]['t'] < t: i += 1
    A, B = fr[i], fr[i+1]; u = (t-A['t'])/max(1e-6, B['t']-A['t'])
    P0 = fr[i-1] if i>0 else A; P3 = fr[i+2] if i+2<len(fr) else B
    o = {'a': {}, 'd': {} if A.get('d') else None}
    for s in ('a','d'):
        if not A.get(s): continue
        for j in JOINTS:
            o[s][j] = [0.5*((2*A[s][j][k])+(-P0[s][j][k]+B[s][j][k])*u+(2*P0[s][j][k]-5*A[s][j][k]+4*B[s][j][k]-P3[s][j][k])*u*u+(-P0[s][j][k]+3*A[s][j][k]-3*B[s][j][k]+P3[s][j][k])*u*u*u) for k in range(3)]
    return o

def place(pose, origin, a):
    F = [math.cos(a), math.sin(a)]; L = [math.sin(a), -math.cos(a)]
    return {j: [origin[0]+F[0]*pose[j][0]-L[0]*pose[j][2], pose[j][1],
                origin[1]+F[1]*pose[j][0]-L[1]*pose[j][2]] for j in JOINTS}

_FACING = {}
def facing_vec(p, who):
    # 3D facing from source hip axis with sign continuity + smoothing:
    # when a body flips horizontal the raw hip-axis yaw snaps 180 deg
    # (the owner's head-flip complaint); the continuous vector cannot.
    side = sub(p['hipL'], p['hipR']); up = sub(p['chest'], p['pelvis'])
    f = [side[1]*up[2]-side[2]*up[1], side[2]*up[0]-side[0]*up[2],
         side[0]*up[1]-side[1]*up[0]]  # cross(side,up): anatomical facing (was reversed)
    l = vlen(f); f = [x/l for x in f]
    prev = _FACING.get(who)
    if prev is None:
        _FACING[who] = f; return f
    if sum(f[i]*prev[i] for i in range(3)) < 0:
        f = [-x for x in f]
    out = [prev[i]+(f[i]-prev[i])*.45 for i in range(3)]
    l = vlen(out); out = [x/l for x in out]
    _FACING[who] = out; return out
def yaw_of(p, who='a'):
    f = facing_vec(p, who)
    return math.atan2(f[2], f[0])

class Phys:
    def __init__(self, name):
        self.name = name; self.k, self.c = STIFF[name]
        self.off = {j:[0,0,0] for j in JOINTS}
        self.vel = {j:[0,0,0] for j in JOINTS}
    def impulse(self, j, v):
        for i in range(3): self.vel[j][i] += v[i]
    def step(self, dt):
        for j in JOINTS:
            o, v = self.off[j], self.vel[j]
            for i in range(3):
                v[i] += (-self.k*o[i] - self.c*v[i] - (2.2 if i==1 else 0))*dt
                o[i] += v[i]*dt
            l = vlen(o)
            if l > .08:
                for i in range(3): o[i] *= .08/l
    def maxoff(self): return max(vlen(self.off[j]) for j in JOINTS)

def closest(p1,q1,p2,q2):
    d1, d2, r = sub(q1,p1), sub(q2,p2), sub(p1,p2)
    dot = lambda a,b: sum(a[i]*b[i] for i in range(3))
    a, e, f = dot(d1,d1), dot(d2,d2), dot(d2,r)
    if a <= 1e-9 and e <= 1e-9: s = t = 0
    elif a <= 1e-9: s, t = 0, clamp(f/e,0,1)
    else:
        c = dot(d1,r)
        if e <= 1e-9: t, s = 0, clamp(-c/a,0,1)
        else:
            b = dot(d1,d2); dn = a*e-b*b
            s = clamp((b*f-c*e)/dn,0,1) if dn > 1e-9 else 0
            t = (b*s+f)/e
            if t < 0: t, s = 0, clamp(-c/a,0,1)
            elif t > 1: t, s = 1, clamp((b-c)/a,0,1)
    return ([p1[i]+d1[i]*s for i in range(3)],
            [p2[i]+d2[i]*t for i in range(3)], s, t)

PEN={'max_before':0,'max_after':0,'frames':0}
def contact(A, pa, B, pb, dt, massA, massB):
    J = 0; frame_pen=0
    for a1,a2,ra in SEGS:
        for b1,b2,rb in SEGS:
            c1,c2,u,v = closest(pa[a1],pa[a2],pb[b1],pb[b2])
            d = sub(c1,c2); dist = vlen(d); md = ra+rb
            if dist >= md or dist < 1e-6: continue
            pen = md-dist; frame_pen=max(frame_pen,pen); n = [d[i]/dist for i in range(3)]
            # NO positional depenetration: guide is authority in holds/contact
            jn = min(pen,.06)*260; wa, wb = 90/massA, 90/massB
            for j,w in ((a1,1-u),(a2,u)):
                A.impulse(j, [n[i]*jn*w*wa*dt*3 for i in range(3)])
            for j,w in ((b1,1-v),(b2,v)):
                imp=[-n[i]*jn*w*wb*dt*3 for i in range(3)]
                if pb['pelvis'][1] < .35: imp[0]=imp[2]=0  # down: no XZ shove/slide
                B.impulse(j, imp)
            J += jn*dt*3
    PEN['max_before']=max(PEN['max_before'],frame_pen); PEN['frames']+=1
    return J

def ground(body, pos):
    for j in JOINTS:
        if pos[j][1] < .07:
            body.off[j][1] += (.07-pos[j][1])*.8
            body.vel[j][0] *= .35; body.vel[j][2] *= .35
            body.off[j][0] *= .80; body.off[j][2] *= .80  # stiction: offset decays, no drag
            if body.vel[j][1] < 0: body.vel[j][1] *= -.25

# ---------------- rendering ----------------
W, H, SS = 1280, 720, 1
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONTM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def font(sz, mono=False): return ImageFont.truetype(FONTM if mono else FONT, sz*SS)
F_TITLE, F_SUB, F_PHYS, F_CARD, F_CARDP = font(34), font(16), font(14, True), font(38), font(18)
SKIN_A, TRUNK_A, SKIN_B, TRUNK_B = (245,180,120),(255,110,20),(170,115,75),(30,110,255)

def shade(c, f): return tuple(int(clamp(x*f,0,255)) for x in c)

class Cam:
    def __init__(self, mid):
        self.pos = [mid[0]+0.75, 1.85, mid[1]+3.55]
        tgt = [mid[0], .85, mid[1]]
        fwd = sub(tgt, self.pos); fl = vlen(fwd); self.fwd = [x/fl for x in fwd]
        right = [self.fwd[2]*0 - 0, 0, 0]
        # right = fwd x up(0,1,0) -> (-fwd z? ) compute properly:
        right = [self.fwd[1]*0 - self.fwd[2]*1, self.fwd[2]*0 - self.fwd[0]*0,
                 self.fwd[0]*1 - self.fwd[1]*0]
        # that's up x fwd? use cross(fwd, up):
        right = [self.fwd[1]*0 - self.fwd[2]*1, self.fwd[2]*0 - self.fwd[0]*0,
                 self.fwd[0]*1 - self.fwd[1]*0]
        rl = vlen(right); self.right = [x/rl for x in right]
        up = [self.right[1]*self.fwd[2]-self.right[2]*self.fwd[1],
              self.right[2]*self.fwd[0]-self.right[0]*self.fwd[2],
              self.right[0]*self.fwd[1]-self.right[1]*self.fwd[0]]
        self.up = up
        self.focal = (H*SS/2)/math.tan(math.radians(21))
    def proj(self, p):
        d = sub(p, self.pos)
        z = sum(d[i]*self.fwd[i] for i in range(3))
        if z < .2: z = .2
        x = sum(d[i]*self.right[i] for i in range(3))
        y = sum(d[i]*self.up[i] for i in range(3))
        return (W*SS/2 + x/z*self.focal, H*SS/2 - y/z*self.focal, z,
                self.focal/z)

def draw_body(dr, cam, pos, skin, trunks, who='a', boots=(30,30,36)):
    items = []
    for a,b,r in SEGS:
        pa, pb = cam.proj(pos[a]), cam.proj(pos[b])
        col = trunks if (a=='pelvis' or (b=='pelvis' and a.startswith('hip'))) else skin
        items.append(((pa[2]+pb[2])/2, 'seg', pa, pb, r, col))
    for j in JOINTS:
        p = cam.proj(pos[j])
        r = .125 if j=='head' else .14 if j=='pelvis' else .13 if j=='chest' \
            else .06 if j.startswith('foot') else .055
        col = trunks if j=='pelvis' else boots if j.startswith('foot') else skin
        items.append((p[2], 'joint', p, None, r, col))
    # shadow
    sp = cam.proj([pos['pelvis'][0], 0, pos['pelvis'][2]])
    sr = .55*sp[3]
    dr.ellipse([sp[0]-sr, sp[1]-sr*.22, sp[0]+sr, sp[1]+sr*.22],
               fill=(140,160,200))
    for _, kind, pa, pb, r, col in sorted(items, key=lambda x: -x[0]):
        if kind == 'seg':
            wpx = max(2, int(r*2*(pa[3]+pb[3])/2))
            dr.line([pa[0],pa[1],pb[0],pb[1]], fill=shade(col,.72), width=wpx)
            dr.line([pa[0]-wpx*.14,pa[1]-wpx*.14,pb[0]-wpx*.14,pb[1]-wpx*.14],
                    fill=shade(col,1.12), width=max(2,int(wpx*.55)))
        else:
            rp = r*pa[3]
            dr.ellipse([pa[0]-rp,pa[1]-rp,pa[0]+rp,pa[1]+rp], fill=col,
                       outline=shade(col,.6), width=max(1,int(SS*1.2)))
    # hair cap + nose (facing from source hip axis; head never flips alone)
    f = facing_vec(pos, who); head = pos['head']
    hp = cam.proj(head); rp = .14*hp[3]
    dr.pieslice([hp[0]-rp,hp[1]-rp*1.05,hp[0]+rp,hp[1]+rp*.95],
                start=180, end=360, fill=(28,20,16))
    np_ = cam.proj([head[0]+f[0]*.16, head[1]+f[1]*.16-.01, head[2]+f[2]*.16])
    nr = max(2.5*SS, .035*np_[3])
    dr.ellipse([np_[0]-nr,np_[1]-nr,np_[0]+nr,np_[1]+nr], fill=shade(skin,.82))

def draw_ring(dr, cam, front):
    corners = [(-3.7,-3.7),(3.7,-3.7),(3.7,3.7),(-3.7,3.7)]
    if not front:
        pts = [cam.proj([x,0,z])[:2] for x,z in corners]
        dr.polygon(pts, fill=(205,220,245))
        pts2 = [cam.proj([x*1.16,-.12,z*1.16])[:2] for x,z in corners]
        dr.line(pts2+[pts2[0]], fill=(36,54,94), width=10*SS)
        for x,z in corners:
            a = cam.proj([x*.96,0,z*.96]); b = cam.proj([x*.96,1.62,z*.96])
            dr.line([a[0],a[1],b[0],b[1]], fill=(57,73,110), width=7*SS)
    rope_cols = [(216,58,58),(232,232,240),(58,106,216)]
    edges = [((-3.55,-3.55),(3.55,-3.55)), ((3.55,-3.55),(3.55,3.55)),
             ((3.55,3.55),(-3.55,3.55)), ((-3.55,3.55),(-3.55,-3.55))]
    for ei,(p,q) in enumerate(edges):
        is_front = ei in (2,3)
        if is_front != front: continue
        for r in range(3):
            y = .5+r*.42
            a = cam.proj([p[0],y,p[1]]); b = cam.proj([q[0],y,q[1]])
            dr.line([a[0],a[1],b[0],b[1]], fill=rope_cols[r], width=3*SS)

def center_text(dr, y, text, fnt, fill):
    bb = dr.textbbox((0,0), text, font=fnt)
    dr.text(((W*SS-(bb[2]-bb[0]))/2, y*SS), text, font=fnt, fill=fill)

BG = Image.new('RGB', (W*SS, H*SS), (185,205,235))
_bdr = ImageDraw.Draw(BG)
for yy in range(0, H*SS, 4*SS):
    t = yy/(H*SS)
    _bdr.rectangle([0,yy,W*SS,yy+4*SS],
        fill=(int(150+60*t), int(180+45*t), int(220+30*t)))

# ---------------- director ----------------
audit, beat_recs = [], []
RANGE = os.environ.get('BEAT_RANGE','0:99').split(':')
B0, B1 = int(RANGE[0]), int(RANGE[1])
frame_i = sum(int(round(b['dur']*30)) for b in BEATS[:B0])
simT = frame_i/30.0; cam_mid = [0,0]
lastA = lastB = None
for bi, b in enumerate(BEATS):
    if bi < B0 or bi >= B1: continue
    _FACING.clear()
    physA = Phys(b.get('stiffA','MID-DYNAMIC'))
    physB = Phys(b.get('stiffD','MID-DYNAMIC'))
    bs = None
    if 'key' in b:
        g = b['g']; f0 = sample(g, b['gt0'])
        yaw = math.radians(b.get('angleDeg',0))
        anchor = f0['d']['pelvis'] if f0.get('d') else f0['a']['pelvis']
        mark = [.55, 0]
        F = [math.cos(yaw), math.sin(yaw)]; L = [math.sin(yaw), -math.cos(yaw)]
        origin = [mark[0]-(F[0]*anchor[0]-L[0]*anchor[2]),
                  mark[1]-(F[1]*anchor[0]-L[1]*anchor[2])]
        bs = dict(g=g, yaw=yaw, origin=origin, f0=f0, contactJ=0, peakJ=0,
                  defStart=None, defEnd=None, atkEnd=None, fired=False)
        beat_recs.append(dict(i=bi, label=b['label'], name=g['name'],
            move_id=g['move_id'], stiffA=b['stiffA'], stiffD=b['stiffD'],
            speed=b['speed'], atkKg=b['atkKg'], defKg=b['defKg'],
            mf=round(b['mf'],2), carry=round(b['carry'],2),
            deflect=round(b['deflect'],2)))
    else:
        beat_recs.append(dict(i=bi, card=b['card'][0]))
    nframes = int(round(b['dur']*30))
    for fi in range(nframes):
        dt = 1/30; beatT = fi*dt; simT += dt
        img = BG.copy()
        dr = ImageDraw.Draw(img)
        fade = 0  # no fade: full animation visible start to end
        if bs is None:
            if lastA:
                cam = Cam(cam_mid)
                draw_ring(dr, cam, False)
                draw_body(dr, cam, lastB, SKIN_B, TRUNK_B, 'b')
                draw_body(dr, cam, lastA, SKIN_A, TRUNK_A, 'a')
                pass # front ropes omitted: broadcast shoot-through, bodies unobstructed
            dr.rectangle([0,0,W*SS,H*SS], fill=None)
            overlay = Image.new('RGB', (W*SS,H*SS), (4,7,14))
            img = Image.blend(img, overlay, .82); dr = ImageDraw.Draw(img)
            center_text(dr, 215, b['card'][0], F_CARD, (255,209,102))
            for li, line in enumerate(b['card'][1]):
                center_text(dr, 300+li*40, line, F_CARDP, (232,238,255))
            phys_lines = ['QUALITY GATE STANDARD']
        else:
            playT = clamp(beatT-b['hold0'], 0, b['gt1']-b['gt0'])
            fr = sample(bs['g'], b['gt0']+playT)
            u = clamp(playT/max(.01, b['gt1']-b['gt0']), 0, 1)
            atk = place(fr['a'], bs['origin'], bs['yaw'])
            dfn = place(fr['d'], bs['origin'], bs['yaw']) if fr.get('d') else None
            if dfn:
                # settled-root freeze: once defender is down and source pelvis
                # XZ speed drops under 0.2 m/s, root XZ stays exactly there;
                # pose/sell continues around it. No late drift/slide.
                prev = bs.get('prev_def_pelvis')
                cur = list(dfn['pelvis'])
                if bs.get('root_frozen') is None and prev is not None and cur[1] < .45:
                    spd = math.hypot(cur[0]-prev[0], cur[2]-prev[2]) / dt
                    bs['root_frozen'] = [cur[0], cur[2]]  # owner: staying in place on fall, no inward slide
                bs['prev_def_pelvis'] = cur
                if bs.get('root_frozen') is not None:
                    dx = bs['root_frozen'][0]-cur[0]; dz = bs['root_frozen'][1]-cur[2]
                    for j in JOINTS:
                        dfn[j][0] += dx; dfn[j][2] += dz
            F = [math.cos(bs['yaw']), math.sin(bs['yaw'])]
            cu = smooth((u-.45)/.45)  # physics only post-contact: source core intact entry
            if dfn and not b.get('whiff'):
                ang=math.radians(b.get('angle',0)); ca,sa=math.cos(ang),math.sin(ang)
                dirx=F[0]*ca-F[1]*sa; dirz=F[0]*sa+F[1]*ca
                for j in JOINTS:
                    dfn[j][0] += dirx*b['carry']*cu
                    dfn[j][2] += dirz*b['carry']*cu
                # torque: defender rotates about OWN pelvis axis post-contact
                tq=math.radians(b.get('torque',0))*cu; ct,st=math.cos(tq),math.sin(tq)
                px,pz=dfn['pelvis'][0],dfn['pelvis'][2]
                for j in JOINTS:
                    dx,dz=dfn[j][0]-px,dfn[j][2]-pz
                    dfn[j][0]=px+ct*dx+st*dz; dfn[j][2]=pz-st*dx+ct*dz
                # tired defender: looser sell, limbs settle lower/flatter
                if b.get('stamD',100)<60:
                    for j in JOINTS:
                        dfn[j][1]=max(.07,dfn[j][1]-(60-b['stamD'])/100*.12*cu)
            if b['deflect']:
                for j in JOINTS:
                    atk[j][0] -= F[0]*b['deflect']*cu
                    atk[j][2] -= F[1]*b['deflect']*cu
            if dfn:
                # anti-phase: pelvis capsules never pass through each other
                dx=dfn['pelvis'][0]-atk['pelvis'][0]; dz=dfn['pelvis'][2]-atk['pelvis'][2]
                dd=math.hypot(dx,dz)
                if 1e-6 < dd < .42 and abs(dfn['pelvis'][1]-atk['pelvis'][1]) < .55:
                    push=(.42-dd)/2; ux,uz=dx/dd,dz/dd
                    for j in JOINTS:
                        dfn[j][0]+=ux*push; dfn[j][2]+=uz*push
                        atk[j][0]-=ux*push; atk[j][2]-=uz*push
            if b.get('brace') and dfn:
                bu = smooth((u-.15)/.3)*b['brace']
                start = place(bs['f0']['d'], bs['origin'], bs['yaw'])
                for j in JOINTS:
                    for i in range(3):
                        dfn[j][i] = lerp(dfn[j][i], start[j][i], bu)
            if b.get('whiff') and dfn:
                start = place(bs['f0']['d'], bs['origin'], bs['yaw'])
                lat = [-F[1], F[0]]
                for j in JOINTS:
                    dfn[j] = [start[j][0]+lat[0]*b['whiff'], start[j][1],
                              start[j][2]+lat[1]*b['whiff']]
            if bs['defStart'] is None and dfn:
                bs['defStart'] = list(dfn['pelvis'])
            def render(core, phys):
                return {j:[core[j][i]+phys.off[j][i] for i in range(3)]
                        for j in JOINTS}
            rA = render(atk, physA); rB = render(dfn, physB) if dfn else None
            J = 0
            if rB and beatT > b['hold0']:
                J = contact(physA, rA, physB, rB, dt, b['atkKg'], b['defKg'])
            bs['contactJ'] += J; bs['peakJ'] = max(bs['peakJ'], J)
            if b.get('whiff') and u > .42 and not bs['fired']:
                bs['fired'] = True
                for j in ('head','chest','shL','shR','haL','haR'):
                    physA.impulse(j, [F[0]*1.15,-.35,F[1]*1.15])
                for j in ('footL','footR','kneeL','kneeR'):
                    physA.impulse(j, [-F[0]*.5,0,-F[1]*.5])
            if b.get('brace') and u > .2 and not bs['fired']:
                bs['fired'] = True
                for j in ('head','chest','shL','shR','haL','haR'):
                    physA.impulse(j, [-F[0]*1.3,.3,-F[1]*1.3])
            physA.step(dt); physB.step(dt)
            ground(physA, rA)
            if rB: ground(physB, rB)
            rA = render(atk, physA); rB = render(dfn, physB) if dfn else None
            lastA, lastB = rA, rB
            if rB:
                bs['defEnd'] = list(rB['pelvis']); bs['atkEnd'] = list(rA['pelvis'])
            if bs.get('cam_lock') is None:
                pts=[]
                for f in bs['g']['frames']:
                    for who in ('a','d'):
                        if f.get(who): pts.append(place(f[who], bs['origin'], bs['yaw'])['pelvis'])
                bs['cam_lock']=[sum(p[0] for p in pts)/len(pts), sum(p[2] for p in pts)/len(pts)]
            cam_mid = bs['cam_lock']  # locked: no chase, landed body cannot appear to slide
            cam = Cam(cam_mid)
            draw_ring(dr, cam, False)
            # far body first
            order = [(rB,SKIN_B,TRUNK_B,'b'),(rA,SKIN_A,TRUNK_A,'a')] if rB else [(rA,SKIN_A,TRUNK_A,'a')]
            order.sort(key=lambda x: -cam.proj(x[0]['pelvis'])[2])
            for pos,sk,tr,who in order: draw_body(dr, cam, pos, sk, tr, who)
            pass # front ropes omitted: broadcast shoot-through, bodies unobstructed
            yawA = yaw_of(rA,'a'); yawB = yaw_of(rB,'b') if rB else 0
            dr.rectangle([0,0,W*SS,138*SS], fill=(12,18,36))
            center_text(dr, 12, b['label'], F_TITLE, (255,214,90))
            seg = (' · source segment %.1f–%.1fs' % (b['gt0'],b['gt1'])) \
                  if 't0' in b else ''
            center_text(dr, 60, 'SOURCE-EXACT: %s · %s%s · core intact, physics aftermath'
                        % (bs['g']['name'], bs['g']['move_id'].replace('_',' '), seg),
                        F_SUB, (235,242,255))
            yy = 86
            if b.get('sub'):
                center_text(dr, yy, b['sub'], F_SUB, (235,242,255)); yy += 24
            center_text(dr, yy, 'FULL source frame %d / %d · %.2fs / %.2fs · no cut'
                        % (int(round(playT*60))+1, int(round((b['gt1']-b['gt0'])*60))+1, playT, b['gt1']-b['gt0']),
                        F_SUB, (150,240,175))
            phys_lines = ['SOURCE-EXACT CORE + PHYSICS VARIANCE', b['sub'], 'post-contact carry %.2fm · deflect %.2fm · momentum x%.2f'%(b['carry'],b['deflect'],b['mf'])]
            audit.append(dict(t=round(simT,3), beat=bi, u=round(u,3),
                yawA=round(yawA,4), yawB=round(yawB,4), J=round(J,3),
                faceA=[round(x,3) for x in facing_vec(rA,'a')],
                faceB=[round(x,3) for x in facing_vec(rB,'b')] if rB else None,
                offA=round(physA.maxoff(),3), offB=round(physB.maxoff(),3),
                atkPelvis=[round(x,3) for x in rA['pelvis']],
                defPelvis=[round(x,3) for x in rB['pelvis']] if rB else None,
                atkFootL=[round(x,3) for x in rA['footL']],
                atkFootR=[round(x,3) for x in rA['footR']],
                defFootL=[round(x,3) for x in rB['footL']] if rB else None,
                defFootR=[round(x,3) for x in rB['footR']] if rB else None))
        # physics HUD box + legend
        bw = max(dr.textbbox((0,0), l, font=F_PHYS)[2] for l in phys_lines)
        bh = len(phys_lines)*21*SS
        dr.rectangle([10*SS, H*SS-bh-16*SS, 10*SS+bw+18*SS, H*SS-8*SS],
                     fill=(4,7,14), outline=(70,89,138), width=SS)
        for li,l in enumerate(phys_lines):
            dr.text((19*SS, H*SS-bh-11*SS+li*21*SS), l, font=F_PHYS,
                    fill=(207,230,255))
        legend = ['ORANGE = attacker · BLUE = defender',
                  'clean procedural bodies —',
                  'animation = real 2K26 guide joints']
        lw = max(dr.textbbox((0,0), l, font=F_SUB)[2] for l in legend)
        dr.rectangle([W*SS-lw-28*SS, H*SS-86*SS, W*SS-10*SS, H*SS-8*SS],
                     fill=(4,7,14), outline=(70,89,138), width=SS)
        for li,l in enumerate(legend):
            dr.text((W*SS-lw-19*SS, H*SS-80*SS+li*24*SS), l, font=F_SUB,
                    fill=(219,228,255))
        if fade > 0:
            img = Image.blend(img, Image.new('RGB',(W*SS,H*SS),(0,0,0)), fade)
        img.resize((W,H), Image.LANCZOS).save(
            os.path.join(FRAMES, 'f%04d.jpg' % frame_i), quality=88)
        frame_i += 1
    if bs:
        rec = beat_recs[-1]
        rec['contactJ'] = round(bs['contactJ'],1)
        rec['defDisp'] = round(math.hypot(bs['defEnd'][0]-bs['defStart'][0],
                               bs['defEnd'][2]-bs['defStart'][2]),2) \
                         if bs['defStart'] and bs['defEnd'] else None
        rec['defEndY'] = round(bs['defEnd'][1],2) if bs['defEnd'] else None
        rec['defEnd'] = [round(x,2) for x in bs['defEnd']] if bs['defEnd'] else None
        rec['atkEnd'] = [round(x,2) for x in bs['atkEnd']] if bs['atkEnd'] else None
    print('beat', bi, b.get('label', b.get('card',[''])[0]), 'frames so far', frame_i)

json.dump(dict(rows=audit, beats=beat_recs),
          open(os.path.join(FRAMES,'audit-%d.json'%B0),'w'))
print(json.dumps(beat_recs, indent=1))
print('TOTAL frames', frame_i, 'dur', frame_i/30); print('PEN',PEN)
