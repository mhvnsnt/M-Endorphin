#!/usr/bin/env python3
"""Lane4 proof: placement-corrected guides (old pelvis-penetration fails now
pass), Pedigree fresh, SCM tired, Corkscrew fresh vs tired. Full branches,
procedural bodies only, orange attacker / blue defender."""
import json, os, sys, shutil, glob
import numpy as np
from PIL import Image, ImageDraw
H = os.path.expanduser('~'); OUT = H + '/workspace/m-endorphin-lane4-dec18'
sys.path.insert(0, H + '/workspace/m-endorphin-regression-dec17')
sys.path.insert(0, H + '/workspace/m-endorphin-tired-dec18')
import audit843 as A
from render_lib import *
A.EC = OUT + '/exactcache/'
for fp in os.listdir(H + '/workspace/m-endorphin-tired-dec18/fetch'):
    if fp.endswith('.json'):
        A.FETCH[fp[:-5]] = H + '/workspace/m-endorphin-tired-dec18/fetch/' + fp

sys.path.insert(0, H + '/workspace/m-endorphin-moreperfect-dec18')
import triage as T
T.audit843.EC = OUT + '/exactcache/'
PLACED = {
 'motion_50752_5266E34C_5D22A767': ('5266E34CE090F364','5D22A7671D8EA5B7'),
 'motion_50764_80DB30EB_21427CF3': ('80DB30EB981846F5','21427CF3EEAA3246'),
 'motion_50794_279A992B_DC580734': ('279A992B648963F8','DC5807345762CA8F'),
 'motion_50783_BE95C4AD_73BFB0B6': ('BE95C4ADFBD9A94D','73BFB0B6EF0F04DE'),
 'motion_50734_D9398EB9_F84AF2D4': ('D9398EB956ED76E0','F84AF2D43031C793'),
}
def guide_poses(key, swap=False):
    a, d = PLACED[key]
    PA, PB = A.exact_poses(a), A.exact_poses(d)
    n = min(len(PA), len(PB)); PA, PB = PA[:n], PB[:n]
    if not swap:
        opp, yaw, src = T.opp_of(a)
        if opp is not None: PB = T.place(PB, (opp, yaw))
    else:
        PA, PB = PB, PA
    return PA, PB, 60

def exact(a, d):
    PA, PB = A.exact_poses(a), A.exact_poses(d)
    n = min(len(PA), len(PB)); return PA[:n], PB[:n], 60

BEATS = [
 dict(title='FAMOUSER 1 — PLACEMENT FIXED', sub='old gate FAIL pelvis_penetration (defender at origin) -> PASS sep0 1.372 sep_min 0.944 contact 0.135',
      poses=lambda: guide_poses('motion_50752_5266E34C_5D22A767')),
 dict(title="RAZOR'S EDGE 1 — PLACEMENT FIXED", sub='old FAIL pelvis_penetration -> PASS sep0 1.057 sep_min 0.310 contact 0.023',
      poses=lambda: guide_poses('motion_50764_80DB30EB_21427CF3')),
 dict(title='F-5 1 — PLACEMENT FIXED', sub='old FAIL pelvis_penetration -> PASS sep0 0.395 sep_min 0.359 contact 0.046',
      poses=lambda: guide_poses('motion_50794_279A992B_DC580734')),
 dict(title='CHOP COMBINATION — PLACEMENT FIXED', sub='old FAIL pelvis_penetration -> PASS sep0 1.274 sep_min 0.368 contact 0.022',
      poses=lambda: guide_poses('motion_50783_BE95C4AD_73BFB0B6')),
 dict(title='PEDIGREE 3 — FRESH (motion 50734)', sub='attacker ends UP defender down GATE PASS (registry a/d labels swapped, corrected here)',
      poses=lambda: guide_poses('motion_50734_D9398EB9_F84AF2D4', swap=True)),
 dict(title='SWEET CHIN MUSIC 2 — TIRED BOTH DOWN (50051)', sub='both end down attacker sits up slow GATE PASS atk CF83355C def 2A645B44',
      poses=lambda: exact('CF83355C2D652F69', '2A645B446DD4A47A')),
 dict(title='CORKSCREW AXE KICK — FRESH (33033)', sub='stamina fresh: attacker ends UP GATE PASS',
      poses=lambda: exact('8D7BF0DA389694D6', '2DEA45E28F2EAE20')),
 dict(title='CORKSCREW AXE KICK — TIRED (33033)', sub='stamina tired branch: attacker ends DOWN with opponent GATE PASS',
      poses=lambda: exact('2E01D4E28F427FFE', '8D7BF2DA3896983C')),
]
BG = bg(); FR = OUT + '/frames'; shutil.rmtree(FR, ignore_errors=True); os.makedirs(FR)
fi = 0; rows = []; metrics = []
# title card
for i in range(90):
    img = Image.new('RGB', (1280, 720), (8, 12, 24)); dr = ImageDraw.Draw(img)
    lines = [('M-ENDORPHIN LANE 4 — PLACEMENT FIX + TIRED BRANCHES', 32, (255, 209, 102)),
             ('Gate 1,717 pass / 754 fail -> 2,105 / 366 same thresholds; evidence 2,328 / 143', 20, (232, 238, 255)),
             ('Root cause: J_Opponent placement dropped, defender at origin on ~590 entries', 20, (232, 238, 255)),
             ('Full branches, procedural bodies only, orange attacker blue defender', 20, (232, 238, 255))]
    for li, (t, sz, c) in enumerate(lines):
        bb = dr.textbbox((0, 0), t, font=font(sz)); dr.text(((1280 - (bb[2] - bb[0])) / 2, 220 + li * 46), t, font=font(sz), fill=c)
    img.save(f'{FR}/f{fi:05d}.jpg', quality=88); fi += 1
for b in BEATS:
    PA, PB, hz = b['poses'](); n = len(PA)
    sep = np.linalg.norm(PA[:, 0] - PB[:, 0], axis=1)
    contact = np.linalg.norm(PA[:, :, None, :] - PB[:, None, :, :], axis=3).min(axis=(1, 2))
    metrics.append(dict(title=b['title'], frames=n, hz=hz, sep0=round(float(sep[0]), 3),
                        pelvis_sep_min=round(float(sep.min()), 3), contact_min=round(float(contact.min()), 3),
                        min_y=round(float(min(PA[..., 1].min(), PB[..., 1].min())), 3),
                        end_pelvis_y=[round(float(PA[-1, 0, 1]), 3), round(float(PB[-1, 0, 1]), 3)]))
    mid = np.median(np.concatenate([PA[:, 0, [0, 2]], PB[:, 0, [0, 2]]]), axis=0)
    step = 2 if hz == 60 else 1
    hold0, hold1 = 21, 42; total = hold0 + int(np.ceil(n / step)) + hold1; thumbs = []
    for i in range(total):
        sf = min(n - 1, max(0, (i - hold0) * step))
        img = BG.copy(); dr = ImageDraw.Draw(img); cam = Cam([mid[0], mid[1]], 1280, 720, dist=4.0)
        draw_ring(dr, cam); draw_body(dr, cam, PB[sf], SKIN_B, TRUNK_B); draw_body(dr, cam, PA[sf], SKIN_A, TRUNK_A)
        dr.rectangle([0, 0, 1280, 86], fill=(8, 12, 24))
        dr.text((24, 12), b['title'], font=font(29), fill=(255, 209, 102))
        dr.text((24, 52), b['sub'], font=font(16), fill=(232, 238, 255))
        dr.text((24, 682), f"frame {sf}/{n-1} full branch", font=font(16), fill=(20, 30, 60))
        img.save(f'{FR}/f{fi:05d}.jpg', quality=88); fi += 1
        if i in (hold0, hold0 + total // 4, hold0 + total // 2, total - hold1 - 1, total - 1):
            thumbs.append(img.resize((256, 144)))
    row = Image.new('RGB', (1280, 170), (10, 10, 20)); rd = ImageDraw.Draw(row)
    rd.text((8, 4), b['title'] + ' | ' + b['sub'], font=font(14), fill=(255, 220, 120))
    for i, t in enumerate(thumbs[:5]): row.paste(t, (i * 256, 24))
    rows.append(row); print(b['title'], metrics[-1], flush=True)
sheet = Image.new('RGB', (1280, 170 * len(rows)), (0, 0, 0))
for i, r in enumerate(rows): sheet.paste(r, (0, i * 170))
sheet.save(OUT + '/contact-sheet.jpg', quality=88)
json.dump(metrics, open(OUT + '/reel_metrics.json', 'w'), indent=1)
print('frames', fi, 'dur', fi / 30)
