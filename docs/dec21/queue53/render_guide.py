#!/usr/bin/env python3
"""Render guide JSON with the upgraded procedural body, gates first.

Renderer: bodyupgrade-dec18 render_lib2.draw_body2 (muscle-belly tapered
segments, same 15 joints / orange attacker / blue defender identity) on
tired-dec18 render_lib Cam/draw_ring/bg. Reel shape follows
facing-rebuild-dec19/render_reel.py beat(): 1280x720, camera base dist 3.3
following pelvis midpoint (0.35 frame0 + 0.65 current) in XZ and, since
the Dec21 queue53 framing fix, in height too: target_y is the smoothed
(21f centred) pelvis-midpoint height floored at the original 0.82m, and
dist adapts upward (31f max-dilate + 31f smooth, so it zooms out before
a peak and back in after) only as far as needed to keep every joint
(+0.16m body radius) below the 118px header and above the bottom edge
(y 126..712, x 20..1260). Header band,
hold first/last frame, step guide frames to 30 fps output, contact sheet.
Unlike every staged reel (which used old draw_body; extremes-dec18 even
imported draw_body2 but never called it), this calls draw_body2.

Usage:
  render_guide.py GUIDE.json [--key KEY | --all] [--check-only]
                  [--allow-fail] [--out DIR] [--dist 3.3]
                  [--hold0 15] [--hold1 20] [--fps-out 30]
Gate FAIL blocks rendering (exit 2, gate_report.json still written)
unless --allow-fail, which labels the header GATE FAIL. --check-only
writes gate_report.json and renders nothing.
Output (default ./out/<key>/): frames/f%05d.jpg, contact-sheet.jpg,
< key >.mp4 (ffmpeg libx264), gate_report.json in --out root.
"""
import argparse, json, math, os, shutil, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from PIL import Image, ImageDraw
from render_lib import Cam, bg, draw_ring, font, SKIN_A, TRUNK_A, SKIN_B, TRUNK_B
from render_lib2 import draw_body2
from guide_io import load_guides
from gates import gate_entry

HERE = os.path.dirname(os.path.abspath(__file__))
BG = bg()

def _smooth(x, win):
    x = np.asarray(x, float)
    if len(x) < 3:
        return x.copy()
    win = min(win, len(x) if len(x) % 2 else len(x) - 1)
    pad = win // 2
    return np.convolve(np.pad(x, pad, mode='edge'), np.ones(win) / win,
                       mode='valid')

def _dilate_max(x, win):
    x = np.asarray(x, float)
    if len(x) < 3:
        return x.copy()
    win = min(win, len(x) if len(x) % 2 else len(x) - 1)
    pad = win // 2
    return np.lib.stride_tricks.sliding_window_view(
        np.pad(x, pad, mode='edge'), win).max(axis=1)

def camera_track(A, B, base_dist=3.3):
    """Per-guide-frame (mid_xz, target_y, dist, bbox) camera track.

    XZ follow is the original 0.35 frame0 + 0.65 current pelvis median.
    target_y follows the pelvis midpoint height (mean of both pelvises,
    single actor: its own), floored at the original fixed 0.82m so
    ground/down sections keep the old framing, smoothed with a 21-frame
    centred window (no phase lag at a lift/top-rope peak). dist starts
    at base_dist and rises in 0.05m steps to the smallest distance that
    keeps all joints, expanded by a 0.16m body radius, inside
    x 20..1260 / y 126..712 (below the 118px header, above the bottom);
    that requirement is max-dilated 31f then smoothed 31f so the zoom
    is gradual and already in place before the peak frame. bbox is the
    worst (min_x, min_y, max_x, max_y) over the segment at the final
    track, for the render report / framing gate.
    """
    bodies = [A] + ([B] if B is not None else [])
    n = len(A)
    mid0 = np.median(np.concatenate([P[:1, 0, [0, 2]] for P in bodies]),
                     axis=0)
    med = np.median(np.stack([P[:, 0, [0, 2]] for P in bodies]), axis=0)
    mids = mid0 * 0.35 + med * 0.65
    pelvis_y = np.mean([P[:, 0, 1] for P in bodies], axis=0)
    target_y = _smooth(np.maximum(0.82, pelvis_y), 21)
    pts = np.concatenate(bodies, axis=1)  # (n, 15 or 30, 3)

    def bbox(sf, dist):
        cam = Cam([mids[sf][0], mids[sf][1]], 1280, 720, dist=dist,
                  target_y=float(target_y[sf]))
        pr = [cam.proj(p) for p in pts[sf]]
        return (min(p[0] - 0.16 * p[3] for p in pr),
                min(p[1] - 0.16 * p[3] for p in pr),
                max(p[0] + 0.16 * p[3] for p in pr),
                max(p[1] + 0.16 * p[3] for p in pr))

    req = np.full(n, float(base_dist))
    for sf in range(n):
        d = float(base_dist)
        while d < 7.0:
            x0, y0, x1, y1 = bbox(sf, d)
            if x0 >= 20 and y0 >= 126 and x1 <= 1260 and y1 <= 712:
                break
            d = round(d + 0.05, 2)
        req[sf] = d
    dist = np.maximum(_smooth(_dilate_max(req, 31), 31), base_dist)
    worst = [1e9, 1e9, -1e9, -1e9]
    for sf in range(n):
        bb = bbox(sf, float(dist[sf]))
        worst = [min(worst[0], bb[0]), min(worst[1], bb[1]),
                 max(worst[2], bb[2]), max(worst[3], bb[3])]
    return mids, target_y, dist, [round(float(v), 1) for v in worst]

def render_entry(e, gate, outdir, dist=3.3, hold0=15, hold1=20, fps_out=30):
    A, B = e['A'], e['B']
    n = len(A)
    step = max(1, int(round(e['fps'] / fps_out)))  # 60Hz guide -> step 2
    fr_dir = os.path.join(outdir, 'frames')
    shutil.rmtree(fr_dir, ignore_errors=True); os.makedirs(fr_dir)
    mids, target_y, dists, cam_bbox = camera_track(A, B, dist)
    total = hold0 + int(math.ceil(n / step)) + hold1
    verdict = gate['verdict']
    line2 = e['sub'] or (f"gate {verdict} · sep0 {gate.get('sep0_xz')}m · "
                         f"face0 {gate.get('face0')} · contact {gate.get('contact_min')}m "
                         f"{gate.get('contact_pair') or ''} · {n}f @{e['fps']:g}Hz full segment")
    if verdict == 'FAIL':
        line2 = 'GATE FAIL ' + ','.join(gate['fails']) + ' · ' + line2
    thumbs = []
    for i in range(total):
        sf = min(n - 1, max(0, (i - hold0) * step))  # covers frame 0..last
        mid = mids[sf]
        img = BG.copy(); dr = ImageDraw.Draw(img)
        cam = Cam([mid[0], mid[1]], 1280, 720, dist=float(dists[sf]),
                  target_y=float(target_y[sf])); draw_ring(dr, cam)
        if B is not None:
            draw_body2(dr, cam, B[sf], SKIN_B, TRUNK_B)
        draw_body2(dr, cam, A[sf], SKIN_A, TRUNK_A)
        dr.rectangle([0, 0, 1280, 118], fill=(8, 12, 24))
        dr.text((24, 8), e['name'][:78], font=font(25), fill=(255, 209, 102))
        dr.text((24, 44), str(line2)[:118], font=font(16), fill=(232, 238, 255))
        dr.text((24, 72), f"{e['key']} · frame {sf}/{n - 1}", font=font(14), fill=(160, 175, 205))
        img.save(f'{fr_dir}/f{i:05d}.jpg', quality=88)
        if i in (hold0, hold0 + total // 4, hold0 + total // 2, hold0 + 3 * total // 4, total - 1):
            thumbs.append(img.resize((256, 144)))
    sheet = Image.new('RGB', (1280, 169), (10, 10, 20)); sd = ImageDraw.Draw(sheet)
    sd.text((8, 3), e['name'][:115], font=font(15), fill=(255, 220, 120))
    for j, t in enumerate(thumbs):
        sheet.paste(t, (j * 256, 24))
    sheet.save(os.path.join(outdir, 'contact-sheet.jpg'), quality=88)
    mp4 = os.path.join(outdir, e['key'].replace('/', '_') + '.mp4')
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(fps_out),
                    '-i', f'{fr_dir}/f%05d.jpg', '-c:v', 'libx264', '-pix_fmt', 'yuv420p',
                    '-crf', '18', mp4], check=True)
    return dict(frames_rendered=total, step=step, mp4=mp4,
                contact_sheet=os.path.join(outdir, 'contact-sheet.jpg'),
                camera=dict(target_y_min=round(float(target_y.min()), 3),
                            target_y_max=round(float(target_y.max()), 3),
                            dist_min=round(float(dists.min()), 3),
                            dist_max=round(float(dists.max()), 3),
                            dist_mean=round(float(dists.mean()), 3),
                            joint_bbox_worst=cam_bbox))

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('guide')
    ap.add_argument('--key'); ap.add_argument('--all', action='store_true')
    ap.add_argument('--check-only', action='store_true')
    ap.add_argument('--allow-fail', action='store_true')
    ap.add_argument('--out', default=os.path.join(HERE, 'out'))
    ap.add_argument('--dist', type=float, default=3.3)
    ap.add_argument('--hold0', type=int, default=15)
    ap.add_argument('--hold1', type=int, default=20)
    ap.add_argument('--fps-out', type=int, default=30)
    a = ap.parse_args()
    entries = load_guides(a.guide)
    if a.key:
        entries = [e for e in entries if e['key'] == a.key or e['name'] == a.key]
        if not entries:
            sys.exit(f'key {a.key!r} not found')
    elif not a.all and len(entries) > 1:
        print(f'{len(entries)} entries in guide; rendering first only '
              f'({entries[0]["key"]}). Use --all or --key.')
        entries = entries[:1]
    os.makedirs(a.out, exist_ok=True)
    report, blocked = [], []
    for e in entries:
        gate = gate_entry(e['A'], e['B'], fps=e['fps'], raw_between=e['raw_between'],
                          source_behind=e['source_behind'],
                          expected_frames=e['expected_frames'], times=e['times'],
                          title=e['name'])
        rec = dict(key=e['key'], name=e['name'], gate=gate)
        print('GATE', gate['verdict'], e['key'], e['name'],
              'face0', gate.get('face0'), 'contact', gate.get('contact_min'),
              gate['fails'] or '', gate['warns'] or '')
        if gate['verdict'] == 'FAIL' and not a.allow_fail:
            blocked.append(e['key'])
        elif not a.check_only:
            rec['render'] = render_entry(e, gate, os.path.join(a.out, e['key'].replace('/', '_')),
                                         a.dist, a.hold0, a.hold1, a.fps_out)
            print(' rendered', rec['render']['mp4'], rec['render']['frames_rendered'], 'frames')
        report.append(rec)
    with open(os.path.join(a.out, 'gate_report.json'), 'w') as fh:
        json.dump(report, fh, indent=1)
    if blocked:
        sys.exit(f'GATE FAIL — render blocked: {blocked} (see {a.out}/gate_report.json)')

if __name__ == '__main__':
    main()
