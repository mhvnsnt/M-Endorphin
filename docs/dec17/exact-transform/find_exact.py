import json,glob,os
ROOT=os.path.expanduser('~/workspace/m-endorphin-batch/playable3d')
reg={}
for fp in sorted(glob.glob(ROOT+'/guides*.js')):
    s=open(fp).read()
    try: d=json.loads(s[s.index('={')+1:s.rindex('}')+1])
    except Exception: continue
    reg.update(d)
want=['Spear 4','Clothesline 14','Hip Toss 1','Scoop Slam 2','Monster Plex 1','Clothesline 18','Snapmare & Big Boot','Running Lariat','Triple Clotheslines','Waist Lock Grab','Running Forearm Smash 3','619','Spinebuster 15']
for k,v in reg.items():
    if v.get('name') in want and v['frames'][0].get('d'):
        print(k,v['name'],v.get('alignment_mode'),(v.get('gate') or {}).get('correction_applied'),v.get('label','')[:90],len(v['frames']))
