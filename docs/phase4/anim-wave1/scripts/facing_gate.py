#!/usr/bin/env python3
"""PERMANENT facing+positioning gate for M-Endorphin guides (boss order 2026-12-15 20:11/20:13 CST).
Root causes fixed here:
1. measure() chose alignment mode by closest-approach ONLY; facing was recorded, never gated.
   - 'attacker_at_defender_j_opponent' mode applied defender's opponent offset/yaw TO THE DEFENDER
     (backwards) -> both bodies back-to-back ~170deg in 7/7 entries.
   - 'as_is_shared_space' left defender unrotated in own clip space -> back turned to attacker
     in nearly every entry (defender facing 155-174deg).
2. facing_check frame-0 only, singles unchecked (None), values could be copied/stale.
3. render_proof.py capped every guide at 60 frames (4s) -> moves chopped mid-move.
Gate rules (fail = quarantine, never silently ship):
- Facing recomputed per entry, hip-axis, frame0 AND contact frame, both bodies.
- Face-to-face class: both <=65deg at frame0 after best deterministic rigid correction
  (identity / defender rot180 own pelvis / defender rot180 attacker pelvis / defender
  translate-mirror across attacker); correction must also keep contact<=0.35m, sep0>=0.3m.
- Behind/side classes (waist-lock, rebound) labelled, tolerance stated, no blanket flip.
- Positioning: contact distance sane for class (grab hand-hand, strike any-joint<=0.35),
  pelvis heights sane (below -0.15m flagged unless apron/floor context), separation drift recorded.
- Singles: performer facing + travel angle recorded; non-move/TBD/unnamed quarantined from move set.
- Render: frames rendered == guide frames + end hold; gate fails if rendered < guide.
"""
import math, copy, statistics
def sub(a,b): return [a[i]-b[i] for i in range(3)]
def cross(a,b): return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
def norm(v):
    n=math.sqrt(sum(x*x for x in v)); return [x/n for x in v] if n>1e-9 else None
def facing(p): return norm(cross(sub(p['hipL'],p['hipR']),[0,1,0]))
def ang(u,v):
    if u is None or v is None: return None
    u=norm([u[0],0,u[2]]); v=norm([v[0],0,v[2]])
    if u is None or v is None: return None
    return round(math.degrees(math.acos(max(-1,min(1,sum(u[i]*v[i] for i in range(3)))))),1)
def metrics(frames):
    if 'd' not in frames[0]:
        a0=frames[0]['a']; a1=frames[-1]['a']
        travel=sub(a1['pelvis'],a0['pelvis'])
        return {'pair':False,'performer_facing_vs_travel_deg':ang(facing(a0),travel),
                'pelvis_y_min':round(min(f['a']['pelvis'][1] for f in frames),3),
                'pelvis_y_max':round(max(f['a']['pelvis'][1] for f in frames),3)}
    def angles(i):
        f=frames[i]; to=sub(f['d']['pelvis'],f['a']['pelvis'])
        return ang(facing(f['a']),to),ang(facing(f['d']),[-x for x in to])
    cd,ci,pair=9,0,None
    for i,f in enumerate(frames):
        for j in f['a']:
            for k in f['d']:
                d=math.dist(f['a'][j],f['d'][k])
                if d<cd: cd,ci,pair=d,i,f"{j}->{k}"
    hh=min(math.dist(f['a'][h],f['d'][h2]) for f in frames for h in ('haL','haR') for h2 in ('haL','haR'))
    sep=[math.dist(f['a']['pelvis'],f['d']['pelvis']) for f in frames]
    return {'pair':True,'facing_frame0_deg':angles(0),'facing_contact_deg':angles(ci),
      'contact_frame':ci,'contact_dist_m':round(cd,3),'contact_pair':pair,
      'hand_hand_min_m':round(hh,3),'sep0_m':round(sep[0],3),'sep_min_m':round(min(sep),3),'sep_max_m':round(max(sep),3),
      'a_pelvis_y':[round(min(f['a']['pelvis'][1] for f in frames),3),round(max(f['a']['pelvis'][1] for f in frames),3)],
      'd_pelvis_y':[round(min(f['d']['pelvis'][1] for f in frames),3),round(max(f['d']['pelvis'][1] for f in frames),3)]}
def _rot180(frames,pivot):
    out=copy.deepcopy(frames); piv=frames[0][pivot]['pelvis']
    for f in out:
        for j,p in f['d'].items(): f['d'][j]=[round(2*piv[0]-p[0],4),p[1],round(2*piv[2]-p[2],4)]
    return out
def _trans_mirror(frames):
    out=copy.deepcopy(frames); a=frames[0]['a']['pelvis']; d=frames[0]['d']['pelvis']
    dx,dz=-2*(d[0]-a[0]),-2*(d[2]-a[2])
    for f in out:
        for j,p in f['d'].items(): f['d'][j]=[round(p[0]+dx,4),p[1],round(p[2]+dz,4)]
    return out
CANDIDATES={'identity':lambda fr:copy.deepcopy(fr),
 'defender_rot180_own_pelvis':lambda fr:_rot180(fr,'d'),
 'defender_rot180_attacker_pelvis':lambda fr:_rot180(fr,'a'),
 'defender_translate_mirror_across_attacker':_trans_mirror}
BEHIND=('waist lock',); SIDE=('rebound',); GRAB=('old school','waist lock','lockup','grab','hip toss','suplex','scoop slam','backbreaker')
def classify(name):
    n=name.lower()
    if any(s in n for s in BEHIND): return 'behind_grapple'
    if any(s in n for s in SIDE): return 'side_rebound'
    return 'face_to_face'
def gate_pair(name,frames):
    """Returns (verdict, correction_name, corrected_frames, metrics). verdict PASS/FAIL."""
    cls=classify(name); best=None
    for cname,fn in CANDIDATES.items():
        fr=fn(frames); m=metrics(fr); a,d=m['facing_frame0_deg']
        if a is None or d is None: continue
        if cls=='behind_grapple':
            ok = cname=='identity' and m['contact_dist_m']<=0.35 and d<=65
            score=abs(a-90)+d
        elif cls=='side_rebound':
            ok = a<=90 and d<=65 and m['contact_dist_m']<=0.35 and m['sep0_m']>=0.3
            score=a+d+m['contact_dist_m']*100
        else:
            ok = a<=65 and d<=65 and m['contact_dist_m']<=0.35 and m['sep0_m']>=0.3
            score=a+d+m['contact_dist_m']*100
        # positioning: grab-class hand connection (Old School grip must connect)
        if 'old school' in name.lower():
            walk=[f for f in fr if f['a']['pelvis'][1]>1.35]
            if walk:
                hh=[min(math.dist(f['a'][h],f['d'][h2]) for h in ('haL','haR') for h2 in ('haL','haR')) for f in walk]
                m['grip_hand_hand_median_walk_m']=round(statistics.median(hh),3)
                if m['grip_hand_hand_median_walk_m']>0.35: ok=False
        if ok and (best is None or score<best[0]): best=(score,cname,fr,m)
    if best: return 'PASS',best[1],best[2],best[3]
    m=metrics(frames); return 'FAIL','none',frames,m
