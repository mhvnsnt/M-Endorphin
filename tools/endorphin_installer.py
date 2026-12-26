#!/usr/bin/env python3
"""M-Endorphin consumer for the Endorphin installer set — Muse Fringe.

Wiring (owner Dec 25, 2026 22:16 CST: nothing lands stubbed/unused/unwired):
this loader enumerates vendor/third-party/endorphin-installer/registry.json,
hash-verifies held/downloaded copies against the pinned SHA256 values, and
prints the exact Windows install route. The binaries themselves live as
digest-verified assets on release `endorphin-installer-2026-12-25`
(74 MB installer stays out of git history).

Windows-only: installEndorphinLearningEdition2.7.1.exe and opengl32.dll
cannot run on the Linux VM and this script never executes them. It only
reads bytes to hash them.

Usage:
  python3 tools/endorphin_installer.py list
  python3 tools/endorphin_installer.py verify <dir-with-the-3-assets>
  python3 tools/endorphin_installer.py install-plan
  python3 tools/endorphin_installer.py gate <dir-with-the-3-assets>
"""
import hashlib
import json
import pathlib
import sys

REPO_ROOT = pathlib.Path(__file__).resolve().parent.parent
REGISTRY = REPO_ROOT / "vendor/third-party/endorphin-installer/registry.json"


def load_registry(path=REGISTRY):
    reg = json.loads(pathlib.Path(path).read_text(encoding="utf-8"))
    assert reg["entries"], "registry has no entries"
    for e in reg["entries"]:
        for key in ("id", "what", "version", "release_asset", "bytes", "sha256", "install_route"):
            assert e.get(key), f"entry {e.get('id')} missing {key}"
        assert len(e["sha256"]) == 64, f"entry {e['id']} sha256 not pinned"
    return reg


def sha256_of(path):
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def verify_dir(reg, directory):
    directory = pathlib.Path(directory)
    results = []
    for e in reg["entries"]:
        p = directory / e["release_asset"]
        if not p.is_file():
            results.append((e["id"], "MISSING", str(p)))
            continue
        size = p.stat().st_size
        digest = sha256_of(p)
        ok = size == e["bytes"] and digest == e["sha256"]
        results.append((e["id"], "OK" if ok else f"MISMATCH size={size} sha256={digest}", str(p)))
    return results


def main(argv):
    cmd = argv[1] if len(argv) > 1 else "list"
    reg = load_registry()
    if cmd == "list":
        print(f"release {reg['release']['tag']} on {reg['release']['repo']}")
        print(f"pairing: {reg['pairing']}")
        for e in reg["entries"]:
            print(f"- {e['id']} v{e['version']} {e['release_asset']} {e['bytes']}B sha256={e['sha256']}")
            print(f"    {e['what']}")
        return 0
    if cmd == "install-plan":
        print(reg["platform"])
        for e in reg["entries"]:
            print(f"\n[{e['id']}] {e['release_asset']}\n{e['install_route']}")
        return 0
    if cmd in ("verify", "gate"):
        if len(argv) < 3:
            print(f"usage: {argv[0]} {cmd} <dir-with-the-3-assets>", file=sys.stderr)
            return 2
        results = verify_dir(reg, argv[2])
        for entry_id, status, path in results:
            print(f"{status} {entry_id} {path}")
        bad = [r for r in results if r[1] != "OK"]
        if cmd == "gate":
            print(f"GATE {'PASS' if not bad else 'FAIL'}: {len(results) - len(bad)}/{len(results)} entries hash-verified, registry parsed, loader enumerated")
        return 1 if bad else 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
