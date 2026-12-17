#!/usr/bin/env python3
"""HUD overlay + title/end cards over Blender frames (mirrors demo.html HUD).
Reads frames-raw/manifest.json, writes frames/f####.jpg (960x540) with
banner (label + real guide name/motion), stiffness line, physics box,
legend, fade; prepends title card, appends end card (over dimmed still)."""
import json, os
from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.expanduser('~/workspace/m-endorphin-realmodels-dec17')
RAW = os.path.join(ROOT, os.environ.get('RAW_DIR','frames-dn')); OUT = os.path.join(ROOT, 'frames')
os.makedirs(OUT, exist_ok=True)
W, H = 960, 540
FONT = '/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
FONTM = '/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf'
def font(sz, mono=False): return ImageFont.truetype(FONTM if mono else FONT, sz)
F_TITLE, F_SUB, F_PHYS = font(27), font(13.5), font(11.5, True)
F_CARD, F_CARDP = font(30), font(14.5)
manifest = json.load(open(os.path.join(RAW, 'manifest.json')))

def center(dr, y, text, fnt, fill):
    bb = dr.textbbox((0,0), text, font=fnt)
    dr.text(((W-(bb[2]-bb[0]))/2, y), text, font=fnt, fill=fill, stroke_width=2, stroke_fill=(0,0,0))

def hud(img, m):
    dr = ImageDraw.Draw(img, 'RGBA')
    center(dr, 10, m['label'], F_TITLE, (255,209,102))
    center(dr, 44, 'REAL GUIDE: %s · %s · paired, both bodies perform the source'
           % (m['guide'], m['move_id'].replace('_',' ')), F_SUB, (219,228,255))
    y = 64
    if m['sub']:
        center(dr, y, m['sub'], F_SUB, (219,228,255)); y += 19
    center(dr, y, 'stiffness attacker %s · defender %s · entry %.1f m/s · %d kg into %d kg'
           % (m['stiffA'], m['stiffD'], m['speed'], m['atkKg'], m['defKg']),
           F_SUB, (159,232,176))
    phys = ['PHYSICS LAYER  momentum factor %.2f · carry %.2f m · deflect %.2f m'
              % (m['mf'], m['carry'], m['deflect']),
            'contact impulse (beat) %.1f N·s · peak/frame %.2f' % (m['contactJ'], m['peakJ']),
            'joint offset max atk %d cm (%s) · def %d cm (%s)'
              % (m['offA'], m['stiffA'], m['offB'], m['stiffD']),
            'real Bannon models · real 2K26 arena · guide joints drive the rig']
    bw = max(dr.textbbox((0,0), l, font=F_PHYS)[2] for l in phys)
    bh = len(phys)*17
    dr.rectangle([8, H-bh-14, 8+bw+16, H-6], fill=(4,7,14,215), outline=(70,89,138))
    for i,l in enumerate(phys):
        dr.text((16, H-bh-9+i*17), l, font=F_PHYS, fill=(207,230,255))
    legend = ['BANNON = attacker · VIPER = defender',
              'real models in the real 2K26 arena',
              'animation = real 2K26 guide joints']
    lw = max(dr.textbbox((0,0), l, font=F_SUB)[2] for l in legend)
    dr.rectangle([W-lw-24, H-70, W-8, H-6], fill=(4,7,14,215), outline=(70,89,138))
    for i,l in enumerate(legend):
        dr.text((W-lw-16, H-64+i*20), l, font=F_SUB, fill=(219,228,255))
    if m['fade'] > 0:
        img.paste(Image.blend(img, Image.new('RGB',(W,H),(0,0,0)), m['fade']), (0,0))
    return img

def card(still, title, lines):
    img = Image.blend(still, Image.new('RGB',(W,H),(4,7,14)), .68)
    dr = ImageDraw.Draw(img)
    center(dr, 150, title, F_CARD, (255,209,102))
    for i,l in enumerate(lines):
        center(dr, 215+i*32, l, F_CARDP, (232,238,255))
    return img

TITLE = ('M-ENDOPHIN — REAL MODELS, REAL GUIDES',
  ['Same real-guide beats as the mannequin demo, now on the real',
   'Bannon-game models inside the real 2K26 arena.',
   'Every animation = real WWE 2K26 guide data, name + motion on screen.',
   'No hand-tooled poses. Physics layer on top: contact impulse,',
   'momentum carry/deflect, stiffness spectrum. Same Spear 4,',
   'four runs, four different landings.'])
END = ('NOT CANNED — SAME SPEAR 4, FOUR LANDINGS',
  ['Clothesline 14 + Spear 4 (motion 42596) x4: baseline, heavy+fast',
   'into a loose receiver, brace vs heavy, whiff + stumble + recover.',
   'Source guide core stays recognizable; speed · angle · mass ·',
   'contact decide how each landing plays out.',
   'Dive/Swanton still removed until a real guide is held.'])

n = len(manifest)
first = Image.open(os.path.join(RAW,'f%04d.jpg' % manifest[0]['frame'])).convert('RGB').resize((W,H), Image.LANCZOS)
last = Image.open(os.path.join(RAW,'f%04d.jpg' % manifest[-1]['frame'])).convert('RGB').resize((W,H), Image.LANCZOS)
out_i = 0
for i in range(40):  # 2.5s title @16fps
    img = card(first, *TITLE)
    if i < 8: img = Image.blend(Image.new('RGB',(W,H),(0,0,0)), img, i/8)
    img.save(os.path.join(OUT,'f%04d.jpg' % out_i), quality=90); out_i += 1
for m in manifest:
    img = Image.open(os.path.join(RAW,'f%04d.jpg' % m['frame'])).convert('RGB').resize((W,H), Image.LANCZOS)
    hud(img, m).save(os.path.join(OUT,'f%04d.jpg' % out_i), quality=90); out_i += 1
for i in range(48):  # 3s end @16fps
    img = card(last, *END)
    if i >= 40: img = Image.blend(img, Image.new('RGB',(W,H),(0,0,0)), (i-40)/8)
    img.save(os.path.join(OUT,'f%04d.jpg' % out_i), quality=90); out_i += 1
print('overlay frames', out_i, 'dur', out_i/16)
