import os,sys,json
import multiprocessing as mp
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-fixbroken-dec19'
sys.path.insert(0,OUT);import fixlib as F
guides=json.load(open(OUT+'/guides_corrected_fixbroken.json'))
def one(item):
    key,g=item
    if g['params'] is not None:return key,g['params']
    try:
        r=dict(key=key,name=g['name'],mode=g['mode_recorded'],source_clips=g['source_clips'])
        forms,params,meta,CA,CB=F.all_forms(r,need_anim=True)
        return key,params.get(g['formulation'])
    except Exception as e:return key,dict(error=repr(e)[:140])
if __name__=='__main__':
    items=[(k,g) for k,g in guides.items() if g['params'] is None]
    print('fill',len(items))
    with mp.Pool(6) as p:out=p.map(one,items,chunksize=4)
    bad=0
    for k,params in out:
        guides[k]['params']=params
        if not params or 'error' in params:bad+=1;print('bad',k,params)
    json.dump(guides,open(OUT+'/guides_corrected_fixbroken.json','w'),indent=1)
    print('guides',len(guides),'bad',bad)
