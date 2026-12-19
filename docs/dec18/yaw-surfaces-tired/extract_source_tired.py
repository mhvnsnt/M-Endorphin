#!/usr/bin/env python3
"""Extract SOURCE tired lay-out branches (both down, attacker starts up,
gate-pass) from source-exact guides. Labelled SOURCE-TIRED vs created."""
import os, json, glob
import numpy as np
H = os.path.expanduser('~'); OUT = H + '/workspace/m-endorphin-yaw-surfaces-tired-dec18'
JOINTS = ['pelvis','chest','head','shL','elL','haL','shR','elR','haR',
          'hipL','kneeL','footL','hipR','kneeR','footR']
WANT = {  # a_clip prefix -> (name, family, way 2K does tired)
 '2E01D4E2': ('Corkscrew Axe Kick','dive','dive lay-out: lands down, stays down'),
 'DBAB25B0': ('Slapjack','strike_stand','strike lay-out: attacker down with defender'),
 'DF3EC60E': ('Running Knee Strike 6','corner','corner strike both-down'),
 'B4085200': ('Cave-In','grapple_front','grapple both-down finish'),
 '97D8E0AB': ('Rolling Pin','ground','ground/pin both-down'),
}
found = {}
for fp in sorted(glob.glob(H + '/workspace/m-endorphin-source-physics-dec17/guides_source_all_part*.js')):
    txt = open(fp).read()
    js = txt[txt.index('=')+1:].rstrip().rstrip(';')
    data = json.loads(js)
    for key, g in data.items():
        sc = g.get('source_clips') or {}
        a = (sc.get('a') or '')[:8]
        if a in WANT and a not in found:
            frames = g['frames']
            PA = np.array([[f['a'][j] for j in JOINTS] for f in frames], float)
            PB = np.array([[f['d'][j] for j in JOINTS] for f in frames], float)
            # guides are 30Hz; upsample x2 to 60Hz timeline
            def up(P):
                idx = np.linspace(0, len(P)-1, len(P)*2)
                i0 = np.floor(idx).astype(int); i1 = np.minimum(i0+1, len(P)-1)
                fr = (idx-i0)[:,None,None]
                return P[i0]*(1-fr) + P[i1]*fr
            PA, PB = up(PA), up(PB)
            name, fam, way = WANT[a]
            found[a] = dict(name=name, family=fam, way=way, key=key,
                            frames=len(PA), a_pelvis_y_end=float(PA[-1,0,1]),
                            d_pelvis_y_end=float(PB[-1,0,1]),
                            pelvis_sep_end=float(np.linalg.norm(PA[-1,0]-PB[-1,0])))
            np.savez(f"{OUT}/source_tired_{a}.npz", atk=PA.astype(np.float32), def_=PB.astype(np.float32))
            print(json.dumps(found[a]))
print('found', len(found), 'of', len(WANT))
json.dump(found, open(OUT+'/source_tired.json','w'), indent=1)
