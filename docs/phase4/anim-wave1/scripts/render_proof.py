#!/usr/bin/env python3
"""Source skeleton proof video: labelled sequence, side view (x fwd, y up),
attacker cyan, defender orange, facing arrow from pelvis.
Guides are 15 Hz; render at 15 fps, each guide FULL LENGTH + end hold; per-move videos via render_moves.py."""
import json, os, subprocess, glob
from PIL import Image, ImageDraw, ImageFont
ROOT="/tmp/anim-wave1"; FR=os.path.join(ROOT,"proof","frames")
os.makedirs(FR,exist_ok=True)
BONES=[("pelvis","chest"),("chest","head"),("chest","shL"),("shL","elL"),("elL","haL"),
("chest","shR"),("shR","elR"),("elR","haR"),("pelvis","hipL"),("hipL","kneeL"),("kneeL","footL"),
("pelvis","hipR"),("hipR","kneeR"),("kneeR","footR")]
# order: headline families first
ORDER=["clothesline","big_boot","lariat","spear","strike","grapple_lockup","grapple_throw","reversal","movement"]
cat=json.load(open(os.path.join(ROOT,"wave1_catalogue.json")))
# pick up to 2 per family for video (pairs preferred), movement 3 singles
picked=[]
for fam in ORDER:
    items=[c for c in cat if c["family"]==fam]
    items.sort(key=lambda c:(c["d_clip"] is None, c["closest"]["dist_m"] if c["closest"] else 9))
    seen=set(); sel=[]
    for c in items:
        if c["motion_id"] in seen: continue
        seen.add(c["motion_id"]); sel.append(c)
        if len(sel)>=(3 if fam=="movement" else 2): break
    picked+=sel
print("picked",[(p["family"],p["motion_id"],p["file_given_name"]) for p in picked])
W,H=960,540
try: font=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf",20)
except: font=ImageFont.load_default()
try: font2=ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf",15)
except: font2=font
idx=0; sheet=[]
for g in picked:
    doc=json.load(open(os.path.join(ROOT,"guides",g["guide_file"])))
    frames=doc["frames"]  # FULL MOVE, no cap (boss 2026-12-15: never chop a move)
    assert len(frames)>=1
    # bounds
    xs=[];ys=[]
    for fr in frames:
        for actor in ("a","d"):
            if actor in fr:
                for j,p in fr[actor].items(): xs.append(p[0]);ys.append(p[1])
    x0,x1=min(xs)-0.4,max(xs)+0.4; y1=max(2.2,max(ys)+0.3)
    scale=min((W-40)/(x1-x0),(H-110)/y1)
    for fi,fr in enumerate(frames):
        im=Image.new("RGB",(W,H),(18,18,24)); dr=ImageDraw.Draw(im)
        title=f"{g['family'].upper()}  motion {g['motion_id']}  '{g['file_given_name']}'  {'PAIR' if g['d_clip'] else 'SINGLE'}"
        dr.text((16,10),title,fill=(255,255,255),font=font)
        dr.text((16,38),g["label"][:110],fill=(190,190,200),font=font2)
        if g["closest"]: dr.text((16,58),f"closest {g['closest']['dist_m']}m f{g['closest']['frame']} {g['closest']['pair']}  mode {g['alignment_mode'][:44]}",fill=(160,200,160),font=font2)
        def XY(p): return (20+(p[0]-x0)*scale, H-30-p[1]*scale)
        # ground
        dr.line([XY([x0,0,0]),XY([x1,0,0])],fill=(90,90,100),width=2)
        for actor,col in (("a",(80,220,255)),("d",(255,160,60))):
            if actor not in fr: continue
            pose=fr[actor]
            for b1,b2 in BONES:
                dr.line([XY(pose[b1]),XY(pose[b2])],fill=col,width=4)
            for j,p in pose.items():
                x,y=XY(p); dr.ellipse([x-3,y-3,x+3,y+3],fill=col)
            # facing arrow: pelvis -> chest horizontal dir approx via hip axis in proto space (z right)
            # forward in proto = cross(up, hipL-hipR)?? use chest-pelvis x sign fallback; draw toward head x offset
            px,py=XY(pose["pelvis"]); hx,hy=XY(pose["head"])
            dr.line([(px,py),(px+(hx-px)*0.7,py-6)],fill=(255,255,120),width=3)
            dr.text((px-10,py-28),"A" if actor=="a" else "D",fill=col,font=font)
        dr.text((W-120,H-24),f"t={fr['t']:.2f}s",fill=(200,200,200),font=font2)
        im.save(os.path.join(FR,f"f{idx:05d}.jpg"),quality=82)
        if fi in (0,len(frames)//2,len(frames)-1): sheet.append(im.copy())
        idx+=1
print("frames",idx)
# contact sheet
cols=6; rows=(len(sheet)+cols-1)//cols
sh=Image.new("RGB",(cols*480,rows*270),(0,0,0))
for i,im in enumerate(sheet):
    sh.paste(im.resize((480,270)),((i%cols)*480,(i//cols)*270))
sh.save(os.path.join(ROOT,"proof","contact-sheet.jpg"),quality=85)
subprocess.run(["ffmpeg","-y","-framerate","15","-i",os.path.join(FR,"f%05d.jpg"),
 "-c:v","libx264","-pix_fmt","yuv420p","-movflags","+faststart",
 os.path.join(ROOT,"proof","anim-wave1-source-skeletons.mp4")],check=True,capture_output=True)
print("done")
