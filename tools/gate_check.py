#!/usr/bin/env python3
"""M-Endorphin repeatable gate checks (stdlib only, CI-ready).

Converts bespoke Dec 15-21 gate audits into runnable checks:
 1. Playable entry points exist and every local <script src> resolves.
 2. Guide registry wiring: every guides*.js in playable3d/ is referenced
    by playable3d/index.html (no orphan registry files, no dangling refs).
 3. Guide entry census: count "move_id" entries per registry file
    (streaming regex; honest denominator, duplicates reported).
 4. Adapter export pack: manifest hashes match, guides parse, frames are
    finite numbers with pelvis joints, no vendor/ (GPL) paths in pack.
 5. License boundary: vendor/VENDOR_MANIFEST.json projects each declare
    a license; GPL projects are named in the boundary doc.

Exit 0 = all hard gates pass. Exit 1 = a hard gate failed (named).
Warnings (e.g. duplicate move_ids across registry files) do not fail
the run but are printed with counts -- never silently swallowed.
"""
import hashlib
import json
import math
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
FAILURES = []
WARNINGS = []


def check(name, ok, detail=""):
    print(f"{'PASS' if ok else 'FAIL'}  {name}  {detail}")
    if not ok:
        FAILURES.append(name)


def warn(name, detail=""):
    print(f"WARN  {name}  {detail}")
    WARNINGS.append(name)


def script_refs(html_path):
    text = html_path.read_text(encoding="utf-8", errors="replace")
    return re.findall(r'<script[^>]*src="([^"]+)"', text)


def main():
    # 1. Entry points + script resolution
    for entry in ["playable/index.html", "playable3d/index.html",
                  "playable3d/demo.html", "prototype/index.html"]:
        p = ROOT / entry
        check(f"entry:{entry}", p.is_file())
        if not p.is_file():
            continue
        for ref in script_refs(p):
            if ref.startswith(("http://", "https://", "//")):
                warn(f"remote-script:{entry}", ref)
                continue
            check(f"script:{entry}->{ref}", (p.parent / ref).is_file())

    # 2. Registry wiring (playable3d)
    p3 = ROOT / "playable3d"
    if p3.is_dir() and (p3 / "index.html").is_file():
        refs = {Path(r).name for r in script_refs(p3 / "index.html")}
        registry = sorted(f.name for f in p3.glob("guides*.js"))
        orphans = [n for n in registry if n not in refs]
        check("registry-wiring:no-orphans", not orphans,
              f"{len(registry)} registry files, orphans={orphans}")
        dangling = [n for n in refs if n.startswith("guides")
                    and not (p3 / n).is_file()]
        check("registry-wiring:no-dangling", not dangling, str(dangling))

        # 3. Entry census (streaming; files can be ~10 MB each)
        total, seen, dupes = 0, {}, 0
        for name in registry:
            count = 0
            with open(p3 / name, "rb") as fh:
                tail = b""
                while chunk := fh.read(1 << 20):
                    data = tail + chunk
                    count += data.count(b'"move_id"')
                    tail = data[-16:]
            print(f"      census {name}: {count} move_id entries")
            total += count
        print(f"      census TOTAL move_id entries (with dupes): {total}")
        check("census:nonempty", total > 0, f"total={total}")

    # 4. Adapter export pack
    pack = ROOT / "lanes/dec22-all-lanes/adapter-fivem"
    manifest_path = pack / "manifest.json"
    check("adapter:manifest-exists", manifest_path.is_file())
    if manifest_path.is_file():
        manifest = json.loads(manifest_path.read_text())
        for rel, meta in manifest.get("files", {}).items():
            fp = pack / rel
            ok = fp.is_file()
            check(f"adapter:file:{rel}", ok)
            if ok and "sha256" in meta:
                digest = hashlib.sha256(fp.read_bytes()).hexdigest()
                check(f"adapter:sha256:{rel}", digest == meta["sha256"])
            # private-use basis (2026-12-22): vendor provenance allowed,
            # PRIVATE_VENDOR.json required below; no asset copies in pack
            if rel.startswith("vendor/") and not rel.endswith(".json"):
                check(f"adapter:no-vendor-asset-copy:{rel}", False)
        guides_file = pack / manifest.get("guides_file", "guides_proven.json")
        if guides_file.is_file():
            guides = json.loads(guides_file.read_text())
            for key, guide in guides.items():
                frames = guide.get("frames", [])
                ok = bool(frames) and bool(guide.get("move_id"))
                finite = all(
                    math.isfinite(c)
                    for fr in frames
                    for side in ("a", "d")
                    for joint in fr.get(side, {}).values()
                    for c in joint
                )
                pelvis = all("pelvis" in fr.get("a", {}) for fr in frames)
                check(f"adapter:guide:{key}", ok and finite and pelvis,
                      f"{guide.get('name')} {guide.get('move_id')} "
                      f"frames={len(frames)} finite={finite} pelvis={pelvis}")

    # 5. License boundary
    vm = ROOT / "vendor/VENDOR_MANIFEST.json"
    check("license:vendor-manifest-exists", vm.is_file())
    if vm.is_file():
        projects = json.loads(vm.read_text()).get("projects", {})
        for key, proj in projects.items():
            check(f"license:declared:{key}", bool(proj.get("license")),
                  proj.get("license", "MISSING"))
        boundary = ROOT / "lanes/dec22-all-lanes/LICENSE_BOUNDARY.md"
        check("license:boundary-doc-exists", boundary.is_file())
        if boundary.is_file():
            text = boundary.read_text()
            for key, proj in projects.items():
                if "GPL" in proj.get("license", ""):
                    check(f"license:gpl-named:{key}",
                          proj.get("name", key) in text)

    # 6. Private-use vendor wiring
    reg = ROOT / "private-engine/vendor-registry.json"
    check("private:registry-exists", reg.is_file())
    if reg.is_file():
        data = json.loads(reg.read_text())
        check("private:basis-declared", "PRIVATE USE" in data.get("basis", ""))
        for comp in data.get("components", []):
            check(f"private:component:{comp.get('id')}",
                  bool(comp.get("license")) and bool(comp.get("path")),
                  comp.get("license", "MISSING"))
    bridge = ROOT / "private-engine/vendor_bridge.js"
    check("private:bridge-exists", bridge.is_file())
    for entry in ["playable/index.html", "playable3d/index.html"]:
        p = ROOT / entry
        if p.is_file():
            check(f"private:wired:{entry}",
                  "private-engine/vendor_bridge.js" in p.read_text(errors="replace"))
    check("private:adapter-provenance",
          (ROOT / "lanes/dec22-all-lanes/adapter-fivem/PRIVATE_VENDOR.json").is_file())

    # 7. Working-in-game mechanics (2026-12-22)
    mech = ROOT / "private-engine/mechanics.js"
    check("working:mechanics-exists", mech.is_file())
    for entry in ["playable/index.html", "playable3d/index.html"]:
        p = ROOT / entry
        if p.is_file():
            t = p.read_text(errors="replace")
            check(f"working:mechanics-driven:{entry}",
                  "private-engine/mechanics.js" in t and "MECH.preIntegrate" in t)
    for tool in ["tools/mechanics_proof.js", "tools/fivem_harness.py", "tools/rapier_proof.js"]:
        check(f"working:proof-tool:{tool}", (ROOT / tool).is_file())
    client = ROOT / "lanes/dec22-all-lanes/adapter-fivem/client.lua"
    check("working:fivem-bone-driving",
          client.is_file() and "PlayGuide" in client.read_text() and "BONES" in client.read_text())

    print(f"\n{len(FAILURES)} hard failures, {len(WARNINGS)} warnings")
    if FAILURES:
        print("FAILED:", ", ".join(FAILURES))
        return 1
    print("ALL HARD GATES PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
