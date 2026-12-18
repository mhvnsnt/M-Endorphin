import json,glob,os,math,statistics
ROOT=os.path.expanduser('~/workspace/m-endorphin-batch/playable3d')
reg={}
for fp in sorted(glob.glob(ROOT+'/guides*.js')):
    s=open(fp).read()
    try: d=json.loads(s[s.index('={')+1:s.rindex('}')+1])
    except Exception: continue
    reg.update(d)
for k,v in reg.items():
    if 'j_opponent' in (v.get('alignment_mode') or '') and 'corr=identity' in (v.get('label') or '') or (v.get('gate') or {}).get('correction_applied')=='identity' and 'j_opponent' in (v.get('alignment_mode') or ''):
        fr=v['frames']
        if not fr[0].get('d'): continue
        if fr[0]['a']['pelvis'][1]<0.8 or fr[0]['d']['pelvis'][1]<0.8: continue
        if fr[-1]['d']['pelvis'][1]>0.4: continue
        if not (30<=len(fr)<=80): continue
        cds=[min(math.dist(f['a'][j],f['d'][kk]) for j in f['a'] for kk in f['d']) for f in fr]
        if statistics.median(cds)>0.25: continue
        print(k,v['name'],len(fr),round(statistics.median(cds),3))
