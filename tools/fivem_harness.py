#!/usr/bin/env python3
"""Simulated FiveM harness (lane5, 2026-12-22): mirrors client.lua
frameAt/toWorld/bone map against guides_proven.json, and verifies the pack
manifest (hashes, guide census, quarantine exclusion). Proves frame
application math only; live FiveM server verification remains owed and is
NOT claimed here — adapters stay 0/4 live-proven.

Usage: python3 tools/fivem_harness.py [repo_root]
— Muse Cape (lane1/5 visual-proof+adapter)
"""
import hashlib, json, math, pathlib, sys

root = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 \
    else pathlib.Path(__file__).resolve().parent.parent
pack = root / "lanes/dec22-all-lanes/adapter-fivem"
guides = json.loads((pack / "guides_proven.json").read_text())
manifest = json.loads((pack / "manifest.json").read_text())
BONES = {"pelvis": 11816, "chest": 24818, "head": 31086, "shL": 10706,
         "elL": 61163, "haL": 18905, "shR": 27474, "elR": 28252,
         "haR": 57005, "hipL": 58271, "kneeL": 63931, "footL": 14201,
         "hipR": 51826, "kneeR": 36864, "footR": 52301}
JOINTS = list(BONES)


def lerp(a, b, t):
    return a + (b - a) * t


def frame_at(g, t):
    fr = g["frames"]
    if t <= 0:
        return fr[0]
    if t >= fr[-1]["t"]:
        return fr[-1]
    i = 0
    while fr[i + 1]["t"] < t:
        i += 1
    A, B = fr[i], fr[i + 1]
    u = (t - A["t"]) / max(1e-6, B["t"] - A["t"])
    return {s: {j: [lerp(A[s][j][k], B[s][j][k], u) for k in range(3)]
                for j in JOINTS} for s in "ad"}


def to_world(p, origin, yaw):
    c, s = math.cos(yaw), math.sin(yaw)
    return (origin[0] + c * p[0] - s * p[2],
            origin[1] + s * p[0] + c * p[2], origin[2] + p[1])


passes = fails = 0


def check(name, ok, detail=""):
    global passes, fails
    passes += bool(ok)
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")


# Manifest integrity + census (lane5 additions)
for rel, meta in sorted(manifest.get("files", {}).items()):
    fp = pack / rel
    ok = fp.is_file() and hashlib.sha256(fp.read_bytes()).hexdigest() == meta["sha256"] \
        and fp.stat().st_size == meta["bytes"]
    check(f"manifest hash {rel}", ok, f"{meta['bytes']}B")
manifest_keys = sorted(g["key"] for g in manifest.get("guides", []))
check("manifest census == guides_proven keys",
      manifest_keys == sorted(guides), f"{manifest_keys}")
check("queue53 quarantine excluded from pack",
      not any(k.startswith("queue53") for k in guides)
      and manifest.get("queue53_quarantined") == 21,
      f"quarantined={manifest.get('queue53_quarantined')}")
check("live-proven honest 0/4", manifest.get("live_proven") == "0/4",
      str(manifest.get("live_proven")))

for key, g in sorted(guides.items()):
    dur = g["frames"][-1]["t"]
    applied, finite, prev_t, monotonic = 0, True, -1, True
    steps = int(dur * 60) + 1
    for i in range(steps):
        t = dur * i / max(1, steps - 1)
        if t < prev_t:
            monotonic = False
        prev_t = t
        fr = frame_at(g, t)
        for side in "ad":
            for j in JOINTS:
                w = to_world(fr[side][j], (100.0, 200.0, 30.0), 0.7)
                finite &= all(math.isfinite(v) for v in w)
                applied += 1
    check(f"{key} bone application",
          finite and monotonic and applied == steps * 30,
          f"{g.get('move_id')} dur={dur:.2f}s steps={steps} "
          f"joint-targets={applied} bones={len(BONES)}")
    mid = frame_at(g, dur / 2)
    check(f"{key} mid-frame pelvis sane", 0 < mid["a"]["pelvis"][1] < 2.5,
          f"y={mid['a']['pelvis'][1]:.3f}")
lua = (pack / "client.lua").read_text()
check("client.lua exports PlayGuide + bone map",
      "exports('PlayGuide'" in lua and "11816" in lua)
print(f"FIVEM HARNESS: {passes} PASS / {fails} FAIL "
      f"(simulated; live server owed, live-proven 0/4)")
sys.exit(1 if fails else 0)
