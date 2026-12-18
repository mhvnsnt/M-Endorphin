#!/usr/bin/env python3
"""PERMANENT QUALITY GATE — M-Endorphin animation proof.
A move is shown ONLY if it passes every FAIL check. Thresholds are the
standard never to regress under (owner Dec 17 18:07 CST).
Usage: quality_gate.py [guides.js] [keys.json]  -> gate_results.json
"""
import json, math, os, sys
J=['pelvis','chest','head','shL','elL','haL','shR','elR','haR','hipL','kneeL','footL','hipR','kneeR','footR']
SEGS=[('pelvis','chest'),('chest','head'),('shL','shR'),('shL','elL'),('elL','haL'),('shR','elR'),('elR','haR'),('hipL','kneeL'),('kneeL','footL'),('hipR','kneeR'),('kneeR','footR'),('hipL','hipR')]
# Rendered capsule radii AFTER Dec17 quality fix (thinner, human proportion)
RAD={('pelvis','chest'):.155,('chest','head'):.075,('shL','shR'):.09,('shL','elL'):.065,('elL','haL'):.052,('shR','elR'):.065,('elR','haR'):.052,('hipL','kneeL'):.105,('kneeL','footL'):.08,('hipR','kneeR'):.105,('kneeR','footR'):.08,('hipL','hipR'):.11}
GATE={
 # check: (fail_threshold, description)
 'bone_stretch_ratio': (1.35,'any bone >1.35x or <0.65x its median length = FAIL'),
 'below_floor_m': (-0.10,'any joint below -0.10m = FAIL'),
 'facing_snap_deg_per_frame': (55,'facing rotates >55deg in one guide frame = FAIL'),
 'joint_speed_mps': (20,'any joint >20 m/s = FAIL (splice/spike)'),
 'root_speed_mps': (9,'pelvis >9 m/s = FAIL (root jump)'),
 'body_penetration_m': (0.24,'capsule overlap >0.24m at rendered radii = FAIL'),
 'end_joint_vel_mps': (3.0,'end pose joint vel >3 m/s = FAIL (unsettled/cut)'),
 'contact_min_m': (0.35,'closest joint contact >0.35m = FAIL (never connects)'),
 'guide_dt_s': (0.034,'guide sample interval >1/30s = FAIL for NEW guides (15Hz legacy flagged WARN)'),
}
sub=lambda a,b:[a[i]-b[i] for i in range(3)]
ln=lambda a:math.hypot(*a)
def closest(p1,q1,p2,q2):
    d1,d2,r=sub(q1,p1),sub(q2,p2),sub(p1,p2)
    dot=lambda a,b:sum(a[i]*b[i] for i in range(3))
    a,e,f=dot(d1,d1),dot(d2,d2),dot(d2,r)
    if a<=1e-9 and e<=1e-9: s=t=0
    elif a<=1e-9: s,t=0,max(0,min(1,f/e))
    else:
        c=dot(d1,r)
        if e<=1e-9: t,s=0,max(0,min(1,-c/a))
        else:
            b=dot(d1,d2); dn=a*e-b*b
            s=max(0,min(1,(b*f-c*e)/dn)) if dn>1e-9 else 0
            t=(b*s+f)/e
            if t<0: t,s=0,max(0,min(1,-c/a))
            elif t>1: t,s=1,max(0,min(1,(b-c)/a))
    return ln(sub([p1[i]+d1[i]*s for i in range(3)],[p2[i]+d2[i]*t for i in range(3)]))
def angle(a,b):
    d=sum(a[i]*b[i] for i in range(3))/(ln(a)*ln(b)+1e-9)
    return math.degrees(math.acos(max(-1,min(1,d))))

def check(g):
    fr=g['frames']; dt=fr[1]['t']-fr[0]['t'] if len(fr)>1 else 0
    fails=[]; warns=[]
    ref={}
    for who in 'ad':
        if not fr[0].get(who): continue
        for a,b in SEGS:
            ls=sorted(ln(sub(f[who][a],f[who][b])) for f in fr if f.get(who))
            ref[(who,a,b)]=ls[len(ls)//2]
    prev_face={}; prev_pos={}; contact_min=9; max_pen=0
    m=dict(bone=0,floor=0,snap=0,speed=0,root=0,pen=0)
    for i,f in enumerate(fr):
        for who in 'ad':
            if not f.get(who): continue
            p=f[who]
            for a,b in SEGS:
                L=ln(sub(p[a],p[b])); r=ref[(who,a,b)]
                if r>0.05: m['bone']=max(m['bone'],L/r, r/max(L,1e-6) if L/r<1 else 0)
            m['floor']=min(m['floor'],min(p[j][1] for j in J))
            side=sub(p['hipL'],p['hipR']); up=sub(p['chest'],p['pelvis'])
            face=[side[1]*up[2]-side[2]*up[1],side[2]*up[0]-side[0]*up[2],side[0]*up[1]-side[1]*up[0]]
            if ln(face)>1e-6:
                if who in prev_face: m['snap']=max(m['snap'],angle(face,prev_face[who]))
                prev_face[who]=face
            if who in prev_pos and dt>0:
                for j in J: m['speed']=max(m['speed'],ln(sub(p[j],prev_pos[who][j]))/dt)
                m['root']=max(m['root'],ln(sub(p['pelvis'],prev_pos[who]['pelvis']))/dt)
            prev_pos[who]={j:list(p[j]) for j in J}
        if f.get('a') and f.get('d'):
            for a,b in SEGS:
                for c,d in SEGS:
                    dist=closest(f['a'][a],f['a'][b],f['d'][c],f['d'][d])
                    contact_min=min(contact_min,dist)
                    max_pen=max(max_pen,(RAD[(a,b)]+RAD[(c,d)])-dist)
    m['pen']=max_pen
    last,prev=fr[-1],fr[-2]
    ev=max(ln(sub(last[w][j],prev[w][j]))/dt for w in 'ad' if last.get(w) for j in J) if dt else 0
    if m['bone']>1.35: fails.append(f"bone-stretch {m['bone']:.2f}x")
    if m['floor']<-0.10: fails.append(f"below-floor {m['floor']:.2f}m")
    if m['snap']>55: fails.append(f"facing-snap {m['snap']:.0f}deg")
    if m['speed']>20: fails.append(f"joint-speed {m['speed']:.1f}m/s")
    if m['root']>9: fails.append(f"root-jump {m['root']:.1f}m/s")
    if m['pen']>0.24: fails.append(f"body-penetration {m['pen']:.2f}m")
    if ev>3.0: fails.append(f"end-unsettled {ev:.1f}m/s")
    if contact_min>0.35: fails.append(f"no-contact min {contact_min:.2f}m")
    if dt>0.034: warns.append(f"legacy 15Hz guide dt={dt:.3f}s (new guides must be >=30Hz)")
    if m['pen']>0.16: warns.append(f"penetration {m['pen']:.2f}m")
    if m['floor']<-0.02: warns.append(f"floor dip {m['floor']:.2f}m")
    return dict(pass_=not fails,fails=fails,warns=warns,
                metrics=dict(bone=round(m['bone'],2),floor=round(m['floor'],3),
                snap=round(m['snap'],1),speed=round(m['speed'],1),root=round(m['root'],1),
                pen=round(m['pen'],3),end_vel=round(ev,2),contact_min=round(contact_min,3),dt=round(dt,4)))

if __name__=='__main__':
    path=sys.argv[1] if len(sys.argv)>1 else os.path.expanduser('~/workspace/m-endorphin-fullanim-dec17/guides_fullanim.js')
    s=open(path).read(); REG=json.loads(s[s.index('={')+1:s.rindex('}')+1])
    keys=json.load(open(sys.argv[2])) if len(sys.argv)>2 else list(REG)
    res={}
    for k in keys:
        if k not in REG: res[k]=dict(pass_=False,fails=['missing guide'],warns=[]); continue
        res[k]=dict(name=REG[k].get('name'),**check(REG[k]))
    npass=sum(1 for v in res.values() if v['pass_'])
    from collections import Counter
    fc=Counter(f.split(' ')[0] for v in res.values() for f in v['fails'])
    print(f"GATE {npass}/{len(res)} pass; fails by class: {dict(fc)}")
    for k,v in res.items():
        if not v['pass_']: print(' FAIL',v.get('name'),v['fails'])
    json.dump(res,open('gate_results.json','w'),indent=1)
