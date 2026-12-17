#!/usr/bin/env python3
"""Facing-continuity / foot-plant / different-landings audit over the
demo render audit.json. Numbers quoted in the proof report come from here."""
import json, math, os, sys
path = sys.argv[1] if len(sys.argv) > 1 else '/tmp/demo-real-frames/audit.json'
d = json.load(open(path)); rows, beats = d['rows'], d['beats']
def angdiff(a, b):
    x = a-b
    while x > math.pi: x -= 2*math.pi
    while x < -math.pi: x += 2*math.pi
    return abs(math.degrees(x))
print('frames audited', len(rows))
for b in beats:
    if 'label' not in b: continue
    rs = [r for r in rows if r['beat'] == b['i']]
    def fstep(rs, k):
        out=[]
        for i in range(1,len(rs)):
            x,y=rs[i-1][k],rs[i][k]
            if x and y:
                d=max(-1,min(1,sum(x[j]*y[j] for j in range(3))))
                out.append(math.degrees(math.acos(d)))
        return out
    dA = fstep(rs,'faceA'); dB = fstep(rs,'faceB')
    # foot skate: horizontal foot speed while foot low (<0.12 m), play phase
    skate = []
    for i in range(1, len(rs)):
        if rs[i]['u'] == 0: continue
        for fk in ('atkFootL','atkFootR','defFootL','defFootR'):
            a, c = rs[i-1][fk], rs[i][fk]
            if a and c and c[1] < .12:
                skate.append(math.hypot(c[0]-a[0], c[2]-a[2])*30)
    skate.sort()
    med = skate[len(skate)//2] if skate else 0
    p90 = skate[int(len(skate)*.9)] if skate else 0
    print(f"beat {b['i']} {b['label']} | {b['name']} {b['move_id']} | "
          f"frames {len(rs)} | maxFaceStep3D atk {max(dA):.1f}° def {max(dB):.1f}° | "
          f"faceSteps>15° atk {sum(1 for x in dA if x>15)} def {sum(1 for x in dB if x>15)} | "
          f"contactJ {b.get('contactJ')} | defDisp {b.get('defDisp')}m defEnd {b.get('defEnd')} atkEnd {b.get('atkEnd')} | "
          f"offMax atk {max(r['offA'] for r in rs):.2f}m def {max(r['offB'] for r in rs):.2f}m | "
          f"lowFootSpeed med {med:.2f} p90 {p90:.2f} m/s (n={len(skate)})")
def allsteps(k):
    out=[]
    for i in range(1,len(rows)):
        if rows[i]['beat']!=rows[i-1]['beat']: continue
        x,y=rows[i-1][k],rows[i][k]
        if x and y:
            d=max(-1,min(1,sum(x[j]*y[j] for j in range(3))))
            out.append(math.degrees(math.acos(d)))
    return out
allA, allB = allsteps('faceA'), allsteps('faceB')
for name, arr in (('attacker', allA), ('defender', allB)):
    print(f"{name} facing: {len(arr)} frame steps, median {sorted(arr)[len(arr)//2]:.2f}°, "
          f"p99 {sorted(arr)[int(len(arr)*.99)]:.1f}°, max {max(arr):.1f}°, "
          f"steps>15° {sum(1 for x in arr if x>15)}, steps>30° {sum(1 for x in arr if x>30)}")
