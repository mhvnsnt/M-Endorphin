#!/usr/bin/env python3
"""Contact sheet of every extracted guide (pairs + singles), source
skeletons with facing arrows (chest -> front), checked by eye."""
import glob, json, os
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
BONES = [("pelvis","chest"),("chest","head"),("chest","shL"),("shL","elL"),
         ("elL","haL"),("chest","shR"),("shR","elR"),("elR","haR"),
         ("shL","shR"),("pelvis","hipL"),("hipL","kneeL"),("kneeL","footL"),
         ("pelvis","hipR"),("hipR","kneeR"),("kneeR","footR"),("hipL","hipR")]
try:
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 15)
    Fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 12)
except Exception:
    F = Fs = ImageFont.load_default()

def facing_arrow(pose):
    # proto space x fwd, z right; left = -z side. hipL-hipR in proto:
    lx = pose["hipL"][0]-pose["hipR"][0]; lz = pose["hipL"][2]-pose["hipR"][2]
    # 2K left=(lx2k), fwd2k = cross(left,up); proto x=z2k, z=-x2k.
    # left2k = (-lz, 0, lx); fwd2k = cross(left2k,up) = (lx? ) compute:
    # cross((a,0,b),(0,1,0)) = (0*0-b*1, b*0-a*0, a*1-0) = (-b,0,a)
    # a=-lz, b=lx -> fwd2k=(-lx,0,-lz); proto fwd=(fwd2k_z, -fwd2k_x)=(-lz, lx)
    fx, fz = -lz, lx
    n = (fx*fx+fz*fz) ** 0.5 or 1
    return fx/n, fz/n

def draw(dr, pose, proj, color, w=3):
    for a, b in BONES:
        dr.line([proj(pose[a]), proj(pose[b])], fill=color, width=w)
    hx, hy = proj(pose["head"])
    dr.ellipse([hx-7, hy-7, hx+7, hy+7], outline=color, width=w)
    fx, fz = facing_arrow(pose)
    c = pose["chest"]
    tip = [c[0]+fx*0.45, c[1], c[2]+fz*0.45]
    dr.line([proj(c), proj(tip)], fill=(255, 80, 80), width=3)
    tx, ty = proj(tip)
    dr.ellipse([tx-3, ty-3, tx+3, ty+3], fill=(255, 80, 80))

def panel(guide, title):
    W, H = 760, 300
    img = Image.new("RGB", (W, H), (13, 16, 24)); dr = ImageDraw.Draw(img)
    frames = guide["joint_targets"]["frames"]
    actors = guide["actors"]
    xs = [fr[a][j][0]+0.45*fr[a][j][2] for fr in frames for a in actors for j in fr[a]]
    ys = [fr[a][j][1] for fr in frames for a in actors for j in fr[a]]
    x0, x1 = min(xs)-0.3, max(xs)+0.3; y0, y1 = min(min(ys), 0)-0.1, max(ys)+0.25
    def proj(p):
        return (30+(p[0]+0.45*p[2]-x0)/(x1-x0)*(W-60),
                H-25-(p[1]-y0)/(y1-y0)*(H-80))
    dr.text((10, 6), title[:105], fill=(255, 255, 255), font=F)
    dr.text((10, 26), guide["label"][:118], fill=(170, 180, 200), font=Fs)
    gy = proj([0, 0, 0])[1]
    dr.line([(20, gy), (W-20, gy)], fill=(110, 120, 140), width=2)
    colors = [(255, 170, 60), (80, 190, 255), (140, 255, 140)]
    picks = [0, len(frames)//4, len(frames)//2, 3*len(frames)//4, len(frames)-1]
    # contact frame panel emphasis: draw picked frames offset in time as ghosts
    for k, idx in enumerate(picks):
        fr = frames[idx]
        alpha = 60 + k*45
        for ai, a in enumerate(actors):
            col = tuple(int(c*alpha/255) for c in colors[ai % 3])
            draw(dr, fr[a], proj, col, 2 if k < 4 else 3)
        dr.text((30+k*140, H-20), f"t={fr['t']:.2f}s", fill=(200, 205, 220), font=Fs)
    dr.text((W-250, 26), "red=facing  orange=atk blue=def", fill=(255, 150, 150), font=Fs)
    return img

def main():
    files = sorted(glob.glob(os.path.join(ROOT, "guides", "*.json")))
    panels = []
    for f in files:
        g = json.load(open(f))
        src = g["source"]
        clips = src.get("clip_attacker", src.get("clip_performer", "?"))
        if "clip_defender" in src: clips += "+" + src["clip_defender"]
        panels.append(panel(g, f"{os.path.basename(f)}  {clips}"))
    cols = 2; rows = (len(panels)+cols-1)//cols
    sheet = Image.new("RGB", (cols*760, rows*300), (0, 0, 0))
    for i, p in enumerate(panels):
        sheet.paste(p, ((i % cols)*760, (i//cols)*300))
    out = os.path.join(ROOT, "proof", "pairs-contact-sheet.jpg")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    sheet.save(out, quality=90)
    print(out, sheet.size, len(panels), "panels")

if __name__ == "__main__":
    main()
