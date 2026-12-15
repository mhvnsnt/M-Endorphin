#!/usr/bin/env python3
"""Convert fetched plain-Spear raw AnimIT clips to k26c/2 (same converter
as anim26_22-25 bundles: top-rope/tools/rig/k26_to_universal.py via
top-rope-anim26-23/convert_worker.py). Source raw: mhvnsnt/Bannon main
assets/moves/2k26/clips-animit/<HASH>.json (held bank)."""
import json, os, sys
HOME = os.path.expanduser("~")
ROOT = os.path.join(HOME, "workspace/m-endorphin-phase3/real-spear")
sys.path.insert(0, os.path.join(HOME, "workspace/top-rope-anim26-23"))
from convert_worker import convert_one

CANDIDATES = {  # motion_id: (file-given name, [clip hashes from move-clip-linkage.json])
    42596: ("Spear 4", ["9132AC4C822508C4", "9136324C8228224D", "457A6A6449AEB78E"]),
    42578: ("Spear 6", ["B6C5E29CF9444984", "B6C9689CF947630D", "6B0DA0B4C0CDF84E"]),
    42591: ("Spear 8", ["64856C1D96F59F91", "6481E61D96F28608", "1945DE2689D142CB"]),
    42552: ("Spear 11", ["6C5DB425E1B121D4", "6C613A25E1B43B5D", "7715F2401EABBA9E"]),
    42635: ("Spear 18", ["6CE4C72F100969A2", "6CE84D2F100C832B", "0CE1D528912D1BE8",
                          "6CFFD72F10204C8A", "0CC9CB2891187909"]),
}
if __name__ == "__main__":
    os.makedirs(os.path.join(ROOT, "converted"), exist_ok=True)
    for mid, (name, stems) in CANDIDATES.items():
        for s in stems:
            tracks, frames, dur = convert_one(
                (s, mid, os.path.join(ROOT, "raw"),
                 os.path.join(ROOT, "converted"), None))
            print(mid, name, s, "tracks", tracks, "frames", frames,
                  "dur", round(dur, 3))
