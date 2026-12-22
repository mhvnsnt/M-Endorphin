#!/usr/bin/env python3
"""Queue53 frame proof (lane B, 2026-12-22). Stdlib only.

Re-proves the Dec 21 queue53 gate-PASS set (21 guides: 12 pairs +
9 singles; 3 pairs quarantined FAIL and excluded) from the actual
guide frames, not from the Dec 21 report text:

  finite frames   every coordinate a finite number, exactly the
                  15 guide joints per actor, t strictly increasing
  pelvis          pelvis joint present in every frame, every actor,
                  pelvis height within [-0.5, 3.5] m
  joint speed     max per-joint speed between consecutive frames
                  <= 20 m/s (teleport/pop detector at 30 Hz)
  contact proof   pairs only: min attacker-joint to defender-joint
                  distance over all frames <= 0.45 m, with the
                  contact frame/pair/time reported. Singles have
                  no defender clip in the queue: contact is N/A
                  and is never claimed for them.
  floor           no joint below -0.5 m (small source below-mat
                  dips are reported, not hidden)

Modes:
  (default)  prove the queue53 entries inside the FiveM adapter pack
             (lanes/dec22-all-lanes/adapter-fivem/guides_proven.json
             pairs + guides_singles.json singles)
  --source-dir DIR --registry R.json --gate G.json
             prove the original docs/dec21/queue53 guide files in
             DIR, selecting the gate-PASS set from registry+gate

Exit 0 = every selected guide frame-proves. Exit 1 = a failure,
named. --out FILE writes the per-guide results JSON.

-- Muse Cape (lane B queue53)
"""
import argparse
import json
import math
import statistics
import sys
from pathlib import Path

JOINTS = ["pelvis", "chest", "head", "shL", "elL", "haL", "shR",
          "elR", "haR", "hipL", "kneeL", "footL", "hipR", "kneeR",
          "footR"]
MAX_JOINT_SPEED = 20.0      # m/s
CONTACT_MAX_M = 0.45        # m, pair contact proof threshold
PELVIS_Y_RANGE = (-0.5, 3.5)
MIN_Y = -0.5
ROOT = Path(__file__).resolve().parents[2]


def prove(key, guide, kind):
    frames = guide.get("frames", [])
    sides = ["a", "d"] if kind == "pair" else ["a"]
    fails = []
    if len(frames) < 2:
        fails.append("frames_lt_2")
    finite = joints_ok = pelvis_ok = True
    for fr in frames:
        for s in sides:
            actor = fr.get(s)
            if not isinstance(actor, dict):
                joints_ok = pelvis_ok = False
                continue
            if sorted(actor.keys()) != sorted(JOINTS):
                joints_ok = False
            if "pelvis" not in actor:
                pelvis_ok = False
            for j in JOINTS:
                v = actor.get(j)
                if (not isinstance(v, list) or len(v) != 3
                        or not all(isinstance(c, (int, float))
                                   and math.isfinite(c) for c in v)):
                    finite = False
    ts = [fr.get("t") for fr in frames]
    mono = all(isinstance(t, (int, float)) and math.isfinite(t)
               for t in ts) and all(b > a for a, b in zip(ts, ts[1:]))
    if not finite:
        fails.append("non_finite_frame")
    if not joints_ok:
        fails.append("joint_set_not_15")
    if not pelvis_ok:
        fails.append("pelvis_missing")
    if not mono:
        fails.append("t_not_strictly_increasing")

    max_speed, max_at, speeds = 0.0, None, []
    if mono and finite and joints_ok:
        for i in range(1, len(frames)):
            dt = ts[i] - ts[i - 1]
            for s in sides:
                for j in JOINTS:
                    v = math.dist(frames[i][s][j],
                                  frames[i - 1][s][j]) / dt
                    speeds.append(v)
                    if v > max_speed:
                        max_speed, max_at = v, [i, s, j]
    if max_speed > MAX_JOINT_SPEED:
        fails.append(f"max_joint_speed_{max_speed:.2f}_gt_20")

    pelvis_y = {}
    min_y = None
    if finite and joints_ok:
        for s in sides:
            ys = [fr[s]["pelvis"][1] for fr in frames]
            pelvis_y[s] = [round(min(ys), 3), round(max(ys), 3)]
            if min(ys) < PELVIS_Y_RANGE[0] or max(ys) > PELVIS_Y_RANGE[1]:
                fails.append(f"pelvis_y_out_of_range_{s}")
        min_y = round(min(fr[s][j][1] for fr in frames
                          for s in sides for j in JOINTS), 3)
        if min_y < MIN_Y:
            fails.append("joint_below_-0.5m")

    contact = None
    if kind == "pair" and finite and joints_ok:
        best, within = (1e18, None, None, None), 0
        for i, fr in enumerate(frames):
            d, ja, jd = min((math.dist(fr["a"][x], fr["d"][y]), x, y)
                            for x in JOINTS for y in JOINTS)
            if d <= CONTACT_MAX_M:
                within += 1
            if d < best[0]:
                best = (d, i, ja, jd)
        contact = {"min_m": round(best[0], 4), "frame": best[1],
                   "pair": f"{best[2]}->{best[3]}",
                   "t": frames[best[1]]["t"],
                   "frames_le_0.45m": within}
        if best[0] > CONTACT_MAX_M:
            fails.append("no_contact_le_0.45m")

    speeds.sort()
    return {
        "key": key, "kind": kind, "name": guide.get("name"),
        "suffix": guide.get("suffix"), "frames": len(frames),
        "duration_s": ts[-1] if ts else None,
        "dt_median_s": (round(statistics.median(
            [b - a for a, b in zip(ts, ts[1:])]), 4)
            if mono and len(ts) > 1 else None),
        "finite": finite, "joints_15": joints_ok,
        "pelvis_every_frame": pelvis_ok, "t_increasing": mono,
        "max_joint_speed_mps": round(max_speed, 2),
        "max_joint_speed_at": max_at,
        "p99_joint_speed_mps": (round(speeds[int(0.99 * (len(speeds) - 1))], 2)
                                if speeds else None),
        "pelvis_y_range": pelvis_y, "min_joint_y": min_y,
        "contact": contact,
        "verdict": "PASS" if not fails else "FAIL",
        "fails": fails,
    }


def from_source(source_dir, registry_path, gate_path):
    registry = json.loads(Path(registry_path).read_text())
    gate = json.loads(Path(gate_path).read_text())
    out = []
    for reg, g in zip(registry, gate):
        if g["gate"]["verdict"] != "PASS":
            continue
        guide = json.loads((Path(source_dir)
                            / reg["guide_file"].split("/")[-1]).read_text())
        out.append(prove(reg["key"], guide, reg["kind"]))
    return out


def from_adapter():
    pack = ROOT / "lanes/dec22-all-lanes/adapter-fivem"
    out = []
    for fname, kind in [("guides_proven.json", "pair"),
                        ("guides_singles.json", "single")]:
        guides = json.loads((pack / fname).read_text())
        for key, guide in guides.items():
            if "queue53" in guide:
                out.append(prove(key, guide, kind))
    return sorted(out, key=lambda r: (r["kind"] != "pair", r["key"]))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-dir")
    ap.add_argument("--registry")
    ap.add_argument("--gate")
    ap.add_argument("--out")
    args = ap.parse_args()
    if args.source_dir:
        rows = from_source(args.source_dir, args.registry, args.gate)
    else:
        rows = from_adapter()
    for r in rows:
        c = r["contact"]
        print(f"{r['verdict']} {r['key']} {r['kind']} frames={r['frames']} "
              f"dur={r['duration_s']}s finite={r['finite']} "
              f"pelvis={r['pelvis_every_frame']} {r['pelvis_y_range']} "
              f"max_speed={r['max_joint_speed_mps']}m/s "
              f"min_y={r['min_joint_y']} "
              + (f"contact={c['min_m']}m {c['pair']}@f{c['frame']}"
                 if c else "contact=N/A(single)"))
    pairs = [r for r in rows if r["kind"] == "pair"]
    singles = [r for r in rows if r["kind"] == "single"]
    passed = [r for r in rows if r["verdict"] == "PASS"]
    print(f"FRAME PROOF: {len(passed)}/{len(rows)} PASS "
          f"({sum(r['verdict']=='PASS' for r in pairs)}/{len(pairs)} pairs, "
          f"{sum(r['verdict']=='PASS' for r in singles)}/{len(singles)} singles)")
    if args.out:
        Path(args.out).write_text(json.dumps(
            {"thresholds": {"max_joint_speed_mps": MAX_JOINT_SPEED,
                            "contact_max_m": CONTACT_MAX_M,
                            "pelvis_y_range": PELVIS_Y_RANGE,
                            "min_joint_y": MIN_Y},
             "guides": rows}, indent=1) + "\n")
    return 0 if len(passed) == len(rows) and rows else 1


if __name__ == "__main__":
    sys.exit(main())
