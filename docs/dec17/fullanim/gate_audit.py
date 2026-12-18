import json,os,math
HOME=os.path.expanduser('~')
rb=open(HOME+'/workspace/m-endorphin-exact-rebuild-dec17/guides_exact_rebuilt.js').read()
reg=json.loads(rb[rb.index('={')+1:rb.rindex('}')+1])
recs=json.load(open(HOME+'/workspace/m-endorphin-exact-rebuild-dec17/rebuild_registry.json'))
clean=[r for r in recs if r.get('clean') and r['key'] in reg]
print('clean',len(clean))
full=0;pen=[];inward=[]
for r in clean:
 g=reg[r['key']];fr=g['frames']
 # completeness: end settled (max joint vel last step <1.5) and defender end down or standing
 dt=fr[-1]['t']-fr[-2]['t']
 va=max(math.dist(fr[-1]['a'][j],fr[-2]['a'][j]) for j in fr[-1]['a'])/dt
 vd=max(math.dist(fr[-1]['d'][j],fr[-2]['d'][j]) for j in fr[-1]['d'])/dt
 if va<1.5 and vd<1.5: full+=1
 # pelvis penetration: sep<0.42 with similar height
 mp=0
 for f in fr:
  a=f['a']['pelvis'];d=f['d']['pelvis']
  if abs(a[1]-d[1])<.55:
   sep=math.hypot(a[0]-d[0],a[2]-d[2]);mp=max(mp,.42-sep)
 pen.append(mp)
 # inward slide: defender pelvis XZ travel after first pelvisY<0.45 toward attacker end pos
 idx=[i for i,f in enumerate(fr) if f['d']['pelvis'][1]<.45]
 if idx:
  i0=idx[0];p0=fr[i0]['d']['pelvis'];p1=fr[-1]['d']['pelvis']
  inward.append(math.hypot(p1[0]-p0[0],p1[2]-p0[2]))
print('full-segment settled-end pass',full,'/',len(clean))
print('pelvis penetration >0:',sum(1 for x in pen if x>0),'max',round(max(pen),3),'median max-pen',round(sorted(pen)[len(pen)//2],3))
print('down moves',len(inward),'post-fall travel <=0.10m',sum(1 for x in inward if x<=.10),'median',round(sorted(inward)[len(inward)//2],3) if inward else None)
json.dump(dict(clean=len(clean),full_settled=full,pen_moves=sum(1 for x in pen if x>0),pen_max=max(pen),
 down=len(inward),postfall_le_010=sum(1 for x in inward if x<=.10)),open(HOME+'/workspace/m-endorphin-fullanim-dec17/gate_audit.json','w'),indent=1)
