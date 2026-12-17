#!/usr/bin/env python3
"""M-Endorphin WHOLE-BANK batch pipeline (owner order Dec 15, owner YES
Dec 16 21:52 CST: 'go ahead anyway run batch pipeline over whole
animation bank and land it').

One automated pipeline over every held converted clip on this machine
(anim26 bundles 20_roles + 22/23/24/25_base zips = 1,990 clips):
  inventory -> FK guide conversion (batched numpy, same math as
  docs/phase4/anim-wave1/scripts/guide_lib.py pose_at, verified
  against it) -> auto-pair by motion+frame-count, attacker/defender
  role from J_Opponent track + body state -> auto-validate
  tracking/contact/facing/interpenetration (facing_gate rules) ->
  registry JSON + counts + flagged list + PASS guides per family.
File-given names only; unknown stays 'motion <id>' / clip hash.
Segment/branch from file-given name (reversal / miss-reach / sync /
unknown); motion 938 = opponent REVERSAL branch (owner-identified).
Resumable: per-clip poses cached in .batch-cache/ (npz), registry
rebuilt deterministically. Parallel by motion group (multiprocessing).
Already-processed material is NOT duplicated: bulk-wave1 registry
(550 fetched clips / 378 entries / 150 PASS) and the 85-guide set are
counted in the denominators and overlap-accounted, not re-registered.
"""
import collections, glob, hashlib, json, math, os, re, sys, zipfile
import multiprocessing as mp
import numpy as np

HOME = os.path.expanduser("~")
REPO = os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..", "..", ".."))
OUT = os.path.join(REPO, "docs/phase4/whole-bank")
CACHE = os.path.join(REPO, ".batch-cache")
sys.path.insert(0, os.path.join(REPO, "docs/phase4/anim-wave1/scripts"))
from guide_lib import Rig, JOINT_MAP, pose_at, to_proto  # noqa: E402

JOINTS = list(JOINT_MAP)  # 15 guide joints, fixed order
JI = {j: i for i, j in enumerate(JOINTS)}
ZIPS = sorted(glob.glob(f"{HOME}/workspace/top-rope-anim26-*/anim26_*_base.zip")) + \
       [f"{HOME}/workspace/top-rope-savi-batch1/anim26_20_roles.zip"]

# ---------------- family / segment (file-given name only) ----------------
def classify(name, motion, role, cats):
    n = (name or "").lower()
    seg = "unknown"
    if "reversal" in n or motion == 938: seg = "reversal"
    elif any(s in n for s in ("reach", "miss", "whiff", "feint")): seg = "miss_reach"
    elif "sync" in n: seg = "sync"
    base = None
    if "spear" in n: base = "spears"
    elif "clothesline" in n or "lariat" in n: base = "clotheslines_lariats"
    elif any(s in n for s in ("springboard", "slingshot", "suicide dive", "tope",
                              "plancha", "rope")): base = "springboard_rope"
    elif any(s in n for s in ("submission", "armbar", "ankle lock", "figure four",
                              "figure-four", "sharpshooter", "crossface", "sleeper",
                              "camel clutch", "boston crab", "triangle", "guillotine",
                              "kimura", "heel hook", "leg lock", "arm lock",
                              "STF".lower(), "koji", "octopus", "muta lock")):
        base = "submissions"
    elif any(s in n for s in ("boot", "kick", "punch", "strike", "elbow", "forearm",
                              "chop", "knee", "uppercut", "slap", "headbutt",
                              "enzuigiri", "superkick", "dropkick", "stomp",
                              "shin", "leg drop", "senton", "splash", "moonsault")):
        base = "boots_strikes"
    elif any(s in n for s in ("suplex", "slam", "powerbomb", "piledriver", "ddt",
                              "neckbreaker", "grapple", "lockup", "lock-up",
                              "waist lock", "throw", "toss", "backbreaker", "driver",
                              "bomb", "chokeslam", "rock bottom", "rko", "cutter",
                              "stunner", "pedigree", "tombstone", "hurricanrana",
                              "frankensteiner", "snapmare", "arm drag", "scoop",
                              "fallaway", "fisherman", "brainbuster", "shiranui",
                              "pin", "cover", "tie", "grab", "headlock", "chinlock",
                              "full nelson", "atomic", "bulldog", "facebuster",
                              "buster", "breaker", "carry", "lift", "clutch")):
        base = "grapples_throws"
    if role in ("locomotion", "turnbuckle_climb") or \
       any(s in n for s in ("walk", "run ", "running start", "turn", "idle",
                            "getup", "get up", "stumble", "knocked down",
                            "groggy", "lying", "hurt")) or \
       (cats and "nonmove" in cats):
        fam = "movement"
    elif seg == "reversal":
        fam = "reversals"
    elif base:
        fam = base
    elif cats:
        m = {"grapple_front": "grapples_throws", "grapple_back": "grapples_throws",
             "strike_stand": "boots_strikes", "strike_run": "boots_strikes",
             "springboard": "springboard_rope", "rope": "springboard_rope",
             "dive": "springboard_rope", "corner": "other", "ground": "other",
             "apron": "other", "carry": "grapples_throws", "whip": "grapples_throws",
             "taunt": "other", "system": "other", "nonmove": "movement"}
        fam = m.get(cats[0], "other")
    else:
        fam = "other"
    return fam, base or fam, seg

# ---------------- batched FK (same math as guide_lib.pose_at) ----------------
def sample_batched(track, frames):
    """track dict t/q/p packed ints -> q (F,4) or None, p (F,3) or None."""
    t = np.asarray(track["t"], float)
    idx = np.clip(np.searchsorted(t, frames, side="right") - 1, 0, len(t) - 1)
    nxt = np.clip(idx + 1, 0, len(t) - 1)
    span = t[nxt] - t[idx]
    a = np.where(span > 0, (frames - t[idx]) / np.maximum(span, 1e-9), 0.0)
    q = p = None
    if "q" in track:
        qa = np.asarray(track["q"], float).reshape(-1, 4) / 1000.0
        q0, q1 = qa[idx], qa[nxt]
        flip = np.sum(q0 * q1, axis=1) < 0
        q1 = np.where(flip[:, None], -q1, q1)
        q = q0 * (1 - a[:, None]) + q1 * a[:, None]
        q = q / np.maximum(np.linalg.norm(q, axis=1, keepdims=True), 1e-12)
    if "p" in track:
        pa = np.asarray(track["p"], float).reshape(-1, 3) / 10000.0
        p = pa[idx] * (1 - a[:, None]) + pa[nxt] * a[:, None]
    return q, p

def qmul_b(a, b):
    x1, y1, z1, w1 = a[..., 0], a[..., 1], a[..., 2], a[..., 3]
    x2, y2, z2, w2 = b[..., 0], b[..., 1], b[..., 2], b[..., 3]
    return np.stack([w1*x2+x1*w2+y1*z2-z1*y2, w1*y2-x1*z2+y1*w2+z1*x2,
                     w1*z2+x1*y2-y1*x2+z1*w2, w1*w2-x1*x2-y1*y2-z1*z2], axis=-1)

def qrot_b(q, v):
    u = q[..., :3]
    return v + 2 * np.cross(u, np.cross(u, v) + q[..., 3:4] * v)

_RIG = None
def rig():
    global _RIG
    if _RIG is None: _RIG = Rig()
    return _RIG

def clip_poses(clip):
    """-> proto poses (F,15,3) float32, opp (placement2k, yaw) or None.
    Identical math to guide_lib.pose_at per frame."""
    r = rig(); F = clip["_retarget"]["frames"]; frames = np.arange(F, dtype=float)
    tr = clip["performers"][0]["tracks"]
    needed = {j["clip_track"] for j in r.joints} | {"mixamorig:Hips", "J_Opponent"}
    sampled = {}
    for k in needed:
        if k in tr: sampled[k] = sample_batched(tr[k], frames)
    world = {}
    for j in r.joints:
        lq = np.tile(np.asarray(j["local_q_xyzw"], float), (F, 1))
        lt = np.tile(np.asarray(j["local_t"], float), (F, 1))
        cq = sampled.get(j["clip_track"], (None, None))[0]
        if cq is not None: lq = qmul_b(lq, cq)
        if j["parent"] is None:
            wt, wq = lt, lq
        else:
            pt, pq = world[j["parent"]]
            wt, wq = pt + qrot_b(pq, lt), qmul_b(pq, lq)
        world[j["name"]] = (wt, wq)
    hp = sampled["mixamorig:Hips"][1]
    hips_target = np.array([0.0, 1.03597, 0.0]) + np.stack([hp[:, 0], hp[:, 1], -hp[:, 2]], 1)
    delta = hips_target - world["J_Hips"][0]
    poses2k = np.stack([world[JOINT_MAP[j]][0] + delta for j in JOINTS], axis=1)
    proto = np.stack([poses2k[..., 2], poses2k[..., 1], -poses2k[..., 0]], axis=-1)
    opp = None
    if "J_Opponent" in sampled and sampled["J_Opponent"][1] is not None:
        o = sampled["J_Opponent"][1][0]; q = sampled["J_Opponent"][0][0]
        opp = (np.array([o[0], -o[1], -o[2]]), 2.0 * math.atan2(float(q[1]), float(q[3])))
    return proto.astype(np.float32), opp

# ---------------- inventory ----------------
def inventory():
    clips = []
    for z in ZIPS:
        with zipfile.ZipFile(z) as f:
            for n in f.namelist():
                if re.fullmatch(r"anim26/[0-9A-F]{16}\.json", n):
                    clips.append({"cid": os.path.basename(n)[:-5], "zip": z, "file": n,
                                  "bundle": os.path.basename(z)})
    return clips

def load_meta(entry):
    with zipfile.ZipFile(entry["zip"]) as zf:
        raw = zf.read(entry["file"])
    clip = json.loads(raw); r = clip["_retarget"]; tr = clip["performers"][0]["tracks"]
    return clip, {"cid": entry["cid"], "motion": r["source_motion_id"],
                  "name": r.get("move_name"), "frames": r["frames"],
                  "tracks": len(tr), "opp": "J_Opponent" in tr,
                  "role": r.get("action_role"), "bundle": entry["bundle"],
                  "zip": entry["zip"], "file": entry["file"],
                  "sha256": hashlib.sha256(raw).hexdigest()}

def convert_one(entry):
    """Worker: convert one clip to cached poses + meta. Resumable."""
    cache = os.path.join(CACHE, entry["cid"] + ".npz")
    clip, meta = load_meta(entry)
    if os.path.exists(cache):
        d = np.load(cache); meta["opp_place"] = d["opp_place"].tolist() if d["has_opp"] else None
        meta["opp_yaw"] = float(d["opp_yaw"]) if d["has_opp"] else None
        return meta
    poses, opp = clip_poses(clip)
    np.savez_compressed(cache, poses=poses,
                        has_opp=np.array(opp is not None),
                        opp_place=opp[0] if opp else np.zeros(3),
                        opp_yaw=np.array(opp[1] if opp else 0.0))
    meta["opp_place"] = opp[0].tolist() if opp else None
    meta["opp_yaw"] = opp[1] if opp else None
    return meta

def load_poses(cid):
    return np.load(os.path.join(CACHE, cid + ".npz"))["poses"].astype(float)

# ---------------- validation metrics ----------------
def facing_vec(pose):  # pose (15,3) proto; same formula as facing_gate
    left = pose[JI["hipL"]] - pose[JI["hipR"]]
    f = np.cross(left, [0, 1, 0]); n = np.linalg.norm(f)
    return f / n if n > 1e-9 else None

def ang(u, v):
    if u is None or v is None: return None
    u = np.array([u[0], 0, u[2]], float); v = np.array([v[0], 0, v[2]], float)
    nu, nv = np.linalg.norm(u), np.linalg.norm(v)
    if nu < 1e-9 or nv < 1e-9: return None
    return round(float(np.degrees(np.arccos(np.clip(np.dot(u/nu, v/nv), -1, 1)))), 1)

AJ = [JI[j] for j in ("head", "shL", "shR", "chest", "haL", "haR", "elL", "elR", "kneeL", "kneeR")]
DJ = [JI[j] for j in ("pelvis", "chest", "head", "kneeL", "kneeR")]

def pair_metrics(A, B):
    """A,B proto (F,15,3) same F. Metrics at native rate, step 1 for
    contact (vectorized), sustained checks on pelvis/chest."""
    n = min(len(A), len(B)); A, B = A[:n], B[:n]
    d = np.linalg.norm(A[:, AJ][:, :, None, :] - B[:, DJ][:, None, :, :], axis=3)
    flat = int(np.argmin(d)); cf, ai, di = np.unravel_index(flat, d.shape)
    sep = np.linalg.norm(A[:, JI["pelvis"]] - B[:, JI["pelvis"]], axis=1)
    chest = np.linalg.norm(A[:, JI["chest"]] - B[:, JI["chest"]], axis=1)
    both_standing = (A[:, JI["pelvis"], 1] > 0.6) & (B[:, JI["pelvis"], 1] > 0.6)
    inter = both_standing & (sep < 0.18) & (chest < 0.22)
    # longest sustained run (vectorized)
    if inter.any():
        idx = np.flatnonzero(np.diff(np.concatenate(([0], inter.view(np.int8), [0]))))
        best = int(np.max(idx[1::2] - idx[0::2]))
    else:
        best = 0
    def angles(i):
        to = B[i, JI["pelvis"]] - A[i, JI["pelvis"]]
        return ang(facing_vec(A[i]), to), ang(facing_vec(B[i]), -to)
    return {"contact_m": round(float(d[cf, ai, di]), 3), "contact_frame": int(cf),
            "contact_pair": f"{JOINTS[AJ[ai]]}->{JOINTS[DJ[di]]}",
            "sep0_m": round(float(sep[0]), 3), "sep_min_m": round(float(sep.min()), 3),
            "facing_frame0_deg": angles(0), "facing_contact_deg": angles(int(cf)),
            "interpenetration_sustained_frames": int(best),
            "a_pelvis_y": [round(float(A[:, JI['pelvis'], 1].min()), 3),
                           round(float(A[:, JI['pelvis'], 1].max()), 3)],
            "d_pelvis_y": [round(float(B[:, JI['pelvis'], 1].min()), 3),
                           round(float(B[:, JI['pelvis'], 1].max()), 3)]}

def gate_pair(name, fam, m):
    """PASS/flagged + reasons. facing_gate rules + wave1 interpenetration."""
    reasons = []; n = (name or "").lower()
    behind = any(s in n for s in ("waist lock", "full nelson", "sleeper", "camel clutch"))
    side = "rebound" in n
    if m["contact_m"] > 0.35: reasons.append(f"no contact: closest {m['contact_m']}m > 0.35m")
    if m["sep0_m"] < 0.3 and not behind:
        reasons.append(f"initial pelvis separation {m['sep0_m']}m < 0.30m")
    a0, d0 = m["facing_frame0_deg"]; ac, dc = m["facing_contact_deg"]
    if not behind and not side:
        # facing_gate rule: face-to-face at frame0, both <=65deg
        def ok(a, d): return a is not None and d is not None and a <= 65 and d <= 65
        if not ok(a0, d0):
            reasons.append(f"facing not face-to-face frame0 {m['facing_frame0_deg']} contact {m['facing_contact_deg']} (>65deg)")
    elif behind:
        if d0 is not None and d0 > 100 and (dc is None or dc > 100):
            reasons.append(f"behind-grapple defender facing {d0}/{dc}deg")
    if m["interpenetration_sustained_frames"] >= 12:
        reasons.append(f"bodies clipping: pelvis+chest centres crossing sustained "
                       f"{m['interpenetration_sustained_frames']}f (>={0.2}s)")
    for who in ("a_pelvis_y", "d_pelvis_y"):
        if m[who][0] < -0.15: reasons.append(f"{who} below floor {m[who][0]}m")
    return ("PASS" if not reasons else "FLAGGED"), reasons

def place_defender_jopp(Bproto, opp):
    """Alternate alignment: defender at attacker J_Opponent frame-0
    placement+yaw (2K space), back to proto."""
    place, yaw = opp
    B2k = np.stack([-Bproto[..., 2], Bproto[..., 1], Bproto[..., 0]], axis=-1)
    cy, sy = math.cos(yaw), math.sin(yaw)
    x = cy * B2k[..., 0] + sy * B2k[..., 2]
    z = -sy * B2k[..., 0] + cy * B2k[..., 2]
    rot = np.stack([x, B2k[..., 1], z], axis=-1) + place
    return np.stack([rot[..., 2], rot[..., 1], -rot[..., 0]], axis=-1)

def apply_correction(A, B, correction):
    """facing_gate deterministic rigid corrections, defender only."""
    if correction == "identity": return B
    Bp = B.copy()
    if correction == "defender_rot180_own_pelvis":
        piv = B[0, JI["pelvis"]]
        Bp[..., 0] = 2 * piv[0] - B[..., 0]; Bp[..., 2] = 2 * piv[2] - B[..., 2]
    elif correction == "defender_rot180_attacker_pelvis":
        piv = A[0, JI["pelvis"]]
        Bp[..., 0] = 2 * piv[0] - B[..., 0]; Bp[..., 2] = 2 * piv[2] - B[..., 2]
    elif correction == "defender_translate_mirror_across_attacker":
        d = B[0, JI["pelvis"]] - A[0, JI["pelvis"]]
        Bp[..., 0] = B[..., 0] - 2 * d[0]; Bp[..., 2] = B[..., 2] - 2 * d[2]
    return Bp

CORRECTIONS = ("identity", "defender_rot180_own_pelvis",
               "defender_rot180_attacker_pelvis",
               "defender_translate_mirror_across_attacker")

# ---------------- per-motion processing (parallel unit) ----------------
CAT = {}
def process_motion(args):
    motion, metas = args
    cats = CAT.get(motion, [])
    entries = []
    poses = {m["cid"]: load_poses(m["cid"]) for m in metas}
    by_frames = collections.defaultdict(list)
    fam0, _, _ = classify(metas[0]["name"], motion, metas[0]["role"], cats)
    if fam0 != "movement":
        for m in metas: by_frames[m["frames"]].append(m)
    used = set(); pairs = []
    for frames, group in by_frames.items():
        if len(group) < 2: continue
        cands = []
        for i in range(len(group)):
            for j in range(len(group)):
                if i == j: continue
                A, B = group[i], group[j]
                PA, PB = poses[A["cid"]], poses[B["cid"]]
                if np.max(np.abs(PA - PB)) < 1e-4: continue  # duplicate clip, not a pair
                bases = [("as_is_own_root", PB)]
                if A["opp"] and A["opp_place"] is not None:
                    bases.append(("defender_at_attacker_j_opponent_frame0_yaw",
                                  place_defender_jopp(PB, (np.array(A["opp_place"]),
                                                           A["opp_yaw"]))))
                best = None
                for mode, Bbase in bases:
                    if best is not None and best[0][0] == 0: break
                    for corr in CORRECTIONS:
                        if best is not None and best[0][0] == 0: break
                        Bc = apply_correction(PA, Bbase, corr)
                        m = pair_metrics(PA, Bc)
                        verdict, reasons = gate_pair(A["name"], None, m)
                        f = [x for x in m["facing_frame0_deg"] if x is not None]
                        score = (0 if verdict == "PASS" else 1, len(reasons),
                                 round(m["contact_m"], 3), sum(f) if f else 999)
                        if best is None or score < best[0]:
                            best = (score, A, B, mode, m, verdict,
                                    Bc if (mode != "as_is_own_root" or corr != "identity") else None,
                                    corr)
                cands.append(best)
        cands.sort(key=lambda c: c[0])
        for _, A, B, mode, m, verdict, Bp, corr in cands:
            if A["cid"] in used or B["cid"] in used: continue
            used.add(A["cid"]); used.add(B["cid"]); pairs.append((A, B, mode, m, Bp, corr))
    for A, B, mode, m, Bp, corr in pairs:
        fam, base, seg = classify(A["name"], motion, A["role"], cats)
        verdict, reasons = gate_pair(A["name"], fam, m)
        e = make_entry(motion, fam, base, seg, "pair", A, B, mode, m,
                       verdict, reasons, Bp)
        e["correction"] = corr; entries.append(e)
    for mta in metas:
        if mta["cid"] in used: continue
        fam, base, seg = classify(mta["name"], motion, mta["role"], cats)
        P = poses[mta["cid"]]
        pelv = P[:, JI["pelvis"]]
        travel = float(np.linalg.norm(pelv - pelv[0], axis=1).max())
        reasons = []
        name = mta["name"] or ""
        if name.startswith("motion ") or name in ("TBD", ""):
            if not mta["role"]:
                reasons.append("unnamed/TBD motion, no file-given name or role: "
                               "quarantined from move set, kept hash/motion-id only")
        if float(pelv[:, 1].min()) < -0.15:
            reasons.append(f"pelvis below floor {round(float(pelv[:,1].min()),3)}m")
        if mta["frames"] < 8: reasons.append(f"very short clip {mta['frames']}f")
        verdict = "PASS" if not reasons else "FLAGGED"
        mm = {"contact_m": None, "contact_frame": None, "contact_pair": None,
              "sep0_m": None, "facing_frame0_deg": [ang(facing_vec(P[0]),
              pelv[-1] - pelv[0]) if travel > 0.2 else None, None],
              "travel_m": round(travel, 3),
              "a_pelvis_y": [round(float(pelv[:, 1].min()), 3),
                             round(float(pelv[:, 1].max()), 3)]}
        e = make_entry(motion, fam, base, seg, "single", mta, None,
                       "single_actor", mm, verdict, reasons, None)
        e["correction"] = "identity"; entries.append(e)
    return entries

def make_entry(motion, fam, base, seg, kind, A, B, mode, m, verdict, reasons, Bp):
    name = A["name"] or f"motion {motion}"
    if motion == 938: seg = "reversal"
    return {"key": f"motion_{motion}_{A['cid'][:8]}" + (f"_{B['cid'][:8]}" if B else "_single"),
            "kind": kind, "name": name, "motion_id": motion, "family": fam,
            "base_family": base, "segment_branch": seg,
            "frames": A["frames"], "duration_s": round(A["frames"] / 60, 3),
            "a_clip": A["cid"], "d_clip": B["cid"] if B else None,
            "a_bundle": A["bundle"], "d_bundle": B["bundle"] if B else None,
            "a_has_j_opponent": A["opp"], "d_has_j_opponent": B["opp"] if B else None,
            "role": A["role"], "alignment_mode": mode,
            "contact_m": m.get("contact_m"), "contact_frame": m.get("contact_frame"),
            "contact_pair": m.get("contact_pair"), "sep0_m": m.get("sep0_m"),
            "facing_frame0_deg": list(m["facing_frame0_deg"]),
            "facing_contact_deg": list(m["facing_contact_deg"]) if m.get("facing_contact_deg") else None,
            "travel_m": m.get("travel_m"),
            "a_pelvis_y": m.get("a_pelvis_y"), "d_pelvis_y": m.get("d_pelvis_y"),
            "verdict": verdict, "reasons": reasons,
            "_defender_placed": Bp is not None}

# ---------------- guides export (PASS only, per family) ----------------
def guide_frames(entry):
    A = load_poses(entry["a_clip"]); step = 4  # 60Hz -> 15Hz
    B = None
    if entry["d_clip"]:
        B = load_poses(entry["d_clip"])
        if entry["_defender_placed"]:
            # recompute placement from attacker meta cache
            d = np.load(os.path.join(CACHE, entry["a_clip"] + ".npz"))
            B = place_defender_jopp(B, (d["opp_place"], float(d["opp_yaw"])))
        B = apply_correction(A, B, entry.get("correction", "identity"))
    origin = A[0, JI["pelvis"]].copy(); origin[1] = 0
    out = []
    idx = list(range(0, len(A), step))
    if idx[-1] != len(A) - 1: idx.append(len(A) - 1)
    for f in idx:
        fr = {"t": round(f / 60, 4),
              "a": {j: [round(float(x), 3) for x in (A[f, JI[j]] - origin)] for j in JOINTS}}
        if B is not None:
            fr["d"] = {j: [round(float(x), 3) for x in (B[f, JI[j]] - origin)] for j in JOINTS}
        out.append(fr)
    return out

def main():
    os.makedirs(CACHE, exist_ok=True); os.makedirs(OUT, exist_ok=True)
    # FK equivalence check vs guide_lib.pose_at (first clip, 3 frames)
    entries_inv = inventory()
    clip0, _ = load_meta(entries_inv[0])
    poses0, _ = clip_poses(clip0); r = rig(); maxdiff = 0.0
    for f in (0, len(poses0) // 2, len(poses0) - 1):
        p, _ps = pose_at(r, clip0, f)
        for j in JOINTS:
            maxdiff = max(maxdiff, float(np.max(np.abs(
                np.array(to_proto(p[j])) - poses0[f, JI[j]]))))
    print(f"FK equivalence vs guide_lib.pose_at: max diff {maxdiff:.2e} m", flush=True)
    assert maxdiff < 2e-3, "batched FK diverges from guide_lib"

    print(f"inventory: {len(entries_inv)} held converted clips in {len(ZIPS)} bundles", flush=True)
    with mp.Pool(4) as pool:
        metas = pool.map(convert_one, entries_inv, chunksize=16)
    print(f"converted/cached: {len(metas)} clips, "
          f"{len(set(m['motion'] for m in metas))} motions", flush=True)
    json.dump(metas, open(os.path.join(OUT, "held_clips_inventory.json"), "w"), indent=1)

    cat = json.load(open(os.path.join(REPO, "docs/phase4/catalogue/catalogue.json")))
    for mo in cat["motions"]: CAT[mo["motion_id"]] = mo["family_cats"]
    by_motion = collections.defaultdict(list)
    for m in metas: by_motion[m["motion"]].append(m)
    with mp.Pool(4) as pool:
        results = pool.map(process_motion, sorted(by_motion.items()), chunksize=8)
    registry = [e for rs in results for e in rs]
    registry.sort(key=lambda e: (e["family"], e["motion_id"], e["key"]))
    print(f"registry entries: {len(registry)}", flush=True)

    # overlap accounting vs already-landed material (no duplication)
    wave1 = json.load(open(os.path.join(REPO, "docs/phase4/bulk-wave1/registry_wave1.json")))
    w1_clips = {x[k] for x in wave1 for k in ("a_clip", "d_clip") if x.get(k)}
    held = {m["cid"] for m in metas}
    counts = build_counts(registry, metas, cat, wave1, w1_clips, held, maxdiff)
    for e in registry: e.pop("_defender_placed", None)
    json.dump(registry, open(os.path.join(OUT, "registry_wholebank.json"), "w"), indent=1)
    json.dump([e for e in registry if e["verdict"] == "FLAGGED"],
              open(os.path.join(OUT, "flagged.json"), "w"), indent=1)
    json.dump(counts, open(os.path.join(OUT, "counts.json"), "w"), indent=1)
    print(json.dumps(counts["totals"], indent=1))
    for fam, c in counts["by_family"].items(): print(fam, c)

    # PASS named guides per family (playable3d entry format, 15Hz).
    # Unnamed/TBD PASS entries stay registry-only (unknown = hash/motion
    # id, never shipped as a named move); movement singles likewise.
    export_guides(registry)

def export_guides(registry):
    by_fam = collections.defaultdict(list)
    for e in registry:
        if e["verdict"] != "PASS": continue
        if e["name"].startswith(("motion ", "non-move motion")) or e["name"] == "TBD":
            continue
        by_fam[e["family"]].append(e)
    for old in glob.glob(os.path.join(REPO, "playable3d/guides_wholebank_*.js")):
        os.remove(old)
    for fam, es in sorted(by_fam.items()):
        chunks = [es[i:i+70] for i in range(0, len(es), 70)]
        for ci, chunk in enumerate(chunks):
            guides = {}
            for e in chunk:
                e2 = dict(e)
                e2["_defender_placed"] = e["alignment_mode"].startswith("defender_at")
                e2["correction"] = e.get("correction", "identity")
                guides[e["key"]] = {
                    "name": e["name"], "move_id": f"motion_{e['motion_id']}",
                    "family": e["family"], "segment_branch": e["segment_branch"],
                    "label": f"{e['kind']} full-span, {e['alignment_mode']}, "
                             f"corr={e2['correction']}, whole-bank batch PASS",
                    "alignment_mode": e["alignment_mode"],
                    "source_clips": {"a": e["a_clip"], "d": e["d_clip"]},
                    "contact": {"min_dist_m": e["contact_m"],
                                "min_frame": e["contact_frame"]},
                    "frames": guide_frames(e2)}
            suffix = f"_part{ci+1}" if len(chunks) > 1 else ""
            var = "GUIDES_WHOLEBANK_" + fam.upper() + suffix.upper()
            path = os.path.join(REPO, f"playable3d/guides_wholebank_{fam}{suffix}.js")
            with open(path, "w") as fh:
                fh.write(f"// M-Endorphin whole-bank batch guides: {fam}{suffix} "
                         f"({len(guides)} PASS named, 15Hz, full span). Registry: "
                         f"docs/phase4/whole-bank/registry_wholebank.json\n")
                fh.write(f"window.{var}=" + json.dumps(guides, separators=(",", ":")) + ";\n")
            print(fam + suffix, len(guides), "guides", os.path.getsize(path), "bytes")

def build_counts(registry, metas, cat, wave1, w1_clips, held, fk_diff):
    by_fam = {}
    for fam in sorted({e["family"] for e in registry}):
        es = [e for e in registry if e["family"] == fam]
        by_fam[fam] = {
            "checked": len(es),
            "pass": sum(1 for e in es if e["verdict"] == "PASS"),
            "flagged": sum(1 for e in es if e["verdict"] == "FLAGGED"),
            "pairs": sum(1 for e in es if e["kind"] == "pair"),
            "pairs_pass": sum(1 for e in es if e["kind"] == "pair" and e["verdict"] == "PASS"),
            "singles": sum(1 for e in es if e["kind"] == "single"),
            "singles_pass": sum(1 for e in es if e["kind"] == "single" and e["verdict"] == "PASS"),
            "motions": len({e["motion_id"] for e in es}),
            "clips": len({e[k] for e in es for k in ("a_clip", "d_clip") if e[k]})}
    cc = cat["counts"]
    return {
        "date": "2026-12-16", "fk_equivalence_max_diff_m": fk_diff,
        "denominators": {
            "motions_enumerated": cc["motions_total_enumerated"],
            "library_moves": cc["library_moves"],
            "clips_parsed_enumerated": cc["clips_parsed_enumerated"],
            "raw_clips_old_bannon": cc["held_bank_record_not_recounted_here"]["raw_clips_old_bannon_clips_animit"],
            "converted_unique_anim26_01_25": cc["held_bank_record_not_recounted_here"]["converted_unique_anim26_01_25"],
            "cam_records": cc["cam_records_total"]},
        "held_converted_on_this_machine": {
            "clips": len(metas), "motions": len({m["motion"] for m in metas}),
            "bundles": dict(collections.Counter(m["bundle"] for m in metas)),
            "with_j_opponent": sum(1 for m in metas if m["opp"])},
        "already_landed_not_duplicated": {
            "bulk_wave1_entries": len(wave1),
            "bulk_wave1_pass": sum(1 for x in wave1 if x["verdict"] == "PASS"),
            "bulk_wave1_clips": len(w1_clips),
            "bulk_wave1_clips_also_held_locally": len(w1_clips & held),
            "guides_85_set": "guides.js 2 + guides_wave1.js 72 claimed/33 keys in file + guides_rope.js 11 claimed/8 keys in file (85-guide batch check 69 pass/16 flagged in Bannon-game)"},
        "remaining_not_extracted": {
            "motions_file_known_bank_unextracted": cc["motions_by_held_where"]["fetch_job_bank_unextracted"],
            "motions_verified_linkage": cc["motions_by_clip_status"]["verified"],
            "converted_clips_not_on_this_machine": cc["held_bank_record_not_recounted_here"]["converted_unique_anim26_01_25"] - len(metas),
            "note": "verified-linkage clips fetchable from mhvnsnt/Bannon clips-animit + k26conv; file-known motions need MotionArea bank extraction (Oracle) first"},
        "totals": {
            "checked_entries": len(registry),
            "pass": sum(1 for e in registry if e["verdict"] == "PASS"),
            "flagged": sum(1 for e in registry if e["verdict"] == "FLAGGED"),
            "pairs": sum(1 for e in registry if e["kind"] == "pair"),
            "pairs_pass": sum(1 for e in registry if e["kind"] == "pair" and e["verdict"] == "PASS"),
            "singles": sum(1 for e in registry if e["kind"] == "single"),
            "singles_pass": sum(1 for e in registry if e["kind"] == "single" and e["verdict"] == "PASS"),
            "motions_checked": len({e["motion_id"] for e in registry}),
            "clips_checked": len({e[k] for e in registry for k in ("a_clip", "d_clip") if e[k]})},
        "by_family": by_fam,
        "by_segment": dict(collections.Counter(e["segment_branch"] for e in registry)),
        "flag_reasons_top": collections.Counter(
            r.split(":")[0].split(" sustained")[0]
            for e in registry for r in e["reasons"]).most_common(12)}

if __name__ == "__main__":
    main()
