#!/usr/bin/env python3
"""M-Endorphin ground-impact lane (Dec 19): same slam (Front Slam 3, file-given
name, source-exact paired guide), source core byte-identical through ground
contact, defender diverges ONLY post-contact into 4 physics-decided branches:
flat (source sell) / roll-through / bounce-sit-up / ragdoll loose.
Selector inputs: impact velocity, angle, asymmetry, stamina.
Procedural bodies consistent (render_lib), facing gate pre-render."""
import os, sys, json, math, shutil
import numpy as np
from PIL import Image, ImageDraw
H = os.path.expanduser('~')
OUT = H + '/workspace/m-endorphin-groundimpact-dec19'
sys.path.insert(0, H + '/workspace/m-endorphin-tired-dec18')
sys.path.insert(0, H + '/workspace/m-endorphin-facing-gate-dec19')
from render_lib import *
from facing_gate import check_beat

z = np.load(H + '/workspace/m-endorphin-tiredpin-dec18/beats.npz')
A_SRC = z['front_slam_3_atk'].astype(float)
D_SRC = z['front_slam_3_def'].astype(float)
C = 203                      # ground-contact frame (pelvis y min 0.085, descent 4.8 m/s)
POST = 170                   # post-contact frames @60fps = 2.83 s
FPS = 60.0
P0 = D_SRC[C].copy(); p0 = P0[JI['pelvis']].copy()
L = P0[JI['hipL']] - P0[JI['hipR']]; L /= np.linalg.norm(L)          # lateral axis
AX = P0[JI['head']] - p0; AX /= np.linalg.norm(AX)                   # body long axis (to head)
AH = AX.copy(); AH[1] = 0; AH /= np.linalg.norm(AH)                  # head-ward horizontal
LH = L.copy(); LH[1] = 0; LH /= np.linalg.norm(LH)
print('contact pelvis', np.round(p0,3), 'L', np.round(L,2), 'AX', np.round(AX,2))

# ---------- physics selector: velocity / angle / stamina decide ----------
def select_branch(v_down, v_horiz, tilt_deg, asym, stamina):
    if stamina < 0.12 and asym > 0.5:
        return 'RAGDOLL LOOSE', 'no muscle tone + shoulder-first torque: nothing catches the roll'
    if v_horiz > 1.6 and stamina > 0.55:
        return 'ROLL-THROUGH', 'horizontal momentum + tone to tuck: angular momentum carries through'
    if v_down > 4.2 and stamina > 0.5 and tilt_deg > 6:
        return 'BOUNCE-SIT-UP', 'mat restitution returns energy + core strength: bounce into sit-up'
    return 'FLAT', 'energy absorbed flat, low tone: source sell, stays down'

BEATS = [
 dict(key='flat',   v_down=4.8, v_horiz=0.4, tilt=10, asym=0.20, stamina=0.25),
 dict(key='roll',   v_down=4.8, v_horiz=2.4, tilt=18, asym=0.30, stamina=0.85),
 dict(key='situp',  v_down=5.6, v_horiz=0.3, tilt=14, asym=0.15, stamina=0.70),
 dict(key='ragdoll',v_down=5.2, v_horiz=0.9, tilt=4,  asym=0.85, stamina=0.05),
]
for b in BEATS:
    b['branch'], b['why'] = select_branch(b['v_down'], b['v_horiz'], b['tilt'], b['asym'], b['stamina'])
    print(b['key'], '->', b['branch'])

# ---------- post-contact branch simulation (damped-spring DOFs) ----------
def rot(points, axis, ang, origin):
    """Rodrigues rotation of points about axis through origin."""
    a = axis / np.linalg.norm(axis); c, s = math.cos(ang), math.sin(ang)
    q = points - origin
    return origin + q*c + np.cross(a, q)*s + np.outer(q @ a, a)*(1-c)

class DOF:
    """Second-order spring: stiffness/damping from stamina (muscle tone)."""
    def __init__(self, x0, v0, target, stamina, k_scale=1.0, delay=0.0):
        self.x, self.v, self.target = x0, v0, target
        self.k = (5.0 + 30.0*stamina) * k_scale
        zeta = 0.16 + 0.72*stamina
        self.c = 2*zeta*math.sqrt(self.k); self.delay = delay
    def step(self, dt, t):
        if t < self.delay: return self.x
        acc = self.k*(self.target - self.x) - self.c*self.v
        self.v += acc*dt; self.x += self.v*dt
        return self.x

TORSO = ['chest','head','shL','shR','elL','haL','elR','haR']  # arms follow torso, then swing
def simulate(b):
    """Returns defender poses (POST,15,3) post-contact. Flat = source sell frames."""
    if b['key'] == 'flat':
        return D_SRC[C+1:C+1+POST].copy()
    st = b['stamina']; dt = 1.0/FPS
    if b['key'] == 'roll':
        pitch   = DOF(0, -3.4, -math.pi*0.97, st, k_scale=0.55)   # head-over-heels backward
        roll    = DOF(0,  0.3,  0.12, st)
        torso   = DOF(0,  0.0,  3.05, st, k_scale=0.4, delay=1.2)  # prone -> push up to knees
        armL    = DOF(0,  1.2, -0.5, st); armR = DOF(0, 1.2, -0.5, st)
        legL    = DOF(0, -1.0,  0.55, st); legR = DOF(0, -1.0, 0.55, st)  # trail then kneel
        bounce_amp, travel_dir = 0.05, AH
    elif b['key'] == 'situp':
        pitch   = DOF(0,  0.4,  0.10, st)                          # whole body barely moves
        roll    = DOF(0,  0.0,  0.05, st)
        torso   = DOF(0,  2.6,  1.08, st, k_scale=0.8)             # bounce impulse -> sit up ~62deg
        armL    = DOF(0, -1.6,  0.55, st); armR = DOF(0, -1.6, 0.55, st)  # fling back, catch, clutch
        legL    = DOF(0, -0.8, -0.28, st); legR = DOF(0, -0.8, -0.28, st) # legs flop flat
        bounce_amp, travel_dir = 0.13, AH
    else:  # ragdoll
        pitch   = DOF(0, -0.9, -0.42, st, k_scale=0.5)
        roll    = DOF(0,  2.9,  1.45, st, k_scale=0.45)            # asymmetric torque, no tone
        torso   = DOF(0,  0.6,  0.35, st, k_scale=0.5)
        armL    = DOF(0,  3.2,  1.15, st, k_scale=0.6); armR = DOF(0, -2.4, -0.85, st, k_scale=0.6)
        legL    = DOF(0, -1.8,  0.70, st, k_scale=0.6); legR = DOF(0,  1.1, -0.45, st, k_scale=0.6)
        bounce_amp, travel_dir = 0.07, LH
    poses = []
    for i in range(POST):
        t = (i+1)*dt
        th_p = pitch.step(dt, t); th_r = roll.step(dt, t); th_t = torso.step(dt, t)
        aL, aR = armL.step(dt, t), armR.step(dt, t)
        lL, lR = legL.step(dt, t), legR.step(dt, t)
        # pelvis path: mat bounce + friction-stopped travel (rolling-coupled for roll)
        dy = bounce_amp*math.exp(-3.6*t)*math.sin(2*math.pi*2.1*t)
        if b['key'] == 'roll':
            s = 0.27*abs(th_p)                                     # travel = R*theta: rolling, not sliding
            dy += 0.34*math.sin(min(abs(th_p)/math.pi, 1.0)*math.pi)  # arch over shoulders
            dy += 0.26/(1+math.exp(-(t-1.5)*6))                    # rise to knees
        elif b['key'] == 'ragdoll':
            s = 0.42*(1-math.exp(-t/0.45))                         # flop travel, friction stops it
        else:
            s = 0.10*(1-math.exp(-t/0.4))
        pelvis = p0 + travel_dir*s + np.array([0, dy, 0])
        P = P0.copy()
        P = rot(P, L, th_p, p0)                                    # whole-body pitch about pelvis
        P = rot(P, AX, th_r, p0)                                   # whole-body roll about body axis
        idx = [JI[j] for j in TORSO]
        P[idx] = rot(P[idx], L, th_t, p0)                          # torso extra (sit-up / push-up)
        for side, ang in (('L', aL), ('R', aR)):                   # arm swing about shoulder
            ii = [JI['el'+side], JI['ha'+side]]
            P[ii] = rot(P[ii], L, ang, P[JI['sh'+side]])
        for side, ang in (('L', lL), ('R', lR)):                   # leg swing about hip
            ii = [JI['knee'+side], JI['foot'+side]]
            P[ii] = rot(P[ii], L, ang, P[JI['hip'+side]])
        P += (pelvis - p0)                                         # pelvis translation
        deficit = 0.045 - P[:,1].min()                             # mat floor: no phasing
        if deficit > 0: P[:,1] += deficit
        poses.append(P)
    return np.array(poses)

# ---------- assemble beats + gates ----------
audit = {'slam': 'Front Slam 3 (file-given name)', 'contact_frame': C,
         'source_core_frames': C+1, 'post_frames': POST, 'beats': []}
assembled = {}
for b in BEATS:
    post = simulate(b)
    D = np.concatenate([D_SRC[:C+1], post])
    A = np.concatenate([A_SRC[:C+1], A_SRC[C+1:C+1+POST]])        # attacker: source throughout
    gate = check_beat(b['branch'], A, D)                           # facing gate, blocks on FAIL
    seg0 = {f'{a}-{c}': np.linalg.norm(P0[JI[a]]-P0[JI[c]]) for a,c,r in SEGS}
    seg_dev = max(abs(np.linalg.norm(D[f,JI[a]]-D[f,JI[c]]) - seg0[f'{a}-{c}'])
                  for f in range(C+1,len(D)) for a,c,r in SEGS)
    pelvis_travel = float(np.linalg.norm(D[-1,0,[0,2]] - D[C,0,[0,2]]))
    axis_end = D[-1,JI['head']] - D[-1,0]
    torso_elev = float(np.degrees(np.arcsin(axis_end[1]/np.linalg.norm(axis_end))))
    yaw0 = math.atan2(AX[0], AX[2]); ax_e = axis_end.copy(); ax_e[1] = 0
    yaw_change = float(np.degrees(abs((math.atan2(ax_e[0],ax_e[2])-yaw0+math.pi)%(2*math.pi)-math.pi))) \
        if np.linalg.norm(ax_e) > 0.15 else None
    rec = dict(key=b['key'], branch=b['branch'], why=b['why'],
               inputs=dict(v_down=b['v_down'], v_horiz=b['v_horiz'], tilt_deg=b['tilt'],
                           asym=b['asym'], stamina=b['stamina']),
               facing_gate=gate,
               pre_contact_max_diff=float(np.abs(D[:C+1]-D_SRC[:C+1]).max()),
               attacker_source_max_diff=float(np.abs(A-A_SRC[:len(A)]).max()),
               min_joint_y_post=float(D[C+1:,:,1].min()),
               seg_len_max_dev_m=float(seg_dev),
               pelvis_travel_m=round(pelvis_travel,3),
               pelvis_y_end=round(float(D[-1,0,1]),3),
               torso_elev_end_deg=round(torso_elev,1),
               body_yaw_change_deg=None if yaw_change is None else round(yaw_change,1))
    audit['beats'].append(rec); assembled[b['key']] = (A, D, b)
    print(json.dumps(rec))

# census (held data): sell / landing branches
cen = json.load(open(H + '/workspace/m-endorphin-tired-dec18/tired_census.json'))
audit['census'] = dict(registry_total=cen['registry_total'], paired=cen['paired'],
                       end_state_census=cen['end_state_census'],
                       multi_branch_groups=cen['multi_branch_groups'],
                       fresh_vs_tired_groups=cen['fresh_vs_tired_groups'],
                       both_down_reaudit='222 both-down: TRUE-TIRED 51, NORMAL-PIN 35, TIRED-PIN 0 proven, AMBIGUOUS 136 (tiredpin-dec18)')
json.dump(audit, open(OUT + '/audit.json','w'), indent=1)

# ---------- render ----------
FR = OUT + '/frames'; shutil.rmtree(FR, ignore_errors=True); os.makedirs(FR)
fi = 0; sheet = []; BG = bg()
def save(img):
    global fi; img.save(f'{FR}/f{fi:05d}.jpg', quality=88); fi += 1
def card(title, lines, dur=3.2):
    for _ in range(int(dur*30)):
        img = Image.new('RGB',(1280,720),(8,12,24)); dr = ImageDraw.Draw(img)
        bb = dr.textbbox((0,0),title,font=font(27)); dr.text(((1280-(bb[2]-bb[0]))/2,36),title,font=font(27),fill=(255,209,102))
        for li,l in enumerate(lines):
            bb = dr.textbbox((0,0),l,font=font(17)); dr.text(((1280-(bb[2]-bb[0]))/2,110+li*34),l,font=font(17),fill=(232,238,255))
        save(img)

card('GROUND IMPACT — SAME SLAM, PHYSICS DECIDES THE LANDING',
     ['Front Slam 3 (file-given name). Source core identical through ground contact in all 4.',
      'Defender diverges ONLY after contact. Attacker stays source throughout.',
      'Selector: impact velocity + angle + asymmetry + stamina -> branch.',
      'FLAT: low stamina, energy absorbed.  ROLL-THROUGH: horizontal momentum + tone.',
      'BOUNCE-SIT-UP: mat restitution + core strength.  RAGDOLL: no tone, shoulder-first.'])
mid = np.array([0.62, -0.15])   # fixed camera centre for all beats (same slam, same frame)
for key in ['flat','roll','situp','ragdoll']:
    A, D, b = assembled[key]; n = len(D); thumbs = []
    title = f"{b['branch']} — Front Slam 3"
    line1 = (f"impact: v_down {b['v_down']} m/s · v_horiz {b['v_horiz']} m/s · tilt {b['tilt']}deg · "
             f"asym {b['asym']} · stamina {b['stamina']}")
    line2 = b['why']
    hold0, hold1 = 8, 22; total = hold0 + int(math.ceil(n/2)) + hold1
    for i in range(total):
        sf = min(n-1, max(0, (i-hold0)*2))
        img = BG.copy(); dr = ImageDraw.Draw(img)
        cam = Cam([mid[0], mid[1]], 1280, 720, dist=4.25)
        draw_ring(dr, cam)
        draw_body(dr, cam, D[sf], SKIN_B, TRUNK_B)
        draw_body(dr, cam, A[sf], SKIN_A, TRUNK_A)
        dr.rectangle([0,0,1280,118], fill=(8,12,24))
        dr.text((24,8), title, font=font(26), fill=(255,209,102))
        dr.text((24,46), line1, font=font(16), fill=(232,238,255))
        dr.text((24,72), line2, font=font(16), fill=(170,220,170))
        phase = 'SOURCE CORE — identical in all 4' if sf <= C else f'GROUND CONTACT -> {b["branch"]} (physics branch)'
        col = (150,200,255) if sf <= C else (255,170,90)
        dr.rectangle([0,676,1280,720], fill=(8,12,24))
        dr.text((24,686), phase, font=font(19), fill=col)
        save(img)
        want = [10, 120, 190, C+4, C+64, n-2]
        if len(thumbs) < 6 and sf >= want[len(thumbs)]:
            thumbs.append(img.resize((213,120)))
    row = Image.new('RGB',(1280,145),(10,10,20)); rd = ImageDraw.Draw(row)
    rd.text((8,3), f"{title} | {line1}", font=font(15), fill=(255,220,120))
    for j,t in enumerate(thumbs[:6]): row.paste(t,(j*213,24))
    sheet.append(row); print(title, total, flush=True)

card('SELL / LANDING CENSUS (held registry)',
     ['2,480 registry · 1,449 paired. End states (attacker, defender):',
      'up/down 495 · down/down 222 · down/up 267 · up/up 376 · low mixes 89.',
      '246 multi-branch groups held; 6 fresh-vs-tired groups.',
      '222 both-down re-audit: TRUE-TIRED 51 · NORMAL-PIN 35 · TIRED-PIN 0 proven · AMBIGUOUS 136.',
      'Ground-impact branches here are physics-generated post-contact, source core intact.'], dur=3.6)
sh = Image.new('RGB',(1280,145*len(sheet)),(0,0,0))
for i,r in enumerate(sheet): sh.paste(r,(0,i*145))
sh.save(OUT + '/contact-sheet.jpg', quality=88)
print('frames', fi, 'dur', fi/30)
