#!/usr/bin/env python3
"""Created-tired batch wave 1: all 227 gate-pass fresh up/down candidates.
Source core intact through splice (landing/impact), then diverse donor tired
segment (both-down lay-out / collapse stay-down / pin-cover / delayed get-up),
per-frame orientation-locked to source landing yaw; spin ONLY if yaw_physics
trigger fires from measured source landing yaw rate. CREATED-VARIANT labelled;
stamina trigger is OUR system (no 2K stamina values held). Procedural bodies.
"""
import os,sys,json,math,csv,collections
import numpy as np
H=os.path.expanduser('~');OUT=H+'/workspace/m-endorphin-created-tired-wave1-dec18'
sys.path.insert(0,H+'/workspace/m-endorphin-regression-dec17')
sys.path.insert(0,H+'/workspace/m-endorphin-tired-dec18')
sys.path.insert(0,H+'/workspace/m-endorphin-yaw-surfaces-tired-dec18')
sys.path.insert(0,H+'/workspace/m-endorphin-german-spin-dec18')
import audit843 as A
A.EC=OUT+'/exactcache/';os.makedirs(A.EC,exist_ok=True)
for fp in os.listdir(H+'/workspace/m-endorphin-tired-dec18/fetch'):
    if fp.endswith('.json'): A.FETCH[fp[:-5]]=H+'/workspace/m-endorphin-tired-dec18/fetch/'+fp
from yaw_physics import predict_spin
from build_spin import body_yaw, rotY_about

rows=list(csv.DictReader(open(H+'/workspace/m-endorphin-tired-dec18/tired_census.csv')))
CAND=[r for r in rows if r['gate_pass']=='True' and r['a_end']=='up' and r['d_end']=='down']
assert len(CAND)==227, len(CAND)

def sustained_down(ay,thr=0.30,win=30):
    for i in range(max(0,len(ay)-win)):
        if (ay[i:i+win]<thr).all(): return i
    return None

# ---------- donor pool ----------
donors=[]
for r in rows:
    if r['gate_pass']!='True': continue
    both_down = r['a_end']=='down' and r['d_end']=='down'
    delayed_src = r['a_end'] in ('up','low') and r['d_end']=='down' and r['a_start']=='down'
    collapse_src = r['a_end']=='up' and r['d_end']=='down' and r['a_start']=='up'
    if not (both_down or delayed_src or collapse_src): continue
    try:
        PA=A.exact_poses(r['a_clip']);PB=A.exact_poses(r['d_clip'])
    except Exception: continue
    n=min(len(PA),len(PB));PA,PB=PA[:n],PB[:n];ay=PA[:,0,1]
    sep_end=float(np.linalg.norm(PA[-1,0,[0,2]]-PB[-1,0,[0,2]]))
    sd=sustained_down(ay)
    if both_down and sd is not None and n-sd>=45:
        if sep_end<0.90 and 0.18<ay[-1]<0.65: typ='pin_cover'
        elif r['a_start']=='up' and sd>n*0.35: typ='collapse_stay_down'
        else: typ='both_down_layout'
        seg_start=sd
        if typ=='collapse_stay_down':
            up=np.where(ay[:sd]>0.72)[0]
            seg_start=int(up[-1]-8) if len(up) else sd
        donors.append(dict(type=typ,name=r['name'],cat=r['cat'],motion=r['motion_id'],
            a=r['a_clip'],d=r['d_clip'],seg_start=int(seg_start),seg_frames=int(n-seg_start),
            sep_end=round(sep_end,2),atk_y_end=round(float(ay[-1]),3),PA=PA,PB=PB))
    elif collapse_src and sd is not None and sd>n*0.15:
        down=np.where(ay[sd:]<0.35)[0]
        seg_end=sd+int(down[-1])+1 if len(down) else n
        up=np.where(ay[:sd]>0.72)[0]
        seg_start=int(up[-1]-8) if len(up) else sd
        if seg_end-seg_start>=60:
            donors.append(dict(type='collapse_stay_down',name=r['name'],cat=r['cat'],motion=r['motion_id'],
                a=r['a_clip'],d=r['d_clip'],seg_start=int(seg_start),seg_frames=int(seg_end-seg_start),
                sep_end=round(sep_end,2),atk_y_end=round(float(ay[seg_end-1]),3),PA=PA,PB=PB))
    elif delayed_src and sd is not None:
        # down portion before rise; segment = down hold (rise cut, labelled)
        down=np.where(ay[sd:]<0.35)[0]
        seg_end=sd+int(down[-1])+1 if len(down) else n
        if seg_end-sd>=45:
            donors.append(dict(type='delayed_getup',name=r['name'],cat=r['cat'],motion=r['motion_id'],
                a=r['a_clip'],d=r['d_clip'],seg_start=int(sd),seg_frames=int(seg_end-sd),
                sep_end=round(sep_end,2),atk_y_end=round(float(ay[seg_end-1]),3),PA=PA,PB=PB))
by_type=collections.defaultdict(list)
for d in donors: by_type[d['type']].append(d)
# diversify: sort by family then name, keep all; rotation index per type
for t in by_type: by_type[t].sort(key=lambda d:(d['name'] in ('TBD',''),d['cat'],d['name'],d['a']))
print('donors',{t:len(v) for t,v in by_type.items()},flush=True)
json.dump([{k:v for k,v in d.items() if k not in('PA','PB')} for d in donors],
          open(OUT+'/donor_pool.json','w'),indent=1)

PARENT={1:0,2:1,3:1,4:3,5:4,6:1,7:6,8:7,9:0,10:9,11:10,12:0,13:12,14:13}
PAIRS=[(1,2),(3,4),(4,5),(6,7),(7,8),(9,10),(10,11),(12,13),(13,14)]

def build_one(r, donor, splice, PA, PB):
    n=len(PA); after=n-splice
    seg=donor['PA'][donor['seg_start']:donor['seg_start']+donor['seg_frames']]
    idx=np.linspace(0,len(seg)-1,after);i0=np.floor(idx).astype(int)
    i1=np.minimum(i0+1,len(seg)-1);fr=(idx-i0)[:,None,None]
    don=seg[i0]*(1-fr)+seg[i1]*fr
    # yaw-align donor start to target splice yaw
    ang=body_yaw(PA,splice)-body_yaw(seg,0)
    c,sn=math.cos(ang),math.sin(ang);xz=don[:,:,[0,2]]-seg[0,0,[0,2]]
    don[:,:,[0,2]]=np.stack([c*xz[...,0]-sn*xz[...,1],sn*xz[...,0]+c*xz[...,1]],axis=-1)+seg[0,0,[0,2]]
    # anchor: pelvis XZ at splice; collapse preserves donor drift, down types stiction-anchored
    if donor['type']=='collapse_stay_down':
        drift=don[:,0,[0,2]]-don[0,0,[0,2]]
        don[:,:,[0,2]]+= (PA[splice,0,[0,2]]-don[0,0,[0,2]])
    else:
        don[:,:,[0,2]]+= (PA[splice,0,[0,2]]-don[0,0,[0,2]])
        don[:,:,[0,2]]-= (don[:,0,[0,2]]-PA[splice,0,[0,2]])[:,None,:]
    # yaw physics: measured source atk yaw rate around splice (rad/s)
    lo=splice;hi=min(n-1,splice+36)
    def supine(f):
        v=PA[f,1]-PA[f,0];return PA[f,0,1]<0.28 and math.hypot(v[0],v[2])>0.25
    while hi>lo+6 and not supine(hi): hi-=6
    dyaw=math.atan2(math.sin(body_yaw(PA,hi)-body_yaw(PA,lo)),math.cos(body_yaw(PA,hi)-body_yaw(PA,lo)))
    omega=float(dyaw/max(1,hi-lo)*60) if supine(lo) and supine(hi) else 0.0
    # unwrap guard
    if abs(omega)>6: omega=0.0
    pred=predict_spin(omega,0.15,'mat',0.16,0.26)
    delta_total=math.radians(pred['total_deg']) if pred['triggered'] else 0.0
    # per-frame orientation lock to splice yaw + earned delta ramp (friction profile)
    target_yaw=body_yaw(PA,splice)
    alpha=pred['alpha']
    tt=np.arange(after)/60.0
    if delta_total:
        T=abs(omega)/alpha if alpha else 0;tc=np.minimum(tt,T)
        dphi=np.copysign(np.abs(omega)*tc-0.5*alpha*tc*tc,omega)
    else: dphi=np.zeros(after)
    v=don[:,1]-don[:,0];vh=np.stack([v[:,0],v[:,2]],axis=1)
    small=np.linalg.norm(vh,axis=1)<0.08
    hip=don[:,9]-don[:,12];vh[small]=np.stack([hip[small,0],hip[small,2]],axis=1)
    dy=np.arctan2(vh[:,1],vh[:,0])
    w=np.where((don[:,0,1]<0.45)|(np.arange(after)>after*0.35),1.0,0.5)
    corr=np.arctan2(np.sin(target_yaw+dphi-dy),np.cos(target_yaw+dphi-dy))*w
    c,sn=np.cos(corr)[:,None],np.sin(corr)[:,None]
    xz=don[:,:,[0,2]]-don[:,0,[0,2]][:,None,:]
    don[:,:,[0,2]]=np.stack([c*xz[...,0]-sn*xz[...,1],sn*xz[...,0]+c*xz[...,1]],axis=-1)+don[:,0,[0,2]][:,None,:]
    # blend 50f from frozen splice pose
    CA=PA.copy();BL=min(50,after)
    for i in range(after):
        t=min(1.0,i/BL);w=t*t*(3-2*t)
        CA[splice+i]=PA[splice]*(1-w)+don[i]*w
    for i in range(BL):
        f=splice+i
        for j in range(1,15):
            p=PARENT[j];v=CA[f,j]-CA[f,p];L=np.linalg.norm(v)
            want=np.linalg.norm(don[i,j]-don[i,p])
            if L>1e-6: CA[f,j]=CA[f,p]+v/L*want
    CA[splice:,...,1]=np.maximum(CA[splice:,...,1],-0.05)
    # metrics / gates
    sep=np.linalg.norm(CA[:,0,[0,2]]-PB[:,0,[0,2]],axis=1)
    js_blend=float(np.linalg.norm(np.diff(CA[splice-1:splice+BL+1],axis=0),axis=2).max()*60) if splice>0 else 0
    dev=max(abs(np.linalg.norm(CA[splice+i,p]-CA[splice+i,q])-np.linalg.norm(PA[splice,p]-PA[splice,q]))
            for i in range(BL) for p,q in PAIRS)
    # yaw deviation of created aftermath end vs target (lock check, excl earned delta)
    end_yaw=body_yaw(CA,n-1); yaw_err=abs(math.degrees(math.atan2(
        math.sin(end_yaw-target_yaw-delta_total),math.cos(end_yaw-target_yaw-delta_total))))
    m=dict(splice_frame=int(splice),aftermath_frames=int(after),
        donor_type=donor['type'],donor_name=donor['name'],donor_cat=donor['cat'],
        donor_motion=donor['motion'],donor_a=donor['a'],donor_seg_start=donor['seg_start'],
        donor_seg_frames=donor['seg_frames'],donor_time_stretch=round(after/donor['seg_frames'],2),
        atk_y_splice=round(float(PA[splice,0,1]),3),atk_y_fresh_end=round(float(PA[-1,0,1]),3),
        atk_y_created_end=round(float(CA[-1,0,1]),3),def_y_end=round(float(PB[-1,0,1]),3),
        pelvis_sep_min_aftermath=round(float(sep[splice:].min()),3),
        pelvis_sep_end=round(float(sep[-1]),3),
        max_joint_speed_blend=round(js_blend,2),max_limb_len_dev_blend_m=round(float(dev),3),
        min_y_created=round(float(CA[...,1].min()),3),
        yaw_omega_measured_rad_s=round(omega,3),yaw_predicted_deg=round(pred['total_deg'],1),
        yaw_triggered=bool(pred['triggered']),yaw_applied_deg=round(math.degrees(delta_total),1),
        yaw_lock_end_err_deg=round(float(yaw_err),1))
    fails=[]
    if CA[-1,0,1]>0.40: fails.append('created_atk_not_down')
    if PB[-1,0,1]>0.45: fails.append('def_not_down')
    sep_floor=0.22 if donor['type']=='pin_cover' else 0.38
    if sep[splice:].min()<sep_floor: fails.append('pelvis_penetration_aftermath')
    if js_blend>20: fails.append('blend_joint_speed')
    if dev>0.13: fails.append('limb_len_dev')
    if CA[...,1].min()<-0.06: fails.append('below_floor')
    if after<60: fails.append('aftermath_too_short')
    if yaw_err>25: fails.append('orientation_lock')
    m['fails']=fails
    return CA,m

rot=collections.Counter()
results=[];proof={}
for ci,r in enumerate(CAND):
    try:
        PA=A.exact_poses(r['a_clip']);PB=A.exact_poses(r['d_clip'])
    except Exception as e:
        results.append(dict(key=r['key'],name=r['name'],cat_map_derived=r['cat'],file_label=None,label_status='unverified_map_derived_pending_file_label_gate',motion=r['motion_id'],
            status='FAIL',fails=['pose_load:'+repr(e)[:80]]));continue
    n=min(len(PA),len(PB));PA,PB=PA[:n],PB[:n];ay=PA[:,0,1];dy=PB[:,0,1]
    atk_lands_down = ay[int(n*.12):int(n*.95)].min()<0.40
    if atk_lands_down:
        lo,hi=int(n*.12),int(n*.92);mn=ay[lo:hi].min()
        splice=int(np.where(ay[lo:hi]<mn+0.06)[0][0])+lo
        if n-splice<70: splice=max(lo,n-140)
        base=['both_down_layout','pin_cover','delayed_getup','both_down_layout']
        if r['cat'] in('ground','grapple_front') and np.linalg.norm(PA[splice,0,[0,2]]-PB[splice,0,[0,2]])<1.05:
            base=['pin_cover','both_down_layout','delayed_getup','pin_cover']
        k=ci%4;pref=base[k:]+base[:k]+['collapse_stay_down']
    else:
        vel=-np.gradient(dy)*60;lo,hi=int(n*.08),int(n*.85)
        splice=int(np.argmax(vel[lo:hi]))+lo+14
        splice=min(splice,n-100);splice=max(splice,int(n*.15))
        pref=(['collapse_stay_down','delayed_getup','both_down_layout','pin_cover'] if ci%3 else ['delayed_getup','collapse_stay_down','both_down_layout','pin_cover'])
    best=None;attempts=0
    for typ in pref:
        pool=by_type.get(typ,[])
        if not pool: continue
        start=rot[typ]%len(pool)
        for k in range(min(len(pool),5)):
            donor=pool[(start+k)%len(pool)];attempts+=1
            CA,m=build_one(r,donor,splice,PA,PB)
            if best is None or len(m['fails'])<len(best[1]['fails']): best=(CA,m,donor)
            if not m['fails']:
                rot[typ]+=k+1;break
        if best and not best[1]['fails']: break
        rot[typ]+=1
    CA,m,donor=best
    entry=dict(key=r['key'],name=r['name'],cat_map_derived=r['cat'],file_label=None,label_status='unverified_map_derived_pending_file_label_gate',motion=r['motion_id'],
        a_clip=r['a_clip'],d_clip=r['d_clip'],frames=int(n),
        a_start=r['a_start'],d_start=r['d_start'],label='CREATED-VARIANT',
        status='PASS' if not m['fails'] else 'FAIL',attempts=attempts,**m)
    results.append(entry)
    if entry['status']=='PASS':
        proof[r['key']]=(CA,PB,PA,entry)
    if (ci+1)%10==0: print(ci+1,'pass',sum(1 for x in results if x['status']=='PASS'),flush=True)

# velocity subset: 1.3x delivery on up to 36 PASS across families (registry params)
vel=[];per=collections.Counter()
for e in results:
    if e['status']!='PASS' or per[e['cat_map_derived']]>=8: continue
    omega=e['yaw_omega_measured_rad_s']*1.3
    pred=predict_spin(omega,0.15/1.3,'mat',0.16,0.26)
    vel.append(dict(key=e['key'],name=e['name'],cat_map_derived=e['cat_map_derived'],file_label=None,label_status='unverified_map_derived_pending_file_label_gate',motion=e['motion'],
        variant='velocity_fast_1.3x',time_warp_core=round(1/1.3,3),
        impulse_scale=1.3,yaw_omega_rad_s=round(omega,3),
        yaw_predicted_deg=round(pred['total_deg'],1),yaw_triggered=bool(pred['triggered']),
        label='CREATED-VARIANT velocity (J scales with entry velocity; estimate)'))
    per[e['cat_map_derived']]+=1
    if len(vel)>=36: break

json.dump(results,open(OUT+'/created_tired_registry.json','w'),indent=1)
json.dump(vel,open(OUT+'/velocity_variants.json','w'),indent=1)
np.savez(OUT+'/proof_poses.npz',**{k.replace('/','_'):np.stack([v[0],v[1],v[2]]).astype(np.float32)
    for k,v in proof.items()})
summ={}
for cat in sorted(set(r['cat'] for r in CAND)):
    c=[x for x in results if x['cat_map_derived']==cat]
    summ[cat]=dict(candidates=len(c),created_pass=sum(1 for x in c if x['status']=='PASS'),
        fail=sum(1 for x in c if x['status']=='FAIL'))
summ['_total']=dict(candidates=len(results),
    created_pass=sum(1 for x in results if x['status']=='PASS'),
    fail=sum(1 for x in results if x['status']=='FAIL'),
    velocity_variants=len(vel),
    donor_types_used=dict(collections.Counter(x['donor_type'] for x in results if x['status']=='PASS')),
    yaw_triggered=sum(1 for x in results if x.get('yaw_triggered') and x['status']=='PASS'),
    fail_reasons=dict(collections.Counter(f for x in results for f in x.get('fails',[]))))
json.dump(summ,open(OUT+'/wave1_summary.json','w'),indent=1)
print(json.dumps(summ,indent=1))
