#!/usr/bin/env python3
import os,sys,json,math,shutil
import numpy as np
from PIL import Image,ImageDraw
H=os.path.expanduser('~'); OUT=H+'/workspace/m-endorphin-midair-setup-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-tired-dec18')
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18')
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
from render_lib import *
import triage as T, audit843
audit843.EC=H+'/workspace/m-endorphin-moreperfect-dec18/exactcache/'
FR=OUT+'/frames'; shutil.rmtree(FR,ignore_errors=True); os.makedirs(FR,exist_ok=True)
fi=0; sheet=[]; BG=bg()
def save(img):
    global fi; img.save(f'{FR}/f{fi:05d}.jpg',quality=88); fi+=1
def card(title,lines,dur=3.2):
    for i in range(int(dur*30)):
        img=Image.new('RGB',(1280,720),(8,12,24)); dr=ImageDraw.Draw(img)
        bb=dr.textbbox((0,0),title,font=font(27)); dr.text(((1280-(bb[2]-bb[0]))/2,40),title,font=font(27),fill=(255,209,102))
        for li,l in enumerate(lines):
            bb=dr.textbbox((0,0),l,font=font(17)); dr.text(((1280-(bb[2]-bb[0]))/2,110+li*32),l,font=font(17),fill=(232,238,255))
        save(img)
def beat(title,lines,PA,PB,dist=4.4,phases=None,contact=None):
    n=min(len(PA),len(PB)); PA,PB=PA[:n],PB[:n]
    mid=np.median(np.concatenate([PA[:,0,[0,2]],PB[:,0,[0,2]]]),axis=0)
    hold0,hold1=12,24; total=hold0+int(math.ceil(n/2))+hold1; thumbs=[]
    for i in range(total):
        sf=min(n-1,max(0,(i-hold0)*2)); img=BG.copy(); dr=ImageDraw.Draw(img)
        cam=Cam([mid[0],mid[1]],1280,720,dist=dist); draw_ring(dr,cam)
        draw_body(dr,cam,PB[sf],SKIN_B,TRUNK_B); draw_body(dr,cam,PA[sf],SKIN_A,TRUNK_A)
        dr.rectangle([0,0,1280,132],fill=(8,12,24)); dr.text((24,8),title[:80],font=font(24),fill=(255,209,102))
        for li,l in enumerate(lines[:3]): dr.text((24,42+li*23),str(l)[:122],font=font(15),fill=(232,238,255))
        # timeline strip
        if phases:
            dr.rectangle([0,668,1280,720],fill=(8,12,24))
            cur=[p for p in phases if p['frame']<=sf]
            lab='IMPACT -> AIR -> LAND'
            if cur:
                p=cur[-1]; lab=f"{p['phase'].upper()}  f{sf}  yaw {p.get('measured_yaw_deg',0):+.1f} deg  phi_dot {p.get('phi_dot_rad_s',0):+.2f} rad/s"
            dr.text((24,682),lab,font=font(19),fill=(120,255,170))
            x0,x1=640,1240; frac=sf/max(1,n-1)
            dr.rectangle([x0,690,x1,700],fill=(60,70,100)); dr.rectangle([x0,690,x0+(x1-x0)*frac,700],fill=(120,255,170))
            for p in phases:
                x=x0+(x1-x0)*p['frame']/max(1,n-1); dr.line([x,684,x,706],fill=(255,209,102),width=3)
        save(img)
        if i in (hold0,hold0+total//4,hold0+total//2,hold0+3*total//4,total-1): thumbs.append(img.resize((256,144)))
    row=Image.new('RGB',(1280,169),(10,10,20)); rd=ImageDraw.Draw(row); rd.text((8,3),title[:115],font=font(15),fill=(255,220,120))
    for j,t in enumerate(thumbs): row.paste(t,(j*256,24))
    sheet.append(row); print(title,total,flush=True)

# Dropkick raw vs placed
CA=audit843.exact_poses('3EB55F8EF1C64013'); CB=audit843.exact_poses('1FA3FB741881EF60')
n=min(len(CA),len(CB)); CA,CB=CA[:n],CB[:n]
opp,yaw,src=T.opp_of('3EB55F8EF1C64013'); PB=T.place(CB,(opp,yaw))
card('YAW STARTS AT IMPACT · DROPKICK 11 SETUP FIXED FROM SOURCE',
 ['Yaw computed during impact and midair, not only on landing.',
  'Dropkick 11 opponent was set up wrong in the last reel. Source placement restored.',
  'Every animation audited for setup vs source. Only proven-broken fixed.'])
beat('DROPKICK 11 BEFORE — WRONG SETUP (raw overlay, last reel)',
 ['both pelvises at origin frame 0, sep0=0.000m · feet ~0.95m from defender chest at contact',
  'opponent positioned wrong, contact wrong, animation cannot land correctly'],CA,CB)
beat('DROPKICK 11 AFTER — SOURCE SETUP (J_Opponent placement)',
 ['sep0=1.373m · impact f101 feet 0.13/0.19m from defender chest · contact_min 0.008m',
  'same source clips, recorded placement only, no pose edited'],CA,PB)
md=H+'/workspace/m-endorphin-midair-yaw-dec18'; mb=json.load(open(md+'/beats.json')); mz=np.load(md+'/beats.npz')
for k in ['dropkick_midair_yaw','dropkick_midair_yaw_mirror','dropkick_centred_no_trigger','rocket_midair_yaw','rocket_centred_no_trigger']:
    b=[x for x in mb if x['key']==k][0]
    beat(b['title'],b['lines'],mz[k+'_atk'].astype(float),mz[k+'_def'].astype(float),
         phases=b['metrics'].get('phases'),contact=b.get('contact'))
sh=Image.new('RGB',(1280,169*len(sheet)),(0,0,0))
for i,r in enumerate(sheet): sh.paste(r,(0,i*169))
sh.save(OUT+'/contact-sheet.jpg',quality=88); print('frames',fi,'dur',fi/30)
