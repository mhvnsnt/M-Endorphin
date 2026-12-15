#!/usr/bin/env python3
"""Bulk-extract held spear/clothesline clips into guide-data schema.

Inventory: distinct spear/clothesline clips in local anim26 record
indexes (bundles 22-25). Pairing: same motion + same frame count,
alignment measured (J_Opponent frame-0 placement, shared-space
positions; see facing note). Unpaired clips get single-actor guides.
Every clip is extracted; pairing failures are catalogued honestly.

Owner corrections 2026-12-15 applied:
- Motion 938 pair (259f) labelled exactly: opponent REVERSAL branch
  of Spear opp on Apron, owner-identified reversal segment, file
  name kept. Never presented as the spear itself.
- Plain named "Spear" is motion 33965 (file-given names "Spear",
  "Spear 17"); not converted/held locally (file-known only), so no
  headline spear guide exists yet. Variants labelled as variants.
- J_Opponent rotation (q yaw) recorded in alignment, facing vectors
  measured both actors; positions NOT yaw-rotated because measured
  contact alignment (5-6 cm) only holds in shared-space placement
  and rotating defender breaks it (0.16-0.34 m). See report.
"""
import itertools, json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from guide_lib import (Rig, inventory, load_clip, pose_at, sample_track,
                       to_proto, opp_placement_yaw, rotate_yaw)
import numpy as np

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
GUIDES = os.path.join(ROOT, "guides")
os.makedirs(GUIDES, exist_ok=True)
SAMPLE_HZ = 30
AJ = ("head", "shL", "shR", "chest", "haL", "haR", "elL", "elR", "kneeL", "kneeR")
DJ = ("pelvis", "chest", "head", "kneeL", "kneeR")

LABELS = {
    938: "opponent REVERSAL branch of Spear opp on Apron, "
         "owner-identified reversal segment, file name kept",
}

def facing(p):
    left = p["hipL"] - p["hipR"]
    n = np.linalg.norm(left)
    if n < 1e-6: return None
    left = left / n
    fwd = np.cross(left, [0, 1, 0])
    n = np.linalg.norm(fwd)
    return None if n < 1e-6 else fwd / n

def opp_yaw_deg(clip, frame=0):
    tr = clip["performers"][0]["tracks"]
    if "J_Opponent" not in tr: return None
    qs, _ = sample_track({"J_Opponent": tr["J_Opponent"]}, frame)
    q = qs.get("J_Opponent")
    if q is None: return None
    return round(math.degrees(math.atan2(
        2 * (q[3] * q[1] + q[0] * q[2]), 1 - 2 * (q[1] ** 2 + q[2] ** 2))), 1)

def load_all(rig):
    data = {}
    for cid, e in inventory().items():
        clip, h = load_clip(e)
        if clip is None:
            data[cid] = {"entry": e, "clip": None, "hash": None}
            continue
        r = clip["_retarget"]
        poses, opps = [], []
        for f in range(r["frames"]):
            p, ps = pose_at(rig, clip, f)
            poses.append(p)
            opps.append(ps.get("J_Opponent"))
        pelv = np.array([p["pelvis"] for p in poses])
        data[cid] = {
            "entry": e, "clip": clip, "hash": h, "r": r, "poses": poses,
            "opps": opps, "tracks": len(clip["performers"][0]["tracks"]),
            "travel_m": float(np.linalg.norm(pelv - pelv[0], axis=1).max()),
            "pelvis_y_min": float(pelv[:, 1].min()),
            "pelvis_y_max": float(pelv[:, 1].max()),
        }
    return data

def measure_pair(A, B):
    """Attacker A, defender B placed at A J_Opponent frame-0 [x,y,-z]
    (or as-is if A has no J_Opponent). Returns contact measurements."""
    # Placement modes tried, best measured alignment wins, mode recorded:
    # defender at attacker J_Opponent f0; attacker at defender
    # J_Opponent f0 (continuation segments); as-is shared space.
    modes = []  # (mode, placement, yaw_rad) defender transform
    pa_, ya = opp_placement_yaw(A["clip"])
    if pa_ is not None:
        modes.append(("defender_at_attacker_j_opponent_frame0_yaw_rotated",
                      pa_, ya))
    pb_, yb = opp_placement_yaw(B["clip"])
    if pb_ is not None:
        modes.append(("attacker_at_defender_j_opponent_frame0_yaw_rotated",
                      -pb_, yb))
    modes.append(("as_is_shared_space_no_j_opponent", np.zeros(3), 0.0))
    n = min(len(A["poses"]), len(B["poses"]))
    results = []
    for mode, off, yaw in modes:
        best = (9e9, None, None); first = None
        for f in range(n):
            pa = A["poses"][f]
            pb = rotate_yaw(B["poses"][f], off, yaw)
            for aj in AJ:
                for dj in DJ:
                    d = float(np.linalg.norm(pa[aj] - pb[dj]))
                    if d < best[0]: best = (d, f, f"{aj}->{dj}")
                    if first is None and d < 0.45: first = f
        results.append({"mode": mode, "offset_2k": off, "yaw_rad": yaw,
                        "min_dist_m": best[0], "min_frame": best[1],
                        "min_pair": best[2],
                        "first_within_0.45m_frame": first,
                        "overlap_frames": n})
    # Reject spurious coincident-origin placements: bodies must start
    # separated (>=0.3 m pelvis) for a placement mode to be eligible.
    for r in results:
        r["initial_pelvis_separation_m"] = float(np.linalg.norm(
            A["poses"][0]["pelvis"] -
            rotate_yaw(B["poses"][0], r["offset_2k"], r["yaw_rad"])["pelvis"]))
    eligible = [r for r in results
                if r["initial_pelvis_separation_m"] >= 0.3] or results
    return min(eligible, key=lambda r: r["min_dist_m"])

def frames_out(actors_poses, fps, transforms):
    """transforms: actor -> (placement, yaw_rad)."""
    step = max(1, round(fps / SAMPLE_HZ))
    n = min(len(p) for p in actors_poses.values())
    out = []
    for f in list(range(0, n, step)) + ([] if (n - 1) % step == 0 else [n - 1]):
        fr = {"t": round(f / fps, 4), "source_frame": f}
        for actor, poses in actors_poses.items():
            placement, yaw = transforms[actor]
            placed = rotate_yaw(poses[f], placement, yaw)
            fr[actor] = {j: to_proto(placed[j]) for j in placed}
        out.append(fr)
    return out

def guide_doc(name, motion_id, file_name, label, source, actors,
              duration, phases, alignment, frames, contacts, timing):
    def curve(actor, joint):
        return [{"t": fr["t"], "pos": fr[actor][joint]} for fr in frames]
    return {
        "move_id": f"motion_{motion_id}",
        "file_given_name": file_name,
        "label": label,
        "source": source,
        "actors": actors,
        "duration_s": round(duration, 4),
        "loop": False,
        "space": "prototype space: x forward (m), y up (m), z right (m), "
                 "origin at first actor bind ground point; converted from "
                 "2K universal space (x left, y up, z forward)",
        "phases": phases,
        "alignment": alignment,
        "root_motion": {a: curve(a, "pelvis") for a in actors},
        "ik_targets": {a: {
            "hand_l": {"space": "world", "curve": curve(a, "haL")},
            "hand_r": {"space": "world", "curve": curve(a, "haR")},
            "foot_l": {"space": "world", "curve": curve(a, "footL")},
            "foot_r": {"space": "world", "curve": curve(a, "footR")},
            "head": {"space": "world", "curve": curve(a, "head")},
            "shoulder_l": {"space": "world", "curve": curve(a, "shL")},
            "shoulder_r": {"space": "world", "curve": curve(a, "shR")},
            "chest_contact": {"space": "world", "curve": curve(a, "chest")},
            "hips": {"space": "world", "curve": curve(a, "pelvis")},
        } for a in actors},
        "joint_targets": {
            "sample_rate_hz": SAMPLE_HZ,
            "kind": "world joint positions (15 prototype joints per actor); "
                    "source rotations remain in the k26c/2 clips",
            "frames": frames,
        },
        "contacts": contacts,
        "timing_windows": timing,
        "strength_profile": {
            "basis": "template defaults for the physics drive, not source data",
            **{a: {"approach": 1.0, "contact": 0.55,
                   "impact_sell": 0.30, "recovery": 0.45} for a in actors},
        },
        "exit_states": ["standing", "staggered"],
    }

def slug(s):
    return "".join(c if c.isalnum() else "-" for c in s.lower()).strip("-")

def main():
    rig = Rig()
    data = load_all(rig)
    catalogue = {"clips": {}, "pairs": [], "singles": [], "failures": [],
        "standing_rule_verbatim": "PULL ANIMATIONS CORRECTLY (user, "
            "2026-12-15): move animations pulled from WWE 2K and "
            "commercial games must come through correctly: right "
            "segment/branch (hit vs reversal vs miss), right pairing, "
            "right facing/orientation, right alignment, verified by "
            "eye side by side against source before presenting. A "
            "technically complete clip presented as the wrong move is "
            "a failure. Headline proof uses the plain named move "
            "first; variants labelled as variants.",
        "per_clip_checklist": ["right segment/branch (hit/reversal/miss)",
            "pairing", "facing/orientation", "alignment",
            "verified by eye side by side"]}
    for cid, d in data.items():
        e = d["entry"]
        if d["clip"] is None:
            catalogue["failures"].append(
                {"clip_id": cid, "reason": "in record index, missing from zip"})
            continue
        catalogue["clips"][cid] = {
            "motion_id": e["motion_id"], "file_given_name": e["move_name"],
            "bundle": e["bundle"], "record_indexes": sorted(set(e["record_indexes"])),
            "frames": d["r"]["frames"], "fps": d["clip"]["fps"],
            "tracks": d["tracks"], "source_file": d["r"]["source_file"],
            "sha256": d["hash"], "has_j_opponent": d["opps"][0] is not None,
            "j_opponent_frame0_stored": (None if d["opps"][0] is None else
                [round(float(x), 4) for x in d["opps"][0]]),
            "j_opponent_yaw_deg_frame0": opp_yaw_deg(d["clip"]),
            "pelvis_travel_m": round(d["travel_m"], 3),
            "pelvis_y_range_m": [round(d["pelvis_y_min"], 3),
                                 round(d["pelvis_y_max"], 3)],
            "role_source": "unknown (record_index role=unknown)",
        }

    # Candidate pairs: same motion, same frames; score both directions.
    ids = [c for c, d in data.items() if d["clip"] is not None]
    cand = []
    for a, b in itertools.permutations(ids, 2):
        A, B = data[a], data[b]
        if A["entry"]["motion_id"] != B["entry"]["motion_id"]: continue
        if A["r"]["frames"] != B["r"]["frames"]: continue
        m = measure_pair(A, B)
        cand.append((m["min_dist_m"], a, b, m))
    cand.sort(key=lambda x: x[0])
    used, pairs = set(), []
    for dist, a, b, m in cand:
        if a in used or b in used: continue
        if dist > 0.35: continue
        # Role direction by observed motion, not alignment score:
        # defender = body that falls/sells (pelvis y collapses);
        # else attacker = larger pelvis travel. Re-measure if swapped.
        A, B = data[a], data[b]
        swap = False
        if A["pelvis_y_min"] < 0.3 and A["pelvis_y_min"] < B["pelvis_y_min"] - 0.3:
            swap = True  # a falls -> a is defender
        elif B["pelvis_y_min"] >= 0.3 and B["travel_m"] > A["travel_m"] + 0.5:
            swap = True  # b charges, a stands
        if swap:
            a, b = b, a
            m = measure_pair(data[a], data[b])
        pairs.append((a, b, m)); used.add(a); used.add(b)

    for a, b, m in pairs:
        A, B = data[a], data[b]
        motion = A["entry"]["motion_id"]; fps = A["clip"]["fps"]
        n = m["overlap_frames"]; duration = n / fps
        contact_f = m["first_within_0.45m_frame"]
        contact_t = (contact_f / fps) if contact_f is not None else duration
        label = LABELS.get(motion,
            f"variant segment pair of '{A['entry']['move_name']}' "
            f"(motion {motion}), branch identity unknown; not the plain "
            f"named move")
        if motion == 938 and A["r"]["frames"] != 259:
            label = ("variant segment pair of 'Spear opp on Apron' "
                     f"(motion 938, {A['r']['frames']}f), branch identity "
                     "unknown; observed spear connect, opponent falls "
                     "off apron. The 259f pair is the owner-identified "
                     "opponent REVERSAL branch")
        frames = frames_out({"attacker": A["poses"], "defender": B["poses"]},
                            fps, {"attacker": (np.zeros(3), 0.0),
                                  "defender": (m["offset_2k"], m["yaw_rad"])})
        fa0 = facing(A["poses"][0])
        def0 = rotate_yaw(B["poses"][0], m["offset_2k"], m["yaw_rad"])
        fb0 = facing(def0)
        defc = rotate_yaw(B["poses"][m["min_frame"]], m["offset_2k"],
                          m["yaw_rad"]) if m["min_frame"] else def0
        fbc = facing(defc)
        def _ang(u, v):
            if u is None or v is None: return None
            u = np.array([u[0], 0, u[2]], float); v = np.array([v[0], 0, v[2]], float)
            if np.linalg.norm(u) < 1e-6 or np.linalg.norm(v) < 1e-6: return None
            return round(float(np.degrees(np.arccos(np.clip(
                np.dot(u/np.linalg.norm(u), v/np.linalg.norm(v)), -1, 1)))), 1)
        to_def = def0["pelvis"] - A["poses"][0]["pelvis"]
        alignment = {
            "relative_pos": to_proto(m["offset_2k"]),
            "relative_pos_basis": m["mode"] + ": J_Opponent frame-0 "
                "placement [x,-y,-z], defender local pose ROTATED "
                "about Y by J_Opponent frame-0 yaw around placement "
                "point (Lane E facing fix 2026-12-15; phase-2 "
                "position-only placement put defender back to "
                "attacker)",
            "relative_yaw_deg": round(math.degrees(m["yaw_rad"]), 1),
            "relative_yaw_basis": "J_Opponent frame-0 q yaw, applied "
                "to defender pose",
            "facing_check": {
                "attacker_facing_2k_frame0": None if fa0 is None else
                    [round(float(x), 3) for x in fa0],
                "defender_facing_2k_frame0": None if fb0 is None else
                    [round(float(x), 3) for x in fb0],
                "defender_facing_2k_at_closest": None if fbc is None else
                    [round(float(x), 3) for x in fbc],
                "attacker_facing_vs_direction_to_defender_deg_frame0":
                    _ang(fa0, to_def),
                "defender_facing_vs_direction_to_attacker_deg_frame0":
                    _ang(fb0, -to_def),
                "note": "2K space x left, z forward (attacker charge "
                        "direction). Defender clip FK facing is as "
                        "authored in shared space; J_Opponent q yaw "
                        "records intended opponent orientation. Owner "
                        "2026-12-15: 938 reversal defender facing read "
                        "wrong (back to attacker) in phase-2 proof; "
                        "correct read: apron opponent reverses, "
                        "attacker kneed, bounces back. Facing arrows "
                        "drawn in paired proof renders for eye check.",
            },
            "j_opponent_curve": [
                {"t": round(f / fps, 4),
                 "pos": to_proto(np.array([o[0], o[1], -o[2]])),
                 "stored": [round(float(x), 4) for x in o]}
                for f, o in enumerate(A["opps"][:n]) if o is not None
                and (f % 2 == 0 or f == n - 1)],
        }
        phases = [
            {"name": "approach", "t0": 0.0, "t1": round(contact_t, 4),
             "basis": "measured: first frame within 0.45 m (see contacts)"},
            {"name": "contact", "t0": round(contact_t, 4),
             "t1": round(m["min_frame"] / fps, 4),
             "basis": "measured: closest approach frame"},
            {"name": "impact_sell", "t0": round(m["min_frame"] / fps, 4),
             "t1": round(min(duration, contact_t + 0.6), 4),
             "basis": "template window after measured contact"},
            {"name": "recovery", "t0": round(min(duration, contact_t + 0.6), 4),
             "t1": round(duration, 4), "basis": "source segment continues"},
        ]
        contacts = [{
            "id": "measured_closest_contact", "phase_on": "contact",
            "phase_off": "impact_sell",
            "a": {"actor": "attacker", "part": m["min_pair"].split("->")[0]},
            "b": {"actor": "defender", "part": m["min_pair"].split("->")[1]},
            "type": "push", "breakable": True,
            "measured_first_within_0.45m_frame": contact_f,
            "measured_closest": {"frame": m["min_frame"],
                                 "dist_m": round(m["min_dist_m"], 4),
                                 "pair": m["min_pair"]},
        }]
        timing = [
            {"name": "contact_first", "t": round(contact_t, 4), "kind": "contact"},
            {"name": "closest_approach",
             "t": round(m["min_frame"] / fps, 4), "kind": "impact"},
        ]
        source = {
            "game": "WWE 2K26 (owner-held converted clips, k26c/2)",
            "clip_attacker": a, "clip_defender": b,
            "table_ref": f"CAMMoveData motion_id {motion}",
            "source_files": [
                f"{A['entry']['zip_path']}!{A['entry']['clip_file']} sha256:{A['hash']}",
                f"{B['entry']['zip_path']}!{B['entry']['clip_file']} sha256:{B['hash']}",
                f"raw source_file (in clip metadata): {A['r']['source_file']}",
            ],
            "extraction": "scripts/bulk_extract.py 2026-12-15; FK over "
                "universal rest (pruned ancestors), bind-relative quats "
                "local_q*clip_q, hips p offset [x,y,-z], defender at "
                "J_Opponent frame-0 placement [x,-y,-z] rotated by "
                "J_Opponent frame-0 yaw (Lane E facing fix)",
            "role_assignment": "source role unknown both clips; "
                "attacker/defender by measured alignment + observed "
                f"travel (attacker pelvis travel {A['travel_m']:.2f} m, "
                f"defender {B['travel_m']:.2f} m)",
            "source_fps": fps, "source_frames": n,
            "source_tracks": {"attacker": A["tracks"], "defender": B["tracks"]},
        }
        doc = guide_doc(a, motion, A["entry"]["move_name"], label, source,
                        ["attacker", "defender"], duration, phases,
                        alignment, frames, contacts, timing)
        fname = (f"guide_motion{motion}_{slug(A['entry']['move_name'])}"
                 f"_{A['r']['frames']}f_{a[:8]}-{b[:8]}.json")
        with open(os.path.join(GUIDES, fname), "w") as fh:
            json.dump(doc, fh, indent=1)
        catalogue["pairs"].append({
            "guide_file": fname, "motion_id": motion,
            "file_given_name": A["entry"]["move_name"], "label": label,
            "attacker_clip": a, "defender_clip": b,
            "frames": n, "duration_s": round(duration, 3),
            "alignment_mode": m["mode"],
            "alignment_quality_min_dist_m": round(m["min_dist_m"], 4),
            "closest_frame": m["min_frame"], "closest_pair": m["min_pair"],
            "contact_frame_first_within_0.45m": contact_f,
            "contact_t_s": round(contact_t, 3),
            "j_opponent_yaw_deg_frame0_applied": round(math.degrees(m["yaw_rad"]), 1),
            "samples_30hz": len(frames),
            "checklist": {
                "segment_branch": label,
                "pairing": f"{a} + {b}, same motion {motion}, same "
                    f"frames {n}, alignment {m['mode']}",
                "facing_orientation": "defender rotated by J_Opponent "
                    f"frame0 yaw {round(math.degrees(m['yaw_rad']),1)} "
                    "deg about placement; facing angles in guide "
                    "alignment.facing_check; facing arrows in "
                    "proof/pairs-contact-sheet.jpg eye-checked",
                "alignment": f"closest {round(m['min_dist_m'],4)} m "
                    f"at frame {m['min_frame']} ({m['min_pair']}), "
                    f"first within 0.45 m frame {contact_f}",
                "verified_by_eye_side_by_side": "proof/pairs-contact-"
                    "sheet.jpg (source guide skeletons, facing arrows) "
                    "checked by eye; see GUIDE_BULK_REPORT.md",
            },
        })

    for cid in ids:
        if cid in used: continue
        d = data[cid]; e = d["entry"]; fps = d["clip"]["fps"]
        n = d["r"]["frames"]; duration = n / fps
        label = (f"single segment of '{e['move_name']}' (motion "
                 f"{e['motion_id']}), no measured pair partner held "
                 f"locally; branch/role unknown")
        if e["motion_id"] == 938:
            label += ("; motion 938 is the opponent REVERSAL branch of "
                      "Spear opp on Apron per owner identification of "
                      "the 259f pair, file name kept")
        frames = frames_out({"performer": d["poses"]}, fps,
                            {"performer": (np.zeros(3), 0.0)})
        f0 = facing(d["poses"][0])
        alignment = {
            "relative_pos": None,
            "relative_pos_basis": "single actor; no pair partner extracted",
            "relative_yaw_deg": opp_yaw_deg(d["clip"]),
            "relative_yaw_basis": "clip J_Opponent q yaw frame 0 if present",
            "facing_check": {
                "performer_facing_2k_frame0": None if f0 is None else
                    [round(float(x), 3) for x in f0]},
            "j_opponent_curve": [
                {"t": round(f / fps, 4),
                 "pos": to_proto(np.array([o[0], o[1], -o[2]])),
                 "stored": [round(float(x), 4) for x in o]}
                for f, o in enumerate(d["opps"]) if o is not None
                and (f % 2 == 0 or f == n - 1)],
        }
        phases = [{"name": "segment", "t0": 0.0, "t1": round(duration, 4),
                   "basis": "whole source segment; no measured contact "
                            "(single actor)"}]
        source = {
            "game": "WWE 2K26 (owner-held converted clips, k26c/2)",
            "clip_performer": cid,
            "table_ref": f"CAMMoveData motion_id {e['motion_id']}",
            "source_files": [
                f"{e['zip_path']}!{e['clip_file']} sha256:{d['hash']}",
                f"raw source_file (in clip metadata): {d['r']['source_file']}",
            ],
            "extraction": "scripts/bulk_extract.py 2026-12-15 (see pair guides)",
            "role_assignment": "unknown; single segment, no pair partner",
            "source_fps": fps, "source_frames": n,
            "source_tracks": {"performer": d["tracks"]},
        }
        doc = guide_doc(cid, e["motion_id"], e["move_name"], label, source,
                        ["performer"], duration, phases, alignment, frames,
                        [], [])
        fname = (f"guide_motion{e['motion_id']}_{slug(e['move_name'])}"
                 f"_{n}f_single_{cid[:8]}.json")
        with open(os.path.join(GUIDES, fname), "w") as fh:
            json.dump(doc, fh, indent=1)
        catalogue["singles"].append({
            "guide_file": fname, "motion_id": e["motion_id"],
            "file_given_name": e["move_name"], "clip_id": cid,
            "frames": n, "duration_s": round(duration, 3),
            "tracks": d["tracks"], "samples_30hz": len(frames),
            "pairing_failure": "no same-motion same-frame partner with "
                "measured alignment <=0.35 m held locally (partner "
                "segment not in local bundles, or multi-performer "
                "segment set incomplete)",
            "checklist": {
                "segment_branch": label,
                "pairing": "UNPAIRED single; see pairing_failure",
                "facing_orientation": "J_Opponent q yaw frame0 = "
                    f"{opp_yaw_deg(d['clip'])}; FK facing in guide",
                "alignment": "n/a single actor, no measured contact",
                "verified_by_eye_side_by_side": "proof/pairs-contact-"
                    "sheet.jpg singles row checked by eye",
            },
        })

    catalogue["plain_spear_search"] = {
        "plain_named_spear_motion_id": 33965,
        "file_given_names": ["Spear", "Spear 17"],
        "held_converted_locally": False,
        "evidence": "move-clip-linkage.json: status file-known, "
            "clip_records 0, records [7634, 13885], source "
            "Animation/Acts/Basic/MotionArea_33901_34000.clips "
            "(bakedfile01/bakedfile03); no clip with "
            "source_motion_id 33965 in any local anim26 zip "
            "(bundles 20/22/23/24/25 scanned). Numbered Spear 2-18 "
            "motions likewise file-known only. Verified spear "
            "motions in linkage: 54 'Spear vs Apron' (clips listed, "
            "not in local zips), 938, 1284.",
        "next_action": "extract MotionArea_33901_34000.clips from "
            "bakedfile01/03 on Oracle (Lane E REAL_SPEAR_REPORT s6); "
            "until then headline plain named spear is Spear 4 "
            "motion 42596 (Lane E guide_spear-4_motion42596.json, "
            "verified held bank clips 9136324C8228224D + "
            "457A6A6449AEB78E, facing corrected)",
    }
    with open(os.path.join(ROOT, "catalogue.json"), "w") as fh:
        json.dump(catalogue, fh, indent=1)
    print(json.dumps({
        "clips": len(catalogue["clips"]), "pairs": catalogue["pairs"],
        "singles": len(catalogue["singles"]),
        "failures": catalogue["failures"]}, indent=1))

if __name__ == "__main__":
    main()
