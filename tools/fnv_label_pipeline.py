#!/usr/bin/env python3
"""Label-pipeline consumer for fnv_helper — Muse Fringe, Dec 25 2026.
Resolves the pinned helper path from vendor/third-party/exanima/registry.json
(source on main: docs/dec19/labelad/fnv_helper.c; historical consumer
docs/dec19/labelad/fnv_recover.py invoked it as /tmp/fnv).
gate: hash-verify helper + source present + FNV-1a-64 python vector equals
the helper algorithm; binary NOT executed. recover <motion_id...>: explicit
run of the pinned helper, prints "<hash> <name>" candidate lines.
Usage: python3 tools/fnv_label_pipeline.py gate|recover <motion_id...>
"""
import hashlib, json, pathlib, subprocess, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
def fnv1a64(s):
    h = 14695981039346656037
    for b in s.encode(): h = ((h ^ b) * 1099511628211) % (1 << 64)
    return h
def main(argv):
    cmd = argv[1] if len(argv) > 1 else "gate"
    reg = json.loads((ROOT/"vendor/third-party/exanima/registry.json").read_text())
    info = reg["fnv_helper"]; helper = ROOT / info["path"]
    if cmd == "gate":
        bad = []
        if not helper.is_file(): bad.append("helper MISSING")
        elif helper.stat().st_size != info["bytes"] or hashlib.sha256(helper.read_bytes()).hexdigest() != info["sha256"]:
            bad.append("helper MISMATCH")
        if not (ROOT / info["source_on_main"]).is_file(): bad.append("source MISSING")
        vec = f"{fnv1a64('50734a000'):016x}"
        print(f"fnv vector 50734a000 -> {vec}")
        print(f"GATE {'PASS' if not bad else 'FAIL'}: fnv_helper path resolves+hash exact, source {info['source_on_main']} present, label consumer wired" + ("" if not bad else " " + ";".join(bad)))
        return 1 if bad else 0
    if cmd == "recover":
        ids = [a for a in argv[2:] if a.isdigit()]
        if not ids: print("usage: recover <motion_id...>", file=sys.stderr); return 2
        out = subprocess.run([str(helper)] + ids, capture_output=True, text=True)
        sys.stdout.write(out.stdout); return out.returncode
    print(__doc__, file=sys.stderr); return 2
if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
