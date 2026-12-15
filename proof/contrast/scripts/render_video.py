#!/usr/bin/env python3
"""Render proof/contrast.mp4 + contact-sheet.jpg.
Part 1: spear-wrap (left) vs shoulder-block (right), synchronised,
same entry. Part 2: whiff + stumble. Entry/contact window slow-mo 0.5x.
Arms highlighted yellow so the IK signature reads at a glance."""
import json, os, subprocess
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
data = json.load(open(os.path.join(ROOT, "proof/drive-output.json")))
runs = {r["kind"]: r for r in data["runs"]}
BONES = [("pelvis", "chest"), ("chest", "head"), ("chest", "shL"),
         ("chest", "shR"), ("shL", "shR"), ("pelvis", "hipL"),
         ("hipL", "kneeL"), ("kneeL", "footL"), ("pelvis", "hipR"),
         ("hipR", "kneeR"), ("kneeR", "footR"), ("hipL", "hipR")]
ARMS = [("shL", "elL"), ("elL", "haL"), ("shR", "elR"), ("elR", "haR")]
W, H, PANEL = 1280, 720, 640
F = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 21)
Fm = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 17)
Fs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
Fxs = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 13)

CAM = [-1.55]  # shared camera centre (same both panels), set per frame
def project(p, ox, pw):
    # world window 5.2 m wide following the action; near-true aspect
    sx = ox + pw / 2 + (p[0] + 0.60 * p[2] - CAM[0]) / 5.2 * (pw - 52)
    sy = H - 118 - p[1] * (150 if pw <= 640 else 175)
    return (sx, sy)
def set_cam(t):
    u = min(1.0, max(0.0, (t - 0.4) / 1.2)); u = u * u * (3 - 2 * u)
    CAM[0] = -1.55 + 1.55 * u

def stiff_cat(s):
    return "stiff-dyn" if s >= 0.75 else "dynamic" if s >= 0.45 else "ragdoll-dyn"

def draw_body(dr, pose, ox, pw, color, arm_color=(255, 225, 60)):
    for a, b in BONES:
        dr.line([project(pose[a], ox, pw), project(pose[b], ox, pw)], fill=color, width=7)
    for a, b in ARMS:  # arms highlighted: the signature being contrasted
        dr.line([project(pose[a], ox, pw), project(pose[b], ox, pw)], fill=arm_color, width=8)
    hx, hy = project(pose["head"], ox, pw)
    dr.ellipse([hx - 14, hy - 14, hx + 14, hy + 14], outline=color, width=6)
    for j in ("haL", "haR"):
        x, y = project(pose[j], ox, pw)
        dr.ellipse([x - 7, y - 7, x + 7, y + 7], fill=arm_color, outline=(20, 20, 20))
    for j in ("footL", "footR", "kneeL", "kneeR"):
        x, y = project(pose[j], ox, pw)
        dr.ellipse([x - 4, y - 4, x + 4, y + 4], fill=color)

def panel(dr, fr, ox, pw, title, subtitle, facing_arrow):
    dr.text((ox + 16, 64), title, fill=(255, 209, 102), font=Fm)
    dr.text((ox + 16, 88), subtitle, fill=(170, 180, 200), font=Fxs)
    gy = project([0, 0, 0], ox, pw)[1]
    dr.rectangle([ox + 14, gy, ox + pw - 14, gy + 26], fill=(38, 44, 66))
    dr.line([(ox + 14, gy), (ox + pw - 14, gy)], fill=(150, 160, 185), width=3)
    mx, _ = project([0, 0, 0], ox, pw)
    dr.line([(mx, gy - 8), (mx, gy + 8)], fill=(120, 200, 255), width=3)
    dr.text((mx - 52, gy + 30), "defender start", fill=(120, 200, 255), font=Fxs)
    draw_body(dr, fr["physics"]["defender"], ox, pw, (80, 190, 255), (140, 220, 255))
    draw_body(dr, fr["physics"]["attacker"], ox, pw, (255, 150, 50))
    if facing_arrow and fr["t"] < 1.0:
        cx, cy = project(fr["physics"]["defender"]["chest"], ox, pw)
        dr.line([(cx - 18, cy - 26), (cx - 78, cy - 26)], fill=(140, 255, 170), width=4)
        dr.polygon([(cx - 92, cy - 26), (cx - 76, cy - 34), (cx - 76, cy - 18)], fill=(140, 255, 170))
        dr.text((cx - 150, cy - 58), "defender FACING attacker", fill=(140, 255, 170), font=Fxs)
        dr.text((cx - 150, cy - 42), "knees + hands toward him", fill=(140, 255, 170), font=Fxs)
    # behaviour + stiffness labels
    dr.rectangle([ox + 14, H - 108, ox + pw - 14, H - 44], fill=(20, 24, 38), outline=(60, 66, 82))
    dr.text((ox + 22, H - 104), f"ATK: {fr['behaviour']}", fill=(255, 190, 110), font=Fm)
    dr.text((ox + 22, H - 80), f"DEF: {fr['defBehaviour']}", fill=(140, 210, 255), font=Fs)
    for i, (lab, s, col) in enumerate([("atk s", fr["s_atk"], (255, 150, 50)),
                                       ("def s", fr["s_def"], (80, 190, 255))]):
        bx, by = ox + 22 + i * (pw // 2 - 20), H - 58
        dr.text((bx, by - 2), f"{lab}={s:.2f} {stiff_cat(s)}", fill=col, font=Fxs)
        dr.rectangle([bx, by + 15, bx + pw // 2 - 60, by + 21], outline=(90, 98, 120))
        dr.rectangle([bx, by + 15, bx + (pw // 2 - 60) * s, by + 21], fill=col)

def frame_at(run, t):
    fr = run["frames"]
    i = min(len(fr) - 2, max(0, int(t * 30)))
    a = min(1.0, max(0.0, t * 30 - i))
    f0, f1 = fr[i], fr[i + 1]
    out = dict(f0)
    phys = {}
    for actor in ("attacker", "defender"):
        phys[actor] = {j: [f0["physics"][actor][j][k] + (f1["physics"][actor][j][k] - f0["physics"][actor][j][k]) * a
                           for k in range(3)] for j in f0["physics"][actor]}
    out["physics"] = phys
    out["t"] = t
    return out

def sim_times():
    """Presentation timeline: 0.5x slow-mo through entry/contact."""
    ts, t = [], 0.0
    while t <= 4.8:
        ts.append(t)
        t += (1 / 60) if 0.40 <= t <= 1.40 else (1 / 30)
    return ts

def main():
    sheet = []
    proc = subprocess.Popen(
        ["ffmpeg", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{W}x{H}",
         "-r", "30", "-i", "-", "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "18",
         os.path.join(ROOT, "proof/contrast.mp4")],
        stdin=subprocess.PIPE, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    n = 0
    foot = ("PLACEHOLDER spear (plain 'Spear' motion 33965 guide not yet extracted)  |  "
            "938 'Spear opp on Apron' = opponent REVERSAL branch, reversal/interrupt data only, not the spear")
    # Part 1 split screen
    sheet_done = set()
    for t in sim_times():
        set_cam(t)
        img = Image.new("RGB", (W, H), (13, 16, 24)); dr = ImageDraw.Draw(img)
        dr.text((16, 10), "SPEAR-WRAP vs SHOULDER-BLOCK — same charge, different arm signature, different outcome",
                fill=(255, 255, 255), font=F)
        dr.text((16, 36), "yellow = attacker arms  |  orange = attacker  |  blue = defender  |  entry/contact in 0.5x slow-mo",
                fill=(170, 180, 200), font=Fs)
        panel(dr, frame_at(runs["spear"], t), 0, PANEL,
              "1) SPEAR (placeholder takedown)", "arms fork FORWARD, wrap + grab, drive through, BOTH TO MAT", True)
        panel(dr, frame_at(runs["shoulder"], t), PANEL, PANEL,
              "2) SHOULDER BLOCK", "arms BACK/DOWN at sides, no wrap: brace+grab, attacker BOUNCES BACK", True)
        dr.line([(PANEL, 60), (PANEL, H - 40)], fill=(60, 66, 82), width=2)
        fr = frame_at(runs["spear"], t); fr2 = frame_at(runs["shoulder"], t)
        dr.text((16, H - 36), f"t={t:.2f}s   hands vs chest: spear {fr['hand_fwd_vs_chest_m']:+.2f} m (forward/wrap)   "
                              f"shoulder {fr2['hand_fwd_vs_chest_m']:+.2f} m (back/down)", fill=(220, 226, 240), font=Fs)
        dr.text((16, H - 18), foot, fill=(150, 158, 180), font=Fxs)
        proc.stdin.write(img.tobytes()); n += 1
        for x in (0.3, 0.8, 1.1, 1.6, 2.2, 3.1, 4.3):
            if abs(t - x) < 0.02 and ('a', x) not in sheet_done:
                sheet_done.add(('a', x)); sheet.append(img.resize((640, 360)))
    for _ in range(15):
        proc.stdin.write(img.tobytes()); n += 1
    # Part 2 whiff
    for t in sim_times():
        set_cam(t)
        img = Image.new("RGB", (W, H), (13, 16, 24)); dr = ImageDraw.Draw(img)
        dr.text((16, 10), "3) WHIFF + STUMBLE — spear wrap, defender sidesteps, attacker wraps air and crashes alone",
                fill=(255, 255, 255), font=F)
        dr.text((16, 36), "yellow = attacker arms  |  no contact  |  stumble -> catch (palms plant) -> push-up recovery -> get-up",
                fill=(170, 180, 200), font=Fs)
        panel(dr, frame_at(runs["whiff"], t), 160, 960,
              "WHIFF (placeholder sidestep test)", "same spear entry, defender gone: momentum, stumble, self-preservation catch/push-up", True)
        dr.text((16, H - 36), f"t={t:.2f}s   contact: NONE (max penetration 0.0 cm)", fill=(220, 226, 240), font=Fs)
        dr.text((16, H - 18), foot, fill=(150, 158, 180), font=Fxs)
        proc.stdin.write(img.tobytes()); n += 1
        for x in (0.8, 1.3, 2.2, 4.3):
            if abs(t - x) < 0.02 and ('b', x) not in sheet_done:
                sheet_done.add(('b', x)); sheet.append(img.resize((640, 360)))
    for _ in range(15):
        proc.stdin.write(img.tobytes()); n += 1
    proc.stdin.close(); proc.wait()
    cols = 3; rows = (len(sheet) + cols - 1) // cols
    cs = Image.new("RGB", (cols * 640, rows * 360), (0, 0, 0))
    for i, im in enumerate(sheet):
        cs.paste(im, ((i % cols) * 640, (i // cols) * 360))
    cs.save(os.path.join(ROOT, "proof/contact-sheet.jpg"), quality=88)
    print(f"frames={n} sheet={len(sheet)} video=proof/contrast.mp4")

if __name__ == "__main__":
    main()
