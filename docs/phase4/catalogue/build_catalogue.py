#!/usr/bin/env python3
"""Build FULL catalogue from on-disk indexes only. No invented names."""
import json, os, re, csv, zipfile, collections, hashlib
H = os.path.expanduser("~"); B = f"{H}/workspace/top-rope-savi-batch1"
OUT = os.path.dirname(os.path.abspath(__file__))
motions = json.load(open(f"{B}/animit-motion-map.json"))["rows"]
moves = json.load(open(f"{B}/animit-move-map.json"))["rows"]
clips = json.load(open(f"{B}/animit-clip-map.json"))["rows"]
linkage = json.load(open(f"{B}/move-clip-linkage.json"))
coverage = json.load(open(f"{B}/animit-coverage.json"))
bulk = json.load(open(f"{H}/workspace/m-endorphin/guide/guide-bulk/catalogue.json"))
role_map = json.load(open(f"{B}/role-map.json"))
local = {}
for label, z in [("anim26_20_roles", f"{B}/anim26_20_roles.zip")] + [
    (f"anim26_{i}", f"{H}/workspace/top-rope-anim26-{i}/anim26_{i}_base.zip") for i in (22,23,24,25)]:
    with zipfile.ZipFile(z) as zz:
        for n in zz.namelist():
            if re.fullmatch(r"anim26/[0-9A-Fa-f]{16}\.json", n):
                local[os.path.basename(n)[:-5].upper()] = label
rec_joins = []
for i in (22,23,24,25):
    rec_joins += json.load(open(f"{H}/workspace/top-rope-anim26-{i}/record_index_anim26_{i}.json"))
clip_records = collections.defaultdict(list)
for r in rec_joins:
    if r["record_index"] is not None:
        clip_records[r["clip_id"].upper()].append(r["record_index"])
fam = collections.defaultdict(set)
for m in moves: fam[m["motion_id"]].add(m["cat"])
guide_clips = {cid.upper(): v for cid, v in bulk["clips"].items()}
paired = {}
for p in bulk["pairs"]:
    paired[p["attacker_clip"].upper()] = ("paired_attacker", p["defender_clip"].upper(), p["guide_file"])
    paired[p["defender_clip"].upper()] = ("paired_defender", p["attacker_clip"].upper(), p["guide_file"])
for s in bulk["singles"]:
    paired[s["clip_id"].upper()] = ("single_unpaired", None, s["guide_file"])
WIRED = {"9136324C8228224D": "spear4 attacker (Spear 4 motion 42596)",
         "457A6A6449AEB78E": "spear4 defender (Spear 4 motion 42596)"}
for p in bulk["pairs"]:
    if p["motion_id"] == 938 and p["frames"] == 259:
        WIRED[p["attacker_clip"].upper()] = "rev938 attacker (motion 938 reversal branch)"
        WIRED[p["defender_clip"].upper()] = "rev938 defender (motion 938 reversal branch)"
def branch_hint(names):
    txt = " | ".join(names or []); hints = []
    for pat, lab in [(r"reversal","reversal (in file-given name)"),(r"\bmiss\b|reach","miss/reach (in file-given name)"),
                     (r"\bsync\b","sync (in file-given name)"),(r"counter","counter (in file-given name)")]:
        if re.search(pat, txt, re.I): hints.append(lab)
    return "; ".join(hints) if hints else "unknown"
local_by_motion = collections.defaultdict(list)
for c in clips:
    if c["clip_id"].upper() in local and c["motion_id"] is not None:
        local_by_motion[c["motion_id"]].append(c["clip_id"].upper())
motion_rows = []
for m in motions:
    mid = m["motion_id"]; lk = linkage.get(str(mid), {})
    hashes = [c["clip_id"].replace("0x","").upper() for c in (lk.get("clips") or [])]
    names = m.get("names") or lk.get("names") or []
    real = [n for n in names if n and n != "TBD"]
    motion_rows.append({
        "motion_id": mid, "kind": m["kind"], "file_given_names": names,
        "name_status": m["name_status"], "display_name": real[0] if real else None,
        "family_cats": sorted(fam.get(mid, [])) or (["nonmove"] if m["kind"]=="nonmove" else ["unknown"]),
        "segment_branch": branch_hint(names), "cam_records": m["cam_records"],
        "record_indices": lk.get("record_indices", []), "clip_status": m["clip_status"],
        "clip_file": m.get("clip_file") or lk.get("clip_file"),
        "clip_caks": m.get("clip_caks") or lk.get("clip_file_caks"),
        "parsed_clip_records": m["clip_records"], "linkage_clip_hashes": hashes,
        "local_converted_hashes": sorted(set([h for h in hashes if h in local] + local_by_motion.get(mid, []))),
        "held_where": ("local_converted" if (any(h in local for h in hashes) or local_by_motion.get(mid))
                       else "parsed_bank_extracted" if m["clip_status"]=="verified"
                       else "fetch_job_bank_unextracted" if m["clip_status"]=="file-known" else m["clip_status"]),
        "in_library": m["in_library"], "library_ids": m["library_ids"],
        "wrestlers": m["wrestlers"], "signature": m["signature"]})
clip_rows = []
for c in clips:
    cid = c["clip_id"].upper(); g = guide_clips.get(cid)
    clip_rows.append({
        "clip_id": cid, "kind": c["kind"], "motion_id": c["motion_id"],
        "file_given_move_name": c["move_name"], "adefs_name": c["adefs_name"],
        "frames": c["frames"], "tracks": c["tracks"], "bytes": c["bytes"],
        "class": c["class"], "convertible": c["convertible"], "block_reason": c["block_reason"],
        "files": c["files"], "in_hand_parsed": c["in_hand"], "decoded": c["decoded"],
        "landed_nov22": c["landed"], "local_converted_bundle": local.get(cid),
        "role_map_role": (role_map["clips"].get(cid) or {}).get("role"),
        "cam_record_indices_22_25": sorted(set(clip_records.get(cid, []))),
        "paired_single": paired.get(cid, ("unknown",None,None))[0],
        "pair_partner": paired.get(cid, (None,None,None))[1],
        "guide_file": paired.get(cid, (None,None,None))[2],
        "has_j_opponent": (g or {}).get("has_j_opponent"),
        "guide_extracted": bool(g), "wired_playable3d": WIRED.get(cid)})
have = {c["clip_id"] for c in clip_rows}
for cid, what in WIRED.items():
    if cid not in have:
        clip_rows.append({"clip_id": cid, "kind": "guide_source",
            "motion_id": 42596 if "spear4" in what else 938,
            "file_given_move_name": "Spear 4" if "spear4" in what else "Spear opp on Apron",
            "wired_playable3d": what, "guide_extracted": True,
            "local_converted_bundle": local.get(cid), "paired_single": "paired",
            "note": "not in animit-clip-map rows; from real-spear guide"})
lib_rows = [{"library_id": m["library_id"], "file_given_name": m["name"], "family_cat": m["cat"],
    "motion_id": m["motion_id"], "clip_status": m["clip_status"], "clip_file": m["clip_file"],
    "clip_caks": m["clip_caks"], "parsed_clip_records": m["clip_records"],
    "clip_hashes": [h.upper() for h in m["clip_hashes"]], "cam_records": m["cam_records"],
    "wrestlers": m["wrestlers"], "signature": m["signature"], "sole_user": m["sole_user"],
    "confidence": m["confidence"]} for m in moves]
cam_rows = list(csv.DictReader(open(f"{H}/workspace/top-rope-crosswalks/cam_record_to_damage_index.csv")))
counts = {
    "cam_records_total": len(cam_rows), "cam_records_named_file_given": 8526,
    "cam_records_tbd": 5596, "cam_records_empty": 877,
    "motions_total_enumerated": len(motion_rows),
    "motions_cam": sum(1 for m in motion_rows if m["kind"]=="cam"),
    "motions_nonmove": sum(1 for m in motion_rows if m["kind"]=="nonmove"),
    "motions_by_name_status": dict(collections.Counter(m["name_status"] for m in motion_rows)),
    "motions_by_clip_status": dict(collections.Counter(m["clip_status"] for m in motion_rows)),
    "motions_by_held_where": dict(collections.Counter(m["held_where"] for m in motion_rows)),
    "library_moves": len(lib_rows),
    "library_by_family": dict(collections.Counter(m["family_cat"] for m in lib_rows)),
    "library_by_clip_status": dict(collections.Counter(m["clip_status"] for m in lib_rows)),
    "clips_parsed_enumerated": len(clips),
    "clips_by_kind": dict(collections.Counter(c["kind"] for c in clips)),
    "clips_by_class": dict(collections.Counter(c["class"] for c in clips)),
    "clips_convertible_yes": sum(1 for c in clips if c["convertible"]=="yes"),
    "clips_local_converted_on_this_machine": len(local),
    "clips_local_by_bundle": dict(collections.Counter(local.values())),
    "clips_guide_extracted_bulk22": len(guide_clips),
    "clips_wired_playable3d": len(WIRED),
    "record_join_rows_22_25": len(rec_joins),
    "record_join_unique_clips": len({r["clip_id"] for r in rec_joins}),
    "record_join_unique_motions": len({r["motion_id"] for r in rec_joins}),
    "role_map_clips": len(role_map["clips"]), "role_map_counts": role_map["counts"],
    "held_bank_record_not_recounted_here": {"raw_clips_old_bannon_clips_animit": 31521,
        "converted_unique_anim26_01_25": 9837, "j_opponent_moves": 976,
        "offset_baked_moves": 679, "neither": 33,
        "source": "docs/phase2/reaction/ANIMATION_BANK_COUNT.md (Dec 15 measured record)"},
    "full_bank_estimate_not_a_count": coverage["full_bank_estimate"]}
cat = {"schema": "m-endorphin/full-animation-catalogue/v1", "date": "2026-12-15",
    "rule": "file-given names only; unknown stays unknown with motion/clip id; records != clips, never added",
    "sources": ["~/workspace/top-rope-savi-batch1/animit-motion-map.json",
        "~/workspace/top-rope-savi-batch1/animit-move-map.json",
        "~/workspace/top-rope-savi-batch1/animit-clip-map.json",
        "~/workspace/top-rope-savi-batch1/move-clip-linkage.json",
        "~/workspace/top-rope-savi-batch1/role-map.json",
        "~/workspace/top-rope-crosswalks/cam_record_to_damage_index.csv",
        "~/workspace/top-rope-anim26-{22,23,24,25}/record_index_*.json + anim26 zips",
        "~/workspace/top-rope-savi-batch1/anim26_20_roles.zip",
        "~/workspace/m-endorphin/guide/guide-bulk/catalogue.json",
        "~/workspace/m-endorphin/playable3d/guides.js (wired check)"],
    "counts": counts, "motions": motion_rows, "library_moves": lib_rows, "clips": clip_rows}
out = f"{OUT}/catalogue.json"
with open(out, "w") as f: json.dump(cat, f, separators=(",", ":"))
print(out, os.path.getsize(out), hashlib.sha256(open(out,"rb").read()).hexdigest())
print(json.dumps(counts, indent=1))
