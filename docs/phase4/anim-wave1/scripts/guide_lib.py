#!/usr/bin/env python3
"""Shared fast FK + clip loading for bulk guide extraction (phase 3 Lane D).

Same method as phase-2 scripts/extract_guide.py (validated there):
FK over universal_rest.json, bind-relative quats local_q*clip_q,
hips p offset [x,y,-z], defender placed at attacker J_Opponent
frame-0 [x,y,-z], output prototype space x=fwd,y=up,z=right.
Speed: rig pruned to ancestors of the 15 guide joints only.
"""
import bisect, csv, glob, hashlib, json, os, zipfile
import numpy as np

HOME = os.path.expanduser("~")
JOINT_MAP = {
    "pelvis": "J_Hips", "chest": "J_Chest", "head": "J_Head",
    "shL": "J_Shoulder_L", "elL": "J_Elbow_L", "haL": "J_Wrist_L",
    "shR": "J_Shoulder_R", "elR": "J_Elbow_R", "haR": "J_Wrist_R",
    "hipL": "J_Leg_L", "kneeL": "J_Knee_L", "footL": "J_Foot_L",
    "hipR": "J_Leg_R", "kneeR": "J_Knee_R", "footR": "J_Foot_R",
}
REST = os.path.join(HOME, "workspace/top-rope-savi-batch1/universal_rest.json")

def qmul(a, b):
    x1, y1, z1, w1 = a; x2, y2, z2, w2 = b
    return np.array([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2,
                     w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2])

def qrot(q, v):
    q = q / np.linalg.norm(q); u = q[:3]
    return v + 2 * np.cross(u, np.cross(u, v) + q[3] * v)

class Rig:
    def __init__(self, rest_path=REST):
        rest = json.load(open(rest_path))
        by_name = {j["name"]: j for j in rest["joints"]}
        keep = set()
        for uj in JOINT_MAP.values():
            n = uj
            while n is not None and n not in keep:
                keep.add(n); n = by_name[n]["parent"]
        self.joints = [j for j in rest["joints"] if j["name"] in keep]
        self.about = rest["_about"]
    def fk(self, clip_q):
        world = {}
        for j in self.joints:
            lq = np.array(j["local_q_xyzw"], float)
            lt = np.array(j["local_t"], float)
            cq = clip_q.get(j["clip_track"])
            if cq is not None:
                lq = qmul(lq, cq)
            if j["parent"] is None:
                wt, wq = lt, lq
            else:
                pt, pq = world[j["parent"]]
                wt, wq = pt + qrot(pq, lt), qmul(pq, lq)
            world[j["name"]] = (wt, wq)
        return world

def sample_track(tr, frame):
    qs, ps = {}, {}
    for k, v in tr.items():
        t = v["t"]
        i = min(max(bisect.bisect_right(t, frame) - 1, 0), len(t) - 1)
        a = 0.0
        if i + 1 < len(t) and t[i + 1] > t[i]:
            a = (frame - t[i]) / (t[i + 1] - t[i])
        if "q" in v:
            q = np.array(v["q"][i*4:i*4+4], float) / 1000.0
            if a > 0:
                q2 = np.array(v["q"][(i+1)*4:(i+1)*4+4], float) / 1000.0
                if np.dot(q, q2) < 0: q2 = -q2
                q = q * (1 - a) + q2 * a
            qs[k] = q / np.linalg.norm(q)
        if "p" in v:
            p = np.array(v["p"][i*3:i*3+3], float) / 10000.0
            if a > 0:
                p2 = np.array(v["p"][(i+1)*3:(i+1)*3+3], float) / 10000.0
                p = p * (1 - a) + p2 * a
            ps[k] = p
    return qs, ps

def to_proto(p):
    return [round(float(p[2]), 4), round(float(p[1]), 4), round(float(-p[0]), 4)]

_NEEDED=None
def pose_at(rig, clip, frame, offset=np.zeros(3)):
    """Returns (dict proto_joint -> np.array 2K-space, ps)."""
    global _NEEDED
    if _NEEDED is None:
        _NEEDED={j["clip_track"] for j in rig.joints}|{"mixamorig:Hips","J_Opponent"}
    tr = {k:v for k,v in clip["performers"][0]["tracks"].items() if k in _NEEDED}
    qs, ps = sample_track(tr, frame)
    w = rig.fk(qs)
    hp = ps["mixamorig:Hips"]
    hips_target = np.array([0.0, 1.03597, 0.0]) + np.array([hp[0], hp[1], -hp[2]])
    delta = hips_target - w["J_Hips"][0] + offset
    return {pj: w[uj][0] + delta for pj, uj in JOINT_MAP.items()}, ps

def inventory():
    """All distinct spear/clothesline clips in local anim26 record indexes."""
    seen = {}
    for csvf in sorted(glob.glob(os.path.join(
            HOME, "workspace/top-rope-anim26-*/record_index_*.csv"))):
        bundle_dir = os.path.dirname(csvf)
        for r in csv.DictReader(open(csvf)):
            name = r["move_name"].lower()
            if "spear" not in name and "clothesline" not in name:
                continue
            cid = r["clip_id"]
            if cid in seen:
                seen[cid]["record_indexes"].append(int(r["record_index"]))
                continue
            zip_path = os.path.join(bundle_dir, r["bundle"] + ".zip")
            seen[cid] = {
                "clip_id": cid, "motion_id": int(r["motion_id"]),
                "move_name": r["move_name"], "bundle": r["bundle"],
                "zip_path": zip_path, "clip_file": r["clip_file"],
                "role": r["role"], "phase": r["phase"], "status": r["status"],
                "record_indexes": [int(r["record_index"])],
            }
    return seen

def load_clip(entry):
    with zipfile.ZipFile(entry["zip_path"]) as zf:
        if entry["clip_file"] not in zf.namelist():
            return None, None
        raw = zf.read(entry["clip_file"])
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def opp_placement_yaw(clip):
    """Attacker J_Opponent frame-0: placement [x,-y,-z] (RIG_ROUND_BRIEF)
    and yaw from q. Returns (placement np.array, yaw_rad) or (None, 0)."""
    import math
    tr = clip["performers"][0]["tracks"]
    if "J_Opponent" not in tr:
        return None, 0.0
    qs, ps = sample_track({"J_Opponent": tr["J_Opponent"]}, 0)
    if "J_Opponent" not in ps:
        return None, 0.0
    o = ps["J_Opponent"]; q = qs["J_Opponent"]
    placement = np.array([o[0], -o[1], -o[2]])
    yaw = 2.0 * math.atan2(float(q[1]), float(q[3]))
    return placement, yaw

def rotate_yaw(pose, placement, yaw):
    """Rotate defender local pose about Y by yaw around placement point
    (Lane E facing fix: J_Opponent rotation, not just position)."""
    import math
    cy, sy = math.cos(yaw), math.sin(yaw)
    return {j: placement + np.array([cy * p[0] + sy * p[2], p[1],
                                     -sy * p[0] + cy * p[2]])
            for j, p in pose.items()}
