#!/usr/bin/env python3
"""Permanent facing gate (owner Dec 18 23:58 CST): opponent facing wrong
direction from source must never reach proof again.
Pre-render check, both bodies, frame0 + contact frame:
- face0 angle to opponent <= 90deg each when sep>=0.3m and both standing
  (pelvis_y>0.6), unless beat labelled source_behind with evidence.
- between-facings at frame0 must not collapse to same-direction (<60deg)
  when raw source clips face each other (>120deg).
FAIL raises SystemExit: proof render blocked."""
import numpy as np
JI={'pelvis':0,'chest':1,'head':2,'shL':3,'elL':4,'haL':5,'shR':6,'elR':7,'haR':8,
    'hipL':9,'kneeL':10,'footL':11,'hipR':12,'kneeR':13,'footR':14}
def facing(P,f=0):
    side=P[f,JI['hipL']]-P[f,JI['hipR']]; up=P[f,JI['chest']]-P[f,JI['pelvis']]
    v=np.cross(side,up); v[1]=0; n=np.linalg.norm(v)
    return v/n if n>1e-9 else np.zeros(3)
def _ang(a,b):
    if not np.linalg.norm(a) or not np.linalg.norm(b): return None
    return float(np.degrees(np.arccos(np.clip(np.dot(a,b),-1,1))))
def check_beat(title,A,B,contact=None,source_behind=False,raw_between=None):
    A=np.asarray(A,float); B=np.asarray(B,float)
    to=B[0,0]-A[0,0]; to[1]=0; sep=float(np.linalg.norm(to)); to=to/sep if sep else to
    fa,fd=_ang(facing(A),to),_ang(facing(B),-to)
    between=_ang(facing(A),facing(B))
    standing=min(A[0,0,1],B[0,0,1])>0.6
    fails=[]
    if sep>=0.3 and standing and not source_behind:
        if fa is not None and fa>90: fails.append(f'attacker face0 {fa:.1f}deg >90 (facing away)')
        if fd is not None and fd>90: fails.append(f'opponent face0 {fd:.1f}deg >90 (facing away)')
    if raw_between is not None and raw_between>120 and between is not None and between<60:
        fails.append(f'between-facings collapsed {between:.1f}deg vs raw source {raw_between:.1f}deg')
    res=dict(title=title,sep0=round(sep,3),face0=[None if fa is None else round(fa,1),
             None if fd is None else round(fd,1)],between=None if between is None else round(between,1),
             verdict='FAIL' if fails else 'PASS',fails=fails)
    print('FACING GATE',res['verdict'],title,'face0',res['face0'],'between',res['between'],fails or '')
    if fails: raise SystemExit(f'FACING GATE FAIL — render blocked: {title}: {fails}')
    return res
