#!/usr/bin/env python3
import json,os,sys,shutil
import numpy as np
from PIL import Image,ImageDraw
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-pinorbit-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17');sys.path.insert(0,H+'/workspace/m-endorphin-tired-dec18')
import audit843 as A
from render_lib import *
A.EC=OUT+'/exactcache/'
for fp in os.listdir(H+'/workspace/m-endorphin-tired-dec18/fetch'):
    if fp.endswith('.json'): A.FETCH[fp[:-5]]=H+'/workspace/m-endorphin-tired-dec18/fetch/'+fp
import importlib.util
spec=importlib.util.spec_from_file_location('triage',H+'/workspace/m-endorphin-moreperfect-dec18/triage.py')
tr=importlib.util.module_from_spec(spec);spec.loader.exec_module(tr);A.EC=OUT+'/exactcache/';tr.audit843.EC=A.EC

def poses(beat):
    PA,PB=A.exact_poses(beat['a']),A.exact_poses(beat['d'])
    if beat['form']=='anim_origin':
        x,z=beat['anim'];PB=PB.copy();PB[...,0]+=-z/100;PB[...,2]+=x/100
    elif beat['form']=='jopp_yaw':
        opp,yaw,src=tr.opp_of(beat['a']);PB=tr.place(PB,(opp,yaw))
    n=min(len(PA),len(PB));return PA[:n],PB[:n]

BEATS=[
 dict(card=('M-ENDORPHIN — SCM STAY-DOWN PIN ORBIT FIX + DOWN-ORBIT GATE',
   ['Orange = attacker, blue = defender. Procedural bodies, source-exact FK, full branch.',
    'SCM pin: defender placed by attacker J_anim_origin frame0 (translate only, no yaw).',
    'Gate FAIL = not shown. Class: 192/207 registry both-down PASS, 15 FAIL held.']),dur=3.0),
 dict(title='SWEET CHIN MUSIC 2 — STAY-DOWN PIN FIXED (192f)',form='anim_origin',anim=[-1.5391,-163.0],
   sub='GATE PASS · sep0 0.141->1.636m · end sep 1.265->0.398m pin · orbit 102->59deg · atk D6FDDA5C def 21369644',
   a='D6FDDA5C314B91B3',d='21369644687C7750'),
 dict(title='SIT-OUT POWERBOMB 1 — BOTH DOWN (109f)',form='raw',
   sub='GATE PASS · sep_end 0.378m · down-orbit 12.8deg · down contact med 0.168m',
   a='06E47AA33E18CC85',d='671A66A9BD2069A6'),
 dict(title='FLOAT-OVER NECKBREAKER 2 — BOTH DOWN (146f)',form='raw',
   sub='GATE PASS · sep_end 0.457m · down-orbit 27.0deg · down contact med 0.135m',
   a='B191D22FD2CF33A1',d='6685BE38C5D6FFC2'),
 dict(title='F-5 1 — BOTH DOWN, J_OPPONENT PLACEMENT (185f)',form='jopp_yaw',
   sub='GATE PASS · sep_end 0.395m · down-orbit 2.8deg · down contact med 0.075m',
   a='279A9B2B6489675E',d='DC5809345762CDF5'),
]
BG=bg();FR=OUT+'/frames';shutil.rmtree(FR,ignore_errors=True);os.makedirs(FR)
fi=0;sheet_rows=[]
for b in BEATS:
    if 'card' in b:
        for i in range(int(b['dur']*30)):
            img=Image.new('RGB',(1280,720),(8,12,24));dr=ImageDraw.Draw(img)
            t,lines=b['card'];bb=dr.textbbox((0,0),t,font=font(32))
            dr.text(((1280-(bb[2]-bb[0]))/2,220),t,font=font(32),fill=(255,209,102))
            for li,l in enumerate(lines):
                bb=dr.textbbox((0,0),l,font=font(20));dr.text(((1280-(bb[2]-bb[0]))/2,300+li*38),l,font=font(20),fill=(232,238,255))
            img.save(f'{FR}/f{fi:05d}.jpg',quality=88);fi+=1
        continue
    PA,PB=poses(b);n=len(PA)
    mid=np.median(np.concatenate([PA[:,0,[0,2]],PB[:,0,[0,2]]]),axis=0)
    hold0,hold1=21,42;total=hold0+int(np.ceil(n/2))+hold1;thumbs=[]
    for i in range(total):
        sf=min(n-1,max(0,(i-hold0)*2))
        img=BG.copy();dr=ImageDraw.Draw(img);cam=Cam([mid[0],mid[1]],1280,720,dist=4.2)
        draw_ring(dr,cam);draw_body(dr,cam,PB[sf],SKIN_B,TRUNK_B);draw_body(dr,cam,PA[sf],SKIN_A,TRUNK_A)
        dr.rectangle([0,0,1280,86],fill=(8,12,24))
        dr.text((24,12),b['title'],font=font(30),fill=(255,209,102))
        dr.text((24,52),b['sub'],font=font(17),fill=(232,238,255))
        dr.text((24,682),f"source frame {sf}/{n-1} · 60Hz source, full branch",font=font(16),fill=(20,30,60))
        img.save(f'{FR}/f{fi:05d}.jpg',quality=88);fi+=1
        if i in (hold0,hold0+int(n/4),hold0+int(n/2),total-hold1-1,total-1): thumbs.append(img.resize((256,144)))
    row=Image.new('RGB',(1280,170),(10,10,20));rd=ImageDraw.Draw(row)
    rd.text((8,4),b['title']+' | '+b['sub'],font=font(15),fill=(255,220,120))
    for i,t in enumerate(thumbs): row.paste(t,(i*256,24))
    sheet_rows.append(row);print(b['title'],'frames',total,flush=True)
sheet=Image.new('RGB',(1280,170*len(sheet_rows)),(0,0,0))
for i,r in enumerate(sheet_rows): sheet.paste(r,(0,i*170))
sheet.save(OUT+'/contact-sheet.jpg',quality=88)
print('total frames',fi,'dur',fi/30)
