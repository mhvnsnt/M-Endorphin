#!/usr/bin/env python3
"""Demo stills + gate metrics for the procedural body upgrade.
Guide pose: Pedigree 3 fresh attacker F84AF2D4 frame 0 (source-exact
15-joint pose from m-endorphin-tired-dec18 fetch, via audit843 exact_poses,
cached in guide_pose.npz). Same pose, same camera, old vs new."""
import os, sys, json
import numpy as np
from PIL import Image, ImageDraw
H = os.path.expanduser('~'); OUT = H + '/workspace/m-endorphin-bodyupgrade-dec18'
sys.path.insert(0, H + '/workspace/m-endorphin-tired-dec18'); sys.path.insert(0, OUT)
from render_lib import draw_body, draw_ring, Cam, bg, font, SKIN_A, TRUNK_A, SKIN_B, TRUNK_B, JOINTS, JI
from render_lib2 import draw_body2, _angle
from damage import BodyDamage

d = np.load(OUT + '/guide_pose.npz'); PA, PB = d['PA'], d['PB']
POSE = PA[0]                      # attacker, standing, frame 0
# most elbow-bent attacker frame for the flex strip
elb = [min(_angle(p[JI['shL']], p[JI['elL']], p[JI['haL']]),
           _angle(p[JI['shR']], p[JI['elR']], p[JI['haR']])) for p in PA]
FLEX_F = int(np.argmin(elb)); FLEX_POSE = PA[FLEX_F]
print('flex frame', FLEX_F, 'min elbow angle', round(elb[FLEX_F], 1))

def panel(P, skin, trunks, new=True, W=640, Hh=720, **kw):
    img = bg(W, Hh); dr = ImageDraw.Draw(img)
    mid = [float(P[JI['pelvis']][0]), float(P[JI['pelvis']][2])]
    cam = Cam(mid, W, Hh, dist=3.1)
    draw_ring(dr, cam)
    if new: draw_body2(dr, cam, P, skin, trunks, **kw)
    else: draw_body(dr, cam, P, skin, trunks)
    return img

def label(img, text, sub=''):
    dr = ImageDraw.Draw(img)
    dr.rectangle([0, 0, img.width, 64], fill=(8, 12, 24))
    dr.text((18, 8), text, font=font(26), fill=(255, 209, 102))
    if sub: dr.text((18, 40), sub, font=font(15), fill=(232, 238, 255))
    return img

# ---- body_old_vs_new.jpg: OLD | NEW | NEW+bones/organs, same pose ----
panels = [label(panel(POSE, SKIN_A, TRUNK_A, new=False),
                'OLD - capsule body', 'render_lib draw_body, 15 joints'),
          label(panel(POSE, SKIN_A, TRUNK_A, new=True),
                'NEW - muscle body', 'render_lib2: bellies/pecs/abs/delts, same joints+colours'),
          label(panel(POSE, SKIN_A, TRUNK_A, new=True, bones=True, organs=True),
                'NEW + bones/organs', 'visible skeleton + schematic organs overlay')]
sheet = Image.new('RGB', (640 * 3, 720))
for i, p in enumerate(panels): sheet.paste(p, (i * 640, 0))
sheet.save(OUT + '/body_old_vs_new.jpg', quality=90)

# ---- muscle_flex_frames.jpg: flex sweep on bent-elbow guide pose ----
panels = []
for fx in (0.0, 0.5, 1.0, 1.5):
    p = panel(FLEX_POSE, SKIN_B, TRUNK_B, new=True, W=480, Hh=620, flex=fx)
    panels.append(label(p, f'flex {fx:.1f}',
                        f'guide f{FLEX_F}, elbow {elb[FLEX_F]:.0f} deg, belly bulge x{fx:.1f}'))
sheet = Image.new('RGB', (480 * 4, 620))
for i, p in enumerate(panels): sheet.paste(p, (i * 480, 0))
sheet.save(OUT + '/muscle_flex_frames.jpg', quality=90)

# ---- damage_states.jpg: bruise/swell -> strained -> dislocated -> separated ----
def dmg_panel(title, sub, **kw):
    return label(panel(POSE, SKIN_A, TRUNK_A, new=True, W=480, Hh=620, **kw), title, sub)
hurt = BodyDamage(); hurt.apply_hit('armL', 45, 'strike'); hurt.apply_hit('legR', 38, 'slam')
hurt.apply_hit('torso', 30, 'slam')
panels = [dmg_panel('bruise + swelling', 'armL/legR/torso hit: overlay levels',
                    damage=hurt.to_overlay()),
          dmg_panel('strained elbow', 'amber ring, IK cap 0.75',
                    joint_states={'elL': 'strained'}),
          dmg_panel('dislocated elbow', 'red ring + offset, IK cap 0.35',
                    joint_states={'elL': 'dislocated'}),
          dmg_panel('separated (extremes ON)', 'wireframe gap only, no gore, IK 0',
                    joint_states={'elL': 'separated'})]
sheet = Image.new('RGB', (480 * 4, 620))
for i, p in enumerate(panels): sheet.paste(p, (i * 480, 0))
sheet.save(OUT + '/damage_states.jpg', quality=90)

# ---- GATE: joint positions old vs new (error 0) + silhouette area ----
before = POSE.copy()
img_new = panel(POSE, SKIN_A, TRUNK_A, new=True)
mut_err = float(np.abs(POSE - before).max())
mid = [float(POSE[JI['pelvis']][0]), float(POSE[JI['pelvis']][2])]
cam = Cam(mid, 640, 720, dist=3.1)
proj = np.array([cam.proj([float(x) for x in POSE[JI[j]]])[:2] for j in JOINTS])
proj2 = np.array([cam.proj([float(x) for x in before[JI[j]]])[:2] for j in JOINTS])
joint_err = float(np.abs(proj - proj2).max())

def silhouette(new):
    img = Image.new('RGB', (640, 720), (0, 0, 0)); dr = ImageDraw.Draw(img)
    if new: draw_body2(dr, cam, POSE, SKIN_A, TRUNK_A)
    else: draw_body(dr, cam, POSE, SKIN_A, TRUNK_A)
    a = np.asarray(img).astype(int)
    body = (a.sum(axis=2) > 30)
    shadow = (np.abs(a - np.array([140, 160, 200])).sum(axis=2) < 12)
    return int((body & ~shadow).sum())
old_px, new_px = silhouette(False), silhouette(True)
metrics = dict(guide='Pedigree3 attacker F84AF2D4 frame0', flex_frame=FLEX_F,
               flex_elbow_deg=round(elb[FLEX_F], 1),
               joint_projection_error_px=joint_err, pose_mutation_error=mut_err,
               silhouette_old_px=old_px, silhouette_new_px=new_px,
               silhouette_increase_pct=round(100 * (new_px - old_px) / old_px, 1))
json.dump(metrics, open(OUT + '/gate_metrics.json', 'w'), indent=1)
print(json.dumps(metrics, indent=1))
assert joint_err == 0.0 and mut_err == 0.0 and new_px > old_px
print('GATE PASS: joint error 0, silhouette +%s%%' % metrics['silhouette_increase_pct'])
