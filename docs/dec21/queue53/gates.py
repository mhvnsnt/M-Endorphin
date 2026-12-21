#!/usr/bin/env python3
"""Consolidated pre-render gates for guide JSON (Dec 21 adapter).

Thresholds are copied from staged dec18/19 scripts (verbatim copies in
originals/); this module only re-implements their metric functions on
already-placed guide poses (F,15,3) so no exact-FK / audit843 / triage
dependency is needed. Sources:
  facing      m-endorphin-facing-gate-dec19/facing_gate.py check_beat
              + facing-rebuild-dec19/rebuild.py judge()/metrics()
  setup/contact m-endorphin-midair-setup-dec18/SETUP_GATE.md
              + setup-audit-dec18/classify_setup.py broken()/warn()
              + groundbranch-dec19/build_proof.py strict standing setup
  down-orbit  m-endorphin-pinorbit-dec18/gate.py metrics()/fails()
              (identical thresholds in fixbroken-dec19/fixlib.py down_*)
  evidence    fixbroken-dec19/fixlib.py evidence_metrics() (Dec 19, FAIL)
              vs tired-dec18/pair_gate.py pair_metrics() (stricter, WARN)
FPS adaptation: staged gates ran on 60 Hz exact poses; guide frames are
usually 30 Hz (build_guides.py samples every 2nd 60 Hz frame, t=i/60).
Frame-count thresholds are therefore scaled by fps/60 and speeds use the
guide fps. Every scaled value is reported in the result.
"""
import math
import numpy as np
from render_lib import JOINTS, JI

def _face(P, f=0):
    side = P[f, JI['hipL']] - P[f, JI['hipR']]
    up = P[f, JI['chest']] - P[f, JI['pelvis']]
    v = np.cross(side, up); v[1] = 0
    n = np.linalg.norm(v)
    return v / n if n > 1e-9 else np.zeros(3)

def _ang(a, b):
    na, nb = np.linalg.norm(a), np.linalg.norm(b)
    if not na or not nb:
        return None
    return float(np.degrees(np.arccos(np.clip(np.dot(a, b) / (na * nb), -1, 1))))

def _r(x, nd=3):
    return None if x is None else round(float(x), nd)

def _quality(P, fps):
    vel = np.linalg.norm(np.diff(P, axis=0), axis=2) * fps if len(P) > 1 else np.zeros((1, 15))
    back = min(5, len(P) - 1)  # staged: P[-1]-P[-6] over 5 frames @60Hz
    return dict(
        max_joint_speed=_r(vel.max(), 2), min_y=_r(P[..., 1].min()),
        pelvis_y_min=_r(P[:, 0, 1].min()),
        end_speed=_r(np.linalg.norm(P[-1, 0] - P[-1 - back, 0]) * fps / back, 2) if back else 0.0,
        pelvis_y0=_r(P[0, 0, 1]), pelvis_y_end=_r(P[-1, 0, 1]),
        head_y0=_r(P[0, JI['head'], 1]), head_y_end=_r(P[-1, JI['head'], 1]),
        foot_max_y=_r(max(P[:, JI['footL'], 1].max(), P[:, JI['footR'], 1].max())))

def gate_entry(A, B=None, fps=30.0, raw_between=None, source_behind=False,
               expected_frames=None, times=None, title=''):
    """Return dict(verdict, fails, warns, metrics...). Never raises on FAIL;
    the renderer decides to block (facing_gate.check_beat raises SystemExit
    in the staged original; same thresholds here)."""
    A = np.asarray(A, float)
    fails, warns = [], []
    # ---- full-segment / structural (adapter-added; no staged threshold) ----
    if A.ndim != 3 or A.shape[1:] != (15, 3) or len(A) < 2:
        fails.append(f'bad_attacker_shape_{A.shape}')
    if B is not None:
        B = np.asarray(B, float)
        if B.ndim != 3 or B.shape[1:] != (15, 3) or len(B) < 2:
            fails.append(f'bad_defender_shape_{B.shape}')
        elif len(B) != len(A):
            warns.append(f'frame_count_mismatch_a{len(A)}_d{len(B)}_truncated_to_min')
            n = min(len(A), len(B)); A, B = A[:n], B[:n]
    if not np.isfinite(A).all() or (B is not None and not np.isfinite(B).all()):
        fails.append('non_finite_joint')
    if expected_frames is not None and len(A) != int(expected_frames):
        fails.append(f'full_segment_frames_{len(A)}_expected_{expected_frames}')
    if times is not None and len(times) == len(A) and len(times) > 2:
        dt = np.diff(np.asarray(times, float))
        if (dt <= 0).any():
            fails.append('times_not_monotonic')
        elif dt.max() > 2.5 * np.median(dt):
            warns.append(f'time_gap_max_{dt.max():.3f}s_median_{np.median(dt):.3f}s')
    m = dict(title=title, frames=int(len(A)), fps=float(fps),
             duration_s=_r((len(A) - 1) / fps, 3),
             quality_a=_quality(A, fps),
             quality_d=_quality(B, fps) if B is not None else None)
    # ---- evidence / quality (fixlib Dec19 FAIL, pair_gate Dec18 WARN) ----
    qs = [m['quality_a']] + ([m['quality_d']] if B is not None else [])
    if max(q['max_joint_speed'] for q in qs) > 32: fails.append('joint_speed_gt32')
    elif max(q['max_joint_speed'] for q in qs) > 20: warns.append('joint_speed_gt20_pair_gate')
    if min(q['pelvis_y_min'] for q in qs) < -0.15 or min(q['min_y'] for q in qs) < -0.30:
        fails.append('below_floor')
    elif min(q['min_y'] for q in qs) < -0.10:
        warns.append('below_floor_pair_gate_min_y_lt-0.10')
    if max(q['end_speed'] for q in qs) > 3: fails.append('end_unsettled_gt3')
    if B is None:
        m.update(paired=False, verdict='FAIL' if fails else 'PASS',
                 fails=fails, warns=warns + ['single_actor_facing_contact_skipped'])
        return m
    # ---- paired metrics (rebuild.py metrics + pinorbit gate.py metrics) ----
    n = len(A)
    to = B[0, 0] - A[0, 0]; to[1] = 0
    sep0_xz = float(np.linalg.norm(to)); tou = to / sep0_xz if sep0_xz > 1e-9 else to
    fa, fd = _face(A), _face(B)
    face0 = [_ang(fa, tou), _ang(fd, -tou)]
    between = _ang(fa, fd)
    d = np.linalg.norm(A[:, :, None, :] - B[:, None, :, :], axis=3)
    cl = d.min(axis=(1, 2)); cf = int(np.argmin(cl))
    ii, jj = np.unravel_index(np.argmin(d[cf]), d[cf].shape)
    psep = np.linalg.norm(A[:, 0] - B[:, 0], axis=1)
    hsep = np.linalg.norm((A[:, 0] - B[:, 0])[:, [0, 2]], axis=1)
    rel = A[:, 0] - B[:, 0]
    ang = np.unwrap(np.arctan2(rel[:, 2], rel[:, 0]))
    up = np.where(B[:, 0, 1] > 0.6)[0]
    down = int(up[-1] + 1) if len(up) and up[-1] + 1 < n else 0
    if B[-1, 0, 1] >= 0.45: down = n - 1
    idx = np.arange(down, n); mask = hsep[idx] > 0.35
    an = np.unwrap(np.arctan2(rel[idx[mask], 2], rel[idx[mask], 0])) if mask.sum() > 1 else np.array([0.])
    lt010 = int((psep < 0.10).sum())
    lt010_thresh = max(1, int(round(12 * fps / 60.0)))  # 12f @60Hz scaled
    standing = sep0_xz >= 0.3 and min(A[0, 0, 1], B[0, 0, 1]) > 0.6
    # raw_between<=120 is file evidence of source side/behind (rebuild audit)
    behind = bool(source_behind or (raw_between is not None and raw_between <= 120))
    m.update(paired=True, sep0_xz=_r(sep0_xz), sep0=_r(np.linalg.norm(A[0, 0] - B[0, 0])),
             face0=[_r(face0[0], 1), _r(face0[1], 1)], between=_r(between, 1),
             raw_between=_r(raw_between, 1),
             between_dev=_r(abs(between - raw_between), 1) if (between is not None and raw_between is not None) else None,
             pelvis_y0=[_r(A[0, 0, 1], 2), _r(B[0, 0, 1], 2)], standing_start=bool(standing),
             source_behind_evidence=behind,
             contact_min=_r(cl.min()), contact_frame=cf,
             contact_pair=f"{JOINTS[ii]}->{JOINTS[jj]}", contact_median=_r(np.median(cl)),
             pelvis_sep_min=_r(psep.min()), frames_pelvis_lt010=lt010,
             frames_pelvis_lt010_thresh=lt010_thresh,
             frames_pelvis_lt018=int((psep < 0.18).sum()),
             sep_end=_r(psep[-1]), contact_down_med=_r(np.median(cl[down:])),
             orbit_all=_r(np.degrees(np.abs(np.diff(ang)).sum()), 1),
             orbit_down=_r(np.degrees(np.abs(np.diff(an)).sum()), 1), down_frame=int(down),
             both_down_end=bool(A[-1, 0, 1] < 0.45 and B[-1, 0, 1] < 0.45),
             strict_standing_setup_pass=bool(sep0_xz >= 0.3 and min(A[0, 0, 1], B[0, 0, 1]) > 0.6 and cl.min() < 0.35))
    # ---- facing (facing_gate.check_beat + rebuild.judge) ----
    if standing and not behind:
        if face0[0] is not None and face0[0] > 90: fails.append('facing_atk_away')
        if face0[1] is not None and face0[1] > 90: fails.append('facing_def_away')
    if raw_between is not None and raw_between > 120 and between is not None and between < 60:
        fails.append('between_facings_collapsed_lt60_vs_raw_gt120')
    if m['between_dev'] is not None and m['between_dev'] > 45:
        fails.append('facing_between_dev_gt45')
    # ---- setup / contact (SETUP_GATE 1-3, classify_setup.broken) ----
    if sep0_xz < 0.05: fails.append('coincident_start_sep0_lt005')
    if cl.min() > 0.35: fails.append('no_contact_gt035')
    if psep.min() < 0.10 and lt010 >= lt010_thresh: fails.append('pelvis_sustained_lt010')
    # ---- down-orbit (pinorbit gate.fails; class = both end down only) ----
    if m['both_down_end']:
        if A[0, 0, 1] > 0.6 and B[0, 0, 1] > 0.6 and m['sep0'] < 0.30: fails.append('overlap_start_sep0')
        if m['sep_end'] > 1.15: fails.append('down_apart_sep_end_gt1.15')
        if m['contact_down_med'] > 0.45: fails.append('no_down_contact_gt045')
        if m['orbit_down'] > 90 and (m['sep_end'] > 0.85 or m['contact_down_med'] > 0.30):
            fails.append('down_orbit_no_arrival')
        if m['sep0'] < 0.30 and m['orbit_all'] > 180 and A[0, 0, 1] > 0.6 and B[0, 0, 1] > 0.6:
            fails.append('overlap_orbit_gt180')
    # ---- warns (classify_setup.warn + pair_gate pelvis) ----
    if 0.05 <= sep0_xz < 0.30: warns.append('close_start_sep0_005_030')
    if psep.min() < 0.18 and 'pelvis_sustained_lt010' not in fails:
        warns.append('close_pelvis_brief_or_mild_lt018')
    if standing and face0[0] is not None and face0[1] is not None and face0[0] > 65 and face0[1] > 65:
        warns.append('face0_both_gt65')
    m.update(verdict='FAIL' if fails else 'PASS', fails=fails, warns=warns)
    return m
