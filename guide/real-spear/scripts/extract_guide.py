#!/usr/bin/env python3
"""Extract Dynamic Move Layer guides with CORRECT paired facing.

Correction vs phase-2 guide/scripts/extract_guide.py (owner, Dec 15 2026
13:22-13:26 CST): phase 2 placed the defender at the attacker
J_Opponent frame-0 position but did NOT apply its rotation, so the
defender's back was toward the attacker. J_Opponent frame-0 q is a
180-degree yaw (0,+/-1,0,0) on every pair checked here; the defender
pose must be rotated by that yaw about the placement point. Verified
by eye: motion 938 then reads as the owner identified it (opponent on
apron reverses the spear, knee up, attacker bounces back), and
"Spear 4" reads as a plain spear takedown (defender facing attacker,
folded over, both to mat, attacker recovers standing, defender down).

Placement: defender origin = attacker J_Opponent frame-0 p with y,z
negated (top-rope-savi-quality/RIG_ROUND_BRIEF.md), defender local
pose rotated about Y by the J_Opponent frame-0 yaw.
FK/space conversion: same validated method as phase 2 (guide_lib).
Output space: prototype x=forward, y=up, z=right.
"""
import argparse, hashlib, json, math, os, sys, zipfile
import numpy as np

HOME = os.path.expanduser("~")
ROOT = os.path.join(HOME, "workspace/m-endorphin-phase3/real-spear")
sys.path.insert(0, os.path.join(
    HOME, "workspace/m-endorphin-phase3/guide-bulk/scripts"))
from guide_lib import Rig, pose_at, sample_track, to_proto  # noqa: E402

CHECKLIST_KEYS = ["segment_branch", "pairing", "facing_orientation",
                  "alignment", "eye_verification"]


def load_clip(spec):
    """spec: path.json  OR  path.zip!anim26/HASH.json"""
    if "!" in spec:
        zpath, entry = spec.split("!", 1)
        with zipfile.ZipFile(zpath) as zf:
            raw = zf.read(entry)
    else:
        raw = open(spec, "rb").read()
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def facing_2k(pose):
    """Horizontal facing from shoulder axis (rig faces +Z, left +X)."""
    left = pose["shL"] - pose["shR"]
    left[1] = 0.0
    n = np.linalg.norm(left)
    if n < 1e-6:
        return np.array([0.0, 0.0, 1.0])
    left = left / n
    return np.cross(left, [0.0, 1.0, 0.0])  # left x up = forward


def angle_deg(a, b):
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    return round(float(np.degrees(np.arccos(np.clip(np.dot(a, b), -1, 1)))), 1)


def extract(atk_spec, def_spec, observed_label, checklist, out_path,
            sample_hz=30):
    rig = Rig()
    atk, atk_hash = load_clip(atk_spec)
    dfn, def_hash = load_clip(def_spec)
    fps = atk["fps"]
    nframes = atk["_retarget"]["frames"]
    assert dfn["_retarget"]["frames"] == nframes and dfn["fps"] == fps
    assert atk["_retarget"]["source_motion_id"] == \
        dfn["_retarget"]["source_motion_id"]
    motion_id = atk["_retarget"]["source_motion_id"]
    name = atk["_retarget"]["move_name"]

    # Paired alignment from attacker J_Opponent frame 0 (position + yaw).
    _, ps0 = pose_at(rig, atk, 0)
    qs0, _ = sample_track(atk["performers"][0]["tracks"], 0)
    opp_p = ps0["J_Opponent"]          # stored (raw 2K axes)
    opp_q = qs0["J_Opponent"]          # xyzw
    placement = np.array([opp_p[0], -opp_p[1], -opp_p[2]])
    yaw = 2.0 * math.atan2(float(opp_q[1]), float(opp_q[3]))
    cy, sy = math.cos(yaw), math.sin(yaw)

    def place_defender(pose):
        out = {}
        for j, p in pose.items():
            x, y, z = p
            out[j] = placement + np.array(
                [cy * x + sy * z, y, -sy * x + cy * z])
        return out

    step = max(1, round(fps / sample_hz))
    frames_out, opp_curve = [], []
    contact = {"frame": None, "min_dist_m": 9e9, "min_frame": None,
               "pair": None}
    root_peak = (0.0, 0)
    prev_root = None
    pelvis_y = {"attacker": [], "defender": []}
    for f in range(nframes):
        pa, psa = pose_at(rig, atk, f)
        pd_local, _ = pose_at(rig, dfn, f)
        pd = place_defender(pd_local)
        pelvis_y["attacker"].append(float(pa["pelvis"][1]))
        pelvis_y["defender"].append(float(pd["pelvis"][1]))
        for aj in ("head", "shL", "shR", "chest"):
            for dj in ("pelvis", "chest"):
                d = float(np.linalg.norm(pa[aj] - pd[dj]))
                if d < contact["min_dist_m"]:
                    contact.update(min_dist_m=d, min_frame=f,
                                   pair=f"{aj}->{dj}")
                if contact["frame"] is None and d < 0.45:
                    contact["frame"] = f
        if prev_root is not None:
            sp = float(np.linalg.norm(pa["pelvis"] - prev_root)) * fps
            if sp > root_peak[0]:
                root_peak = (sp, f)
        prev_root = pa["pelvis"]
        if f % step == 0 or f == nframes - 1:
            frames_out.append({
                "t": round(f / fps, 4), "source_frame": f,
                "attacker": {j: to_proto(p) for j, p in pa.items()},
                "defender": {j: to_proto(p) for j, p in pd.items()},
            })
            opp = psa.get("J_Opponent", opp_p)
            opp_curve.append({
                "t": round(f / fps, 4),
                "pos": to_proto(np.array([opp[0], -opp[1], -opp[2]])),
                "stored": [round(float(x), 4) for x in opp]})
    contact_t = contact["frame"] / fps
    duration = nframes / fps

    # Facing check at frame 0 (recorded, not asserted from labels).
    pa0, _ = pose_at(rig, atk, 0)
    pd0 = place_defender(pose_at(rig, dfn, 0)[0])
    fa, fd = facing_2k(pa0), facing_2k(pd0)
    to_def = pd0["pelvis"] - pa0["pelvis"]
    to_def[1] = 0.0
    facing_check = {
        "attacker_facing_2k": [round(float(x), 3) for x in fa],
        "defender_facing_2k": [round(float(x), 3) for x in fd],
        "attacker_facing_vs_direction_to_defender_deg":
            angle_deg(fa, to_def),
        "defender_facing_vs_direction_to_attacker_deg":
            angle_deg(fd, -to_def),
        "basis": "shoulder-axis facing at source frame 0 after "
                 "J_Opponent yaw rotation; small angle = facing the "
                 "other body",
    }

    def curve(actor, joint):
        return [{"t": fr["t"], "pos": fr[actor][joint]}
                for fr in frames_out]

    guide = {
        "move_id": f"motion_{motion_id}",
        "file_given_name": name,
        "observed_label": observed_label,
        "source": {
            "game": "WWE 2K26 (owner-held clips, k26c/2 converted)",
            "clip_attacker": atk["_retarget"]["source_clip"],
            "clip_defender": dfn["_retarget"]["source_clip"],
            "table_ref": f"CAMMoveData motion_id {motion_id}",
            "source_files": [
                f"{atk_spec} sha256:{atk_hash}",
                f"{def_spec} sha256:{def_hash}",
                f"raw source_file (clip metadata): "
                f"{atk['_retarget']['source_file']}",
            ],
            "extraction": "real-spear/scripts/extract_guide.py, "
                          "2026-12-15; FK over universal 175-joint "
                          "rest, bind-relative quats, defender placed "
                          "at attacker J_Opponent frame-0 [x,-y,-z] "
                          "AND rotated by J_Opponent frame-0 yaw "
                          "(phase-2 omission corrected)",
            "role_assignment": "source role unknown in files "
                               "(action_role=null); attacker/defender "
                               "assigned by observed motion + _root "
                               "turn (attacker sync clip _root yaw "
                               "180 deg, defender _root identity on "
                               "pairs checked)",
            "source_fps": fps, "source_frames": nframes,
            "source_tracks": {
                "attacker": len(atk["performers"][0]["tracks"]),
                "defender": len(dfn["performers"][0]["tracks"])},
            "j_opponent_track": {
                "attacker_keys": sorted(
                    atk["performers"][0]["tracks"]["J_Opponent"].keys()),
                "defender_keys": sorted(
                    dfn["performers"][0]["tracks"]["J_Opponent"].keys()),
            },
        },
        "pull_checklist": checklist,
        "actors": ["attacker", "defender"],
        "duration_s": round(duration, 4),
        "loop": False,
        "space": "prototype space: x forward (m), y up (m), z right "
                 "(m), origin at attacker bind ground point",
        "phases": [
            {"name": "approach", "t0": 0.0, "t1": round(contact_t, 4),
             "basis": "measured: first frame attacker head/shoulder/"
                      "chest within 0.45 m of defender pelvis/chest"},
            {"name": "contact", "t0": round(contact_t, 4),
             "t1": round(contact["min_frame"] / fps, 4),
             "basis": "measured: closest approach frame"},
            {"name": "impact_sell",
             "t0": round(contact["min_frame"] / fps, 4),
             "t1": round(min(duration, contact_t + 0.6), 4),
             "basis": "template window after measured contact"},
            {"name": "recovery",
             "t0": round(min(duration, contact_t + 0.6), 4),
             "t1": round(duration, 4),
             "basis": "observed segment tail (see observed_label)"},
        ],
        "alignment": {
            "relative_pos": to_proto(placement),
            "relative_pos_basis": "attacker J_Opponent frame-0 stored "
                                  f"{[round(float(x), 4) for x in opp_p]}"
                                  " converted [x,-y,-z]",
            "relative_yaw_deg": round(math.degrees(yaw), 1),
            "relative_yaw_basis": "attacker J_Opponent frame-0 q "
                                  f"{[round(float(x), 3) for x in opp_q]}"
                                  " (xyzw); defender pose rotated by "
                                  "this yaw about placement",
            "facing_check_frame0": facing_check,
            "j_opponent_curve": opp_curve,
        },
        "root_motion": {
            "attacker": curve("attacker", "pelvis"),
            "defender": curve("defender", "pelvis"),
        },
        "ik_targets": {
            actor: {
                "hand_l": {"space": "world", "curve": curve(actor, "haL")},
                "hand_r": {"space": "world", "curve": curve(actor, "haR")},
                "foot_l": {"space": "world",
                           "curve": curve(actor, "footL")},
                "foot_r": {"space": "world",
                           "curve": curve(actor, "footR")},
                "head": {"space": "world", "curve": curve(actor, "head")},
                "shoulder_l": {"space": "world",
                               "curve": curve(actor, "shL")},
                "shoulder_r": {"space": "world",
                               "curve": curve(actor, "shR")},
                "chest_contact": {"space": "world",
                                  "curve": curve(actor, "chest")},
                "hips": {"space": "world",
                         "curve": curve(actor, "pelvis")},
            } for actor in ("attacker", "defender")
        },
        "joint_targets": {
            "sample_rate_hz": sample_hz,
            "kind": "world joint positions (15 prototype joints per "
                    "actor); source rotations remain in k26c/2 clips",
            "frames": frames_out,
        },
        "contacts": [{
            "id": "attacker_head_shoulder_to_defender_midsection",
            "phase_on": "contact", "phase_off": "impact_sell",
            "a": {"actor": "attacker", "part": "head/shoulder/chest"},
            "b": {"actor": "defender", "part": "pelvis/chest"},
            "type": "push", "breakable": True,
            "measured_first_within_0.45m_frame": contact["frame"],
            "measured_closest": {
                "frame": contact["min_frame"],
                "dist_m": round(contact["min_dist_m"], 4),
                "pair": contact["pair"]},
        }],
        "timing_windows": [
            {"name": "contact_first", "t": round(contact_t, 4),
             "kind": "contact"},
            {"name": "closest_approach",
             "t": round(contact["min_frame"] / fps, 4), "kind": "impact"},
            {"name": "attacker_root_speed_peak",
             "t": round(root_peak[1] / fps, 4), "kind": "state",
             "value_mps": round(root_peak[0], 3)},
        ],
        "strength_profile": {
            "basis": "template defaults for the physics drive, not "
                     "source data",
            "attacker": {"approach": 1.0, "contact": 0.55,
                         "impact_sell": 0.30, "recovery": 0.45},
            "defender": {"approach": 0.85, "contact": 0.45,
                         "impact_sell": 0.30, "recovery": 0.50},
        },
        "observed_end_state": {
            "attacker_pelvis_y_min_m":
                round(min(pelvis_y["attacker"]), 3),
            "attacker_pelvis_y_end_m":
                round(pelvis_y["attacker"][-1], 3),
            "defender_pelvis_y_min_m":
                round(min(pelvis_y["defender"]), 3),
            "defender_pelvis_y_end_m":
                round(pelvis_y["defender"][-1], 3),
        },
        "exit_states": ["standing", "down", "staggered"],
    }
    with open(out_path, "w") as fh:
        json.dump(guide, fh, indent=1)
    print(json.dumps({
        "out": out_path, "bytes": os.path.getsize(out_path),
        "move": name, "motion_id": motion_id,
        "observed_label": observed_label,
        "frames": nframes, "duration_s": round(duration, 3),
        "tracks": guide["source"]["source_tracks"],
        "placement_proto": guide["alignment"]["relative_pos"],
        "yaw_deg": guide["alignment"]["relative_yaw_deg"],
        "facing_check": facing_check,
        "contact_frame": contact["frame"],
        "contact_t": round(contact_t, 3),
        "closest": guide["contacts"][0]["measured_closest"],
        "end_state": guide["observed_end_state"],
    }, indent=1))
    return guide


SPEAR4_CHECKLIST = {
    "segment_branch": "sync takedown pair (154f/154f), plain named "
                      "move; not a reversal/miss/apron variant. The "
                      "201f same-motion segment 9132AC4C822508C4 is a "
                      "separate segment, role unknown, not used as "
                      "headline proof",
    "pairing": "equal frames/fps/source file; attacker 9136324C8228224D"
               " (_root yaw 180) + defender 457A6A6449AEB78E (_root "
               "identity); both carry full J_Opponent p+q tracks with "
               "identical frame-0 p [0,0,-1.111]",
    "facing_orientation": "defender rotated by J_Opponent frame-0 yaw "
                          "180 deg about placement; frame-0 facing "
                          "check recorded in alignment",
    "alignment": "defender origin = J_Opponent frame-0 [x,-y,-z] = "
                 "1.111 m in front of attacker; contact measured, "
                 "not tuned",
    "eye_verification": "contact sheet checked by eye: defender "
                        "faces attacker arms up, attacker lunges "
                        "head/shoulder into midsection arms forked "
                        "forward, defender folds/flips backward, "
                        "both to mat, attacker push-up recovery to "
                        "standing, defender stays down",
}

REVERSAL938_CHECKLIST = {
    "segment_branch": "owner-identified REVERSAL branch of 'Spear opp "
                      "on Apron' (owner Dec 15 2026 13:23 CST); file "
                      "name kept; reversal/interrupt data, never the "
                      "spear itself. CAM names for motion 938 also "
                      "include 'Reversal - Running Spear to Opp on "
                      "Apron'",
    "pairing": "259f/259f pair AF7622E55AE253BC + 4F392CDEDBD486EF, "
               "same source file, identical J_Opponent frame-0 p",
    "facing_orientation": "CORRECTED: defender rotated by J_Opponent"
                          " frame-0 yaw 180 deg (phase 2 omitted it, "
                          "defender back was toward attacker)",
    "alignment": "defender origin = J_Opponent frame-0 [x,-y,-z], "
                 "3.006 m in front, 0.202 m to side",
    "eye_verification": "contact sheet checked by eye: defender "
                        "faces charging attacker, knee raised into "
                        "attacker at contact, attacker bounces back "
                        "bent over and recovers, defender stays on "
                        "feet on apron spot",
}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--only", choices=["spear4", "938"], default=None)
    args = ap.parse_args()
    if args.only in (None, "spear4"):
        extract(
            os.path.join(ROOT, "converted/9136324C8228224D.json"),
            os.path.join(ROOT, "converted/457A6A6449AEB78E.json"),
            "plain named Spear takedown (observed: lunge charge, arms "
            "fork forward, head/shoulder drive through midsection, "
            "defender folded/flipped to mat, both down, attacker "
            "recovers standing, defender stays down)",
            SPEAR4_CHECKLIST,
            os.path.join(ROOT, "guide_spear-4_motion42596.json"))
    if args.only in (None, "938"):
        z = os.path.join(HOME, "workspace/top-rope-anim26-23/"
                               "anim26_23_base.zip")
        extract(
            f"{z}!anim26/AF7622E55AE253BC.json",
            f"{z}!anim26/4F392CDEDBD486EF.json",
            "owner-identified reversal segment of Spear opp on Apron "
            "(owner Dec 15 2026 13:23 CST: opponent on apron reverses "
            "spear, attacker gets kneed and bounces back from "
            "rebound; defender facing corrected)",
            REVERSAL938_CHECKLIST,
            os.path.join(
                ROOT,
                "guide_spear-opp-on-apron_motion938_REVERSAL_"
                "corrected.json"))


if __name__ == "__main__":
    main()
