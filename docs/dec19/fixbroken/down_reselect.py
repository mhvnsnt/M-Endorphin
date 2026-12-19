import os,sys,json,re,collections
import multiprocessing as mp
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-fixbroken-dec19'
sys.path.insert(0,OUT);import fixlib as F
tri=json.load(open(H+'/workspace/m-endorphin-moreperfect-dec18/triage.json'))
def motion(k):
    m=re.match(r'(?:motion_|lariat_motion|reversal_motion)(\d+)',k);return m.group(1) if m else None
targets=['motion_1283_21DB2338_8173D730','motion_1285_BA814581_03DADD78','motion_1287_7269AFF4_26B4740C','motion_1289_642717F8_C42683FF','motion_33031_85CF3D4E_4FECA067','motion_50429_3A6C16CE_3294F0E8','motion_50679_750B2ACE_BB2A10B6']
def one(r):
    try:
        forms,params,meta,CA,CB=F.all_forms(r,need_anim=True)
        best=None
        for k,(a,b) in forms.items():
            dm=F.down_metrics(a,b);df=F.down_fails(dm)
            if best is None or len(df)<len(best[2]):best=(k,dm,df)
        return dict(key=r['key'],name=r['name'],frames=r['frames'],mode=r['mode'],best_form=best[0],down=best[1],down_fails=best[2])
    except Exception as e:return dict(key=r['key'],error=repr(e)[:140])
if __name__=='__main__':
    out={}
    for tk in targets:
        t=[r for r in tri if r['key']==tk][0]
        cands=[c for c in tri if c['key']!=tk and c['paired'] and not c['evidence_fails']
               and motion(c['key'])==motion(tk) and c['name']==t['name']
               and c['metrics'].get('pelvis_y_end',9)<0.45 and c['metrics'].get('d_pelvis_y_end',9)<0.45]
        print(tk,t['name'],'candidates',len(cands),flush=True)
        with mp.Pool(6) as p:res=p.map(one,cands,chunksize=2) if cands else []
        out[tk]=res
        for r in res:print(' ',r)
    json.dump(out,open(OUT+'/down_reselect.json','w'),indent=1)
