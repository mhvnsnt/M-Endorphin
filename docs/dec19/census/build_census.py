#!/usr/bin/env python3
"""M-Endorphin census Dec19: joins staged Dec18/19 audits by registry key. No new measurement."""
import json, csv, collections, pathlib, itertools
H=pathlib.Path.home()/"workspace"; OUT=H/"m-endorphin-census-dec19"
def J(p): return json.load(open(H/p))
def rows(p): return list(csv.DictReader(open(H/p)))
def dump(name, data, fields=None):
    if not data: fields=fields or []
    else: fields=fields or list(data[0])
    with open(OUT/name,'w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=fields,extrasaction='ignore'); w.writeheader(); w.writerows(data)
    return len(data)

setup=J("m-endorphin-setup-audit-dec18/setup_audit.json"); sent=setup['entries']
triage=J("m-endorphin-moreperfect-dec18/triage.json")
pin=J("m-endorphin-pinorbit-dec18/gate_results.json")
labels=J("m-endorphin-labelaudit-dec18/corrected_labels.json")['rows']
tiredpin=rows("m-endorphin-tiredpin-dec18/tired_pin_audit.csv")
paired=rows("m-endorphin-tired-dec18/tired_census.csv")   # 1449, old gate_pass
created=J("m-endorphin-created-tired-wave1-dec18/created_tired_registry.json")
rev=J("m-endorphin-reversals-dec18/census.json")
gateall=J("m-endorphin-source-physics-dec17/gate_all_results.json")

# --- facing (setup recorded_current, standing sep>=0.3 pelvis_y0>0.6 both) ---
standing=[]
for e in sent:
    m=e['formulations']['recorded_current']
    if m['sep0']>=0.3 and all(y>0.6 for y in m['pelvis_y0']) and all(f is not None for f in m['face0']):
        standing.append((e,m))
def facing_rows(idx):
    return [dict(key=e['key'],name=e['name'],mode=e['mode'],frames=e['frames'],
        face0_atk=m['face0'][0],face0_def=m['face0'][1],sep0=m['sep0'],contact_min=m['contact_min'],
        setup_verdict=e['verdict'],setup_class=e['class']) for e,m in standing if m['face0'][idx]>90]
f_def=facing_rows(1); f_atk=facing_rows(0)
f_either=[dict(key=e['key'],name=e['name'],mode=e['mode'],frames=e['frames'],face0_atk=m['face0'][0],
    face0_def=m['face0'][1],sep0=m['sep0'],contact_min=m['contact_min'],setup_verdict=e['verdict'],
    setup_class=e['class'],facing_fail=('atk+def' if min(m['face0'])>90 else 'def' if m['face0'][1]>90 else 'atk'))
    for e,m in standing if max(m['face0'])>90]

# --- setup broken ---
def setup_rows(verdict):
    out=[]
    for e in sent:
        if e['verdict']!=verdict: continue
        m=e['formulations']['recorded_current']
        out.append(dict(key=e['key'],name=e['name'],mode=e['mode'],frames=e['frames'],verdict=e['verdict'],
            **{'class':e['class']},current_broken=';'.join(e['current_broken']),fixing_formulation=e['fixing_formulation'] or '',
            sep0=m['sep0'],contact_min=m['contact_min'],pelvis_sep_min=m['pelvis_sep_min'],
            face0_atk=m['face0'][0],face0_def=m['face0'][1],
            a_clip=(e['source_clips'] or {}).get('a'),d_clip=(e['source_clips'] or {}).get('d')))
    return out
s_fix=setup_rows('BROKEN_FIXABLE'); s_unr=setup_rows('UNRESOLVED')

# --- evidence gate fail 143 ---
ev=[dict(key=t['key'],name=t['name'],paired=t['paired'],mode=t['mode'],frames=t['frames'],
    evidence_fails=';'.join(t['evidence_fails']),classification=';'.join(f"{k}={v}" for k,v in t['classification'].items()),
    placement=t['placement'],reselect_candidate=(t['reselect_candidate'] or {}).get('key','') if t['reselect_candidate'] else '',
    a_clip=(t['source_clips'] or {}).get('a'),d_clip=(t['source_clips'] or {}).get('d'))
    for t in triage if t['evidence_fails']]
ev_keys={r['key'] for r in ev}

# --- down-orbit ---
pin_fail=[dict(key=p['key'],name=p['name'],frames=p['frames'],mode=p['mode'],best_formulation=p['best'],
    fails=';'.join(p['fails']),registry='no (SCM extra)' if p['key'].startswith('scm2') else 'yes',
    sep_end=p['metrics'].get('sep_end'),contact_down_med=p['metrics'].get('contact_down_med'),
    orbit_down=p['metrics'].get('orbit_down')) for p in pin if p['verdict']=='FAIL']
pin_reg=[r for r in pin_fail if r['registry']=='yes']

# --- labels ---
lab_unknown=[r for r in labels if r['hud_label_name']=='UNKNOWN']
lab_cat=[r for r in labels if r['hud_label_category']=='UNKNOWN']

# --- tired ---
cand=[dict(key=c['key'],name=c['name'],motion=c['motion'],cat_map_derived_UNVERIFIED=c['cat_map_derived'],
    frames=c['frames'],created_status=c['status'],donor_type=c['donor_type'],donor_name=c['donor_name'],
    fails=';'.join(c['fails'])) for c in created]
cand_fail=[r for r in cand if r['created_status']=='FAIL']

# --- dynamic branch groups (motion+name, paired 1449; 22 rows no motion_id ungrouped) ---
groups=collections.defaultdict(list)
for r in paired:
    if r['motion_id']: groups[(r['motion_id'],r['name'])].append(r)
def group_row(k,v):
    dd=[r for r in v if r['d_end']=='down']
    return dict(motion_id=k[0],name=k[1],cat_map_derived_UNVERIFIED=v[0]['cat'],branches=len(v),
        defender_down_branches=len(dd),defender_down_evidence_pass=sum(1 for r in dd if r['key'] not in ev_keys),
        end_signatures=';'.join(sorted({f"{r['a_end']}/{r['d_end']}" for r in v})),
        full_upup_branches=sum(1 for r in v if r['a_start']=='up' and r['d_start']=='up'),
        branch_keys=';'.join(r['key'] for r in v))
multi=[group_row(k,v) for k,v in sorted(groups.items()) if len(v)>1]
ground_multi=[group_row(k,v) for k,v in sorted(groups.items()) if sum(r['d_end']=='down' for r in v)>=2]
dyn=dict(
  paired_branches=len(paired), grouped_branches=sum(len(v) for v in groups.values()),
  ungrouped_no_motion_id=len(paired)-sum(len(v) for v in groups.values()),
  motion_name_groups=len(groups), multi_branch_groups=len(multi),
  groups_ge2_defender_down_branches=len(ground_multi),
  groups_ge2_defender_down_evidence_pass=sum(1 for k,v in groups.items()
      if sum(r['d_end']=='down' and r['key'] not in ev_keys for r in v)>=2),
  groups_ge2_distinct_end_signatures=sum(1 for v in groups.values() if len({(r['a_end'],r['d_end']) for r in v})>=2),
  groups_ge2_distinct_signatures_among_defender_down=sum(1 for v in groups.values()
      if len({(r['a_end'],r['d_end']) for r in v if r['d_end']=='down'})>=2),
  groups_fresh_updown_plus_bothdown_any_start=sum(1 for v in groups.values()
      if any((r['a_end'],r['d_end'])==('up','down') for r in v) and any((r['a_end'],r['d_end'])==('down','down') for r in v)),
  groups_updown_plus_downup=sum(1 for v in groups.values()
      if any((r['a_end'],r['d_end'])==('up','down') for r in v) and any((r['a_end'],r['d_end'])==('down','up') for r in v)),
  groups_ge2_full_upup_start=sum(1 for v in groups.values() if sum(r['a_start']=='up' and r['d_start']=='up' for r in v)>=2),
  groups_ge2_full_upup_defender_down=sum(1 for v in groups.values()
      if sum(r['a_start']=='up' and r['d_start']=='up' and r['d_end']=='down' for r in v)>=2),
  branch_count_distribution=dict(sorted(collections.Counter(len(v) for v in groups.values()).items())),
  defender_down_branch_count_distribution=dict(sorted(collections.Counter(
      sum(r['d_end']=='down' for r in v) for v in groups.values()).items())),
  end_signature_census={f"{a}/{d}":n for (a,d),n in sorted(collections.Counter((r['a_end'],r['d_end']) for r in paired).items())},
)

# --- reversal list from gateall name match (same rule as reversals census) ---
rev_rows=[dict(key=g['key'],name=g['name'],paired=g.get('paired'),frames=g.get('frames'),mode=g.get('mode'),
    old_gate_pass=not g.get('fails'),old_fails=';'.join(g.get('fails') or []),
    evidence_gate_fail=g['key'] in ev_keys) for g in gateall if 'reversal' in g['name'].lower()]

# --- overlaps by key ---
sets={
 'facing_def_gt90_306':{r['key'] for r in f_def},
 'facing_atk_gt90_210':{r['key'] for r in f_atk},
 'setup_broken_fixable_36':{r['key'] for r in s_fix},
 'setup_unresolved_28':{r['key'] for r in s_unr},
 'evidence_gate_fail_143':ev_keys,
 'down_orbit_fail_15_registry':{r['key'] for r in pin_reg},
 'label_name_unknown_266':{r['key'] for r in lab_unknown},
 'tired_candidates_227':{r['key'] for r in cand},
 'created_tired_fail_15':{r['key'] for r in cand_fail},
 'bothdown_222':{r['key'] for r in tiredpin},
 'reversal_90':{r['key'] for r in rev_rows},
}
overlaps={f"{a} ∩ {b}":len(sets[a]&sets[b]) for a,b in itertools.combinations(sets,2) if sets[a]&sets[b]}
broken_union=set().union(sets['facing_def_gt90_306'],sets['setup_broken_fixable_36'],sets['setup_unresolved_28'],
    ev_keys,sets['down_orbit_fail_15_registry'])

counts=dict(facing_standing_subset=len(standing),facing_def=len(f_def),facing_atk=len(f_atk),
  facing_either=len(f_either),setup_fixable=len(s_fix),setup_unresolved=len(s_unr),evidence_fail=len(ev),
  pin_fail_registry=len(pin_reg),pin_fail_total_incl_scm_extra=len(pin_fail),
  label_name_unknown=len(lab_unknown),label_category_unknown=len(lab_cat),
  tired_candidates=len(cand),created_fail=len(cand_fail),reversal=len(rev_rows),
  reversal_old_gate_pass=sum(r['old_gate_pass'] for r in rev_rows),
  reversal_evidence_fail=sum(r['evidence_gate_fail'] for r in rev_rows),
  broken_quarantine_union_keys=len(broken_union))
print(json.dumps(counts,indent=1)); print(json.dumps(dyn,indent=1)); print(json.dumps(overlaps,indent=1))

dump('broken_facing_defender_gt90.csv',f_def); dump('broken_facing_attacker_gt90.csv',f_atk)
dump('broken_facing_quarantine_either.csv',f_either)
dump('broken_setup_fixable36.csv',s_fix); dump('broken_setup_unresolved28.csv',s_unr)
dump('broken_evidence_gate_fail143.csv',ev); dump('broken_down_orbit_fail.csv',pin_fail)
dump('label_name_unknown266.csv',lab_unknown); dump('label_category_unknown2477.csv',lab_cat)
dump('tired_candidates227.csv',cand); dump('tired_created_wave1_fail15.csv',cand_fail)
dump('tired_bothdown222_classified.csv',tiredpin)
dump('dynamic_multi_branch_groups246.csv',multi); dump('dynamic_multi_ground_impact_groups.csv',ground_multi)
dump('reversal90.csv',rev_rows)
json.dump(dict(counts=counts,dynamic=dyn,overlaps=overlaps,
  sets={k:sorted(v) for k,v in sets.items()}),open(OUT/'census_sets.json','w'),indent=1)
