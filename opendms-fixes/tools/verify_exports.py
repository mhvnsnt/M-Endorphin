#!/usr/bin/env python3
"""Independent parse-verify of OpenDMS BVH + GLB exports. No OpenDMS code used."""
import json, math, struct, sys
from pathlib import Path

def verify_bvh(path):
    text = Path(path).read_text(errors='strict')
    lines = [l.strip() for l in text.splitlines() if l.strip()]
    joints, channels, stack = [], [], []
    motion_idx = None
    for i, l in enumerate(lines):
        if l.startswith('ROOT ') or l.startswith('JOINT '):
            name = l.split(None, 1)[1]
            joints.append(name); stack.append(name)
        elif l.startswith('End Site'):
            joints.append(stack[-1] + '_EndSite' if stack else 'EndSite')
        elif l.startswith('CHANNELS'):
            parts = l.split()
            channels.append((stack[-1] if stack else '?', int(parts[1]), parts[2:]))
        elif l == '}':
            if stack: stack.pop()
        elif l == 'MOTION':
            motion_idx = i; break
    assert motion_idx is not None, 'no MOTION section'
    frames = frame_time = None; data_start = None
    for i in range(motion_idx + 1, len(lines)):
        if lines[i].startswith('Frames:'): frames = int(lines[i].split(':')[1])
        elif lines[i].startswith('Frame Time:'): frame_time = float(lines[i].split(':')[1]); data_start = i + 1; break
    total_channels = sum(c[1] for c in channels)
    rows = []
    for l in lines[data_start:]:
        vals = [float(v) for v in l.split()]
        if vals: rows.append(vals)
    assert frames is not None and frame_time, 'missing Frames/Frame Time'
    assert len(rows) == frames, f'row count {len(rows)} != Frames {frames}'
    assert all(len(r) == total_channels for r in rows), \
        f'channel mismatch: expected {total_channels}, got {sorted(set(len(r) for r in rows))}'
    assert all(math.isfinite(v) for r in rows for v in r), 'non-finite motion values'
    # root position trajectory (first 3 channels assumed X/Y/Z position)
    root = [(r[0], r[1], r[2]) for r in rows]
    def rng(idx): 
        col = [r[idx] for r in rows]; return [round(min(col),3), round(max(col),3)]
    # per-channel motion range summary: how many channels actually move >1 unit/deg
    moving = sum(1 for c in range(total_channels) if max(r[c] for r in rows) - min(r[c] for r in rows) > 1.0)
    return {
        'file': str(path), 'bytes': Path(path).stat().st_size,
        'joints_incl_endsites': len(joints), 'joint_names': joints,
        'channel_groups': len(channels), 'total_channels': total_channels,
        'frames': frames, 'frame_time_s': frame_time,
        'fps': round(1/frame_time, 3), 'duration_s': round((frames-1)*frame_time, 3),
        'root_x_range': rng(0), 'root_y_range': rng(1), 'root_z_range': rng(2),
        'root_start': [round(v,3) for v in root[0]], 'root_end': [round(v,3) for v in root[-1]],
        'channels_moving_gt1': f'{moving}/{total_channels}',
        'all_finite': True,
    }

def verify_glb(path):
    data = Path(path).read_bytes()
    assert len(data) >= 20, 'too small'
    magic, version, length = struct.unpack('<III', data[:12])
    assert magic == 0x46546C67, f'bad magic {magic:#x}'
    assert length == len(data), f'header length {length} != file {len(data)}'
    off, chunks, gltf = 12, [], None
    while off < len(data):
        clen, ctype = struct.unpack('<II', data[off:off+8]); off += 8
        payload = data[off:off+clen]; off += clen
        chunks.append({'type': {0x4E4F534A:'JSON',0x004E4942:'BIN'}.get(ctype, hex(ctype)), 'bytes': clen})
        if ctype == 0x4E4F534A: gltf = json.loads(payload)
    assert gltf is not None, 'no JSON chunk'
    accessors = gltf.get('accessors', [])
    anims = []
    for a in gltf.get('animations', []):
        times = []
        for s in a.get('samplers', []):
            acc = accessors[s['input']]
            if 'max' in acc: times.append(acc['max'][0])
        paths = {}
        for ch in a.get('channels', []):
            p = ch['target']['path']; paths[p] = paths.get(p, 0) + 1
        anims.append({'name': a.get('name'), 'channels': len(a.get('channels', [])),
                      'samplers': len(a.get('samplers', [])), 'paths': paths,
                      'duration_s': round(max(times), 3) if times else None})
    skins = [{'name': s.get('name'), 'joints': len(s.get('joints', []))} for s in gltf.get('skins', [])]
    nodes = gltf.get('nodes', [])
    return {
        'file': str(path), 'bytes': len(data), 'version': version,
        'chunks': chunks, 'asset': gltf.get('asset'),
        'scenes': len(gltf.get('scenes', [])), 'nodes': len(nodes),
        'node_names_sample': [n.get('name') for n in nodes[:40]],
        'meshes': len(gltf.get('meshes', [])), 'skins': skins,
        'accessors': len(accessors), 'bufferViews': len(gltf.get('bufferViews', [])),
        'animations': anims,
    }

if __name__ == '__main__':
    out = []
    for p in sys.argv[1:]:
        out.append(verify_bvh(p) if p.lower().endswith('.bvh') else verify_glb(p))
    print(json.dumps(out, indent=1))
