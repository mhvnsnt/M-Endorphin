import json, subprocess, os
from PIL import Image, ImageDraw
LANE=os.path.join(os.path.dirname(__file__),'..')
cache=json.load(open(f'{LANE}/proof/headline-cache.json'))
summ=json.load(open(f'{LANE}/proof/headline-sim-summary.json'))
BONES=[('Pelvis','LowerSpine'),('LowerSpine','UpperSpine'),('UpperSpine','Neck'),('Neck','Head'),
('UpperSpine','LeftShoulder'),('LeftShoulder','LeftUpperArm'),('LeftUpperArm','LeftForearm'),('LeftForearm','LeftHand'),
('UpperSpine','RightShoulder'),('RightShoulder','RightUpperArm'),('RightUpperArm','RightForearm'),('RightForearm','RightHand'),
('Pelvis','LeftThigh'),('LeftThigh','LeftCalf'),('LeftCalf','LeftFoot'),
('Pelvis','RightThigh'),('RightThigh','RightCalf'),('RightCalf','RightFoot')]
W,H=960,540
def proj(p): # side view: world z -> x, y -> y, slight x offset for depth
    return (W/2 + (p[2]-0.3)*105 + p[0]*28, H-90 - p[1]*185)
os.makedirs(f'{LANE}/proof/frames',exist_ok=True)
trig={t['triggeredAtFrame']:t['behavior'] for t in summ['triggers']}
for i,f in enumerate(range(0,240,2)):
    img=Image.new('RGB',(W,H),(18,20,28)); d=ImageDraw.Draw(img)
    d.line([(0,H-90),(W,H-90)],fill=(90,100,120),width=2)
    for gx in range(-4,6):
        x=W/2+(gx-0.3)*105; d.line([(x,H-90),(x,H-78)],fill=(70,80,100))
    for actor,color,label in [('actor-2',(249,115,22),'ATTACKER (our run -> OpenDMS tackle)'),
                              ('actor-1',(56,189,248),'DEFENDER (hitReaction/catchFall)')]:
        bodies=cache[f]['actors'][actor]['bodies']
        for a,b in BONES:
            d.line([proj(bodies[a]['position']),proj(bodies[b]['position'])],fill=color,width=7)
        for name in bodies:
            x,y=proj(bodies[name]['position']); r=9 if name=='Head' else 4
            d.ellipse([x-r,y-r,x+r,y+r],fill=color)
    phase='OUR RUN-UP (prototype clip drives OpenDMS bodies)' if f<64 else \
          'ARM WRAP reachHold fired F64' if f<81 else \
          'OPENDMS TACKLE fired F81 (proximity, approach closed gap)' if f<101 else \
          'PHYSICS SELL: hitReaction F101, both down'
    d.text((18,14),'WIRED SPEAR: our running/targeting + OpenDMS behaviours',fill=(240,240,240))
    d.text((18,36),f'frame {f}/240  {phase}',fill=(250,220,120))
    d.text((18,H-34),'orange=attacker  blue=defender  side view, baked sim cache (Rapier)',fill=(180,190,205))
    img.save(f'{LANE}/proof/frames/f{i:04d}.png')
subprocess.run(['ffmpeg','-y','-framerate','30','-i',f'{LANE}/proof/frames/f%04d.png',
 '-c:v','libx264','-pix_fmt','yuv420p','-crf','20',f'{LANE}/proof/wired-spear.mp4'],
 capture_output=True,check=True)
# contact sheet
sheet=Image.new('RGB',(960,540),(0,0,0))
for i,idx in enumerate([0,25,35,42,48,60,80,119]):
    im=Image.open(f'{LANE}/proof/frames/f{idx:04d}.png').resize((480,270))
    sheet.paste(im,((i%2)*480,(i//2)*135)) if False else None
sheet=Image.new('RGB',(960,1080),(0,0,0))
for i,idx in enumerate([0,25,35,42,48,60,80,119]):
    im=Image.open(f'{LANE}/proof/frames/f{idx:04d}.png').resize((480,270))
    sheet.paste(im,((i%2)*480,(i//2)*270))
sheet.save(f'{LANE}/proof/contact-sheet.jpg',quality=85)
print('video done', os.path.getsize(f'{LANE}/proof/wired-spear.mp4'))
