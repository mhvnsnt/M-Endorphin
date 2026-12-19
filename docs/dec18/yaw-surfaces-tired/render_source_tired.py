#!/usr/bin/env python3
import os, sys, json, math, shutil
import numpy as np
from PIL import Image, ImageDraw
H = os.path.expanduser('~'); OUT = H + '/workspace/m-endorphin-yaw-surfaces-tired-dec18'
sys.path.insert(0, H + '/workspace/m-endorphin-tired-dec18')
from render_lib import *
found = json.load(open(OUT + '/source_tired.json'))
FR = OUT + '/frames2'; shutil.rmtree(FR, ignore_errors=True); os.makedirs(FR)
fi = 0; sheet = []; BG = bg()
# card
for i in range(90):
    img = Image.new('RGB',(1280,720),(8,12,24)); dr = ImageDraw.Draw(img)
    t = 'SOURCE TIRED LAY-OUTS — 2K DOES TIRED SEVERAL WAYS'
    bb = dr.textbbox((0,0),t,font=font(28)); dr.text(((1280-(bb[2]-bb[0]))/2,180),t,font=font(28),fill=(255,209,102))
    for li,l in enumerate(['All SOURCE branches (not created): attacker hits move, lays out instead of getting up.',
                           '222 both-down in registry, 132 gate-pass, 14 full lay-out gate-pass.',
                           'Dive, strike, corner, grapple, ground/pin families shown.']):
        bb = dr.textbbox((0,0),l,font=font(18)); dr.text(((1280-(bb[2]-bb[0]))/2,270+li*40),l,font=font(18),fill=(232,238,255))
    img.save(f'{FR}/f{fi:05d}.jpg',quality=88); fi += 1
for a, m in found.items():
    z = np.load(f"{OUT}/source_tired_{a}.npz")
    PA, PB = z['atk'].astype(float), z['def_'].astype(float); n = len(PA)
    mid = np.median(np.concatenate([PA[:,0,[0,2]],PB[:,0,[0,2]]]),axis=0)
    hold0, hold1 = 12, 30; total = hold0 + int(math.ceil(n/3)) + hold1; thumbs=[]
    for i in range(total):
        sf = min(n-1, max(0,(i-hold0)*3))
        img = BG.copy(); dr = ImageDraw.Draw(img)
        cam = Cam([mid[0],mid[1]],1280,720,dist=4.3)
        draw_ring(dr,cam); draw_body(dr,cam,PB[sf],SKIN_B,TRUNK_B); draw_body(dr,cam,PA[sf],SKIN_A,TRUNK_A)
        dr.rectangle([0,0,1280,104],fill=(8,12,24))
        dr.text((24,10),f"SOURCE-TIRED {m['name']} ({m['family']})",font=font(28),fill=(255,209,102))
        dr.text((24,50),m['way']+' · SOURCE branch, not created',font=font(17),fill=(232,238,255))
        dr.text((24,76),f"end pelvis y atk {m['a_pelvis_y_end']:.2f} def {m['d_pelvis_y_end']:.2f} · both down lay-out",font=font(16),fill=(160,220,160))
        img.save(f'{FR}/f{fi:05d}.jpg',quality=88); fi += 1
        if i in (hold0, hold0+int(total/3), hold0+int(2*total/3), total-1): thumbs.append(img.resize((320,180)))
    row = Image.new('RGB',(1280,205),(10,10,20)); rd = ImageDraw.Draw(row)
    rd.text((8,3),m['name'],font=font(15),fill=(255,220,120))
    for i2,t in enumerate(thumbs): row.paste(t,(i2*320,24))
    sheet.append(row); print(m['name'],total,flush=True)
sh = Image.new('RGB',(1280,205*len(sheet)),(0,0,0))
for i,r in enumerate(sheet): sh.paste(r,(0,i*205))
sh.save(OUT+'/source-tired-contact.jpg',quality=88)
print('frames',fi,fi/30)
