import sys, itertools, json
sys.path.insert(0,'/home/hatch/workspace/m-endorphin-resilient-dec19')
from ground_branch_selector import MatchState, select, resilient_check
kip_auto=0; total=0; branches={}
for stamina,damage,vh,vd,surf in itertools.product((.05,.3,.55,.8,.95,1.0),(0,.2,.5,.8,1.0),(.2,1.5,3.),(3.,5.,7.),('mat','floor','apron')):
    s=MatchState(stamina=stamina,damage=damage,v_horiz=vh,v_down=vd,surface=surf,asym=.5,dist_to_ropes_m=.6,near_apron=True,momentum=.8)
    for seed in range(4):
        r=select(s,seed=seed); total+=1; branches[r['branch']]=branches.get(r['branch'],0)+1
        if r['branch']=='kip_up': kip_auto+=1
# resilient probability sanity
trig=sum(resilient_check(MatchState(stamina=.9,damage=.1,resilient_flag=True,resilience=.8,no_sell_input=True),seed=i)['triggered'] for i in range(1000))
print(json.dumps(dict(total=total,kip_automatic=kip_auto,branches=branches,resilient_trigger_rate_1000=trig),indent=1))
assert kip_auto==0
