#!/usr/bin/env python3
"""Queue53 contact proof sheet (lane B, 2026-12-22): the 12 pair
guides at their recomputed contact frame, real guide frames from
the FiveM adapter pack, side view (x fwd, y up). Attacker blue,
defender red. Writes proof/dec22-queue53-contact.{png,svg}.

-- Muse Cape (lane B queue53)
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
PACK = ROOT / "lanes/dec22-all-lanes/adapter-fivem"
guides = json.loads((PACK / "guides_proven.json").read_text())
results = {r["key"]: r for r in json.loads(
    (ROOT / "lanes/dec22-queue53/frame_proof_results.json")
    .read_text())["guides"]}
BONES = [("pelvis", "chest"), ("chest", "head"),
         ("chest", "shL"), ("shL", "elL"), ("elL", "haL"),
         ("chest", "shR"), ("shR", "elR"), ("elR", "haR"),
         ("pelvis", "hipL"), ("hipL", "kneeL"), ("kneeL", "footL"),
         ("pelvis", "hipR"), ("hipR", "kneeR"), ("kneeR", "footR")]
pairs = [(k, v) for k, v in guides.items()
         if v.get("queue53", {}).get("kind") == "pair"]
assert len(pairs) == 12
COLS, CW, CH = 3, 430, 330
W, H = COLS * CW, ((len(pairs) + COLS - 1) // COLS) * CH + 40


def panel(k, g):
    c = results[k]["contact"]
    fr = g["frames"][c["frame"]]
    pts = [fr[s][j] for s in "ad" for j in fr[s]]
    xs = [p[0] for p in pts] + [p[2] for p in pts]
    lo_x, hi_x = min(p[0] for p in pts), max(p[0] for p in pts)
    lo_y, hi_y = min(0.0, min(p[1] for p in pts)), max(p[1] for p in pts)
    scale = min((CW - 40) / max(0.5, hi_x - lo_x),
                (CH - 90) / max(0.5, hi_y - lo_y))

    def xy(p):
        return (20 + (p[0] - lo_x) * scale,
                CH - 50 - (p[1] - lo_y) * scale)
    label = (f"{k.split('_')[1]}_{g['suffix']} f{c['frame']} "
             f"t={c['t']}s contact {c['min_m']}m {c['pair']}")
    return fr, xy, label


# SVG
svg = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}">',
       f'<rect width="{W}" height="{H}" fill="#111"/>',
       f'<text x="10" y="24" fill="#eee" font-family="monospace" '
       f'font-size="16">queue53 contact proof - 12 pairs at contact '
       f'frame (a=blue d=red) - Muse Cape (lane B queue53)</text>']
for n, (k, g) in enumerate(pairs):
    ox, oy = (n % COLS) * CW, 40 + (n // COLS) * CH
    fr, xy, label = panel(k, g)
    svg.append(f'<g transform="translate({ox},{oy})">')
    svg.append(f'<rect width="{CW}" height="{CH}" fill="none" stroke="#444"/>')
    for s, col in (("a", "#4da3ff"), ("d", "#ff5a4d")):
        for j1, j2 in BONES:
            x1, y1 = xy(fr[s][j1]); x2, y2 = xy(fr[s][j2])
            svg.append(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" '
                       f'y2="{y2:.1f}" stroke="{col}" stroke-width="2"/>')
        for j, p in fr[s].items():
            x, y = xy(p)
            svg.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="2.5" fill="{col}"/>')
    svg.append(f'<text x="8" y="{CH - 12}" fill="#eee" '
               f'font-family="monospace" font-size="12">{label}</text></g>')
svg.append("</svg>")
(ROOT / "proof/dec22-queue53-contact.svg").write_text("\n".join(svg) + "\n")

# PNG (same geometry)
from PIL import Image, ImageDraw  # noqa: E402
img = Image.new("RGB", (W, H), (17, 17, 17))
dr = ImageDraw.Draw(img)
dr.text((10, 10), "queue53 contact proof - 12 pairs at contact frame "
        "(a=blue d=red) - Muse Cape (lane B queue53)", fill=(238, 238, 238))
for n, (k, g) in enumerate(pairs):
    ox, oy = (n % COLS) * CW, 40 + (n // COLS) * CH
    fr, xy, label = panel(k, g)
    dr.rectangle([ox, oy, ox + CW - 1, oy + CH - 1], outline=(68, 68, 68))
    for s, col in (("a", (77, 163, 255)), ("d", (255, 90, 77))):
        for j1, j2 in BONES:
            x1, y1 = xy(fr[s][j1]); x2, y2 = xy(fr[s][j2])
            dr.line([ox + x1, oy + y1, ox + x2, oy + y2], fill=col, width=2)
        for p in fr[s].values():
            x, y = xy(p)
            dr.ellipse([ox + x - 2, oy + y - 2, ox + x + 2, oy + y + 2],
                       fill=col)
    dr.text((ox + 8, oy + CH - 22), label, fill=(238, 238, 238))
img.save(ROOT / "proof/dec22-queue53-contact.png")
print(f"wrote proof/dec22-queue53-contact.{{png,svg}} {W}x{H}, 12 panels")
