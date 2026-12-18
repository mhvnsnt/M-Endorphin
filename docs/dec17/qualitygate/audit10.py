#!/usr/bin/env python3
"""Frame-by-frame defect audit of the 10 full-animation guides (data level).
Every defect class measured per move with timestamps. Guide dt = 1/15 s
(decimated from 60 fps source) — itself defect D0."""
import json, math, os
J=['pelvis','chest','head','shL','elL','haL','shR','elR','haR','hipL','kneeL','footL','hipR','kneeR','footR']
SEGS=[('pelvis','chest'),('chest','head'),('shL','shR'),('shL','elL'),('elL','haL'),('shR','elR'),('elR','haR'),('hipL','kneeL'),('kneeL','footL'),('hipR','kneeR'),('kneeR','footR'),('hipL','hipR')]
RAD={('pelvis','chest'):.20,('chest','head'):.11,('shL','shR'):.11,('shL','elL'):.085,('elL','haL'):.07,('shR','elR'):.085,('elR','haR'):.07,('hipL','kneeL'):.13,('kneeL','footL'):.10,('hipR','kneeR'):.13,('kneeR','footR'):.10,('hipL','hipR'):.14}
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

s=open(os.path.expanduser('~/workspace/m-endorphin-fullanim-dec17/guides_fullanim.js')).read()
REG=json.loads(s[s.index('={')+1:s.rindex('}')+1])
out={}
for key,g in REG.items():
    fr=g['frames']; dt=fr[1]['t']-fr[0]['t']
    D=[]
    def add(cls,sev,t,detail): D.append(dict(cls=cls,sev=sev,t=round(t,2),detail=detail))
    # reference bone lengths = median
    ref={}
    for who in 'ad':
        for a,b in SEGS:
            ls=sorted(ln(sub(f[who][a],f[who][b])) for f in fr)
            ref[(who,a,b)]=ls[len(ls)//2]
    prev_face={}; prev_pos={}
    foot_hist={w:{f:[] for f in('footL','footR')} for w in 'ad'}
    for i,f in enumerate(fr):
        t=f['t']
        for who in 'ad':
            p=f[who]
            # bone stretch/compression
            for a,b in SEGS:
                L=ln(sub(p[a],p[b])); r=ref[(who,a,b)]
                if r>0.05 and (L/r>1.18 or L/r<0.82):
                    add('bone-stretch','major' if L/r>1.35 or L/r<0.65 else 'minor',t,f"{who} {a}-{b} {L:.2f}m vs ref {r:.2f} ({L/r:.2f}x)")
            # joint below floor
            for j in J:
                if p[j][1]<-0.02: add('below-floor','major' if p[j][1]<-0.10 else 'minor',t,f"{who} {j} y={p[j][1]:.2f}")
            # foot float while pelvis standing (both feet high, pelvis high, slow)
            if p['pelvis'][1]>0.75 and min(p['footL'][1],p['footR'][1])>0.18:
                add('foot-float','minor',t,f"{who} pelvis {p['pelvis'][1]:.2f} lowest foot {min(p['footL'][1],p['footR'][1]):.2f}")
            # facing flip / head twist
            side=sub(p['hipL'],p['hipR']); up=sub(p['chest'],p['pelvis'])
            face=[side[1]*up[2]-side[2]*up[1],side[2]*up[0]-side[0]*up[2],side[0]*up[1]-side[1]*up[0]]
            if ln(face)>1e-6:
                if who in prev_face:
                    ang=angle(face,prev_face[who])
                    if ang>55: add('facing-snap','major',t,f"{who} facing rotated {ang:.0f}deg in {dt:.3f}s")
                    elif ang>35: add('facing-snap','minor',t,f"{who} facing rotated {ang:.0f}deg in {dt:.3f}s")
                prev_face[who]=face
            # head vs chest twist: head offset direction vs facing
            hd=sub(p['head'],p['chest'])
            if ln(hd)>0.1 and ln(face)>1e-6:
                tw=angle(hd,up)
                if tw>75: add('head-twist','minor',t,f"{who} head-chest axis {tw:.0f}deg off spine")
            # speed spikes / root jumps
            if who in prev_pos:
                for j in J:
                    v=ln(sub(p[j],prev_pos[who][j]))/dt
                    if v>14: add('speed-spike','major' if v>20 else 'minor',t,f"{who} {j} {v:.1f} m/s")
                rv=ln(sub(p['pelvis'],prev_pos[who]['pelvis']))/dt
                if rv>6: add('root-jump','major',t,f"{who} pelvis {rv:.1f} m/s")
            prev_pos[who]={j:list(p[j]) for j in J}
            for ft in ('footL','footR'): foot_hist[who][ft].append((t,p[ft][1],p[ft][0],p[ft][2]))
            # self interpenetration: hand/foot inside own torso capsule
            for j in ('haL','haR','footL','footR','kneeL','kneeR'):
                d=closest(p['pelvis'],p['chest'],p[j],p[j])
                if d<0.10: add('self-penetration','minor',t,f"{who} {j} {d:.2f}m from own torso axis")
        # cross-body interpenetration (capsule overlap beyond contact)
        worst=0; wp=None
        for a,b in SEGS:
            for c,d in SEGS:
                dist=closest(f['a'][a],f['a'][b],f['d'][c],f['d'][d])
                pen=(RAD[(a,b)]+RAD[(c,d)])-dist
                if pen>worst: worst,wp=pen,(a,b,c,d)
        if worst>0.16: add('body-penetration','major' if worst>0.24 else 'minor',t,f"capsule overlap {worst:.2f}m {wp}")
        # contact gap during grapple phase (pelvis close but no joint contact)
    # foot slide: foot near floor moving horizontally fast while pelvis standing
    for who in 'ad':
        for ft,h in foot_hist[who].items():
            for (t0,y0,x0,z0),(t1,y1,x1,z1) in zip(h,h[1:]):
                if y0<0.09 and y1<0.09:
                    v=math.hypot(x1-x0,z1-z0)/max(dt,1e-6)
                    if v>1.6: add('foot-slide','minor',t1,f"{who} {ft} {v:.1f} m/s on floor")
    # end pose settled?
    last,prev=fr[-1],fr[-2]
    ev=max(ln(sub(last[w][j],prev[w][j]))/dt for w in 'ad' for j in J)
    if ev>1.5: add('end-unsettled','minor',fr[-1]['t'],f"end joint vel {ev:.1f} m/s")
    # start pose: both standing?
    for who in 'ad':
        if fr[0][who]['pelvis'][1]<0.7: add('start-not-standing','minor',0,f"{who} pelvis {fr[0][who]['pelvis'][1]:.2f}")
    # dedupe consecutive same class+detail-prefix, keep first, count
    dd={}
    for d in D:
        k=(d['cls'],d['detail'].split(' ')[0],d['detail'].split(' ')[1] if len(d['detail'].split(' '))>1 else '')
        if k in dd: dd[k]['count']+=1; dd[k]['t_end']=d['t']
        else: dd[k]=dict(d,count=1,t_end=d['t'])
    out[g['name']]=dict(key=key,guide_frames=len(fr),dt=round(dt,4),dur=fr[-1]['t'],
                        defects=sorted(dd.values(),key=lambda x:(x['sev']!='major',x['t'])))
    print(g['name'],'frames',len(fr),'defect-groups',len(dd),
          'major',sum(1 for d in dd.values() if d['sev']=='major'))
json.dump(out,open('audit10.json','w'),indent=1)
for name,v in out.items():
    print('\n==',name)
    for d in v['defects'][:14]:
        print(f"  [{d['sev']}] {d['cls']} t={d['t']}..{d['t_end']} x{d['count']} {d['detail']}")
