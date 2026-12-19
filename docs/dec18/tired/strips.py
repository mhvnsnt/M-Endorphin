import json,os,sys
import numpy as np
from PIL import Image,ImageDraw
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-tired-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17');sys.path.insert(0,OUT)
import audit843 as A
from render_lib import *
A.EC=OUT+'/exactcache/'
for fp in os.listdir(OUT+'/fetch'):
    if fp.endswith('.json'): A.FETCH[fp[:-5]]=OUT+'/fetch/'+fp
pairs=json.load(open(OUT+'/pair_gate_results.json'))
# attacker candidate = higher foot_max (kick) for SCM, ends-up for pedigree fresh; just label clip ids
rows=[]
for p in pairs:
    PA,PB=A.exact_poses(p['a']),A.exact_poses(p['d'])
    n=min(len(PA),len(PB));PA,PB=PA[:n],PB[:n]
    mid=np.median(np.concatenate([PA[:,0,[0,2]],PB[:,0,[0,2]]]),axis=0)
    strip=Image.new('RGB',(1280,300),(20,20,30)); dr=ImageDraw.Draw(strip)
    dr.text((8,6),f"{p['name']} motion {p['motion_id']} {p['frames']}f  orange={p['a'][:8]} blue={p['d'][:8]} fails={p['fails']}",font=font(20),fill=(255,220,120))
    for i,u in enumerate([0,.25,.5,.75,.92,1.0]):
        f=min(n-1,int(u*(n-1)))
        img=bg(1280,720); d2=ImageDraw.Draw(img); cam=Cam([mid[0],mid[1]],1280,720,dist=4.2)
        draw_ring(d2,cam); draw_body(d2,cam,PB[f],SKIN_B,TRUNK_B); draw_body(d2,cam,PA[f],SKIN_A,TRUNK_A)
        img=img.resize((213,240)); strip.paste(img,(i*213,40))
        dr.text((i*213+6,282),f"f{f}",font=font(16),fill=(255,255,255))
    rows.append(strip)
sheet=Image.new('RGB',(1280,300*len(rows)),(0,0,0))
for i,r in enumerate(rows): sheet.paste(r,(0,i*300))
sheet.save(OUT+'/pair-strips.jpg',quality=85)
print('saved',sheet.size)
