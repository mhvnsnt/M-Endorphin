#!/usr/bin/env python3
"""ORBIT GATE: pelvis must rotate on own axis, not orbit opponent.
FAIL if rendered orbit angle around opponent exceeds source pelvis-path
orbit by >60deg, or attacker pelvis path >1.5x source path +0.5m.
Owner Dec 17 18:49 CST verbatim in AUDIT.md."""
import json,os,sys
import numpy as np
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from build_axis_guides import axis_fix,origin_fix,orbit_metrics
HOME=os.path.expanduser('~');OUT=HOME+'/workspace/m-endorphin-orbit-fix-dec17'
CC=HOME+'/workspace/m-endorphin-exact-rebuild-dec17/clipcache/'
reg=json.load(open(HOME+'/workspace/m-endorphin-exact-rebuild-dec17/rebuild_registry.json'))
clean=set(json.load(open(HOME+'/workspace/m-endorphin-qualitygate-dec17/clean335_keys.json')))
gate=json.load(open(HOME+'/workspace/m-endorphin-qualitygate-dec17/gate335_results.json'))
pass279={r['key'] for r in gate if r.get('pass')} if isinstance(gate,list) else set()
print('clean335',len(clean),'gate pass keys',len(pass279))
rows=[]
for r in reg:
    if r.get('mode')!='exact_per_frame_root_yaw': continue
    try:
        A=np.load(CC+r['a_clip']+'.npz');B=np.load(CC+r['d_clip']+'.npz')
    except Exception: continue
    PA,PB=A['poses'].astype(float),B['poses'].astype(float);n=min(len(PA),len(PB))
    if n<10: continue
    PA,PB=PA[:n],PB[:n];ya,yb=A['root_yaw'][:n],B['root_yaw'][:n]
    raw=orbit_metrics(PA,PB);org=orbit_metrics(origin_fix(PA,ya),origin_fix(PB,yb));ax=orbit_metrics(axis_fix(PA,ya),axis_fix(PB,yb))
    def fail(m): return (m[0]-raw[0]>60) or (m[1]>1.5*raw[1]+0.5)
    rows.append(dict(key=r['key'],name=r['name'],orbit_raw=round(raw[0]),orbit_origin=round(org[0]),orbit_axis=round(ax[0]),
      path_raw=round(raw[1],2),path_origin=round(org[1],2),path_axis=round(ax[1],2),
      contact_origin=round(org[3],3),contact_axis=round(ax[3],3),
      fail_origin=bool(fail(org)),fail_axis=bool(fail(ax)),clean335=r['key'] in clean,gate279=r['key'] in pass279))
def cnt(sub):
    return dict(n=len(sub),fail_origin=sum(r['fail_origin'] for r in sub),fail_axis=sum(r['fail_axis'] for r in sub))
summary=dict(all843=cnt(rows),clean335=cnt([r for r in rows if r['clean335']]),gate279=cnt([r for r in rows if r['gate279']]),
  contact_med_origin=round(float(np.median([r['contact_origin'] for r in rows])),3),
  contact_med_axis=round(float(np.median([r['contact_axis'] for r in rows])),3))
print(summary)
json.dump(dict(summary=summary,rows=rows),open(OUT+'/orbit_gate_results.json','w'),indent=1)
