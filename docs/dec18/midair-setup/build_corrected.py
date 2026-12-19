#!/usr/bin/env python3
import json,os,sys
import numpy as np
H=os.path.expanduser('~'); OUT=H+'/workspace/m-endorphin-midair-setup-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-moreperfect-dec18'); sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
sys.path.insert(0,H+'/workspace/m-endorphin-setup-audit-dec18')
import triage as T, audit843
audit843.EC=H+'/workspace/m-endorphin-setup-audit-dec18/exactcache/'
JOINTS=audit843.JOINTS
rows=json.load(open(H+'/workspace/m-endorphin-setup-audit-dec18/setup_audit.json'))['entries']
broken=[r for r in rows if r['verdict']=='BROKEN_FIXABLE']
out={}; report=[]
for r in broken:
    sc=r['source_clips']; CA=audit843.exact_poses(sc['a']); CB=audit843.exact_poses(sc['d'])
    n=min(len(CA),len(CB)); CA,CB=CA[:n],CB[:n]
    oppA,yawA,_=T.opp_of(sc['a']); oppD,yawD,_=T.opp_of(sc['d'])
    f=r['fixing_formulation']
    if f=='jopp_def_translation_only':
        placed=T.place(CB,(oppA,yawA)); delta=placed[0,0]-CB[0,0]; delta[1]=0; A,B=CA,CB+delta
    elif f=='jopp_def_at_atk': A,B=CA,T.place(CB,(oppA,yawA))
    elif f=='jopp_atk_at_def': A,B=T.place(CA,(oppD,yawD)),CB
    elif f=='raw_exact_overlay': A,B=CA,CB
    else: raise ValueError(f)
    sep=np.linalg.norm(A[:,0]-B[:,0],axis=1)
    dist=np.linalg.norm(A[:,:,None,:]-B[:,None,:,:],axis=3); closest=dist.min(axis=(1,2))
    gate = sep[0]>=0.05 and closest.min()<=0.35 and not (sep.min()<0.10 and (sep<0.10).sum()>=12)
    origin=A[0,0].copy(); origin[1]=0
    idx=list(range(0,n,2))
    if idx[-1]!=n-1: idx.append(n-1)
    frames=[{'t':round(i/60,4),
             'a':{j:[round(float(x),3) for x in (A[i,k]-origin)] for k,j in enumerate(JOINTS)},
             'd':{j:[round(float(x),3) for x in (B[i,k]-origin)] for k,j in enumerate(JOINTS)}} for i in idx]
    out[r['key']]=dict(name=r['name'],move_id=r['key'],
        alignment_mode='exact_source_fk_root_hierarchy+setup_audit_fix:'+f,
        recorded_mode=r['mode'],setup_fix=dict(from_formulation=r['recorded_formulation'],
        to_formulation=f,class_=r['class']),source_clips=sc,frames=frames,
        setup_gate_pass=bool(gate))
    report.append(dict(key=r['key'],name=r['name'],fix=f,sep0=round(float(sep[0]),3),
        contact_min=round(float(closest.min()),3),pelvis_sep_min=round(float(sep.min()),3),gate=bool(gate)))
    print(report[-1])
with open(OUT+'/guides_setup_corrected36.js','w') as fh:
    fh.write('window.GUIDES_SETUP_CORRECTED36='+json.dumps(out,separators=(',',':'))+';\n')
json.dump(report,open(OUT+'/corrected36_report.json','w'),indent=1)
print('total',len(report),'gate pass',sum(x['gate'] for x in report))
