#!/usr/bin/env python3
"""Flexible guide-JSON loader (sibling format TBD, Dec 21).

Canonical staged format (facing-rebuild-dec19/build_guides.py, arena
build_beats.py frames_to_array): a dict keyed by move key, each entry
  {name, frames: [{t, a: {joint: [x,y,z] x15}, d: {joint: [x,y,z]}}]}
written as .json or as JS `window.GUIDES...={...};`. t step 1/30 in the
rebuilt overlay (every 2nd 60 Hz frame); guides_source_all likewise 30 Hz.
Also accepted, so the sibling's exact envelope does not block rendering:
  {name/title, frames:[...]}            single entry
  [entry, entry, ...]                   list of entries
  {beats|entries|guides|moves: [...]}   wrapped list
  {a: [[[x,y,z]x15]...], d: [...], fps|hz}   raw arrays (also atk/def,
                                        attacker/defender, PA/PB keys)
  frames as [[ [x,y,z]x15, [x,y,z]x15 ], ...]  per-frame [a, d] arrays
Joint order is render_lib.JOINTS; dict frames are read by joint name.
Returns list of dicts: key, name, A (F,15,3), B or None, fps, times,
raw_between, source_behind, expected_frames, meta (untouched entry minus
frames). fps: explicit fps/hz field, else 1/median(t step), else 30.
"""
import json
import numpy as np
from render_lib import JOINTS

def _load_raw(path):
    txt = open(path).read().strip()
    if txt.startswith('window.') or (not txt.startswith(('{', '[')) and '=' in txt[:80]):
        txt = txt[txt.index('=') + 1:].rstrip().rstrip(';')
    return json.loads(txt)

def _actor_array(frames, who):
    if who not in frames[0]:
        return None
    first = frames[0][who]
    if isinstance(first, dict):
        return np.array([[fr[who][j] for j in JOINTS] for fr in frames], float)
    return np.array([fr[who] for fr in frames], float)  # (F,15,3) list

def _entry(key, e):
    if not isinstance(e, dict):
        raise ValueError(f'entry {key!r} is not an object')
    name = e.get('name') or e.get('title') or e.get('label') or str(key)
    times = None
    if 'frames' in e:
        frames = e['frames']
        if frames and isinstance(frames[0], (list, tuple)):  # [[a15,d15],...]
            A = np.array([f[0] for f in frames], float)
            B = np.array([f[1] for f in frames], float) if len(frames[0]) > 1 else None
        else:
            A = _actor_array(frames, 'a') if 'a' in frames[0] else _actor_array(frames, 'attacker')
            B = _actor_array(frames, 'd') if 'd' in frames[0] else _actor_array(frames, 'defender')
            if frames and 't' in frames[0]:
                times = [float(fr['t']) for fr in frames]
    else:
        def pick(*ks):
            for k in ks:
                if k in e:
                    return np.array(e[k], float)
            return None
        A = pick('a', 'atk', 'attacker', 'PA', 'poses_a')
        B = pick('d', 'def', 'defender', 'PB', 'poses_d')
        if A is None and 'poses' in e:
            A = np.array(e['poses'], float)
    if A is None:
        raise ValueError(f'entry {key!r} ({name}): no frames/a/attacker poses found; keys={sorted(e)}')
    fps = e.get('fps') or e.get('hz') or e.get('frame_rate')
    if not fps and times and len(times) > 1:
        dt = float(np.median(np.diff(times)))
        fps = 1.0 / dt if dt > 0 else 30.0
        for std in (24.0, 30.0, 60.0):  # t rounded to 4dp in staged guides
            if abs(fps - std) / std < 0.02: fps = std
    ff = e.get('facing_fix') or {}
    return dict(key=str(e.get('key') or e.get('move_id') or key), name=str(name),
                A=A, B=B, fps=float(fps or 30.0), times=times,
                raw_between=e.get('raw_between', e.get('raw_between_deg', ff.get('raw_between'))),
                source_behind=bool(e.get('source_behind')),
                expected_frames=e.get('expected_frames') or e.get('frames_expected'),
                sub=e.get('sub') or e.get('subtitle') or '',
                meta={k: v for k, v in e.items() if k not in ('frames', 'a', 'd')})

def load_guides(path):
    raw = _load_raw(path)
    if isinstance(raw, list):
        return [_entry(i, e) for i, e in enumerate(raw)]
    if isinstance(raw, dict):
        for wrap in ('beats', 'entries', 'guides', 'moves', 'items'):
            if isinstance(raw.get(wrap), list):
                return [_entry(i, e) for i, e in enumerate(raw[wrap])]
        if 'frames' in raw or any(k in raw for k in ('a', 'atk', 'attacker', 'PA', 'poses')):
            return [_entry(raw.get('key', 'guide'), raw)]
        return [_entry(k, v) for k, v in raw.items()]  # keyed guide dict
    raise ValueError(f'unrecognised guide JSON top level: {type(raw)}')
