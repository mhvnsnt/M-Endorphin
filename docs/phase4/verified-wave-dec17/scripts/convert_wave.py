#!/usr/bin/env python3
"""M-Endorphin guide-conversion wave (Dec 17, coordinator restart).

Converts verified-linkage clips (4,829 hashes / 932 motions) that are NOT
already in the wired 696-guide registry into guides, reusing verbatim:
  - k26conv.convert (raw AnimIT -> universal-rig packed tracks; bone maps
    fitted 0.49deg/1.4mm) with dense per-frame packing instead of its
    keyframe reduction (reduction is a storage step; dense packing feeds
    the identical FK sampling, verified against guide_lib.pose_at below),
  - batch_pipeline.clip_poses (batched FK, same math as guide_lib.pose_at),
  - batch_pipeline.process_motion (pair by motion+frames, J_Opponent
    placement/yaw alignment + facing_gate corrections, gate_pair
    contact/facing/interpenetration/floor gates, single quarantine rules).
File-given names only (raw clip move_name, else linkage names; TBD stays
TBD / 'motion <id>'). No hand-tooling. No commit/push (coordinator wires).
"""
import collections, gzip, json, os, sys, time
import multiprocessing as mp
import numpy as np

HOME = os.path.expanduser("~")
OUT = os.path.join(HOME, "workspace/m-endorphin-guideconv-dec17")
REPO = os.path.join(HOME, "workspace/m-endorphin-batch")
CACHE = os.path.join(OUT, "cache")
os.makedirs(CACHE, exist_ok=True)

sys.path.insert(0, os.path.join(REPO, "docs/phase4/whole-bank/scripts"))
sys.path.insert(0, os.path.join(REPO, "docs/phase4/anim-wave1/scripts"))
import batch_pipeline as bp          # noqa: E402
import guide_lib                     # noqa: E402

# k26conv loads H2J from /tmp/anim-wave1 (swept); point it at the surviving copy.
_src = open(os.path.join(REPO, "docs/phase4/anim-wave1/scripts/k26conv.py")).read()
_src = _src.replace("/tmp/anim-wave1/clip-joint-hashes.json",
                    os.path.join(HOME, "workspace/top-rope-anim26-23/work/clip-joint-hashes.json"))
k26 = type(sys)("k26conv"); exec(compile(_src, "k26conv.py", "exec"), k26.__dict__)

def dense_track(Q=None, P=None):
    n = len(Q) if Q is not None else len(P)
    d = {"t": list(range(n))}
    if Q is not None:
        d["q"] = np.round(np.asarray(Q, float) * 1000).astype(int).ravel().tolist()
    if P is not None:
        d["p"] = np.round(np.asarray(P, float) * 10000).astype(int).ravel().tolist()
    return d
k26.track = dense_track

def cont_fast(Q):
    """Vectorized k26conv.cont (identical sign-continuity math):
    s_i = prod sign(dot(Q_k,Q_{k-1})), flip iff dot with prev final < 0."""
    Q = Q / np.linalg.norm(Q, axis=1)[:, None]
    if len(Q) > 1:
        signs = np.where(np.sum(Q[1:] * Q[:-1], axis=1) < 0, -1.0, 1.0)
        Q[1:] *= np.cumprod(signs)[:, None]
    return Q
k26.cont = cont_fast

# Only bones the guide FK needs (+ root/hips/opponent for k26conv).
_rig = guide_lib.Rig()
NEEDED_JOINTS = {j["clip_track"] for j in _rig.joints} | {"J_Opponent", "J_anim_origin"}
# clip_track names are mixamorig:*; map back to raw J_* names via k26.name_map inverse
RAW_NEEDED = {"J_Root", "J_Hips", "J_Opponent", "J_anim_origin"}
for jname in set(k26.H2J.values()):
    if k26.name_map(jname) in NEEDED_JOINTS:
        RAW_NEEDED.add(jname)

bp.CACHE = CACHE

def load_raw(path):
    b = open(path, "rb").read()
    try: b = gzip.decompress(b)
    except Exception: pass
    return json.loads(b)

def convert_one(meta):
    """meta: dict with cid,path,motion,name,names,source. -> meta + opp info,
    poses cached npz (batch_pipeline format)."""
    cache = os.path.join(CACHE, meta["cid"] + ".npz")
    sidecar = os.path.join(CACHE, meta["cid"] + ".meta.json")
    if os.path.exists(sidecar):
        meta = dict(meta); meta.update(json.load(open(sidecar)))
        meta["bundle"] = meta["source"]; meta["role"] = None
        return meta
    if os.path.exists(cache):
        d = np.load(cache)
        raw0 = load_raw(meta["path"])
        name = raw0.get("move_name")
        if not name or name == "TBD":
            named = [n for n in meta["names"] if n and n != "TBD"]
            name = named[0] if named else "TBD"
        meta = dict(meta)
        meta.update(name=name, frames=int(d["poses"].shape[0]),
                    opp=bool(d["has_opp"]),
                    opp_place=d["opp_place"].tolist() if d["has_opp"] else None,
                    opp_yaw=float(d["opp_yaw"]) if d["has_opp"] else None,
                    role=None, bundle=meta["source"], error=None)
        json.dump({k: meta[k] for k in ("name", "frames", "opp", "opp_place",
                                        "opp_yaw", "error")}, open(sidecar, "w"))
        return meta
    try:
        raw = load_raw(meta["path"])
        assert raw["clip_hash"].upper() == meta["cid"], (raw["clip_hash"], meta["cid"])
    except Exception as ex:
        meta = dict(meta)
        meta.update(name="TBD", frames=0, opp=False, opp_place=None,
                    opp_yaw=None, role=None, bundle=meta["source"],
                    error=f"load: {type(ex).__name__}: {ex}")
        json.dump({k: meta[k] for k in ("name", "frames", "opp", "opp_place",
                                        "opp_yaw", "error")}, open(sidecar, "w"))
        return meta
    raw = dict(raw)
    raw["bones"] = [b for b in raw["bones"] if k26.H2J.get(b["hash"], b["hash"]) in RAW_NEEDED]
    try:
        clip = k26.convert(raw, None)
    except Exception as ex:  # e.g. few-track impact clips with no J_Root/J_Hips
        meta = dict(meta)
        meta.update(name=raw.get("move_name") or "TBD",
                    frames=int(raw.get("frames") or 0), opp=False,
                    opp_place=None, opp_yaw=None, role=None,
                    bundle=meta["source"],
                    error=f"{type(ex).__name__}: {ex} "
                          f"(raw tracks={raw.get('tracks')})")
        json.dump({k: meta[k] for k in ("name", "frames", "opp", "opp_place",
                                        "opp_yaw", "error")}, open(sidecar, "w"))
        return meta
    # file-given name: raw move_name wins, else first non-TBD linkage name
    name = raw.get("move_name")
    if not name or name == "TBD":
        named = [n for n in meta["names"] if n and n != "TBD"]
        name = named[0] if named else "TBD"
    poses, opp = bp.clip_poses(clip)
    np.savez(cache, poses=poses,
                        has_opp=np.array(opp is not None),
                        opp_place=opp[0] if opp else np.zeros(3),
                        opp_yaw=np.array(opp[1] if opp else 0.0))
    meta = dict(meta)
    meta.update(name=name, frames=int(clip["_retarget"]["frames"]),
                tracks=len(clip["performers"][0]["tracks"]),
                opp=opp is not None,
                opp_place=opp[0].tolist() if opp else None,
                opp_yaw=opp[1] if opp else None,
                role=None, bundle=meta["source"], error=None)
    json.dump({k: meta[k] for k in ("name", "frames", "opp", "opp_place",
                                    "opp_yaw", "error")}, open(sidecar, "w"))
    return meta

def resolve_path(cid, manifest_paths):
    for p in manifest_paths.get(cid, []):
        fp = os.path.join(HOME, "workspace", p)
        if os.path.exists(fp): return fp, "local-manifest"
    for repo in ("Bannon-game", "Bannon"):
        for ext in (".json.jgz", ".json"):
            fp = os.path.join(OUT, "fetch", repo,
                              "assets/moves/2k26/clips-animit", cid + ext)
            if os.path.exists(fp): return fp, f"fetched:{repo}"
    return None, None

def main():
    t0 = time.time()
    link = json.load(open(os.path.join(
        HOME, "workspace/bannon/work/Bannon-game/assets/moves/2k26/move-clip-linkage.json")))
    rows = []
    for mid, e in link.items():
        if e.get("status") != "verified": continue
        for c in e["clips"]:
            rows.append({"cid": c["clip_id"][2:].upper(), "motion": int(mid),
                         "names": e["names"], "link_frames": c["frames"],
                         "link_tracks": c["tracks"]})
    assert len(rows) == 4829, len(rows)
    manifest = json.load(open(os.path.join(
        HOME, "workspace/m-endorphin-extraction-dec17/verified-linkage-reachable-local.json")))
    manifest_paths = {r["hash"]: r["local_paths"] for r in manifest["rows"]}
    existing = json.load(open(os.path.join(OUT, "existing_696_registry.json")))
    existing_clips, existing_keys = set(existing["clips"]), set(existing["keys"])
    assert len(existing_keys) == 696

    overlap, inputs, unavailable = [], [], []
    for r in rows:
        if r["cid"] in existing_clips:
            overlap.append(r); continue
        path, source = resolve_path(r["cid"], manifest_paths)
        if path is None:
            unavailable.append(r); continue
        inputs.append({**r, "path": path, "source": source})
    print(f"verified {len(rows)} overlap_existing696 {len(overlap)} "
          f"unavailable {len(unavailable)} inputs {len(inputs)}", flush=True)
    print("sources", collections.Counter(i["source"] for i in inputs), flush=True)

    # FK equivalence: dense-packed k26conv + bp.clip_poses vs guide_lib.pose_at
    # on the same converted clip, 3 frames (same check batch_pipeline runs).
    probe = dict(inputs[0])
    raw = load_raw(probe["path"]); raw = dict(raw)
    raw["bones"] = [b for b in raw["bones"] if k26.H2J.get(b["hash"], b["hash"]) in RAW_NEEDED]
    clip = k26.convert(raw, None)
    poses, _ = bp.clip_poses(clip)
    maxdiff = 0.0
    for f in (0, len(poses) // 2, len(poses) - 1):
        p, _ps = guide_lib.pose_at(_rig, clip, f)
        for j in bp.JOINTS:
            maxdiff = max(maxdiff, float(np.max(np.abs(
                np.array(guide_lib.to_proto(p[j])) - poses[f, bp.JI[j]]))))
    print(f"FK equivalence vs guide_lib.pose_at: max diff {maxdiff:.2e} m", flush=True)
    assert maxdiff < 2e-3

    with mp.Pool(4) as pool:
        all_metas = pool.map(convert_one, inputs, chunksize=16)
    metas = [m for m in all_metas if not m.get("error")]
    unconvertible = [m for m in all_metas if m.get("error")]
    print(f"unconvertible {len(unconvertible)}: "
          f"{[(m['cid'], m['error']) for m in unconvertible[:10]]}", flush=True)
    print(f"converted {len(metas)} clips, {len({m['motion'] for m in metas})} motions, "
          f"with J_Opponent {sum(1 for m in metas if m['opp'])} "
          f"({time.time()-t0:.0f}s)", flush=True)
    json.dump([{k: m[k] for k in ("cid", "motion", "name", "names", "frames",
                                  "source", "opp", "path")} for m in metas],
              open(os.path.join(OUT, "converted_clips.json"), "w"), indent=1)

    cat = json.load(open(os.path.join(REPO, "docs/phase4/catalogue/catalogue.json")))
    for mo in cat["motions"]:
        bp.CAT[mo["motion_id"]] = mo["family_cats"]
    by_motion = collections.defaultdict(list)
    for m in metas: by_motion[m["motion"]].append(m)
    with mp.Pool(4) as pool:
        results = pool.map(bp.process_motion, sorted(by_motion.items()), chunksize=8)
    registry = [e for rs in results for e in rs]
    registry.sort(key=lambda e: (e["family"], e["motion_id"], e["key"]))
    dup_keys = [e["key"] for e in registry if e["key"] in existing_keys]
    print(f"registry entries {len(registry)} dup-vs-696 keys {len(dup_keys)} "
          f"({time.time()-t0:.0f}s)", flush=True)

    # batch8 36 pairs coverage
    b8 = json.load(open(os.path.join(HOME, "workspace/bannon-lane-batch8/batch8_stats.json")))
    pair_index = {frozenset((e["a_clip"], e["d_clip"])): e
                  for e in registry if e["kind"] == "pair"}
    converted = {m["cid"] for m in metas}
    b8_report = []
    for s in b8["selected"]:
        if not s.get("pair"): continue
        mx = max(s["frames"])
        hashes = [s["hashes"][i] for i, f in enumerate(s["frames"]) if f == mx]
        e = pair_index.get(frozenset(hashes))
        b8_report.append({"motion_id": s["mid"], "names": s["names"],
                          "pair": s["pair"], "clips": hashes,
                          "clips_converted": sum(1 for h in hashes if h in converted),
                          "paired_in_registry": e is not None,
                          "verdict": e["verdict"] if e else None,
                          "key": e["key"] if e else None})

    # export PASS guides (15Hz, wholebank entry format)
    guides = {}
    for e in registry:
        if e["verdict"] != "PASS": continue
        e2 = dict(e)
        guides[e["key"]] = {
            "name": e["name"], "move_id": f"motion_{e['motion_id']}",
            "family": e["family"], "segment_branch": e["segment_branch"],
            "label": f"{e['kind']} full-span, {e['alignment_mode']}, "
                     f"corr={e.get('correction','identity')}, verified-wave PASS",
            "alignment_mode": e["alignment_mode"],
            "source_clips": {"a": e["a_clip"], "d": e["d_clip"]},
            "contact": {"min_dist_m": e["contact_m"], "min_frame": e["contact_frame"]},
            "frames": bp.guide_frames(e2)}
    gpath = os.path.join(OUT, "guides_verified_wave.js")
    with open(gpath, "w") as fh:
        fh.write(f"// M-Endorphin verified-linkage guide wave Dec17: {len(guides)} PASS "
                 f"guides (15Hz, full span), clips not in wired 696 registry. "
                 f"Registry: registry_verified_wave.json\n")
        fh.write("window.GUIDES_VERIFIED_WAVE=" +
                 json.dumps(guides, separators=(",", ":")) + ";\n")
    print(f"guides PASS exported {len(guides)} bytes {os.path.getsize(gpath)}", flush=True)

    for e in registry: e.pop("_defender_placed", None)
    json.dump(registry, open(os.path.join(OUT, "registry_verified_wave.json"), "w"), indent=1)
    json.dump([e for e in registry if e["verdict"] == "FLAGGED"],
              open(os.path.join(OUT, "flagged_verified_wave.json"), "w"), indent=1)

    def tally(es):
        return {"checked": len(es),
                "pass": sum(1 for e in es if e["verdict"] == "PASS"),
                "flagged": sum(1 for e in es if e["verdict"] == "FLAGGED"),
                "pairs": sum(1 for e in es if e["kind"] == "pair"),
                "pairs_pass": sum(1 for e in es if e["kind"] == "pair" and e["verdict"] == "PASS"),
                "singles": sum(1 for e in es if e["kind"] == "single"),
                "singles_pass": sum(1 for e in es if e["kind"] == "single" and e["verdict"] == "PASS"),
                "motions": len({e["motion_id"] for e in es}),
                "clips": len({e[k] for e in es for k in ("a_clip", "d_clip") if e[k]})}
    counts = {
        "date": "2026-12-17",
        "fk_equivalence_max_diff_m": maxdiff,
        "denominators": {"verified_hashes": 4829, "verified_motions": 932,
                         "bank_records": 14999, "index_motions": 8168,
                         "existing_wired_guides_unique_keys": 696,
                         "existing_wired_guide_clips": len(existing_clips)},
        "overlap_excluded_clips_in_existing_696": len(overlap),
        "overlap_excluded_motions": len({r["motion"] for r in overlap}),
        "unavailable_clips": [r["cid"] for r in unavailable],
        "unconvertible_clips": [{"cid": m["cid"], "motion_id": m["motion"],
                                 "name": m["name"], "error": m["error"]}
                                for m in unconvertible],
        "clips_in": len(metas),
        "clips_in_by_source": dict(collections.Counter(m["source"] for m in metas)),
        "clips_in_motions": len({m["motion"] for m in metas}),
        "clips_with_j_opponent": sum(1 for m in metas if m["opp"]),
        "totals": tally(registry),
        "by_family": {fam: tally([e for e in registry if e["family"] == fam])
                      for fam in sorted({e["family"] for e in registry})},
        "by_segment": dict(collections.Counter(e["segment_branch"] for e in registry)),
        "flag_reasons_top": collections.Counter(
            r.split(":")[0].split(" sustained")[0]
            for e in registry for r in e["reasons"]).most_common(12),
        "guides_exported_pass": len(guides),
        "guides_pass_named": sum(1 for g in guides.values()
                                 if g["name"] not in ("TBD",) and not g["name"].startswith("motion ")),
        "dup_keys_vs_existing_696": dup_keys,
        "batch8_pairs": {"total": len(b8_report),
                         "both_clips_converted": sum(1 for r in b8_report if r["clips_converted"] == 2),
                         "paired_in_registry": sum(1 for r in b8_report if r["paired_in_registry"]),
                         "paired_pass": sum(1 for r in b8_report if r["verdict"] == "PASS"),
                         "detail": b8_report},
    }
    json.dump(counts, open(os.path.join(OUT, "counts_verified_wave.json"), "w"), indent=1)
    print(json.dumps({k: counts[k] for k in
                      ("clips_in", "clips_in_by_source", "totals",
                       "guides_exported_pass", "guides_pass_named")}, indent=1))
    print("batch8", {k: v for k, v in counts["batch8_pairs"].items() if k != "detail"})
    print(f"done {time.time()-t0:.0f}s")

if __name__ == "__main__":
    main()
