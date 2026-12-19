#!/usr/bin/env python3
import os, sys, json, math, shutil, wave, struct
import numpy as np
from PIL import Image, ImageDraw
H = os.path.expanduser('~'); OUT = H + '/workspace/m-endorphin-yaw-surfaces-tired-dec18'
sys.path.insert(0, H + '/workspace/m-endorphin-tired-dec18')
sys.path.insert(0, H + '/workspace/m-endorphin-german-spin-dec18')
from render_lib import *
from build_spin import body_yaw

beats = json.load(open(OUT + '/beats.json'))
z = np.load(OUT + '/beats.npz')
SURF_COL = {'mat': (205,220,245), 'apron': (190,200,225), 'concrete': (165,165,170),
            'post': (205,220,245), 'floor': (180,185,195)}
events = []  # (time_s, kind, surface, intensity)
FR = OUT + '/frames'; shutil.rmtree(FR, ignore_errors=True); os.makedirs(FR)
fi = 0; sheet = []
BG = bg()

def card(title, lines, dur=4.0):
    global fi
    for i in range(int(dur*30)):
        img = Image.new('RGB', (1280,720), (8,12,24)); dr = ImageDraw.Draw(img)
        bb = dr.textbbox((0,0), title, font=font(29))
        dr.text(((1280-(bb[2]-bb[0]))/2, 150), title, font=font(29), fill=(255,209,102))
        for li, l in enumerate(lines):
            bb = dr.textbbox((0,0), l, font=font(18))
            dr.text(((1280-(bb[2]-bb[0]))/2, 240+li*40), l, font=font(18), fill=(232,238,255))
        img.save(f'{FR}/f{fi:05d}.jpg', quality=88); fi += 1

card('YAW FROM PHYSICS — DIRECTION IS COMPUTED, NEVER RANDOM',
     ['Angular impulse L = r x J: contact point offset x impulse decides sign + size.',
      'Below threshold = no spin event (German default, centred Rocket Kick).',
      '360 supine needs extreme velocity/torque/mass — shown with those inputs labelled.',
      'Surfaces change friction/slide/spin + impact sound. Tired + velocity variants after.'])

for b in beats:
    PA = z[b['key']+'_atk'].astype(float); PB = z[b['key']+'_def'].astype(float)
    n = len(PA); blend = b['blend']
    lo = max(0, blend-165); hi = n
    mid = np.median(np.concatenate([PA[lo:hi,0,[0,2]], PB[lo:hi,0,[0,2]]]), axis=0)
    yaw_start = b['metrics']['yaw_start']
    # baseline yaw change approx: use predicted profile display from metrics
    hold0, hold1 = 12, 24
    total = hold0 + int(math.ceil((hi-lo)/2)) + hold1
    beat_t0 = fi/30.0
    # audio events
    imp_t = beat_t0 + (hold0 + (blend-lo)/2)/30.0
    events.append((imp_t, 'impact', b['surface'], b['metrics']['sound']['intensity_rtpc']))
    if b['key'] == 'german_post':
        events.append((beat_t0 + (hold0 + (b['contact']-lo)/2)/30.0, 'impact', 'post', 1.0))
    for sf_ in b['footstep_frames']:
        if lo <= sf_ < hi:
            events.append((beat_t0 + (hold0 + (sf_-lo)/2)/30.0, 'step', 'mat', 0.5))
    thumbs = []
    for i in range(total):
        sf = min(hi-1, lo + max(0, (i-hold0)*2))
        img = BG.copy(); dr = ImageDraw.Draw(img)
        cam = Cam([mid[0], mid[1]], 1280, 720, dist=4.3)
        draw_ring(dr, cam)
        if b['surface'] in ('apron','concrete'):
            corners = [(-3.7,-3.7),(3.7,-3.7),(3.7,3.7),(-3.7,3.7)]
            pts = [cam.proj([x,0.01,zz])[:2] for x,zz in corners]
            dr.polygon(pts, fill=SURF_COL[b['surface']])
        if b['surface'] == 'post':
            px, pz = PA[blend,0,0]+0.55, PA[blend,0,2]
            a = cam.proj([px,0,pz]); c = cam.proj([px,1.7,pz])
            dr.line([a[0],a[1],c[0],c[1]], fill=(70,80,100), width=16)
            dr.line([a[0],a[1],c[0],c[1]], fill=(150,165,190), width=6)
            dr.text((c[0]-40,c[1]-28), 'POST', font=font(18), fill=(20,30,60))
        draw_body(dr, cam, PB[sf], SKIN_B, TRUNK_B)
        draw_body(dr, cam, PA[sf], SKIN_A, TRUNK_A)
        # vectors at rocket contact
        if b['vectors'] and abs(sf - b['vectors']['frame']) <= 18:
            r = b['vectors']['r']; J = b['vectors']['J']
            pelvis = PA[sf,0]; foot = PA[sf,14]
            p0 = cam.proj(pelvis); p1 = cam.proj(foot)
            dr.line([p0[0],p0[1],p1[0],p1[1]], fill=(255,60,60), width=4)
            dr.text(((p0[0]+p1[0])/2, (p0[1]+p1[1])/2-24), 'r', font=font(22), fill=(255,60,60))
            jdir = np.array([J[0],0,J[2]]); jdir = jdir/np.linalg.norm(jdir)*0.7
            p2 = cam.proj(foot + jdir)
            dr.line([p1[0],p1[1],p2[0],p2[1]], fill=(40,200,80), width=5)
            dr.ellipse([p2[0]-6,p2[1]-6,p2[0]+6,p2[1]+6], fill=(40,200,80))
            dr.text((p2[0]+8,p2[1]-10), 'J reaction', font=font(18), fill=(20,140,60))
            dr.text((24,640), 'red r = pelvis->striking foot · green J = reaction impulse · L=r x J',
                    font=font(17), fill=(20,30,60))
        dr.rectangle([0,0,1280,118], fill=(8,12,24))
        dr.text((24,8), b['title'], font=font(27), fill=(255,209,102))
        for li, l in enumerate(b['lines']):
            dr.text((24,44+li*24), l, font=font(16), fill=(232,238,255) if li<2 else (160,220,160))
        m = b['metrics']
        dr.text((24,682), f"surface {b['surface']} · sound: {m['sound']['sound']} · gate {m['gate']}",
                font=font(16), fill=(20,30,60))
        # dial: physics yaw progress approx by frame fraction of predicted
        cx, cy, rr = 1180, 600, 58
        dr.ellipse([cx-rr,cy-rr,cx+rr,cy+rr], fill=(8,12,24), outline=(255,209,102), width=3)
        a0 = -math.pi/2
        dr.line([cx,cy,cx+rr*0.85*math.cos(a0),cy+rr*0.85*math.sin(a0)], fill=(120,130,150), width=3)
        frac = min(1.0, max(0.0, (sf-yaw_start)/max(1,(hi-yaw_start))))
        dyaw = m['predicted_deg'] * frac
        a1 = a0 + math.radians(dyaw)
        dr.line([cx,cy,cx+rr*0.85*math.cos(a1),cy+rr*0.85*math.sin(a1)], fill=(255,140,40), width=5)
        txt = f"{m['predicted_deg']:+.0f} deg"
        bb = dr.textbbox((0,0), txt, font=font(19))
        dr.text((cx-(bb[2]-bb[0])/2, cy+rr+5), txt, font=font(19), fill=(8,12,24))
        img.save(f'{FR}/f{fi:05d}.jpg', quality=88); fi += 1
        if i in (hold0, hold0+int(total/3), hold0+int(2*total/3), total-1):
            thumbs.append(img.resize((320,180)))
    row = Image.new('RGB',(1280,205),(10,10,20)); rd = ImageDraw.Draw(row)
    rd.text((8,3), b['title'], font=font(15), fill=(255,220,120))
    for i2,t in enumerate(thumbs): row.paste(t,(i2*320,24))
    sheet.append(row); print(b['key'], total, flush=True)

sh = Image.new('RGB',(1280,205*len(sheet)),(0,0,0))
for i,r in enumerate(sheet): sh.paste(r,(0,i*205))
sh.save(OUT+'/contact-sheet.jpg', quality=88)
json.dump(events, open(OUT+'/audio_events.json','w'), indent=1)
print('frames', fi, 'dur', fi/30, 'events', len(events))

# ---- synthesized surface audio (labelled synth, timing from contact) ----
SR = 22050; dur = fi/30 + 1.0
audio = np.zeros(int(SR*dur))
rng = np.random.default_rng(7)
def add(t0, sig):
    i0 = int(t0*SR); i1 = min(len(audio), i0+len(sig))
    if i0 < len(audio): audio[i0:i1] += sig[:i1-i0]
for t0, kind, surf, inten in events:
    if kind == 'step':
        tt = np.arange(int(SR*0.07))/SR
        add(t0, 0.18*inten*np.exp(-tt*60)*np.sin(2*np.pi*180*tt))
    elif surf == 'post':
        tt = np.arange(int(SR*0.9))/SR
        add(t0, inten*(0.5*np.exp(-tt*6)*np.sin(2*np.pi*1244*tt)
                       + 0.3*np.exp(-tt*10)*np.sin(2*np.pi*1867*tt)
                       + 0.4*np.exp(-tt*40)*rng.standard_normal(len(tt))))
    elif surf == 'concrete':
        tt = np.arange(int(SR*0.35))/SR
        add(t0, inten*(0.55*np.exp(-tt*25)*rng.standard_normal(len(tt))
                       + 0.4*np.exp(-tt*18)*np.sin(2*np.pi*110*tt)))
    elif surf == 'apron':
        tt = np.arange(int(SR*0.4))/SR
        add(t0, inten*(0.6*np.exp(-tt*14)*np.sin(2*np.pi*82*tt)
                       + 0.25*np.exp(-tt*22)*np.sin(2*np.pi*164*tt)))
    else:  # mat
        tt = np.arange(int(SR*0.4))/SR
        add(t0, inten*(0.65*np.exp(-tt*16)*np.sin(2*np.pi*68*tt)
                       + 0.18*np.exp(-tt*30)*rng.standard_normal(len(tt))))
audio = np.clip(audio, -0.95, 0.95)
with wave.open(OUT+'/audio.wav','w') as w:
    w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
    w.writeframes(struct.pack('<%dh' % len(audio), *(audio*32767).astype(int)))
print('audio done')
