#!/usr/bin/env python3
import os, sys, json, math, shutil
import numpy as np
from PIL import Image, ImageDraw
H = os.path.expanduser('~'); OUT = H+'/workspace/m-endorphin-german-spin-dec18'
sys.path.insert(0, H+'/workspace/m-endorphin-tired-dec18')
sys.path.insert(0, OUT)
from render_lib import *
from build_spin import body_yaw

res = json.load(open(OUT+'/spin_results.json'))
z = np.load(OUT+'/spin_variants.npz')

BEATS = [dict(card=('GERMAN SUPLEX 6 TIRED — ORIENTATION FIXED + CODED SPIN',
 ['Default: attacker stays PERPENDICULAR on his back, no rotation (torque below friction).',
  'Spin only with real angular impulse: 45 / 90 / 180 / 360 degrees, each labelled.',
  'Physics: I=26 kg·m², mat friction torque 28.6 Nm (alpha 1.10 rad/s²) same for all;',
  'only release angular velocity changes. Source throw intact through landing.',
  'Dial bottom-right = attacker body-axis rotation since back contact.']), dur=4.0)]

def add(group, name, motion):
    for m in res[group]:
        BEATS.append(dict(
            title=f"{name} — {m['label']}",
            sub=(f"entry {m['entry_mps']} m/s · defender {m['def_mass_kg']} kg · atk stamina {m['atk_stamina']} · "
                 f"release ω {m['omega0_deg_s']}°/s · angular impulse {m['angular_impulse_Nms']} N·m·s · "
                 f"friction stops spin in {m['spin_stop_s']}s"),
            sub2=m['reason'],
            PA=z[f"{group}_{m['key']}_atk"], PB=z[f"{group}_{m['key']}_def"],
            blend=m['blend_frame'], target=m['target_deg']))

add('german','GERMAN SUPLEX 6 TIRED',50984)
add('rocket','ROCKET KICK 1 TIRED (same system)',33029)

BG = bg(); FR = OUT+'/frames'; shutil.rmtree(FR, ignore_errors=True); os.makedirs(FR)
fi = 0; sheet = []
for b in BEATS:
    if 'card' in b:
        for i in range(int(b['dur']*30)):
            img = bg(); dr = ImageDraw.Draw(img); dr.rectangle([0,0,1280,720], fill=(8,12,24))
            t, lines = b['card']; bb = dr.textbbox((0,0), t, font=font(30))
            dr.text(((1280-(bb[2]-bb[0]))/2, 180), t, font=font(30), fill=(255,209,102))
            for li, l in enumerate(lines):
                bb = dr.textbbox((0,0), l, font=font(18))
                dr.text(((1280-(bb[2]-bb[0]))/2, 270+li*38), l, font=font(18), fill=(232,238,255))
            img.save(f'{FR}/f{fi:05d}.jpg', quality=88); fi += 1
        continue
    PA, PB = b['PA'].astype(float), b['PB'].astype(float); n = len(PA)
    mid = np.median(np.concatenate([PA[:,0,[0,2]], PB[:,0,[0,2]]]), axis=0)
    yaw0 = body_yaw(PA, b['blend'])
    hold0, hold1 = 15, 30; total = hold0 + int(np.ceil(n/2)) + hold1; thumbs = []
    for i in range(total):
        sf = min(n-1, max(0, (i-hold0)*2))
        img = BG.copy(); dr = ImageDraw.Draw(img)
        cam = Cam([mid[0], mid[1]], 1280, 720, dist=4.1)
        draw_ring(dr, cam); draw_body(dr, cam, PB[sf], SKIN_B, TRUNK_B); draw_body(dr, cam, PA[sf], SKIN_A, TRUNK_A)
        dr.rectangle([0,0,1280,104], fill=(8,12,24))
        dr.text((24,10), b['title'], font=font(30), fill=(255,209,102))
        dr.text((24,50), b['sub'], font=font(16), fill=(232,238,255))
        dr.text((24,76), b['sub2'], font=font(16), fill=(160,220,160))
        # orientation dial
        if sf >= b['blend']:
            dyaw = math.degrees((body_yaw(PA, sf)-yaw0+math.pi) % (2*math.pi)-math.pi)
            # unwrap near target for >180 display
            if b['target'] > 180 and dyaw < 0: dyaw += 360
            phase = 'ON BACK — ' + ('NO ROTATION' if b['target']==0 else 'SPINNING (friction decelerating)')
        else:
            dyaw = 0.0; phase = 'SOURCE THROW'
        cx, cy, r = 1175, 610, 62
        dr.ellipse([cx-r,cy-r,cx+r,cy+r], fill=(8,12,24), outline=(255,209,102), width=3)
        a0 = -math.pi/2
        dr.line([cx,cy,cx+r*0.85*math.cos(a0),cy+r*0.85*math.sin(a0)], fill=(120,130,150), width=3)
        a1 = a0 + math.radians(dyaw)
        dr.line([cx,cy,cx+r*0.85*math.cos(a1),cy+r*0.85*math.sin(a1)], fill=(255,140,40), width=5)
        dr.ellipse([cx-5,cy-5,cx+5,cy+5], fill=(255,209,102))
        txt = f"{dyaw:.0f}° / {b['target']}°"
        bb = dr.textbbox((0,0), txt, font=font(20))
        dr.text((cx-(bb[2]-bb[0])/2, cy+r+6), txt, font=font(20), fill=(8,12,24))
        dr.text((24,682), f"frame {sf}/{n-1} · 60Hz source · {phase}", font=font(16), fill=(20,30,60))
        img.save(f'{FR}/f{fi:05d}.jpg', quality=88); fi += 1
        if i in (hold0, hold0+int(n/4), hold0+int(n/2), total-hold1-1, total-1):
            thumbs.append(img.resize((256,144)))
    row = Image.new('RGB',(1280,170),(10,10,20)); rd = ImageDraw.Draw(row)
    rd.text((8,4), b['title'], font=font(15), fill=(255,220,120))
    for i,t in enumerate(thumbs): row.paste(t,(i*256,24))
    sheet.append(row); print(b['title'], 'render frames', total, flush=True)
sh = Image.new('RGB',(1280,170*len(sheet)),(0,0,0))
for i,r in enumerate(sheet): sh.paste(r,(0,i*170))
sh.save(OUT+'/contact-sheet.jpg', quality=88); print('total', fi, fi/30)
