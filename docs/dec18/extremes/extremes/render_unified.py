#!/usr/bin/env python3
import os,sys,json,math,shutil
import numpy as np
from PIL import Image,ImageDraw
H=os.path.expanduser('~'); OUT=H+'/workspace/m-endorphin-extremes-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-tired-dec18'); sys.path.insert(0,H+'/workspace/m-endorphin-bodyupgrade-dec18')
from render_lib import *
from render_lib2 import draw_body2
FR=OUT+'/frames'; shutil.rmtree(FR,ignore_errors=True); os.makedirs(FR)
fi=0; sheet=[]; BG=bg()
def save(img):
    global fi; img.save(f'{FR}/f{fi:05d}.jpg',quality=88); fi+=1
def card(title,lines,dur=3.5,imgpath=None):
    for i in range(int(dur*30)):
        if imgpath:
            img=Image.open(imgpath).convert('RGB'); img.thumbnail((1280,560))
            c=Image.new('RGB',(1280,720),(8,12,24)); c.paste(img,((1280-img.width)//2,150)); img=c
        else: img=Image.new('RGB',(1280,720),(8,12,24))
        dr=ImageDraw.Draw(img); bb=dr.textbbox((0,0),title,font=font(28))
        dr.text(((1280-(bb[2]-bb[0]))/2,30),title,font=font(28),fill=(255,209,102))
        for li,l in enumerate(lines):
            bb=dr.textbbox((0,0),l,font=font(17)); dr.text(((1280-(bb[2]-bb[0]))/2,80+li*30),l,font=font(17),fill=(232,238,255))
        save(img)
def beat(title,lines,PA,PB=None,dist=4.3,ring=True):
    n=len(PA); mid=np.median(PA[:,0,[0,2]],axis=0)
    if PB is not None: mid=np.median(np.concatenate([PA[:,0,[0,2]],PB[:,0,[0,2]]]),axis=0)
    hold0,hold1=10,20; total=hold0+int(math.ceil(n/2))+hold1; thumbs=[]
    for i in range(total):
        sf=min(n-1,max(0,(i-hold0)*2)); img=BG.copy(); dr=ImageDraw.Draw(img)
        cam=Cam([mid[0],mid[1]],1280,720,dist=dist)
        if ring: draw_ring(dr,cam)
        if PB is not None: draw_body(dr,cam,PB[min(sf,len(PB)-1)],SKIN_B,TRUNK_B)
        draw_body(dr,cam,PA[sf],SKIN_A,TRUNK_A)
        dr.rectangle([0,0,1280,118],fill=(8,12,24)); dr.text((24,8),title[:78],font=font(25),fill=(255,209,102))
        for li,l in enumerate(lines[:3]): dr.text((24,44+li*24),str(l)[:118],font=font(15),fill=(232,238,255))
        save(img)
        if i in (hold0,hold0+total//3,hold0+2*total//3,total-1): thumbs.append(img.resize((320,180)))
    row=Image.new('RGB',(1280,205),(10,10,20)); rd=ImageDraw.Draw(row); rd.text((8,3),title[:110],font=font(15),fill=(255,220,120))
    for j,t in enumerate(thumbs): row.paste(t,(j*320,24))
    sheet.append(row); print(title,total,flush=True)

card('YAW DIRECTION COMPUTED · ARENA PHYSICS · TRUE TIRED · BODY UPGRADE',
 ['Foot side of COM decides yaw sign. Opponent follows only when grip/angle/velocity earn it.',
  'Ropes/mat/pads from held 2K values where held, estimates labelled. Tired = no pin.',
  'Labels file-given only: category INFERRED or UNKNOWN, never guessed.'])
# yaw
yd=H+'/workspace/m-endorphin-yawdir-dec18'; yb=json.load(open(yd+'/beats.json')); yz=np.load(yd+'/beats.npz')
for k in ['rocket_foot_right_of_com','rocket_foot_left_of_com','rocket_centred_no_trigger','dropkick_both_feet_slide_catch','german_opponent_follows','german_opponent_no_yaw','directional_throw_left','directional_throw_right']:
    b=[x for x in yb if x['key']==k][0]; beat(b['title'],b['lines'],yz[k+'_atk'].astype(float),yz[k+'_def'].astype(float))
card('ARENA PHYSICS — HELD 2K VALUES + LABELLED ESTIMATES',
 ['Rope heights 0.4531/0.9031/1.3531 m held. Tension/stiffness not held = [EST].',
  'Climbing source-exact. Inputs: no held input map, button map labelled design.'])
ad=H+'/workspace/m-endorphin-arena-dec18'; az=np.load(ad+'/beats.npz')
beat('MIDDLE ROPE CLIMB — Five Star Rope Climb (source slice)',['rope deflection 0.188m full weight / 0.128m shared · rebound if released 1.09 m/s','trigger: climb input at ropes (design map, INPUTS_CLIMBING.md)'],az['middle_rope_climb_a60'].astype(float),dist=4.6)
beat('TOP ROPE / TURNBUCKLE CLIMB — Five Star Rope Climb',['pelvis max 2.02m · perch deflection 0.123m · post deflection 0.4mm (post rigid, rope is spring)'],az['top_rope_turnbuckle_climb_a60'].astype(float),dist=4.8)
beat('IYO SKY ROPE CLIMB 2 (file-given name)',['pelvis 0.59 -> 2.07m · source joint error 0'],az['iyo_rope_climb_a60'].astype(float),dist=4.8)
beat('ROPE LEAN + REBOUND — Drag Lean on Ropes',['lean deflection peak 0.272m · rebound 0.67 m/s · springboard physics-only 0.447m / 1.39 m/s (no guide held)'],az['rope_lean_rebound_springboard_a60'].astype(float),dist=4.6)
beat('MAT DEPRESSION — German Suplex landing',['impact 4.35 m/s · mat depression peak 0.091m vs held travel 0.08m = bottomed, flagged','apron same landing 0.047m, far higher decel'],az['mat_depression_german_a60'].astype(float),az['mat_depression_german_d60'].astype(float))
beat('TURNBUCKLE PAD COMPRESSION',['chest speed 1.6 m/s · pad compression 0.041m of 0.12m [EST], no bottom-out'],az['turnbuckle_pad_compression_a60'].astype(float),dist=4.4)
card('TIRED ONLY WHEN YOU DO NOT PIN',['222 both-down re-audited: TRUE-TIRED 51 · NORMAL-PIN 35 · TIRED-PIN 0 proven · AMBIGUOUS 136',
 'Slapjack + Running Knee 6 + Rolling Pin = normal pin-cover, relabelled. Slapjack = standing front grapple.',
 'Pin input -> pin branch. No pin + low stamina -> tired branch.'])
td=H+'/workspace/m-endorphin-tiredpin-dec18'; tb=json.load(open(td+'/beats.json')); tz=np.load(td+'/beats.npz')
for b in tb:
    if b['key']=='batista_bomb_1': continue  # 10s, in data; keep reel tight, named in audit
    beat(b['title'],b['lines'],tz[b['key']+'_atk'].astype(float),tz[b['key']+'_def'].astype(float))
card('PROCEDURAL BODY UPGRADE — SAME JOINTS, MUSCLE/BONE/ORGAN SHELL',
 ['Joint error 0.0px · silhouette +7.8% · same orange/blue identity'],imgpath=H+'/workspace/m-endorphin-bodyupgrade-dec18/body_old_vs_new.jpg')
card('DAMAGE / EXTREMES SYSTEM PROOF (no gore)',
 ['Bruise/swelling, strained/dislocated/separated wireframe, IK strength caps, extremes off by default'],
 imgpath=H+'/workspace/m-endorphin-bodyupgrade-dec18/damage_states.jpg')
sh=Image.new('RGB',(1280,205*len(sheet)),(0,0,0))
for i,r in enumerate(sheet): sh.paste(r,(0,i*205))
sh.save(OUT+'/contact-sheet.jpg',quality=88); print('frames',fi,'dur',fi/30)
