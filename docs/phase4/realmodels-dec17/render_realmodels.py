#!/usr/bin/env python3
"""M-Endorphin REAL-MODELS proof renderer (Blender headless).

Same real-guide beats + physics formulas as playable3d/demo.html /
scripts/render_demo.py (Spear 4 motion 42596 x4 landings + Clothesline 14
motion 42556), but skinned onto the real Bannon-game models
(BANNON_rigged.glb / VIPER.glb, 58-bone Mixamo-named rigs) inside the real
2K26 arena GLB (arena2k26_lod.glb, kept visible) with a built ring.
Bone-aim method from bannon/endo-wave2/render_wave2.py, twist reference
changed to the body's own facing vector (stable, no world-up flips).
NO hand-tooled poses: every joint = real guide frame + labelled physics
offsets (spring-damper contact impulse, momentum carry/deflect, brace,
whiff), exactly as render_demo.py computes them.
Outputs frames-raw/f####.jpg + frames-raw/manifest.json (per-frame HUD).
"""
import bpy, json, math, os, sys, time
from mathutils import Vector, Matrix

ROOT = os.path.expanduser('~/workspace/m-endorphin-realmodels-dec17')
OUT = os.path.join(ROOT, 'frames-raw'); os.makedirs(OUT, exist_ok=True)
GUIDE_DIR = os.path.expanduser('~/workspace/m-endorphin-batch/playable3d')
ASSETS = os.path.expanduser('~/workspace/bannon/endo-wave2')
FLOOR = 1.0
FPS = int(os.environ.get('FPS','24'))
ENGINE = os.environ.get('ENGINE', 'EEVEE')
RESX, RESY = int(os.environ.get('RESX','768')), int(os.environ.get('RESY','432'))
JOINTS = ['pelvis','chest','head','shL','elL','haL','shR','elR','haR',
          'hipL','kneeL','footL','hipR','kneeR','footR']
SEGS = [('pelvis','chest',.17),('chest','head',.10),('shL','shR',.10),
        ('shL','elL',.065),('elL','haL',.055),('shR','elR',.065),
        ('elR','haR',.055),('hipL','kneeL',.10),('kneeL','footL',.08),
        ('hipR','kneeR',.10),('kneeR','footR',.08),('hipL','hipR',.12)]
STIFF = {'STIFF-DYNAMIC':(300,30),'MID-DYNAMIC':(110,17),
         'LOOSE-DYNAMIC':(42,9),'RAGDOLL-DYNAMIC':(16,5)}
clamp = lambda v,a,b: max(a, min(b, v))
lerp = lambda a,b,t: a+(b-a)*t
smooth = lambda t: (lambda u: u*u*(3-2*u))(clamp(t,0,1))
sub = lambda a,b: [a[i]-b[i] for i in range(3)]
vlen = lambda a: math.hypot(*a) or 1e-9

def load_guides():
    reg = {}
    for fn in ('guides.js','guides_wave1.js'):
        s = open(os.path.join(GUIDE_DIR, fn)).read()
        reg.update(json.loads(s[s.index('={')+1:s.rindex('}')+1]))
    return reg
REG = load_guides()

BEATS = [
 dict(key='clothesline_motion42556_64EC6B67', label='CLOTHESLINE',
   stiffA='STIFF-DYNAMIC', stiffD='LOOSE-DYNAMIC', speed=4.6, atkKg=98, defKg=88),
 dict(key='spear4', label='SPEAR RUN A — BASELINE',
   sub='98 kg into 88 kg · entry 5.1 m/s · head-on',
   stiffA='STIFF-DYNAMIC', stiffD='MID-DYNAMIC', speed=5.1, atkKg=98, defKg=88),
 dict(key='spear4', label='SPEAR RUN B — HEAVY + FAST, LOOSE RECEIVER',
   sub='140 kg into 65 kg · entry 7.5 m/s · 18 deg entry -> receiver carried + folded',
   stiffA='MID-DYNAMIC', stiffD='RAGDOLL-DYNAMIC', speed=7.5, atkKg=140, defKg=65, angleDeg=18),
 dict(key='spear4', label='SPEAR RUN C — BRACE: LIGHT + SLOW INTO HEAVY',
   sub='65 kg into 140 kg · entry 2.8 m/s · receiver braces stiff, attacker deflects + stumbles',
   stiffA='LOOSE-DYNAMIC', stiffD='STIFF-DYNAMIC', speed=2.8, atkKg=65, defKg=140, brace=.8),
 dict(key='spear4', label='SPEAR RUN D — WHIFF + STUMBLE + RECOVER',
   sub='defender stepped out (placement) · contact impulse = 0 · attacker stumbles through',
   stiffA='MID-DYNAMIC', stiffD='STIFF-DYNAMIC', speed=5.1, atkKg=98, defKg=88, whiff=1.05),
]
for b in BEATS:
    g = REG[b['key']]; b['g'] = g
    b['gt0'], b['gt1'] = 0, g['frames'][-1]['t']
    b['hold0'], b['hold1'] = .4, .6
    b['dur'] = b['hold0'] + (b['gt1']-b['gt0']) + b['hold1']
    b['mf'] = (b['atkKg']*b['speed'])/(98*5.1)*(88/b['defKg'])
    b['carry'] = max(-.55, min(1.35, (b['mf']-1)*.55))
    b['deflect'] = max(0, min(.6, (.62-b['mf'])*1.1))

def sample(g, t):
    fr = g['frames']
    if t <= fr[0]['t']: return fr[0]
    if t >= fr[-1]['t']: return fr[-1]
    i = 0
    while fr[i+1]['t'] < t: i += 1
    A, B = fr[i], fr[i+1]; u = (t-A['t'])/max(1e-6, B['t']-A['t'])
    o = {'a': {}, 'd': {}}
    for s in ('a','d'):
        for j in JOINTS:
            o[s][j] = [lerp(A[s][j][k], B[s][j][k], u) for k in range(3)]
    return o

def place(pose, origin, a):
    F = [math.cos(a), math.sin(a)]; L = [math.sin(a), -math.cos(a)]
    return {j: [origin[0]+F[0]*pose[j][0]-L[0]*pose[j][2], pose[j][1],
                origin[1]+F[1]*pose[j][0]-L[1]*pose[j][2]] for j in JOINTS}

class Phys:
    def __init__(self, name):
        self.name = name; self.k, self.c = STIFF[name]
        self.off = {j:[0,0,0] for j in JOINTS}
        self.vel = {j:[0,0,0] for j in JOINTS}
    def impulse(self, j, v):
        for i in range(3): self.vel[j][i] += v[i]
    def step(self, dt):
        for j in JOINTS:
            o, v = self.off[j], self.vel[j]
            for i in range(3):
                v[i] += (-self.k*o[i] - self.c*v[i] - (2.2 if i==1 else 0))*dt
                o[i] += v[i]*dt
            l = vlen(o)
            if l > .38:
                for i in range(3): o[i] *= .38/l
    def maxoff(self): return max(vlen(self.off[j]) for j in JOINTS)

def closest(p1,q1,p2,q2):
    d1, d2, r = sub(q1,p1), sub(q2,p2), sub(p1,p2)
    dot = lambda a,b: sum(a[i]*b[i] for i in range(3))
    a, e, f = dot(d1,d1), dot(d2,d2), dot(d2,r)
    if a <= 1e-9 and e <= 1e-9: s = t = 0
    elif a <= 1e-9: s, t = 0, clamp(f/e,0,1)
    else:
        c = dot(d1,r)
        if e <= 1e-9: t, s = 0, clamp(-c/a,0,1)
        else:
            b = dot(d1,d2); dn = a*e-b*b
            s = clamp((b*f-c*e)/dn,0,1) if dn > 1e-9 else 0
            t = (b*s+f)/e
            if t < 0: t, s = 0, clamp(-c/a,0,1)
            elif t > 1: t, s = 1, clamp((b-c)/a,0,1)
    return ([p1[i]+d1[i]*s for i in range(3)],
            [p2[i]+d2[i]*t for i in range(3)], s, t)

def contact(A, pa, B, pb, dt, massA, massB):
    J = 0
    for a1,a2,ra in SEGS:
        for b1,b2,rb in SEGS:
            c1,c2,u,v = closest(pa[a1],pa[a2],pb[b1],pb[b2])
            d = sub(c1,c2); dist = vlen(d); md = ra+rb
            if dist >= md or dist < 1e-6: continue
            pen = md-dist; n = [d[i]/dist for i in range(3)]
            jn = min(pen,.06)*260; wa, wb = 90/massA, 90/massB
            for j,w in ((a1,1-u),(a2,u)):
                A.impulse(j, [n[i]*jn*w*wa*dt*3 for i in range(3)])
            for j,w in ((b1,1-v),(b2,v)):
                B.impulse(j, [-n[i]*jn*w*wb*dt*3 for i in range(3)])
            J += jn*dt*3
    return J

def ground(body, pos):
    for j in JOINTS:
        if pos[j][1] < .07:
            body.off[j][1] += (.07-pos[j][1])*.8
            body.vel[j][0] *= .82; body.vel[j][2] *= .82
            if body.vel[j][1] < 0: body.vel[j][1] *= -.25

# ---------------- Blender scene ----------------
bpy.ops.wm.read_factory_settings(use_empty=True)
scene = bpy.context.scene
if ENGINE == 'EEVEE':
    scene.render.engine = 'BLENDER_EEVEE'
    scene.eevee.taa_render_samples = 16
    scene.eevee.use_shadows = True
else:
    scene.render.engine = 'CYCLES'
    scene.cycles.samples = int(os.environ.get('SAMPLES','4'))
    scene.cycles.use_denoising = os.environ.get('DENOISE','0')=='1'
    scene.cycles.device = 'CPU'
    scene.cycles.max_bounces = 0
    scene.cycles.use_adaptive_sampling = True
    scene.cycles.adaptive_threshold = 0.08
    scene.cycles.adaptive_min_samples = 1
    scene.cycles.diffuse_bounces = 0
    scene.cycles.glossy_bounces = 0
    scene.cycles.transparent_max_bounces = 1
    scene.render.use_persistent_data = True
    scene.cycles.use_light_tree = False
    scene.cycles.debug_use_spatial_splits = False
scene.render.resolution_x = RESX; scene.render.resolution_y = RESY
scene.render.film_transparent = False
scene.view_settings.view_transform = 'AgX'
scene.view_settings.look = 'AgX - Medium High Contrast'
world = bpy.data.worlds.new('W'); scene.world = world
world.use_nodes = True
world.node_tree.nodes['Background'].inputs[0].default_value = (0.03,0.04,0.08,1)
world.node_tree.nodes['Background'].inputs[1].default_value = 0.8

def mat(name, color, rough=0.85, emit=0.0):
    m = bpy.data.materials.new(name); m.use_nodes = True
    bs = m.node_tree.nodes['Principled BSDF']
    bs.inputs['Base Color'].default_value = (*color,1)
    bs.inputs['Roughness'].default_value = rough
    if emit:
        bs.inputs['Emission Color'].default_value = (*color,1)
        bs.inputs['Emission Strength'].default_value = emit
    return m

def box(name, loc, scale, material):
    bpy.ops.mesh.primitive_cube_add(location=loc); o = bpy.context.object
    o.name = name; o.dimensions = scale; o.data.materials.append(material)
    return o

def cyl(name, a, b, r, material):
    a, b = Vector(a), Vector(b); d = b-a
    bpy.ops.mesh.primitive_cylinder_add(radius=r, depth=d.length, location=(a+b)/2)
    o = bpy.context.object; o.name = name
    o.rotation_mode = 'QUATERNION'
    o.rotation_quaternion = Vector((0,0,1)).rotation_difference(d.normalized())
    o.data.materials.append(material); return o

# real 2K26 arena, visible throughout
_before=set(bpy.data.objects)
bpy.ops.import_scene.gltf(filepath=os.path.join(ASSETS,'arena2k26_lod.glb'))
for o in bpy.data.objects:
    if o not in _before:
        try: o.visible_shadow = False
        except Exception: pass
    if o not in _before and (o.name.startswith('hdr_') or 'Ceiling' in o.name or 'curtain_rope' in o.name or 'curtain_truss' in o.name):
        o.hide_render = True
if os.environ.get('HIDE_ARENA')=='1':
    for o in bpy.data.objects:
        if o not in _before: o.hide_render = True
# ring over arena floor (standard 6.1m ring, mat top z=FLOOR)
box('RingMat', (0,0,FLOOR-0.06), (6.4,6.4,0.12), mat('mat',(0.16,0.22,0.40),0.95))
box('RingApron', (0,0,FLOOR-0.55), (6.9,6.9,0.9), mat('apron',(0.04,0.05,0.14),0.9))
post_m = mat('post',(0.35,0.37,0.42),0.4)
pad_m = mat('pad',(0.55,0.04,0.04),0.8)
for sx in (-1,1):
    for sy in (-1,1):
        cyl('Post',(sx*3.05,sy*3.05,0),(sx*3.05,sy*3.05,FLOOR+1.55),0.055,post_m)
        box('Pad',(sx*2.98,sy*2.98,FLOOR+1.05),(0.22,0.22,1.15),pad_m)
rope_ms = [mat('ropeR',(0.7,0.05,0.05),0.7), mat('ropeW',(0.9,0.9,0.92),0.7),
           mat('ropeB',(0.05,0.15,0.7),0.7)]
for hi,h in enumerate((0.45,0.95,1.45)):
    for a,b in [((-3.05,-3.05),(3.05,-3.05)),((3.05,-3.05),(3.05,3.05)),
                ((3.05,3.05),(-3.05,3.05)),((-3.05,3.05),(-3.05,-3.05))]:
        _r = cyl('Rope',(a[0],a[1],FLOOR+h),(b[0],b[1],FLOOR+h),0.024,rope_ms[hi])
        if a[1] == b[1] == -3.05: _r.hide_render = True  # camera-side ropes hidden

def load_model(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    new = [o for o in bpy.data.objects if o not in before]
    arm = [o for o in new if o.type=='ARMATURE'][0]
    for o in new:
        if o.name.startswith('Icosphere'): o.hide_render = True
    return arm
armA = load_model(os.path.join(ASSETS,'BANNON_rigged.glb'))   # attacker
armB = load_model(os.path.join(ASSETS,'VIPER.glb'))           # defender

for loc, energy, size in [((0,-4,9),1400,6),((-7,3,7),700,5),((7,3,7),700,5),((0,6,8),600,6)]:
    ld = bpy.data.lights.new('L','AREA'); ld.energy = energy; ld.shape='DISK'; ld.size = size
    ld.use_shadow = (energy == 1400)
    lo = bpy.data.objects.new('L',ld); lo.location = loc
    lo.rotation_euler = (Vector((0,0,FLOOR+0.8))-Vector(loc)).to_track_quat('-Z','Y').to_euler()
    scene.collection.objects.link(lo)
cam_data = bpy.data.cameras.new('Cam'); cam = bpy.data.objects.new('Cam',cam_data)
scene.collection.objects.link(cam); scene.camera = cam; cam_data.lens = 46
def look(pos, tgt):
    cam.location = pos
    cam.rotation_euler = (Vector(tgt)-Vector(pos)).to_track_quat('-Z','Y').to_euler()

BONES = [('mixamorig:Hips','pelvis','chest'),('mixamorig:Spine','pelvis','chest'),
 ('mixamorig:Spine1','pelvis','chest'),('mixamorig:Spine2','pelvis','chest'),
 ('mixamorig:Neck','chest','head'),('mixamorig:Head','chest','head'),
 ('mixamorig:LeftShoulder','chest','shL'),('mixamorig:LeftArm','shL','elL'),
 ('mixamorig:LeftForeArm','elL','haL'),('mixamorig:LeftHand','haL',None),
 ('mixamorig:RightShoulder','chest','shR'),('mixamorig:RightArm','shR','elR'),
 ('mixamorig:RightForeArm','elR','haR'),('mixamorig:RightHand','haR',None),
 ('mixamorig:LeftUpLeg','hipL','kneeL'),('mixamorig:LeftLeg','kneeL','footL'),
 ('mixamorig:LeftFoot','footL',None),('mixamorig:LeftToeBase','footL',None),
 ('mixamorig:RightUpLeg','hipR','kneeR'),('mixamorig:RightLeg','kneeR','footR'),
 ('mixamorig:RightFoot','footR',None),('mixamorig:RightToeBase','footR',None)]
FRAC = {'mixamorig:Spine':0.15,'mixamorig:Spine1':0.45,'mixamorig:Spine2':0.75,
 'mixamorig:Neck':0.35,'mixamorig:LeftShoulder':0.45,'mixamorig:RightShoulder':0.45}
PREV = {'mixamorig:LeftHand':('elL','haL'),'mixamorig:RightHand':('elR','haR'),
 'mixamorig:LeftFoot':('kneeL','footL'),'mixamorig:RightFoot':('kneeR','footR'),
 'mixamorig:LeftToeBase':('kneeL','footL'),'mixamorig:RightToeBase':('kneeR','footR')}

def to_world(p):  # demo space (x fwd, y up, z lat) -> Blender (x, -z, FLOOR+y)
    return Vector((p[0], -p[2], FLOOR+p[1]))

def pose(arm, joints):
    # Minimal-twist bone aim: rotate each bone's REST orientation so its
    # Y axis points at the guide joint, head placed on the guide joint.
    # (Arbitrary twist references candy-wrapper the skin; rest-relative
    # rotation preserves the model's own skinning.)
    W = {k: to_world(v) for k,v in joints.items()}
    inv = arm.matrix_world.inverted()
    for name,src,dst in BONES:
        pb = arm.pose.bones.get(name)
        if not pb: continue
        head = W[src].copy()
        if name in FRAC: head = W[src].lerp(W[dst], FRAC[name])
        if dst: aim = W[dst]
        else:
            a,b = PREV[name]; aim = W[b]+(W[b]-W[a])
        head_l = inv @ head; aim_l = inv @ aim
        y = aim_l - head_l
        if y.length < 1e-6: y = Vector((0,1,0))
        y.normalize()
        rest = pb.bone.matrix_local
        rest_y = Vector((rest[0][1], rest[1][1], rest[2][1])).normalized()
        q = rest_y.rotation_difference(y)
        m = Matrix.Translation(head_l) @ q.to_matrix().to_4x4() @ \
            Matrix.Translation(-Vector(rest.translation)) @ rest
        # m now: rest orientation rotated about bone head, head at guide joint
        pb.matrix = m
    bpy.context.view_layer.update()

# ---------------- director (mirrors render_demo.py) ----------------
TEST = '--test' in sys.argv
TEST_SET = set(int(x) for x in os.environ.get('TEST_FRAMES','15,45,75,150,240,330,420,510').split(','))
manifest = []; audit = []
frame_i = 0; cam_mid = [0.0, 0.0]
t_start = time.time()
for bi, b in enumerate(BEATS):
    physA, physB = Phys(b['stiffA']), Phys(b['stiffD'])
    g = b['g']; f0 = sample(g, b['gt0'])
    yaw = math.radians(b.get('angleDeg',0))
    anchor = f0['d']['pelvis']
    mark = [.55, 0]
    F = [math.cos(yaw), math.sin(yaw)]; L = [math.sin(yaw), -math.cos(yaw)]
    origin = [mark[0]-(F[0]*anchor[0]-L[0]*anchor[2]),
              mark[1]-(F[1]*anchor[0]-L[1]*anchor[2])]
    contactJ = peakJ = 0.0; fired = False
    defStart = defEnd = atkEnd = None
    nframes = int(round(b['dur']*FPS))
    for fi in range(nframes):
        dt = 1/FPS; beatT = fi*dt
        playT = clamp(beatT-b['hold0'], 0, b['gt1']-b['gt0'])
        fr = sample(g, b['gt0']+playT)
        u = clamp(playT/max(.01, b['gt1']-b['gt0']), 0, 1)
        atk = place(fr['a'], origin, yaw); dfn = place(fr['d'], origin, yaw)
        cu = smooth((u-.18)/.55)
        if not b.get('whiff'):
            for j in JOINTS:
                dfn[j][0] += F[0]*b['carry']*cu; dfn[j][2] += F[1]*b['carry']*cu
        if b['deflect']:
            for j in JOINTS:
                atk[j][0] -= F[0]*b['deflect']*cu; atk[j][2] -= F[1]*b['deflect']*cu
        if b.get('brace'):
            bu = smooth((u-.15)/.3)*b['brace']
            start = place(f0['d'], origin, yaw)
            for j in JOINTS:
                for i in range(3): dfn[j][i] = lerp(dfn[j][i], start[j][i], bu)
        if b.get('whiff'):
            start = place(f0['d'], origin, yaw)
            lat = [-F[1], F[0]]
            for j in JOINTS:
                dfn[j] = [start[j][0]+lat[0]*b['whiff'], start[j][1],
                          start[j][2]+lat[1]*b['whiff']]
        if defStart is None: defStart = list(dfn['pelvis'])
        render = lambda core, phys: {j:[core[j][i]+phys.off[j][i] for i in range(3)] for j in JOINTS}
        # physics substeps <=1/60s: at render dt=1/16 the spring/contact
        # impulses tear skinned joints apart (eye-checked explosion);
        # demo.html integrates at display dt, substepping matches it.
        nsub = max(1, int(math.ceil(dt/(1/60)))); sdt = dt/nsub; J = 0
        for _ in range(nsub):
            rA, rB = render(atk, physA), render(dfn, physB)
            if beatT > b['hold0']:
                J += contact(physA, rA, physB, rB, sdt, b['atkKg'], b['defKg'])
            physA.step(sdt); physB.step(sdt)
            ground(physA, rA); ground(physB, rB)
        contactJ += J; peakJ = max(peakJ, J)
        if b.get('whiff') and u > .42 and not fired:
            fired = True
            for j in ('head','chest','shL','shR','haL','haR'):
                physA.impulse(j, [F[0]*1.15,-.35,F[1]*1.15])
            for j in ('footL','footR','kneeL','kneeR'):
                physA.impulse(j, [-F[0]*.5,0,-F[1]*.5])
        if b.get('brace') and u > .2 and not fired:
            fired = True
            for j in ('head','chest','shL','shR','haL','haR'):
                physA.impulse(j, [-F[0]*1.3,.3,-F[1]*1.3])
        rA, rB = render(atk, physA), render(dfn, physB)
        defEnd, atkEnd = list(rB['pelvis']), list(rA['pelvis'])
        pose(armA, rA); pose(armB, rB)
        mid = [(rA['pelvis'][0]+rB['pelvis'][0])/2, (rA['pelvis'][2]+rB['pelvis'][2])/2]
        cam_mid = [lerp(cam_mid[0],mid[0],dt*2.2), lerp(cam_mid[1],mid[1],dt*2.2)]
        # broadcast camera: side, slight angle, arena/stage behind (+Y)
        look((cam_mid[0]-0.9, -cam_mid[1]-5.6, FLOOR+2.3),
             (cam_mid[0]+0.15, -cam_mid[1], FLOOR+0.62))
        manifest.append(dict(frame=frame_i, beat=bi, label=b['label'],
            guide=g['name'], move_id=g['move_id'], sub=b.get('sub',''),
            stiffA=b['stiffA'], stiffD=b['stiffD'], speed=b['speed'],
            atkKg=b['atkKg'], defKg=b['defKg'], mf=round(b['mf'],2),
            carry=round(b['carry'],2), deflect=round(b['deflect'],2),
            contactJ=round(contactJ,1), peakJ=round(peakJ,2),
            offA=round(physA.maxoff()*100), offB=round(physB.maxoff()*100),
            u=round(u,3), fade=round(1-min(clamp(beatT/.18,0,1),
                                           clamp((b['dur']-beatT)/.18,0,1)),3)))
        audit.append(dict(frame=frame_i, beat=bi, u=round(u,3), J=round(J,3),
            atkPelvis=[round(x,3) for x in rA['pelvis']],
            defPelvis=[round(x,3) for x in rB['pelvis']],
            atkFootL=[round(x,3) for x in rA['footL']],
            atkFootR=[round(x,3) for x in rA['footR']],
            defFootL=[round(x,3) for x in rB['footL']],
            defFootR=[round(x,3) for x in rB['footR']]))
        path = os.path.join(OUT, 'f%04d.jpg' % frame_i)
        if TEST and frame_i not in TEST_SET:
            frame_i += 1; continue
        if not os.path.exists(path):
            scene.render.filepath = path
            scene.render.image_settings.file_format = 'JPEG'
            scene.render.image_settings.quality = 90
            bpy.ops.render.render(write_still=True)
        if frame_i % 30 == 0:
            print('RENDERED', frame_i, b['label'], 'elapsed', round(time.time()-t_start,1), flush=True)
        frame_i += 1
    print('BEAT DONE', bi, b['label'], 'contactJ', round(contactJ,1),
          'defDisp', round(math.hypot(defEnd[0]-defStart[0], defEnd[2]-defStart[2]),2),
          'defEndY', round(defEnd[1],2), 'atkEnd', [round(x,2) for x in atkEnd], flush=True)

json.dump(manifest, open(os.path.join(OUT,'manifest.json'),'w'), indent=1)
json.dump(audit, open(os.path.join(OUT,'audit.json'),'w'))
print('DONE frames', frame_i, 'dur', frame_i/FPS, 'engine', ENGINE,
      'elapsed', round(time.time()-t_start,1))
