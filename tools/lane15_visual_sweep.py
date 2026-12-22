#!/usr/bin/env python3
"""Lane1 visual proof sweep (2026-12-22). Stdlib only.

Reads real guide frames from the FiveM adapter pack (the only guide frame
data in the local partial copy), applies explicit gates, and renders a
contact-sheet SVG per guide FROM THOSE FRAMES (side view, x/y guide space,
8 evenly sampled frames, attacker orange / defender blue).

Queue53 pass set (21 guides: 12 pair PASS + 9 singles PASS, per
AGENT_COMMS.md Dec 21 + lanes/dec22-all-lanes/COVERAGE.md): identities and
frame data are NOT in the local copy, and GitHub read scope stopped on
HTTP 429 this session. Those 21 are therefore recorded FAIL/QUARANTINE
(unresolved identity, no frame data) -- never faked, never rendered.

Usage: python3 tools/lane15_visual_sweep.py [repo_root]
Writes proof/dec22-lane15-queue53-sweep/{sweep.json,<key>-contact.svg,
queue53-quarantine.svg}. Exit 1 if any frame-backed guide fails a gate.
"""
import json, math, pathlib, sys

ROOT = pathlib.Path(sys.argv[1]).resolve() if len(sys.argv) > 1 \
    else pathlib.Path(__file__).resolve().parent.parent
PACK = ROOT / "lanes/dec22-all-lanes/adapter-fivem/guides_proven.json"
OUT = ROOT / "proof/dec22-lane15-queue53-sweep"
JOINTS = ["pelvis", "chest", "head", "shL", "elL", "haL", "shR", "elR",
          "haR", "hipL", "kneeL", "footL", "hipR", "kneeR", "footR"]
BONES = [("pelvis", "chest"), ("chest", "head"),
         ("chest", "shL"), ("shL", "elL"), ("elL", "haL"),
         ("chest", "shR"), ("shR", "elR"), ("elR", "haR"),
         ("pelvis", "hipL"), ("hipL", "kneeL"), ("kneeL", "footL"),
         ("pelvis", "hipR"), ("hipR", "kneeR"), ("kneeR", "footR")]

# Queue53 denominators from local docs (AGENT_COMMS Dec 21, COVERAGE.md):
# 53/53 decoded, 24 guides landed = 15 pairs (12 PASS / 3 FAIL quarantined)
# + 9 singles PASS. Pass set = 21. Identities/frames not held locally.
QUEUE53_SLOTS = ([f"queue53-pair-pass-{i:02d}" for i in range(1, 13)] +
                 [f"queue53-single-pass-{i:02d}" for i in range(1, 10)])


def gate_guide(key, g):
    fr = g.get("frames", [])
    checks = {}
    checks["frames>=10"] = len(fr) >= 10
    checks["duration>0"] = bool(fr) and fr[-1]["t"] > fr[0]["t"]
    checks["t_monotonic"] = all(fr[i]["t"] > fr[i - 1]["t"]
                                 for i in range(1, len(fr)))
    checks["all_joints_finite"] = all(
        len(fr_[s][j]) == 3 and all(math.isfinite(c) for c in fr_[s][j])
        for fr_ in fr for s in "ad" for j in JOINTS) if fr else False
    checks["pelvis_y_sane"] = all(-0.5 <= fr_[s]["pelvis"][1] <= 2.5
                                  for fr_ in fr for s in "ad") if fr else False
    checks["embedded_gate_pass"] = g.get("gate", {}).get("verdict") == "PASS"
    min_sep = min((math.dist(f["a"]["pelvis"], f["d"]["pelvis"]) for f in fr),
                  default=float("inf"))
    contact = g.get("positioning_check", {}).get("contact_dist_m", 9e9)
    checks["contact_proximity"] = min_sep <= 0.6 or contact <= 0.1
    max_speed = 0.0
    for i in range(1, len(fr)):
        dt = max(fr[i]["t"] - fr[i - 1]["t"], 1e-9)
        for s in "ad":
            for j in JOINTS:
                max_speed = max(max_speed,
                                math.dist(fr[i][s][j], fr[i - 1][s][j]) / dt)
    return {
        "key": key, "name": g.get("name"), "move_id": g.get("move_id"),
        "frames": len(fr),
        "duration_s": round(fr[-1]["t"] - fr[0]["t"], 3) if fr else 0,
        "min_pelvis_sep_m": round(min_sep, 3),
        "contact_dist_m": contact,
        "max_joint_speed_m_s": round(max_speed, 2),
        "max_speed_warn": max_speed > 20.0,
        "checks": checks,
        "verdict": "PASS" if all(checks.values()) else "FAIL",
        "frame_data": "local guides_proven.json (real frames)",
    }


def contact_svg(key, g, rec):
    fr = g["frames"]
    # Fixed 3.2m-wide x 2.2m-tall window per panel, centred on the two
    # pelvises' midpoint: bodies stay readable during long charges and
    # scale is identical in every panel (no per-panel rescaling).
    y0, y1 = 0.0, 2.2
    W, H, PW, PH, TOP = 1600, 780, 400, 300, 70
    scale = min((PW - 20) / 3.2, (PH - 30) / (y1 - y0))
    idx = [round(i * (len(fr) - 1) / 7) for i in range(8)]
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" fill="#12121c"/>',
         f'<text x="20" y="28" fill="#fff" font-family="monospace" font-size="18">'
         f'{g["name"]} {g["move_id"]} — real guide frames, side view (x/y)</text>',
         f'<text x="20" y="50" fill="#9fe8b0" font-family="monospace" font-size="13">'
         f'Lane1 gate {rec["verdict"]}: {rec["frames"]} frames, {rec["duration_s"]}s, '
         f'min pelvis sep {rec["min_pelvis_sep_m"]}m, contact {rec["contact_dist_m"]}m, '
         f'max joint speed {rec["max_joint_speed_m_s"]}m/s'
         f'{" (WARN >20)" if rec["max_speed_warn"] else ""} — orange attacker, blue defender</text>']
    for n, fi in enumerate(idx):
        ox, oy = (n % 4) * PW, TOP + (n // 4) * (PH + 34)
        gy = oy + PH - 10 - (0.0 - y0) * scale
        p.append(f'<line x1="{ox + 5}" y1="{gy:.1f}" x2="{ox + PW - 5}" y2="{gy:.1f}" stroke="#5a5a6e"/>')
        p.append(f'<text x="{ox + 8}" y="{oy + PH + 18}" fill="#ccc" font-family="monospace" font-size="12">'
                 f'f{fi} t={fr[fi]["t"]:.2f}s</text>')
        for side, color in (("a", "#ff8c28"), ("d", "#50a0ff")):
            cx = (fr[fi]["a"]["pelvis"][0] + fr[fi]["d"]["pelvis"][0]) / 2
            def pt(j):
                v = fr[fi][side][j]
                return (ox + PW / 2 + (v[0] - cx) * scale,
                        oy + PH - 10 - (v[1] - y0) * scale)
            for a, b in BONES:
                ax, ay = pt(a); bx, by = pt(b)
                p.append(f'<line x1="{ax:.1f}" y1="{ay:.1f}" x2="{bx:.1f}" y2="{by:.1f}" '
                         f'stroke="{color}" stroke-width="3.5" stroke-linecap="round"/>')
            hx, hy = pt("head")
            p.append(f'<circle cx="{hx:.1f}" cy="{hy:.1f}" r="7" fill="none" stroke="{color}" stroke-width="3"/>')
    p.append(f'<text x="20" y="{H - 18}" fill="#888" font-family="monospace" font-size="12">'
             f'source: lanes/dec22-all-lanes/adapter-fivem/guides_proven.json key={key}; '
             f'generated by tools/lane15_visual_sweep.py — Muse Cape (lane1/5 visual-proof+adapter)</text>')
    p.append("</svg>")
    return "\n".join(p) + "\n"


def quarantine_svg():
    W, H = 1600, 640
    p = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">',
         f'<rect width="{W}" height="{H}" fill="#1c1212"/>',
         '<text x="20" y="32" fill="#fff" font-family="monospace" font-size="18">'
         'Queue53 pass set (21) — FAIL / QUARANTINE: no frame data held locally</text>',
         '<text x="20" y="56" fill="#ffb84d" font-family="monospace" font-size="13">'
         'Identities + frames live in docs/dec21/queue53 on main; GitHub reads stopped on HTTP 429 '
         'this session. No skeletons drawn — nothing faked.</text>']
    for i, slot in enumerate(QUEUE53_SLOTS):
        y = 92 + i * 24
        kind = "pair PASS (Dec21)" if "pair" in slot else "single PASS (Dec21)"
        p.append(f'<text x="20" y="{y}" fill="#f88" font-family="monospace" font-size="14">'
                 f'✗ {slot}  [{kind}]  identity unresolved locally, frame data unavailable → QUARANTINE</text>')
    p.append(f'<text x="20" y="{H - 18}" fill="#888" font-family="monospace" font-size="12">'
             '— Muse Cape (lane1/5 visual-proof+adapter)</text></svg>')
    return "\n".join(p) + "\n"


def main():
    guides = json.loads(PACK.read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    records = []
    for key in sorted(guides):
        rec = gate_guide(key, guides[key])
        (OUT / f"{key}-contact.svg").write_text(contact_svg(key, guides[key], rec))
        rec["artifact"] = f"proof/dec22-lane15-queue53-sweep/{key}-contact.svg"
        records.append(rec)
        print(f'{rec["verdict"]} {key} {rec["move_id"]} frames={rec["frames"]} '
              f'dur={rec["duration_s"]}s min_sep={rec["min_pelvis_sep_m"]}m '
              f'max_speed={rec["max_joint_speed_m_s"]}m/s checks={rec["checks"]}')
    (OUT / "queue53-quarantine.svg").write_text(quarantine_svg())
    queue53 = [{"slot": s, "verdict": "FAIL/QUARANTINE",
                "reason": "identity + frame data not in local partial copy; "
                          "GitHub read scope stopped on HTTP 429 (2026-12-22); "
                          "docs/dec21/queue53 not fetched",
                "frame_data": None} for s in QUEUE53_SLOTS]
    for q in queue53:
        print(f'FAIL/QUARANTINE {q["slot"]} (no frame data, identity unresolved)')
    sweep = {
        "lane": "lane1 visual proof sweep", "date": "2026-12-22",
        "source_head": "e87c7e1809258eea3a782b56bbd6ae98cc454fc6",
        "queue53": {"decoded": "53/53", "landed_guides": 24,
                    "pass_set": 21, "pair_pass": 12, "single_pass": 9,
                    "pair_fail_quarantined_dec21": 3,
                    "lane1_proven_with_frames": 0, "lane1_quarantined": 21,
                    "slots": queue53},
        "frame_backed_local": records,
        "denominators": {
            "queue53_pass_set_proven": "0/21",
            "local_frame_backed_proven": f'{sum(r["verdict"] == "PASS" for r in records)}/{len(records)}',
        },
        "github": "429 on docs/dec21/queue53/guides listing after 1 successful "
                  "directory read; GitHub scope stopped per lane instructions",
        "signature": "— Muse Cape (lane1/5 visual-proof+adapter)",
    }
    (OUT / "sweep.json").write_text(json.dumps(sweep, indent=2) + "\n")
    print("DENOMINATORS queue53 proven 0/21; local frame-backed "
          f'{sweep["denominators"]["local_frame_backed_proven"]}')
    return 1 if any(r["verdict"] != "PASS" for r in records) else 0


if __name__ == "__main__":
    sys.exit(main())
