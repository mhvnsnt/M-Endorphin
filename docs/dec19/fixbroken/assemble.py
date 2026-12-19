import os,sys,json,csv,collections
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-fixbroken-dec19'
aligned={r['key']:r for r in json.load(open(OUT+'/aligned596.json'))}
batch={r['key']:r for r in json.load(open(H+'/workspace/m-endorphin-facing-rebuild-dec19/batch1_results.json'))['entries']}
paired=json.load(open(OUT+'/paired_classes.json'))
reselect={r['key']:r for r in json.load(open(OUT+'/reselect143.json'))}
subseq={r['key']:r for r in json.load(open(OUT+'/subseq143.json'))}
down_res=json.load(open(OUT+'/down_reselect.json'))
tri={r['key']:r for r in json.load(open(H+'/workspace/m-endorphin-moreperfect-dec18/triage.json'))}
def setup_pass(m):return m['metrics']['sep0']>=0.05 and m['metrics']['contact_min']<=0.35 and not m['metrics']['pelvis_fail']
def facing_valid(m):
    f=[x for x in m['metrics']['face0'] if x is not None]
    if len(f)==2 and max(f)<=90:return 'face_to_face'
    if m['metrics']['between'] is not None and m['metrics']['between']<=45 and f and min(f)<=90:return 'behind_same_direction'
    return None
PREF=['proto_aligned_def_at_atk','proto_aligned_atk_at_def','anim_origin_a_translate_other','anim_origin_d_translate_other','translation_exactvec','translation_rootmap','alt_rigid','recorded_rigid','raw_overlay']
guides={}
def add_guide(key,name,mode,sc,frames,form,params,metrics,quarantine,verdict):
    guides[key]=dict(name=name,mode_recorded=mode,source_clips=sc,frames=frames,formulation=form,
                     params=params,quarantine=quarantine,verdict=verdict,metrics=metrics)
# ---- 1 facing 172 ----
rows172=[]
for key,r in aligned.items():
    if not r['quarantine']:continue
    m=r['forms']['proto_aligned_def_at_atk'];b=batch[key]
    if not m['facing_fail'] and not m['contact_fail']:
        verdict='FIXED_proto_aligned_both_pass';form='proto_aligned_def_at_atk';q=False
    elif m['between'] is not None and m['between']<=45 and m['contact_min']<=0.35 and min([x for x in m['face0'] if x is not None])<=90:
        verdict='SOURCE_TRUE_behind_same_direction';form='proto_aligned_def_at_atk';q=False
    else:
        # cross-class: anim_origin form validated in paired classes may pass facing+contact
        alt=None
        for pr in paired:
            if pr['key']!=key:continue
            for fk in ('anim_origin_a_translate_other','anim_origin_d_translate_other'):
                mm=pr['forms'].get(fk)
                if mm and not mm['metrics']['facing_fail'] and not mm['metrics']['contact_fail'] and mm['metrics']['sep0']>=0.25:
                    alt=(fk,mm['metrics'],pr);break
        if alt:
            form,m,pr=alt;verdict='FIXED_'+form;q=False
            add_guide(key,r['name'],r['mode'],r['source_clips'],r['frames'],form,pr['params'].get(form),m,False,verdict)
        else:
            verdict='QUARANTINE_no_file_given_formulation_passes_facing_contact';form=b['chosen'];q=True;m=b['formulations'][form]
    rows172.append(dict(key=key,name=r['name'],verdict=verdict,formulation=form,quarantine=q,
        theta_atk_deg=r['thetaA_deg'],theta_def_deg=r['thetaD_deg'],
        batch_chosen=b['chosen'],batch_face0=b['formulations'][b['chosen']]['face0'],
        batch_contact=b['formulations'][b['chosen']]['contact_min'],
        face0=m['face0'],between=m['between'],sep0=m['sep0'],contact_min=m['contact_min'],
        contact_pair=m['contact_pair'],contact_frame=m['contact_frame'],sell_proj=m['sell_proj'],sell_travel=m['sell_travel']))
    if not q and key not in guides:
        add_guide(key,r['name'],r['mode'],r['source_clips'],r['frames'],form,None,m,False,verdict)
# ---- paired classes choice ----
def choose(r,gate):
    # gate: 'setup'|'down'|'evidence'
    rec=r['forms'].get('recorded_rigid')
    for form in PREF:
        m=r['forms'].get(form)
        if not m:continue
        if gate=='setup' and not setup_pass(m):continue
        if gate=='down' and m['down_fails']:continue
        if gate=='evidence' and m['evidence_fails']:continue
        if not setup_pass(m):continue
        if form.startswith('anim_origin'):
            # only where recorded fails the relevant gate, sep neither collapsed
            # nor inflated >1.5x recorded (coincident start: anim sep<=1.0), facing valid
            rec_fail = (not setup_pass(rec)) if gate=='setup' else bool(rec['down_fails']) if gate=='down' else bool(rec['evidence_fails'])
            if not rec_fail:continue
            if m['metrics']['sep0']<0.25:continue
            if rec['metrics']['sep0']<0.05:
                if m['metrics']['sep0']>1.0:continue
            elif m['metrics']['sep0']>1.5*rec['metrics']['sep0']:continue
            if not facing_valid(m):continue
        return form,m
    return None,None
setup_rows=[];down_rows=[];gate_fixed={}
for r in paired:
    if r['cls']=='setup28':
        form,m=choose(r,'setup')
        if form:verdict='FIXED_'+form;q=False
        else:
            form='recorded_rigid';m=r['forms'][form];q=True
            verdict='QUARANTINE_'+('no_contact_any_file_formulation' if m['metrics']['contact_min']>0.35 else 'pelvis_sustained_or_coincident_no_valid_formulation')
        setup_rows.append(dict(key=r['key'],name=r['name'],mode=r['mode'],verdict=verdict,formulation=form,quarantine=q,
            theta_atk_deg=r['meta']['thetaA_deg'],theta_def_deg=r['meta']['thetaD_deg'],
            rec_contact=r['forms']['recorded_rigid']['metrics']['contact_min'],rec_sep0=r['forms']['recorded_rigid']['metrics']['sep0'],
            sep0=m['metrics']['sep0'],contact_min=m['metrics']['contact_min'],contact_pair=m['metrics']['contact_pair'],
            contact_frame=m['metrics']['contact_frame'],face0=m['metrics']['face0'],between=m['metrics']['between'],
            facing_class=facing_valid(m),pelvis_sep_min=m['metrics']['pelvis_sep_min']))
        if not q:add_guide(r['key'],r['name'],r['mode'],r['source_clips'],r['frames'],form,r['params'].get(form),m['metrics'],False,verdict)
    elif r['cls']=='down15':
        form,m=choose(r,'down')
        if form:verdict='FIXED_'+form;q=False;reselect_key=''
        else:
            cands=[c for c in down_res.get(r['key'],[]) if not c.get('down_fails')]
            form='recorded_rigid';m=r['forms'][form];q=True
            if cands:verdict='RESELECT_complete_down_branch_promoted_original_quarantined';reselect_key=cands[0]['key']
            else:verdict='QUARANTINE_down_apart_or_orbit_no_arrival_no_candidate';reselect_key=''
        down_rows.append(dict(key=r['key'],name=r['name'],mode=r['mode'],verdict=verdict,formulation=form,quarantine=q,
            reselect_candidate=reselect_key,theta_atk_deg=r['meta']['thetaA_deg'],theta_def_deg=r['meta']['thetaD_deg'],
            sep0=m['down']['sep0'],sep_end=m['down']['sep_end'],contact_min=m['down']['contact_min'],
            contact_down_med=m['down']['contact_down_med'],orbit_down=m['down']['orbit_down'],down_fails=';'.join(m['down_fails']),
            face0=m['metrics']['face0'],between=m['metrics']['between']))
        if not q:add_guide(r['key'],r['name'],r['mode'],r['source_clips'],r['frames'],form,r['params'].get(form),m['metrics'],False,verdict)
    elif r['cls']=='gate143':
        form,m=choose(r,'evidence')
        if form:
            gate_fixed[r['key']]=(form,m,r)
            add_guide(r['key'],r['name'],r['mode'],r['source_clips'],r['frames'],form,r['params'].get(form),m['metrics'],False,'FIXED_'+form)
# ---- gate 143 ----
gate_rows=[]
for key,r in reselect.items():
    if key in gate_fixed:
        form,m,pr=gate_fixed[key]
        gate_rows.append(dict(key=key,name=r['name'],paired=r['paired'],frames=r['frames'],
            evidence_fails=';'.join(r['evidence_fails']),verdict='FIXED_in_place_'+form,formulation=form,
            candidate_key='',candidate_frames='',candidate_tier='',pose_err_med='',offset='',
            contact_min=m['metrics']['contact_min'],face0=m['metrics']['face0']))
        continue
    c=r['candidates'][0] if r['candidates'] else None
    if not c:
        # candidate branch that itself passes evidence under corrected placement
        import re as _re
        def _mot(k):
            mm=_re.match(r'(?:motion_|lariat_motion|reversal_motion)(\d+)',k);return mm.group(1) if mm else None
        for fk,(ff,fm,fr) in gate_fixed.items():
            if fk!=key and _mot(fk)==_mot(key) and fr['name']==r['name'] and fr['frames']>r['frames']:
                c=dict(key=fk,frames=fr['frames'],tier=0);break
    s=subseq[key]['cands'][0] if subseq[key]['cands'] else None
    err=s['subseq']['pose_err_med'] if s and s.get('subseq') else ''
    off=s['subseq']['offset'] if s and s.get('subseq') else ''
    if c and c['tier']<=2:
        branch='segment_of_candidate_verified' if isinstance(err,(int,float)) and err<0.25 else 'same_move_complete_branch_segment_quarantined'
        verdict=f"PROMOTE_complete_branch_tier{c['tier']}_{branch}"
    elif c:
        verdict='QUARANTINE_only_weak_candidate_tier'+str(c['tier'])
    else:
        verdict='QUARANTINE_no_same_move_or_name_pass_candidate'
    gate_rows.append(dict(key=key,name=r['name'],paired=r['paired'],frames=r['frames'],
        evidence_fails=';'.join(r['evidence_fails']),verdict=verdict,formulation='',
        candidate_key=c['key'] if c else '',candidate_frames=c['frames'] if c else '',
        candidate_tier=c['tier'] if c else '',pose_err_med=err,offset=off,contact_min='',face0=''))
def write_csv(fn,rows):
    with open(OUT+'/'+fn,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0].keys()));w.writeheader();w.writerows(rows)
write_csv('facing172.csv',rows172);write_csv('setup28.csv',setup_rows)
write_csv('down15.csv',down_rows);write_csv('gate143.csv',gate_rows)
summary=dict(
 facing172=dict(before_quarantine=172,after=dict(collections.Counter(r['verdict'].split('_')[0] if not r['verdict'].startswith('SOURCE') else 'SOURCE_TRUE' for r in rows172)),
                fixed_both_pass=sum(r['verdict'].startswith('FIXED') for r in rows172),
                behind_source_true=sum(r['verdict'].startswith('SOURCE') for r in rows172),
                quarantine=sum(r['quarantine'] for r in rows172)),
 setup28=dict(before_unresolved=28,fixed=sum(not r['quarantine'] for r in setup_rows),quarantine=sum(r['quarantine'] for r in setup_rows),
              by_form=dict(collections.Counter(r['formulation'] for r in setup_rows if not r['quarantine']))),
 down15=dict(before_fail=15,fixed=sum(r['verdict'].startswith('FIXED') for r in down_rows),
             reselect=sum(r['verdict'].startswith('RESELECT') for r in down_rows),
             quarantine=sum(r['verdict'].startswith('QUARANTINE') for r in down_rows),
             by_form=dict(collections.Counter(r['formulation'] for r in down_rows if r['verdict'].startswith('FIXED')))),
 gate143=dict(before_fail=143,fixed_in_place=len(gate_fixed),
              promote=sum(r['verdict'].startswith('PROMOTE') for r in gate_rows),
              quarantine=sum(r['verdict'].startswith('QUARANTINE') for r in gate_rows),
              promote_tiers=dict(collections.Counter(str(r['candidate_tier']) for r in gate_rows if r['verdict'].startswith('PROMOTE'))),
              segment_verified=sum('segment_of_candidate_verified' in r['verdict'] for r in gate_rows)),
 guides_entries=len(guides))
json.dump(summary,open(OUT+'/summary.json','w'),indent=1)
json.dump(guides,open(OUT+'/guides_corrected_fixbroken.json','w'),indent=1)
print(json.dumps(summary,indent=1))
print('setup quarantine',[r['key']+' '+r['name'] for r in setup_rows if r['quarantine']])
print('down nonfixed',[(r['key'],r['name'],r['verdict']) for r in down_rows if not r['verdict'].startswith('FIXED')])
print('gate quarantine',[(r['key'],r['name'],r['evidence_fails']) for r in gate_rows if r['verdict'].startswith('QUARANTINE')])
