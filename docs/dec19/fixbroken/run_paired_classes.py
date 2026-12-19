import os,sys,json,csv,collections
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-fixbroken-dec19'
sys.path.insert(0,OUT)
import fixlib as F
RB=F.RB
reg={r['key']:r for r in json.load(open(H+'/workspace/m-endorphin-source-physics-dec17/gate_all_results.json'))}
tri={r['key']:r for r in json.load(open(H+'/workspace/m-endorphin-moreperfect-dec18/triage.json'))}
def entry(key):
    r=reg.get(key) or tri.get(key)
    return dict(key=key,name=r['name'],mode=r.get('mode'),source_clips=r['source_clips'],frames=r.get('frames'),paired=r.get('paired'))
def one(args):
    cls,key=args
    try:
        r=entry(key)
        forms,params,meta,CA,CB=F.all_forms(r,need_anim=True)
        to=CB[0,0]-CA[0,0];to[1]=0;rs=np.linalg.norm(to)
        raw_between=RB.ang(RB.face(CA),RB.face(CB));raw_face_def=RB.ang(RB.face(CB),-(to/rs)) if rs>=0.3 else None
        out={}
        for k,(a,b) in forms.items():
            m=RB.metrics(a,b,raw_between,raw_face_def)
            dm=F.down_metrics(a,b);em,ef=F.evidence_metrics(a,b)
            out[k]=dict(metrics=m,down=dm,down_fails=F.down_fails(dm),
                        evidence_fails=ef,evidence={kk:em.get(kk) for kk in ('sep0','pelvis_sep_min','frames_pelvis_lt010','frames_pelvis_lt018','contact_min','end_speed','d_end_speed','min_y','d_min_y','pelvis_y_min','d_pelvis_y_min','max_joint_speed','d_max_joint_speed')})
        return dict(cls=cls,key=key,name=r['name'],mode=r['mode'],source_clips=r['source_clips'],frames=meta['frames'],
                    meta=meta,params=params,forms=out)
    except Exception as e:return dict(cls=cls,key=key,error=repr(e)[:220])
if __name__=='__main__':
    jobs=[]
    for cls,fn in [('setup28','broken_setup_unresolved28'),('down15','broken_down_orbit_fail'),('gate143','broken_evidence_gate_fail143')]:
        for row in csv.DictReader(open(H+f'/workspace/m-endorphin-census-dec19/{fn}.csv')):
            if cls=='down15' and 'scm2' in row['key']:continue
            if cls=='gate143' and row['paired']!='True':continue
            jobs.append((cls,row['key']))
    print('jobs',collections.Counter(c for c,_ in jobs),flush=True)
    with mp.Pool(6) as p:out=p.map(one,jobs,chunksize=2)
    json.dump(out,open(OUT+'/paired_classes.json','w'),indent=1)
    ok=[r for r in out if 'error' not in r];print('ok',len(ok),'err',[r for r in out if 'error' in r][:5])
    for cls in ('setup28','down15','gate143'):
        rows=[r for r in ok if r['cls']==cls];print('\n',cls,len(rows))
        for form in ('recorded_rigid','proto_aligned_def_at_atk','proto_aligned_atk_at_def','translation_rootmap','anim_origin_a_translate_other'):
            ms=[r['forms'][form] for r in rows if form in r['forms']]
            if not ms:continue
            print(' ',form,'n',len(ms),
                  'setup_pass',sum(m['metrics']['sep0']>=0.05 and m['metrics']['contact_min']<=0.35 and not m['metrics']['pelvis_fail'] for m in ms),
                  'facing+contact_pass',sum(not m['metrics']['facing_fail'] and not m['metrics']['contact_fail'] for m in ms),
                  'down_pass',sum(not m['down_fails'] for m in ms),
                  'evidence_no_fails',sum(not m['evidence_fails'] for m in ms))
        # any form setup/down/evidence pass
        for label,fn in [('any_setup',lambda m:m['metrics']['sep0']>=0.05 and m['metrics']['contact_min']<=0.35 and not m['metrics']['pelvis_fail']),
                         ('any_down',lambda m:not m['down_fails']),
                         ('any_evidence',lambda m:not m['evidence_fails']),
                         ('any_facing_contact',lambda m:not m['metrics']['facing_fail'] and not m['metrics']['contact_fail'])]:
            print(' ',label,sum(any(fn(m) for m in r['forms'].values()) for r in rows))
