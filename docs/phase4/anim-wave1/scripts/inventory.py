#!/usr/bin/env python3
import json, os, re, collections
HOME=os.path.expanduser("~"); ROOT="/tmp/anim-wave1"
link=json.load(open(f"{HOME}/workspace/top-rope-savi-batch1/move-clip-linkage.json"))
local=json.load(open(f"{ROOT}/local_clips_index.json"))
FAMS={
 "movement_walk_run_turn": None,  # special: nonmove + role
 "grapple_lockup": r"grapple|lockup|lock-up|collar & elbow",
 "clothesline": r"clothesline",
 "lariat": r"lariat",
 "big_boot": r"big boot",
 "spear": r"spear",
 "reversal": r"reversal",
 "swanton_dive": r"swanton|\bdiving\b|\bdive\b",
 "strike": r"strike|punch|forearm|chop|uppercut",
 "grapple_throw": r"suplex|slam|hip toss|throw",
}
out={}
for fam,pat in FAMS.items():
    if pat is None: continue
    rx=re.compile(pat,re.I)
    motions=[]; ver_motions=[]; link_clips=[]; owed=[]
    for k,v in link.items():
        mid=int(k)
        if mid==65535: continue
        names=[n for n in v.get("names",[]) if n and rx.search(n)]
        if not names: continue
        motions.append(mid)
        clips=[c["clip_id"].replace("0x","").upper() for c in v.get("clips") or []]
        link_clips+=clips
        if v.get("status")=="verified": ver_motions.append(mid)
        local_hits=[cid for cid,e in local.items() if e["motion_id"]==mid]
        if not local_hits and v.get("status")!="verified":
            owed.append({"motion_id":mid,"names":names,"status":v.get("status"),
                         "clip_file":v.get("clip_file"),"caks":v.get("clip_file_caks")})
    local_clips=[cid for cid,e in local.items() if rx.search(e.get("move_name") or "")]
    out[fam]={"named_motions":len(motions),"verified_motions":len(ver_motions),
      "linkage_clips_verified_bank":len(link_clips),
      "local_converted_clips_zips20_22_25":len(local_clips),
      "local_motions":sorted(set(local[c]["motion_id"] for c in local_clips)),
      "owed_fileknown_motions_no_local_no_verified":len(owed),
      "owed_sample":owed[:12]}
# movement special
nm=json.load(open(f"{HOME}/workspace/top-rope-savi-batch1/nonmove-motion-clips.json"))
tm=json.load(open(f"{HOME}/workspace/top-rope-anim26-22/turn_measurements.json"))
out["movement_walk_run_turn"]={
 "named_motions":"non-move motions (no file-given walk/run/turn names in CAMMoveData)",
 "nonmove_motions":len(nm),"nonmove_linkage_clips":sum(len(v.get("clips",[])) for v in nm.values()),
 "local_locomotion_role_clips":sum(1 for e in local.values() if e.get("action_role")=="locomotion"),
 "local_turn_candidates_yaw90_travel0.6":len([t for t in tm if t["clip"] in local and abs(t["root_yaw_delta_deg"])>=90 and t["root_travel_m"]<=0.6]),
 "turn_measurements_total":len(tm)}
out["grapple_lockup"]["local_tie_up_role_clips"]=sum(1 for e in local.values() if e.get("action_role")=="tie_up")
out["_bank"]={"linkage_motions":len(link),"local_converted_unique_clips":len(local),
 "raw_clips_record":31521,"converted_unique_record":9837,"cam_records":14999,
 "named_records":8526,"j_opponent_moves_record":976}
json.dump(out,open(f"{ROOT}/inventory.json","w"),indent=1)
print(json.dumps(out,indent=1)[:6000])
