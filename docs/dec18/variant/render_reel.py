#!/usr/bin/env python3
import os,sys,json,shutil
import numpy as np
from PIL import Image,ImageDraw
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-variant-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-tired-dec18')
from render_lib import *
meta=json.load(open(OUT+'/created_variants.json'))
BEATS=[dict(card=('M-ENDORPHIN — CREATED TIRED VARIANTS (variant system)',
 ['WWE 2K tired = a BRANCH inside the motion, not a named move (see VARIANT_SYSTEM.md).',
  'These 3 moves have NO tired branch in held clips. Created here: source core intact',
  'through impact, then a real donor tired stay-down segment blended at the landing.',
  'CREATED-VARIANT = ours, labelled. Orange = attacker, blue = defender.']),dur=3.5)]
for m in meta:
    z=np.load(f"{OUT}/created_{m['motion']}.npz")
    BEATS.append(dict(title=f"{m['name'].upper()} — FRESH (SOURCE, motion {m['motion']}, {m['frames']}f)",
        sub=f"attacker lands down f{m['blend_frame']} then gets UP (pelvis {m['atk_pelvis_y_fresh_end']}m) · GATE PASS · atk {m['a'][:8]} def {m['d'][:8]}",
        PA=z['fresh_atk'],PB=z['def_'],blend=None))
    BEATS.append(dict(title=f"{m['name'].upper()} — CREATED TIRED VARIANT (not source)",
        sub=f"source intact to landing f{m['blend_frame']}, then donor: {m['donor']} {m['donor_a'][:8]} seg@{m['donor_seg_start']} x{m['donor_time_stretch']} · attacker STAYS DOWN (pelvis {m['atk_pelvis_y_created_end']}m)",
        PA=z['atk'],PB=z['def_'],blend=m['blend_frame']))
BG=bg(); FR=OUT+'/frames'; shutil.rmtree(FR,ignore_errors=True); os.makedirs(FR)
fi=0; sheet=[]
for b in BEATS:
    if 'card' in b:
        for i in range(int(b['dur']*30)):
            img=bg(); dr=ImageDraw.Draw(img); dr.rectangle([0,0,1280,720],fill=(8,12,24))
            t,lines=b['card']; bb=dr.textbbox((0,0),t,font=font(32))
            dr.text(((1280-(bb[2]-bb[0]))/2,200),t,font=font(32),fill=(255,209,102))
            for li,l in enumerate(lines):
                bb=dr.textbbox((0,0),l,font=font(19)); dr.text(((1280-(bb[2]-bb[0]))/2,290+li*36),l,font=font(19),fill=(232,238,255))
            img.save(f'{FR}/f{fi:05d}.jpg',quality=88); fi+=1
        continue
    PA,PB=b['PA'].astype(float),b['PB'].astype(float); n=len(PA)
    mid=np.median(np.concatenate([PA[:,0,[0,2]],PB[:,0,[0,2]]]),axis=0)
    hold0,hold1=21,45; total=hold0+int(np.ceil(n/2))+hold1; thumbs=[]
    for i in range(total):
        sf=min(n-1,max(0,(i-hold0)*2))
        img=BG.copy(); dr=ImageDraw.Draw(img); cam=Cam([mid[0],mid[1]],1280,720,dist=4.0)
        draw_ring(dr,cam); draw_body(dr,cam,PB[sf],SKIN_B,TRUNK_B); draw_body(dr,cam,PA[sf],SKIN_A,TRUNK_A)
        dr.rectangle([0,0,1280,86],fill=(8,12,24))
        dr.text((24,12),b['title'],font=font(28),fill=(255,209,102))
        dr.text((24,52),b['sub'],font=font(15),fill=(232,238,255))
        phase=''
        if b['blend'] is not None:
            phase=' · SOURCE CORE' if sf<b['blend'] else (' · BLEND TO DONOR TIRED SEGMENT' if sf<b['blend']+50 else ' · DONOR TIRED STAY-DOWN')
        dr.text((24,682),f"frame {sf}/{n-1} · 60Hz source{phase}",font=font(16),fill=(20,30,60))
        img.save(f'{FR}/f{fi:05d}.jpg',quality=88); fi+=1
        if i in (hold0,hold0+int(n/4),hold0+int(n/2),total-hold1-1,total-1): thumbs.append(img.resize((256,144)))
    row=Image.new('RGB',(1280,170),(10,10,20)); rd=ImageDraw.Draw(row)
    rd.text((8,4),b['title'],font=font(15),fill=(255,220,120))
    for i,t in enumerate(thumbs): row.paste(t,(i*256,24))
    sheet.append(row); print(b['title'],'render frames',total,flush=True)
sh=Image.new('RGB',(1280,170*len(sheet)),(0,0,0))
for i,r in enumerate(sheet): sh.paste(r,(0,i*170))
sh.save(OUT+'/contact-sheet.jpg',quality=88); print('total',fi,fi/30)
