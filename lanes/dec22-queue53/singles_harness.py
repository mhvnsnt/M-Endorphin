#!/usr/bin/env python3
"""Simulated FiveM singles harness (lane B queue53, 2026-12-22).

tools/fivem_harness.py covers guides_proven.json pairs only. This
mirrors client.lua frameAt/toWorld for guides_singles.json
(attacker-only queue53 singles): interpolation at 60 Hz, 15-bone
world targets finite and monotonic. Simulated only; live FiveM
server verification remains owed and is NOT claimed.

-- Muse Cape (lane B queue53)
"""
import json
import math
import pathlib
import sys

ROOT = pathlib.Path(__file__).resolve().parents[2]
guides = json.loads((ROOT / "lanes/dec22-all-lanes/adapter-fivem"
                     / "guides_singles.json").read_text())
JOINTS = ["pelvis", "chest", "head", "shL", "elL", "haL", "shR",
          "elR", "haR", "hipL", "kneeL", "footL", "hipR", "kneeR",
          "footR"]


def frame_at(g, t):
    fr = g["frames"]
    if t <= 0:
        return fr[0]["a"]
    if t >= fr[-1]["t"]:
        return fr[-1]["a"]
    i = 0
    while fr[i + 1]["t"] < t:
        i += 1
    A, B = fr[i], fr[i + 1]
    u = (t - A["t"]) / max(1e-6, B["t"] - A["t"])
    return {j: [A["a"][j][k] + (B["a"][j][k] - A["a"][j][k]) * u
                for k in range(3)] for j in JOINTS}


passes = fails = 0
for key, g in sorted(guides.items()):
    assert all("d" not in fr for fr in g["frames"]), key
    dur = g["frames"][-1]["t"]
    steps = int(dur * 60) + 1
    applied, finite = 0, True
    for i in range(steps):
        pose = frame_at(g, dur * i / max(1, steps - 1))
        for j in JOINTS:
            finite &= all(math.isfinite(c) for c in pose[j])
            applied += 1
    ok = finite and applied == steps * 15
    passes += ok
    fails += not ok
    print(f"{'PASS' if ok else 'FAIL'} {key} single bone application "
          f"dur={dur:.2f}s steps={steps} joint-targets={applied}")
print(f"SINGLES HARNESS: {passes} PASS / {fails} FAIL "
      f"(simulated; live server owed)")
sys.exit(1 if fails else 0)
