#!/usr/bin/env python3
import json,collections,re,csv,os
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-tired-dec18'
B=H+'/workspace/bannon/work/Bannon-game/assets/moves/2k26/'
mm=json.load(open(B+'animit-move-map.json'))['rows']
cm=json.load(open(B+'animit-clip-map.json'))['rows']
gate=json.load(open(H+'/workspace/m-endorphin-source-physics-dec17/gate_all_results.json'))
cat={}
for r in mm: cat.setdefault(r['motion_id'],r['cat'])
KEYS=['tired','exhaust','stamina','fatigue','hurt','winded','gassed','dazed','groggy','collapse','stay down','crawl']
named=[]
for r in mm:
    hits=[k for k in KEYS if k in r['name'].lower()]
    if hits: named.append(dict(source='animit-move-map',name=r['name'],motion_id=r['motion_id'],cat=r['cat'],
        clip_status=r['clip_status'],clip_records=r['clip_records'],clip_hashes=r['clip_hashes'],keywords=hits))
reg_named=[dict(source='registry2480',name=g['name'],key=g['key']) for g in gate
           if any(k in g['name'].lower() for k in KEYS)]
def state(y): return 'down' if y<0.45 else 'low' if y<0.75 else 'up'
def mot(k):
    m=re.match(r'motion_(\d+)_',k); return int(m.group(1)) if m else None
paired=[g for g in gate if g.get('paired')]
rows=[]
for g in paired:
    m=g['metrics']; mo=mot(g['key'])
    rows.append(dict(key=g['key'],name=g['name'],motion_id=mo,cat=cat.get(mo,'unknown'),frames=g['frames'],
        a_clip=g['source_clips']['a'],d_clip=g['source_clips']['d'],
        a_start=state(m['pelvis_y0']),d_start=state(m['d_pelvis_y0']),
        a_end=state(m['pelvis_y_end']),d_end=state(m['d_pelvis_y_end']),
        a_pelvis_y0=m['pelvis_y0'],a_pelvis_y_end=m['pelvis_y_end'],
        d_pelvis_y0=m['d_pelvis_y0'],d_pelvis_y_end=m['d_pelvis_y_end'],
        gate_pass=not g['fails'],fails=';'.join(g['fails'])))
groups=collections.defaultdict(list)
for r in rows:
    if r['motion_id'] is not None: groups[(r['motion_id'],r['name'])].append(r)
# full-length branch = both start up; fresh = A up/D down end; tired stay-down = A down/D down end (registry a/d labels as recorded; note Pedigree3 label swap found)
fresh_tired=[]
for (mo,name),v in sorted(groups.items()):
    full=[r for r in v if r['a_start']=='up' and r['d_start']=='up']
    fresh=[r for r in full if r['a_end']=='up' and r['d_end']=='down']
    tired=[r for r in full if r['a_end']=='down' and r['d_end']=='down']
    if fresh and tired:
        fresh_tired.append(dict(motion_id=mo,name=name,cat=cat.get(mo,'unknown'),
            fresh=[{k:r[k] for k in ('key','frames','gate_pass','fails','a_clip','d_clip')} for r in fresh],
            tired_stay_down=[{k:r[k] for k in ('key','frames','gate_pass','fails','a_clip','d_clip')} for r in tired]))
summary=dict(
  named_bank=named, named_registry=reg_named,
  registry_total=len(gate), paired=len(paired), singles=sum(1 for g in gate if g.get('status')=='ok' and not g.get('paired')),
  end_state_census=dict(collections.Counter((r['a_end'],r['d_end']) for r in rows)),
  end_state_by_cat={c:dict(collections.Counter((r['a_end'],r['d_end']) for r in rows if r['cat']==c))
                    for c in sorted({r['cat'] for r in rows})},
  multi_branch_groups=sum(1 for v in groups.values() if len(v)>1),
  fresh_vs_tired_groups=len(fresh_tired),
  fresh_vs_tired_by_cat=dict(collections.Counter(x['cat'] for x in fresh_tired)),
  fresh_vs_tired_gatepass_both=sum(1 for x in fresh_tired
      if any(r['gate_pass'] for r in x['fresh']) and any(r['gate_pass'] for r in x['tired_stay_down'])),
  fresh_vs_tired=fresh_tired)
# counter keys to str
def fix(o):
    if isinstance(o,dict): return {str(k):fix(v) for k,v in o.items()}
    if isinstance(o,list): return [fix(x) for x in o]
    return o
json.dump(fix(summary),open(OUT+'/tired_census.json','w'),indent=1)
with open(OUT+'/tired_census.csv','w',newline='') as f:
    w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)
with open(OUT+'/fresh_vs_tired.csv','w',newline='') as f:
    w=csv.writer(f); w.writerow(['motion_id','name','cat','branch','key','frames','gate_pass','fails','a_clip','d_clip'])
    for x in fresh_tired:
        for br in ('fresh','tired_stay_down'):
            for r in x[br]: w.writerow([x['motion_id'],x['name'],x['cat'],br,r['key'],r['frames'],r['gate_pass'],r['fails'],r['a_clip'],r['d_clip']])
print('named bank',len(named)); [print(' ',n) for n in named]
print('named registry',reg_named)
print('paired',len(paired),'end census',summary['end_state_census'])
print('by cat',{c:summary['end_state_by_cat'][c] for c in summary['end_state_by_cat']})
print('multi groups',summary['multi_branch_groups'],'fresh-vs-tired groups',len(fresh_tired),
      summary['fresh_vs_tired_by_cat'],'gatepass both',summary['fresh_vs_tired_gatepass_both'])
for x in fresh_tired[:20]: print(x['motion_id'],x['name'],x['cat'],'fresh',[(r['frames'],r['gate_pass']) for r in x['fresh']],'tired',[(r['frames'],r['gate_pass']) for r in x['tired_stay_down']])
