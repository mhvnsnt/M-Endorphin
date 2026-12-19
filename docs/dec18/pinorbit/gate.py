#!/usr/bin/env python3
"""DOWN-ORBIT GATE (Dec 18): fall-onto-pin / stay-down class.
Class: paired registry entries ending attacker-down + defender-down
(pelvis_y_end<0.45 both), plus SCM2 192f stay-down pin (not in registry).
Placement formulations are source-data only, chosen per move (no blanket):
 raw as-is / triage J_Opponent yaw placement / J_Opponent-or-anim_origin
 translate-only (defender clip already carries facing in its root track;
 SCM2 192f/182f proof: yaw placement contact 0.139/0.488 + end sep
 1.069/2.368 vs translate-only contact 0.075/0.126 + pin end sep 0.398).
Formulation picked by gate score; a formulation with no source vector
is never invented. FAIL = not proof-shown.
Thresholds: sep0>=0.30 if both start up (overlap = dropped placement);
sep_end<=1.15 (down attacker near defender; leg-drop beside ~0.93 passes, SCM raw apart 1.265 fails);
contact_min<=0.35; contact_down_med<=0.45 (sustained down-phase contact);
orbit_down>90deg in FINAL down stretch FAILS only without pin arrival (sep_end>0.85 or contact_down_med>0.30); orbit ending in pin contact = source roll/reposition WARN, eye-check before show;
orbit_all<=180deg when sep0<0.30 (overlap orbit)."""
import json,os,sys,math,collections
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-pinorbit-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
sys.path.insert(0,H+'/workspace/m-endorphin-batch/docs/phase4/whole-bank/scripts')
import audit843 as A, batch_pipeline as bp
A.EC=OUT+'/exactcache/'; os.makedirs(A.EC,exist_ok=True)
for fp in os.listdir(H+'/workspace/m-endorphin-tired-dec18/fetch'):
    if fp.endswith('.json'): A.FETCH[fp[:-5]]=H+'/workspace/m-endorphin-tired-dec18/fetch/'+fp
import importlib.util
spec=importlib.util.spec_from_file_location('triage',H+'/workspace/m-endorphin-moreperfect-dec18/triage.py')
tr=importlib.util.module_from_spec(spec);spec.loader.exec_module(tr)
A.EC=OUT+'/exactcache/';tr.audit843.EC=A.EC

def metrics(CA,CB):
    n=min(len(CA),len(CB));a,b=CA[:n],CB[:n]
    d=np.linalg.norm(a[:,:,None,:]-b[:,None,:,:],axis=3);cl=d.min(axis=(1,2))
    sep=np.linalg.norm(a[:,0]-b[:,0],axis=1);hsep=np.linalg.norm((a[:,0]-b[:,0])[:,[0,2]],axis=1)
    rel=a[:,0]-b[:,0];ang=np.unwrap(np.arctan2(rel[:,2],rel[:,0]))
    # final down stretch: after last frame defender pelvis rises >0.6
    up=np.where(b[:,0,1]>0.6)[0]
    down=int(up[-1]+1) if len(up) and up[-1]+1<n else 0
    if b[-1,0,1]>=0.45: down=n-1
    idx=np.arange(down,n);m=hsep[idx]>0.35
    an=np.unwrap(np.arctan2(rel[idx[m],2],rel[idx[m],0])) if m.sum()>1 else np.array([0.])
    path=float(np.linalg.norm(np.diff(a[down:,0][:,[0,2]],axis=0),axis=1).sum()) if n-down>1 else 0.0
    disp=float(np.linalg.norm(a[-1,0,[0,2]]-a[down,0,[0,2]]))
    to=b[-1,0]-a[-1,0];to[1]=0;nn=np.linalg.norm(to)
    face=None
    if nn>1e-9:
        fa=A.facing(a,n-1);face=round(float(np.degrees(np.arccos(np.clip(np.dot(fa,to/nn),-1,1)))),1)
    return dict(sep0=round(float(sep[0]),3),sep_min=round(float(sep.min()),3),sep_end=round(float(sep[-1]),3),
      contact_min=round(float(cl.min()),3),contact_med=round(float(np.median(cl)),3),
      orbit_all=round(float(np.degrees(np.abs(np.diff(ang)).sum())),1),
      orbit_down=round(float(np.degrees(np.abs(np.diff(an)).sum())),1),down_frame=int(down),
      atk_path=round(float(np.linalg.norm(np.diff(a[:,0][:,[0,2]],axis=0),axis=1).sum()),3),
      atk_path_down=round(path,3),atk_disp_down=round(disp,3),
      path_eff_down=round(disp/path,3) if path>0 else None,
      contact_down_min=round(float(cl[down:].min()),3),contact_down_med=round(float(np.median(cl[down:])),3),
      a_y0=round(float(a[0,0,1]),3),d_y0=round(float(b[0,0,1]),3),
      a_y_end=round(float(a[-1,0,1]),3),d_y_end=round(float(b[-1,0,1]),3),face_end=face)

def fails(m):
    f=[]
    if m['a_y0']>0.6 and m['d_y0']>0.6 and m['sep0']<0.30: f.append('overlap_start_sep0')
    if m['sep_end']>1.15: f.append('down_apart_sep_end')
    if m['contact_min']>0.35: f.append('no_contact')
    if m['contact_down_med']>0.45: f.append('no_down_contact')
    # orbit with pin arrival (sep_end<=0.85 + down contact) = source roll/
    # reposition, WARN not fail; orbit without arrival = defect class
    if m['orbit_down']>90 and (m['sep_end']>0.85 or m['contact_down_med']>0.30): f.append('down_orbit_no_arrival')
    if m['sep0']<0.30 and m['orbit_all']>180 and m['a_y0']>0.6 and m['d_y0']>0.6: f.append('overlap_orbit')
    return f

def score(m,rank=0):
    return (len(fails(m)),rank,round(m['contact_down_med'],3),round(m['sep_end'],3),round(m['orbit_down']))

def variants(r,CA,CB):
    """yield (formulation, CA, CB) source-data formulations only"""
    yield 'raw',CA,CB
    mode=r.get('mode') or ''
    try:
        if mode.startswith(('defender_at_attacker','def_at_atk')):
            opp,yaw,src=tr.opp_of(r['source_clips']['a'])
            if opp is not None:
                yield 'jopp_yaw_triage',CA,tr.place(CB,(opp,yaw))
                B=CB.copy();B[...,0]+=opp[2];B[...,2]+=opp[0]
                yield 'jopp_translate_only',CA,B
        elif mode.startswith(('attacker_at_defender','atk_at_def')):
            opp,yaw,src=tr.opp_of(r['source_clips']['d'])
            if opp is not None:
                yield 'jopp_yaw_triage_atk',tr.place(CA,(opp,yaw)),CB
                B=CA.copy();B[...,0]+=opp[2];B[...,2]+=opp[0]
                yield 'jopp_translate_only_atk',B,CB
    except Exception:
        pass
    # anim_origin frame0 in attacker clip (source file; SCM fetch cm or zip track)
    if r.get('anim_origin_cm'):
        x,z=r['anim_origin_cm'];B=CB.copy();B[...,0]+=-z/100;B[...,2]+=x/100
        yield 'anim_origin_translate_only',CA,B
    if r.get('anim_origin_m'):
        # only where placement is demonstrably dropped: overlap start both-up,
        # or recorded J_Opponent mode with raw sep0<0.35. Never on segments
        # starting down (anim_origin there is attacker's own origin; translating
        # defender by it makes bodies coincident and fakes contact).
        sep0=float(np.linalg.norm(CA[0,0]-CB[0,0]))
        if (sep0<0.35 and CA[0,0,1]>0.6 and CB[0,0,1]>0.6) or (sep0<0.35 and 'j_opponent' in (r.get('mode') or '')):
            ox,oz=r['anim_origin_m'];B=CB.copy();B[...,0]+=-oz;B[...,2]+=ox
            yield 'anim_origin_translate_only',CA,B

def one(r):
    try:
        CA=A.exact_poses(r['source_clips']['a']);CB=A.exact_poses(r['source_clips']['d'])
        if not r.get('anim_origin_cm'):
            try:
                clip=A.load(r['source_clips']['a']);tr_ =clip['performers'][0]['tracks']
                if 'J_anim_origin' in tr_ and 'p' in tr_['J_anim_origin']:
                    p=np.array(tr_['J_anim_origin']['p'][:3],float)/10000
                    if np.linalg.norm(p[[0,2]])>0.3: r=dict(r,anim_origin_m=[float(p[0]),float(p[2])])
            except Exception: pass
        vs=[]
        for name,a,b in variants(r,CA,CB):
            m=metrics(a,b);vs.append(dict(formulation=name,metrics=m,fails=fails(m)))
        mode=r.get('mode') or ''
        def rank(name):
            if name=='raw' and mode.startswith('as_is'): return 0
            if name.startswith('jopp_yaw') and 'j_opponent' in mode: return 0
            if name=='anim_origin_translate_only' and mode=='anim_origin': return 0
            return 1
        best=min(vs,key=lambda v:score(v['metrics'],rank(v['formulation'])))
        return dict(key=r['key'],name=r['name'],frames=r['frames'],mode=r.get('mode'),
                    source_clips=r['source_clips'],placement_recorded=r.get('placement'),
                    variants=vs,best=best['formulation'],metrics=best['metrics'],fails=best['fails'],
                    verdict='PASS' if not best['fails'] else 'FAIL')
    except Exception as e:
        return dict(key=r.get('key'),name=r.get('name'),error=repr(e)[:200])

SCM=[dict(key='scm2_192_staydown_pin',name='Sweet Chin Music 2 stay-down pin',frames=192,mode='anim_origin',
          source_clips=dict(a='D6FDDA5C314B91B3',d='21369644687C7750'),anim_origin_cm=[-1.5391,-163.0]),
     dict(key='scm2_182_fresh',name='Sweet Chin Music 2 fresh',frames=182,mode='anim_origin',
          source_clips=dict(a='D6E2EA5C3134E52B',d='2151A64468935A38'),anim_origin_cm=[-1.7969,-166.5312])]

if __name__=='__main__':
    reg=json.load(open(H+'/workspace/m-endorphin-moreperfect-dec18/regate_results.json'))
    cls=[r for r in reg if r.get('paired') and 'metrics' in r
         and r['metrics']['pelvis_y_end']<0.45 and r['metrics']['d_pelvis_y_end']<0.45]
    print('class both-down-end',len(cls),'paired total',sum(1 for r in reg if r.get('paired')),flush=True)
    with mp.Pool(6) as p: out=p.map(one,cls+SCM,chunksize=4)
    json.dump(out,open(OUT+'/gate_results.json','w'),indent=1)
    err=[r for r in out if 'error' in r];good=[r for r in out if 'error' not in r]
    print('errors',len(err),err[:3])
    print('PASS',sum(r['verdict']=='PASS' for r in good),'FAIL',sum(r['verdict']=='FAIL' for r in good),'of',len(good))
    print('fail reasons',collections.Counter(f for r in good for f in r['fails']))
    print('best formulation',collections.Counter(r['best'] for r in good))
    print('raw-variant would pass',sum(1 for r in good if not [v for v in r['variants'] if v['formulation']=='raw'][0]['fails']))
    for r in good:
        if r['key'].startswith('scm2'):
            print(r['key'],r['verdict'],'best',r['best'],r['metrics'],'fails',r['fails'])
            for v in r['variants']: print('  ',v['formulation'],v['metrics'],'fails',v['fails'])
