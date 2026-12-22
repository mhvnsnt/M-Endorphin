#!/usr/bin/env python3
"""Expand the FiveM adapter with frame-proven queue53 guides only
(lane B, 2026-12-22).

Reads the Dec 21 queue53 guide files re-fetched from
mhvnsnt/M-Endorphin docs/dec21/queue53/ (--source-dir, with
registry.json + gate_report.json beside the guides dir's parent or
passed explicitly), selects ONLY guides that (a) gate-PASS in
gate_report.json and (b) frame-prove in frame_proof.py, and writes:

  adapter-fivem/guides_proven.json   existing 2 guides (frames
                                     untouched) + 12 queue53 pairs
  adapter-fivem/guides_singles.json  9 queue53 singles (attacker
                                     only; no defender invented)
  adapter-fivem/manifest.json        guide lists + SHA-256/bytes
                                     for every pack file

The 3 quarantined pairs (motion_33902_110, motion_56221_000,
motion_56520_080) are excluded by name. Frames are copied exact:
no resampling, no rounding, no re-encoding of coordinates.

-- Muse Cape (lane B queue53)
"""
import argparse
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from frame_proof import prove  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "lanes/dec22-all-lanes/adapter-fivem"
QUARANTINED = ["motion_33902_110_237A86CA_EA5D3CD3",
               "motion_56221_000_EECD8B36_A4CB4F4D",
               "motion_56520_080_37B998CC_82C5ACC3"]


def entry(reg, guide, blob_sha, proof_row):
    e = {k: guide[k] for k in
         ("name", "move_id", "motion_id", "suffix", "cam_names",
          "cam_name_status", "alignment_mode", "verdict",
          "source_clips", "clip_names", "roles", "role_evidence",
          "fps", "source_fps", "guide_hz") if k in guide}
    if "chosen_formulation" in guide:
        e["chosen_formulation"] = guide["chosen_formulation"]
    e["queue53"] = {
        "key": reg["key"], "kind": reg["kind"],
        "source_path": "docs/dec21/queue53/" + reg["guide_file"],
        "source_blob_sha": blob_sha,
        "gate_verdict_dec21": "PASS",
        "frame_proof": "lanes/dec22-queue53/frame_proof_results.json",
        "contact": proof_row["contact"],
        "max_joint_speed_mps": proof_row["max_joint_speed_mps"],
    }
    e["frames"] = guide["frames"]
    return e


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--source-dir", required=True,
                    help="dir holding queue53 guides/*.json files")
    ap.add_argument("--registry", required=True)
    ap.add_argument("--gate", required=True)
    ap.add_argument("--listing", required=True,
                    help="guides dir listing JSON (blob SHAs)")
    args = ap.parse_args()
    registry = json.loads(Path(args.registry).read_text())
    gate = json.loads(Path(args.gate).read_text())
    listing = {x["name"]: x["sha"]
               for x in json.loads(Path(args.listing).read_text())}

    pairs, singles, excluded = {}, {}, []
    for reg, g in zip(registry, gate):
        if g["gate"]["verdict"] != "PASS":
            excluded.append(reg["key"])
            continue
        fname = reg["guide_file"].split("/")[-1]
        guide = json.loads((Path(args.source_dir) / fname).read_text())
        row = prove(reg["key"], guide, reg["kind"])
        if row["verdict"] != "PASS":
            print(f"EXCLUDE frame-proof FAIL {reg['key']} {row['fails']}")
            excluded.append(reg["key"])
            continue
        (pairs if reg["kind"] == "pair" else singles)[reg["key"]] = \
            entry(reg, guide, listing[fname], row)
    assert sorted(excluded) == sorted(QUARANTINED), excluded
    assert len(pairs) == 12 and len(singles) == 9, (len(pairs), len(singles))

    proven = json.loads((PACK / "guides_proven.json").read_text())
    before = {k: json.dumps(v["frames"], sort_keys=True)
              for k, v in proven.items() if "queue53" not in v}
    proven = {k: v for k, v in proven.items() if "queue53" not in v}
    proven.update(pairs)
    (PACK / "guides_proven.json").write_text(
        json.dumps(proven, separators=(",", ":")) + "\n")
    (PACK / "guides_singles.json").write_text(
        json.dumps(singles, separators=(",", ":")) + "\n")
    after = json.loads((PACK / "guides_proven.json").read_text())
    for k, frames_json in before.items():
        assert json.dumps(after[k]["frames"], sort_keys=True) == frames_json, k
    print(f"existing guides frames untouched: {sorted(before)}")

    manifest = json.loads((PACK / "manifest.json").read_text())
    manifest["version"] = "0.2.0"
    manifest["date"] = "2026-12-22"
    manifest["queue53_source"] = {
        "path": "docs/dec21/queue53",
        "ref": "6bba3347dbda77ef0f1e6c86e7ad3bc86126a54f",
        "gate_pass": "21/24 (12 pairs + 9 singles)",
        "quarantined_excluded": QUARANTINED,
        "frame_proof": "lanes/dec22-queue53/frame_proof.py",
    }
    manifest["singles_file"] = "guides_singles.json"
    base = [g for g in manifest["guides"]
            if not g["key"].startswith("motion_")]
    manifest["guides"] = base + [
        {"key": k, "name": v["name"], "move_id": v["move_id"],
         "suffix": v["suffix"], "frames": len(v["frames"]),
         "proof": "queue53 gate PASS Dec21 + frame proof Dec22 "
                  f"(contact {v['queue53']['contact']['min_m']}m "
                  f"{v['queue53']['contact']['pair']})"}
        for k, v in pairs.items()]
    manifest["singles"] = [
        {"key": k, "name": v["name"], "move_id": v["move_id"],
         "suffix": v["suffix"], "frames": len(v["frames"]),
         "proof": "queue53 gate PASS Dec21 + frame proof Dec22; "
                  "attacker-only, no defender clip in queue, "
                  "contact N/A"}
        for k, v in singles.items()]
    manifest["exclusions"] = [
        "vendor/ (all, incl. GPL PhySim/PhoriaSandbox)",
        "quarantined guides (143 evidence-gate)",
        "queue53 quarantined pairs: " + ", ".join(QUARANTINED),
        "unverified third-party assets",
    ]
    manifest["in_game_bone_driving"] = (
        "bone-driving client.lua (pairs + singles) + simulated "
        "harness tools/fivem_harness.py; live FiveM server run "
        "NOT YET - adapters remain 0/4 live-proven")
    manifest["files"] = {}
    for fname in ("guides_proven.json", "guides_singles.json",
                  "fxmanifest.lua", "client.lua", "PRIVATE_VENDOR.json"):
        data = (PACK / fname).read_bytes()
        manifest["files"][fname] = {
            "sha256": hashlib.sha256(data).hexdigest(),
            "bytes": len(data)}
    (PACK / "manifest.json").write_text(
        json.dumps(manifest, indent=2) + "\n")
    print(f"adapter: {len(proven)} pair guides "
          f"({len(before)} existing + {len(pairs)} queue53), "
          f"{len(singles)} singles, excluded {excluded}")
    for fname, meta in manifest["files"].items():
        print(f"  {fname} {meta['bytes']}B sha256={meta['sha256'][:16]}...")
    return 0


if __name__ == "__main__":
    sys.exit(main())
