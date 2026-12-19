#!/usr/bin/env python3
"""Overlay guide file for PASS_REBUILT entries (corrected36 precedent:
overlay merged over guide parts, recorded-correct entries untouched,
quarantined entries never included as pass)."""
import json,os,sys
import numpy as np
H=os.path.expanduser('~'); OUT=H+'/workspace/m-endorphin-facing-rebuild-dec19'
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18')
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
sys.path.insert(0,OUT)
import triage as T, audit843
from rebuild import formulations
audit843.EC=H+'/workspace/m-endorphin-moreperfect-dec18/exactcache/'
JOINTS=audit843.JOINTS
res=json.load(open(OUT+'/rebuild_results.json'))
rebuilt=[r for r in res if r.get('verdict')=='PASS_REBUILT']
out={}
for r in rebuilt:
    sc=r['source_clips']
    CA=audit843.exact_poses(sc['a']); CB=audit843.exact_poses(sc['d'])
    n=min(len(CA),len(CB)); CA,CB=CA[:n],CB[:n]
    opp_a,yaw_a,_=T.opp_of(sc['a']); opp_d,yaw_d,_=T.opp_of(sc['d'])
    A,B=formulations(CA,CB,opp_a,yaw_a,opp_d,yaw_d)[r['chosen']]
    origin=A[0,0].copy(); origin[1]=0
    idx=list(range(0,n,2))
    if idx[-1]!=n-1: idx.append(n-1)
    frames=[{'t':round(i/60,4),
             'a':{j:[round(float(x),3) for x in (A[i,k]-origin)] for k,j in enumerate(JOINTS)},
             'd':{j:[round(float(x),3) for x in (B[i,k]-origin)] for k,j in enumerate(JOINTS)}}
            for i in idx]
    m=r['forms'][r['chosen']]; mr=r['forms'][r['recorded_formulation']]
    out[r['key']]=dict(name=r['name'],move_id=r['key'],
        alignment_mode='exact_source_fk_root_hierarchy+facing_rebuild:'+r['chosen'],
        recorded_mode=r['mode'],
        facing_fix=dict(from_formulation=r['recorded_formulation'],
            to_formulation=r['chosen'],recorded_fails=r['recorded_fails'],
            raw_between=r['raw_between'],
            face0_before=mr['face0'],face0_after=m['face0'],
            between_before=mr['between'],between_after=m['between'],
            contact_min_before=mr['contact_min'],contact_pair_before=mr['contact_pair'],
            contact_min_after=m['contact_min'],contact_pair_after=m['contact_pair'],
            traj_ang_after=m['traj_ang']),
        source_clips=sc,frames=frames,facing_gate_pass=True)
keys=sorted(out); NP=8; per=(len(keys)+NP-1)//NP
for pi in range(NP):
    part={k:out[k] for k in keys[pi*per:(pi+1)*per]}
    with open(f'{OUT}/guides_facing_rebuilt_part{pi+1}.js','w') as fh:
        fh.write(f'window.GUIDES_FACING_REBUILT_{pi+1}='+json.dumps(part,separators=(',',':'))+';\n')
    print('part',pi+1,len(part),'bytes',os.path.getsize(f'{OUT}/guides_facing_rebuilt_part{pi+1}.js'))
print('rebuilt guides',len(out))
