"""3D shots for the tulasi video. Same command line as scene3d.py."""
from scene3d import *
def petal_mat():
    m = mat('pink', (.85, .16, .33), .42, Subsurface_Weight=.25, Subsurface_Scale=.08, Sheen_Weight=.25); t = m.node_tree; N, L = t.nodes.new, t.links.new; co, sp, ra, wv, bp = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'), N('ShaderNodeTexNoise'), N('ShaderNodeBump'); mp = N('ShaderNodeMapping')
    e = ra.color_ramp.elements; e[0].color = (.95, .78, .6, 1); e[1].color = (.78, .03, .2, 1); q = e.new(.45); q.color = (.95, .36, .5, 1); mp.inputs['Scale'].default_value = (1.2, 26, 1); bp.inputs['Strength'].default_value = .22; bp.inputs['Distance'].default_value = .02; b = t.nodes['Principled BSDF']
    L(co.outputs['Object'], sp.inputs[0]); L(sp.outputs['X'], ra.inputs[0]); L(ra.outputs[0], b.inputs['Base Color']); L(co.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], wv.inputs['Vector']); L(wv.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m
def tmats(M):
    M.gold = mat('gold', (1, .62, .13), .16, 1, bump=.04, scale=25); M.tleaf = mat('tleaf', (.1, .33, .045), .38, 0, bump=.25, scale=20, var=.35, Subsurface_Weight=.35, Subsurface_Scale=.05, Coat_Weight=.25)
    M.stem = mat('stem', (.13, .07, .045), .7); M.spike = mat('spike', (.2, .1, .2), .6); M.wleaf = mat('wleaf', (.1, .26, .05), .5, var=.3)
    M.plaster = mat('plaster', (.85, .68, .42), .75, bump=.15, scale=9, var=.12); M.cream = mat('cream', (.86, .8, .68), .7, bump=.1, scale=9, var=.08); M.maroon = mat('maroon', (.33, .025, .02), .5, bump=.1)
    M.terra = mat('terra', (.42, .13, .055), .6, bump=.2, scale=9, var=.3); M.wood = mat('wood', (.17, .06, .022), .45, bump=.35, scale=6, var=.4); M.tile = mat('tile', (.36, .1, .045), .7, bump=.2, var=.35)
    M.clay = mat('clay', (.5, .17, .06), .65, bump=.15, scale=14, var=.2); M.white = mat('white', (.9, .9, .87), .8); M.soil = mat('soil', (.05, .028, .016), 1, bump=1, scale=12)
    M.oil = mat('oil', (.55, .27, .03), .06, Coat_Weight=1); M.pink = petal_mat(); M.lip = mat('lip', (.85, .3, .24), .25, Coat_Weight=.6); M.rang = mat('rang', (.8, .08, .22), .9); M.water = mat('water', (.8, .93, 1), .02, 0, Transmission_Weight=1., IOR=1.33)
    M.pearl = mat('pearl', (.9, .82, .72), .22, 0, bump=.08, scale=10, var=.06, Coat_Weight=.7, Subsurface_Weight=.15); M.warm = mat('warm', (1, .5, .15), .5, Emission_Color=(1, .3, .05, 1), Emission_Strength=1.3); return M
def mesh(v, f, m, name='m'):
    me = D.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m)
    for p in me.polygons: p.use_smooth = True
    return me
def obj(me, loc=(0, 0, 0), par=None): o = D.objects.new('o', me); bpy.context.collection.objects.link(o); o.location = loc; o.parent = par; return o
def empty(loc=(0, 0, 0), par=None): return obj(None, loc, par)

def leaf_geo(L=1, W=.55, n=9, serr=.035, fold=.16, droop=.18):
    """Ovate toothed leaf along +X, folded on the midrib."""
    v, f = [], []; ys = (-1, -.55, -.08, 0, .08, .55, 1)
    for i in range(n + 1):
        u = i / n; w = W * .5 * (math.sin(math.pi * u ** .8) ** .8 if 0 < i < n else .02) * (1 + (serr / .3 if i % 2 else -serr / .3) * .6)
        for y in ys: v.append((u * L - .02 * abs(y) * L, y * w, abs(y) * w * fold * 2 - droop * u * u * L - (.02 * L if abs(y) == .08 else .035 * L if y == 0 else 0) + (.018 * L if i % 2 and .5 < abs(y) else 0)))
    k = len(ys)
    for i in range(n):
        for j in range(k - 1): a = i * k + j; f.append((a, a + 1, a + k + 1, a + k))
    return v, f
from mathutils import Matrix, Euler
class Geo:
    """Collects many transformed copies into one mesh, which keeps renders fast."""
    def __init__(s): s.v, s.f = [], []
    def put(s, g, M4): b = len(s.v); s.v += [tuple(M4 @ Vector(p)) for p in g[0]]; s.f += [tuple(i + b for i in q) for q in g[1]]
    def stick(s, a, b, r0, r1, n=6):
        a, b = Vector(a), Vector(b); q = (b - a).to_track_quat('Z', 'Y').to_matrix(); k = len(s.v)
        for c, r in ((a, r0), (b, r1)): s.v += [tuple(c + q @ Vector((r * math.cos(i * math.tau / n), r * math.sin(i * math.tau / n), 0))) for i in range(n)]
        s.f += [(k + i, k + (i + 1) % n, k + n + (i + 1) % n, k + n + i) for i in range(n)]
def plant(M, loc, h=1.3, stems=15, seed=1, lm=None, size=.215, flowers=True):
    r = random.Random(seed); lf, st, sp = Geo(), Geo(), Geo(); g = leaf_geo(); bud = ([(0, 0, -1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1)], [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)])
    def grow(p, d, L, rad, depth):
        n = max(4, int(L / .068)); p = Vector(p); d = Vector(d).normalized()
        for i in range(n):
            q = p + d * L / n; st.stick(p, q, rad * (1 - .6 * i / n), rad * (1 - .6 * (i + 1) / n)); p = q; d = (d + Vector((r.uniform(-.1, .1), r.uniform(-.1, .1), .07))).normalized()
            if depth == 0 and i > n * .3 and r.random() < .8:
                a = r.uniform(0, 6.28); grow(p, d * .7 + Vector((math.cos(a), math.sin(a), .25)) * .75, L * r.uniform(.3, .48), rad * .55, 1)
            if i > n * (.3 if depth == 0 else .1):
                for s in (0, math.pi):
                    a = i * 1.571 + s + r.uniform(-.3, .3); z = size * r.uniform(.7, 1.15) * (1 - .45 * i / n)
                    lf.put(g, Matrix.Translation(p) @ Euler((r.uniform(-.3, .3), r.uniform(-.45, .25), a)).to_matrix().to_4x4() @ Matrix.Scale(z, 4))
        for a in range(4): lf.put(g, Matrix.Translation(p) @ Euler((0, -.75, a * 1.57)).to_matrix().to_4x4() @ Matrix.Scale(size * .5, 4))
        if flowers and (depth == 0 or r.random() < .4):
            for i in range(9):
                q = p + d * .018 * i
                for a in range(5): b = a * 1.257 + i * .6; sp.put(bud, Matrix.Translation(q + Vector((math.cos(b), math.sin(b), 0)) * .013 * (1 - i / 12)) @ Matrix.Scale(.0095, 4))
    for i in range(stems): a = i * 2.4; k = (i / stems) ** .5; grow((.07 * k * math.cos(a), .07 * k * math.sin(a), 0), (k * .62 * math.cos(a), k * .62 * math.sin(a), 1), h * (1 - .32 * k) * r.uniform(.85, 1.05), .016, 0)
    root = empty(loc)
    for q, m in ((lf, lm or M.tleaf), (st, M.stem), (sp, M.spike)):
        if q.v: obj(mesh(q.v, q.f, m), (0, 0, 0), root)
    return root
def sway(o, t, s=0): o.rotation_euler = (.025 * math.sin(t * 1.3 + s), .03 * math.sin(t * 1.05 + s * 2), 0)
def leaf(M, size=.3): me = mesh(*leaf_geo(n=15), M.tleaf); o = obj(me); o.scale = (size,) * 3; m = o.modifiers.new('s', 'SUBSURF'); m.levels = m.render_levels = 1; return o
def sprig(M, s=.3, par=None):
    root = empty(par=par)
    for i, (a, z, k) in enumerate([(0, 0, 1), (3.14, 0, 1), (1.57, .25, .8), (4.71, .25, .8), (0, .48, .55), (3.14, .48, .55)]): o = leaf(M, s * k); o.parent = root; o.location = (0, 0, z * s); o.rotation_euler = (0, -.45 - z * .6, a)
    g = Geo(); g.stick((0, 0, -.45 * s), (0, 0, .75 * s), .022 * s, .012 * s, 8); obj(mesh(g.v, g.f, M.stem), par=root); return root
def diya(M, loc, s=1, watt=6, seed=0):
    p = lathe([(0, 0), (.1, 0), (.12, .02), (.2, .07), (.25, .15), (.245, .165), (.225, .15), (.17, .08), (0, .06)], loc, M.clay, 40); q = lathe([(0, .125), (.21, .128)], loc, M.oil, 32, 0); p.scale = q.scale = (s,) * 3
    return Flame((loc[0], loc[1], loc[2] + .12 * s), .3 * s, M.flame, watt, None, seed)
def kota(M):
    """Tulasi pedestal; soil top is at z=1.62."""
    for z, w, h, m in ((.08, 1.5, .16, M.maroon), (.22, 1.3, .12, M.plaster), (.33, 1.14, .1, M.maroon), (.82, .92, .9, M.plaster), (1.3, 1.08, .09, M.maroon), (1.4, 1.2, .1, M.plaster), (1.56, 1.02, .24, M.maroon)): box((0, 0, z), (w, w, h), m, .018)
    box((0, 0, 1.69), (.88, .88, .02), M.soil, .001)
    for x in (-.4, .4):
        for y in (-.4, .4):
            box((x * 1.08, y * 1.08, .82), (.12, .12, .9), M.maroon, .02)
    p = leaf_geo(1, .75, 12, 0, -.12, .1)
    for sd in range(4):                                   # lotus-petal frieze on each face
        g = Geo()
        for i in range(7): g.put(p, Euler((0, 0, sd * math.pi / 2)).to_matrix().to_4x4() @ Matrix.Translation((-.45 + i * .15, -.53, 1.45)) @ Euler((0, -math.pi / 2, math.pi / 2)).to_matrix().to_4x4() @ Matrix.Scale(.17, 4))
        obj(mesh(g.v, g.f, M.gold))
    # lamp niche on the front
    pts = [(-.2, 0)] + [(.2 * math.cos(a), .3 + .22 * math.sin(a)) for a in [math.pi - k * math.pi / 12 for k in range(13)]] + [(.2, 0)]
    f = obj(mesh([(x, -.466, .5 + z) for x, z in pts], [tuple(range(len(pts)))], mat('niche', (.05, .015, .01), .9))); tube([(x * 1.12, -.48, .5 + z * 1.05) for x, z in pts], .025, M.gold)
    box((0, -.56, .47), (.56, .24, .05), M.maroon, .01)
def rangoli(M, r=1.5, y=-1.6):
    for k in range(8):
        a = k * math.tau / 8; P = lambda rr, b: (rr * math.cos(a + b), y + rr * math.sin(a + b), .012); tube([P(.15, 0), P(.55, .5), P(.98, 0), P(.55, -.5), P(.15, 0)], .013, M.white); tube([P(.6, .39), P(.95, .52), P(1.2, .39), P(.95, .26), P(.6, .39)], .011, M.rang); ball(P(1.08, 0), .035, M.yellow, (1, 1, .3), 12)
    for rr in (.14, 1.28): tube([(rr * math.cos(i * math.tau / 40), y + rr * math.sin(i * math.tau / 40), .012) for i in range(41)], .013, M.white)
def home(M, night=True):
    box((0, 0, -.1), (16, 16, .2), M.terra, .001)
    g = Geo()
    for i in range(-10, 11): g.stick((i * .8, -8, .001), (i * .8, 4, .001), .012, .012, 4); g.stick((-8, i * .8, .001), (8, i * .8, .001), .012, .012, 4)
    obj(mesh(g.v, g.f, M.soil)); box((0, 5.6, 1.9), (9, .4, 3.8), M.cream, .02); box((0, 4.4, .16), (9, 2.2, .32), M.maroon, .03); box((0, 3.1, .07), (2.4, .5, .14), M.maroon, .02)
    box((0, 5.37, 1.42), (1.6, .1, 2.3), M.wood, .02); box((0, 5.32, 1.36), (1.16, .06, 2.05), M.warm, .001)
    for s in (-1, 1):
        d = box((s * .78, 4.98, 1.36), (.07, .72, 2.05), M.wood, .02)
        box((s * 2.7, 5.37, 1.75), (1.15, .1, 1.3), M.wood, .02); box((s * 2.7, 5.33, 1.75), (.92, .06, 1.08), M.warm, .001)
        for k in range(5): box((s * 2.7 - .36 + k * .18, 5.28, 1.75), (.035, .035, 1.1), M.wood, .005)
        for x in (1.55, 3.9):
            lathe([(0, .32), (.24, .32), (.24, .44), (.15, .5), (.13, 1.2), (.16, 1.25), (.13, 1.3), (.12, 2.4), (.2, 2.5), (.24, 2.62), (0, 2.62)], (s * x, 3.5, 0), M.wood, 24)
    box((0, 3.5, 2.72), (9, .26, .22), M.wood, .02); g = Geo()
    for i in range(46):                                   # clay roof tiles
        for j in range(8): x = -4.5 + i * .2; y = 3.05 + j * .33; z = 2.78 + j * .17; g.stick((x, y - .05, z), (x, y + .36, z + .17), .115, .095, 8)
    obj(mesh(g.v, g.f, M.tile))
    for i in range(27): u = i / 26 * 2 - 1; flower((u * 1.5, 3.32, 2.55 - .3 * (1 - abs((u * 2) % 1 * 2 - 1))), .075, M.orange if i % 2 else M.yellow)
    for i, (x, y, h) in enumerate([(-2.3, 1.7, .9), (2.35, 1.5, 1), (-3.1, .4, .8), (3.1, .1, .75), (-1.5, 2.5, .7), (1.6, 2.5, .75)]):
        lathe([(0, 0), (.2, 0), (.31, .4), (.34, .4), (.34, .47), (.29, .47), (.27, .4), (0, .4)], (x, y, 0), M.clay, 32); plant(M, (x, y, .4), h, 7, i + 20, M.wleaf, .3, False)
def sky(cols, k):
    w = bpy.context.scene.world; t = w.node_tree; N, L = t.nodes.new, t.links.new; co, sp, ra = N('ShaderNodeTexCoord'), N('ShaderNodeSeparateXYZ'), N('ShaderNodeValToRGB'); b = t.nodes['Background']; e = ra.color_ramp.elements
    e[0].color = (*cols[0], 1); e[1].color = (*cols[2], 1); e[1].position = .62; e.new(.2).color = (*cols[1], 1); L(co.outputs['Generated'], sp.inputs[0]); L(sp.outputs['Z'], ra.inputs[0]); L(ra.outputs[0], b.inputs[0]); b.inputs[1].default_value = k
def palms(M):
    for x, y, h, sd in ((-3.6, 9, 6.6, 1), (3.3, 10.5, 7.6, 2), (.4, 13, 8.2, 3)):
        r = random.Random(sd); g, f = Geo(), Geo(); P = [Vector((x + .5 * math.sin(i / 14 * 2 + sd), y, h * i / 14)) for i in range(15)]; [g.stick(a, b, .17 - .005 * i, .165 - .005 * i, 9) for i, (a, b) in enumerate(zip(P, P[1:]))]; lf = leaf_geo(1, .085, 5, 0, .3, .35)
        for k in range(20):
            a = k * 2.4; el = 1.15 - k * .085; q = P[-1]; d = Vector((math.cos(a) * math.cos(el), math.sin(a) * math.cos(el), math.sin(el)))
            for i in range(17):
                n = q + d * .17; f.stick(q, n, .02, .018, 4); d = (d + Vector((0, 0, -.085))).normalized(); q = n; side = d.cross(Vector((0, 0, 1))).normalized()
                for s in (-1, 1): X = (side * s + d * .75 + Vector((0, 0, -.25))).normalized(); Z = X.cross(d).normalized(); Y = Z.cross(X); T = Matrix((X, Y, Z)).transposed().to_4x4(); T.translation = q; f.put(lf, T @ Matrix.Scale(.85 * math.sin(math.pi * (.12 + .85 * i / 17)) ** .6, 4))
        obj(mesh(g.v, g.f, M.wood)); obj(mesh(f.v, f.f, M.wleaf))
def courtyard(M, night=True):
    home(M); palms(M); kota(M); rangoli(M); T = plant(M, (0, 0, 1.68), 1.25, 17, 3); F = [diya(M, (0, -.57, .495), .62, 8, 1)]
    for i in range(12): u = i * math.tau / 12; flower((.5 * math.cos(u), .5 * math.sin(u), 1.72), .075, M.orange if i % 2 else M.yellow)
    if night:
        sky([(.95, .3, .1), (.3, .13, .26), (.02, .04, .16)], .7); light('AREA', (-4, -4, 6), 230, (.42, .55, 1), 4, (0, 0, 1)); light('AREA', (2.5, -3.5, 3.4), 150, (1, .62, .3), 2, (0, 0, 1.7)); light('AREA', (-2.2, 1.6, 3.4), 90, (1, .6, .3), 1, (0, 0, 2.3)); light('AREA', (0, 4.9, 2.4), 90, (1, .5, .18), 2, (0, 0, .6))
    else:
        sky([(1, .72, .42), (.55, .68, .85), (.12, .32, .75)], .8); l = light('SUN', (5, -3, 6), 4.6, (1, .74, .45), .03, (0, 0, 1)); light('AREA', (-4, -3, 3), 80, (.7, .85, 1), 4, (0, 0, 1.4))
    return T, F
def lota(M):
    r = empty(); o = lathe([(0, 0), (.16, 0), (.17, .03), (.12, .06), (.24, .14), (.3, .28), (.27, .42), (.16, .5), (.14, .56), (.24, .63), (.25, .65), (.23, .65), (.12, .56), (.14, .5), (.25, .4), (.27, .28), (.2, .15), (0, .1)], (0, 0, -.65), M.brass, 64)
    for z in (.24, .33): O.mesh.primitive_torus_add(location=(0, 0, z - .65), major_radius=.292, minor_radius=.01); q = add(cur(), M.brass); q.parent = r
    o.parent = r; return r
class Pour:
    """Water stream and splashes falling from point a to height z1."""
    def __init__(s, M, n=26): s.n = n; s.o = obj(mesh([(0, 0, 0)] * (26 * 10), [(i * 10 + j, i * 10 + (j + 1) % 10, i * 10 + 10 + (j + 1) % 10, i * 10 + 10 + j) for i in range(25) for j in range(10)], M.water)); s.d = [ball((0, 0, 0), .012, M.water, seg=10) for _ in range(34)]
    def at(s, t, a, z1, vx, k=1):
        s.o.hide_render = k < .05; T = math.sqrt(max(.01, (a[2] - z1) / 4.9)); vs = s.o.data.vertices
        for i in range(26):
            u = i / 25 * T * min(1, k); x, z = a[0] + vx * u, a[2] - 4.9 * u * u
            for j in range(10): an = j * .628; r = (.042 - .02 * i / 25) * (1 + .4 * noise.noise((an, i * .35 - t * 9, t))); vs[i * 10 + j].co = (x + r * math.cos(an), a[1] + r * math.sin(an), z)
        s.o.data.update()
        for i, d in enumerate(s.d):
            p = (t * 1.9 + i * .618) % 1; an = i * 2.4; v = .35 + .5 * ((i * .37) % 1); d.location = (a[0] + vx * T + math.cos(an) * v * p * .5, a[1] + math.sin(an) * v * p * .5, z1 + (1.5 + .6 * ((i * .73) % 1)) * p * .35 - 1.1 * p * p * .7); d.scale = (1 - .5 * p,) * 3; d.hide_render = k < 1

def shot_open(M):
    T, F = courtyard(M); c = camera(36)
    def up(t, p):
        sway(T, t); [f.at(t) for f in F]; look(c, mix((1.7, -7.4, 2.5), (.35, -4.3, 1.9), S(p)), mix((0, 0, 1.7), (0, 0, 1.75), p))
    return up
def shot_lamp(M):
    T, F = courtyard(M); c = camera(48, .8)
    def up(t, p):
        sway(T, t + 4); [f.at(t + 4, .05 + .95 * S(t / .5)) for f in F]; q = S(p); look(c, mix((.45, -1.95, .75), (-.7, -3.0, 2.5), q), mix((0, -.5, .72), (0, 0, 2.4), q), mix((0, -.57, .65), (0, -.3, 2.4), q))
    return up
def shot_four(M):
    studio((.02, .1, .05)); c = camera(50); C, F = [], []
    for i in range(4):
        x, z = (i % 2 - .5) * 1.0, 1.55 - (i // 2) * 1.25; lathe([(0, -.4), (.22, -.4), (.25, -.36), (.07, -.27), (.06, -.12), (.34, .0), (.42, .08), (.39, .08), (.28, .02), (0, 0)], (x, 0, z), M.gold); o = sprig(M, .4); C.append((o, x, z + .2)); F.append(light('POINT', (x, -.55, z + .5), 0, (1, .75, .35), .1))
    light('AREA', (-2.5, -3, 4), 190, (1, .85, .65), 2, (0, 0, 1)); light('AREA', (2.5, 1.5, 3), 170, (.7, 1, .5), 1.5, (0, 0, 1))
    def up(t, p):
        for i, (o, x, z) in enumerate(C):
            u = t - .1 - i * .4; k = min(1, max(0, u / .3)); b = .1 * math.exp(-max(0, u - .3) * 7) * abs(math.sin(max(0, u - .3) * 14)); o.location = (x, 0, z + (1 - k * k) * 2.8 + b); o.rotation_euler = (0, 0, (1 - k) * 6 + t * .7 + i)
            for q in o.children: q.hide_render = u < 0
            F[i].data.energy = 9 * S((u - .25) / .2)
        look(c, mix((.6, -5.6, 1.6), (0, -4.8, 1.25), S(p)), (0, 0, 1.08))
    return up
def coin(M, r=.13):
    """Struck coin: raised rim, beaded border and an embossed lotus."""
    if not hasattr(M, 'coin'):
        o = lathe([(0, .008), (.084, .008), (.087, .015), (.1, .015), (.103, .011), (.103, -.011), (.1, -.015), (.087, -.015), (.084, -.008), (0, -.008)], (0, 0, 0), M.gold, 40, 0); g = Geo(); pt = leaf_geo(1, .5, 5, 0, -.35, 0)
        g.v = [tuple(v.co) for v in o.data.vertices]; g.f = [tuple(p.vertices) for p in o.data.polygons]; D.objects.remove(o)
        for s in (1, -1):
            T = Euler((0 if s > 0 else math.pi, 0, 0)).to_matrix().to_4x4()
            for i in range(8): g.put(pt, T @ Euler((0, 0, i * math.tau / 8)).to_matrix().to_4x4() @ Matrix.Translation((.012, 0, .0135)) @ Matrix.Scale(.05, 4))
            for i in range(28): a = i * math.tau / 28; g.stick(T @ Vector((.076 * math.cos(a), .076 * math.sin(a), .007)), T @ Vector((.076 * math.cos(a), .076 * math.sin(a), .012)), .004, .002, 5)
        M.coin = mesh(g.v, g.f, M.gold)
    o = obj(M.coin); o.scale = (r / .103,) * 3; md = o.modifiers.new('e', 'EDGE_SPLIT'); md.split_angle = .5; return o
def lotus(M, m, par=None):
    root = empty(par=par); L = []; g = leaf_geo(1, .62, 10, 0, .28, -.42)
    me = mesh(*g, m)
    for ring, (n, s, a0) in enumerate([(9, .62, .25), (9, .82, .62), (10, 1, 1.02), (10, 1.05, 1.35)]):
        for i in range(n): o = obj(me, par=root); o.scale = (s,) * 3; L.append((o, i * math.tau / n + ring * .35, a0)); md = o.modifiers.new('s', 'SOLIDIFY'); md.thickness = .02; md = o.modifiers.new('u', 'SUBSURF'); md.levels = md.render_levels = 1
    def op(k):
        for o, a, a0 in L: o.rotation_euler = (0, -(1.5 - a0 * k), a)
    return root, op
def shot_lakshmi(M):
    studio((.2, .02, .05)); R0, op = lotus(M, M.pink); R0.location = (0, 0, .35); c = camera(48); seat = lathe([(0, .12), (.2, .13), (.26, .08), (.24, 0), (.1, -.1), (0, -.1)], (0, 0, .42), M.gold); sp = sprig(M, .8); halo = light('POINT', (0, -.25, 1.1), 0, (1, .7, .25), .2)
    C = [(coin(M), R.uniform(-1.5, 1.5), R.uniform(-1.1, 1.6), R.uniform(0, 1), R.uniform(1, 5)) for _ in range(46)]; G = [(coin(M), R.uniform(0, 6.28), R.uniform(1.05, 2.3)) for _ in range(70)]
    for o, a, r in G: o.location = (r * math.cos(a), r * math.sin(a), .03 + R.uniform(0, .05)); o.rotation_euler = (R.uniform(-.2, .2), R.uniform(-.2, .2), 0)
    light('AREA', (-3, -3, 4.5), 260, (1, .8, .55), 2, (0, 0, .7)); light('AREA', (3, 2, 3), 260, (1, .45, .3), 2, (0, 0, .7)); light('AREA', (0, -4, 1), 45, (1, .8, .7), 2, (0, 0, .8))
    def up(t, p):
        k = S(p / .5); op(.15 + .85 * k); g = S((p - .25) / .4); sp.location = (0, 0, .72 + .3 * g); sp.scale = (max(g, .001),) * 3; sp.rotation_euler = (0, 0, t * .8); halo.data.energy = 26 * g
        for o, x, y, ph, w in C: z = 3.6 - ((t * .55 + ph) % 1) * 3.6; o.location = (x * 1.1, y, z); o.rotation_euler = (t * w, t * 2 + ph * 6, 0); o.hide_render = math.hypot(x, y + .3) < .75
        a = -.4 + .7 * p; d = 4.7 - .7 * S(p); look(c, (d * math.sin(a), -d * math.cos(a), 2.35 - .5 * p), (0, 0, .8))
    return up
def shot_house(M):
    T, F = courtyard(M); c = camera(34); E = [diya(M, (s * x, y, z), .8, 4, i + s) for s in (-1, 1) for i, (x, y, z) in enumerate([(1.1, -.6, 0), (1.45, -1.6, 0), (1.0, 3.45, .32), (2.4, 3.45, .32)])]
    def up(t, p): sway(T, t + 9); [f.at(t + 9) for f in F]; [f.at(t + 9, max(.001, S((t - .25 - i * .17) / .3))) for i, f in enumerate(E)]; look(c, mix((-.9, -4.2, 1.9), (.5, -7.6, 2.7), S(p)), (0, .8, 1.65))
    return up
def conch(M, par):
    """Shankha: spired shell with a helical suture, swollen shoulder, tapering canal and a flared pink mouth."""
    N, K = 220, 120; v, f = [], []; prof = [(-1.05, .035), (-.95, .075), (-.75, .13), (-.5, .235), (-.25, .36), (0, .46), (.18, .5), (.32, .47), (.42, .4), (.55, .3), (.7, .205), (.85, .12), (1.0, .045), (1.06, .004)]
    def rad(z):
        for (a, p), (b, q) in zip(prof, prof[1:]):
            if z <= b: k = (z - a) / (b - a); return p + (q - p) * k
        return .004
    sm = lambda z: sum(rad(max(-1.05, min(1.06, z + d * .03))) for d in range(-3, 4)) / 7
    for i in range(N + 1):
        z = -1.05 + 2.11 * i / N
        for j in range(K):
            a = j / K * math.tau; r0 = sm(z); q = r0
            if z > .12: w = ((z - .12) / (.155 - .03 * z) - a / math.tau) % 1; q *= 1 + S((z - .12) / .15) * (.2 * (1 - w) ** .8 - .09)       # stepped whorls
            q *= 1 + .016 * math.sin(a * 30 + z * 9) * (z < .3) * S((z + 1) / .3)
            d = (a + .9 + .55 * z + math.pi) % math.tau - math.pi                                                                         # mouth
            m = S((z + .95) / .25) * (1 - S((z - .12) / .16)); q *= 1 - .62 * m * math.exp(-(d / .33) ** 2) + .3 * m * math.exp(-((d - .72) / .2) ** 2)
            v.append((q * math.cos(a), q * math.sin(a), z))
    for i in range(N):
        for j in range(K): f.append((i * K + j, i * K + (j + 1) % K, (i + 1) * K + (j + 1) % K, (i + 1) * K + j))
    me = mesh(v, f, M.pearl); me.materials.append(M.lip)
    for p in me.polygons:
        x, y, z = p.center; d = (math.atan2(y, x) + .9 + .55 * z + math.pi) % math.tau - math.pi; p.material_index = 0
    at = me.color_attributes.new('col', 'FLOAT_COLOR', 'POINT')
    for i, (x, y, z) in enumerate(v):
        d = (math.atan2(y, x) + .9 + .55 * z + math.pi) % math.tau - math.pi; k = S((.5 - abs(d)) / .22) * S((z + .98) / .15) * (1 - S((z - .08) / .14)); at.data[i].color = (*mix((.93, .86, .76), (.8, .2, .15), k), 1)
    t = M.pearl.node_tree; n = t.nodes.new('ShaderNodeVertexColor'); n.layer_name = 'col'; t.links.new(n.outputs[0], t.nodes['Principled BSDF'].inputs['Base Color'])
    o = obj(me, par=par)
    for z, q in ((-.72, .15), (-.6, .2)): lathe([(q, -.03), (q + .03, -.02), (q + .035, .02), (q, .03)], (0, 0, z), M.gold).parent = o
    lathe([(0, .1), (.03, .1), (.06, .05), (.13, .0), (.15, -.05), (.1, -.05), (0, -.03)], (0, 0, 1.02), M.gold).parent = o
    return o
def chakra(M, par):
    """Sudarshana: a sharp-toothed engraved disc with flame tongues."""
    rot = lambda o: (setattr(o, 'rotation_euler', (math.pi / 2, 0, 0)), setattr(o, 'parent', par))
    rot(lathe([(.6, -.02), (.62, -.05), (.68, -.055), (.7, -.035), (.84, -.035), (.86, -.06), (.92, -.06), (1.0, -.012), (1.0, .012), (.92, .06), (.86, .06), (.84, .035), (.7, .035), (.68, .055), (.62, .05), (.6, .02), (.6, -.02)], (0, 0, 0), M.gold, 128, 0))
    rot(lathe([(0, -.13), (.05, -.125), (.1, -.09), (.13, -.09), (.15, -.06), (.24, -.045), (.26, -.02), (.26, .02), (.24, .045), (.15, .06), (.13, .09), (.1, .09), (.05, .125), (0, .13)], (0, 0, 0), M.gold, 96, 0))
    g = Geo(); D3 = lambda rr, a, y=0: (rr * math.cos(a), y, rr * math.sin(a))
    for i in range(40):
        a = i * math.tau / 40; b = len(g.v); g.v += [D3(.97, a - .075), D3(.97, a + .075), D3(1.17, a + .11), D3(.99, a, .035), D3(.99, a, -.035)]; g.f += [(b, b + 2, b + 3), (b + 1, b + 3, b + 2), (b, b + 4, b + 2), (b + 1, b + 2, b + 4)]
    pt = leaf_geo(1, .5, 10, 0, .5, 0)
    for i in range(12):
        a = i * math.tau / 12
        for s in (1, -1): g.put(pt, Euler((0, -a, 0)).to_matrix().to_4x4() @ Matrix.Translation((.24, s * .012, 0)) @ Euler((math.pi / 2 * s, 0, 0)).to_matrix().to_4x4() @ Matrix.Scale(.4, 4))
        g.stick(D3(.24, a + .2618), D3(.63, a + .2618), .016, .016, 8)
    o = obj(mesh(g.v, g.f, M.gold), par=par); md = o.modifiers.new('e', 'EDGE_SPLIT'); md.split_angle = .6
    for i in range(24): a = i * math.tau / 24; q = ball(D3(.77, a, -.04), .022, M.red if i % 2 else M.gold, seg=14); q.parent = par
    q = ball((0, -.12, 0), .055, M.red); q.parent = par; par['F'] = 0
    F = []
    return F
def shot_vishnu(M):
    studio((.015, .05, .2)); a, b = empty((0, .55, 1.75)), empty((0, -.55, .82)); CF = chakra(M, a); conch(M, b); c = camera(48); L = light('POINT', (0, .1, 1.75), 45, (1, .65, .25), .2); s = [sprig(M, .16) for _ in range(9)]
    light('AREA', (-3, -3.5, 4), 260, (1, .85, .65), 2, (0, 0, 1.4)); light('AREA', (3, 1.5, 3.5), 280, (.4, .6, 1), 2, (0, 0, 1.4)); light('AREA', (2.5, -3.5, 1), 60, (1, .7, .5), 2, (0, 0, 1))
    def up(t, p):
        a.rotation_euler = (0, t * 1.6, 0); a.scale = (.86,) * 3; [f.at(t) for f in CF]; b.scale = (.78,) * 3; b.rotation_euler = (.1, .22, -.75 + .5 * p); b.location.z = .84 + .04 * math.sin(t * 2)
        for i, o in enumerate(s): an = i * math.tau / 9 + t * .5; o.location = (1.15 * math.cos(an), .75 * math.sin(an), .55 + .25 * math.sin(an * 2 + t)); o.rotation_euler = (t + i, .5, t * .7)
        look(c, mix((1.5, -5.2, 1.1), (-.5, -4.7, 1.75), S(p)), (0, 0, 1.4))
    return up
def shot_offer(M):
    fl = sanctum(M)
    for o in list(D.objects):                             # a Vishnu shrine: smooth stone with the namam
        if o.type == 'CURVE' and o.data.materials[0] == M.ash or o.data == getattr(M, '_', 0): D.objects.remove(o)
    for o in list(D.objects):
        if o.type == 'MESH' and o.location.z > .39 and len(o.data.materials) and o.data.materials[0] in (M.black, M.red) and (o.location - Vector((0, 1.7, .4))).length < 1.3: D.objects.remove(o)
    lathe([(0, 0), (.62, 0), (.64, .08), (.46, .16), (.42, .3), (.52, .4), (.62, .46), (.62, .56), (0, .56)], (0, 1.7, .4), M.gold)
    st = ball((0, 1.7, 1.42), .5, M.black, (.88, .8, 1.05), 64); y = lambda x, z: 1.7 - .4 * math.sqrt(max(0, 1 - (x / .44) ** 2 - ((z - 1.42) / .525) ** 2)) - .008
    U = [(-.13, 1.72), (-.125, 1.6), (-.115, 1.45), (-.08, 1.33), (0, 1.28), (.08, 1.33), (.115, 1.45), (.125, 1.6), (.13, 1.72)]; tube([(x, y(x, z), z) for x, z in U], .024, M.ash); tube([(0, y(0, z), z) for z in (1.36, 1.45, 1.55, 1.65, 1.74)], .02, M.red)
    g = Geo(); b = leaf_geo()
    for i in range(80): a = i * math.tau / 80; g.put(b, Matrix.Translation((.5 * math.cos(a), 1.62 + .5 * math.sin(a), 1.04 + .07 * math.sin(i * 1.7))) @ Euler((R.uniform(-1, 1), R.uniform(-.6, .6), a + R.uniform(-.8, .8))).to_matrix().to_4x4() @ Matrix.Scale(.17, 4))
    obj(mesh(g.v, g.f, M.tleaf)); H = [leaf(M, R.uniform(.16, .22)) for _ in range(16)]; Q = [(R.uniform(-.75, .75), R.uniform(.75, 1.15), R.random()) for _ in H]; hero = leaf(M, .3); c = camera(46, 1.6); light('AREA', (0, -1.5, 3), 40, (1, .8, .55), 1.5, (0, 1.7, 1.4))
    def up(t, p):
        for f in fl: f.at(t)
        for i, (o, (x, yy, ph)) in enumerate(zip(H, Q)): u = (t * .3 + ph) % 1; o.location = (x + .12 * math.sin(t * 2 + i), yy, 3.1 - 2.6 * u); o.rotation_euler = (t * 1.5 + i, t + i, t * .8)
        k = S(p / .75); hero.location = (-.1 + .15 * math.sin((1 - k) * 7), .95, 2.5 - 1.42 * k); hero.rotation_euler = ((1 - k) * 4, -.2 + (1 - k), .3 + (1 - k) * 3)
        look(c, mix((.7, -2.7, 2.0), (-.15, -1.75, 1.5), S(p)), (0, 1.5, 1.45), (0, 1.2, 1.4))
    return up
class Scale:
    H, A = 2.55, .92
    def __init__(s, M):
        lathe([(0, 0), (.62, 0), (.64, .07), (.4, .13), (.16, .22), (.08, .4), (.07, 1.1), (.12, 1.16), (.07, 1.22), (.06, 2.4), (.12, 2.48), (.06, 2.6), (.04, 2.75), (.09, 2.84), (0, 2.95)], (0, .1, 0), M.gold)
        s.b = empty((0, 0, s.H)); g = Geo(); P = [(x / 10 * s.A, 0, .07 * math.cos(x / 10 * 4.7)) for x in range(-10, 11)]; [g.stick(a, b, .035, .035, 10) for a, b in zip(P, P[1:])]; obj(mesh(g.v, g.f, M.gold), par=s.b); s.p = []
        for sx in (-1, 1): q = ball((sx * s.A, 0, 0), .06, M.gold); q.parent = s.b
        for _ in (0, 1):
            e = empty(); o = lathe([(0, -.02), (.4, .0), (.56, .07), (.6, .13), (.585, .14), (.54, .09), (.38, .025), (0, .01)], (0, 0, 0), M.gold, 72); o.parent = e; g = Geo(); [g.stick((.585 * math.cos(a), .585 * math.sin(a), .13), (0, 0, 1.5), .008, .008, 5) for a in (1.57, 3.6, 5.8)]; obj(mesh(g.v, g.f, M.gold), par=e); s.p.append(e)
    def at(s, th, t):
        s.b.rotation_euler = (0, th, 0)
        for e, sx in zip(s.p, (-1, 1)): e.location = (sx * s.A * math.cos(th), 0, s.H - sx * s.A * math.sin(th) - 1.5); e.rotation_euler = (0, .02 * math.sin(t * 2.5), 0)
def krishna(M, par):
    """Krishna shown by his emblems: crown, peacock feather and flute on a cushion."""
    q = ball((0, 0, .13), .4, M.maroon, (1, 1, .3)); q.parent = par; r = empty((0, 0, .22), par); r.scale = (.92,) * 3
    lathe([(.25, 0), (.27, .02), (.26, .08), (.28, .1), (.25, .16), (.24, .26), (.19, .38), (.12, .48), (.05, .54), (.07, .59), (.03, .64), (0, .7)], (0, 0, 0), M.gold).parent = r
    for i in range(14): a = i * math.tau / 14; b = ball((.275 * math.cos(a), .275 * math.sin(a), .05), .022, M.red if i % 2 else M.pearl, seg=12); b.parent = r
    for i in range(9): a = i * math.tau / 9; b = obj(mesh(*leaf_geo(.2, .12, 8, 0, .2, 0), M.gold), (.27 * math.cos(a), .27 * math.sin(a), .1), r); b.rotation_euler = (0, -1.45, a)
    f = empty((.07, -.16, .3), r); f.rotation_euler = (.12, .32, 0); g = Geo(); g.stick((0, 0, 0), (0, 0, .5), .008, .005, 6)
    for i in range(46):
        u = i / 45; z = .12 + .5 * u; w = .16 * math.sin(math.pi * min(1, .1 + .9 * u)) ** .7
        for sx in (-1, 1): g.stick((0, 0, z), (sx * w, 0, z + .1 * (1 - .3 * u)), .004, .002, 4)
    obj(mesh(g.v, g.f, mat('barb', (.03, .28, .1), .35, .5)), par=f)
    for k, (sx, sz, col) in enumerate([(.115, .14, (.45, .5, .04)), (.09, .11, (.5, .2, .03)), (.066, .08, (.0, .38, .5)), (.04, .05, (.01, .015, .2))]): b = ball((0, -.006 * k, .52), 1, mat(f'eye{k}', col, .25, .4), (sx, .012, sz), 32); b.parent = f
    fl = empty((0, -.4, .235), par); fl.rotation_euler = (0, .1, .12); g = Geo(); g.stick((-.42, 0, 0), (.42, 0, 0), .026, .026, 16); obj(mesh(g.v, g.f, M.wood), par=fl)
    for x in (-.36, -.2, .3): O.mesh.primitive_torus_add(location=(x, 0, 0), rotation=(0, math.pi / 2, 0), major_radius=.028, minor_radius=.007); b = add(cur(), M.gold); b.parent = fl
def scalehall(M):
    studio((.16, .03, .06)); s = Scale(M); krishna(M, s.p[0])
    for x in (-2.1, 2.1): lathe([(0, 0), (.42, 0), (.42, .3), (.3, .4), (.25, 3.6), (.42, 3.9), (.5, 4.2), (0, 4.2)], (x, 2.4, 0), M.stone, 24); light('POINT', (x * .7, 1.6, .6), 28, (1, .45, .15), .2)
    light('AREA', (-3, -3.5, 4.5), 250, (1, .82, .6), 2, (0, 0, 1.3)); light('AREA', (3, 1.8, 3.5), 200, (.75, .5, 1), 2, (0, 0, 1.4)); light('AREA', (1.5, -4.5, 1.2), 60, (1, .75, .5), 2, (0, 0, 1.2)); return s
TILT = -.27
def shot_gold(M):
    s = scalehall(M); c = camera(44); P = []
    for i in range(120): a = i * 2.4; r = .42 * ((i % 30) / 30) ** .5; P.append((coin(M, .1), r * math.cos(a), r * math.sin(a), .05 + (i // 30) * .055 * (1.4 - r) + R.uniform(0, .03) + .16 * (i / 120) * (1 - r / .5), .25 + i * .03, R.uniform(-.35, .35), R.uniform(-.35, .35)))
    for q in P: q[0].parent = s.p[1]
    def up(t, p):
        s.at(TILT + .012 * math.sin(t * 17) * (.25 < t < 4), t)
        for o, x, y, z, t0, a, b in P: k = min(1, max(0, (t - t0) / .45)); o.location = (x, y, z + 2.6 * (1 - k * k)); o.rotation_euler = (a + (1 - k) * 9, b + (1 - k) * 5, 0); o.hide_render = t < t0
        look(c, mix((-1.4, -8.6, 1.7), (.7, -7.1, 2.3), S(p)), mix((0, 0, 1.5), (.12, 0, 1.55), S(p)))
    return up
def shot_leaf(M):
    s = scalehall(M); c = camera(44); l = leaf(M, .42); l.parent = s.p[1]; G = light('POINT', (0, 0, .5), 0, (.75, 1, .35), .12); G.parent = s.p[1]
    def up(t, p):
        k = S(t / 1.45); u = max(0, t - 1.45); th = TILT * (1 - S(u / .75)) + (.07 * math.exp(-u * 2) * math.sin(u * 7) if u > .4 else 0); s.at(th, t); l.location = (-.2 + .28 * math.sin((1 - k) * 8), -.05, .08 + 1.7 * (1 - k)); l.rotation_euler = ((1 - k) * 2.5, -.12, .2 + (1 - k) * 4); G.data.energy = 12 * S(u / .4)
        look(c, mix((1.9, -4.0, 2.8), (.1, -8.0, 1.85), S(p * 1.15)), mix((.8, 0, 1.75), (0, 0, 1.5), S(p * 1.15)))
    return up
def shot_devotion(M):
    s = scalehall(M); s.at(0, 0); c = camera(62, .7); l = leaf(M, .5); l.parent = s.p[1]; l.location = (-.24, -.05, .08); l.rotation_euler = (0, -.1, .15); G = light('POINT', (s.A, -.05, 1.6), 5, (.9, 1, .5), .1); D0 = [ball((0, 0, 0), .009, M.warm, seg=8) for _ in range(40)]
    for i in range(60): a = i * 2.4; r = .3 + 1.3 * (i / 60) ** .5; o = coin(M, .11); o.location = (s.A + r * math.cos(a), .9 + .5 * r * math.sin(a), .03 + R.uniform(0, .05)); o.rotation_euler = (R.uniform(-.4, .4), R.uniform(-.4, .4), 0)
    def up(t, p):
        G.data.energy = 5 + 9 * S(p * 1.4)
        for i, o in enumerate(D0): u = (t * .22 + i * .618) % 1; a = i * 2.4 + t * .5; r = .12 + .35 * ((i * .37) % 1); o.location = (s.A + r * math.cos(a), r * math.sin(a), 1.12 + 1.1 * u); o.scale = (math.sin(u * math.pi) + .01,) * 3
        a = -.7 + 1.1 * p; d = 2.5 - .75 * S(p); look(c, (s.A + d * math.sin(a), -d * math.cos(a), 2.75 - .3 * p), (s.A, 0, 1.12), (s.A, -.05, 1.16))
    return up
def shot_water(M):
    T, F = courtyard(M, False); W = lota(M); w = Pour(M); c = camera(46, 2.2)
    def up(t, p):
        k = S(t / .8); sway(T, t); [f.at(t) for f in F]; tip = 1.75 * k; W.location = (.95, -.5, 2.95); W.rotation_euler = (0, -tip, 0); m = Vector((-.25, 0, -.02)); m.rotate(W.rotation_euler); a = W.location + m; w.at(t, a, 1.72, -1.35, min(1, max(0, (t - .6) / .35)))
        look(c, mix((-1.1, -5.6, 2.6), (.7, -4.9, 2.9), S(p)), mix((.3, 0, 2.3), (.35, -.1, 2.4), p), (.2, -.4, 2.2))
    return up
def shot_thanks(M):
    T, F = courtyard(M, False); c = camera(40, 2.5); D0 = [ball((0, 0, 0), .011, M.warm, seg=8) for _ in range(36)]
    def up(t, p):
        sway(T, t + 3); [f.at(t) for f in F]; a = -.75 + 1.0 * p; d = 4.4 - .9 * S(p)
        for i, o in enumerate(D0): u = (t * .16 + i * .618) % 1; b = i * 2.4 + t * .35; r = .4 + .5 * ((i * .37) % 1); o.location = (r * math.cos(b), r * math.sin(b), 1.6 + 1.7 * u); o.scale = (math.sin(u * math.pi) + .01,) * 3
        look(c, (d * math.sin(a), -d * math.cos(a), 1.9 + .75 * p), (0, 0, 2.05), (0, -.3, 2.1))
    return up
def shot_end(M):
    T, F = courtyard(M); c = camera(36); E = [diya(M, (1.45 * math.cos(a), -1.6 + 1.45 * math.sin(a), 0), .75, 3, i) for i, a in enumerate([k * math.tau / 14 for k in range(14)])]
    def up(t, p):
        sway(T, t + 6); [f.at(t + 6) for f in F]
        for i, f in enumerate(E): f.at(t + 6, max(.001, S((t - i * .09) / .3)))
        look(c, mix((-.3, -4.6, 2.3), (.3, -7.2, 3.1), S(p)), mix((0, 0, 1.6), (0, -.2, 1.35), p))
    return up
def shot_plants(M):
    T, F = courtyard(M, False); c = camera(40, 2.8)
    for i in range(9): x = -2.6 + i * .62; y = -2.5 + .35 * (i % 2); lathe([(0, 0), (.13, 0), (.2, .26), (.225, .26), (.225, .31), (.19, .31), (.18, .26), (0, .26)], (x, y, 0), M.clay, 32); plant(M, (x, y, .26), .38 + .1 * (i % 3), 6, i + 50, M.wleaf, .22, False)
    def up(t, p): sway(T, t); [f.at(t) for f in F]; look(c, mix((-2.2, -4.6, 1.0), (.7, -4.9, 1.45), S(p)), mix((-1.5, -2.2, .5), (.1, 0, 1.6), S(p)), mix((-1.5, -2.5, .5), (0, -.3, 2), S(p)))
    return up
def shot_feet(M):
    """Lakshmi's golden footprints walk to the open door."""
    T, F = courtyard(M); c = camera(36); foot = []
    gm = mat('footgold', (1, .5, .08), .3, .6, Emission_Color=(1, .42, .05, 1), Emission_Strength=.12)
    for i in range(11):
        sx = 1 if i % 2 else -1; y = -3.3 + i * .5; r = empty((1.05 + sx * .13 - .02 * i, y, .02)); r['s'] = i
        out = [(-.03, -.2), (-.062, -.17), (-.07, -.11), (-.058, -.04), (-.05, .02), (-.066, .08), (-.074, .125), (-.05, .16), (0, .172), (.05, .158), (.078, .12), (.082, .06), (.072, -.02), (.068, -.1), (.058, -.17), (.025, -.202)]
        c2 = D.curves.new('sole', 'CURVE'); c2.dimensions = '2D'; c2.fill_mode = 'BOTH'; c2.extrude = .006; c2.bevel_depth = .006; c2.bevel_resolution = 3; sp = c2.splines.new('NURBS'); sp.points.add(len(out) - 1); sp.use_cyclic_u = True
        for q, (x, yy) in zip(sp.points, out): q.co = (x * -sx, yy, 0, 1)
        q = D.objects.new('sole', c2); bpy.context.collection.objects.link(q); c2.materials.append(gm); q.parent = r
        for x, yy, w in ((-.052, .2, .027), (-.012, .213, .019), (.022, .205, .017), (.051, .186, .0155), (.075, .16, .014)): q = ball((x * -sx, yy, 0), 1, gm, (w, w * 1.2, .012), 16); q.parent = r
        L = light('POINT', (0, 0, .25), 0, (1, .6, .2), .1); L.parent = r; foot.append((r, L))
    D0 = [ball((0, 0, 0), .011, M.warm, seg=8) for _ in range(30)]
    def up(t, p):
        sway(T, t); [f.at(t) for f in F]; h = p * 13
        for i, (r, L) in enumerate(foot): k = S((h - i) / .9); r.scale = (max(.001, k * (1 + .25 * math.sin(k * math.pi))),) * 3; L.data.energy = 1.3 * k * math.exp(-max(0, h - i - 1) * .35)
        for i, o in enumerate(D0): u = (t * .5 + i * .618) % 1; o.location = (1.0 + .5 * math.sin(i * 2.4), -3.3 + min(h, 10) * .5 - .9 * ((i * .37) % 1), .05 + .8 * u); o.scale = (math.sin(u * math.pi) + .01,) * 3
        look(c, mix((1.7, -5.8, 1.15), (1.45, -3.9, 1.5), S(p)), mix((1.05, -2.6, .1), (.75, 2.2, .7), S(p)))
    return up
def shot_crown(M):
    s = scalehall(M); s.at(TILT, 0); c = camera(58, 1.8); D0 = [ball((0, 0, 0), .009, M.warm, seg=8) for _ in range(30)]
    def up(t, p):
        s.at(TILT, t); q = s.p[0].location; a = -.75 + 1.1 * S(p); d = 3.6 - .5 * p; look(c, (q[0] + d * math.sin(a), -d * math.cos(a), q[2] + 1.0 - .35 * p), (q[0], 0, q[2] + .5), (q[0], -.2, q[2] + .5))
        for i, o in enumerate(D0): u = (t * .25 + i * .618) % 1; b = i * 2.4 + t * .4; o.location = (q[0] + .55 * math.cos(b), .55 * math.sin(b), q[2] + .1 + 1.2 * u); o.scale = (math.sin(u * math.pi) + .01,) * 3
    return up
def shot_wealth(M):
    """A tipping pot spills its gold while the light fades."""
    studio((.16, .03, .06)); c = camera(46); pot = empty((-.55, 0, .02)); o = lathe([(0, 0), (.25, .01), (.5, .16), (.6, .42), (.52, .68), (.34, .82), (.32, .9), (.44, .98), (.42, .985), (.3, .9), (.32, .82), (.49, .67), (.56, .42), (.47, .18), (0, .05)], (0, 0, 0), M.gold, 80); o.parent = pot; A = light('AREA', (-2.5, -3.5, 4), 330, (1, .8, .55), 2, (0, 0, .5)); B = light('AREA', (3, 2, 3), 220, (1, .5, .3), 2, (0, 0, .5)); P = []
    for i in range(110): a = R.uniform(-.62, .62); P.append((coin(M, .11), a, R.uniform(.55, 2.3), .15 + i * .014, R.uniform(.02, .12), R.uniform(-.25, .25), R.uniform(0, 6)))
    def up(t, p):
        k = S(t / .7); pot.rotation_euler = (0, 1.42 * k, 0); pot.location = (-.75, 0, .02 + .5 * k); m = Vector((0, 0, .95)); m.rotate(pot.rotation_euler); m += pot.location
        for o, a, d, t0, z, tl, w in P:
            u = min(1, max(0, (t - t0) / .62)); o.hide_render = t < t0; e = 1 - (1 - u) ** 2; o.location = (m.x + d * e * math.cos(a), d * e * math.sin(a) - .3 * e, max(z, m.z + .35 * u - (m.z + .35 - z) * u * u)); o.rotation_euler = (tl + (1 - u) * 8, tl + (1 - u) * 6, w)
        f = 1 - .75 * S((p - .62) / .38); A.data.energy = 330 * f; B.data.energy = 220 * f; look(c, mix((.2, -5.5, 1.5), (.5, -5.2, 2.1), S(p)), mix((-.2, 0, .6), (.05, -.1, .4), S(p)))
    return up
def shot_nature(M):
    """A tulasi sprout grows out of the soil towards the sun."""
    world((1, 1, 1), 1); sky([(1, .72, .35), (.7, .75, .6), (.2, .42, .75)], .9); home_soil = ball((0, 0, -3.95), 4, M.soil, (1, 1, 1), 96); [setattr(b, 'co', b.co * (1 + .012 * noise.noise(b.co * 3))) for b in home_soil.data.vertices]
    for i in range(70): a = i * 2.4; r = .5 + 3 * (i / 70) ** .6; plant(M, (r * math.cos(a), r * math.sin(a) + .6, math.sqrt(max(0, 16 - (r * math.cos(a)) ** 2 - (r * math.sin(a) + .6) ** 2)) - 3.99), R.uniform(.12, .3), 4, i, M.wleaf, .16, False) if i % 2 else None
    T = plant(M, (0, 0, .03), 1.25, 11, 5); c = camera(42, 2.6); light('SUN', (3, 6, 4), 4.5, (1, .7, .35), .03, (0, 0, .5)); light('AREA', (-2.5, -4, 3), 170, (1, .92, .8), 3, (0, 0, .7)); D0 = [ball((0, 0, 0), .011, M.warm, seg=8) for _ in range(36)]
    def up(t, p):
        g = S(p / .8); T.scale = (.04 + .96 * g ** 1.3, .04 + .96 * g ** 1.3, .04 + .96 * g); T.rotation_euler = (.03 * math.sin(t * 1.6), .03 * math.sin(t * 1.3), (1 - g) * -1.2)
        for i, o in enumerate(D0): u = (t * .3 + i * .618) % 1; b = i * 2.4 + t; o.location = (.6 * math.cos(b) * (1 - .4 * u), .6 * math.sin(b) * (1 - .4 * u), 1.7 * u); o.scale = (g * math.sin(u * math.pi) + .01,) * 3
        look(c, mix((.6, -2.4, .55), (-.4, -4.3, 1.0), S(p)), mix((0, 0, .2), (0, 0, .85), S(p)))
    return up
def shot_splash(M):
    T, F = courtyard(M, False); W = lota(M); w = Pour(M); c = camera(58, 2)
    def up(t, p):
        sway(T, t + 7); [f.at(t) for f in F]; W.location = (.95, -.5, 2.95); W.rotation_euler = (0, -1.75 - .05 * math.sin(t * 3), 0); m = Vector((-.25, 0, -.02)); m.rotate(W.rotation_euler); w.at(t + 2, W.location + m, 1.72, -1.35)
        look(c, mix((.1, -3.0, 2.15), (.9, -3.3, 2.6), S(p)), mix((.3, -.45, 1.75), (.35, -.4, 2.2), S(p)))
    return up
if __name__ == '__main__': run(globals(), tmats)
