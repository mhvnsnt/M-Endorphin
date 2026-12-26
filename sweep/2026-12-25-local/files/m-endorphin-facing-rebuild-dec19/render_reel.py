#!/usr/bin/env python3
"""Proof reel: rebuilt entries that previously failed facing, before/after.
Facing gate runs pre-render on every AFTER beat (FAIL blocks); BEFORE beats
are gate-checked, expected FAIL logged, shown labelled BEFORE only."""
import os,sys,json,math,shutil
import numpy as np
from PIL import Image,ImageDraw
H=os.path.expanduser('~'); OUT=H+'/workspace/m-endorphin-facing-rebuild-dec19'
sys.path.insert(0,H+'/workspace/m-endorphin-tired-dec18')
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18')
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
sys.path.insert(0,H+'/workspace/m-endorphin-facing-gate-dec19')
sys.path.insert(0,OUT)
from render_lib import *
from facing_gate import check_beat
import triage as T, audit843
from rebuild import formulations
audit843.EC=H+'/workspace/m-endorphin-moreperfect-dec18/exactcache/'
FR=OUT+'/frames'; shutil.rmtree(FR,ignore_errors=True); os.makedirs(FR)
fi=0; sheet=[]; BG=bg(); gate=[]
def save(img):
    global fi; img.save(f'{FR}/f{fi:05d}.jpg',quality=88); fi+=1
def card(title,lines):
    for i in range(75):
        img=Image.new('RGB',(1280,720),(8,12,24)); dr=ImageDraw.Draw(img)
        bb=dr.textbbox((0,0),title,font=font(27))
        dr.text(((1280-(bb[2]-bb[0]))/2,60),title,font=font(27),fill=(255,209,102))
        for li,l in enumerate(lines):
            bb=dr.textbbox((0,0),l,font=font(18))
            dr.text(((1280-(bb[2]-bb[0]))/2,140+li*36),l,font=font(18),fill=(232,238,255))
        save(img)
def beat(title,lines,PA,PB):
    n=min(len(PA),len(PB)); PA,PB=PA[:n],PB[:n]
    # large in frame: camera on frame0 midpoint, tight dist, follow slowly
    mid0=np.median(np.concatenate([PA[:1,0,[0,2]],PB[:1,0,[0,2]]]),axis=0)
    hold0,hold1=15,20; total=hold0+int(math.ceil(n/2))+hold1; thumbs=[]
    for i in range(total):
        sf=min(n-1,max(0,(i-hold0)*2))
        mid=np.median(np.concatenate([PA[sf:sf+1,0,[0,2]],PB[sf:sf+1,0,[0,2]]]),axis=0)
        mid=mid0*0.35+mid*0.65
        img=BG.copy(); dr=ImageDraw.Draw(img)
        cam=Cam([mid[0],mid[1]],1280,720,dist=3.3); draw_ring(dr,cam)
        draw_body(dr,cam,PB[sf],SKIN_B,TRUNK_B); draw_body(dr,cam,PA[sf],SKIN_A,TRUNK_A)
        dr.rectangle([0,0,1280,118],fill=(8,12,24))
        dr.text((24,8),title[:78],font=font(25),fill=(255,209,102))
        for li,l in enumerate(lines[:3]):
            dr.text((24,44+li*24),str(l)[:118],font=font(16),fill=(232,238,255))
        save(img)
        if i in (hold0,hold0+total//4,hold0+total//2,hold0+3*total//4,total-1):
            thumbs.append(img.resize((256,144)))
    row=Image.new('RGB',(1280,169),(10,10,20)); rd=ImageDraw.Draw(row)
    rd.text((8,3),title[:115],font=font(15),fill=(255,220,120))
    for j,t in enumerate(thumbs): row.paste(t,(j*256,24))
    sheet.append(row); print(title,total,flush=True)

res=json.load(open(OUT+'/rebuild_results.json'))
ok=[r for r in res if 'error' not in r]
# diverse sample: rebuilt, recorded facing fail, raw face-each-other,
# spread across name families, contact good after
cand=[r for r in ok if r['verdict']=='PASS_REBUILT'
      and any(f.startswith('facing') for f in r['recorded_fails'])
      and (r['raw_between'] or 0)>120
      and r['forms'][r['chosen']]['contact_min']<=0.20]
fams=[('Dropkick',lambda n:'dropkick' in n),('strike/kick',lambda n:any(k in n for k in
      ['kick','punch','lariat','clothesline','knee','elbow','headbutt'])),
      ('slam/throw',lambda n:any(k in n for k in ['slam','suplex','powerbomb','driver','throw'])),
      ('grapple/lock',lambda n:any(k in n for k in ['lock','wrench','facelock','nelson','sleeper'])),
      ('springboard/aerial',lambda n:any(k in n for k in ['springboard','diving','moonsault','splash','hurricanrana'])),
      ('reversal/comeback',lambda n:any(k in n for k in ['reversal','comeback','counter']))]
picked=[]; used=set()
dk=[r for r in cand if r['key']=='motion_50583_3EB55F8E_1FA3FB74']
if dk: picked.append(('Dropkick 11 owner defect',dk[0])); used.add(dk[0]['key'])
for fam,fn in fams:
    pool=[r for r in cand if fn(r['name'].lower()) and r['key'] not in used]
    pool.sort(key=lambda r:r['forms'][r['chosen']]['contact_min'])
    if pool: picked.append((fam,pool[0])); used.add(pool[0]['key'])
for r in sorted(cand,key=lambda r:r['forms'][r['chosen']]['contact_min']):
    if len(picked)>=8: break
    if r['key'] not in used: picked.append(('rebuilt',r)); used.add(r['key'])
print('picked',[(f,r['name'],r['chosen']) for f,r in picked])
json.dump([dict(family=f,key=r['key'],name=r['name'],chosen=r['chosen']) for f,r in picked],
          open(OUT+'/reel_picked.json','w'),indent=1)
card('OPPONENT FACING REBUILT PER ENTRY · FACING GATE ON',
 ['Every paired entry scored facing + contact + sell trajectory vs raw source.',
  'Recorded kept where it passed all three. Rebuilt only where source formulation passes.',
  'Before = recorded placement (gate FAIL). After = rebuilt (gate PASS, checked pre-render).'])
for fam,r in picked:
    sc=r['source_clips']
    CA=audit843.exact_poses(sc['a']); CB=audit843.exact_poses(sc['d'])
    n=min(len(CA),len(CB)); CA,CB=CA[:n],CB[:n]
    opp_a,yaw_a,_=T.opp_of(sc['a']); opp_d,yaw_d,_=T.opp_of(sc['d'])
    F=formulations(CA,CB,opp_a,yaw_a,opp_d,yaw_d)
    A0,B0=F[r['recorded_formulation']]; A1,B1=F[r['chosen']]
    mr=r['forms'][r['recorded_formulation']]; m=r['forms'][r['chosen']]
    try:
        check_beat(r['name']+' BEFORE',A0,B0,raw_between=r['raw_between'])
        gate.append(dict(name=r['name'],before='PASS?!'))
    except SystemExit as e:
        gate.append(dict(name=r['name'],before='FAIL blocked',detail=str(e)[:200]))
        print('gate blocks BEFORE as expected:',r['name'])
    gate.append(check_beat(r['name']+' AFTER',A1,B1,raw_between=r['raw_between']))
    beat(f"{r['name'][:52]} — BEFORE (gate FAIL)",
         [f"recorded {r['recorded_formulation']} face0 atk {mr['face0'][0]} / opp {mr['face0'][1]} deg · between {mr['between']} vs raw source {r['raw_between']}",
          f"contact {mr['contact_min']}m {mr['contact_pair']} · fails {', '.join(r['recorded_fails'])}"],
         A0,B0)
    beat(f"{r['name'][:52]} — AFTER REBUILT (gate PASS)",
         [f"rebuilt {r['chosen']} face0 atk {m['face0'][0]} / opp {m['face0'][1]} deg · between {m['between']} vs raw source {r['raw_between']}",
          f"contact {m['contact_min']}m {m['contact_pair']} · sell trajectory {m['traj_ang']} deg from source"],
         A1,B1)
json.dump(gate,open(OUT+'/gate_results.json','w'),indent=1)
sh=Image.new('RGB',(1280,169*len(sheet)),(0,0,0))
for i,row in enumerate(sheet): sh.paste(row,(0,i*169))
sh.save(OUT+'/contact-sheet.jpg',quality=88)
print('frames',fi,'dur',fi/30)
