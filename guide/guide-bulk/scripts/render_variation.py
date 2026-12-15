#!/usr/bin/env python3
"""Render variation+grab proof video: Spear 4 (motion 42596) plain
named, 5 variation repeats + grab run. Physics bodies, guide ghost,
facing arrows, grab link lines when active."""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
data = json.load(open(os.path.join(ROOT, "proof/variation-output.json")))
BONES = [("pelvis","chest"),("chest","head"),("chest","shL"),("shL","elL"),
         ("elL","haL"),("chest","shR"),("shR","elR"),("elR","haR"),
         ("shL","shR"),("pelvis","hipL"),("hipL","kneeL"),("kneeL","footL"),
         ("pelvis","hipR"),("hipR","kneeR"),("kneeR","footR"),("hipL","hipR")]
W, H = 1280, 540
try:
    F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 22)
    Fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 16)
except Exception:
    F = Fs = ImageFont.load_default()

def project(p):
    sx = 90 + (p[0] + 0.45 * p[2] + 0.6) / 3.4 * (W - 180)
    sy = H - 70 - p[1] / 2.1 * (H - 170)
    return (sx, sy)

def facing_tip(pose):
    lx = pose["hipL"][0] - pose["hipR"][0]
    lz = pose["hipL"][2] - pose["hipR"][2]
    fx, fz = -lz, lx
    n = (fx * fx + fz * fz) ** 0.5 or 1
    c = pose["chest"]
    return [c[0] + fx / n * 0.4, c[1], c[2] + fz / n * 0.4]

def draw_body(dr, pose, color, width, facing=True):
    for a, b in BONES:
        dr.line([project(pose[a]), project(pose[b])], fill=color, width=width)
    hx, hy = project(pose["head"])
    r = 12 if width > 3 else 9
    dr.ellipse([hx - r, hy - r, hx + r, hy + r], outline=color, width=width)
    if facing:
        dr.line([project(pose["chest"]), project(facing_tip(pose))],
                fill=(255, 80, 80), width=3)

def frame_img(run, fr):
    img = Image.new("RGB", (W, H), (13, 16, 24)); dr = ImageDraw.Draw(img)
    dr.text((18, 12), run["cfg"]["name"], fill=(255, 255, 255), font=F)
    dr.text((18, 42), "Spear 4 (motion 42596) plain named spear, guide "
            "9136324C8228224D + 457A6A6449AEB78E, facing corrected; "
            "ghost = guide, solid = physics, red = facing",
            fill=(170, 180, 200), font=Fs)
    gy = project([0, 0, 0])[1]
    dr.line([(30, gy), (W - 30, gy)], fill=(110, 120, 140), width=3)
    draw_body(dr, fr["guide"]["attacker"], (110, 80, 45), 2, False)
    draw_body(dr, fr["guide"]["defender"], (45, 80, 110), 2, False)
    draw_body(dr, fr["physics"]["attacker"], (255, 170, 60), 6)
    draw_body(dr, fr["physics"]["defender"], (80, 190, 255), 6)
    if fr.get("grab_active"):
        for hand in ("haL", "haR"):
            dr.line([project(fr["physics"]["attacker"][hand]),
                     project(fr["physics"]["defender"]["pelvis"])],
                    fill=(140, 255, 140), width=4)
        dr.text((W - 320, 42), "GRAB ACTIVE: hands locked to pelvis",
                fill=(140, 255, 140), font=Fs)
    dr.text((18, H - 36),
            f"t={fr['t']:.2f}s phase={fr['phase']} pen={fr['deepest']*100:.1f}cm"
            f"  contact_t={run['contact_t']:.3f}s fall_dir="
            f"{run['defender_fall_direction_deg_from_forward']}deg"
            f"  def_end={run['defender_pelvis_end']}",
            fill=(220, 226, 240), font=Fs)
    return img

def main():
    sheet = []
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24",
         "-s", f"{W}x{H}", "-r", "30", "-i", "-",
         "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         os.path.join(ROOT, "proof/variation-grab.mp4")],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL)
    n = 0
    for run in data["runs"]:
        for fr in run["frames"]:
            img = frame_img(run, fr)
            proc.stdin.write(img.tobytes()); n += 1
            if any(abs(fr["t"] - t) < 0.017 for t in (0.0, 0.5, 1.5, 2.53)):
                sheet.append(img.resize((640, 270)))
        for _ in range(12):
            proc.stdin.write(img.tobytes()); n += 1
    proc.stdin.close(); proc.wait()
    cols = 4; rows = (len(sheet) + cols - 1) // cols
    cs = Image.new("RGB", (cols * 640, rows * 270), (0, 0, 0))
    for i, im in enumerate(sheet):
        cs.paste(im, ((i % cols) * 640, (i // cols) * 270))
    cs.save(os.path.join(ROOT, "proof/variation-contact-sheet.jpg"), quality=88)
    print(f"frames={n} sheet={len(sheet)} video=proof/variation-grab.mp4")

if __name__ == "__main__":
    main()
