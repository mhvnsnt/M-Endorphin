#!/usr/bin/env python3
"""Inventory held 2K material for rope/springboard setups + Swanton/dive.
Sources (all held, file-given names only):
 - top-rope-crosswalks/motion_id_file_given_names.csv (8,167 motions)
 - top-rope-savi-batch1/move-clip-linkage.json (status/clips per motion)
 - local anim26 bundles 22-25 record_index CSVs (converted clips on disk)
 - top-rope-savi-batch1/anim26_20_roles.zip listing (role clips)
 - top-rope-savi-batch1/nonmove-motion-clips.json + role-map.json
Output: ../inventory.json + printed summary. No invented names."""
import csv, glob, json, os, re, zipfile
HOME = os.path.expanduser("~")
OUT = os.path.join(HOME, "workspace/m-endorphin-phase4/rope-setups")

names = {}
for r in csv.DictReader(open(os.path.join(
        HOME, "workspace/top-rope-crosswalks/motion_id_file_given_names.csv"))):
    names[int(r["motion_id"])] = [n.strip() for n in
                                  r["file_given_names"].split(";") if n.strip()]
link = json.load(open(os.path.join(
    HOME, "workspace/top-rope-savi-batch1/move-clip-linkage.json")))

# local converted clips (anim26 22-25)
local = {}  # clip_id -> entry
for csvf in sorted(glob.glob(os.path.join(
        HOME, "workspace/top-rope-anim26-*/record_index_*.csv"))):
    for r in csv.DictReader(open(csvf)):
        local.setdefault(r["clip_id"], {
            "motion_id": int(r["motion_id"]), "move_name": r["move_name"],
            "bundle": r["bundle"], "clip_file": r["clip_file"],
            "zip_path": os.path.join(os.path.dirname(csvf),
                                     r["bundle"] + ".zip"),
            "role": r["role"], "phase": r["phase"], "status": r["status"]})
local_by_motion = {}
for cid, e in local.items():
    local_by_motion.setdefault(e["motion_id"], []).append(cid)

# anim26_20 roles zip
roles20 = []
zp = os.path.join(HOME, "workspace/top-rope-savi-batch1/anim26_20_roles.zip")
with zipfile.ZipFile(zp) as zf:
    roles20 = zf.namelist()

CATS = {
 "rope_grab": r"rope grab|grab.*rope|rope.*grab|rope stunned|rope lean|lean.*rope|hang.*rope|rope.*hang",
 "corner_springboard": r"corner springboard|springboard.*corner",
 "running_springboard": r"running springboard",
 "springboard_plain": r"^springboard|springboard ",
 "apron_springboard": r"apron.*springboard|springboard.*apron|slingshot",
 "climb_middle": r"middle rope|climb.*middle|second rope",
 "climb_top": r"rope climb|climb.*rope|top rope.*climb|climb.*top",
 "rope_walk": r"rope walk|ropewalk|walk.*rope|old school|top rope walk",
 "swanton": r"swanton",
 "dive": r"suicide dive|tope|dive|plancha|springboard.*outside|outside.*springboard",
 "apron_setup": r"apron",
 "top_rope_move": r"top rope",
}
result = {}
for cat, pat in CATS.items():
    rx = re.compile(pat, re.I)
    hits = []
    for mid, ns in names.items():
        matched = [n for n in ns if rx.search(n)]
        if not matched:
            continue
        L = link.get(str(mid), {})
        hits.append({
            "motion_id": mid, "file_given_names": ns,
            "matched_names": matched,
            "linkage_status": L.get("status"),
            "linkage_clips": len(L.get("clips", [])),
            "clip_file": L.get("clip_file"),
            "clip_file_caks": L.get("clip_file_caks"),
            "local_converted_clips": local_by_motion.get(mid, []),
        })
    hits.sort(key=lambda h: h["motion_id"])
    result[cat] = hits

# local clips whose move_name matches keywords (catches motions not in names csv)
kw = re.compile(r"springboard|rope|climb|apron|swanton|dive|slingshot|"
                r"old school|tope|plancha", re.I)
local_kw = [dict(clip_id=c, **e) for c, e in sorted(local.items())
            if kw.search(e["move_name"])]
roles_kw = [n for n in roles20 if kw.search(n)]

summary = {cat: {"motions_named": len(v),
                 "verified_linkage": sum(1 for h in v
                                         if h["linkage_status"] == "verified"),
                 "with_local_converted": sum(1 for h in v
                                             if h["local_converted_clips"])}
           for cat, v in result.items()}
doc = {"sources": ["motion_id_file_given_names.csv (8167 motions)",
                   "move-clip-linkage.json",
                   "anim26_22-25 record_index CSVs (local converted)",
                   "anim26_20_roles.zip listing"],
       "local_converted_clip_count": len(local),
       "roles20_entry_count": len(roles20),
       "summary": summary, "categories": result,
       "local_keyword_clips": local_kw, "roles20_keyword_entries": roles_kw}
json.dump(doc, open(os.path.join(OUT, "inventory.json"), "w"), indent=1)
print(json.dumps(summary, indent=1))
print("local converted clips total:", len(local))
print("local keyword clips:", len(local_kw))
for e in local_kw:
    print(" LOCAL", e["motion_id"], e["move_name"], e["clip_id"], e["bundle"])
print("roles20 entries:", len(roles20), "keyword:", roles_kw[:20])
for cat in ("rope_grab", "corner_springboard", "apron_springboard",
            "climb_middle", "climb_top", "rope_walk", "swanton"):
    print(f"\n== {cat} ({len(result[cat])}) ==")
    for h in result[cat][:40]:
        print(h["motion_id"], "|", "; ".join(h["matched_names"]),
              "|", h["linkage_status"], "clips", h["linkage_clips"],
              "| local", len(h["local_converted_clips"]), "|", h["clip_file"])
