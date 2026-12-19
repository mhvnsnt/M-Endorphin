#!/usr/bin/env python3
import json,os,sys,shutil
import numpy as np
from PIL import Image,ImageDraw
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-tired-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17');sys.path.insert(0,OUT)
import audit843 as A
from render_lib import *
A.EC=OUT+'/exactcache/'
for fp in os.listdir(OUT+'/fetch'):
    if fp.endswith('.json'): A.FETCH[fp[:-5]]=OUT+'/fetch/'+fp
BEATS=[
 dict(card=('M-ENDORPHIN — PEDIGREE / SWEET CHIN MUSIC / TIRED BRANCHES',
   ['Source-exact WWE 2K26 branches, full moveset-preview length.','Orange = attacker, blue = defender. Gate status on screen.','Fresh = attacker stays up. Tired = attacker stays down with opponent.']),dur=3.0),
 dict(title='PEDIGREE 3 — FRESH (motion 50734, 516f)',sub='attacker ends UP, defender down · GATE PASS · atk F84AF2D4 def D9398EB9',a='F84AF2D43031C793',d='D9398EB956ED76E0'),
 dict(title='PEDIGREE 2 — FRESH (motion 50334, 444f)',sub='attacker ends UP, defender down · GATE FAIL below_floor (def min_y -0.108) · atk 63FADB2D def 98607715',a='63FADB2DAA6C3B4F',d='986077154411A3FC'),
 dict(title='PEDIGREE 2 — TIRED STAY-DOWN (motion 50334, 418f)',sub='BOTH end down, attacker stays down with opponent · GATE PASS · atk 5AE7C62D def A1732C15',a='5AE7C62DA52A4DED',d='A1732C154952EE3E'),
 dict(title='SWEET CHIN MUSIC 2 — FRESH (motion 50051, 182f)',sub='attacker ends UP, defender down · GATE FAIL pelvis_penetration (sep min 0.107m) · atk D6E2EA5C def 2151A644',a='D6E2EA5C3134E52B',d='2151A64468935A38'),
 dict(title='SWEET CHIN MUSIC 2 — TIRED STAY-DOWN (motion 50051, 192f)',sub='attacker collapses prone beside defender · GATE FAIL pelvis_penetration · atk D6FDDA5C def 21369644',a='D6FDDA5C314B91B3',d='21369644687C7750'),
 dict(title='SWEET CHIN MUSIC 2 — TIRED BOTH DOWN (motion 50051, 315f)',sub='both end down, attacker sits up slow · GATE PASS · atk CF83355C def 2A645B44',a='CF83355C2D652F69',d='2A645B446DD4A47A'),
 dict(title='CORKSCREW AXE KICK — FRESH (motion 33033, 263f)',sub='strike family · attacker ends UP · GATE PASS · atk 8D7BF0DA def 2DEA45E2',a='8D7BF0DA389694D6',d='2DEA45E28F2EAE20'),
 dict(title='CORKSCREW AXE KICK — TIRED (motion 33033, 234f)',sub='strike family · attacker ends DOWN with opponent · GATE PASS · atk 2E01D4E2 def 8D7BF2DA',a='2E01D4E28F427FFE',d='8D7BF2DA3896983C'),
]
BG=bg()
FR=OUT+'/frames'; shutil.rmtree(FR,ignore_errors=True); os.makedirs(FR)
fi=0; sheet_rows=[]
for b in BEATS:
    if 'card' in b:
        n=int(b['dur']*30)
        for i in range(n):
            img=bg(); dr=ImageDraw.Draw(img)
            dr.rectangle([0,0,1280,720],fill=(8,12,24))
            t,lines=b['card']
            bb=dr.textbbox((0,0),t,font=font(34)); dr.text(((1280-(bb[2]-bb[0]))/2,220),t,font=font(34),fill=(255,209,102))
            for li,l in enumerate(lines):
                bb=dr.textbbox((0,0),l,font=font(20)); dr.text(((1280-(bb[2]-bb[0]))/2,300+li*38),l,font=font(20),fill=(232,238,255))
            img.save(f'{FR}/f{fi:05d}.jpg',quality=88); fi+=1
        continue
    PA,PB=A.exact_poses(b['a']),A.exact_poses(b['d'])
    n=min(len(PA),len(PB)); PA,PB=PA[:n],PB[:n]
    mid=np.median(np.concatenate([PA[:,0,[0,2]],PB[:,0,[0,2]]]),axis=0)
    hold0,hold1=21,42  # 0.7s / 1.4s at 30fps
    total=hold0+int(np.ceil(n/2))+hold1
    thumbs=[]
    for i in range(total):
        sf=min(n-1,max(0,(i-hold0)*2))
        img=BG.copy(); dr=ImageDraw.Draw(img); cam=Cam([mid[0],mid[1]],1280,720,dist=4.0)
        draw_ring(dr,cam); draw_body(dr,cam,PB[sf],SKIN_B,TRUNK_B); draw_body(dr,cam,PA[sf],SKIN_A,TRUNK_A)
        dr.rectangle([0,0,1280,86],fill=(8,12,24))
        dr.text((24,12),b['title'],font=font(30),fill=(255,209,102))
        dr.text((24,52),b['sub'],font=font(17),fill=(232,238,255))
        dr.text((24,682),f"source frame {sf}/{n-1} · 60Hz source, full branch",font=font(16),fill=(20,30,60))
        img.save(f'{FR}/f{fi:05d}.jpg',quality=88); fi+=1
        if i in (hold0,hold0+int(n/4),hold0+int(n/2),total-hold1-1,total-1):
            thumbs.append(img.resize((256,144)))
    row=Image.new('RGB',(1280,170),(10,10,20)); rd=ImageDraw.Draw(row)
    rd.text((8,4),b['title']+' | '+b['sub'],font=font(15),fill=(255,220,120))
    for i,t in enumerate(thumbs): row.paste(t,(i*256,24))
    sheet_rows.append(row)
    print(b['title'],'frames',total,flush=True)
sheet=Image.new('RGB',(1280,170*len(sheet_rows)),(0,0,0))
for i,r in enumerate(sheet_rows): sheet.paste(r,(0,i*170))
sheet.save(OUT+'/contact-sheet.jpg',quality=88)
print('total frames',fi,'dur',fi/30)
