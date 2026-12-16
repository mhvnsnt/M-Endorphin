#!/usr/bin/env python3
"""Per-move FULL-LENGTH proof videos. Render gate: rendered frames == guide frames + hold.
Fixes render_proof.py 60-frame cap that chopped moves mid-move (boss 2026-12-15 20:11)."""
import json, os, re, subprocess, sys, math
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'pylibs'))
import imageio_ffmpeg
from PIL import Image, ImageDraw, ImageFont
from facing_gate import facing
FF=imageio_ffmpeg.get_ffmpeg_exe()
BONES=[("pelvis","chest"),("chest","head"),("chest","shL"),("shL","elL"),("elL","haL"),
("chest","shR"),("shR","elR"),("elR","haR"),("pelvis","hipL"),("hipL","kneeL"),("kneeL","footL"),
("pelvis","hipR"),("hipR","kneeR"),("kneeR","footR")]
def load(p):
    t=open(p).read(); return json.loads(t[t.index('{'):].rstrip().rstrip(';'))
def slug(s): return re.sub(r'[^a-z0-9]+','-',s.lower()).strip('-')[:60]
W,H=960,540
font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",22)
font2=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",16)
os.makedirs('proof/moves',exist_ok=True)
manifest=[]
entries=[]
for fn in ['guides.js','guides_wave1.js','guides_rope.js']:
    for k,g in load('corrected/'+fn).items():
        if fn=='guides.js' and k=='rev938': continue  # duplicate of wave1 entry, rendered once
        entries.append((fn,k,g))
for fn,k,g in entries:
    frames=g['frames']; hold=8
    xs=[p[0] for f in frames for a in ('a','d') if a in f for p in f[a].values()]
    ys=[p[1] for f in frames for a in ('a','d') if a in f for p in f[a].values()]
    zs=[p[2] for f in frames for a in ('a','d') if a in f for p in f[a].values()]
    x0,x1=min(xs)-0.5,max(xs)+0.5; y1=max(2.3,max(ys)+0.3); z0,z1=min(zs)-0.5,max(zs)+0.5
    scale=min((W-260)/(x1-x0),(H-120)/y1)
    name=f"{slug(g['name'])}_{g['move_id']}.mp4"
    out=os.path.join('proof/moves',name)
    proc=subprocess.Popen([FF,'-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r','15','-i','-',
      '-c:v','libx264','-pix_fmt','yuv420p','-movflags','+faststart',out],
      stdin=subprocess.PIPE,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL)
    rendered=0
    for fi in range(len(frames)+hold):
        f=frames[min(fi,len(frames)-1)]
        im=Image.new('RGB',(W,H),(18,18,24)); dr=ImageDraw.Draw(im)
        dr.text((16,10),f"{g['name'][:64]}  ({g['move_id']})",fill=(255,255,255),font=font)
        fc=g.get('facing_check',{})
        sub=f"FULL MOVE {len(frames)} frames  t={f['t']:.2f}s"
        if 'attacker_facing_vs_direction_to_defender_deg' in fc:
            sub+=f"  facing A {fc['attacker_facing_vs_direction_to_defender_deg']}deg D {fc['defender_facing_vs_direction_to_attacker_deg']}deg  gate {g.get('gate',{}).get('correction_applied','')}"
        else: sub+="  SINGLE (no defender partner)"
        dr.text((16,40),sub[:118],fill=(190,220,190),font=font2)
        def XY(p): return (20+(p[0]-x0)*scale,H-30-p[1]*scale)
        dr.line([XY([x0,0,0]),XY([x1,0,0])],fill=(90,90,100),width=2)
        # top view inset
        tx,ty,tw,th=W-230,80,210,210
        dr.rectangle([tx,ty,tx+tw,ty+th],outline=(90,90,110))
        dr.text((tx+6,ty+4),'TOP VIEW',fill=(180,180,190),font=font2)
        ts=min(tw/(x1-x0),th/(z1-z0))
        def TZ(p): return (tx+10+(p[0]-x0)*ts,ty+th/2+(p[2]-(z0+z1)/2)*ts)
        for actor,col in (('a',(80,220,255)),('d',(255,160,60))):
            if actor not in f: continue
            pose=f[actor]
            for b1,b2 in BONES:
                dr.line([XY(pose[b1]),XY(pose[b2])],fill=col,width=4)
                dr.line([TZ(pose[b1]),TZ(pose[b2])],fill=col,width=2)
            for j,p in pose.items():
                x,y=XY(p); dr.ellipse([x-3,y-3,x+3,y+3],fill=col)
            fv=facing(pose)
            if fv:
                px,py=TZ(pose['pelvis'])
                dr.line([(px,py),(px+fv[0]*34,py+fv[2]*34)],fill=(255,255,120),width=3)
                sx,sy=XY(pose['pelvis'])
                dr.line([(sx,sy),(sx+fv[0]*44,sy-10)],fill=(255,255,120),width=3)
            px,py=XY(pose['pelvis']); dr.text((px-10,py-30),'A' if actor=='a' else 'D',fill=col,font=font)
        proc.stdin.write(im.tobytes()); rendered+=1
    proc.stdin.close(); proc.wait()
    assert rendered==len(frames)+hold, f"RENDER GATE FAIL {name} {rendered} < {len(frames)}"
    manifest.append({'file':name,'name':g['name'],'motion':g['move_id'],'guide_frames':len(frames),
      'rendered_frames':rendered,'duration_s':round(rendered/15,2),'bytes':os.path.getsize(out)})
    print(name,len(frames),'->',rendered)
json.dump(manifest,open('proof/moves/manifest.json','w'),indent=1)
print('TOTAL',len(manifest))
