import json,math,copy,os,statistics
exec(open(os.path.expanduser('~/workspace/m-endorphin-exact-transform-dec17/test_root_yaw.py')).read().split('for sa,sd')[0])
def report(fr,label):
    cds=[min(math.dist(f['a'][j],f['d'][k]) for j in f['a'] for k in f['d']) for f in fr]
    f0=fr[0]; to=sub(f0['d']['pelvis'],f0['a']['pelvis'])
    print(label, 'face0',ang(facing(f0['a']),to),ang(facing(f0['d']),[-x for x in to]),
          'closest med',round(statistics.median(cds),3),'f10',round(cds[10],3),'f20',round(cds[20],3),'f30',round(cds[30],3),
          'dPel end',[round(x,2) for x in fr[-1]['d']['pelvis']],'aPel end',[round(x,2) for x in fr[-1]['a']['pelvis']])
    for i in [0,10,20,30,40]:
        f=fr[i]; to=sub(f['d']['pelvis'],f['a']['pelvis'])
        print(' ',i,'sep',round(math.dist(f['a']['pelvis'],f['d']['pelvis']),2),
              'faceA->D',ang(facing(f['a']),to),'faceD->A',ang(facing(f['d']),[-x for x in to]),
              'dY',round(f['d']['pelvis'][1],2))
report(g['frames'],'AS-IS')
# D rot180 about current pelvis each frame
fr=copy.deepcopy(g['frames'])
for f in fr:
    piv=f['d']['pelvis']
    f['d']={j:rotY(p,piv,math.pi) for j,p in f['d'].items()}
report(fr,'D ROT180 CURRENT PELVIS')
# A rot180 current
fr=copy.deepcopy(g['frames'])
for f in fr:
    piv=f['a']['pelvis']
    f['a']={j:rotY(p,piv,math.pi) for j,p in f['a'].items()}
report(fr,'A ROT180 CURRENT PELVIS')
# root yaw per frame about current pelvis, both signs
for s in (1,-1):
    fr=copy.deepcopy(g['frames'])
    for f in fr:
        frame=f['t']*60
        piv=f['a']['pelvis']; f['a']={j:rotY(p,piv,s*yaw_at(YA,frame)) for j,p in f['a'].items()}
        piv=f['d']['pelvis']; f['d']={j:rotY(p,piv,s*yaw_at(YD,frame)) for j,p in f['d'].items()}
    report(fr,f'ROOT YAW CURRENT sign={s}')
# root yaw delta from frame0 (reorientation only)
for s in (1,-1):
    fr=copy.deepcopy(g['frames']); ya0=yaw_at(YA,0); yd0=yaw_at(YD,0)
    for f in fr:
        frame=f['t']*60
        piv=f['a']['pelvis']; f['a']={j:rotY(p,piv,s*(yaw_at(YA,frame)-ya0)) for j,p in f['a'].items()}
        piv=f['d']['pelvis']; f['d']={j:rotY(p,piv,s*(yaw_at(YD,frame)-yd0)) for j,p in f['d'].items()}
    report(fr,f'ROOT YAW DELTA CURRENT sign={s}')
