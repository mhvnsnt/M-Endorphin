#!/usr/bin/env python3
"""Render side-by-side proof: left source guide skeleton, right physics.
Usage: render_video.py <drive-output.json> <video.mp4> <sheet.jpg> <title> <subtitle>
Red tick at head = facing direction (shoulder-axis, side projection),
so facing is checkable by eye in every frame."""
import json, subprocess, sys
from PIL import Image, ImageDraw, ImageFont

drive_path, video_path, sheet_path, title, subtitle = sys.argv[1:6]
data = json.load(open(drive_path))
BONES = [("pelvis", "chest"), ("chest", "head"), ("chest", "shL"),
         ("shL", "elL"), ("elL", "haL"), ("chest", "shR"), ("shR", "elR"),
         ("elR", "haR"), ("shL", "shR"), ("pelvis", "hipL"),
         ("hipL", "kneeL"), ("kneeL", "footL"), ("pelvis", "hipR"),
         ("hipR", "kneeR"), ("kneeR", "footR"), ("hipL", "hipR")]
W, H, PANEL = 1280, 540, 640
try:
    F = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    Fs = ImageFont.truetype(
        "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except Exception:
    F = Fs = ImageFont.load_default()

# world bounds from guide frames
xs = [p[0] + 0.45 * p[2] for run in data["runs"] for fr in run["frames"]
      for actor in ("attacker", "defender")
      for p in fr["guide"][actor].values()]
X0, X1 = min(xs) - 0.3, max(xs) + 0.3


def project(p, ox):
    sx = ox + 30 + (p[0] + 0.45 * p[2] - X0) / (X1 - X0) * (PANEL - 60)
    sy = H - 60 - p[1] / 2.15 * (H - 150)
    return (sx, sy)


def draw_body(dr, pose, ox, color, width):
    for a, b in BONES:
        dr.line([project(pose[a], ox), project(pose[b], ox)],
                fill=color, width=width)
    hx, hy = project(pose["head"], ox)
    r = 13 if width > 3 else 10
    dr.ellipse([hx - r, hy - r, hx + r, hy + r], outline=color, width=width)
    # facing tick: proto left axis (lx,lz) -> facing (-lz, lx) in xz
    lx = pose["shL"][0] - pose["shR"][0]
    lz = pose["shL"][2] - pose["shR"][2]
    fx, fz = -lz, lx
    n = (fx * fx + fz * fz) ** 0.5
    if n > 1e-6:
        dr.line([(hx, hy), (hx + (fx + 0.45 * fz) / n * 30, hy)],
                fill=(255, 70, 70), width=max(2, width - 1))
    for j in ("haL", "haR", "footL", "footR"):
        x, y = project(pose[j], ox)
        dr.ellipse([x - 4, y - 4, x + 4, y + 4], fill=color)


def frame_img(run, fr):
    img = Image.new("RGB", (W, H), (13, 16, 24))
    dr = ImageDraw.Draw(img)
    run_title = ("RUN A CLEAN" if not run["sidestep"] else
                 "RUN B WHIFF/INTERRUPTED: defender sidesteps +0.65m "
                 "(test offset)")
    dr.text((18, 10), f"{title}  |  {run_title}",
            fill=(255, 255, 255), font=F)
    dr.text((18, 38), subtitle, fill=(170, 180, 200), font=Fs)
    for ox, label in [(0, "SOURCE GUIDE (clip FK, red tick=facing)"),
                      (PANEL, "PHYSICS BODY (verlet ragdoll, ghost=guide)")]:
        dr.text((ox + 18, 64), label, fill=(255, 209, 102), font=Fs)
        gy = project([0, 0, 0], ox)[1]
        dr.line([(ox + 20, gy), (ox + PANEL - 20, gy)],
                 fill=(110, 120, 140), width=3)
    dr.line([(PANEL, 60), (PANEL, H - 40)], fill=(60, 66, 82), width=2)
    draw_body(dr, fr["guide"]["attacker"], 0, (255, 170, 60), 4)
    draw_body(dr, fr["guide"]["defender"], 0, (80, 190, 255), 4)
    draw_body(dr, fr["guide"]["attacker"], PANEL, (110, 80, 45), 2)
    draw_body(dr, fr["guide"]["defender"], PANEL, (45, 80, 110), 2)
    draw_body(dr, fr["physics"]["attacker"], PANEL, (255, 170, 60), 7)
    draw_body(dr, fr["physics"]["defender"], PANEL, (80, 190, 255), 7)
    dr.text((18, H - 34),
            f"t={fr['t']:.2f}s phase={fr['phase']} "
            f"err atk={fr['track_err_m']['attacker']*100:.0f}cm "
            f"def={fr['track_err_m']['defender']*100:.0f}cm "
            f"pen={fr['deepest']*100:.1f}cm   "
            "orange=attacker blue=defender",
            fill=(220, 226, 240), font=Fs)
    return img


def main():
    dur = data["runs"][0]["frames"][-1]["t"]
    sheet_times = [dur * k / 7 for k in range(8)]
    sheet = []
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", "30", "-i", "-",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         video_path],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL)
    n = 0
    for run in data["runs"]:
        picked = set()
        for fr in run["frames"]:
            img = frame_img(run, fr)
            proc.stdin.write(img.tobytes())
            n += 1
            for ti, t in enumerate(sheet_times):
                if ti not in picked and abs(fr["t"] - t) < 0.02:
                    picked.add(ti)
                    sheet.append(img.resize((640, 270)))
        for _ in range(12):
            proc.stdin.write(img.tobytes())
            n += 1
    proc.stdin.close()
    proc.wait()
    cols = 4
    rows = (len(sheet) + cols - 1) // cols
    cs = Image.new("RGB", (cols * 640, rows * 270), (0, 0, 0))
    for i, im in enumerate(sheet):
        cs.paste(im, ((i % cols) * 640, (i // cols) * 270))
    cs.save(sheet_path, quality=88)
    print(f"frames={n} sheet={len(sheet)} video={video_path}")


if __name__ == "__main__":
    main()
