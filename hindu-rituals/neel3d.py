"""3D shots for the Neelakantha video. Same command line as scene3d.py. PCT=150 renders 1080x1920."""
from nandi3d import *
from nandi3d import _timed
HERE = os.path.dirname(os.path.abspath(__file__)); V3 = Vector
def nmat(name):
    m = D.materials.new(name); m.use_nodes = True; return m, m.node_tree, m.node_tree.nodes['Principled BSDF']
def smoke(name, col, k=1.0, dens=1.0, scale=2.4):
    """Soft drifting smoke on camera-facing cards: self-lit, so it stays free of render noise."""
    m = D.materials.new(name); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new
    def ma(op, a, b=0., c=0.): n = N('ShaderNodeMath'); n.operation = op; [L(q, n.inputs[i]) if hasattr(q, 'links') else setattr(n.inputs[i], 'default_value', q) for i, q in enumerate((a, b, c))]; return n.outputs[0]
    uv = N('ShaderNodeTexCoord'); oi = N('ShaderNodeObjectInfo'); mp = N('ShaderNodeMapping'); L(uv.outputs['UV'], mp.inputs[0]); cb = N('ShaderNodeCombineXYZ'); L(ma('MULTIPLY', oi.outputs['Random'], 37.), cb.inputs[0]); L(ma('MULTIPLY', oi.outputs['Random'], 91.), cb.inputs[1]); L(cb.outputs[0], mp.inputs['Location'])
    ns = N('ShaderNodeTexNoise'); ns.noise_dimensions = '4D'; ns.inputs['Scale'].default_value = scale; ns.inputs['Detail'].default_value = 6; ns.inputs['Distortion'].default_value = .7; L(mp.outputs[0], ns.inputs['Vector']); tv = N('ShaderNodeValue'); tv.name = 'TIME'; L(tv.outputs[0], ns.inputs['W'])
    vs = N('ShaderNodeVectorMath'); vs.operation = 'DISTANCE'; vs.inputs[1].default_value = (.5, .5, 0); L(uv.outputs['UV'], vs.inputs[0]); fo = N('ShaderNodeMapRange'); fo.interpolation_type = 'SMOOTHSTEP'; L(vs.outputs['Value'], fo.inputs[0]); fo.inputs[1].default_value = .5; fo.inputs[2].default_value = .08
    nr = N('ShaderNodeMapRange'); nr.interpolation_type = 'SMOOTHSTEP'; L(ns.outputs[0], nr.inputs[0]); nr.inputs[1].default_value = .36; nr.inputs[2].default_value = .72; sp = N('ShaderNodeSeparateColor'); L(oi.outputs['Color'], sp.inputs[0]); f = ma('MINIMUM', ma('MULTIPLY', ma('MULTIPLY', ma('MULTIPLY', fo.outputs[0], nr.outputs[0]), sp.outputs[0]), dens), 1.)
    em = N('ShaderNodeEmission'); em.inputs[1].default_value = k; ra = N('ShaderNodeValToRGB'); e = ra.color_ramp.elements; e[0].position = .35; e[0].color = (*[q * .25 for q in col], 1); e[1].position = .75; e[1].color = (*col, 1); L(ns.outputs[0], ra.inputs[0]); L(ra.outputs[0], em.inputs[0])
    tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); L(f, mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); o = N('ShaderNodeOutputMaterial'); L(mx.outputs[0], o.inputs[0]); return m
class Puffs:
    def __init__(s, m, n):
        O.mesh.primitive_plane_add(size=1); a = cur(); add(a, m, False); me = a.data; D.objects.remove(a); s.m = m; s.o = [obj(me) for _ in range(n)]; bpy.context.scene.cycles.transparent_max_bounces = 128
        for o in s.o: o.visible_shadow = o.visible_diffuse = o.visible_glossy = False
    def at(s, t, c, fn):
        """fn(i) -> location, size, opacity 0..1. Call after look()."""
        s.m.node_tree.nodes['TIME'].outputs[0].default_value = t * .35
        for i, o in enumerate(s.o): p, z, a = fn(i); o.location = p; o.scale = (z,) * 3; o.rotation_euler = c.rotation_euler; o.color = (max(0, a), 0, 0, 1); o.hide_render = a < .01
H = lambda i, k=1.: (i * .618034 * k + .137 * k) % 1               # well-spread pseudo-random numbers
def kmats(M):
    nmats(M); M.flow = mat('flow', (.72, .88, 1), .06, 0, Transmission_Weight=.25, IOR=1.33, Emission_Color=(.55, .82, 1, 1), Emission_Strength=.60, Coat_Weight=1); M.copper = mat('copper', (.78, .27, .12), .2, 1, bump=.08, scale=22)
    m, t, b = nmat('poison'); N, L = t.nodes.new, t.links.new; b.inputs['Base Color'].default_value = (.004, .010, .05, 1); b.inputs['Roughness'].default_value = .06; b.inputs['Coat Weight'].default_value = 1; co = N('ShaderNodeTexCoord'); ns = N('ShaderNodeTexNoise'); ns.noise_dimensions = '4D'; ns.inputs['Scale'].default_value = 1.15; ns.inputs['Detail'].default_value = 3; ns.inputs['Distortion'].default_value = 1.1; tv = N('ShaderNodeValue'); tv.name = 'TIME'; L(tv.outputs[0], ns.inputs['W']); L(co.outputs['Object'], ns.inputs['Vector'])
    ra = N('ShaderNodeValToRGB'); e = ra.color_ramp.elements; e[0].position = .40; e[0].color = (0, 0, 0, 1); e[1].position = .62; e[1].color = (0, 0, 0, 1); e.new(.48).color = (.0, .05, .5, 1); e.new(.51).color = (.08, .6, 1, 1); e.new(.54).color = (.0, .05, .5, 1); L(ns.outputs[0], ra.inputs[0]); L(ra.outputs[0], b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value = 1.6; M.poison = m
    M.mist = smoke('mist', (.75, .88, 1), .9, .55); M.fume = smoke('fume', (.03, .20, .95), 1.0, 1.35); M.soot = smoke('soot', (.012, .022, .07), 1, 1.8); M.steam = smoke('steam', (.85, .93, 1), .8, .5); return M
def halo(M, loc, r, col, k=1.):
    """Soft disc of light with faint rays behind the head."""
    m = D.materials.new('halo'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; uv = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (-.5, -.5, 0); L(uv.outputs['UV'], mp.inputs[0]); g = N('ShaderNodeVectorMath'); g.operation = 'LENGTH'; L(mp.outputs[0], g.inputs[0]); ra = N('ShaderNodeValToRGB'); ra.color_ramp.interpolation = 'EASE'; e = ra.color_ramp.elements; e[0].color = (.75,) * 3 + (1,); e[1].position = .5; e[1].color = (0, 0, 0, 1); e.new(.20).color = (.50,) * 3 + (1,); e.new(.225).color = (.95,) * 3 + (1,); e.new(.25).color = (.34,) * 3 + (1,); L(g.outputs['Value'], ra.inputs[0])
    gr = N('ShaderNodeTexGradient'); gr.gradient_type = 'RADIAL'; L(mp.outputs[0], gr.inputs[0]); w = N('ShaderNodeMath'); w.operation = 'MULTIPLY'; w.inputs[1].default_value = math.tau * 28; L(gr.outputs['Fac'], w.inputs[0]); sn = N('ShaderNodeMath'); sn.operation = 'SINE'; L(w.outputs[0], sn.inputs[0]); mr = N('ShaderNodeMapRange'); mr.inputs[1].default_value = -1; mr.inputs[3].default_value = .62; mr.inputs[4].default_value = 1.; L(sn.outputs[0], mr.inputs[0]); f = N('ShaderNodeMath'); f.operation = 'MULTIPLY'; f.use_clamp = True; L(ra.outputs[0], f.inputs[0]); L(mr.outputs[0], f.inputs[1]); em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); em.inputs[1].default_value = k; tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); L(f.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); o = N('ShaderNodeOutputMaterial'); L(mx.outputs[0], o.inputs[0])
    O.mesh.primitive_plane_add(size=2 * r, location=loc, rotation=(math.pi / 2, 0, 0)); q = add(cur(), m, False); q.visible_shadow = q.visible_diffuse = q.visible_glossy = False; return q
def tick(M, t): M.poison.node_tree.nodes['TIME'].outputs[0].default_value = t * .5
CLOSE = dict(shiva_drink=(.12, .95), shiva_bless=(.97, .22), father_hurt=(.42, .12))       # how far the eyelids are shut in the first and last pose (people/cast.py)
def fix_lashes(o, who):
    """Upper lashes swing down with the closing lids."""
    kb = o.data.shape_keys.key_blocks; n = len(o.data.vertices); par = list(range(n))
    def root(i):
        while par[i] != i: i = par[i]
        return i
    for e in o.data.edges: a, b = map(root, e.vertices); par[a] = b
    G = {}; [G.setdefault(root(i), []).append(i) for i in range(n)]
    def get(k): a = np.zeros(n * 3, np.float32); k.data.foreach_get('co', a); return a.reshape(-1, 3)
    base = get(kb['Basis']); up = [np.array(g) for g in G.values()]; mid = lambda g: base[g].mean(0); up = [g for g in up if any((mid(g)[0] > 0) == (mid(h)[0] > 0) and mid(g)[2] > mid(h)[2] + 1e-4 for h in up)]; d0 = None
    for i, k in enumerate(['Basis', 'K1', 'K2', 'K3', 'K4']):
        c = CLOSE[who][0] + (CLOSE[who][1] - CLOSE[who][0]) * i / 4; q = get(kb[k]); new = q.copy(); th = 1.75 * S((c - .1) / .85)
        for g in up:
            P = q[g]
            for j, v in zip(g, P):
                near = P[np.abs(P[:, 0] - v[0]) < .0035]; b = near[np.argmax(near[:, 1])]; w = v - b; new[j] = b + np.array([w[0], w[1] * math.cos(th) - w[2] * math.sin(th) * 1., w[1] * math.sin(th) + w[2] * math.cos(th)]) * (1 - .25 * min(1, c))
        if i == 0: d0 = new - q
        kb[k].data.foreach_set('co', new.astype(np.float32).ravel())
    for k in ('nod', 'yaw', 'breath'):
        if k in kb: kb[k].data.foreach_set('co', (get(kb[k]) + d0).astype(np.float32).ravel())
    o.data.vertices.foreach_set('co', get(kb['Basis']).ravel())
class Cast(Person):
    """A Person plus clones that share the same pose, throat control and palm tracking."""
    def __init__(s, M, who, loc, face, k=1.6, seed=0, clones=()):
        old = set(D.objects); Person.__init__(s, M, who, loc, face, k, seed); me = [o for o in D.objects if o not in old and o.type == 'MESH']; s.me = me; s.cl = []; s.body = next(o for o in me if '_body' in o.name); who in CLOSE and [fix_lashes(o, who) for o in me if 'lash' in o.name]
        for p, f in clones:
            e = empty(p); e.rotation_euler = (0, 0, f); e.scale = (k,) * 3; r = empty(par=e); r.rotation_euler = (0, 0, math.pi / 2); s.cl.append((e, f))
            for o in me: q = o.copy(); bpy.context.collection.objects.link(q); q.parent = r
        s.th = [n for o in me for m in o.data.materials if m for n in m.node_tree.nodes if n.name == 'THROAT']; s.loc = V3(loc); s.sc = k
        kb = s.body.data.shape_keys.key_blocks; n = len(s.body.data.vertices); s.K = []
        for q in [b.name for b in kb if b.name == 'Basis' or b.name[1:].isdigit()]: a = np.zeros(n * 3, np.float32); kb[q].data.foreach_get('co', a); s.K.append(a.reshape(-1, 3))
        for m in {m for o in me for m in o.data.materials if m and m.name.startswith('skin_shiva')}:   # Shiva's skin: ash-smeared, bluish
            for n in m.node_tree.nodes:
                if n.type == 'MIX' and n.blend_type == 'MULTIPLY': n.inputs[7].default_value = (.255, .43, .80, 1)
    def throat(s, v): [setattr(n.outputs[0], 'default_value', v) for n in s.th]
    def pick(s, k, centre, r): s.ids = np.where(np.linalg.norm(s.K[k] - np.array(centre), axis=1) < r)[0]; return s
    def world(s, p, face=None): R_ = Matrix.Rotation(s.face + math.pi / 2, 3, 'Z'); return s.o.location + R_ @ V3(p) * s.sc
    def palm(s, u): m_ = len(s.K) - 1; u = min(1, max(0, u)) * m_; i = min(m_ - 1, int(u)); a = s.K[i][s.ids].mean(0); b = s.K[i + 1][s.ids].mean(0); return s.world(a + (b - a) * (u - i))
def stars(M, n=420, y=34, seed=4):
    r = random.Random(seed); st = Geo(); oc = ([(0, 0, -1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1)], [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)])
    for _ in range(n): st.put(oc, Matrix.Translation((r.uniform(-26, 26), y, r.uniform(-6, 38))) @ Matrix.Scale(r.uniform(.02, .06), 4))
    return obj(mesh(st.v, st.f, M.moon))
def grid(fn, x0, x1, y0, y1, nx, ny, m):
    X, Y = np.meshgrid(np.linspace(x0, x1, nx), np.linspace(y0, y1, ny), indexing='ij'); Z = fn(X, Y); v = np.stack([X, Y, Z], -1).reshape(-1, 3); i, j = np.meshgrid(np.arange(nx - 1), np.arange(ny - 1), indexing='ij'); a = (i * ny + j).ravel(); f = np.stack([a, a + ny, a + ny + 1, a + 1], 1)
    me = D.meshes.new('g'); me.from_pydata(v.tolist(), [], f.tolist()); me.materials.append(m); me.polygons.foreach_set('use_smooth', [True] * len(f)); me.update(); return obj(me), X, Y
def ridged(X, Y, sc, oct_=6, seed=1.7):
    out = np.zeros(X.size)
    for q, (x, y) in enumerate(zip(X.ravel(), Y.ravel())):
        p = V3((x * sc, y * sc, seed)); r = 0; a = 1
        for _ in range(oct_): r += a * (1 - abs(noise.noise(p)) * 2) ** 2; p = p * 2.1; a *= .47
        out[q] = r
    return out.reshape(X.shape)
def snow_peaks(M, warm=False):
    """Kailash: a snow field with the great peak behind."""
    ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    def h(X, Y):
        d = np.hypot(X - .2, (Y - 15) * .8); return np.maximum(0, 9.0 - d * 1.15) * ss((Y - 4) / 6) + ridged(X, Y, .30) * (.05 + 1.1 * ss((Y - 4.5) / 6)) - .1
    grid(h, -13, 13, -6, 22, 170, 180, M.snow)
def crescent(M, loc, s):
    mv = [(sx * -1.25 * math.sin(a), 0, 1.25 * math.cos(a)) for a in [k * math.pi / 40 for k in range(41)] for sx in (1, .55)]; mo = obj(mesh(mv, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(40)], M.moon), loc); mo.rotation_euler = (0, -.95, 0); mo.scale = (s,) * 3
# --- the ocean of milk, Mount Mandara and Vasuki
class Sea:
    def __init__(s, M, dark=0., size=(-16, 16, -13, 30), n=(230, 300), swirl=1.):
        m, t, b = nmat('sea'); N, L = t.nodes.new, t.links.new; at = N('ShaderNodeAttribute'); at.attribute_name = 'foam'; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(at.outputs['Fac'], mx.inputs[0]); s.a = mx.inputs[6]; mx.inputs[7].default_value = (.88, .95, 1, 1); L(mx.outputs[2], b.inputs['Base Color']); rr = N('ShaderNodeMapRange'); L(at.outputs['Fac'], rr.inputs[0]); rr.inputs[3].default_value = .07; rr.inputs[4].default_value = .6; L(rr.outputs[0], b.inputs['Roughness'])
        ns = N('ShaderNodeTexNoise'); ns.noise_dimensions = '4D'; ns.inputs['Scale'].default_value = 2.2; ns.inputs['Detail'].default_value = 5; co = N('ShaderNodeTexCoord'); L(co.outputs['Object'], ns.inputs['Vector']); s.t = N('ShaderNodeValue'); L(s.t.outputs[0], ns.inputs['W']); bp = N('ShaderNodeBump'); bp.inputs[0].default_value = .35; bp.inputs[1].default_value = .12; L(ns.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
        s.dark(dark); s.sw = swirl; s.o, s.X, s.Y = grid(lambda X, Y: X * 0, *size, *n, m); s.o.data.attributes.new('foam', 'FLOAT', 'POINT'); s.r = np.hypot(s.X, s.Y) + 1e-6; s.th = np.arctan2(s.Y, s.X)
        r = np.random.default_rng(3); s.w = [(a, k * math.cos(q), k * math.sin(q), math.sqrt(k) * 1.6, ph) for a, k, q, ph in zip(np.geomspace(.11, .022, 12), np.geomspace(.45, 5.2, 12), r.uniform(-1.2, 1.2, 12) - 1.57, r.uniform(0, 6, 12))]
    def dark(s, k): s.a.default_value = (*mix((.17, .42, .52), (.006, .022, .09), k), 1)
    def at(s, t, amp=1., spin=0.):
        s.t.outputs[0].default_value = t * .7; Z = sum(a * np.sin(kx * s.X + ky * s.Y - w * t + ph) for a, kx, ky, w, ph in s.w) * amp; ex = np.exp(-(s.r / 5.5) ** 2) * s.sw; arm = np.sin(4 * s.th + 5.5 * np.log(s.r) + spin * 4) ; Z = Z + ex * (.20 * arm - .42 * np.exp(-(s.r / 2.4) ** 2))
        ch = np.sin(s.X * 3.1 + 2 * np.sin(s.Y * 2.3 + t)) * np.sin(s.Y * 3.7 + 1.7 * np.sin(s.X * 2.9 - t)); foam = np.clip((arm - .35 + .45 * ch) * 1.6, 0, 1) * np.clip(ex * 1.5, 0, 1) + np.clip((Z / max(.05, amp) - .24 + .06 * ch) * 5, 0, 1) * .6 + np.exp(-((s.r - 2.3) / .28) ** 2) * s.sw * (.6 + .4 * ch); me = s.o.data; s.Z = Z
        v = np.stack([s.X, s.Y, Z], -1).astype(np.float32).ravel(); me.vertices.foreach_set('co', v); me.attributes['foam'].data.foreach_set('value', np.clip(foam, 0, 1).astype(np.float32).ravel()); me.update()
def mandara(M):
    m, t, b = nmat('mandara'); N, L = t.nodes.new, t.links.new; ge = N('ShaderNodeNewGeometry'); sp = N('ShaderNodeSeparateXYZ'); L(ge.outputs['Normal'], sp.inputs[0]); ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 3; ns.inputs['Detail'].default_value = 8; co = N('ShaderNodeTexCoord'); L(co.outputs['Object'], ns.inputs['Vector']); ra = N('ShaderNodeValToRGB'); e = ra.color_ramp.elements; e[0].position = .3; e[0].color = (.10, .065, .045, 1); e[1].position = .75; e[1].color = (.40, .27, .17, 1); L(ns.outputs[0], ra.inputs[0])
    mr = N('ShaderNodeMapRange'); L(sp.outputs[2], mr.inputs[0]); mr.inputs[1].default_value = .42; mr.inputs[2].default_value = .66; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(mr.outputs[0], mx.inputs[0]); L(ra.outputs[0], mx.inputs[6]); mx.inputs[7].default_value = (.07, .16, .035, 1); L(mx.outputs[2], b.inputs['Base Color']); b.inputs['Roughness'].default_value = .85; bp = N('ShaderNodeBump'); bp.inputs[0].default_value = .8; bp.inputs[1].default_value = .12; L(ns.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
    v, f = [], []; nz, na = 120, 150
    for i in range(nz + 1):
        u = i / nz; z = -1.2 + 9.6 * u; R0 = 2.25 * (1 - u) ** .62 * (1 - .10 * math.exp(-((z - 1.9) / .9) ** 2)) + .02
        for j in range(na):
            a = j * math.tau / na; p = V3((math.cos(a) * 1.3, math.sin(a) * 1.3, z * .42)); r = 0; k = 1
            for _ in range(6): r += k * ((1 - abs(noise.noise(p)) * 2) ** 2 - .45); p = p * 2.05; k *= .5
            sm = 1 - .75 * math.exp(-((z - 1.75) / .8) ** 2); R1 = R0 * (1 + .26 * r * sm); v.append((R1 * math.cos(a), R1 * math.sin(a), z + .15 * r * sm * u))
    f = [(i * na + j, i * na + (j + 1) % na, i * na + na + (j + 1) % na, i * na + na + j) for i in range(nz) for j in range(na)]; return obj(mesh(v, f, m))
class Vasuki:
    """The great serpent wound round the mountain, its two ends running to the gods and the demons."""
    def __init__(s, M, z, x=1.78, y0=-18., R0=1.95):
        m, t, b = nmat('vasuki'); N, L = t.nodes.new, t.links.new; uv = N('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; mp = N('ShaderNodeMapping'); mp.name = 'SLIDE'; mp.inputs['Scale'].default_value = (150, 16, 1); L(uv.outputs[0], mp.inputs[0]); vo = N('ShaderNodeTexVoronoi'); vo.voronoi_dimensions = '2D'; vo.inputs['Randomness'].default_value = .25; vo.inputs['Scale'].default_value = 1; L(mp.outputs[0], vo.inputs['Vector']); cr = N('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .15; e[0].color = (.55, .40, .08, 1); e[1].position = .55; e[1].color = (.035, .10, .035, 1); L(vo.outputs[0], cr.inputs[0]); L(cr.outputs[0], b.inputs['Base Color']); bp = N('ShaderNodeBump'); bp.invert = True; bp.inputs[0].default_value = .9; bp.inputs[1].default_value = .03; L(vo.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .3; b.inputs['Coat Weight'].default_value = .5; s.mp = mp
        P = []; n1 = 110; zt = z + .95
        for i in range(n1): P.append((-x, y0 + (0 - y0) * i / n1, z))
        for i in range(151): u = i / 150; a = math.pi - u * 3 * math.pi; rr = x + (R0 - x) * math.sin(math.pi * u) ** .3; P.append((rr * math.cos(a), rr * math.sin(a), z + (zt - z) * u - .95 * S((u - .72) / .28) * 1))
        for i in range(1, n1 + 1): P.append((x, 0 + y0 * i / n1, z))
        s.P = np.array(P); s.n = len(P); k = 18; v = np.zeros((s.n, k, 3)); s.r = .108
        for i in range(s.n):
            d = V3(s.P[min(s.n - 1, i + 1)] - s.P[max(0, i - 1)]).normalized(); a = V3((0, 0, 1)).cross(d).normalized(); b2 = d.cross(a)
            for j in range(k): q = j * math.tau / k; v[i, j] = s.P[i] + np.array(a * math.cos(q) + b2 * math.sin(q)) * s.r
        me = mesh([tuple(q) for q in v.reshape(-1, 3)], [(i * k + j, i * k + (j + 1) % k, i * k + k + (j + 1) % k, i * k + k + j) for i in range(s.n - 1) for j in range(k)], m); L_ = np.r_[0, np.cumsum(np.linalg.norm(np.diff(s.P, axis=0), axis=1))]; s.len = L_[-1]; uv = me.uv_layers.new(name='UVMap').data; q = 0
        for i in range(s.n - 1):
            for j in range(k):
                for (a, b3) in ((i, j), (i, j + 1), (i + 1, j + 1), (i + 1, j)): uv[q].uv = (L_[a] / s.len, b3 / k); q += 1
        s.o = obj(me)
    def at(s, d): s.mp.inputs['Location'].default_value = (-d / s.len * 150, 0, 0)
def day_sky(cols=((1, .62, .30), (.62, .60, .72), (.10, .24, .55)), k=.9): world((1, 1, 1), 1); sky(list(cols), k)
def churn_set(M, dark=0., rows=((-2.6, -4.2, -5.8, -7.4),) * 2):
    """Gods on the left end of the serpent, demons on the right, pulling in turn."""
    sea = Sea(M, dark); mt = mandara(M); day_sky(); light('SUN', (6, -7, 7), 3.6, (1, .80, .56), .04, (0, 0, 1.5)); zf = -.95; dv = Cast(M, 'deva_pull', (-1.78, rows[0][0], zf), math.pi / 2, 1.6, 1, [((-1.78, y, zf), math.pi / 2) for y in rows[0][1:]]); az = Cast(M, 'asura_pull', (1.78, rows[1][0], zf), math.pi / 2, 1.7, 2, [((1.78, y, zf), math.pi / 2) for y in rows[1][1:]])
    for q in (dv, az): c0 = q.K[0]; hi = c0[:, 2].max(); y = c0[:, 1].min(); q.pick(0, (0, y + .05, c0[np.argmin(c0[:, 1]), 2]), .12)
    z = (dv.palm(.5).z + az.palm(.5).z) / 2; vs = Vasuki(M, z); dx = dv.palm(.5).x + 1.78, az.palm(.5).x - 1.78; X = [-1.78 - dx[0], 1.78 - dx[1]]
    base = [[V3(q.o.location)] + [V3(e.location) for e, _ in q.cl] for q in (dv, az)]
    def at(t, sp=2.4):
        w = math.sin(t * sp); a, b = .5 + .5 * w, .5 - .5 * w; dv.at(t, a); az.at(t, b); vs.at(-.34 * w); mt.rotation_euler = (0, 0, .30 * w); sea.at(t, 1, .30 * w * .4 + .15 * t)
        for q, x, u, bs in ((dv, X[0], a, base[0]), (az, X[1], b, base[1])):
            for o, p in zip([q.o] + [e for e, _ in q.cl], bs): o.location = (x, p.y - .10 * u, p.z)
    return at, sea, mt, dv, az, z
def shot_churn(M):
    """Gods and demons churn the ocean of milk with Mount Mandara and the serpent Vasuki."""
    at, sea, mt, dv, az, z = churn_set(M); c = camera(25); light('AREA', (-5, -9, 5), 260, (.7, .85, 1), 4, (0, -3, 1)); pf = Puffs(M.mist, 26)
    def up(t, p):
        at(t); look(c, mix((.55, -13.8, 2.9), (-.9, -12.2, 5.4), glide(p)), mix((0, 0, 3.4), (0, 0, 2.7), glide(p))); pf.at(t, c, lambda i: ((2.9 * math.cos(i * 2.4 + t * .2), 2.9 * math.sin(i * 2.4 + t * .2) + .3, .25 + .9 * H(i, 3)), 1.6 + 1.6 * H(i, 7), .55) if i < 16 else ((-9 + 18 * H(i, 5) + t * .3, 14 + 8 * H(i, 2), 1.2 + 1.5 * H(i, 3)), 9, .5))
    return up
def pull_shot(side):
    def f(M):
        at, sea, mt, dv, az, z = churn_set(M, 0, ((-4.0, -5.4, -6.8), (-4.0, -5.4, -6.8))); s = -1 if side == 0 else 1; c = camera(34, 2.0); light('AREA', (s * .3, -2.2, 3.4), 85, (1, .82, .6) if side == 0 else (1, .55, .35), 1.2, (s * 1.78, -4.2, 1.4)); light('AREA', (s * 4.2, -6.6, 3.5), 150, (.6, .78, 1), 1.6, (s * 1.78, -4.4, 1.4)); spr = [ball((0, 0, 0), .014, M.water, seg=8) for _ in range(60)]
        def up(t, p):
            at(t + (0 if side else .9), 2.9)
            for i, d in enumerate(spr): u = (t * .9 + H(i)) % 1; d.location = (s * 1.78 + (H(i, 3) - .5) * 2.4, -4.2 + 2.0 * H(i, 5), -.1 + (2.2 + H(i, 7)) * u - 2.9 * u * u)
            look(c, mix((s * .05, -2.0, 1.25), (s * .75, -2.05, 1.65), glide(p)), mix((s * 1.80, -4.2, 1.20), (s * 1.74, -4.2, 1.36), glide(p)), (s * 1.75, -4.1, 1.5))
        return up
    return f
shot_pulla, shot_pullb = pull_shot(0), pull_shot(1)
def blob(M, n=5):
    O.mesh.primitive_ico_sphere_add(subdivisions=n, radius=1); o = add(cur(), M.poison); co = np.array([v.co for v in o.data.vertices]); return o, co
def wobble(o, co, t, k=.35, f=1.5, stretch=1.):
    d = np.array([1 + k * noise.noise((x * f, y * f, z * f - t * 1.3)) + k * .4 * noise.noise((x * f * 2.7, y * f * 2.7, z * f * 2.7 - t * 2)) for x, y, z in co]); v = co * d[:, None]; v[:, 2] *= stretch; o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); o.data.update()
class Fluid:                                            # a splash of liquid: balls melted into one smooth skin
    def __init__(s, m, lo=(-3.6, -3., -.9), hi=(3.6, 3., 5.6), h=.055): s.lo, s.h = np.array(lo), h; s.n = np.ceil((np.array(hi) - s.lo) / h).astype(int); s.o = obj(mesh([(0, 0, 0)], [], m)); s.o.data.materials.append(m) if not s.o.data.materials else None
    def at(s, balls):
        from skimage.measure import marching_cubes
        F = np.zeros(s.n, np.float32)
        for q, r_ in balls:
            c = (np.array(q) - s.lo) / s.h; w = 1.75 * r_ / s.h; a = np.maximum(0, np.floor(c - w)).astype(int); b = np.minimum(s.n, np.ceil(c + w) + 1).astype(int)
            if (b <= a).any() or r_ < s.h * .35: continue
            X, Y, Z = np.ogrid[a[0]:b[0], a[1]:b[1], a[2]:b[2]]; d = ((X - c[0]) ** 2 + (Y - c[1]) ** 2 + (Z - c[2]) ** 2) * (s.h / r_) ** 2; F[a[0]:b[0], a[1]:b[1], a[2]:b[2]] += np.exp(2.2 * (1 - d))
        me = s.o.data; me.clear_geometry()
        if F.max() <= 1: return
        F[:, :, 0] = 0; v, f, *_ = marching_cubes(F, 1.); v = v * s.h + s.lo; f = f[:, ::-1]; me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel()); me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); me.update(calc_edges=True); me.validate()
def halahala(t, g, p):                                   # the poison: a boiling crown of liquid that flings long jets and drops outward
    B = []; m = 44; gr = (.45 + .55 * g) * S((t - .12) / .35)
    for k in range(9): a = k * 2.4; q = .62 * math.sqrt(k / 9); B.append(((q * math.cos(a), q * math.sin(a), -.35 + g * (.75 + .45 * noise.noise((k * 1.7, t * 2.2, 0))) * (1 - q * .6)), .62 * g))
    for k in range(m):                                   # the wall of the crown: leans outward, its rim pulled into fingers
        a = k * math.tau / m + .12 * math.sin(t * 2 + k); f = H(k, 11) * .6 + .4 * (.5 + .5 * math.sin(k * 2.39 + t * 3.2)); ht = g * (.95 + 2.3 * f ** 2.2 + .35 * p); n_ = 26
        for i in range(n_): u = i / (n_ - 1); q = (.85 + .40 * p) + (.35 + 1.5 * f) * u ** 2.1; a_ = a + .22 * math.sin(u * 3.2 + k * 1.3 - t * 3) * u; B.append(((q * math.cos(a_), q * math.sin(a_), -.4 + (ht + .4) * (u - .16 * u ** 4)), gr * (.34 * (1 - u) ** .75 + .062 + .035 * math.sin(u * 14 - t * 11 + k) * (1 - u) + .055 * math.exp(-((u - 1) / .07) ** 2))))
    for i in range(38):                                  # jets
        w = t * .82 + H(i); c_ = int(w); w -= c_; a = i * 2.4 + 1.7 * c_; vr = .5 + 1.9 * H(i, c_ + 3); vz = 4.6 + 4.2 * H(i, c_ + 5)
        for j in range(18):
            u = w - j * .0115
            if u > 0: x = .35 + vr * u * 1.4; B.append(((x * math.cos(a + .3 * u), x * math.sin(a + .3 * u), .2 + vz * u - 5.8 * u * u), gr * (.165 - .0085 * j) * (1 - .45 * w) * (1 - .75 * w * (j % 5 == 4)) * min(1, u * 9 + .3)))
    return B
def shot_poison(M):
    """The deadly Halahala bursts out of the sea."""
    sea = Sea(M, .75, swirl=.45); mt = mandara(M); mt.location = (0, 6.5, 0); day_sky(((.10, .16, .42), (.03, .06, .20), (.004, .01, .05)), .8); K = light('POINT', (0, -.2, 1.6), 0, (.12, .42, 1), .6); light('AREA', (-5, -1, 6), 110, (.45, .6, 1), 3, (0, 0, 1)); light('AREA', (4, 5, 5), 420, (.4, .55, 1), 2, (0, 0, 2)); c = camera(28); fl = Fluid(M.poison)
    F = Puffs(M.fume, 54); B = Puffs(M.soot, 30); dr = [ball((0, 0, 0), .035, M.poison, seg=10) for _ in range(60)]
    def up(t, p):
        tick(M, t * 1.6); g = S((t - .15) / .9); sea.dark(.45 + .5 * S(t / .8)); sea.at(t * 1.5, 1.05, -t); fl.at(halahala(t, g, p)); K.data.energy = 700 * g * (1 + .25 * noise.noise((t * 6, 0, 0)))
        for i, d in enumerate(dr): u = (t * .75 + H(i)) % 1; an = i * 2.4; v = .8 + 1.7 * H(i, 3); d.location = (v * u * math.cos(an), v * u * math.sin(an), .2 + (4.2 + 2 * H(i, 5)) * u - 5 * u * u); d.scale = (g * (.4 + H(i, 7)),) * 3; d.hide_render = g < .3
        sh = .05 * g * (1 - .6 * p); look(c, V3(mix((.7, -8.6, 1.5), (-.3, -7.4, 1.15), glide(p))) + V3(noise.noise_vector((t * 9, 1, 2))) * sh, mix((0, 0, 1.5), (0, 0, 2.7), glide(p)))
        def sm(i, k): u = (t * .42 + H(i, k)) % 1; an = i * 2.4; rr = (.5 + 1.5 * u) * (.4 + H(i, 3)); return ((rr * math.cos(an), rr * math.sin(an) + .4, .1 + 5.2 * u * (.5 + g)), 1.3 + 3.0 * u, g * math.sin(math.pi * u) ** .7)
        F.at(t * 2, c, lambda i: sm(i, 1)); B.at(t * 2, c, lambda i: (lambda q: (q[0] + V3((0, .8, .3)) if 0 else (q[0][0] * 1.4, q[0][1] + 1.2, q[0][2] + .4), q[1] * 1.3, q[2]))(sm(i, 5)))
    return up
def globe(M, loc, r, seed, sea_=(.02, .10, .28), land=(.06, .16, .04)):
    m, t, b = nmat('globe'); N, L = t.nodes.new, t.links.new; co = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Location'].default_value = (seed, seed * 2, 0); L(co.outputs['Object'], mp.inputs[0])
    def ns(sc, det): n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = det; L(mp.outputs[0], n.inputs['Vector']); return n.outputs[0]
    def ra(f, *st):
        q = N('ShaderNodeValToRGB'); e = q.color_ramp.elements; e[0].position, e[0].color = st[0][0], (*st[0][1], 1); e[1].position, e[1].color = st[-1][0], (*st[-1][1], 1); [setattr(e.new(p), 'color', (*c, 1)) for p, c in st[1:-1]]; L(f, q.inputs[0]); return q.outputs[0]
    base = ra(ns(1.5, 9), (.44, sea_), (.50, [q * 2.2 for q in sea_]), (.515, (.30, .24, .13)), (.55, land), (.75, (.30, .25, .17))); cl = ra(ns(2.6, 10), (.52, (0, 0, 0)), (.70, (1, 1, 1))); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(cl, mx.inputs[0]); L(base, mx.inputs[6]); mx.inputs[7].default_value = (.85, .88, .92, 1)
    HE = N('ShaderNodeValue'); HE.name = 'HEAT'; vo = N('ShaderNodeTexVoronoi'); vo.feature = 'DISTANCE_TO_EDGE'; vo.inputs['Scale'].default_value = 4.2; nv = N('ShaderNodeTexNoise'); nv.inputs['Scale'].default_value = 5; nv.inputs['Detail'].default_value = 5; L(mp.outputs[0], nv.inputs['Vector']); va = N('ShaderNodeVectorMath'); va.operation = 'MULTIPLY_ADD'; L(nv.outputs['Color'], va.inputs[0]); va.inputs[1].default_value = (.45,) * 3; L(mp.outputs[0], va.inputs[2]); L(va.outputs[0], vo.inputs['Vector']); crk = ra(vo.outputs[0], (0, (1, 1, 1)), (.015, (.35, .35, .35)), (.07, (0, 0, 0)))
    sp = N('ShaderNodeSeparateXYZ'); L(co.outputs['Object'], sp.inputs[0]); rg = N('ShaderNodeMapRange'); rg.interpolation_type = 'SMOOTHSTEP'; hz = N('ShaderNodeMath'); hz.operation = 'MULTIPLY_ADD'; L(HE.outputs[0], hz.inputs[0]); hz.inputs[1].default_value = 2.5; L(sp.outputs[2], hz.inputs[2]); L(hz.outputs[0], rg.inputs[0]); rg.inputs[1].default_value = .75; rg.inputs[2].default_value = 1.7
    # the heat climbs from above: scorched ground and glowing cracks
    sc = N('ShaderNodeMix'); sc.data_type = 'RGBA'; L(rg.outputs[0], sc.inputs[0]); L(mx.outputs[2], sc.inputs[6]); sc.inputs[7].default_value = (.018, .013, .016, 1); L(sc.outputs[2], b.inputs['Base Color']); em = N('ShaderNodeMath'); em.operation = 'MULTIPLY'; L(crk, em.inputs[0]); L(rg.outputs[0], em.inputs[1]); e2 = N('ShaderNodeMath'); e2.operation = 'MULTIPLY'; L(em.outputs[0], e2.inputs[0]); e2.inputs[1].default_value = 4.; L(e2.outputs[0], b.inputs['Emission Strength']); b.inputs['Emission Color'].default_value = (1, .22, .03, 1); b.inputs['Roughness'].default_value = .5
    O.mesh.primitive_uv_sphere_add(segments=128, ring_count=64, radius=1, location=loc); o = add(cur(), m); o.scale = (r,) * 3; a = D.materials.new('atm'); a.use_nodes = True; t = a.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; lw = N('ShaderNodeLayerWeight'); lw.inputs[0].default_value = .28; em = N('ShaderNodeEmission'); em.name = 'ATM'; em.inputs[0].default_value = (.2, .5, 1, 1); tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); rm = N('ShaderNodeValToRGB'); e = rm.color_ramp.elements; e[0].position = 0; e[0].color = (0, 0, 0, 1); e[1].position = 1; e[1].color = (0, 0, 0, 1); e.new(.50).color = (.03,) * 3 + (1,); e.new(.84).color = (.55,) * 3 + (1,); L(lw.outputs['Facing'], rm.inputs[0]); L(rm.outputs[0], mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); ou = N('ShaderNodeOutputMaterial'); L(mx.outputs[0], ou.inputs[0]); O.mesh.primitive_uv_sphere_add(segments=96, ring_count=48, radius=r * 1.06, location=loc); q = add(cur(), a); q.visible_shadow = False
    def at(t, h): HE.outputs[0].default_value = h; o.rotation_euler = (.3, 0, t * .14 + seed); em.inputs[0].default_value = (*mix((.2, .5, 1), (1, .28, .06), S(h)), 1); em.inputs[1].default_value = 1 + .5 * h
    return at
def shot_worlds(M):
    """All the worlds burn in the heat of the poison."""
    world((.002, .003, .010), 1); stars(M, 700, 30, 9); G = [globe(M, (0, 0, 0), 1.75, 1.0), globe(M, (2.5, 6.5, 3.9), 1.0, 5.0, (.18, .09, .05), (.25, .16, .09)), globe(M, (-2.7, 8.5, -4.0), 1.3, 8.0, (.10, .06, .16), (.20, .13, .22))]; light('SUN', (-6, -5, 4), 5.5, (1, .92, .8), .02, (0, 0, 0)); B = light('AREA', (1, 1.5, 5.5), 0, (.15, .4, 1), 2, (0, 0, .5)); c = camera(38); F = Puffs(M.fume, 44); K = Puffs(M.soot, 26)
    def up(t, p):
        h = .5 * S((t - .1) / 2.8) + .5 * max(0, min(1, (t - .1) / 2.8)); [g(t, max(0, min(1, h * 1.15 - .12 * i))) for i, g in enumerate(G)]; B.data.energy = 700 * h; look(c, mix((-1.0, -9.6, 1.0), (.8, -8.2, .4), glide(p)), mix((.0, 0, .55), (0, 0, .15), glide(p)))
        def sm(i, k, d): u = (H(i, k) + t * .12) % 1; an = i * 2.4 + t * .35 + u * 3; el = 2.2 - 3.4 * u; rr = 1.95 + .55 * H(i, 3); return ((rr * math.cos(an), rr * math.sin(an) * .8 - .3, el), 1.5 + 1.6 * H(i, 7), d * S((h * 5.0 - (2.3 - el)) / 1.0) * math.sin(math.pi * u) ** .5)
        F.at(t * 2, c, lambda i: sm(i, 1, .75)); K.at(t * 2, c, lambda i: sm(i, 5, .7))
    return up
def shot_flee(M):
    """Gods and demons shrink back from the poison."""
    sea = Sea(M, .8, swirl=0); day_sky(((.12, .20, .48), (.04, .08, .24), (.006, .015, .07)), .8); d = Cast(M, 'deva_shield', (-.50, 0, -.9), -math.pi / 2, 1.6, 1, [((.35, 3.0, -.9), -math.pi / 2 - .15), ((-2.3, 3.6, -.9), -math.pi / 2 + .2)]); a = Cast(M, 'asura_shield', (.74, .75, -.9), -math.pi / 2 - .12, 1.7, 2, [((2.4, 3.4, -.9), -math.pi / 2 - .2), ((-1.1, 5.0, -.9), -math.pi / 2)]); light('AREA', (-2.6, -3.6, 3.4), 130, (1, .84, .66), 1.3, (0, .4, 1.6)); K = light('AREA', (0, -4.2, 1.2), 0, (.10, .40, 1), 1.6, (0, 0, 1.6)); light('AREA', (-3, 3.5, 5), 260, (.5, .65, 1), 2, (0, 0, 1.5)); light('AREA', (3.5, -2.5, 4), 70, (1, .75, .5), 1.4, (0, 0, 1.5)); c = camera(36, 3); F = Puffs(M.fume, 26); B = Puffs(M.soot, 16); base = [(q, V3(q.location)) for z in (d, a) for q in [z.o] + [e for e, _ in z.cl]]
    def up(t, p):
        sea.at(t * 1.4, 1.5); u = .74 * S((t + .12) / .75); d.at(t * 1.6, u); a.at(t * 1.6, .68 * S((t - .02) / .75)); K.data.energy = 170 * (.35 + .65 * S(t / .5)) * (1 + .3 * noise.noise((t * 7, 0, 0)))
        for q, b in base: q.location = b + V3((.03 * math.sin(t * 9 + b.x), 1.5 * S(t / 1.6) ** 1.0, .06 * abs(math.sin(t * 7 + b.y))))
        look(c, mix((.45, -3.5, 1.05), (-.1, -2.9, 1.45), glide(p)), mix((.08, 0, 1.52), (.08, 1.2, 1.52), glide(p)), (0, .9, 1.5)); F.at(t * 2, c, lambda i: ((-2.4 + 4.8 * H(i), -1.7 + 1.9 * H(i, 3) + 1.2 * t, -.9 + 1.5 * H(i, 5) ** 2 + .3 * t), 1.0 + .8 * H(i, 7), .50)); B.at(t * 2, c, lambda i: ((-3 + 6 * H(i, 2), -1.2 + 5 * H(i, 3), 3.6 + 1.4 * H(i, 5)), 3, .6))
    return up
def shiva_light(p, k=1., warm=1.):
    x, y, z = p; light('AREA', (x - 2.6, y - 3.4, z + 1.6), 150 * k * warm, (1, .83, .62), 1.3, p); light('AREA', (x + 3.0, y - 1.8, z + .5), 75 * k, (.45, .65, 1), 1.6, p); light('AREA', (x + 1.2, y + 2.8, z + 1.7), 300 * k, (.62, .80, 1), 1.1, p); light('AREA', (x - 1.8, y + 2.6, z + 1.2), 170 * k, (.55, .75, 1), 1, p)
def shot_step(M):
    """Only one steps forward: Shiva, out of the light."""
    sea = Sea(M, .85, swirl=0); day_sky(((.22, .34, .70), (.05, .10, .30), (.006, .015, .07)), .8); s = Cast(M, 'shiva_bless', (0, 2.6, -.35), -math.pi / 2, 1.62); BK = light('AREA', (0, 5.8, 2.6), 900, (.75, .88, 1), 2.6, (0, 0, 1.6)); light('AREA', (-2.4, -3.4, 3.2), 150, (1, .84, .64), 1.2, (0, .8, 1.8)); FB = light('AREA', (1.4, -4.0, .5), 60, (.12, .40, 1), 1.5, (0, .5, 1.6)); c = camera(40, 3.2); W = Puffs(M.mist, 46); F = Puffs(M.fume, 16); mo = Motes(M, 40, .012)
    def up(t, p):
        sea.at(t, 1.1); d = 2.2 * glide(p); s.at(t, .0); s.o.location = (.03 * math.sin(t * 3.2), 2.6 - d, -.35 + .035 * abs(math.sin(t * 3.2))); s.o.rotation_euler[2] += .03 * math.sin(t * 3.2); mo.at(t, lambda u, i: (-1.8 + 3.6 * H(i, 3), -1 + 4 * H(i, 5), -.2 + 3.6 * u), .2)
        look(c, mix((.45, -4.6, .55), (.0, -3.9, .95), glide(p)), V3((0, 2.6 - d, 1.55)) + V3((0, 0, .1 * p)), (0, 2.4 - d, 2.1))
        W.at(t, c, lambda i: ((-3.2 + 6.4 * H(i) + .15 * t, -.6 + 5.6 * H(i, 3), -.25 + .75 * H(i, 5)), 1.7 + 1.3 * H(i, 7), .75) if i < 32 else ((-2.2 + 4.4 * H(i), 4.6, .4 + 3.4 * H(i, 3)), 3.2, .8)); F.at(t * 2, c, lambda i: ((-1.9 + 3.8 * H(i), -2.4 + .9 * H(i, 3), -.5 + .5 * H(i, 5)), 1.3, .5))
    return up
def shiva_set(M, who, k=1.62, loc=(0, 0, -.02), warm=False):
    """Shiva before a moonlit Kailash."""
    world((0, 0, 0), 1); sky([(1, .50, .18), (.62, .30, .30), (.10, .10, .34)] if warm else [(.12, .20, .46), (.035, .075, .23), (.004, .012, .06)], 1.0); snow_peaks(M); warm or (stars(M), crescent(M, (-4.6, 26, 13.5), 1.1)); light('AREA', (3, 12, 13), 2300 if not warm else 2400, (.55, .72, 1) if not warm else (1, .66, .38), 5, (0, 14, 5)); return Cast(M, who, loc, -math.pi / 2, k)
def snowfall(M, n=60): m = Motes(M, n, .0075); [o.data.materials.clear() or o.data.materials.append(M.snow) for o in m.o]; return m, lambda u, i, t=0: (-2.6 + 5.2 * H(i, 3) + .25 * math.sin(6 * u + i), -2.2 + 5.5 * H(i, 5), 4.4 - 4.4 * u)
def cup(s): c0 = s.K[0]; k = c0[c0[:, 1] < c0[:, 1].min() + .11].mean(0); s.pick(0, k, .13); return s
def shot_drink(M):
    """Shiva lifts the glowing poison in his palms and drinks it."""
    s = cup(shiva_set(M, 'shiva_drink')); hz = 1.62 * 1.52; shiva_light((0, 0, hz)); o, co = blob(M, 5); G = light('POINT', (0, 0, 0), 0, (.10, .42, 1), .08); c = camera(50, 2.2); F = Puffs(M.fume, 18); m, path = snowfall(M)
    def up(t, p):
        tick(M, t * 2); u = S((t - .35) / 1.15); s.at(t, u); h = s.palm(u); k = 1 - .75 * S((t - 1.35) / .6); q = h + V3((0, .03, .075)); wobble(o, co, t * 2, .16, 1.1, .58); o.scale = (.115 * k,) * 3; o.location = q; G.location = q + V3((0, -.05, .14)); G.data.energy = 5.5 * (.4 + .6 * k) * (1 + .2 * math.sin(t * 13)); m.at(t, path, .2)
        look(c, mix((-.85, -3.0, hz + .02), (-.45, -2.45, hz + .08), glide(p)), mix((0, 0, hz - .10), (0, -.08, hz + .02), glide(p)), (0, -.35, hz)); F.at(t * 2, c, lambda i: (lambda v: (q + V3((.22 * math.sin(i * 2.4 + v * 4), .62, .0 + .85 * v)), .35 + .6 * v, .75 * k * math.sin(math.pi * v)))((t * .7 + H(i)) % 1))
    return up
def neck_z(s): c0 = s.K[0]; return 1.62 * float(c0[:, 2].max()) * .885 + s.o.location.z
def shot_hold(M):
    """Neither swallowed nor released: the glow travels to the throat and stops there."""
    s = shiva_set(M, 'shiva_bless'); nz = neck_z(s); shiva_light((0, 0, nz), .8); G = light('POINT', (0, -.3, nz + .16), 0, (.08, .40, 1), .05); c = camera(68, 2.0); m, path = snowfall(M); F = Puffs(M.fume, 10)
    def up(t, p):
        s.at(t, .0, -.35 * S(t / .8)); k = S((t - .1) / 1.6); s.throat(.75 * S((t - .9) / 1.2) * (1 + .15 * math.sin(t * 8))); G.location = (-.10, -.36 + .08 * k, nz + .20 - .24 * k); G.data.energy = 1.9 * (1 + .2 * math.sin(t * 9)); m.at(t, path, .2); look(c, mix((-2.3, -1.9, nz + .10), (-1.55, -2.2, nz + .08), glide(p)), mix((0, -.05, nz + .14), (0, -.05, nz + .08), glide(p)), (-.05, -.18, nz + .08)); F.at(t * 2, c, lambda i: (lambda v: ((-.12 + .1 * math.sin(i * 2.4), -.42, nz + .05 + .5 * v), .2 + .35 * v, .14 * math.sin(math.pi * v)))((t * .5 + H(i)) % 1))
    return up
def shot_eyes(M):
    """Test view only: eyelids closing."""
    s = Cast(M, 'shiva_bless', (0, 0, 0), -math.pi / 2, 1.62); nz = neck_z(s); world((.3, .35, .5), .5); shiva_light((0, 0, nz + .3), .6); c = camera(90)
    def up(t, p): s.at(t, p); look(c, (.25, -1.9, nz + .35), (0, 0, nz + .33))
    return up
def shot_throat(M):
    s = shiva_set(M, 'shiva_bless'); nz = neck_z(s); shiva_light((0, 0, nz), .62); G = light('POINT', (0, -.45, nz + .02), 0, (.05, .32, 1), .10); c = camera(85, 2.2); m, path = snowfall(M)
    def up(t, p): k = S(t / 1.2); pu = 1 + .22 * math.sin(t * 7.5); s.at(t, .0, -.5); s.throat((.35 + 1.0 * k) * pu); G.data.energy = 3.4 * k * pu; m.at(t, path, .2); look(c, mix((.75, -2.6, nz + .10), (.25, -1.9, nz + .04), glide(p)), mix((0, 0, nz + .09), (0, 0, nz + .045), glide(p)), (0, -.14, nz + .02))
    return up
def shot_blue(M):
    s = shiva_set(M, 'shiva_bless'); nz = neck_z(s); shiva_light((0, 0, nz + .2), .85); G = light('POINT', (0, -.5, nz), 2.2, (.05, .32, 1), .10); c = camera(62, 2.4); m, path = snowfall(M)
    def up(t, p): s.at(t, .62 * S((t - .5) / 1.3), -.4 * (1 - S(t / 1.4))); s.throat(1.25); m.at(t, path, .2); look(c, mix((-.55, -2.1, nz + .0), (-1.0, -3.2, nz + .16), glide(p)), mix((0, 0, nz + .04), (0, 0, nz + .16), glide(p)), (0, -.18, nz + .16))
    return up
def trident(M, loc, s=1.):
    T = empty(loc); g = Geo(); g.stick((0, 0, 0), (0, 0, 2.7), .03, .03, 16); g.stick((0, 0, 2.7), (0, 0, 3.45), .05, .008, 12)
    for sx in (-1, 1):
        K = [(0, 2.66), (.16, 2.66), (.33, 2.74), (.36, 2.95), (.24, 3.12), (.27, 3.32)]; Q = []
        for k in range(41):
            pts = K
            while len(pts) > 1: pts = [tuple(mix(a, b, k / 40)) for a, b in zip(pts, pts[1:])]
            Q.append(pts[0])
        for k, (a, b) in enumerate(zip(Q, Q[1:])): w = lambda q: .042 * (1 - max(0, q - .55) / .45 * .88); g.stick((sx * a[0] * 1.2, 0, a[1]), (sx * b[0] * 1.2, 0, b[1]), w(k / 40), w((k + 1) / 40), 14)
    obj(mesh(g.v, g.f, M.gold), par=T); dm = lathe([(0, -.2), (.17, -.2), (.18, -.17), (.06, 0), (.18, .17), (.17, .2), (0, .2)], (.02, -.09, 2.05), M.wood, 40); dm.rotation_euler = (0, 1.25, .1); dm.parent = T; T.scale = (s,) * 3; return T
def shot_neel(M):
    """Neelakantha: the blue-throated one."""
    s = shiva_set(M, 'shiva_bless'); nz = neck_z(s); shiva_light((0, 0, nz + .1), 1.05); light('POINT', (0, -.5, nz), 2.2, (.05, .32, 1), .10); trident(M, (1.02, .55, 0), .95); halo(M, (0, .50, nz + .28), 1.45, (.45, .72, 1), .8); c = camera(36, 4); m, path = snowfall(M, 90); W = Puffs(M.mist, 26)
    def up(t, p): s.at(t, .45 + .55 * S(t / 1.3)); s.throat(1.25); m.at(t, path, .2); look(c, mix((.62, -2.7, nz - .42), (-.42, -3.55, nz - .38), glide(p)), mix((.05, 0, nz + .02), (.15, 0, nz - .08), glide(p)), (0, -.2, nz)); W.at(t, c, lambda i: ((-3.4 + 6.8 * H(i) + .2 * t, .3 + 5 * H(i, 3), .35 + .9 * H(i, 5)), 1.9 + 1.4 * H(i, 7), .75))
    return up
def kalash(M, s=1.):
    r = empty(); o = lathe([(0, 0), (.10, 0), (.12, .02), (.09, .05), (.20, .13), (.25, .25), (.22, .37), (.13, .44), (.11, .50), (.19, .56), (.20, .58), (.18, .58), (.10, .50), (.11, .44), (.19, .36), (0, .30)], (0, 0, -.32), M.gold, 64); o.parent = r; q = lathe([(0, .0), (.185, .0)], (0, 0, .235), M.water, 32, 0); q.parent = r
    for z in (.17, .30): O.mesh.primitive_torus_add(location=(0, 0, z - .32), major_radius=.232, minor_radius=.010); a = add(cur(), M.gold); a.parent = r
    r.scale = (s,) * 3; return r
class Stream:
    """Water falling between two points, breaking into drops where it lands."""
    def __init__(s, M, n=46, w=.085): s.w = w; s.k = 14; s.m = 34; s.o = obj(mesh([(0, 0, 0)] * (s.m * s.k), [(i * s.k + j, i * s.k + (j + 1) % s.k, i * s.k + s.k + (j + 1) % s.k, i * s.k + s.k + j) for i in range(s.m - 1) for j in range(s.k)], M.flow)); s.d = [ball((0, 0, 0), .016, M.flow, seg=10) for _ in range(n)]
    def at(s, t, a, b, k=1.):
        s.o.hide_render = k < .04; a, b = V3(a), V3(b); T_ = math.sqrt(max(.02, (a.z - b.z) / 4.9)); vs = []
        for i in range(s.m):
            q = i / (s.m - 1); u = q * min(1, k); p = a.lerp(b, u); p.z = a.z - (a.z - b.z) * u * u
            for j in range(s.k): an = j * math.tau / s.k; r = s.w * (1 - .45 * q) * (1 + .5 * noise.noise((math.cos(an) * 1.1, math.sin(an) * 1.1 + 5, i * .30 - t * 8))); vs += [p.x + r * math.cos(an), p.y + r * math.sin(an), p.z]
        s.o.data.vertices.foreach_set('co', vs); s.o.data.update()
        for i, d in enumerate(s.d): u = (t * 1.7 + H(i)) % 1; an = i * 2.4; v = .25 + .55 * H(i, 3); d.location = (b.x + math.cos(an) * v * u * .8, b.y + math.sin(an) * v * u * .8, b.z + (1.1 + H(i, 5)) * u * .5 - 1.6 * u * u); d.scale = (1 - .5 * u,) * 3; d.hide_render = k < .98
def pouring(t, a, b, sx):                                # water from the lip of a pot down to b, as a twisting rope that thins as it speeds up
    B = []; T0, F_ = 1.0, .34; n = 52
    for i in range(n):
        u = i / (n - 1); age = t - T0 - F_ * u
        if age < 0: continue
        w = t * 2.9 - u * 1.25; sw = .030 * u; g = S(age / .25)
        for k in (0, 1): c = (k * 2 - 1) * (.020 + .012 * noise.noise((w * 2, k * 5., sx * 3.))); an = w * 5 + sx; B.append(((a.x + (b.x - a.x) * u + c * math.cos(an) + sw * noise.noise((w * 1.7, 2. + k, sx * 4.)), a.y + (b.y - a.y) * u + c * math.sin(an) + sw * noise.noise((w * 1.7, 7. + k, sx * 4.)), a.z - (a.z - b.z) * (.35 * u + .65 * u * u)), (.35 + .65 * g) * (.052 - .016 * u) * (1 + .38 * noise.noise((w * 4.5, sx * 2., k * 3.)))))
    return B
def splash(t, b):                                        # where it lands: a wet cap that runs over the hair, and drops thrown off at random
    B = []; e = S((t - 1.32) / .35)
    if e <= 0: return B
    for i in range(16): a = i * 2.4; r_ = .10 * math.sqrt((i + .5) / 16); B.append(((b.x + r_ * math.cos(a), b.y + r_ * math.sin(a), b.z + .015 - 2.2 * r_ * r_ + .012 * math.sin(t * 13 + i * 2)), .040 * e))
    for i in range(90):
        P_ = .34 + .30 * H(i, 2); w = (t - 1.3) / P_ + H(i, 4); c_ = int(w); w -= c_
        if t - 1.3 < w * P_: continue
        a = math.tau * H(i, c_ + 11); v = .35 + 1.25 * H(i, c_ + 23) ** 1.5; vz = .55 + 1.7 * H(i, c_ + 37); s_ = w * P_
        for j in range(2 + int(3 * H(i, c_ + 41))): q_ = max(0, s_ - j * .010); B.append(((b.x + (.05 + v * q_) * math.cos(a), b.y + (.05 + v * q_) * math.sin(a), b.z + .02 + vz * q_ - 4.9 * q_ * q_), (.009 + .010 * H(i, c_ + 5)) * (1 - .12 * j) * (1 - .5 * w)))
    return B
def shot_pour(M):
    """The gods pour water over Shiva to cool the burning poison."""
    s = shiva_set(M, 'shiva_bless'); nz = neck_z(s); top = s.o.location.z + 1.62 * float(s.K[0][:, 2].max()) + .22; shiva_light((0, 0, nz), .95); light('POINT', (0, -.5, nz), 1.6, (.05, .32, 1), .10); D2 = [Cast(M, 'deva_pour', (sx * 1.24, .20, 1.02), math.pi if sx > 0 else 0, 1.58, 3 + i) for i, sx in enumerate((-1, 1))]; [cup(d) for d in D2]; ks = [kalash(M, .92) for _ in D2]; wt = Fluid(mat('stream', (.30, .62, .95), .03, 0, Transmission_Weight=.80, IOR=1.33, Emission_Color=(.10, .42, 1, 1), Emission_Strength=.16, Coat_Weight=1), (-1.05, -.55, top - .55), (1.05, .60, top + .95), .0125); W = Puffs(M.steam, 30); C_ = Puffs(M.mist, 26); c = camera(36, 4)
    light('AREA', (-3.4, -3.2, 4.4), 130, (1, .82, .6), 1.4, (-1.3, 0, 2.6)); light('AREA', (3.4, -3.2, 4.4), 130, (1, .82, .6), 1.4, (1.3, 0, 2.6)); wet = mat('wet', (.62, .72, .95), .04, 0, Transmission_Weight=.75, IOR=1.33, Coat_Weight=1); run = [ball((0, 0, 0), .0042, wet, (1, .7, 1.5 + 3.5 * H(i, 9)), 10) for i in range(44)]; r = random.Random(4); fz = np.array(s.K[0]); fz = fz[(fz[:, 1] < -.0) & (np.abs(fz[:, 0]) < .2) & (fz[:, 2] > .95)]
    cols = [(r.uniform(-.17, .17), r.random(), r.uniform(.5, .9)) for _ in run]
    def up(t, p):
        u = S((t - .1) / 1.2); s.at(t, .12 * S((t - 2.4) / 2), -.3 * S((t - 1) / 2)); s.throat(1.25 - .45 * S((t - 1.8) / 3) + .06 * math.sin(t * 6)); fl = S((t - 1.0) / .5)
        B = []; hd_ = V3((0, -.02, top - .13))
        for d, k, sx in zip(D2, ks, (-1, 1)):
            d.at(t, u); h = d.palm(u); tilt = 1.18 * S((t - .75) / .55); k.location = h + V3((-sx * .02, 0, .16)); k.rotation_euler = (0, -sx * tilt, 0); lip = V3((0, 0, .245)); lip.x = -sx * .17; lip.rotate(k.rotation_euler); B += pouring(t, k.location + lip, hd_ + V3((sx * .03, 0, 0)), sx)
        wt.at(B + splash(t, hd_))
        for o, (x, ph, v) in zip(run, cols):
            q = (t * v + ph) % 1; z = 1.60 - .62 * q; near = fz[np.argmin((fz[:, 0] - x) ** 2 + (fz[:, 2] - z) ** 2)]; o.location = s.world((x, float(near[1]) - .004, z)); o.hide_render = fl < .9 or t < 1.5 + .7 * ph
        look(c, mix((-.8, -5.1, nz + .80), (.30, -3.75, nz + .22), glide(p)), mix((0, 0, nz + .26), (0, 0, nz + .34), glide(p)), (0, -.2, nz + .1)); W.at(t * 1.5, c, lambda i: (lambda v: ((.55 * math.sin(i * 2.4) * (.4 + v), -.1 + .3 * H(i, 3), nz + .1 + 1.1 * v), .4 + .9 * v, .55 * fl * math.sin(math.pi * v)))((t * .45 + H(i)) % 1)); C_.at(t, c, lambda i: ((-3.2 + 6.4 * H(i) + .15 * t, .5 + 4.5 * H(i, 3), .05 + .95 * H(i, 5)), 1.9 + 1.3 * H(i, 7), .75) if i < 12 else (((1 if i % 2 else -1) * (.90 + .85 * H(i, 3)), -.55 + .3 * H(i, 5), .85 + .30 * H(i, 7)), 1.0 + .5 * H(i, 2), 1.5))
    return up
# --- temple shots
class Drip:
    """The copper pot over the Shivalingam, one drop at a time."""
    P = 1.1
    def __init__(s, M):
        lathe([(0, 0), (.02, 0), (.05, .05), (.2, .16), (.27, .32), (.24, .47), (.15, .55), (.15, .6), (.2, .64), (.18, .64), (.12, .58), (0, .5)], (8.2, 0, 2.98), M.copper, 64)
        for z, r_ in ((3.18, .222), (3.44, .245)): O.mesh.primitive_torus_add(location=(8.2, 0, z), major_radius=r_, minor_radius=.010); add(cur(), M.copper)
        [tube([(8.2 + .17 * math.cos(a), .17 * math.sin(a), 3.6), (8.2, 0, 4.4)], .008, M.brass) for a in (0, 2.09, 4.19)]; s.G = [ball((0, 0, 0), .024, M.water, (1, 1, 1.35), 24) for _ in range(2)]; s.rg = [(O.mesh.primitive_torus_add(location=(8.2, 0, 2.545), major_radius=1, minor_radius=.05, major_segments=64), add(cur(), M.water))[1] for _ in range(4)]; s.sp = [ball((0, 0, 0), .0085, M.water, seg=10) for _ in range(28)]; s.tr = [ball((0, 0, 0), .0075, M.water, (.8, .8, 1.8), 12) for _ in range(22)]
    def at(s, t):
        for i, d in enumerate(s.G):
            u = ((t + i * .55) / 1.1) % 1; f_ = max(0, u - .35) / .2; d.location = (8.2, 0, 2.97 - .01 * u - .41 * min(1, f_) ** 2); k = .5 + .5 * S(u / .35); st = 1.35 + .7 * min(1, f_); d.scale = (k, k, st * k); d.hide_render = f_ > 1; q = max(0, u - .55) / .45
            for j in (0, 1): g = s.rg[2 * i + j]; q2 = q - .16 * j; g.hide_render = q2 <= 0; w = .02 + .20 * max(0, q2); g.scale = (w, w, .14 * max(.02, 1 - q2)); g.location = (8.2, 0, 2.092 + .46 * math.sqrt(max(0, 1 - (w / .42) ** 2)))
            for j in range(14): o = s.sp[14 * i + j]; an = j * math.tau / 14 + i; v = .16 + .16 * H(j, 3); o.location = (8.2 + v * q * math.cos(an), v * q * math.sin(an), 2.56 + (.34 + .2 * H(j, 5)) * q * 1.0 - .75 * q * q); o.scale = (1 - .4 * q,) * 3; o.hide_render = q <= 0 or q > .85
        for i, o in enumerate(s.tr):                       # water running down the stone
            an = math.pi + (H(i, 3) - .5) * 2.6; u = (t * (.16 + .16 * H(i, 5)) + H(i)) % 1; a = min(1, u / .35) * math.pi / 2; r_ = .42 * math.sin(a) + .004; z = (2.09 + .46 * math.cos(a)) if u < .35 else 2.09 - .72 * (u - .35) / .65; o.location = (8.2 + r_ * math.cos(an), r_ * math.sin(an), z); o.scale = (.9, .9, .55 + 1.2 * min(1, u / .35))
def shot_drip(M):
    F = hall(M); d = Drip(M); c = camera(46, 2.6); light('AREA', (6.4, -1.4, 3.3), 75, (.6, .75, 1), .8, (8.2, 0, 2.3)); light('AREA', (6.6, 1.5, 2.9), 45, (1, .72, .42), .7, (8.2, 0, 2.2))
    def up(t, p): [f.at(t + 2) for f in F]; d.at(t + .28); look(c, mix((4.55, -.20, 2.35), (5.55, -.05, 2.55), glide(p)), mix((8.2, 0, 2.42), (8.2, 0, 2.55), glide(p)), (7.8, 0, 2.45))
    return up
def shot_why(M):
    """Macro: the drops, and a blue shadow of the story behind them."""
    F = hall(M); d = Drip(M); c = camera(70, 2.2); light('AREA', (6.7, -1.2, 3.2), 55, (.6, .75, 1), .7, (8.2, 0, 2.4)); L = [o for o in bpy.context.scene.objects if o.type == 'LIGHT' and o.data.type == 'AREA']; E = [l.data.energy for l in L]; K = light('POINT', (9.0, .2, 2.5), 0, (.08, .36, 1), .4); K2 = light('AREA', (7.0, 1.3, 2.9), 0, (.10, .40, 1), .6, (8.2, 0, 2.4)); P_ = Puffs(M.fume, 30)
    def up(t, p):
        k = S((t - 1.15) / 1.5); [f.at(t + 2, 1 - .55 * k) for f in F]; d.at(t + .33); K.data.energy = 110 * k; K2.data.energy = 60 * k
        for l, e in zip(L, E): l.data.energy = e * (1 - .72 * k)
        look(c, mix((5.6, .75, 2.85), (5.9, -.35, 2.72), glide(p)), mix((8.2, 0, 2.62), (8.2, 0, 2.58), glide(p)), (8.0, 0, 2.6)); P_.at(t * 2, c, lambda i: (lambda v: ((8.9 + .3 * H(i, 3), (H(i, 5) - .5) * 1.9 * (.6 + .6 * v), 1.55 + 1.9 * v), .5 + 1.1 * v, .85 * k * math.sin(math.pi * v)))((t * .3 + H(i)) % 1))
    return up
def shot_seva(M):
    """That service goes on today, drop by drop."""
    F = hall(M); d = Drip(M); W = [Cast(M, 'woman_pray', (6.75, -.98, 0), .42, 1.42), Cast(M, 'man_pray', (6.65, 1.02, 0), -.42, 1.45)]; E = [diya(M, (7.0, y, 0), .6, 3, i) for i, y in enumerate((-.35, 0, .35))]; light('AREA', (4.6, -2.4, 3.4), 70, (1, .8, .6), 1.4, (6.8, -.8, 1.6)); light('AREA', (6.5, -1.2, 3.3), 45, (.6, .75, 1), .8, (8.2, 0, 2.3)); c = camera(33, 3.4)
    def up(t, p): [f.at(t) for f in F + E]; d.at(t); [w.at(t, .55 + .45 * S(t / 1.4), .5 * S((t - 1.2) / 1.2)) for w in W]; look(c, mix((1.7, .05, 2.55), (3.1, .0, 2.15), glide(p)), mix((8.2, 0, 1.75), (8.2, 0, 1.95), glide(p)), (7.7, 0, 2.2))
    return up
# --- home shots
def room(M):
    wall = mat('wallpaint', (.62, .50, .36), .85, bump=.05, scale=30, var=.06); w2 = mat('skirting', (.20, .09, .04), .45, bump=.2, scale=8, var=.3); box((0, 2.6, 3.4), (12, .2, 8), wall, .002); box((0, 0, -.1), (10, 8, .2), w2, .002); box((0, 2.47, .12), (9, .06, .24), w2, .01); cu = mat('curtain', (.36, .06, .05), .85, Sheen_Weight=.5); nt = mat('night', (.01, .03, .10), .9, Emission_Color=(.05, .14, .42, 1), Emission_Strength=.9)
    box((-1.15, 2.50, 2.35), (1.5, .04, 1.9), nt, .001); [box((-1.15 + x, 2.44, 2.35), (.07, .1, 2.0), w2, .01) for x in (-.78, 0, .78)]; [box((-1.15, 2.44, 2.35 + z), (1.63, .1, .07), w2, .01) for z in (-.98, 0, .98)]; tube([(-2.25, 2.33, 3.5), (-.05, 2.33, 3.5)], .022, M.brass); q = ball((-1.5, 2.47, 2.85), .16, M.moon, (1, .1, 1))
    for x0 in (-2.12, -.42): grid(lambda X, Z: X * 0, 0, 1, 0, 1, 2, 2, cu)[0].hide_render = True; v = [(x0 + .30 * i / 40, 2.32 + .045 * math.sin(i * .95), z) for i in range(41) for z in (3.48, 1.05)]; o = obj(mesh(v, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(40)], cu))
    for x, z, w, h in ((.95, 2.75, .52, .68), (1.62, 2.45, .42, .54), (1.0, 2.0, .40, .40)): box((x, 2.47, z), (w, .05, h), w2, .012); box((x, 2.44, z), (w - .10, .02, h - .10), M.cream, .002); ball((x, 2.43, z + .03), .065, M.wood, (1, .1, 1.15), 20); ball((x, 2.43, z - .14), .11, M.wood, (1, .06, .7), 20)
    box((1.75, 1.95, .75), (.95, .6, .06), M.wood, .02); [box((1.75 + a, 1.95 + b, .36), (.06, .06, .74), M.wood, .01) for a in (-.4, .4) for b in (-.22, .22)]; lathe([(0, 0), (.13, 0), (.14, .03), (.04, .06), (.035, .38), (0, .38)], (1.75, 1.95, .78), M.brass); sh = mat('shade', (1, .78, .5), .8, Emission_Color=(1, .55, .22, 1), Emission_Strength=1.6); lathe([(.24, 0), (.15, .30)], (1.75, 1.95, 1.12), sh, 48, 0)
    LW = light('POINT', (1.75, 1.75, 1.55), 45, (1, .62, .3), .12); world((.05, .07, .13), .5); return LW
def father_shot(kind):
    def f(M):
        LW = room(M); s = Cast(M, 'father_hurt', (0, .7, 0), -math.pi / 2 - .12, 1.6, 2); nz = neck_z(s) + (0); fz = nz + .20; key = light('AREA', (-2.4, -2.2, fz + 1.0), 38, (.55, .72, 1), 1.3, (0, .7, fz - .2)); warm = light('AREA', (2.2, -1.9, fz + .8), 95 if kind == 'home' else 45, (1, .74, .46), 1.3, (0, .7, fz - .2)); light('AREA', (1.4, 2.2, fz + .9), 70, (1, .66, .36), .8, (0, .7, fz)); light('AREA', (-1.6, 2.2, fz + .8), 60, (.4, .6, 1), .8, (0, .7, fz)); G = light('POINT', (0, .28, nz), 0, (.06, .34, 1), .06); c = camera(dict(home=36, pain=70, smile=62)[kind], dict(home=3, pain=2, smile=2)[kind]); W = kind == 'smile' and Cast(M, 'woman_pray', (.33, -.70, .02), math.pi / 2 + .28, 1.6, 5)
        def up(t, p):
            if kind == 'home': s.at(t, .05 + .06 * math.sin(t), .2); s.throat(.45 * S((t - 1.0) / 1.2)); look(c, mix((.80, -3.3, fz - .20), (.32, -2.15, fz - .08), glide(p)), mix((.0, .7, fz - .38), (0, .7, fz - .22), glide(p)), (0, .55, fz))
            elif kind == 'pain': pu = 1 + .2 * math.sin(t * 6); k = S(t / .9); s.at(t, .0, .1 + .3 * S(t / 1.5)); s.throat(1.1 * k * pu); G.data.energy = 1.1 * k * pu; look(c, mix((-.75, -1.9, nz + .15), (-.35, -1.5, nz + .10), glide(p)), mix((0, .7, nz + .16), (0, .7, nz + .10), glide(p)), (0, .5, nz + .08))
            else: u = S((t - .15) / 1.0); s.at(t, u, -.2 * u, .25 * u); W.at(t, .15); s.throat(.8 * (1 - S((t - .1) / .9))); key.data.energy = 38 - 14 * u; warm.data.energy = 60 + 110 * u; LW.data.energy = 45 + 40 * u; look(c, mix((-.62, -2.9, fz + .02), (-.40, -2.5, fz + .05), glide(p)), mix((.12, .7, fz - .20), (.09, .7, fz - .15), glide(p)), (0, .52, fz))
        return up
    return f
shot_home, shot_pain, shot_smile = father_shot('home'), father_shot('pain'), father_shot('smile')
def shot_send(M):
    """Send it to them: the story leaves on a paper plane of light."""
    studio((.012, .028, .075)); bk = mat('phone', (.012, .012, .016), .18, .6, Coat_Weight=1); ph = empty((0, 0, 1.6)); W_, H_ = .92, 1.92
    def rrect(w, h, r_, y, n=10): return [(sx * (w / 2 - r_) + r_ * math.cos(a), y, sz * (h / 2 - r_) + r_ * math.sin(a)) for sx, sz, a0 in ((1, 1, 0), (-1, 1, 1), (-1, -1, 2), (1, -1, 3)) for a in [(a0 + k / n) * math.pi / 2 for k in range(n + 1)]]
    a, b = rrect(W_, H_, .13, -.045), rrect(W_, H_, .13, .045); n = len(a); fr_ = obj(mesh(a + b, [tuple(range(n)), tuple(range(2 * n - 1, n - 1, -1))] + [(i, i + n, (i + 1) % n + n, (i + 1) % n) for i in range(n)], bk), par=ph); [setattr(q, 'use_smooth', False) for q in fr_.data.polygons]; bevel(fr_, .018, 3)
    sm = D.materials.new('screen'); sm.use_nodes = True; t_ = sm.node_tree; t_.nodes.clear(); im = t_.nodes.new('ShaderNodeTexImage'); im.image = D.images.load(os.path.join(HERE, 'scripts/neel-screen.jpg')); em = t_.nodes.new('ShaderNodeEmission'); em.inputs[1].default_value = .85; t_.links.new(im.outputs[0], em.inputs[0]); o_ = t_.nodes.new('ShaderNodeOutputMaterial'); t_.links.new(em.outputs[0], o_.inputs[0]); sv = rrect(W_ - .07, H_ - .07, .10, -.0665); me = mesh(sv, [tuple(range(n))], sm); uv = me.uv_layers.new(name='UVMap').data
    for l in me.loops: x, _, z = sv[l.vertex_index]; uv[l.index].uv = (x / (W_ - .07) + .5, z / (H_ - .07) + .5)
    obj(me, par=ph); wm = mat('plane', (1, .80, .42), .35, 0, Emission_Color=(1, .55, .18, 1), Emission_Strength=.35); pl = empty(); obj(mesh([(.34, 0, 0), (-.22, .20, .05), (-.14, .03, .0), (-.17, 0, -.13), (-.14, -.03, .0), (-.22, -.20, .05)], [(0, 1, 2), (0, 2, 3), (0, 3, 4), (0, 4, 5)], wm), par=pl); [setattr(q, 'use_smooth', False) for q in pl.children[0].data.polygons]; m = Motes(M, 90, .012); light('AREA', (-2.4, -3, 4), 130, (1, .82, .6), 1.5, (0, 0, 1.6)); light('AREA', (2.6, -2, 2.4), 80, (.45, .65, 1), 1.5, (0, 0, 1.6)); light('AREA', (0, 2.6, 3.4), 160, (.5, .7, 1), 1.5, (0, 0, 1.8)); F = [diya(M, (x, y, 0), .8, 7, i) for i, (x, y) in enumerate(((-.95, -.35), (.95, -.35), (-1.35, .7), (1.35, .7)))]; c = camera(44, 5)
    P = lambda u: V3((-.15 + 1.1 * math.sin(u * 4.4) * (.35 + .65 * u), -.55 - .35 * math.sin(u * 3), 1.35 + 1.75 * u ** 1.15))
    def up(t, p): e = S(t / .45); ph.location = (0, 0, 1.52 - .9 * (1 - e) + .02 * math.sin(t * 2)); ph.rotation_euler = (.04, 0, .55 * (1 - e) - .12 + .10 * p); u = max(0, t - .3) / 1.35; q = P(u); d = (P(u + .02) - q).normalized(); pl.location = q; pl.rotation_euler = d.to_track_quat('X', 'Z').to_euler(); pl.scale = (.85 * S((t - .25) / .3) + .001,) * 3; m.at(t, lambda v, i: tuple(P(max(0, u - .55 * v * H(i, 3))) + V3((.05 * math.sin(i * 2.4), .05 * math.cos(i * 2.4), -.12 * v))), .8, S((t - .4) / .2)); [f.at(t) for f in F]; look(c, mix((.35, -5.0, 1.75), (-.1, -4.3, 1.80), glide(p)), (0, 0, 1.60))
    return up
def shot_end(M):
    """Hara Hara Mahadeva: Shiva blesses, petals fall, lamps burn."""
    s = shiva_set(M, 'shiva_bless', warm=True); nz = neck_z(s); shiva_light((0, 0, nz), 1.05, 1.25); light('POINT', (0, -.5, nz), 1.6, (.05, .32, 1), .10); trident(M, (1.02, .55, 0), .95); halo(M, (0, .50, nz + .28), 1.55, (1, .62, .22), 1.35); box((0, -.80, .50), (6, .95, 1.04), M.granite, .02); fl = [flower((0, 0, 0), .065, M.orange if i % 3 else M.yellow) for i in range(54)]; F = [diya(M, (x, y, 1.02), .6, 6, i) for i, (x, y) in enumerate(((-1.05, -.6), (-.6, -.9), (0, -1.0), (.6, -.9), (1.05, -.6)))]; c = camera(38, 5); W = Puffs(M.mist, 20)
    def up(t, p):
        s.at(t, .55 + .45 * S(t / 1.1)); s.throat(1.15); [f.at(t) for f in F]
        for i, o in enumerate(fl): u = (t * .24 + H(i)) % 1; o.location = (-1.9 + 3.8 * H(i, 3) + .12 * math.sin(t * 2 + i), -1.6 + 2.6 * H(i, 5), 4.6 - 4.7 * u); o.rotation_euler = (t * 1.5 + i, t + i * 2, 0)
        look(c, mix((-.55, -5.2, nz - .75), (.05, -3.9, nz - .30), glide(p)), mix((.05, 0, nz - .35), (.04, 0, nz - .10), glide(p)), (0, -.2, nz)); W.at(t, c, lambda i: ((-3.4 + 6.8 * H(i) + .2 * t, .5 + 5 * H(i, 3), .1 + .5 * H(i, 5)), 1.8 + 1.4 * H(i, 7), .55))
    return up
for _k in [k for k in list(globals()) if k.startswith('shot_')]: globals()[_k] = _timed(globals()[_k]) if globals()[_k].__module__ == __name__ and _k not in () else globals()[_k]
if __name__ == '__main__': run(globals(), kmats)
