import json,os,struct,glob,math
LANE=os.path.join(os.path.dirname(__file__),'..')
out=[]
for p in sorted(glob.glob(f'{LANE}/exports/*')):
    name=os.path.basename(p); data=open(p,'rb').read()
    if name.endswith('.bvh'):
        lines=data.decode().splitlines()
        joints=[l.split()[1] for l in lines if l.strip().startswith(('ROOT ','JOINT '))]
        mi=lines.index('MOTION'); frames=int(lines[mi+1].split(':')[1]); ft=float(lines[mi+2].split(':')[1])
        rows=[list(map(float,l.split())) for l in lines[mi+3:mi+3+frames]]
        out.append(dict(file=name,bytes=len(data),joints=len(joints),frames=frames,frame_time=ft,
          channels=len(rows[0]),all_finite=all(math.isfinite(v) for r in rows for v in r),
          root_start=[round(v,3) for v in rows[0][:3]],root_end=[round(v,3) for v in rows[-1][:3]],
          channels_moving=sum(1 for c in range(len(rows[0])) if max(r[c] for r in rows)-min(r[c] for r in rows)>1)))
    elif name.endswith('.glb'):
        magic,ver,length=struct.unpack('<III',data[:12])
        clen,ctype=struct.unpack('<II',data[12:20])
        gltf=json.loads(data[20:20+clen])
        out.append(dict(file=name,bytes=len(data),magic_ok=magic==0x46546C67,version=ver,
          length_matches=length==len(data),nodes=len(gltf.get('nodes',[])),
          meshes=len(gltf.get('meshes',[])),skins=[len(s['joints']) for s in gltf.get('skins',[])],
          animations=[dict(name=a.get('name'),channels=len(a['channels'])) for a in gltf.get('animations',[])]))
json.dump(out,open(f'{LANE}/proof/verify.json','w'),indent=1)
for o in out: print(o)
