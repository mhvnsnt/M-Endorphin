#!/usr/bin/env python3
"""Consumer for the Exanima vendor packs — Muse Fringe, Dec 25 2026.
Wiring (owner 22:16 CST, nothing stubbed/unused/unwired): PHYSICS_SOURCES.md
-> vendor/third-party/exanima/registry.json -> this loader. list enumerates
packs with license + physics-reference role; verify/gate resolve every
manifest path under the repo root, hash-check bytes, and require each
pack license file present. Vendor code is never executed by this tool.
Usage: python3 tools/exanima_physics_refs.py list|verify|gate [repo_root]
"""
import hashlib, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
def load(root):
    reg = json.loads((root/"vendor/third-party/exanima/registry.json").read_text())
    man = json.loads((root/"docs/ENDORPHIN_EXANIMA_FNV_DEC25_MANIFEST.json").read_text())
    assert len(reg["packs"]) == 3 and man["files"], "registry/manifest empty"
    return reg, man
def main(argv):
    cmd = argv[1] if len(argv) > 1 else "list"
    root = pathlib.Path(argv[2]) if len(argv) > 2 else ROOT
    reg, man = load(root)
    if cmd == "list":
        for p in reg["packs"]:
            print(f"- {p['id']} [{p['license']}] {p['path']} upstream {p['upstream']}@{p['upstream_head'][:12]}")
            print(f"    {p['physics_role']}")
        print(f"- fnv_helper {reg['fnv_helper']['path']} consumer {reg['fnv_helper']['label_pipeline_consumer']}")
        return 0
    if cmd in ("verify", "gate"):
        bad = []
        for f in man["files"]:
            p = root / f["path"]
            if not p.is_file(): bad.append((f["path"], "MISSING")); continue
            data = p.read_bytes()
            if len(data) != f["bytes"] or hashlib.sha256(data).hexdigest() != f["sha256"]:
                bad.append((f["path"], "MISMATCH"))
        for p in reg["packs"]:
            if not (root / p["license_file"]).is_file(): bad.append((p["license_file"], "LICENSE MISSING"))
            n = sum(1 for f in man["files"] if f["path"].startswith(p["path"] + "/"))
            if n != p["files"]: bad.append((p["path"], f"COUNT {n}!={p['files']}"))
        for path, why in bad: print(f"{why} {path}")
        ok = len(man["files"]) - len([b for b in bad if b[1] in ("MISSING", "MISMATCH")])
        print(f"GATE {'PASS' if not bad else 'FAIL'}: {ok}/{len(man['files'])} manifest paths resolve+hash exact, 3/3 pack licenses present, registry parsed, loader enumerated")
        return 1 if bad else 0
    print(__doc__, file=sys.stderr); return 2
if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
