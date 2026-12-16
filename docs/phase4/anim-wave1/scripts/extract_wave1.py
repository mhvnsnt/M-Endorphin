#!/usr/bin/env python3
"""Wave-1 guide extraction: local anim26 zips + verified-motion raw clips
fetched from mhvnsnt/Bannon clips-animit and converted with held
k26_to_universal converter. Output = playable3d/guides.js entry format
(name, move_id, label, relative_pos, relative_yaw_deg, facing_check,
frames[{t,a,d}] at 15 Hz), plus provenance fields.
Pairing/alignment/facing: same measured method as guide-bulk
(J_Opponent frame-0 placement + yaw rotation, best mode wins,
initial pelvis separation >=0.3 m, closest <=0.35 m)."""
import itertools, json, math, os, subprocess, sys, zipfile, hashlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from guide_lib import Rig, pose_at, to_proto, opp_placement_yaw, rotate_yaw, sample_track

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GUIDES = os.path.join(ROOT, "guides"); RAW = os.path.join(ROOT, "raw-fetched")
CONV = os.path.join(ROOT, "converted-fetched")
for d in (GUIDES, RAW, CONV): os.makedirs(d, exist_ok=True)
HOME = os.path.expanduser("~")
link = json.load(open(f"{HOME}/workspace/top-rope-savi-batch1/move-clip-linkage.json"))
local_index = json.load(open(os.path.join(ROOT, "local_clips_index.json")))

# family, motion_id, cap_pairs  (fetched verified motions marked F)
FETCH = [
 ("clothesline",42556,1),("clothesline",42610,1),("clothesline",50469,1),
 ("big_boot",42569,1),("big_boot",42597,1),
 ("spear",42552,1),("spear",42578,1),("spear",42591,1),("spear",42635,1),
 ("spear",54,1),("lariat",42670,1),("lariat",50577,1),
 ("strike",42583,1),("strike",42590,1),
 ("reversal",42555,1),("reversal",42592,1),
]
LOCAL = [
 ("clothesline",50723,1),("clothesline",4759,1),
 ("lariat",50451,2),("lariat",4660,1),
 ("grapple_lockup",100,2),
 ("grapple_throw",50501,2),("grapple_throw",50254,1),("grapple_throw",50024,1),
 ("strike",4794,1),("strike",4808,1),("strike",4812,1),
 ("reversal",40,2),("reversal",135,1),("reversal",18164,1),
 ("reversal",41,1),("reversal",4832,1),
 ("spear",938,2),("spear",1284,2),
]
AJ=("head","shL","shR","chest","haL","haR","elL","elR","kneeL","kneeR")
DJ=("pelvis","chest","head","kneeL","kneeR")

def slug(s): return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-")

def fetch_convert(motion):
    """Fetch raw clips for verified motion from Bannon repo, convert held converter."""
    sys.path.insert(0, f"{HOME}/workspace/top-rope-anim26-22/tools")
    import importlib.util
    spec = importlib.util.spec_from_file_location("k26conv", os.path.join(ROOT,"scripts","k26conv.py"))
    conv = importlib.util.module_from_spec(spec); spec.loader.exec_module(conv)
    out=[]
    for c in link[str(motion)]["clips"]:
        h=c["clip_id"].replace("0x","").upper()
        rawp=os.path.join(RAW,h+".json"); convp=os.path.join(CONV,h+".json")
        if not os.path.exists(rawp):
            r=subprocess.run(["gh","api","-H","Accept: application/vnd.github.raw",
              f"repos/mhvnsnt/Bannon/contents/assets/moves/2k26/clips-animit/{h}.json?ref=main"],
              capture_output=True)
            if r.returncode!=0 or len(r.stdout)<1000:
                print("FETCH FAIL",motion,h,r.stderr[:200]); continue
            open(rawp,"wb").write(r.stdout)
        if not os.path.exists(convp):
            raw=json.load(open(rawp))
            # file-given name from linkage (first non-TBD)
            names=[n for n in link[str(motion)]["names"] if n and n!="TBD"]
            raw.setdefault("move_name", names[0] if names else f"motion {motion}")
            raw.setdefault("source_file", link[str(motion)].get("clip_file"))
            cc=conv.convert(raw)
            cc["_retarget"]["move_name"]=raw["move_name"]
            cc["_retarget"]["source_file"]=raw.get("source_file")
            json.dump(cc,open(convp,"w"),separators=(",",":"))
        out.append(h)
    return out

def load_entry(cid):
    if cid in local_index:
        e=local_index[cid]
        with zipfile.ZipFile(e["zip_path"]) as zf: raw=zf.read(e["clip_file"])
        clip=json.loads(raw); src=f"{e['bundle']}!{e['clip_file']}"
    else:
        raw=open(os.path.join(CONV,cid+".json"),"rb").read()
        clip=json.loads(raw); src=f"fetched mhvnsnt/Bannon clips-animit/{cid}.json converted k26_to_universal"
    return clip, hashlib.sha256(raw).hexdigest(), src

def prepare(rig,cid):
    clip,h,src=load_entry(cid); r=clip["_retarget"]
    poses=[]; 
    for f in range(r["frames"]):
        p,ps=pose_at(rig,clip,f); poses.append(p)
    pelv=np.array([p["pelvis"] for p in poses])
    return {"cid":cid,"clip":clip,"hash":h,"src":src,"r":r,"poses":poses,
      "tracks":len(clip["performers"][0]["tracks"]),
      "travel":float(np.linalg.norm(pelv-pelv[0],axis=1).max()),
      "ymin":float(pelv[:,1].min()),"yend":float(pelv[-1,1]),
      "name":r.get("move_name"),"motion":r.get("source_motion_id")}

def measure(A,B):
    modes=[]
    pa,ya=opp_placement_yaw(A["clip"])
    if pa is not None: modes.append(("defender_at_attacker_j_opponent_frame0_yaw_rotated",pa,ya))
    # FACING GATE (2026-12-15): as_is mode leaves defender unrotated (back turned);
    # attacker_at_defender mode applied defender offset/yaw to defender (back-to-back).
    # Both removed as placement modes; facing is scored below and gated in process().
    n=min(len(A["poses"]),len(B["poses"])); res=[]
    Aa=np.array([[A["poses"][f][j] for j in AJ] for f in range(n)])  # n,10,3
    for mode,off,yaw in modes:
        Bp=[rotate_yaw(p,off,yaw) for p in B["poses"][:n]]
        Ba=np.array([[Bp[f][j] for j in DJ] for f in range(n)])  # n,5,3
        d=np.linalg.norm(Aa[:,:,None,:]-Ba[:,None,:,:],axis=3)  # n,10,5
        flat=np.argmin(d); f,ai,di=np.unravel_index(flat,d.shape)
        per_frame=d.min(axis=(1,2)); within=np.where(per_frame<0.45)[0]
        sep=float(np.linalg.norm(A["poses"][0]["pelvis"]-Bp[0]["pelvis"]))
        res.append({"mode":mode,"offset":off,"yaw":yaw,"min_dist":float(d[f,ai,di]),
          "min_frame":int(f),"min_pair":f"{AJ[ai]}->{DJ[di]}",
          "first045":int(within[0]) if len(within) else None,
          "overlap":n,"sep0":sep})
    elig=[r for r in res if r["sep0"]>=0.3]
    return min(elig,key=lambda r:r["min_dist"]) if elig else None

def facing(p):
    left=p["hipL"]-p["hipR"]; n=np.linalg.norm(left)
    if n<1e-6: return None
    fwd=np.cross(left/n,[0,1,0]); n=np.linalg.norm(fwd)
    return None if n<1e-6 else fwd/n

def ang(u,v):
    if u is None or v is None: return None
    u=np.array([u[0],0,u[2]],float); v=np.array([v[0],0,v[2]],float)
    if np.linalg.norm(u)<1e-6 or np.linalg.norm(v)<1e-6: return None
    return round(float(np.degrees(np.arccos(np.clip(np.dot(u/np.linalg.norm(u),v/np.linalg.norm(v)),-1,1)))),1)

LABELS={938:"opponent REVERSAL branch of Spear opp on Apron, owner-identified reversal segment (259f pair), file name kept; other 938 pairs are variant segments, branch identity unknown",
 4759:"reach/miss segment, single, no defender partner held; not a connected clothesline",
 4660:"reach segment, single, no defender partner held",
 4812:"reach segment, single, no defender partner held",
 4808:"reach segment pair/single as measured; branch identity unknown"}

def frames15(A,B,m):
    fps=A["clip"]["fps"]; step=max(1,round(fps/15)); n=m["overlap"] if B else len(A["poses"])
    out=[]
    for f in list(range(0,n,step))+([] if (n-1)%step==0 else [n-1]):
        fr={"t":round(f/fps,4),"a":{j:to_proto(A["poses"][f][j]) for j in A["poses"][f]}}
        if B:
            Bp=rotate_yaw(B["poses"][f],m["offset"],m["yaw"])
            fr["d"]={j:to_proto(Bp[j]) for j in Bp}
        out.append(fr)
    return out

def write_guide(family,A,B,m):
    motion=A["motion"]; name=A["name"] or f"motion {motion}"
    fps=A["clip"]["fps"]
    label=LABELS.get(motion,f"variant segment {'pair' if B else 'single'} of '{name}' (motion {motion}), branch identity unknown; file-given name kept, not presented as plain/generic {family}")
    if family=="movement": label=f"single locomotion/turn segment, motion {motion}, no file-given move name (non-move motion); observed role in label only"
    if family=="grapple_lockup" and motion!=100: label=f"single tie-up segment, motion {motion}, no file-given move name; observed role from role-map, not a file name"
    doc={"name":name,"move_id":f"motion_{motion}","family":family,"label":label,
      "branch":"reversal" if (family=="reversal" or motion==938) else "unknown",
      "source_clips":{"a":A["cid"],"d":B["cid"] if B else None},
      "source":[A["src"]]+([B["src"]] if B else []),
      "source_sha256":[A["hash"]]+([B["hash"]] if B else []),
      "source_frames":m["overlap"] if B else len(A["poses"]),"source_fps":fps,
      "alignment_mode":m["mode"] if B else "single_actor",
      "closest":({"dist_m":round(m["min_dist"],4),"frame":m["min_frame"],"pair":m["min_pair"],
                  "first_within_0.45m_frame":m["first045"],"initial_pelvis_separation_m":round(m["sep0"],3)} if B else None),
      "relative_pos":to_proto(m["offset"]) if B else None,
      "relative_yaw_deg":round(math.degrees(m["yaw"]),1) if B else None,
      "frames":frames15(A,B,m)}
    if B:
        fa=facing(A["poses"][0]); def0=rotate_yaw(B["poses"][0],m["offset"],m["yaw"]); fb=facing(def0)
        to_def=def0["pelvis"]-A["poses"][0]["pelvis"]
        doc["facing_check"]={"attacker_facing_2k":[round(float(x),3) for x in fa] if fa is not None else None,
          "defender_facing_2k":[round(float(x),3) for x in fb] if fb is not None else None,
          "attacker_facing_vs_direction_to_defender_deg":ang(fa,to_def),
          "defender_facing_vs_direction_to_attacker_deg":ang(fb,-to_def),
          "basis":"shoulder/hip-axis facing at source frame 0 after J_Opponent yaw rotation; small angle = facing the other body; as-is pairs carry no J_Opponent rotation, facing as-authored"}
    else:
        fa=facing(A["poses"][0])
        doc["facing_check"]={"performer_facing_2k":[round(float(x),3) for x in fa] if fa is not None else None}
    fname=f"guide_{family}_motion{motion}_{slug(name)}_{doc['source_frames']}f_{A['cid'][:8]}"+(f"-{B['cid'][:8]}" if B else "_single")+".json"
    json.dump(doc,open(os.path.join(GUIDES,fname),"w"),separators=(",",":"))
    return {"guide_file":fname,"family":family,"motion_id":motion,"file_given_name":name,
      "label":label,"a_clip":A["cid"],"d_clip":B["cid"] if B else None,
      "frames":doc["source_frames"],"duration_s":round(doc["source_frames"]/fps,3),
      "alignment_mode":doc["alignment_mode"],"closest":doc["closest"],
      "relative_yaw_deg":doc["relative_yaw_deg"],"facing_check":doc["facing_check"],
      "a_travel_m":round(A["travel"],2),"a_pelvis_y_min":round(A["ymin"],2),
      "d_travel_m":round(B["travel"],2) if B else None,"d_pelvis_y_min":round(B["ymin"],2) if B else None}

def process(rig,family,motion,cap,cids):
    if len(cids)>16:
        from collections import Counter
        fc=Counter(local_index[c]["frames"] for c in cids if c in local_index)
        cids=sorted(cids,key=lambda c:(-fc.get(local_index[c]["frames"],0) if c in local_index else 0, c))[:16]
        print("capped candidates",family,motion,cids)
    data={cid:prepare(rig,cid) for cid in cids}
    cand=[]
    for a,b in itertools.permutations(data,2):
        if data[a]["r"]["frames"]!=data[b]["r"]["frames"]: continue
        m=measure(data[a],data[b])
        if m: cand.append((m["min_dist"],a,b,m))
    cand.sort(key=lambda x:x[0]); used=set(); out=[]
    for dist,a,b,m in cand:
        if len(out)>=cap: break
        if a in used or b in used or dist>0.35: continue
        A,B=data[a],data[b]
        # role: defender falls (pelvis collapse) else attacker travels more
        if A["ymin"]<0.35 and A["ymin"]<B["ymin"]-0.25:
            a,b=b,a; A,B=B,A; m=measure(A,B)
        elif B["ymin"]>=0.35 and B["travel"]>A["travel"]+0.6:
            a,b=b,a; A,B=B,A; m=measure(A,B)
        # PERMANENT FACING+POSITIONING GATE: recompute, correct rigidly, or reject.
        from facing_gate import gate_pair
        _doc_frames=frames15(A,B,m)
        _verdict,_corr,_fr,_m=gate_pair(A["name"] or family,_doc_frames)
        if _verdict!="PASS":
            print("GATE FAIL quarantined",family,A["motion"],_m); continue
        out.append(write_guide(family,A,B,m)); used.add(a); used.add(b)
    if not out and data:
        # single: longest clip
        cid=max(data,key=lambda c:data[c]["r"]["frames"])
        out.append(write_guide(family,data[cid],None,None))
    print(family,motion,[(o["guide_file"],o["closest"]) for o in out])
    return out

def main():
    rig=Rig(); catalogue=[]
    for family,motion,cap in FETCH:
        cids=fetch_convert(motion)
        print("fetched",family,motion,cids)
        catalogue+=process(rig,family,motion,cap,cids)
    for family,motion,cap in LOCAL:
        cids=[cid for cid,e in local_index.items() if e["motion_id"]==motion]
        catalogue+=process(rig,family,motion,cap,cids)
    # movement singles: locomotion role clips (all 13) + turn candidates local |yaw|>=90 travel<=0.6
    loco=[cid for cid,e in local_index.items() if e.get("action_role")=="locomotion"]
    for cid in sorted(loco):
        A=prepare(rig,cid); catalogue.append(write_guide("movement",A,None,None))
    tm=json.load(open(f"{HOME}/workspace/top-rope-anim26-22/turn_measurements.json"))
    turns=[t for t in tm if t["clip"] in local_index and abs(t["root_yaw_delta_deg"])>=90 and t["root_travel_m"]<=0.6]
    seen=set()
    for t in turns:
        if t["clip"] in seen or t["clip"] in loco: continue
        seen.add(t["clip"]); A=prepare(rig,t["clip"])
        g=write_guide("movement",A,None,None)
        g["label"]+=f"; measured root yaw {t['root_yaw_delta_deg']} deg, travel {t['root_travel_m']} m (turn candidate, observed)"
        catalogue.append(g)
    # grapple tie-up singles: representative motions 170,191,102,220 (2 each max, longest)
    tie=[cid for cid,e in local_index.items() if e.get("action_role")=="tie_up"]
    bym={}
    for cid in tie: bym.setdefault(local_index[cid]["motion_id"],[]).append(cid)
    for motion in (170,191,102,220):
        cids=sorted(bym.get(motion,[]),key=lambda c:-local_index[c]["frames"])[:2]
        for cid in cids:
            A=prepare(rig,cid); catalogue.append(write_guide("grapple_lockup",A,None,None))
    json.dump(catalogue,open(os.path.join(ROOT,"wave1_catalogue.json"),"w"),indent=1)
    print("TOTAL GUIDES",len(catalogue))
    from collections import Counter; print(Counter(c["family"] for c in catalogue))

if __name__=="__main__": main()
