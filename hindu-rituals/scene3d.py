"""3D shots rendered with Blender (pip package `bpy`).
python scene3d.py <shot> <outdir> <frames> [start step] [--still F]"""
import bpy, math, random, sys, os
from mathutils import Vector, noise
FPS = 24
R = random.Random(7)
D, O = bpy.data, bpy.ops

def reset():
    O.wm.read_factory_settings(use_empty=True)
    s = bpy.context.scene; s.render.engine = 'CYCLES'; c = s.cycles
    c.device = 'CPU'; c.samples = int(os.environ.get('SAMPLES', 28)); c.use_adaptive_sampling = True; c.adaptive_threshold = .04
    c.use_denoising = True; c.denoiser = 'OPENIMAGEDENOISE'; c.max_bounces = 5; c.diffuse_bounces = 2; c.glossy_bounces = 3
    c.transmission_bounces = 4; c.transparent_max_bounces = 10; c.caustics_reflective = c.caustics_refractive = False; c.sample_clamp_indirect = 4
    r = s.render; r.resolution_x, r.resolution_y, r.fps, r.use_persistent_data = 720, 1280, FPS, True; r.resolution_percentage = int(os.environ.get('PCT', 100))
    if os.environ.get('THREADS'): r.threads_mode = 'FIXED'; r.threads = int(os.environ['THREADS'])
    r.image_settings.file_format = 'JPEG'; r.image_settings.quality = 96
    s.view_settings.view_transform = 'Khronos PBR Neutral'; s.view_settings.exposure = .35
    s.world = D.worlds.new('w'); s.world.use_nodes = True
    return s
def world(col, k): n = bpy.context.scene.world.node_tree.nodes['Background']; n.inputs[0].default_value = (*col, 1); n.inputs[1].default_value = k

def mat(name, col, rough=.5, metal=0, bump=0, scale=8, var=0, **kw):
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; b = t.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal
    for k, v in kw.items(): b.inputs[k.replace('_', ' ')].default_value = v
    if bump or var:
        co = t.nodes.new('ShaderNodeTexCoord'); n = t.nodes.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = 7
        t.links.new(co.outputs['Object'], n.inputs['Vector'])
        if bump:
            u = t.nodes.new('ShaderNodeBump'); u.inputs['Strength'].default_value = bump; u.inputs['Distance'].default_value = .03
            t.links.new(n.outputs[0], u.inputs['Height']); t.links.new(u.outputs[0], b.inputs['Normal'])
        if var:
            q = t.nodes.new('ShaderNodeValToRGB'); q.color_ramp.elements[0].position = .3; q.color_ramp.elements[1].position = .7
            q.color_ramp.elements[0].color = (*[c * (1 - var) for c in col], 1); q.color_ramp.elements[1].color = (*[min(1, c * (1 + var)) for c in col], 1)
            t.links.new(n.outputs[0], q.inputs[0]); t.links.new(q.outputs[0], b.inputs['Base Color'])
    return m
def flame_mat():
    m = D.materials.new('flame'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new
    out = N('ShaderNodeOutputMaterial'); mix = N('ShaderNodeMixShader'); tr = N('ShaderNodeBsdfTransparent'); em = N('ShaderNodeEmission')
    co = N('ShaderNodeTexCoord'); se = N('ShaderNodeSeparateXYZ'); ra = N('ShaderNodeValToRGB'); lw = N('ShaderNodeLayerWeight'); pw = N('ShaderNodeMath')
    L(co.outputs['Generated'], se.inputs[0]); L(se.outputs['Z'], ra.inputs[0]); L(ra.outputs[0], em.inputs[0]); em.inputs[1].default_value = 1.25
    e = ra.color_ramp.elements; e[0].color = (.12, .2, 1, 1); e[1].color = (1, .1, .01, 1)
    for p, c in ((.12, (1, .16, .008, 1)), (.36, (1, .42, .035, 1)), (.75, (1, .13, .004, 1))): e.new(p).color = c
    lw.inputs[0].default_value = .35; pw.operation = 'POWER'; pw.inputs[1].default_value = 1.5
    inv = N('ShaderNodeMath'); inv.operation = 'SUBTRACT'; inv.inputs[0].default_value = 1
    L(lw.outputs['Facing'], inv.inputs[1]); L(inv.outputs[0], pw.inputs[0]); L(pw.outputs[0], mix.inputs[0])
    L(tr.outputs[0], mix.inputs[1]); L(em.outputs[0], mix.inputs[2]); L(mix.outputs[0], out.inputs[0]); return m

def add(ob, m=None, smooth=True):
    if m: ob.data.materials.clear(); ob.data.materials.append(m)
    if smooth and ob.type == 'MESH':
        for p in ob.data.polygons: p.use_smooth = True
    return ob
def cur(): return bpy.context.object
def bevel(ob, w, n=3): b = ob.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = n; return ob
def box(loc, dim, m, bv=.01):
    O.mesh.primitive_cube_add(size=1, location=loc); o = cur(); o.scale = dim; O.object.transform_apply(location=False, rotation=False); return bevel(add(o, m, False), bv)
def ball(loc, r, m, sc=(1, 1, 1), seg=32):
    O.mesh.primitive_uv_sphere_add(segments=seg, ring_count=seg // 2, radius=r, location=loc); o = cur(); o.scale = sc; return add(o, m)
def lathe(prof, loc, m, seg=64, sub=1):
    v, f = [], []; n = len(prof)
    for i in range(seg):
        a = i * math.tau / seg; v += [(r * math.cos(a), r * math.sin(a), z) for r, z in prof]
    for i in range(seg):
        for j in range(n - 1): a, b = i * n + j, ((i + 1) % seg) * n + j; f.append((a, b, b + 1, a + 1))
    me = D.meshes.new('l'); me.from_pydata(v, [], f); me.update(); o = D.objects.new('l', me); bpy.context.collection.objects.link(o); o.location = loc
    if sub: s = o.modifiers.new('s', 'SUBSURF'); s.levels = s.render_levels = sub
    return add(o, m)
def tube(pts, r, m):
    c = D.curves.new('t', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = r; c.bevel_resolution = 4; s = c.splines.new('NURBS'); s.points.add(len(pts) - 1)
    for p, q in zip(s.points, pts): p.co = (*q, 1)
    s.use_endpoint_u = True; o = D.objects.new('t', c); bpy.context.collection.objects.link(o); c.materials.append(m); return o
def light(kind, loc, e, col, size=1, target=None):
    l = D.lights.new('L', kind); l.energy = e; l.color = col; o = D.objects.new('L', l); bpy.context.collection.objects.link(o); o.location = loc
    if kind == 'AREA': l.size = size
    else: l.shadow_soft_size = size
    if target: o.rotation_euler = (Vector(target) - Vector(loc)).to_track_quat('-Z', 'Y').to_euler()
    return o
def join_mesh(objs):
    O.object.select_all(action='DESELECT')
    for o in objs: o.select_set(True)
    bpy.context.view_layer.objects.active = objs[0]; O.object.join(); return cur()

FLOWER = {}
def flower(loc, r, m, parent=None):
    """Marigold: layered ruffled petals; mesh shared between copies."""
    if m.name not in FLOWER:
        v, f = [], []
        for k in range(9):
            t = k / 8; n = 22 - k * 2; rad = 1 - t * .85; z = .15 + .55 * t
            for i in range(n):
                a = i * math.tau / n + k * .7; w = .22; j = R.uniform(-.06, .06)
                p = lambda rr, da, zz: v.append((rr * math.cos(a + da), rr * math.sin(a + da), zz)) or len(v) - 1
                b = [p(rad * .35, -w * .6, z - .1), p(rad * .35, w * .6, z - .1), p(rad * .85, w, z + .12 + j), p(rad, w * .5, z + .02 + j), p(rad * .97, 0, z + .13 + j), p(rad, -w * .5, z + .02 + j), p(rad * .85, -w, z + .12 + j)]
                f.append(b)
        me = D.meshes.new('fl'); me.from_pydata(v, [], f); me.materials.append(m); FLOWER[m.name] = me
    o = D.objects.new('fl', FLOWER[m.name]); bpy.context.collection.objects.link(o); o.location = loc; o.scale = (r,) * 3; o.rotation_euler = (R.uniform(-.25, .25), R.uniform(-.25, .25), R.uniform(0, 6)); o.parent = parent; return o

class Flame:
    def __init__(s, loc, size, m, watt, parent=None, seed=0):
        s.size, s.seed, s.watt = size, seed, watt; s.o = lathe([(0, 0), (.13, .03), (.21, .16), (.22, .32), (.16, .55), (.08, .8), (.03, .97), (0, 1.06)], loc, m, 28, 1)
        s.o.visible_shadow = False; s.base = [v.co.copy() for v in s.o.data.vertices]; s.o.parent = parent
        s.l = light('POINT', (loc[0], loc[1], loc[2] + size * .5), watt, (1, .5, .17), size * .25); s.l.parent = parent
    def at(s, t, k=1):
        k = max(k, .001); f = 1 + .13 * noise.noise((t * 3.1, s.seed, 0)); s.o.scale = (s.size * k,) * 2 + (s.size * k * f,); s.l.data.energy = s.watt * k * (1 + .35 * noise.noise((t * 5, s.seed, 4)))
        for v, b in zip(s.o.data.vertices, s.base):
            q = b.z ** 1.6; v.co = (b.x + q * .28 * noise.noise((s.seed, b.z * 1.6 - t * 3.2, t)), b.y + q * .28 * noise.noise((s.seed + 9, b.z * 1.6 - t * 3.2, t)), b.z)
        s.o.data.update()

class Mats: pass
def mats():
    M = Mats(); M.brass = mat('brass', (.83, .5, .13), .2, 1, bump=.06, scale=30); M.stone = mat('stone', (.2, .125, .085), .8, 0, bump=.7, scale=5, var=.45)
    M.floor = mat('floor', (.12, .075, .055), .28, 0, bump=.2, scale=6, var=.4); M.black = mat('black', (.018, .018, .024), .16, 0, bump=.05, scale=20, Coat_Weight=.6)
    M.ash = mat('ash', (.86, .83, .77), .9); M.red = mat('red', (.65, .015, .02), .7); M.orange = mat('orange', (1, .24, .01), .6, Subsurface_Weight=.15); M.yellow = mat('yellow', (1, .55, .02), .6, Subsurface_Weight=.15)
    M.camphor = mat('camphor', (.93, .95, 1), .25, 0, bump=.25, scale=14, Subsurface_Weight=.8, Subsurface_Scale=.05, Coat_Weight=.3); M.leaf = mat('leaf', (.05, .22, .03), .5); M.flame = flame_mat(); return M

def cube_mesh(m, s):
    O.mesh.primitive_cube_add(size=s); o = cur(); O.object.mode_set(mode='EDIT'); O.mesh.subdivide(number_cuts=5); O.object.mode_set(mode='OBJECT')
    for v in o.data.vertices: v.co += Vector(noise.noise_vector(v.co * 9 / s * .3 + Vector((R.random() * .01, 0, 0)))) * s * .035
    bevel(o, s * .06); return add(o, m)

class Plate:
    """Harathi plate about 1 unit in radius."""
    def __init__(s, M, watt, n=3):
        s.root = D.objects.new('plate', None); bpy.context.collection.objects.link(s.root); p = []
        p.append(lathe([(0, 0), (.72, 0), (.8, .02), (.95, .12), (1.02, .14), (1.04, .165), (1.0, .175), (.93, .15), (.78, .055), (.7, .035), (0, .035)], (0, 0, 0), M.brass, 96))
        p.append(lathe([(0, .03), (.2, .03), (.21, .05), (.1, .09), (.09, .16), (.2, .24), (.29, .33), (.305, .37), (.28, .37), (.2, .3), (0, .27)], (0, 0, 0), M.brass))
        for i in range(48): a = i * math.tau / 48; p.append(ball((.86 * math.cos(a), .86 * math.sin(a), .105), .018, M.brass, seg=10))
        for i in range(11):
            a = i * math.tau / 11; flower((.57 * math.cos(a), .57 * math.sin(a), .05), .125, M.orange if i % 2 else M.yellow, s.root)
        for i in range(11): a = (i + .5) * math.tau / 11; q = ball((.7 * math.cos(a), .7 * math.sin(a), .07), .07, M.leaf, (1, .4, .12), 12); q.rotation_euler = (0, .2, a); p.append(q)
        s.cubes = []
        for i in range(n):
            c = cube_mesh(M.camphor, .15); a = i * math.tau / 3 + .5; c.location = (.1 * math.cos(a), .1 * math.sin(a), .39) if i < 3 else (0, 0, .52); c.rotation_euler = (R.uniform(-.2, .2), R.uniform(-.2, .2), a); s.cubes.append(c); p.append(c)
        for q in p: q.parent = s.root
        s.f = [Flame((0, 0, .42), .62, M.flame, watt, s.root, 1), Flame((.09, .03, .4), .4, M.flame, watt * .2, s.root, 5), Flame((-.09, -.03, .4), .36, M.flame, watt * .2, s.root, 8)]
    def at(s, t, k=1, fk=1):
        for i, c in enumerate(s.cubes): c.scale = (k ** .7, k ** .7, max(k, .01)); 
        for f in s.f: f.at(t, fk)

def sanctum(M):
    box((0, 0, -.1), (14, 14, .2), M.floor); 
    for y in range(5):                                   # coursed stone back wall
        for x in range(-4, 5): box((x * 1.3 + (y % 2) * .65, 3.2, .5 + y * 1.0), (1.27, .6, .97), M.stone, .05)
    for sx in (-1, 1):
        for r, z, h in ((.52, .15, .3), (.42, .42, .25), (.3, 1.7, 2.4), (.42, 3.0, .22), (.52, 3.25, .28)):
            O.mesh.primitive_cylinder_add(vertices=16, radius=r, depth=h, location=(sx * 1.85, 1.9, z)); bevel(add(cur(), M.stone, False), .04)
        for z in (.9, 1.7, 2.5): O.mesh.primitive_torus_add(location=(sx * 1.85, 1.9, z), major_radius=.31, minor_radius=.05); add(cur(), M.stone)
    box((0, 1.9, 3.65), (5.4, .9, .5), M.stone, .05); box((0, 2, .12), (2.6, 1.9, .24), M.stone, .05); box((0, 2, .32), (2.1, 1.5, .18), M.stone, .05)
    # Shivalingam on its pedestal
    P = (0, 1.7, .4); lathe([(0, 0), (.62, 0), (.64, .08), (.46, .16), (.42, .3), (.52, .4), (.7, .46), (.72, .56), (.66, .6), (0, .6)], P, M.black)
    lathe([(.36, .55)] + [(.36, .55 + i * .1) for i in range(1, 7)] + [(.36 * math.cos(a), 1.15 + .4 * math.sin(a)) for a in [k * math.pi / 16 for k in range(1, 9)]], P, M.black)
    for dz in (0, .085, .17): tube([(.366 * math.sin(a), 1.7 - .366 * math.cos(a), 1.33 + dz + .02 * math.cos(a * 3)) for a in [x * .09 for x in range(-8, 9)]], .02, M.ash)
    ball((0, 1.33, 1.42), .045, M.red, (1, .4, 1), 16)
    for i in range(30): a = i * math.tau / 30; flower((.45 * math.cos(a), 1.7 + .45 * math.sin(a), 1.02), .1, M.orange if i % 3 else M.yellow)
    for i in range(15): u = i / 14 * 2 - 1; flower((u * 1.5, 1.45, 3.35 - .75 * (1 - u * u)), .1, M.orange if i % 2 else M.yellow)
    fl = []
    for sx in (-1, 1):                                    # standing oil lamps
        lathe([(0, 0), (.24, 0), (.25, .05), (.08, .12), (.05, .3), (.08, .36), (.045, .42), (.04, .95), (.07, 1), (.05, 1.05), (.2, 1.13), (.24, 1.2), (.21, 1.2), (0, 1.14)], (sx * 1.12, 1.25, 0), M.brass)
        for j in range(3): fl.append(Flame((sx * 1.12 + .13 * math.cos(j * 2.1), 1.25 + .13 * math.sin(j * 2.1), 1.17), .2, M.flame, 5, None, sx * 3 + j))
        lathe([(0, .6), (.05, .6), (.07, .55), (.16, .48), (.19, .3), (.22, .12), (.3, 0), (.28, 0), (.19, .12), (0, .4)], (sx * .75, 1.1, 2.35), M.brass); tube([(sx * .75, 1.1, 2.9), (sx * .75, 1.1, 5)], .015, M.brass); ball((sx * .75, 1.1, 2.34), .06, M.brass)
    light('AREA', (0, 2.6, 2.9), 45, (1, .45, .18), 1.5, (0, 1.7, 1)); light('AREA', (-3, -2.5, 4), 60, (.35, .5, 1), 3, (0, 1.5, 1)); light('AREA', (2.5, -2, 2.5), 35, (1, .7, .45), 2, (0, 1.5, 1)); world((.02, .025, .05), .6)
    return fl

def camera(lens=45, f=0):
    c = D.cameras.new('c'); o = D.objects.new('c', c); bpy.context.collection.objects.link(o); bpy.context.scene.camera = o; c.lens = lens
    if f: c.dof.use_dof = True; c.dof.aperture_fstop = f
    return o
def look(c, p, q, foc=None):
    c.location = p; d = Vector(q) - Vector(p); c.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler(); c.data.dof.focus_distance = (Vector(foc or q) - Vector(p)).length
S = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x)))
mix = lambda a, b, k: [x + (y - x) * k for x, y in zip(a, b)]
def studio(col):
    world(col, .35); m = mat('bg', col, .45); O.mesh.primitive_plane_add(size=40); add(cur(), m)
    b = mat('wall', col, .9); O.mesh.primitive_plane_add(size=40, location=(0, 9, 0), rotation=(math.pi / 2, 0, 0)); add(cur(), b)
    k = max(col); light('AREA', (0, 5, .4), 420, [min(1, c / k + .12) for c in col], 3, (0, 9, 2.6))  # glow on the backdrop

# Each shot builds its set and returns update(t seconds, p 0..1).
def shot_sanctum(M):
    fl = sanctum(M); P = Plate(M, 26); P.root.scale = (.36,) * 3; c = camera(38)
    def up(t, p):
        a = t * 2.3 - 1.4; P.root.location = (.5 * math.cos(a), .35, 1.05 + .36 * math.sin(a)); P.root.rotation_euler = (.12, .1 * math.sin(a), 0); P.at(t)
        for f in fl: f.at(t)
        look(c, mix((.9, -5.6, 2.1), (.15, -2.9, 1.5), S(p)), (0, 1.4, 1.4))
    return up
def shot_macro(M):
    fl = sanctum(M); P = Plate(M, 26); P.root.scale = (.36,) * 3; c = camera(60, .35)
    def up(t, p):
        P.root.location = (.07 * math.sin(t * 2), -.25, .95 + .03 * math.cos(t * 2)); P.at(t + 5)
        for f in fl: f.at(t + 5)
        q = P.root.location; look(c, mix((-.95, -2.4, 1.75), (.35, -2.05, 1.4), S(p)), (q[0], q[1], q[2] + .22))
    return up
def shot_four(M):
    studio((.09, .012, .03)); c = camera(50); C, F = [], []
    for i in range(4):
        x, y = (i % 2 - .5) * .95, 0; z = 1.75 - (i // 2) * 1.3
        lathe([(0, -.3), (.18, -.3), (.2, -.27), (.06, -.2), (.06, -.1), (.3, .0), (.36, .08), (.33, .08), (.25, .02), (0, 0)], (x, y, z), M.brass); o = cube_mesh(M.camphor, .26); C.append((o, x, z + .15)); F.append(Flame((x, y, z + .24), .62, M.flame, 14, None, i))
    light('AREA', (-2.5, -3, 4), 160, (1, .8, .6), 2, (0, 0, 1)); light('AREA', (2.5, 1.5, 3), 140, (1, .4, .2), 1.5, (0, 0, 1))
    def up(t, p):
        for i, (o, x, z) in enumerate(C):
            u = t - .15 - i * .42; k = min(1, max(0, u / .28)); b = .12 * math.exp(-max(0, u - .28) * 7) * abs(math.sin(max(0, u - .28) * 14)); o.location = (x, 0, z + (1 - k * k) * 2.6 + b); o.rotation_euler = ((1 - k) * 3, (1 - k) * 2, .4 + i); o.hide_render = u < 0; F[i].at(t, S((u - .35) / .25))
        look(c, mix((.5, -5.4, 1.5), (0, -4.7, 1.3), S(p)), (0, 0, 1.2))
    return up
def shot_burn(M):
    studio((.012, .03, .06)); P = Plate(M, 60, 4); c = camera(60, 1.2); light('AREA', (-3, -2, 4), 170, (.6, .75, 1), 2, (0, 0, .3)); light('AREA', (3, 2.5, 2.5), 200, (1, .5, .2), 1.5, (0, 0, .3))
    def up(t, p):
        k = 1 - S((p - .12) / .68); P.at(t, max(k, .001), .15 + .95 * k if p < .8 else max(0, .15 * (1 - (p - .8) / .08)))
        for i, o in enumerate(P.cubes): o.hide_render = k < .02; o.location.z = (.375 if i < 3 else .375 + .15 * k) + .065 * k
        a = -.5 + p * .9; look(c, (3.1 * math.sin(a), -3.1 * math.cos(a), 1.75 - .35 * p), (0, 0, .5 - .1 * p), (0, -.05, .42))
    return up
def human(m):
    """Smooth figure from blended metaballs, converted to a mesh."""
    mb = D.metaballs.new('h'); mb.resolution = mb.render_resolution = .045; mb.threshold = .35; o = D.objects.new('h', mb); bpy.context.collection.objects.link(o)
    def e(x, y, z, r, sx=1, sy=1, sz=1): q = mb.elements.new(type='ELLIPSOID'); q.co = (x, y, z); q.radius = r; q.size_x, q.size_y, q.size_z = sx, sy, sz
    def limb(a, b, r0, r1, n=9):
        for i in range(n): k = i / (n - 1); q = mb.elements.new(type='BALL'); q.co = mix(a, b, k); q.radius = r0 + (r1 - r0) * k
    e(0, .02, 2.62, .46, .86, .98, 1.06); e(0, -.1, 2.4, .3, .8, .85, .85); limb((0, .04, 2.2), (0, .05, 1.85), .22, .25, 5)
    q = [(0, 1.55, .62, 1.0, .62, .62), (0, 1.15, .62, .9, .6, .75), (0, .7, .56, .84, .6, .75), (0, .25, .6, .95, .68, .6)]
    for x, z, r, a, b, d in q: e(x, .05, z, r, a, b, d)
    for s in (-1, 1):
        e(s * .3, .04, 1.62, .4, 1, .7, .6); limb((s * .62, .05, 1.58), (s * .82, .02, .85), .3, .2); limb((s * .82, .02, .85), (s * .8, -.18, .1), .2, .15); e(s * .8, -.22, -.02, .2, .55, .8, 1.1); e(s * .41, .05, 2.5, .13, .4, .8, 1.1)
    e(0, -.42, 2.52, .11, .7, .9, 1.2)
    bpy.context.view_layer.objects.active = o; O.object.select_all(action='DESELECT'); o.select_set(True); O.object.convert(target='MESH'); o = cur()
    s = o.modifiers.new('sm', 'SMOOTH'); s.iterations = 6; s.factor = .5; return add(o, m)
def shot_ego(M):
    studio((.01, .03, .055)); c = camera(50); t = D.materials.new('ghost'); t.use_nodes = True; n = t.node_tree.nodes; n.clear(); L = t.node_tree.links.new
    out = n.new('ShaderNodeOutputMaterial'); mx = n.new('ShaderNodeMixShader'); tr = n.new('ShaderNodeBsdfTransparent'); gl = n.new('ShaderNodeBsdfPrincipled'); lw = n.new('ShaderNodeLayerWeight'); r = n.new('ShaderNodeMapRange')
    tr.inputs[0].default_value = (.72, .9, 1, 1); gl.inputs['Base Color'].default_value = (.2, .6, 1, 1); gl.inputs['Roughness'].default_value = .15; gl.inputs['Emission Color'].default_value = (.15, .55, 1, 1); gl.inputs['Emission Strength'].default_value = .7
    lw.inputs[0].default_value = .4; r.inputs[3].default_value = .1; r.inputs[4].default_value = .95; L(lw.outputs['Facing'], r.inputs[0]); L(r.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(gl.outputs[0], mx.inputs[2]); L(mx.outputs[0], out.inputs[0])
    human(t); bad = mat('ego', (.02, .003, .004), .35, Emission_Color=(1, .03, .01, 1), Emission_Strength=.0, Coat_Weight=.5)
    O.mesh.primitive_ico_sphere_add(subdivisions=4, radius=.25, location=(0, -.02, 1.38)); ego = add(cur(), bad); base = [v.co.normalized() for v in ego.data.vertices]
    F = [Flame((0, -.02, 1.2), .62, M.flame, 22, None, 3), Flame((.12, -.05, 1.2), .42, M.flame, 5, None, 6), Flame((-.12, -.05, 1.2), .42, M.flame, 5, None, 9)]; core = light('POINT', (0, -.1, 1.38), 0, (1, .85, .5), .15); pure = ball((0, -.02, 1.38), .16, mat('pure', (1, .8, .4), .4, Emission_Color=(1, .72, .3, 1), Emission_Strength=7))
    light('AREA', (-3, -3, 4), 150, (.6, .8, 1), 2, (0, 0, 1.4)); light('AREA', (3, 2.5, 3), 260, (.3, .6, 1), 2, (0, 0, 1.4))
    def up(t, p):
        k = 1 - S((p - .3) / .45); ego.scale = (max(k, .001),) * 3; ego.hide_render = k < .02
        for v, b in zip(ego.data.vertices, base): v.co = b * .25 * (1 + .9 * max(0, noise.noise(b * 3.4 + Vector((0, 0, t * .5)))) ** .8 + .06 * math.sin(t * 9))
        ego.data.update(); fk = S((p - .15) / .15) * (1 - S((p - .68) / .12))
        for f in F: f.at(t, fk); f.o.hide_render = fk < .02
        g = S((p - .7) / .15); pure.scale = (max(g, .001) * (1 + .06 * math.sin(t * 6)),) * 3; pure.hide_render = g < .02; core.data.energy = 45 * g
        a = .35 - .5 * p; d = 5.6 - 1.7 * S(p / .4) + .9 * S((p - .7) / .3); look(c, (d * math.sin(a), -d * math.cos(a), 1.75), (0, 0, 1.55))
    return up

def run(shots, extra=lambda M: M):
    name, out, n = sys.argv[1], sys.argv[2], int(sys.argv[3]); a = sys.argv[4:]; s = reset(); up = shots['shot_' + name](extra(mats())); os.makedirs(out, exist_ok=True)
    fr = [int(a[1])] if a and a[0] == '--still' else range(int(a[0]) if a else 0, n, int(a[1]) if a else 1)
    for f in fr:
        path = f'{out}/{name}-{f:04d}.jpg'
        if os.path.exists(path): continue
        up(f / FPS, f / max(1, n - 1)); s.render.filepath = path + '.part.jpg'; O.render.render(write_still=True); os.replace(path + '.part.jpg', path)
if __name__ == '__main__': run(globals())
