#!/usr/bin/env python3
"""Per-entry facing rebuild (owner Dec 18 23:58 CST).
Every paired entry (1,450) scored under every file-given placement
formulation on facing (both bodies vs raw source) + contact (named pair)
+ sell trajectory direction vs source. Recorded kept if it passes all
three (correct untouched); else best passing formulation; else
quarantined with exact failing criteria. No blanket switch, no guessed
labels, poses never edited (rigid placement only)."""
import os,sys,math,json,collections
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~'); OUT=H+'/workspace/m-endorphin-facing-rebuild-dec19'
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18')
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
import triage as T, audit843
audit843.EC=H+'/workspace/m-endorphin-moreperfect-dec18/exactcache/'
JI=audit843.JI; JOINTS=audit843.JOINTS

def face(P,f=0):
    side=P[f,JI['hipL']]-P[f,JI['hipR']]; up=P[f,JI['chest']]-P[f,JI['pelvis']]
    v=np.cross(side,up); v[1]=0; n=np.linalg.norm(v)
    return v/n if n>1e-9 else np.zeros(3)
def ang(a,b):
    na,nb=np.linalg.norm(a),np.linalg.norm(b)
    if not na or not nb: return None
    return float(np.degrees(np.arccos(np.clip(np.dot(a,b)/(na*nb),-1,1))))
def r1(x): return None if x is None else round(float(x),1)
def r3(x): return round(float(x),3)

def formulations(CA,CB,opp_a,yaw_a,opp_d,yaw_d):
    F={'raw_exact_overlay':(CA,CB)}
    if opp_a is not None:
        F['jopp_def_at_atk']=(CA,T.place(CB,(opp_a,yaw_a)))
        F['jopp_def_translation_only']=(CA,T.place(CB,(opp_a,0.0)))
        F['exactvec_def_translation']=(CA,CB+np.array([opp_a[2],0,-opp_a[0]]))
    if opp_d is not None:
        F['jopp_atk_at_def']=(T.place(CA,(opp_d,yaw_d)),CB)
        F['jopp_atk_translation_only']=(T.place(CA,(opp_d,0.0)),CB)
        F['exactvec_atk_translation']=(CA+np.array([opp_d[2],0,-opp_d[0]]),CB)
    return F

def signed_ang(a,b):
    return float(np.degrees(np.arctan2(a[2]*b[0]-a[0]*b[2],np.dot(a,b))))
def rot_y(v,deg):
    t=math.radians(deg); c,s=math.cos(t),math.sin(t)
    return np.array([c*v[0]+s*v[2],0,-s*v[0]+c*v[2]])
def metrics(A,B,raw_between,raw_atk_face,raw_def_face,raw_CB):
    n=len(A)
    to=B[0,0]-A[0,0]; to[1]=0; sep=float(np.linalg.norm(to)); tou=to/sep if sep>1e-9 else to
    fa,fd=face(A),face(B)
    face0=[ang(fa,tou),ang(fd,-tou)]; between=ang(fa,fd)
    d=np.linalg.norm(A[:,:,None,:]-B[:,None,:,:],axis=3)
    cl=d.min(axis=(1,2)); cf=int(np.argmin(cl))
    ii,jj=np.unravel_index(np.argmin(d[cf]),d[cf].shape)
    psep=np.linalg.norm(A[:,0]-B[:,0],axis=1)
    # sell trajectory: defender pelvis contact frame -> +90f (or end),
    # same frame window in raw defender clip. Expected world direction:
    # raw sell rotated by (intended defender facing - raw defender facing),
    # intended = attacker world facing rotated by signed raw between.
    # Anchored to attacker + raw source, independent of defender placement:
    # a flipped defender sells opposite to source and fails.
    e=min(n-1,cf+90)
    sell=B[e,0]-B[cf,0]; sell=sell.copy(); sell[1]=0; sell_mag=float(np.linalg.norm(sell))
    raw_sell=raw_CB[e,0]-raw_CB[cf,0]; raw_sell=raw_sell.copy(); raw_sell[1]=0
    traj_ang=None
    if sell_mag>=0.2 and np.linalg.norm(raw_sell)>=0.2 and np.linalg.norm(fa)>0:
        intended_def=rot_y(fa,signed_ang(raw_atk_face,raw_def_face))
        delta=signed_ang(raw_def_face,intended_def)
        traj_ang=ang(sell,rot_y(raw_sell,delta))
    return dict(sep0_xz=r3(sep),face0=[r1(face0[0]),r1(face0[1])],
        between=r1(between),between_dev=r1(None if between is None or raw_between is None
            else abs(between-raw_between)),
        pelvis_y0=[round(float(A[0,0,1]),2),round(float(B[0,0,1]),2)],
        contact_min=r3(cl.min()),contact_frame=cf,
        contact_pair=f"{JOINTS[ii]}->{JOINTS[jj]}",
        contact_median=r3(np.median(cl)),
        pelvis_sep_min=r3(psep.min()),frames_pelvis_lt010=int((psep<0.10).sum()),
        sell_mag=r3(sell_mag),traj_ang=r1(traj_ang))

def judge(m,raw_between):
    """Pass/fail per criterion. Facing vs raw source: between-facings must
    match raw source (dev<=45); when raw clips face each other (>120) and
    both standing sep>=0.3, both face0<=90 (landed FACING_GATE). Raw
    between<=120 is file evidence of source side/behind setup."""
    fails=[]
    standing=m['sep0_xz']>=0.3 and min(m['pelvis_y0'])>0.6
    if m['between_dev'] is not None and m['between_dev']>45: fails.append('facing_between_dev')
    if standing and raw_between is not None and raw_between>120:
        if m['face0'][0] is not None and m['face0'][0]>90: fails.append('facing_atk_away')
        if m['face0'][1] is not None and m['face0'][1]>90: fails.append('facing_def_away')
    if m['sep0_xz']<0.05: fails.append('coincident_start')
    if m['contact_min']>0.35: fails.append('no_contact')
    if m['pelvis_sep_min']<0.10 and m['frames_pelvis_lt010']>=12: fails.append('pelvis_sustained')
    if m['traj_ang'] is not None and m['traj_ang']>60: fails.append('trajectory_reversed')
    return fails

def score(m):
    return (m['contact_min']*2 + (m['between_dev'] or 0)/180.0
            + (m['traj_ang'] or 0)/180.0 + max(0.0,0.3-m['sep0_xz']))

def one(r):
    try:
        sc=r['source_clips']
        CA=audit843.exact_poses(sc['a']); CB=audit843.exact_poses(sc['d'])
        n=min(len(CA),len(CB)); CA,CB=CA[:n],CB[:n]
        opp_a,yaw_a,src_a=T.opp_of(sc['a']); opp_d,yaw_d,src_d=T.opp_of(sc['d'])
        raw_between=ang(face(CA),face(CB))
        F=formulations(CA,CB,opp_a,yaw_a,opp_d,yaw_d)
        forms={}
        for name,(A,B) in F.items():
            m=metrics(A,B,raw_between,face(CA),face(CB),CB)
            m['fails']=judge(m,raw_between); m['score']=round(score(m),4)
            forms[name]=m
        rec=r['recorded_formulation']
        if rec not in forms: rec='raw_exact_overlay'
        passing=[k for k,v in forms.items() if not v['fails']]
        if rec in passing:
            chosen,verdict=rec,'PASS_RECORDED_UNTOUCHED'
        elif passing:
            chosen=min(passing,key=lambda k:forms[k]['score']); verdict='PASS_REBUILT'
        else:
            chosen=min(forms,key=lambda k:(len(forms[k]['fails']),forms[k]['score']))
            verdict='QUARANTINED'
        return dict(key=r['key'],name=r['name'],mode=r['mode'],source_clips=sc,
            recorded_formulation=rec,raw_between=r1(raw_between),
            opp_a=src_a,opp_d=src_d,forms=forms,chosen=chosen,verdict=verdict,
            recorded_fails=forms[rec]['fails'],chosen_fails=forms[chosen]['fails'])
    except Exception as e:
        return dict(key=r['key'],name=r['name'],error=repr(e)[:200])

if __name__=='__main__':
    sa=json.load(open(H+'/workspace/m-endorphin-setup-audit-dec18/setup_audit.json'))
    rows=sa['entries']; print('paired',len(rows),flush=True)
    with mp.Pool(6) as p: out=p.map(one,rows,chunksize=8)
    json.dump(out,open(OUT+'/rebuild_results.json','w'),indent=1)
    ok=[r for r in out if 'error' not in r]; err=[r for r in out if 'error' in r]
    print('ok',len(ok),'err',len(err),err[:3])
    print('verdict',collections.Counter(r['verdict'] for r in ok))
    print('recorded pass',sum(not r['recorded_fails'] for r in ok),
          'recorded fail',sum(bool(r['recorded_fails']) for r in ok))
    print('recorded fail reasons',collections.Counter(f for r in ok for f in r['recorded_fails']))
    print('chosen formulation',collections.Counter(r['chosen'] for r in ok))
    print('rebuilt from->to',collections.Counter((r['recorded_formulation'],r['chosen'])
          for r in ok if r['verdict']=='PASS_REBUILT'))
    q=[r for r in ok if r['verdict']=='QUARANTINED']
    print('quarantined',len(q),'best-form fails',collections.Counter(f for r in q for f in r['chosen_fails']))
    print('quarantine combos',collections.Counter(tuple(sorted(r['chosen_fails'])) for r in q).most_common())
    # the 306
    st=[r for r in ok if r['forms'][r['recorded_formulation']]['sep0_xz']>=0.3
        and min(r['forms'][r['recorded_formulation']]['pelvis_y0'])>0.6
        and (r['forms'][r['recorded_formulation']]['face0'][1] or 0)>90]
    print('306-set size',len(st),'verdicts',collections.Counter(r['verdict'] for r in st))
    print('306 raw_between<=120 (source side/behind evidence)',
          sum(1 for r in st if (r['raw_between'] or 0)<=120),
          '>120',sum(1 for r in st if (r['raw_between'] or 0)>120))
    print('306 recorded fails',collections.Counter(f for r in st for f in r['recorded_fails']))
    for r in ok:
        if 'Dropkick 11' in r['name']:
            print('DROP KICK',r['key'],r['verdict'],'rec',r['recorded_formulation'],
                  r['recorded_fails'],'chosen',r['chosen'],'raw_between',r['raw_between'])
            for k,v in r['forms'].items():
                print(' ',k,'face0',v['face0'],'between',v['between'],'dev',v['between_dev'],
                      'contact',v['contact_min'],v['contact_pair'],'traj',v['traj_ang'],v['fails'])
