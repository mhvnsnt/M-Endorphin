import json,math,copy,os,statistics
exec(open(os.path.expanduser('~/workspace/m-endorphin-exact-transform-dec17/test_root_yaw.py')).read().split('for sa,sd')[0])
def report(fr,label):
    cds=[min(math.dist(f['a'][j],f['d'][k]) for j in f['a'] for k in f['d']) for f in fr]
    f0=fr[0]; to=sub(f0['d']['pelvis'],f0['a']['pelvis'])
    print(label,'face0',ang(facing(f0['a']),to),ang(facing(f0['d']),[-x for x in to]),
          'closest med',round(statistics.median(cds),3),'f10',round(cds[10],3),'f20',round(cds[20],3),'f30',round(cds[30],3),
          'sep0',round(math.dist(f0['a']['pelvis'],f0['d']['pelvis']),2),
          'sep20',round(math.dist(fr[20]['a']['pelvis'],fr[20]['d']['pelvis']),2))
# A root yaw about origin, D root yaw about origin
for s in (1,-1):
    fr=copy.deepcopy(g['frames'])
    for f in fr:
        frame=f['t']*60
        f['a']={j:rotY(p,[0,0,0],s*yaw_at(YA,frame)) for j,p in f['a'].items()}
        f['d']={j:rotY(p,[0,0,0],s*yaw_at(YD,frame)) for j,p in f['d'].items()}
    report(fr,f'ROOT YAW ABOUT ORIGIN sign={s}')
# A rot180 about origin constant, D identity
fr=copy.deepcopy(g['frames'])
for f in fr: f['a']={j:rotY(p,[0,0,0],math.pi) for j,p in f['a'].items()}
report(fr,'A ROT180 ORIGIN CONST')
# D rot180 current pelvis (reference)
fr=copy.deepcopy(g['frames'])
for f in fr:
    piv=f['d']['pelvis']; f['d']={j:rotY(p,piv,math.pi) for j,p in f['d'].items()}
report(fr,'D ROT180 CURRENT PELVIS')
# A root delta about origin + initial 180, D root delta about origin
for s in (1,-1):
    fr=copy.deepcopy(g['frames'])
    for f in fr:
        frame=f['t']*60
        f['a']={j:rotY(p,[0,0,0],math.pi+s*(yaw_at(YA,frame)-yaw_at(YA,0))) for j,p in f['a'].items()}
        f['d']={j:rotY(p,[0,0,0],s*(yaw_at(YD,frame)-yaw_at(YD,0))) for j,p in f['d'].items()}
    report(fr,f'INIT180 A + ROOT DELTA ORIGIN sign={s}')
