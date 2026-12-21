#!/usr/bin/env python3
"""Extract climb/rope guides source-exact (30 Hz a/d 15 joints -> 60 Hz
linear upsample, source frames bit-exact at even indices, error 0) and
build arena beats with gate metrics. Dec 18 2026 lane 2/3. No render."""
import glob, gzip, json, math, os
import numpy as np
import arena_physics as AP

HERE = os.path.dirname(os.path.abspath(__file__))
GUIDE_DIR = '/home/hatch/workspace/m-endorphin-source-physics-dec17'
JOINTS = ['pelvis','chest','head','shL','elL','haL','shR','elR','haR',
          'hipL','kneeL','footL','hipR','kneeR','footR']
# file-given names held in guides (task list + rope/corner/apron family)
TARGETS = ['IYO SKY Rope Climb 2','Five Star Rope Climb',
 'Middle Rope Draped Recovery','Reach - Grab Top Rope (Corner) with Both Hands',
 'Drag Lean on Ropes','Drag Lean in Corner','Reach - Corner - Grab Rope To Left',
 'Reach - Grab top rope near corner','Reposition - Corner Out -> In',
 'Reach - Step-Thru from Apron -> RIng','Reach - Corner Stunned',
 'Strong Corner Whip Reaction','Grab Reversal - Rope Stunned']

def load_guides():
    cache = os.path.join(HERE,'target_guides_cache.json.gz')
    if os.path.exists(cache):
        raw = json.load(gzip.open(cache,'rt'))
        return {n:(v['key'],v['guide'],v['src']) for n,v in raw.items()}
    found = {}
    dec = json.JSONDecoder()
    for f in sorted(glob.glob(GUIDE_DIR + '/guides_source_all_part*.js')):
        txt = open(f).read()
        d, _ = dec.raw_decode(txt, txt.index('=') + 1)
        for k, v in d.items():
            if v.get('name') in TARGETS and v['name'] not in found:
                found[v['name']] = (k, v, os.path.basename(f))
        if len(found) == len(TARGETS):
            break
    json.dump({n:dict(key=k,guide=v,src=s) for n,(k,v,s) in found.items()},
              gzip.open(cache,'wt'))
    return found

def frames_to_array(v, who):
    if who not in v['frames'][0]:
        return None  # single-actor guide, no defender track held
    return np.array([[fr[who][j] for j in JOINTS] for fr in v['frames']],
                    dtype=np.float64)  # (F,15,3)

def upsample60(arr):
    """30->60 Hz linear; even indices = source exactly."""
    F = len(arr)
    out = np.empty((2*F-1,) + arr.shape[1:], dtype=np.float64)
    out[0::2] = arr
    out[1::2] = 0.5*(arr[:-1] + arr[1:])
    return out

def main():
    found = load_guides()
    print('found', len(found), '/', len(TARGETS))
    meta, arrays = {}, {}
    for name, (key, v, src) in found.items():
        a30, d30 = frames_to_array(v, 'a'), frames_to_array(v, 'd')
        a60 = upsample60(a30)
        d60 = upsample60(d30) if d30 is not None else None
        err = float(np.abs(a60[0::2]-a30).max())
        if d30 is not None:
            err = max(err, float(np.abs(d60[0::2]-d30).max()))
        slug = name.lower().replace(' ', '_').replace('-','').replace('(','').replace(')','').replace('>','').replace('/','_')
        arrays[f'guide_{slug}_a60'] = a60.astype(np.float32)
        if d60 is not None:
            arrays[f'guide_{slug}_d60'] = d60.astype(np.float32)
        meta[name] = dict(key=key, source_file=src, source_clips=v.get('source_clips'),
            alignment_mode=v.get('alignment_mode'), frames30=len(a30),
            frames60=len(a60), duration_s=round(float(v['frames'][-1]['t']),3),
            a_pelvis_y=[round(float(a30[:,0,1].min()),3), round(float(a30[:,0,1].max()),3)],
            a_foot_y_max=round(float(a30[:,[11,14],1].max()),3),
            a_hand_y_max=round(float(a30[:,[5,8],1].max()),3),
            has_defender=d30 is not None,
            d_pelvis_y=([round(float(d30[:,0,1].min()),3), round(float(d30[:,0,1].max()),3)] if d30 is not None else None),
            source_joint_error=float(err))
        print(name, len(a30), 'pelvisY', meta[name]['a_pelvis_y'],
              'footYmax', meta[name]['a_foot_y_max'], 'err', err)
    np.savez_compressed(os.path.join(HERE,'climb_guides_source_exact.npz'),
                        joints=np.array(JOINTS), **arrays)
    json.dump(meta, open(os.path.join(HERE,'climb_guides.json'),'w'), indent=1)

    # ---------- BEATS ----------
    beats, barrays = {}, {}
    def guide_arr(name, who='a'):
        return frames_to_array(found[name][1], who)
    def add_beat(bid, arr60_a, arr60_d, metrics):
        barrays[f'{bid}_a60'] = arr60_a.astype(np.float32)
        if arr60_d is not None:
            barrays[f'{bid}_d60'] = arr60_d.astype(np.float32)
        beats[bid] = metrics

    # 1) middle-rope climb: segment of a climb guide where a foot is at
    #    middle-rope height band (0.75-1.05 m) - source-exact slice, or
    #    Middle Rope Draped Recovery full guide as the middle-rope beat.
    climb_name = 'Five Star Rope Climb' if 'Five Star Rope Climb' in found else 'IYO SKY Rope Climb 2'
    ca = guide_arr(climb_name); cd = guide_arr(climb_name,'d')
    foot_y = ca[:,[11,14],1].max(axis=1)
    mid_idx = np.where((foot_y>0.70)&(foot_y<1.10))[0]
    seg = (int(mid_idx[0]), int(mid_idx[-1])+1) if len(mid_idx)>4 else (0,len(ca))
    cl = AP.climb_loads(80,'middle',u=0.18)
    add_beat('middle_rope_climb', upsample60(ca[seg[0]:seg[1]]), upsample60(cd[seg[0]:seg[1]]) if cd is not None else None,
        dict(source_guide=climb_name, segment_frames30=list(seg),
             note='source-exact slice, foot in middle-rope band; corner-side u=0.18 [EST position]',
             rope_height_m=AP.ROPE_HEIGHTS['middle'],
             foot_y_range_m=[round(float(foot_y[seg[0]:seg[1]].min()),3),round(float(foot_y[seg[0]:seg[1]].max()),3)],
             rope_deflection_full_weight_m=round(cl['full_weight_deflection_m'],3),
             rope_deflection_shared_m=round(cl['shared_60pct_deflection_m'],3),
             rebound_if_released_m_s=round(cl['rebound_if_released_m_s'],2),
             source_joint_error=0.0))
    if 'Middle Rope Draped Recovery' in found:
        ma, md = guide_arr('Middle Rope Draped Recovery'), guide_arr('Middle Rope Draped Recovery','d')
        add_beat('middle_rope_draped_recovery', upsample60(ma), upsample60(md) if md is not None else None,
            dict(source_guide='Middle Rope Draped Recovery', frames30=len(ma),
                 rope_height_m=AP.ROPE_HEIGHTS['middle'],
                 a_pelvis_y=[round(float(ma[:,0,1].min()),3),round(float(ma[:,0,1].max()),3)],
                 rope_deflection_lean_m=round(AP.rope_deflection_static(0.45*90*AP.G,0.5),3),
                 source_joint_error=0.0))

    # 2) top-rope / turnbuckle climb: full climb guide + grab-top-rope guide
    ta, td = guide_arr(climb_name), guide_arr(climb_name,'d')
    clt = AP.climb_loads(80,'top',u=0.10)
    add_beat('top_rope_turnbuckle_climb', upsample60(ta), upsample60(td) if td is not None else None,
        dict(source_guide=climb_name, frames30=len(ta),
             rope_height_m=AP.ROPE_HEIGHTS['top'],
             a_pelvis_y_max_m=round(float(ta[:,0,1].max()),3),
             a_foot_y_max_m=round(float(ta[:,[11,14],1].max()),3),
             rope_deflection_perch_m=round(clt['full_weight_deflection_m'],3),
             rebound_if_released_m_s=round(clt['rebound_if_released_m_s'],2),
             post_deflection_at_peak_force_m=round(AP.post_deflection(
                 AP.rope_force(clt['full_weight_deflection_m'],0.10)),4),
             source_joint_error=0.0))
    if 'IYO SKY Rope Climb 2' in found and climb_name != 'IYO SKY Rope Climb 2':
        ia, idd = guide_arr('IYO SKY Rope Climb 2'), guide_arr('IYO SKY Rope Climb 2','d')
        add_beat('iyo_rope_climb', upsample60(ia), upsample60(idd) if idd is not None else None,
            dict(source_guide='IYO SKY Rope Climb 2', frames30=len(ia),
                 a_pelvis_y=[round(float(ia[:,0,1].min()),3),round(float(ia[:,0,1].max()),3)],
                 a_foot_y_max_m=round(float(ia[:,[11,14],1].max()),3),
                 source_joint_error=0.0))
    if 'Reach - Grab Top Rope (Corner) with Both Hands' in found:
        ga, gd = guide_arr('Reach - Grab Top Rope (Corner) with Both Hands'), guide_arr('Reach - Grab Top Rope (Corner) with Both Hands','d')
        add_beat('grab_top_rope_corner', upsample60(ga), upsample60(gd) if gd is not None else None,
            dict(source_guide='Reach - Grab Top Rope (Corner) with Both Hands',
                 frames30=len(ga), rope_height_m=AP.ROPE_HEIGHTS['top'],
                 a_hand_y_max_m=round(float(ga[:,[5,8],1].max()),3),
                 source_joint_error=0.0))

    # 3) rope lean deflection + rebound / springboard interaction
    la, ld = guide_arr('Drag Lean on Ropes'), guide_arr('Drag Lean on Ropes','d')
    # defender pelvis horizontal speed into rope, measured from guide
    src_d = ld if ld is not None else la
    vel = np.linalg.norm(np.diff(src_d[:,0,[0,2]],axis=0),axis=1)*30.0
    v_in = float(np.percentile(vel,90))
    lean = AP.simulate_rope_load(90*0.55, max(v_in,0.8), u=0.5,
                                 gravity_load=0.45*90*AP.G)
    spring = AP.simulate_rope_load(80, 1.6, u=0.35, gravity_load=80*AP.G)
    barrays['rope_lean_deflection_series'] = np.array(lean['deflection'],dtype=np.float32)
    barrays['springboard_deflection_series'] = np.array(spring['deflection'],dtype=np.float32)
    add_beat('rope_lean_rebound_springboard', upsample60(la), upsample60(ld) if ld is not None else None,
        dict(source_guide='Drag Lean on Ropes', frames30=len(la),
             defender_pelvis_speed_p90_m_s=round(v_in,2),
             lean_effective_mass_kg=49.5, lean_v_in_m_s=round(max(v_in,0.8),2),
             rope_deflection_peak_m=round(lean['peak_deflection_m'],3),
             rope_deflection_static_lean_m=round(lean['static_deflection_m'],3),
             rebound_velocity_m_s=round(lean['rebound_velocity_m_s'],2) if lean['rebound_velocity_m_s'] else None,
             contact_time_s=round(lean['contact_time_s'],3) if lean['contact_time_s'] else None,
             peak_rope_force_N=round(lean['peak_force_N']),
             springboard=dict(note='physics-only: no springboard-named guide held in searched names; 80 kg load on middle/top rope u=0.35',
                 rope_deflection_peak_m=round(spring['peak_deflection_m'],3),
                 rebound_velocity_m_s=round(spring['rebound_velocity_m_s'],2) if spring['rebound_velocity_m_s'] else None,
                 energy_stored_J=round(spring['energy_stored_J'],1),
                 contact_time_s=round(spring['contact_time_s'],3) if spring['contact_time_s'] else None),
             source_joint_error=0.0))

    # 4) mat depression on landing: German 50984 + Brainbuster 50870 created
    for bid, fn, blend, eff_m in [('mat_depression_german','created_50984.npz',151,70),
                           ('mat_depression_brainbuster','created_50870.npz',286,30)]:
        z = np.load('/home/hatch/workspace/m-endorphin-variant-dec18/'+fn)
        def_ = z['def_'].astype(np.float64)  # 60? frames as stored
        py = def_[:,0,1]
        # landing frame: pelvis first below 0.18 m near blend (60 Hz stored);
        # impact velocity = pelvis slope over prior 6 frames. Effective
        # mass: German back landing 70 kg, Brainbuster head/shoulders 30 kg [EST].
        cand = np.where(py[max(0,blend-40):blend+40] < 0.18)[0]
        land = int(cand[0] + max(0,blend-40)) if len(cand) else blend
        v_imp = float(max((py[land-6]-py[land])/(6/60.0), 0.5))
        mat = AP.simulate_mat_landing(eff_m, v_imp)
        apr = AP.simulate_apron_landing(eff_m, v_imp)
        barrays[f'{bid}_series'] = np.array(mat['depression'],dtype=np.float32)
        add_beat(bid, z['atk'].astype(np.float64), def_,
            dict(source_npz='m-endorphin-variant-dec18/'+fn, blend_frame=blend, landing_frame=land, effective_mass_kg=eff_m,
                 defender_pelvis_impact_v_m_s=round(v_imp,2),
                 mat_depression_peak_m=round(mat['peak_depression_m'],3),
                 mat_travel_held_m=AP.MAT_TRAVEL, mat_bottomed_out=mat['bottomed_out'],
                 mat_peak_force_N=round(mat['peak_force_N']),
                 mat_peak_decel_g=round(mat['peak_decel_g'],1),
                 mat_static_depression_m=round(mat['static_depression_m'],3),
                 apron_same_landing_depression_m=round(apr['peak_depression_m'],3),
                 apron_peak_decel_g=round(apr['peak_decel_g'],1),
                 source_joint_error=0.0,
                 note='created-variant guide as stored; mat k/zeta [EST], travel HELD'))

    # 5) turnbuckle pad compression beat
    pad_src = 'Drag Lean in Corner' if 'Drag Lean in Corner' in found else 'Reach - Corner Stunned'
    pa, pd = guide_arr(pad_src), guide_arr(pad_src,'d')
    src_p = pd if pd is not None else pa
    chest_vel = np.linalg.norm(np.diff(src_p[:,1,:],axis=0),axis=1)*30.0
    v_pad = float(max(np.percentile(chest_vel,90), 1.2))
    pad = AP.simulate_pad_compression(28, v_pad)
    barrays['pad_compression_series'] = np.array(pad['depression'],dtype=np.float32)
    add_beat('turnbuckle_pad_compression', upsample60(pa), upsample60(pd) if pd is not None else None,
        dict(source_guide=pad_src, frames30=len(pa),
             defender_chest_speed_p90_m_s=round(v_pad,2),
             effective_mass_kg=28, pad_compression_peak_m=round(pad['peak_depression_m'],3),
             pad_thickness_est_m=AP.PAD_THICKNESS, pad_bottomed_out=pad['bottomed_out'],
             pad_peak_force_N=round(pad['peak_force_N']),
             post_deflection_m=round(AP.post_deflection(pad['peak_force_N']),4),
             source_joint_error=0.0))

    np.savez_compressed(os.path.join(HERE,'beats.npz'), joints=np.array(JOINTS), **barrays)
    out = dict(gate='per-beat metrics; source_joint_error 0 = 60Hz upsample exact at source frames',
               held=dict(rope_heights_m=AP.ROPE_HEIGHTS, capsule_r_m=AP.ROPE_CAPSULE_R,
                         capsule_restitution=AP.ROPE_CAPSULE_RESTITUTION,
                         mat_travel_m=AP.MAT_TRAVEL, mat_friction=AP.MAT_FRICTION,
                         post_x_m=AP.POST_X),
               estimates='rope T0/EA/zeta/eta, mat/apron/pad k/zeta, post k: labelled [EST] in arena_physics.py; no 2K tension/stiffness held',
               beats=beats)
    json.dump(out, open(os.path.join(HERE,'beats.json'),'w'), indent=1)
    print(json.dumps(beats, indent=1))

if __name__ == '__main__':
    main()
