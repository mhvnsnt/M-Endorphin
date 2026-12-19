#!/usr/bin/env python3
import os,sys,json,math,shutil
import numpy as np
from PIL import Image,ImageDraw
H=os.path.expanduser('~'); OUT=H+'/workspace/m-endorphin-facing-gate-dec19'
sys.path.insert(0,H+'/workspace/m-endorphin-tired-dec18')
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18')
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
sys.path.insert(0,OUT)
from render_lib import *
from facing_gate import check_beat, facing
import triage as T, audit843
audit843.EC=H+'/workspace/m-endorphin-moreperfect-dec18/exactcache/'
FR=OUT+'/frames'; shutil.rmtree(FR,ignore_errors=True); os.makedirs(FR,exist_ok=True)
fi=0; sheet=[]; BG=bg(); gate_results=[]
def save(img):
    global fi; img.save(f'{FR}/f{fi:05d}.jpg',quality=88); fi+=1
def card(title,lines,dur=3.0):
    for i in range(int(dur*30)):
        img=Image.new('RGB',(1280,720),(8,12,24)); dr=ImageDraw.Draw(img)
        bb=dr.textbbox((0,0),title,font=font(26)); dr.text(((1280-(bb[2]-bb[0]))/2,40),title,font=font(26),fill=(255,209,102))
        for li,l in enumerate(lines):
            bb=dr.textbbox((0,0),l,font=font(17)); dr.text(((1280-(bb[2]-bb[0]))/2,110+li*32),l,font=font(17),fill=(232,238,255))
        save(img)
def beat(title,lines,PA,PB,dist=4.4,phases=None):
    n=min(len(PA),len(PB)); PA,PB=PA[:n],PB[:n]
    mid=np.median(np.concatenate([PA[:,0,[0,2]],PB[:,0,[0,2]]]),axis=0)
    hold0,hold1=12,24; total=hold0+int(math.ceil(n/2))+hold1; thumbs=[]
    for i in range(total):
        sf=min(n-1,max(0,(i-hold0)*2)); img=BG.copy(); dr=ImageDraw.Draw(img)
        cam=Cam([mid[0],mid[1]],1280,720,dist=dist); draw_ring(dr,cam)
        draw_body(dr,cam,PB[sf],SKIN_B,TRUNK_B); draw_body(dr,cam,PA[sf],SKIN_A,TRUNK_A)
        dr.rectangle([0,0,1280,132],fill=(8,12,24)); dr.text((24,8),title[:80],font=font(24),fill=(255,209,102))
        for li,l in enumerate(lines[:3]): dr.text((24,42+li*23),str(l)[:122],font=font(15),fill=(232,238,255))
        if phases:
            dr.rectangle([0,668,1280,720],fill=(8,12,24))
            cur=[p for p in phases if p['frame']<=sf]
            lab='IMPACT -> AIR -> LAND'
            if cur:
                p=cur[-1]; lab=f"{p['phase'].upper()}  f{sf}  yaw {p.get('measured_yaw_deg',0):+.1f} deg  phi_dot {p.get('phi_dot_rad_s',0):+.2f} rad/s"
            dr.text((24,682),lab,font=font(19),fill=(120,255,170))
        save(img)
        if i in (hold0,hold0+total//4,hold0+total//2,hold0+3*total//4,total-1): thumbs.append(img.resize((256,144)))
    row=Image.new('RGB',(1280,169),(10,10,20)); rd=ImageDraw.Draw(row); rd.text((8,3),title[:115],font=font(15),fill=(255,220,120))
    for j,t in enumerate(thumbs): row.paste(t,(j*256,24))
    sheet.append(row); print(title,total,flush=True)

CA=audit843.exact_poses('3EB55F8EF1C64013'); CB=audit843.exact_poses('1FA3FB741881EF60')
n=min(len(CA),len(CB)); CA,CB=CA[:n],CB[:n]
opp,yaw,src=T.opp_of('3EB55F8EF1C64013')
PB_bad=T.place(CB,(opp,yaw))
PB_fix=CB+np.array([opp[2],0,-opp[0]])
raw_between=float(np.degrees(np.arccos(np.clip(np.dot(facing(CA),facing(CB)),-1,1))))
print('raw between facings',raw_between)
# gate must FAIL the old beat (demonstrated, labelled BEFORE)
try:
    check_beat('old recorded placement',CA,PB_bad,raw_between=raw_between)
    print('ERROR gate did not catch old beat')
except SystemExit as e:
    print('gate correctly blocks old beat:',e)
gate_results.append(check_beat('Dropkick 11 corrected',CA,PB_fix,raw_between=raw_between))
card('OPPONENT FACING FIXED FROM SOURCE · FACING GATE ON',
 ['J_Opponent yaw was double-applied on exact-FK defender: facing flipped, sell trajectory reversed.',
  'Corrected: translation only, exact-frame opponent vector. Defender faces attacker, falls away.',
  'Permanent facing gate: face0 both bodies vs source, FAIL blocks proof render.'])
beat('DROPKICK 11 BEFORE — OPPONENT FACING AWAY (gate FAIL)',
 ['recorded placement face0 attacker 45.0 / opponent 129.4 deg · between-facings 5.6 deg (same direction)',
  'raw source clips face each other 179.7 deg · this beat now FAILS facing gate, shown only as before'],CA,PB_bad)
beat('DROPKICK 11 AFTER — FACING CORRECTED FROM SOURCE (gate PASS)',
 ['corrected face0 attacker 24.7 / opponent 25.0 deg · facing each other · defender falls away from kick',
  'same source clips, no pose edited, placement formulation only'],CA,PB_fix)
md=H+'/workspace/m-endorphin-midair-yaw-dec18'; mb=json.load(open(md+'/beats.json')); mz=np.load(md+'/beats.npz')
def extend(P,N):
    return np.concatenate([P,np.repeat(P[-1:],N-len(P),axis=0)]) if len(P)<N else P[:N]
for k in ['dropkick_midair_yaw','dropkick_midair_yaw_mirror','dropkick_centred_no_trigger','rocket_midair_yaw','rocket_centred_no_trigger']:
    b=[x for x in mb if x['key']==k][0]
    PA=mz[k+'_atk'].astype(float)
    if k.startswith('dropkick'):
        PB=extend(PB_fix,len(PA))
        lines=[b['lines'][0].replace('triage place()','corrected placement'),b['lines'][1]]+b['lines'][3:5]
    else:
        PB=mz[k+'_def'].astype(float); lines=b['lines'][:3]
    gate_results.append(check_beat(b['title'],PA,PB,raw_between=raw_between if k.startswith('dropkick') else None))
    beat(b['title'],lines,PA,PB,phases=b['metrics'].get('phases'))
json.dump(gate_results,open(OUT+'/gate_results.json','w'),indent=1)
sh=Image.new('RGB',(1280,169*len(sheet)),(0,0,0))
for i,r in enumerate(sheet): sh.paste(r,(0,i*169))
sh.save(OUT+'/contact-sheet.jpg',quality=88); print('frames',fi,'dur',fi/30)
