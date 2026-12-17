#!/usr/bin/env python3
"""Proof reels per family from whole-bank registry PASS entries.
Source-skeleton render (existing route: PIL frames -> ffmpeg h264,
15 fps, full move, no chop), attacker cyan / defender orange, labelled
file-given name + motion + segment + contact. Plain named moves first,
pairs preferred, shortest complete spans first for reel length.
Output: docs/phase4/whole-bank/proof/<family>.mp4 + contact sheet,
copied to ~/workspace/your_files/m-endorphin-batch-<family>.mp4.
"""
import collections, json, math, os, shutil, subprocess, sys
import numpy as np
from PIL import Image, ImageDraw, ImageFont

REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
OUT = os.path.join(REPO, "docs/phase4/whole-bank")
sys.path.insert(0, os.path.join(OUT, "scripts"))
from batch_pipeline import load_poses, place_defender_jopp, apply_correction, JI, JOINTS, CACHE

BONES = [("pelvis","chest"),("chest","head"),("chest","shL"),("shL","elL"),("elL","haL"),
         ("chest","shR"),("shR","elR"),("elR","haR"),("pelvis","hipL"),("hipL","kneeL"),
         ("kneeL","footL"),("pelvis","hipR"),("hipR","kneeR"),("kneeR","footR")]
W, H = 960, 540
try:
    FONT = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf", 20)
    FONT2 = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
except Exception:
    FONT = FONT2 = ImageFont.load_default()

def entry_poses(e):
    A = load_poses(e["a_clip"]); B = None
    if e["d_clip"]:
        B = load_poses(e["d_clip"])
        if e["alignment_mode"].startswith("defender_at"):
            d = np.load(os.path.join(CACHE, e["a_clip"] + ".npz"))
            B = place_defender_jopp(B, (d["opp_place"], float(d["opp_yaw"])))
        B = apply_correction(A, B, e.get("correction", "identity"))
    return A, B

def render_family(fam, entries, max_moves=4):
    # plain named first (no reversal/reach in name), pairs first, contact, duration 1-7s
    def rank(e):
        n = e["name"].lower()
        plain = 0 if not any(s in n for s in ("reversal", "reach", "miss")) else 1
        return (plain, 0 if e["kind"] == "pair" else 1,
                e["contact_m"] if e["contact_m"] is not None else 0.2,
                abs(e["duration_s"] - 3.0))
    picked, seen = [], set()
    for e in sorted(entries, key=rank):
        if e["motion_id"] in seen or not (0.8 <= e["duration_s"] <= 7.0):
            continue
        seen.add(e["motion_id"]); picked.append(e)
        if len(picked) >= max_moves: break
    if not picked: return None
    frames_dir = f"/tmp/wholebank-reel-{fam}"
    shutil.rmtree(frames_dir, ignore_errors=True); os.makedirs(frames_dir)
    idx = 0; sheet = []
    for e in picked:
        A, B = entry_poses(e)
        step = 4  # 60 -> 15 fps
        sel = list(range(0, len(A), step))
        if sel[-1] != len(A) - 1: sel.append(len(A) - 1)
        # camera: horizontal axis = attacker travel / facing, project onto it
        pelv = A[:, JI["pelvis"]]
        axis = pelv[-1] - pelv[0]; axis[1] = 0
        if np.linalg.norm(axis) < 0.3:
            hip = A[0, JI["hipL"]] - A[0, JI["hipR"]]
            axis = np.cross(hip, [0, 1, 0]); axis[1] = 0
        axis = axis / max(np.linalg.norm(axis), 1e-9)
        def proj(P): return np.stack([P @ axis, P[..., 1]], axis=-1)
        allp = [proj(A)]
        if B is not None: allp.append(proj(B))
        cat = np.concatenate([p.reshape(-1, 2) for p in allp])
        x0, x1 = cat[:, 0].min() - 0.4, cat[:, 0].max() + 0.4
        y1 = max(2.2, cat[:, 1].max() + 0.3); y0 = min(0.0, cat[:, 1].min() - 0.2)
        scale = min((W - 40) / max(x1 - x0, 0.1), (H - 120) / max(y1 - y0, 0.1))
        def XY(p2): return (20 + (p2[0] - x0) * scale, H - 30 - (p2[1] - y0) * scale)
        for fi in sel:
            im = Image.new("RGB", (W, H), (18, 18, 24)); dr = ImageDraw.Draw(im)
            dr.text((16, 10), f"{fam.upper()}  motion {e['motion_id']}  '{e['name']}'  "
                              f"{e['kind'].upper()}  segment={e['segment_branch']}",
                    fill=(255, 255, 255), font=FONT)
            sub = f"PASS contact={e['contact_m']}m frame={e['contact_frame']} " \
                  f"facing0={e['facing_frame0_deg']} mode={e['alignment_mode']} corr={e.get('correction')}"
            dr.text((16, 38), sub[:118], fill=(190, 190, 200), font=FONT2)
            dr.line([XY([x0, 0]), XY([x1, 0])], fill=(90, 90, 100), width=2)
            for P, col, tag in ((A, (80, 220, 255), "A"), (B, (255, 160, 60), "D")):
                if P is None: continue
                pose = proj(P[fi])
                for b1, b2 in BONES:
                    dr.line([XY(pose[JI[b1]]), XY(pose[JI[b2]])], fill=col, width=4)
                for j in JOINTS:
                    x, y = XY(pose[JI[j]]); dr.ellipse([x-3, y-3, x+3, y+3], fill=col)
                px, py = XY(pose[JI["pelvis"]])
                dr.text((px - 10, py - 28), tag, fill=col, font=FONT)
            dr.text((W - 120, H - 24), f"t={fi/60:.2f}s", fill=(200, 200, 200), font=FONT2)
            im.save(os.path.join(frames_dir, f"f{idx:05d}.jpg"), quality=82)
            if fi in (sel[0], sel[len(sel)//2], sel[-1]): sheet.append(im.copy())
            idx += 1
        # 0.4s end hold
        for _ in range(6):
            shutil.copy(os.path.join(frames_dir, f"f{idx-1:05d}.jpg"),
                        os.path.join(frames_dir, f"f{idx:05d}.jpg")); idx += 1
    proof = os.path.join(OUT, "proof"); os.makedirs(proof, exist_ok=True)
    mp4 = os.path.join(proof, f"{fam}.mp4")
    subprocess.run(["ffmpeg", "-y", "-framerate", "15", "-i",
                    os.path.join(frames_dir, "f%05d.jpg"), "-c:v", "libx264",
                    "-pix_fmt", "yuv420p", "-movflags", "+faststart", mp4],
                   check=True, capture_output=True)
    cols = 4; rows = math.ceil(len(sheet) / cols)
    sh = Image.new("RGB", (cols * 480, rows * 270), (0, 0, 0))
    for i, im in enumerate(sheet):
        sh.paste(im.resize((480, 270)), ((i % cols) * 480, (i // cols) * 270))
    sh.save(os.path.join(proof, f"{fam}-contact-sheet.jpg"), quality=85)
    dest = os.path.expanduser(f"~/workspace/your_files/m-endorphin-batch-{fam}.mp4")
    os.makedirs(os.path.dirname(dest), exist_ok=True); shutil.copy(mp4, dest)
    probe = subprocess.run(["ffprobe", "-v", "error", "-show_entries",
                            "format=duration,size", "-show_entries",
                            "stream=codec_name,width,height,r_frame_rate,nb_frames",
                            "-of", "json", mp4], capture_output=True, text=True)
    info = json.loads(probe.stdout)
    print(fam, "moves", [(e["motion_id"], e["name"], e["kind"]) for e in picked],
          "frames", idx, info["format"], info["streams"][0], flush=True)
    return {"family": fam, "moves": [{"motion_id": e["motion_id"], "name": e["name"],
                                      "kind": e["kind"], "key": e["key"]} for e in picked],
            "mp4": f"docs/phase4/whole-bank/proof/{fam}.mp4",
            "duration_s": float(info["format"]["duration"]),
            "size": int(info["format"]["size"])}

def main():
    registry = json.load(open(os.path.join(OUT, "registry_wholebank.json")))
    by_fam = collections.defaultdict(list)
    for e in registry:
        if e["verdict"] == "PASS": by_fam[e["family"]].append(e)
    reels = []
    for fam in sorted(by_fam):
        r = render_family(fam, by_fam[fam])
        if r: reels.append(r)
    json.dump(reels, open(os.path.join(OUT, "proof/reels.json"), "w"), indent=1)
    print("REELS", len(reels))

if __name__ == "__main__":
    main()
