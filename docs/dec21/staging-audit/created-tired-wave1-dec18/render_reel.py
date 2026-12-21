#!/usr/bin/env python3
import os,sys,json,shutil,math
import numpy as np
from PIL import Image,ImageDraw
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-created-tired-wave1-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-tired-dec18')
from render_lib import *
reg=json.load(open(OUT+'/created_tired_registry.json'))
summ=json.load(open(OUT+'/wave1_summary.json'))
z=np.load(OUT+'/proof_poses.npz')
def pick(cat,prefer=None):
    c=[e for e in reg if e['status']=='PASS' and e['cat_map_derived']==cat]
    if prefer:
        for p in prefer:
            for e in c:
                if p.lower() in e['name'].lower(): return e
    # prefer mid-length, diverse donor
    c.sort(key=lambda e:abs(e['frames']-320))
    return c[0] if c else None
picks=[]
for cat,pref in [('grapple_front',['German','Brainbuster','Suplex']),
                 ('strike_stand',['Rocket Kick','Leg Drop','Enzu']),
                 ('corner',None),('ground',None),('dive',None),('carry',None)]:
    e=pick(cat,pref)
    if e: picks.append(e)
# a yaw-triggered pass if any (label degrees/trigger)
trig=[e for e in reg if e['status']=='PASS' and e.get('yaw_triggered')]
trig.sort(key=lambda e:-abs(e['yaw_applied_deg']))
print('picks',[(e['cat_map_derived'],e['name'],e['donor_type']) for e in picks])
print('triggered',[(e['name'],e['yaw_applied_deg']) for e in trig[:5]])
BEATS=[dict(card=('M-ENDORPHIN — CREATED-TIRED WAVE 1 (227 candidates)',
 [f"Created-tired PASS {summ['_total']['created_pass']}/227 · FAIL quarantined {summ['_total']['fail']} · velocity variants {summ['_total']['velocity_variants']}",
  'SOURCE core intact through landing/impact, then donor tired segment, orientation-locked.',
  'CREATED-VARIANT = ours, labelled. No submission/dropkick branch in the 227 (Rocket/Leg Drop shown).',
  'Spin only where yaw_physics trigger fires. Family labels map-derived UNVERIFIED (Slapjack correction).']),dur=4.0)]
for e in picks:
    arr=z[e['key'].replace('/','_')].astype(float);CA,PB,PA=arr[0],arr[1],arr[2]
    BEATS.append(dict(title=f"{e['name'].upper()} — FRESH (SOURCE core, {e['frames']}f)",
        sub=f"attacker ends UP {e['atk_y_fresh_end']}m · defender down {e['def_y_end']}m · motion {e['motion']} · map-cat {e['cat_map_derived']} UNVERIFIED (file label pending)",
        PA=PA,PB=PB,blend=None))
    yawtxt=(f"YAW TRIGGER {e['yaw_applied_deg']}deg (omega {e['yaw_omega_measured_rad_s']} rad/s)"
            if e['yaw_triggered'] else f"no yaw trigger (pred {e['yaw_predicted_deg']}deg) — stays put")
    BEATS.append(dict(title=f"{e['name'].upper()} — CREATED TIRED (not source)",
        sub=f"donor {e['donor_type']}: {e['donor_name']} · splice f{e['splice_frame']} · atk stays DOWN {e['atk_y_created_end']}m · {yawtxt}",
        PA=CA,PB=PB,blend=e['splice_frame']))
# velocity beat: fastest pick core time-warped 1.3x to splice, then created aftermath
e=picks[0];arr=z[e['key'].replace('/','_')].astype(float);CA,PB,PA=arr[0],arr[1],arr[2]
sp=e['splice_frame'];core_n=int(sp/1.3)
idx=np.linspace(0,sp-1,core_n).astype(int)
VA=np.concatenate([CA[idx],CA[sp:]]);VB=np.concatenate([PB[idx],PB[sp:]])
BEATS.append(dict(title=f"{e['name'].upper()} — CREATED TIRED + VELOCITY 1.3x DELIVERY",
    sub=f"core time-warp x0.77, impulse x1.3 (estimate, no 2K stamina/friction values held) · splice f{core_n}",
    PA=VA,PB=VB,blend=core_n))
BG=bg();FR=OUT+'/frames';shutil.rmtree(FR,ignore_errors=True);os.makedirs(FR)
fi=0;sheet=[]
for b in BEATS:
    if 'card' in b:
        for i in range(int(b['dur']*30)):
            img=Image.new('RGB',(1280,720),(8,12,24));dr=ImageDraw.Draw(img)
            t,lines=b['card'];bb=dr.textbbox((0,0),t,font=font(30))
            dr.text(((1280-(bb[2]-bb[0]))/2,190),t,font=font(30),fill=(255,209,102))
            for li,l in enumerate(lines):
                bb=dr.textbbox((0,0),l,font=font(18))
                dr.text(((1280-(bb[2]-bb[0]))/2,280+li*38),l,font=font(18),fill=(232,238,255))
            img.save(f'{FR}/f{fi:05d}.jpg',quality=88);fi+=1
        continue
    PA,PB=b['PA'].astype(float),b['PB'].astype(float);n=len(PA)
    mid=np.median(np.concatenate([PA[:,0,[0,2]],PB[:,0,[0,2]]]),axis=0)
    hold0,hold1=18,45;total=hold0+int(np.ceil(n/3))+hold1;thumbs=[]
    for i in range(total):
        sf=min(n-1,max(0,(i-hold0)*3))
        img=BG.copy();dr=ImageDraw.Draw(img);cam=Cam([mid[0],mid[1]],1280,720,dist=4.2)
        draw_ring(dr,cam);draw_body(dr,cam,PB[sf],SKIN_B,TRUNK_B);draw_body(dr,cam,PA[sf],SKIN_A,TRUNK_A)
        dr.rectangle([0,0,1280,86],fill=(8,12,24))
        dr.text((24,12),b['title'][:92],font=font(26),fill=(255,209,102))
        dr.text((24,52),b['sub'][:118],font=font(15),fill=(232,238,255))
        phase=''
        if b['blend'] is not None:
            phase=' · SOURCE CORE' if sf<b['blend'] else (' · BLEND TO DONOR' if sf<b['blend']+50 else ' · CREATED TIRED STAY-DOWN')
        dr.text((24,682),f"frame {sf}/{n-1} · 60Hz source{phase}",font=font(16),fill=(20,30,60))
        img.save(f'{FR}/f{fi:05d}.jpg',quality=88);fi+=1
        if i in (hold0,hold0+int(n/4),hold0+int(n/2),total-hold1-1,total-1): thumbs.append(img.resize((256,144)))
    row=Image.new('RGB',(1280,170),(10,10,20));rd=ImageDraw.Draw(row)
    rd.text((8,4),b['title'][:110],font=font(15),fill=(255,220,120))
    for i,t in enumerate(thumbs): row.paste(t,(i*256,24))
    sheet.append(row);print(b['title'],'frames',total,flush=True)
sh=Image.new('RGB',(1280,170*len(sheet)),(0,0,0))
for i,r in enumerate(sheet): sh.paste(r,(0,i*170))
sh.save(OUT+'/contact-sheet.jpg',quality=88);print('total',fi,fi/30)
json.dump([e['key'] for e in picks],open(OUT+'/proof_picks.json','w'))
