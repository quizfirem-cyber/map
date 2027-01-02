"""3D shots for the Ashwatthama video. Same command line as scene3d.py. PCT=150 renders 1080x1920."""
from neel3d import *
from neel3d import _timed
CLOSE.update(ashwa_plead=(.94, .22), ashwa_wound=(.0, .55), prince_sleep=(.97, .97))
def amats(M):
    """Night palette and film-like tone curve."""
    kmats(M); v = bpy.context.scene.view_settings; v.view_transform = 'AgX'; v.look = 'AgX - Medium High Contrast'; v.exposure = .55; c = bpy.context.scene.cycles; c.transparent_max_bounces = 64
    def rock(name, a, b, sc=3., moss=0., rough=(.95, .7), bump=.06):
        m, t, p = nmat(name); N, L = t.nodes.new, t.links.new; co = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = sc; n.inputs['Detail'].default_value = 9; n.inputs['Roughness'].default_value = .62; L(co.outputs['Object'], n.inputs['Vector']); v_ = N('ShaderNodeTexVoronoi'); v_.feature = 'DISTANCE_TO_EDGE'; v_.inputs['Scale'].default_value = sc * .55; wa = N('ShaderNodeVectorMath'); wa.operation = 'MULTIPLY_ADD'; L(n.outputs['Color'], wa.inputs[0]); wa.inputs[1].default_value = (.35,) * 3; L(co.outputs['Object'], wa.inputs[2]); L(wa.outputs[0], v_.inputs['Vector']); cr = N('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .32; e[0].color = (*a, 1); e[1].position = .70; e[1].color = (*b, 1); L(n.outputs[0], cr.inputs[0]); ck = N('ShaderNodeMapRange'); L(v_.outputs[0], ck.inputs[0]); ck.inputs[2].default_value = .035; ck.inputs[3].default_value = .35; mu = N('ShaderNodeMix'); mu.data_type = 'RGBA'; mu.blend_type = 'MULTIPLY'; mu.inputs[0].default_value = .8; L(cr.outputs[0], mu.inputs[6]); L(ck.outputs[0], mu.inputs[7]); out = mu.outputs[2]
        if moss: n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = sc * .4; n2.inputs['Detail'].default_value = 8; L(co.outputs['Object'], n2.inputs['Vector']); mr = N('ShaderNodeMapRange'); L(n2.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = .56; mr.inputs[2].default_value = .70; mr.inputs[4].default_value = moss; mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(mr.outputs[0], mx.inputs[0]); L(out, mx.inputs[6]); mx.inputs[7].default_value = (.035, .055, .018, 1); out = mx.outputs[2]
        L(out, p.inputs['Base Color']); ro = N('ShaderNodeMapRange'); L(n.outputs[0], ro.inputs[0]); ro.inputs[1].default_value = .35; ro.inputs[2].default_value = .65; ro.inputs[3].default_value, ro.inputs[4].default_value = rough; L(ro.outputs[0], p.inputs['Roughness']); hh = N('ShaderNodeMath'); hh.operation = 'MULTIPLY_ADD'; L(ck.outputs[0], hh.inputs[0]); hh.inputs[1].default_value = .5; L(n.outputs[0], hh.inputs[2]); bp = N('ShaderNodeBump'); bp.inputs[0].default_value = .85; bp.inputs[1].default_value = bump; L(hh.outputs[0], bp.inputs['Height']); L(bp.outputs[0], p.inputs['Normal']); return m
    def strata():
        m, t, p = nmat('cliff'); N, L = t.nodes.new, t.links.new; co = N('ShaderNodeTexCoord'); n = N('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = .55; n.inputs['Detail'].default_value = 12; n.inputs['Roughness'].default_value = .66; mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (.45, .45, 2.6); L(co.outputs['Object'], mp.inputs[0]); L(mp.outputs[0], n.inputs['Vector']); cr = N('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .30; e[0].color = (.070, .046, .032, 1); e[1].position = .72; e[1].color = (.40, .28, .18, 1); e.new(.5).color = (.19, .125, .08, 1); L(n.outputs[0], cr.inputs[0]); ge = N('ShaderNodeNewGeometry'); sp = N('ShaderNodeSeparateXYZ'); L(ge.outputs['Normal'], sp.inputs[0]); n2 = N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = .8; n2.inputs['Detail'].default_value = 9; L(co.outputs['Object'], n2.inputs['Vector']); ad = N('ShaderNodeMath'); ad.operation = 'MULTIPLY_ADD'; L(n2.outputs[0], ad.inputs[0]); ad.inputs[1].default_value = .9; L(sp.outputs[2], ad.inputs[2]); mr = N('ShaderNodeMapRange'); L(ad.outputs[0], mr.inputs[0]); mr.inputs[1].default_value = 1.12; mr.inputs[2].default_value = 1.42; gr = N('ShaderNodeValToRGB'); q = gr.color_ramp.elements; q[0].position = .35; q[0].color = (.035, .050, .014, 1); q[1].position = .68; q[1].color = (.17, .15, .050, 1); L(n2.outputs[0], gr.inputs[0]); mx = N('ShaderNodeMix'); mx.data_type = 'RGBA'; L(mr.outputs[0], mx.inputs[0]); L(cr.outputs[0], mx.inputs[6]); L(gr.outputs[0], mx.inputs[7]); L(mx.outputs[2], p.inputs['Base Color']); p.inputs['Roughness'].default_value = .93; bp = N('ShaderNodeBump'); bp.inputs[0].default_value = 1; bp.inputs[1].default_value = .7; L(n.outputs[0], bp.inputs['Height']); L(bp.outputs[0], p.inputs['Normal']); return m
    M.old = rock('old', (.050, .042, .038), (.20, .165, .135), 3., .6); M.slab = rock('slab', (.045, .038, .035), (.13, .105, .085), 2.2, .3, (.55, .22), .03); M.mud = rock('mud', (.016, .012, .010), (.075, .055, .040), 1.6, 0, (.06, .8), .10); M.cliff = strata(); M.fort = rock('fort', (.12, .085, .06), (.38, .27, .18), 1.7, .35, (.95, .8), .12)
    M.iron = mat('iron', (.055, .050, .050), .42, .9, bump=.35, scale=26, var=.5); M.oldwood = mat('oldwood', (.085, .040, .020), .62, 0, bump=.7, scale=7, var=.55); M.canvas = mat('canvas', (.50, .38, .25), .9, 0, bump=.2, scale=40, var=.15, Subsurface_Weight=0); M.steel = mat('steel', (.72, .74, .78), .16, 1, bump=.03, scale=60); M.silk = [mat(f'silk{i}', c, .55, 0, bump=.05, scale=50, Sheen_Weight=.4) for i, c in enumerate(((.36, .02, .03), (.03, .08, .26), (.42, .22, .03), (.05, .20, .10), (.24, .04, .20)))]
    M.rain = D.materials.new('rain'); M.rain.use_nodes = True; t = M.rain.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; em = N('ShaderNodeEmission'); em.name = 'E'; em.inputs[0].default_value = (.62, .76, 1, 1); em.inputs[1].default_value = .8; tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); mx.inputs[0].default_value = .30; L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); o = N('ShaderNodeOutputMaterial'); L(mx.outputs[0], o.inputs[0])
    M.haze = smoke('haze', (.30, .42, .70), .55, .5); M.dust = smoke('dust', (1, .62, .30), .8, .40); M.smk = smoke('smk', (.10, .075, .065), 1., .9); return M
def beam(M, a, b, r0, r1, col, k=.35, n=7):
    """A visible shaft of light: crossed sheets that fade to their edges and along their length."""
    m = D.materials.new('beam'); m.use_nodes = True; t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; uv = N('ShaderNodeTexCoord'); sp = N('ShaderNodeSeparateXYZ'); L(uv.outputs['UV'], sp.inputs[0])
    def ma(op, x, y=0.): q = N('ShaderNodeMath'); q.operation = op; [L(v, q.inputs[i]) if hasattr(v, 'links') else setattr(q.inputs[i], 'default_value', v) for i, v in enumerate((x, y))]; return q.outputs[0]
    e = ma('SUBTRACT', 1., ma('POWER', ma('ABSOLUTE', ma('SUBTRACT', ma('MULTIPLY', sp.outputs[0], 2.), 1.)), 1.4)); e = ma('POWER', ma('MAXIMUM', e, 0.), 1.8); f = ma('MULTIPLY', e, ma('POWER', ma('SUBTRACT', 1., sp.outputs[1]), .8)); ns = N('ShaderNodeTexNoise'); ns.inputs['Scale'].default_value = 1.6; ns.inputs['Detail'].default_value = 4; co = uv.outputs['Object']; L(co, ns.inputs['Vector']); f = ma('MULTIPLY', f, ma('ADD', .45, ma('MULTIPLY', ns.outputs[0], 1.1))); K_ = N('ShaderNodeValue'); K_.outputs[0].default_value = k; f = ma('MULTIPLY', f, ma('DIVIDE', K_.outputs[0], n * .55)); f = ma('MINIMUM', f, 1.)
    em = N('ShaderNodeEmission'); em.inputs[0].default_value = (*col, 1); tr = N('ShaderNodeBsdfTransparent'); mx = N('ShaderNodeMixShader'); L(f, mx.inputs[0]); L(tr.outputs[0], mx.inputs[1]); L(em.outputs[0], mx.inputs[2]); o = N('ShaderNodeOutputMaterial'); L(mx.outputs[0], o.inputs[0]); a, b = V3(a), V3(b); d = (b - a).normalized(); s1 = d.orthogonal().normalized(); s2 = d.cross(s1); v, fc = [], []
    for i in range(n): w = s1 * math.cos(i * math.pi / n) + s2 * math.sin(i * math.pi / n); v += [a - w * r0, a + w * r0, b + w * r1, b - w * r1]; fc.append(tuple(range(4 * i, 4 * i + 4)))
    me = mesh([tuple(q) for q in v], fc, m); u = me.uv_layers.new(name='UVMap').data
    for i in range(n):
        for j, q in enumerate(((0, 0), (1, 0), (1, 1), (0, 1))): u[4 * i + j].uv = q
    q = obj(me); q.visible_shadow = q.visible_diffuse = q.visible_glossy = False
    def at(k_, c_=None): K_.outputs[0].default_value = k_; c_ and setattr(em.inputs[0], 'default_value', (*c_, 1))
    return at
class Rain:
    def __init__(s, M, n=420, box_=((-3, 3), (-3, 4), (0, 6)), L_=.34, w=.0035): s.b = box_; s.n = n; s.L = L_; s.w = w; s.o = obj(mesh([(0, 0, 0)] * (4 * n), [tuple(range(4 * i, 4 * i + 4)) for i in range(n)], M.rain)); s.o.visible_shadow = s.o.visible_diffuse = s.o.visible_glossy = False; r = np.random.default_rng(5); s.r = r.random((n, 4))
    def at(s, t, c, k=1., wind=.10):
        (x0, x1), (y0, y1), (z0, z1) = s.b; H_ = z1 - z0; u = (s.r[:, 2] + t * (8.5 + 2 * s.r[:, 3]) / H_) % 1; z = z1 - H_ * u; x = x0 + (x1 - x0) * s.r[:, 0] + wind * (z1 - z); y = y0 + (y1 - y0) * s.r[:, 1]; p = np.stack([x, y, z], 1); d = np.array([-wind, 0, 1.]); d /= np.linalg.norm(d); q = p + d * s.L * (.6 + .8 * s.r[:, 3:4]); vw = p - np.array(c.location); sd = np.cross(vw, d); sd /= np.linalg.norm(sd, axis=1, keepdims=True) + 1e-6; ds = np.linalg.norm(vw, axis=1, keepdims=True); w = s.w * (1 + .15 * ds) * k * np.clip((ds - 2.1) / 1.6, 0, 1); v = np.stack([p - sd * w, p + sd * w, q + sd * w * .3, q - sd * w * .3], 1); s.o.data.vertices.foreach_set('co', v.astype(np.float32).ravel()); s.o.data.update()
def flash(t, *T):                                        # lightning: a sharp double flicker at each time in T
    return min(1., sum(math.exp(-max(0, t - a) * 9) * (t >= a) + .7 * math.exp(-max(0, t - a - .13) * 11) * (t >= a + .13) for a in T))
def bolt(M, a, b, seed=1, w=.05):
    r = random.Random(seed); m = mat('bolt', (0, 0, 0), 1, Emission_Color=(.72, .82, 1, 1), Emission_Strength=9); g = Geo()
    def run_(p, q, w, d):
        P = [V3(p)]; n = 42; p, q = V3(p), V3(q); L_ = (q - p).length
        for i in range(1, n + 1): P.append(p.lerp(q, i / n) + V3([r.gauss(0, L_ * .009) for _ in range(3)]) * (i < n or d > 0))
        for i, (x, y) in enumerate(zip(P, P[1:])): g.stick(x, y, w * (1 - .6 * i / n), w * (1 - .6 * (i + 1) / n), 5); d < 3 and r.random() < .055 and run_(y, y + (q - p) * r.uniform(.15, .35) + V3((r.uniform(-.25, .25) * L_, 0, 0)), w * .4, d + 1)
    run_(a, b, w, 0); o = obj(mesh(g.v, g.f, m)); o.visible_shadow = False; return o
def brick(g, c, d, j=.0, r=R): g.put(([(sx * d[0] / 2, sy * d[1] / 2, sz * d[2] / 2) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]), Matrix.Translation(V3(c) + V3([r.uniform(-j, j) for _ in range(3)])) @ Euler([r.uniform(-j, j) * .35 for _ in range(3)]).to_matrix().to_4x4())
def flat(g, m, bv=.02, n=2): o = obj(mesh(g.v, g.f, m)); [setattr(p, 'use_smooth', False) for p in o.data.polygons]; return bevel(o, bv, n)
def masonry(g, plane, u0, u1, z0, z1, at, th, hole=None, bw=1.0, bh=.52, r=None):
    """Coursed stone wall. plane 'x': wall at x=at running along y; 'y': wall at y=at running along x. hole=(u0,u1,z1) leaves a doorway."""
    r = r or random.Random(3); k = 0; z = z0
    while z < z1 - .05:
        h = min(bh * r.uniform(.85, 1.15), z1 - z); u = u0 - (k % 2) * bw * .5
        while u < u1:
            w = bw * r.uniform(.75, 1.3); a, b = max(u0, u), min(u1, u + w); u += w
            if b - a < .06: continue
            for a2, b2 in ([(a, b)] if not hole or z > hole[2] - .1 else [q for q in ((a, min(b, hole[0])), (max(a, hole[1]), b)) if q[1] - q[0] > .05]): c = ((a2 + b2) / 2, z + h / 2); d = (b2 - a2 - .018, h - .018); brick(g, (at, c[0], c[1]) if plane == 'x' else (c[0], at, c[1]), (th, d[0], d[1]) if plane == 'x' else (d[0], th, d[1]), .012, r)
        z += h; k += 1
def doorleaf(M, w, h, side):
    """One studded wooden door leaf hinged at its outer edge; side -1 or +1."""
    e = empty(); g = Geo(); n = 5; r = random.Random(6)
    for i in range(n): brick(g, (0, -side * w * (i + .5) / n, h / 2), (.10, w / n - .012, h), .004, r)
    o = flat(g, M.oldwood, .008); o.parent = e; g = Geo(); [brick(g, (-.065, -side * w / 2, z), (.03, w * .97, .17), 0) for z in (h * .14, h * .38, h * .62, h * .86)]; o = flat(g, M.iron, .008); o.parent = e; s = []
    for z in (h * .14, h * .38, h * .62, h * .86): s += [ball((-.085, -side * w * (i + .5) / 6, z), .030, M.iron, (.8, 1, 1), 14) for i in range(6)]
    for z in (h * .26, h * .50, h * .74): s += [ball((-.055, -side * w * (i + .5) / 4, z), .042, M.brass, (.7, 1, 1), 14) for i in range(4)]
    j = join_mesh(s[:24]); j.parent = e; j = join_mesh(s[24:]); j.parent = e; return e
def old_linga(M):
    """Weathered Shivalingam at the origin; its front faces -X, its crown is at z=2.55."""
    st = mat('lstone', (.030, .030, .034), .30, 0, bump=.28, scale=11, var=.35, Coat_Weight=.35, Coat_Roughness=.25); P = (0, 0, .55); lathe([(0, 0), (.78, 0), (.8, .1), (.58, .2), (.53, .36), (.66, .5), (.88, .57), (.9, .7), (.82, .75), (0, .75)], P, st, 96); lathe([(.42, .7)] + [(.42, .7 + i * .12) for i in range(1, 8)] + [(.42 * math.cos(a), 1.54 + .46 * math.sin(a)) for a in [k * math.pi / 16 for k in range(1, 9)]], P, st, 96)
    for dz in (0, .1, .2): tube([(-.428 * math.cos(a), .428 * math.sin(a), 1.82 + dz) for a in [k * .09 for k in range(-9, 10)]], .020, M.ash)
    ball((-.445, 0, 1.92), .045, M.red, (.35, 1, 1), 18); box((0, 0, .27), (2.5, 2.9, .54), M.slab, .05)
def hibiscus(M, s=.24, loc=(0, 0, 2.56)):
    """A fresh red hibiscus with dew on its petals."""
    m, t, b = nmat('petal'); N, L = t.nodes.new, t.links.new; uv = N('ShaderNodeUVMap'); uv.uv_map = 'UVMap'; sp = N('ShaderNodeSeparateXYZ'); L(uv.outputs[0], sp.inputs[0]); cr = N('ShaderNodeValToRGB'); e = cr.color_ramp.elements; e[0].position = .05; e[0].color = (.10, .0, .012, 1); e[1].position = .9; e[1].color = (.60, .006, .010, 1); e.new(.35).color = (.36, .002, .008, 1); L(sp.outputs[1], cr.inputs[0]); L(cr.outputs[0], b.inputs['Base Color']); w = N('ShaderNodeTexWave'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (9, .4, 1); L(uv.outputs[0], mp.inputs[0]); L(mp.outputs[0], w.inputs['Vector']); w.inputs['Distortion'].default_value = 1.5; bp = N('ShaderNodeBump'); bp.inputs[0].default_value = .35; bp.inputs[1].default_value = .012; L(w.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); b.inputs['Roughness'].default_value = .42; b.inputs['Subsurface Weight'].default_value = .12; b.inputs['Subsurface Scale'].default_value = .02; b.inputs['Subsurface Radius'].default_value = (1, .2, .1); b.inputs['Sheen Weight'].default_value = .05; dwm = mat('dew', (.80, .16, .15), .02, 0, Transmission_Weight=.45, IOR=1.33, Coat_Weight=1, Emission_Color=(1, .2, .15, 1), Emission_Strength=.04); root = empty(loc); root.scale = (s,) * 3; nu, nv = 25, 19; dew = []
    for p in range(5):
        v, f = [], []; a0 = p * math.tau / 5
        for i in range(nu):
            for j in range(nv): u = j / (nv - 1); q = i / (nu - 1) * 2 - 1; wd = .66 * (.16 + .84 * S(u / .62)) * math.sqrt(max(0, 1 - max(0, (u - .62) / .385) ** 2.4)); x = u * 1.05; y = q * wd; z = .16 + .66 * u - .52 * u ** 2.6 + .10 * u * math.sin(q * 7 + p) * u + .035 * u ** 3 * math.sin(q * 11 + p * 2) + .10 * (1 - q * q) * math.sin(u * 3) + .012 * p; v.append((x * math.cos(a0) - y * math.sin(a0), x * math.sin(a0) + y * math.cos(a0), z))
        f = [(i * nv + j, (i + 1) * nv + j, (i + 1) * nv + j + 1, i * nv + j + 1) for i in range(nu - 1) for j in range(nv - 1)]; me = mesh(v, f, m); ul = me.uv_layers.new(name='UVMap').data; k = 0
        for i in range(nu - 1):
            for j in range(nv - 1):
                for (a, b2) in ((i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)): ul[k].uv = (a / (nu - 1), b2 / (nv - 1)); k += 1
        o = obj(me, par=root); q = o.modifiers.new('t', 'SOLIDIFY'); q.thickness = .014; q = o.modifiers.new('s', 'SUBSURF'); q.levels = q.render_levels = 1; r = random.Random(p); dew += [(v[r.randrange(4, nu - 4) * nv + r.randrange(5, nv - 2)], r.uniform(.011, .027)) for _ in range(9)]
    st = mat('stamen', (.80, .10, .05), .5, Subsurface_Weight=.2); an = mat('anther', (1, .62, .08), .7); P = [(.10 * u * u, .03 * u, .12 + .98 * u) for u in [k / 10 for k in range(11)]]; o = tube(P, .030, st); o.parent = root; r = random.Random(2)
    for i in range(46): u = .45 + .5 * r.random(); a = r.uniform(0, 6.3); c = V3((.10 * u * u, .03 * u, .12 + .98 * u)); d = V3((math.cos(a), math.sin(a), .3)) * r.uniform(.07, .12); g = Geo(); g.stick(c, c + d, .006, .005, 5); o = obj(mesh(g.v, g.f, st), par=root); o = ball(c + d, .019, an, seg=8); o.parent = root
    for i in range(5): a = i * math.tau / 5; o = ball(V3((.10, .03, 1.10)) + V3((math.cos(a) * .05, math.sin(a) * .05, .03)), .026, st, seg=10); o.parent = root
    for i in range(5): a = (i + .5) * math.tau / 5; o = ball((.28 * math.cos(a), .28 * math.sin(a), .10), .24, M.leaf, (1, .35, .14), 14); o.rotation_euler = (0, -.5, a); o.parent = root
    for c, r_ in dew: o = ball(V3(c) + V3((0, 0, r_ * .35 + .008)), r_, dwm, (1, 1, .7), 14); o.parent = root
    return root
def crypt(M, flower_=True, door=0., open_=False):
    """The locked temple: a small stone cell, door towards -X, a slit window high on the +Y side."""
    world((.010, .016, .035), 1.); g = Geo(); r = random.Random(3); masonry(g, 'x', -3.1, 3.1, 0, 5.2, 3.0, .5, r=r); masonry(g, 'x', -3.1, 3.1, 0, 5.2, -5.4, .5, (-1.15, 1.15, 3.4), r=r); open_ or masonry(g, 'y', -5.6, 3.2, 0, 5.2, -3.1, .5, r=r)
    masonry(g, 'y', -5.6, 3.2, 0, 2.9, 3.1, .5, r=r); masonry(g, 'y', -5.6, -.95, 2.9, 5.2, 3.1, .5, r=r); masonry(g, 'y', .25, 3.2, 2.9, 5.2, 3.1, .5, r=r); masonry(g, 'y', -.95, .25, 4.15, 5.2, 3.1, .5, r=r); flat(g, M.old, .03); g = Geo()
    for x in range(-6, 4):
        for y in range(-3, 4): brick(g, (x * .98 + .4 * (y % 2), y * .98, -.12), (.965, .965, .24), .006, r)
    flat(g, M.slab, .018); g = Geo(); [brick(g, (x, 0, 4.95), (.5, 6.6, .5), .01, r) for x in (-4.4, -2.4, -.3, 1.8)]; brick(g, (-1.2, 0, 5.3), (10, 7, .3), 0, r); flat(g, M.old, .03)
    for y in ((2.55,) if open_ else (-2.55, 2.55)):                              # old pilasters
        for x in (-3.4, 2.4): box((x, y, 2.2), (.55, .55, 4.4), M.old, .04); box((x, y, .25), (.8, .8, .5), M.old, .05); box((x, y, 4.1), (.85, .85, .28), M.old, .05); [(O.mesh.primitive_torus_add(location=(x, y, z), major_radius=.34, minor_radius=.07), add(cur(), M.old)) for z in (1.2, 2.9)]
    old_linga(M); F = hibiscus(M) if flower_ else None; r = random.Random(8); lf = mesh(*leaf_geo(n=6), M.wleaf)
    for i in range(40): o = obj(lf, (r.uniform(-5, 2.5), r.choice((-1, 1)) * r.uniform(1.3, 2.7), .03)); o.scale = (r.uniform(.07, .14),) * 3; o.rotation_euler = (r.uniform(-.4, .4), r.uniform(-.4, .4), r.uniform(0, 6))
    Ls, Rs = doorleaf(M, 1.15, 3.35, 1), doorleaf(M, 1.15, 3.35, -1); Ls.location = (-5.35, 1.15, 0); Rs.location = (-5.35, -1.15, 0)
    def set_door(a): Ls.rotation_euler = (0, 0, a); Rs.rotation_euler = (0, 0, -a)
    set_door(door); return F, set_door
def moon_window(M, col=(.45, .62, 1), e=900, k=.5, tgt=(0, 0, 1.9), reach=.90):
    """Light falling through the slit window onto the stone."""
    a = V3((-.35, 3.4, 3.6)); d = (V3(tgt) - a); S_ = light('SPOT', a + d * -.9, e, col, .30, tgt); S_.data.spot_size = .62; S_.data.spot_blend = .5; b = beam(M, a, a + d * reach, .42, .80, col, k); return S_, b
class Hero(Cast):
    """Ashwatthama. gem/wound switch his jewel and the gash it leaves; walk() strides with planted feet."""
    V = 1.02                                             # metres per walk cycle at scale 1
    def __init__(s, M, who, loc, face, k=1.6, seed=0, gem=False, wound=1., wet=False):
        Cast.__init__(s, M, who, loc, face, k, seed); s.gem = [o for o in s.me if '_mani' in o.name]; s.gash = [o for o in s.me if '_gash' in o.name]; s.show(gem, wound); [setattr(o, 'hide_render', True) for o in s.me if ('hair1' in o.name or 'hair2' in o.name) and who in ('ashwa_walk', 'ashwa_plead')]; s.h = float(s.K[0][:, 2].max())
        for m in {m for o in s.me for m in o.data.materials if m}:
            b = m.node_tree.nodes.get('Principled BSDF')
            if b and m.name.startswith('skin'): b.inputs['Roughness'].default_value = .30 if wet else .44; b.inputs['Coat Weight'].default_value = .55 if wet else .10; b.inputs['Coat Roughness'].default_value = .12
            if b and wet and m.name.startswith(('hair', 'cloak', 'rag')): b.inputs['Roughness'].default_value *= .80; b.inputs['Sheen Weight'].default_value = .05
    def show(s, gem, wound):
        for o in s.gem: o.hide_render = not gem
        for o in s.gash:
            o.hide_render = gem or wound <= 0
            for m in o.data.materials: m.node_tree.nodes['Principled BSDF'].inputs['Emission Strength'].default_value = wound * .16
    def dark(s, k=.5):
        for m in {m for o in s.me for m in o.data.materials if m and m.name.startswith('cloak')}: b = m.node_tree.nodes['Principled BSDF']; b.inputs['Sheen Weight'].default_value *= k
    def head(s, dz=-.12): return s.world((0, 0, s.h + dz))
    def walk(s, t, rate, nod=0, yaw=0, ph=0.): s.ph = (t * rate + ph) % 1; s.at(t, s.ph, nod, yaw)
    def hand(s):
        if not hasattr(s, 'hid'): c0 = s.K[0]; q = np.where((c0[:, 0] < -.20) & (c0[:, 2] > .30 * s.h) & (c0[:, 2] < .62 * s.h))[0]; s.hid = q[np.argsort(c0[q, 2])[:160]]; s.ids = s.hid
        return s.palm(s.ph)
def sword(M):
    e = empty(); g = Geo(); n = 24; v = []
    for i in range(n + 1): u = i / n; w = .050 * (1 + .25 * math.sin(u * 3.0)) * max(0, 1 - max(0, u - .82) / .18) ** .7 + .0015; c = .05 * math.sin(u * 2.4); z = .10 + 1.15 * u; v += [(c - w, 0, z), (c, .009, z), (c + w, 0, z), (c, -.009, z)]
    o = obj(mesh(v, [(4 * i + j, 4 * i + (j + 1) % 4, 4 * i + 4 + (j + 1) % 4, 4 * i + 4 + j) for i in range(n) for j in range(4)], M.steel), par=e); [setattr(p, 'use_smooth', False) for p in o.data.polygons]; g.stick((0, 0, -.14), (0, 0, .10), .020, .022, 12); g.stick((-.13, 0, .09), (.13, 0, .09), .020, .020, 10); o = obj(mesh(g.v, g.f, M.brass), par=e); q = ball((0, 0, -.16), .038, M.brass, seg=16); q.parent = e; return e
def stars(M, n=420, y=34, seed=4):
    r = random.Random(seed); st = Geo(); oc = ([(0, 0, -1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1)], [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)])
    for _ in range(int(n * 1.5)): st.put(oc, Matrix.Translation((r.uniform(-26, 26), y, r.uniform(-6, 38))) @ Matrix.Scale((.012 + .034 * r.random() ** 4) * y / 34, 4))
    return obj(mesh(st.v, st.f, M.moon))
def storm(k=1.): world((1, 1, 1), 1); sky([(.075, .105, .20), (.022, .034, .078), (.004, .007, .020)], k * .34); return bpy.context.scene.world.node_tree.nodes['Background'].inputs[1]
def ground(M, y0=-9, y1=34, amp=.16, x=16, m=None): return grid(lambda X, Y: ridged(X, Y, .22, 5, 4.2) * amp - amp * .9 + .25 * np.clip((Y - 7) / 10, 0, 1) ** 2 * ridged(X, Y, .12, 4, 8.) * 3, -x, x, y0, y1, 170, 210, m or M.mud)[0]
# --- the locked temple
def shot_lock(M):
    """Night: the temple door is shut and the old lock snaps closed."""
    world((.010, .016, .04), 1); g = Geo(); r = random.Random(3); masonry(g, 'x', -4, 4, 0, 5.5, .12, .5, (-1.15, 1.15, 3.4), r=r); flat(g, M.old, .03); L_, R_ = doorleaf(M, 1.15, 3.35, 1), doorleaf(M, 1.15, 3.35, -1); L_.location = (0, 1.15, 0); R_.location = (0, -1.15, 0); z = 1.52
    for sy in (-1, 1): box((-.10, sy * .17, z), (.05, .22, .12), M.iron, .012); O.mesh.primitive_torus_add(location=(-.155, sy * .055, z), major_radius=.050, minor_radius=.013, rotation=(0, math.pi / 2, 0) if 0 else (math.pi / 2, 0, 0)); add(cur(), M.iron)
    lb = mat('lockbrass', (.52, .30, .10), .34, 1, bump=.35, scale=18, var=.35); K = empty((-.19, 0, z)); o = box((0, 0, -.27), (.085, .27, .25), lb, .028); o.parent = K; o = ball((0, 0, -.395), .134, lb, (.31, 1, .42), 40); o.parent = K; o = box((-.046, 0, -.27), (.008, .19, .17), M.brass, .006); o.parent = K; sh = tube([(0, -.085, -.16), (0, -.085, .0), (0, -.075, .055), (0, 0, .088), (0, .075, .055), (0, .085, .0), (0, .085, -.16)], .019, M.steel); sh.parent = K
    o = ball((-.053, 0, -.27), .026, M.iron, (.35, 1, 1), 20); o.parent = K; ky = empty((-.05, 0, -.27), K); g = Geo(); g.stick((-.19, 0, 0), (.02, 0, 0), .0095, .0095, 12); o = obj(mesh(g.v, g.f, M.iron), par=ky); O.mesh.primitive_torus_add(location=(-.232, 0, 0), major_radius=.042, minor_radius=.0095, rotation=(math.pi / 2, 0, 0)); o = add(cur(), M.iron); o.parent = ky
    W = light('POINT', (-1.0, -.8, z + .3), 0, (1, .55, .22), .07); light('AREA', (-2.2, 2.4, z + 1.8), 100, (.35, .52, 1), 1.2, (0, 0, z)); light('AREA', (-1.0, -2.2, z + .2), 14, (.35, .5, 1), .8, (0, 0, z - .2)); c = camera(58, 2.0); P_ = Puffs(M.haze, 10); m = Motes(M, 30, .0035)
    def up(t, p):
        u = S((t - .22) / .16); b = math.exp(-max(0, t - .38) * 9) * math.sin(max(0, t - .38) * 42) * (t > .38); sh.location.z = .075 * (1 - u); K.rotation_euler = (.05 * b + .012 * math.sin(t * 5), 0, 0); K.location.z = z - .012 * b; ky.rotation_euler = (-1.45 * S((t - .55) / .32), 0, 0); ky.location.x = -.05 - .55 * S((t - 1.05) / .4) ** 1.4; ky.hide_render = False
        W.location = (-.95 + .05 * math.sin(t * 3) - .8 * S((t - 1.1) / .7), -.72 - .9 * S((t - 1.1) / .7), z + .34 + .04 * math.sin(t * 4.1)); W.data.energy = 30 * (1 + .25 * noise.noise((t * 7, 0, 0))) * (1 - .62 * S((t - 1.15) / .65)); m.at(t, lambda u, i: (-.25 - .8 * H(i, 3), -.7 + 1.4 * H(i, 5), z - .7 + 1.5 * u), .25)
        look(c, mix((-1.60, -.62, z + .12), (-1.18, -.16, z - .10), glide(p)), mix((-.1, .04, z - .02), (-.15, .0, z - .15), glide(p)), (-.22, 0, z - .2))
    return up
def shot_empty(M):
    """Inside: nobody. Only moonlight on the stone."""
    F, door = crypt(M, False); S_, b = moon_window(M, e=6500, k=.75); light('AREA', (-4.6, 0, 4.2), 60, (.30, .45, 1), 2.5, (0, 0, 1)); light('AREA', (2.5, -2.2, 3.8), 90, (.35, .5, 1), 1, (0, 0, 2)); D_ = light('AREA', (-5.0, 0, 1.6), 0, (1, .55, .24), .8, (0, 0, 1.2)); c = camera(30, 4); m = Motes(M, 70, .006); P_ = Puffs(M.haze, 16)
    def up(t, p): D_.data.energy = 60 * (1 - S(t / .35)); m.at(t, lambda u, i: (-1.6 + 2.4 * H(i, 3) + .1 * math.sin(6 * u), 2.6 - 4.4 * H(i, 5), .6 + 3. * u), .1); look(c, mix((-4.7, -1.5, 1.10), (-4.0, -1.05, 1.35), glide(p)), mix((0, .1, 1.95), (0, .05, 1.85), glide(p)), (-.3, 0, 1.9)); P_.at(t, c, lambda i: ((-3.5 + 5.5 * H(i) + .1 * t, -2 + 4 * H(i, 3), .15 + .25 * H(i, 5)), 1.5 + H(i, 7), .55))
    return up
def shot_dawn(M):
    """The cold beam turns to gold, and something red is lying on the Shivalingam."""
    F, door = crypt(M, True); S_, b = moon_window(M, e=1500, k=.55); fl = light('AREA', (-4.6, 0, 4.2), 26, (.30, .45, 1), 2.5, (0, 0, 1)); D_ = light('AREA', (-5.1, 0, 1.9), 0, (1, .66, .32), 1.6, (0, 0, 1.8)); c = camera(40, 3); m = Motes(M, 90, .006); w = bpy.context.scene.world.node_tree.nodes['Background']; L2 = light('AREA', (2.5, -2.2, 3.8), 30, (.4, .55, 1), 1, (0, 0, 2))
    def up(t, p): k = S((t - .15) / 1.15); co = mix((.45, .62, 1), (1, .62, .26), k); S_.data.color = co; S_.data.energy = 5000 + 1200 * k; b(.55 + .55 * k, co); fl.data.color = mix((.3, .45, 1), (1, .7, .45), k); fl.data.energy = 26 + 40 * k; D_.data.energy = 170 * k; L2.data.color = mix((.4, .55, 1), (1, .72, .45), k); door(-.16 * S((t - .9) / 1.1)); w.inputs[0].default_value = (*mix((.010, .016, .035), (.06, .042, .028), k), 1); m.at(t, lambda u, i: (-1.8 + 2.8 * H(i, 3) + .1 * math.sin(6 * u), 2.6 - 4.4 * H(i, 5), .6 + 3. * u), .12, .6 + k); look(c, mix((-3.9, 1.05, 1.5), (-2.7, .55, 2.55), glide(p)), mix((0, .05, 1.85), (0, 0, 2.42), glide(p)), (-.2, 0, 2.5))
    return up
def shot_flower(M):
    """Macro: a fresh flower, wet with dew."""
    F, door = crypt(M, True, -.2); S_, b = moon_window(M, (1, .66, .30), 2300, .45); light('AREA', (-2.6, -1.4, 3.4), 42, (1, .80, .58), .8, (0, 0, 2.6)); light('AREA', (1.6, -1.0, 3.3), 60, (1, .62, .32), .5, (0, 0, 2.6)); light('AREA', (-1.4, 1.6, 2.5), 10, (.5, .65, 1), .7, (0, 0, 2.6)); c = camera(80, 2.4); m = Motes(M, 60, .0035); dr = ball((0, 0, 0), .010, D.materials['dew'], (1, 1, 1.3), 16); F.rotation_euler = (.0, -.30, .5)
    def up(t, p): q = S((t - .5) / .5); F.scale = (.24 + .006 * math.sin(t * 2),) * 3; dr.location = (-.235, -.055, 2.63 - .0 * q - 1.2 * max(0, t - 1.05) ** 2); dr.hide_render = t > 1.5; m.at(t, lambda u, i: (-.9 + 1.6 * H(i, 3), -.6 + 1.2 * H(i, 5), 2.3 + .9 * u), .14); a = -.55 + .75 * glide(p); d = 1.85 - .40 * glide(p); look(c, (-d * math.cos(a), d * math.sin(a), 3.02 - .10 * p), (0, 0, 2.64), (-.10, 0, 2.66))
    return up
# --- the fort
def temple(M, loc, s=1., m=None):
    """Small stone shrine with a curved tower and a saffron flag."""
    m = m or M.fort; e = empty(loc); e.scale = (s,) * 3; old = set(D.objects); box((0, 0, .25), (4.2, 4.2, .5), m, .05); box((0, 0, 1.6), (3.0, 3.0, 2.4), m, .05); [box((sx * 1.3, -1.9, 1.5), (.35, .35, 2.1), m, .03) for sx in (-1, 1)]; box((0, -1.9, 2.7), (3.3, .9, .35), m, .04); box((0, -1.53, 1.35), (1.1, .12, 1.9), M.black, .01)
    for k in range(13): u = k / 12; w = 3.1 * (1 - u ** 1.7 * .78); box((0, 0, 2.95 + k * .30), (w, w, .31), m, .03); box((0, 0, 2.95 + k * .30), (w * .55, w * 1.07, .24), m, .04); box((0, 0, 2.95 + k * .30), (w * 1.07, w * .55, .24), m, .04)
    ball((0, 0, 6.95), .48, m, (1, 1, .5), 24); ball((0, 0, 7.3), .2, M.gold, (1, 1, 1.5), 16); g = Geo(); g.stick((0, 0, 7.2), (0, 0, 9.0), .03, .02, 8); obj(mesh(g.v, g.f, M.iron))
    for o in set(D.objects) - old - {e}:
        if not o.parent: o.parent = e
    n = 18; fl = obj(mesh([(0, 0, 0)] * (2 * n), [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) for i in range(n - 1)], mat('flag', (.95, .26, .02), .7, Emission_Color=(1, .25, .02, 1), Emission_Strength=.08)), (0, 0, 8.9), e)
    def at(t): v = []; [v.extend((1.5 * u, .16 * u * math.sin(u * 7 - t * 7), -.06 * u - w * (.75 * (1 - u * .9)) + .05 * math.sin(u * 5 - t * 6) * u) for w in (0, 1)) for u in [i / (n - 1) for i in range(n)]]; fl.data.vertices.foreach_set('co', [q for p_ in v for q in p_]); fl.data.update()
    return at
def fort_hill(M):
    """Asirgarh: walls and round bastions crowning a flat-topped hill."""
    ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1))
    def h(X, Y): d = np.hypot(X / 1.35, Y) + 2.2 * (ridged(X, Y, .05, 3, 2.) - .9); return 10.5 * ss((21 - d) / 8.5) + ridged(X, Y, .10, 6, 3.3) * (1.6 * ss((d - 10) / 5) + .15) + 2.5 * ss((21 - d) / 20) - 1.5 + 5 * ss((np.hypot(X, Y) - 44) / 30) * ridged(X, Y, .035, 5, 7.)
    G, X, Y = grid(h, -75, 75, -52, 98, 300, 300, M.cliff); R_ = lambda a: 10.2 * (1 + .10 * math.sin(a * 3 + 1) + .05 * math.sin(a * 5)); pt = lambda a: V3((1.35 * R_(a) * math.cos(a), R_(a) * math.sin(a), 0)); g = Geo(); n = 190; r = random.Random(2); zt = 13.2
    for i in range(n):
        a, b = pt(i * math.tau / n), pt((i + 1) * math.tau / n); c = (a + b) / 2; d = b - a; M4 = Matrix.Translation((c.x, c.y, 0)) @ Matrix.Rotation(math.atan2(d.y, d.x), 4, 'Z'); L_ = d.length
        for (w, t_, z, hh) in ((L_ + .03, .8, zt - 1.9, 3.9), (L_ + .03, .95, zt + .05, .16), (L_ * .56, .5, zt + .42, .62)): g.put(([(sx * w / 2, sy * t_ / 2, z + sz * hh / 2) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]), M4)
    flat(g, M.fort, .03, 1)
    for i in range(15):
        a = i * math.tau / 15 + .1; q = pt(a); lathe([(1.35, -5), (1.18, 0), (1.15, .9), (1.3, 1.0), (1.3, 1.25), (1.12, 1.25), (1.12, .9), (0, .9)], (q.x, q.y, zt), M.fort, 28, 0); g = Geo()
        for j in range(12): b = j * math.tau / 12; g.put(([(sx * .17, sy * .12, sz * .28) for sx in (-1, 1) for sy in (-1, 1) for sz in (-1, 1)], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]), Matrix.Translation((q.x + 1.2 * math.cos(b), q.y + 1.2 * math.sin(b), zt + 1.5)) @ Matrix.Rotation(b + math.pi / 2, 4, 'Z'))
        flat(g, M.fort, .02, 1)
    for x, y, w, d_, hh in ((-6, 3, 4, 3, 2.4), (6.5, 2.5, 3.5, 3.5, 3.), (-2.5, 6.5, 5, 2.5, 2.2), (8.5, -2, 2.6, 2.2, 2.)): box((x, y, 12 + hh / 2), (w, d_, hh + 1), M.fort, .06); box((x, y, 12.6 + hh), (w + .3, d_ + .3, .2), M.fort, .04)
    fl = temple(M, (.4, -1.2, 12.1), .82); bush = mat('bush', (.060, .075, .022), .9, bump=.6, scale=6, var=.5); g = Geo(); O.mesh.primitive_ico_sphere_add(subdivisions=2, radius=1); a = cur(); ico = ([tuple(v.co * (1 + .35 * noise.noise(v.co * 2.2))) for v in a.data.vertices], [tuple(p.vertices) for p in a.data.polygons]); D.objects.remove(a); Z = np.array([v.co.z for v in G.data.vertices]).reshape(300, 300)
    for _ in range(1100):
        i, j = r.randrange(4, 296), r.randrange(4, 250); z = Z[i, j]
        if z > 10.5 or abs(Z[i + 1, j] - z) > .75: continue
        s = r.uniform(.25, .75); g.put(ico, Matrix.Translation((X[i, j], Y[i, j], z + .2 * s)) @ Matrix.Diagonal((s * r.uniform(.8, 1.4), s * r.uniform(.8, 1.4), s * .9, 1)))
    obj(mesh(g.v, g.f, bush)); return fl
def shot_fort(M):
    """Dawn over the fort of Asirgarh."""
    fl = fort_hill(M); world((1, 1, 1), 1); sky([(1, .50, .20), (.50, .33, .36), (.07, .12, .32)], .9); light('SUN', (-9, -1.5, 3.4), 5.2, (1, .60, .30), .02, (0, 0, 0)); light('SUN', (5, -8, 6), .55, (.5, .62, 1), .3, (0, 0, 0)); c = camera(34); P_ = Puffs(M.dust, 46); sun = ball((-46, 120, 21), 4.2, mat('sun', (0, 0, 0), 1, Emission_Color=(1, .62, .25, 1), Emission_Strength=9), seg=32); B = []
    for i in range(9): o = obj(mesh([(0, 0, 0), (-.5, .08, 0), (-.9, -.1, 0), (.5, .08, 0), (.9, -.1, 0), (0, -.35, 0)], [(0, 1, 5), (1, 2, 5), (0, 5, 3), (3, 5, 4)], M.black)); B.append(o)
    def up(t, p):
        fl(t); look(c, mix((30, -41, 17.5), (13, -33, 25.5), glide(p)), mix((1.5, 0, 11.0), (.4, 0, 12.2), glide(p))); P_.at(t * .6, c, lambda i: ((-34 + 68 * H(i) + 1.5 * t, -26 + 44 * H(i, 3) if i % 3 else 24 + 20 * H(i, 2), 1.0 + 4.5 * H(i, 5)), 15 + 9 * H(i, 7), .62))
        for i, o in enumerate(B): o.location = (-9 + 2.1 * i + 3.0 * t + H(i) * 2, -14 + 4 * H(i, 3), 18.5 + 2.4 * H(i, 5) + .3 * math.sin(t * 2 + i)); f_ = .5 * math.sin(t * 11 + i * 1.7); me = o.data.vertices; [setattr(me[a], 'co', (me[a].co.x, me[a].co.y, f_ * k)) for a, k in ((1, .4), (2, .9), (3, .4), (4, .9))]; o.data.update(); o.rotation_euler = (0, 0, -1.2); o.scale = (.55,) * 3
    return up
def shot_who(M):
    """A hooded figure stands in the temple doorway, a flower in his hand."""
    F, door = crypt(M, False, -1.75); s = Hero(M, 'ashwa_walk', (-7.3, 0, -.02), 0, 1.36, 1, wound=.6); BK = light('AREA', (-10.5, .6, 3.6), 400, (.55, .70, 1), 2.4, (-5, 0, 1.6)); light('AREA', (-4.6, 0, 4.2), 9, (.30, .45, 1), 2.5, (0, 0, 1)); light('AREA', (1.2, 2.2, 3.5), 16, (.4, .55, 1), .8, (0, 0, 2.2)); c = camera(38, 2.4); fh = hibiscus(M, .125, (0, 0, 0)); KL = light('AREA', (0, 0, 0), 9, (1, .72, .5), .5); P_ = Puffs(M.haze, 22); rn = Rain(M, 160, ((-9.5, -6.2), (-1.4, 1.4), (0, 4))); box((-9, 0, -.12), (7, 9, .2), M.slab, .01)
    def up(t, p):
        r_ = .62; s.walk(t, r_, ph=.10); d = .98 * r_ * 1.36 * t; s.o.location.x = -7.3 + d; f = flash(t, .12, 1.25); BK.data.energy = 420 + 1700 * f; fh.location = s.hand() + V3((.05, 0, .02)); fh.rotation_euler = (0, .9, 0); rn.at(t, c); q_ = s.hand(); KL.location = q_ + V3((1.0, -.5, .5)); KL.rotation_euler = (q_ - KL.location).to_track_quat('-Z', 'Y').to_euler()
        look(c, mix((-1.5, .75, .95), (-2.5, .45, 1.45), glide(p)), mix((-5.8, -.05, 1.85), (-6.2, .0, 1.80), glide(p)), (-6.6, 0, 1.9)); P_.at(t, c, lambda i: ((-8 + 7 * H(i) + .2 * t, -1.6 + 3.2 * H(i, 3), .1 + .45 * H(i, 5)), 1.5 + H(i, 7), .6))
    return up
def shot_name(M):
    """Villagers below the fort whisper a name."""
    world((1, 1, 1), 1); sky([(.10, .15, .32), (.030, .050, .14), (.005, .010, .035)], .42); stars(M, 420, 34, 4); ground(M, amp=.05); W = Cast(M, 'woman_whisper', (-.60, .10, 0), .15, 1.58, 5); m_ = Cast(M, 'man_whisper', (.62, .30, 0), math.pi - .15, 1.6, 2); E = [Flame((.02, -1.0 + .0 * i, .16), .62 - .12 * i, M.flame, 34 - 12 * i, None, i) for i in range(2)]; E[1].o.location.x = .14; g = Geo(); [g.stick((.34 * math.cos(a), -1 + .34 * math.sin(a), .05), (-.06 * math.cos(a), -1 - .06 * math.sin(a), .24), .05, .04, 8) for a in [k * math.tau / 7 for k in range(7)]]; obj(mesh(g.v, g.f, M.oldwood))
    for x, y, w in ((-4.3, 6.5, 3.2), (4.6, 7.5, 3.6)): box((x, y, 1.2), (w, 2.6, 2.4), M.clay, .06); o = lathe([(w * .85, 2.2), (.1, 4.2), (0, 4.25)], (x, y, 0), M.canvas, 24, 0); box((x + .3, y - 1.32, 1.35), (.8, .06, .7), mat('win', (0, 0, 0), 1, Emission_Color=(1, .45, .12, 1), Emission_Strength=3.5), .01)
    hl, _, _ = grid(lambda X, Y: np.clip(7.4 - np.maximum(0, np.abs(X - .6) - 4.6) ** 1.3 * 1.1 - np.maximum(0, np.abs(Y - 31) - 2.5) ** 1.3 * 1.0, -2, 9) + ridged(X, Y, .2, 5, 2.) * .55 - .3, -14, 15, 20, 42, 120, 60, M.cliff); g = Geo(); [brick(g, (-3.4 + .5 * i, 29.5, 7.0), (.5, .6, 2.8), 0) for i in range(17)]; [brick(g, (-3.4 + .5 * i, 29.5, 8.55), (.27, .5, .34), 0) for i in range(17)]; [brick(g, (x, 29.4, 7.2), (1.2, 1.2, 4.0), 0) for x in (-3.5, .8, 4.8)]; flat(g, M.fort, .03); light('AREA', (6, 22, 16), 2600, (.5, .66, 1), 4, (.5, 30, 7)); temple(M, (1.9, 31.5, 7.3), .42)
    light('AREA', (-3.4, 2.4, 4.0), 210, (.40, .56, 1), 1.4, (0, .2, 2)); light('AREA', (3.6, 2.2, 4.0), 210, (.40, .56, 1), 1.4, (0, .2, 2)); K = light('AREA', (0, -2.4, 1.2), 46, (1, .50, .20), .7, (0, .2, 2.1)); c = camera(44, 2.8); m = Motes(M, 46, .008); P_ = Puffs(M.haze, 16)
    def up(t, p):
        [e.at(t * 1.4) for e in E]; K.data.energy = 50 * (1 + .30 * noise.noise((t * 6, 0, 0))); m_.at(t, .30 + .70 * S((t + .2) / .9), .14 * math.sin(t * 6)); W.at(t, .0, .10 * S((t - .9) / .5), .35 * S((t - .7) / .6)); m.at(t, lambda u, i: (.1 + .5 * math.sin(i * 2.4 + u * 3) * (.3 + u), -1 + .3 * H(i, 3), .4 + 2.9 * u), .5)
        look(c, mix((-.55, -4.5, 2.15), (.15, -3.7, 2.25), glide(p)), mix((0, .2, 2.28), (.02, .2, 2.24), glide(p)), (0, .1, 2.2)); P_.at(t, c, lambda i: ((-8 + 16 * H(i) + .2 * t, 7 + 12 * H(i, 3), .5 + 1.4 * H(i, 5)), 4.5, .7))
    return up
def shot_ashwa(M):
    """Ashwatthama: lightning shows the face under the hood."""
    bg = storm(.9); ground(M, amp=.10); s = Hero(M, 'ashwa_walk', (0, .25, 0), -math.pi / 2, 1.6, 3, wound=1.2, wet=True); hz = s.head(-.13).z; g = Geo(); masonry(g, 'y', -7, 7, 0, 6, 5.5, .6, r=random.Random(9)); flat(g, M.old, .03); BL = bolt(M, (2.6, 19, 15), (1.3, 19, 4.5), 4, .022); Lf = light('AREA', (-2.0, -2.4, hz + .9), 20, (.62, .76, 1), .8, (0, 0, hz)); R1 = light('AREA', (1.5, 1.6, hz + .8), 90, (.45, .62, 1), .8, (0, 0, hz)); R2 = light('AREA', (-1.6, 1.3, hz + .6), 60, (.45, .62, 1), .7, (0, 0, hz)); W = light('POINT', (0, -.42, hz + .05), .5, (1, .06, .03), .03); light('AREA', (.5, -1.6, hz - .8), 7, (1, .45, .25), .5, (0, 0, hz)); rn = Rain(M, 520, ((-2.2, 2.0), (-1.6, 4), (hz - 2.2, hz + 2)), .26, .0026); c = camera(70, 2.0); P_ = Puffs(M.haze, 18)
    def up(t, p):
        s.walk(t, .5, .10 - .22 * S(t / .7), 0, .22); s.o.location.y = .25 - .5 * 1.6 * .5 * t; f = flash(t, .06, .55); Lf.data.energy = 16 + 120 * f; bg.default_value = .30 + 1.5 * f; BL.hide_render = f < .25; W.data.energy = .09 * (1 + .4 * math.sin(t * 9)); rn.at(t, c); q = s.head(-.13); W.location = q + V3((0, -.34, .06)); look(c, mix((.32, -3.0, hz - .22), (.06, -2.45, hz - .10), glide(p)), q + V3((0, 0, -.13)), q + V3((0, -.18, 0))); P_.at(t, c, lambda i: ((-3 + 6 * H(i) + .4 * t, 1.6 + 3 * H(i, 3), hz - 2.2 + 2.4 * H(i, 5)), 2.2, .5))
    return up
# --- the last night of the war
def tent(M, loc, s=1., m=None, lit=0.):
    m = m or M.canvas; n = 48; v = []
    for i in range(n):
        a = i * math.tau / n; sc = 1 + .030 * math.cos(a * 12)
        for r_, z in ((1.55, 0), (1.50, .9), (1.42, 1.35), (.95, 1.95), (.45, 2.65), (.05, 3.35)): v.append((r_ * sc * math.cos(a), r_ * sc * math.sin(a), z))
    o = obj(mesh(v, [(i * 6 + j, (i + 1) % n * 6 + j, (i + 1) % n * 6 + j + 1, i * 6 + j + 1) for i in range(n) for j in range(5)], m), loc); o.scale = (s,) * 3; ball((loc[0], loc[1], loc[2] + 3.42 * s), .09 * s, M.gold, (1, 1, 1.6), 14); g = Geo(); g.stick((loc[0], loc[1], loc[2] + 3.3 * s), (loc[0], loc[1], loc[2] + 4.2 * s), .02, .015, 6); g.put(([(0, 0, 0), (.75 * s, .1, -.18 * s), (0, 0, -.38 * s)], [(0, 1, 2)]), Matrix.Translation((loc[0], loc[1], loc[2] + 4.2 * s))); obj(mesh(g.v, g.f, M.silk[0])); d = obj(mesh([(-.34, -1.585, 0), (.34, -1.585, 0), (.0, -1.50, 1.5)], [(0, 1, 2)], mat('glow', (0, 0, 0), 1, Emission_Color=(1, .42, .10, 1), Emission_Strength=lit)), loc); d.scale = (s,) * 3; return o
def wheel(M, loc, s=1., rot=(0, 0, 0)):
    e = empty(loc); O.mesh.primitive_torus_add(major_radius=1, minor_radius=.075, major_segments=48); a = add(cur(), M.oldwood); a.parent = e; O.mesh.primitive_torus_add(major_radius=1.06, minor_radius=.03, major_segments=48); a = add(cur(), M.iron); a.parent = e; g = Geo(); [g.stick((.1 * math.cos(q), .1 * math.sin(q), 0), (.98 * math.cos(q), .98 * math.sin(q), 0), .045, .035, 8) for q in [k * math.tau / 12 for k in range(12) if k not in (3, 4)]]; g.stick((0, 0, -.16), (0, 0, .16), .17, .17, 16); o = obj(mesh(g.v, g.f, M.oldwood), par=e); e.scale = (s,) * 3; e.rotation_euler = rot; return e
def debris(M, n=70, seed=5, x=7, y=(-3, 14), clear=1.0):
    r = random.Random(seed); g, h = Geo(), Geo()
    for i in range(n):
        p = V3((r.uniform(-x, x), r.uniform(*y), -.05))
        if abs(p.x) < clear: continue
        d = V3((r.uniform(-.55, .55), r.uniform(-.55, .55), 1)).normalized(); L_ = r.uniform(.6, 1.1) if i % 4 else r.uniform(1.8, 2.8); g.stick(p, p + d * L_, .012 if i % 4 else .02, .012 if i % 4 else .018, 6)
        if i % 4: [h.put(([(0, 0, 0), (.055, 0, -.05), (.055, 0, -.22), (0, 0, -.18)], [(0, 1, 2, 3)]), Matrix.Translation(p + d * L_) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4() @ Matrix.Rotation(k * 2.09, 4, 'Z')) for k in range(3)]
        else: h.put(([(-.06, 0, 0), (0, .02, 0), (.06, 0, 0), (0, -.02, 0), (0, 0, .3)], [(0, 1, 4), (1, 2, 4), (2, 3, 4), (3, 0, 4)]), Matrix.Translation(p + d * L_) @ d.to_track_quat('Z', 'Y').to_matrix().to_4x4())
    obj(mesh(g.v, g.f, M.oldwood)); obj(mesh(h.v, h.f, M.steel)); [ball((r.choice((-1, 1)) * r.uniform(clear + .4, x), r.uniform(*y), .05), .42, M.brass, (1, 1, .22), 24) for _ in range(7)]
def shot_camp(M):
    """Kurukshetra, the last night: he walks sword in hand towards the sleeping camp."""
    world((1, 1, 1), 1); sky([(.34, .13, .07), (.085, .060, .11), (.010, .014, .045)], .9); stars(M, 380, 34, 6); crescent(M, (5.2, 30, 15.5), 1.3); ground(M, amp=.14); s = Hero(M, 'ashwa_walk', (0, -1.2, 0), math.pi / 2, 1.55, 2, gem=True); [setattr(o, 'hide_render', True) for o in s.me if 'skirt' in o.name]; sw = sword(M); sw.scale = (1.35,) * 3; debris(M, 110); wheel(M, (-2.5, 2.6, .75), .95, (1.25, .1, .5)); wheel(M, (2.9, 5.2, .35), .9, (.35, .2, 0)); [tent(M, q, k, M.silk[2] if i == 1 else None, 5 if i in (0, 1, 2) else 2.5) for i, (q, k) in enumerate((((-2.9, 9.0, 0), 1.1), ((.9, 12.0, 0), 1.55), ((4.5, 10.4, 0), 1.15), ((-6.4, 13.5, 0), 1.3), ((7.6, 15, 0), 1.3), ((-2.6, 17.5, 0), 1.3)))]; F = []
    for i, (x, y) in enumerate(((-1.55, 6.2), (2.1, 7.6), (-4.6, 6.6), (5.5, 6.8))): g = Geo(); g.stick((x, y, 0), (x, y, 1.9), .04, .035, 8); obj(mesh(g.v, g.f, M.oldwood)); F.append(Flame((x, y, 1.9), .55, M.flame, 70, None, i))
    light('AREA', (4.0, 1.5, 6.5), 420, (.42, .58, 1), 2, (0, 1, 1.5)); light('AREA', (-3.2, -4.4, 3.5), 60, (.45, .6, 1), 1.6, (0, 0, 1.6)); light('AREA', (0, 6.5, 2.5), 160, (1, .46, .16), 2, (0, 0, 1.4)); c = camera(33, 4); P_ = Puffs(M.smk, 20); H_ = Puffs(M.haze, 18); m = Motes(M, 70, .012)
    def up(t, p):
        r_ = .80; s.walk(t, r_); y = -1.2 + .98 * r_ * 1.55 * t; s.o.location.y = y; h = s.hand(); sw.location = h; sw.rotation_euler = V3((.62, .10 + .20 * math.sin(s.ph * math.tau), -.72)).to_track_quat('Z', 'Y').__matmul__(Euler((0, 0, 1.3)).to_quaternion()).to_euler(); [f.at(t) for f in F]; m.at(t, lambda u, i: (-6 + 12 * H(i, 3) + .8 * u, 4 + 8 * H(i, 5), .3 + 5 * u), .3)
        look(c, mix((-1.25, y - 4.7, .75), (.75, y - 3.9, 1.95), glide(p)), mix((.1, y + 1.5, 2.15), (.1, y + 2, 1.95), glide(p)), (0, y, 1.8)); P_.at(t, c, lambda i: (lambda v: ((-5.5 + 3.8 * (i % 4) + .9 * v + .3 * math.sin(i), 9.5 + 5 * H(i, 3), 2.2 + 6.5 * v), 1.6 + 3.5 * v, .7 * math.sin(math.pi * v)))((t * .16 + H(i)) % 1)); H_.at(t, c, lambda i: ((-8 + 16 * H(i) + .3 * t, 2 + 11 * H(i, 3), .2 + .5 * H(i, 5)), 3.2, .5))
    return up
def sleepers(M):
    """The five sons of Draupadi asleep side by side, heads towards +Y."""
    lay = empty((0, 0, .46)); lay.rotation_euler = (-math.pi / 2, 0, 0); xs = (-2.3, -1.15, 0, 1.15, 2.3); s = Cast(M, 'prince_sleep', (xs[0], 0, 0), -math.pi / 2, 1.22, 2, [((x, 0, 0), -math.pi / 2 + .0) for x in xs[1:]]); s.o.parent = lay; [setattr(e, 'parent', lay) for e, _ in s.cl]; tp = 1.22 * float(s.K[0][:, 2].max()); r = random.Random(3)
    zr = mat('zari', (.62, .36, .07), .5, .35, bump=.25, scale=140, var=.3)
    for i, x in enumerate(xs):
        box((x, tp * .5, .16), (1.0, tp + .35, .26), M.oldwood, .03); box((x, tp * .5, .32), (.94, tp + .25, .12), M.cream, .05); ball((x, tp - .10, .42), .30, M.silk[(i + 2) % 5], (1.25, .62, .34), 32)
        def h(X, Y, x=x, i=i): d = (X - x) / .43; u = Y / (tp * .66); return .42 + .33 * np.exp(-np.abs(d) ** 5) * (.78 + .22 * np.clip(u * 1.5, 0, 1)) + .12 * np.exp(-((Y - .10) / .20) ** 2) * np.exp(-np.abs(d) ** 5) + .014 * np.sin(Y * 9 + 2.4 * np.sin(X * 5 + i) + i) * np.exp(-np.abs(d) ** 6) + .012 * np.sin(X * 31 + 3 * np.sin(Y * 3 + i)) * np.clip(np.abs(d) - .5, 0, 1) - .10 * np.clip(np.abs(d) - 1.35, 0, 1)
        q, _, _ = grid(h, x - .50, x + .50, -.06, tp * .66, 50, 90, M.silk[i]); md = q.modifiers.new('t', 'SOLIDIFY'); md.thickness = .02; q, _, _ = grid(lambda X, Y, h=h: h(X, Y) + .012, x - .505, x + .505, tp * .625, tp * .664, 50, 8, zr); md = q.modifiers.new('t', 'SOLIDIFY'); md.thickness = .022; q, _, _ = grid(lambda X, Y, h=h: h(X, Y) + .008, x - .503, x + .503, tp * .595, tp * .604, 50, 4, zr)
    nm = {o.data.name for o in s.me if 'lower' in o.name}
    for o in D.objects: o.type == 'MESH' and o.data.name in nm and setattr(o, 'hide_render', True)
    return s, lay, tp
def shot_sleep(M):
    """Five young princes asleep; a shadow slides over them."""
    world((.012, .012, .022), 1); s, lay, tp = sleepers(M); O.mesh.primitive_plane_add(size=14); add(cur(), M.silk[0]); wl = mat('tentwall', (.20, .085, .045), .9, 0, bump=.05, scale=60, var=.1); g, X, Z = grid(lambda X, Y: 0 * X, -7, 15, 0, 5.6, 290, 4, wl); g.rotation_euler = (math.pi / 2, 0, 0); g.location = (0, tp + .95, 0); [setattr(v, 'co', (v.co.x, v.co.y, .07 * math.sin(v.co.x * 7))) for v in g.data.vertices]; F = [Flame((-3.15, tp + .25, 1.15), .34, M.flame, 26, None, 1), Flame((3.15, tp + .25, 1.15), .34, M.flame, 26, None, 5)]; [lathe([(0, 0), (.2, 0), (.05, .1), (.04, .9), (.16, 1.05), (.2, 1.13), (0, 1.1)], (x, tp + .25, 0), M.brass, 32) for x in (-3.15, 3.15)]; light('AREA', (0, tp - 1.2, 4.0), 70, (1, .55, .25), 2.4, (0, tp * .6, .4)); light('AREA', (-4.5, -1.5, 3.5), 40, (.4, .55, 1), 2, (0, tp * .6, .4)); K = light('SPOT', (-.6, -5.6, 2.7), 1500, (.50, .66, 1), .06, (.1, tp * .75, .4)); K.data.spot_size = 1.1; K.data.spot_blend = .6; a = Hero(M, 'ashwa_walk', (-1.9, -3.9, 0), math.pi / 2, 1.35, 1); sw = sword(M); sw.scale = (1.2,) * 3; c = camera(37, 4); m = Motes(M, 30, .006)
    def up(t, p): [f.at(t) for f in F]; s.at(t, 0); u = S(t / 1.2); a.walk(t, .55); a.o.location.x = -1.9 + 1.5 * u; sw.location = a.hand(); sw.rotation_euler = (2.2, 0, 0); m.at(t, lambda u, i: (-3 + 6 * H(i, 3), tp * H(i, 5), .7 + 2 * u), .15); look(c, mix((-5.1, tp * .5 - 1.35, 3.0), (-4.5, tp * .5 - 1.0, 2.65), glide(p)), mix((-.75, tp * .86, .62), (-.95, tp * .90, .62), glide(p)), (-1.15, tp * .8, .6))
    return up
def shot_slay(M):
    """The deed, seen only as a shadow on the tent wall; then the lamp dies."""
    world((.004, .004, .008), 1); g, X, Z = grid(lambda X, Y: 0 * X, -5, 5, 0, 6, 300, 4, M.canvas); [setattr(v, 'co', (v.co.x, v.co.y, .05 * math.sin(v.co.x * 5) + .02 * math.sin(v.co.x * 13 + 1))) for v in g.data.vertices]; g.rotation_euler = (math.pi / 2, 0, 0); t_ = M.canvas.node_tree; b = t_.nodes['Principled BSDF']; tl = t_.nodes.new('ShaderNodeBsdfTranslucent'); tl.inputs[0].default_value = (.95, .55, .26, 1); mx = t_.nodes.new('ShaderNodeMixShader'); mx.inputs[0].default_value = .8; t_.links.new(b.outputs[0], mx.inputs[1]); t_.links.new(tl.outputs[0], mx.inputs[2]); t_.links.new(mx.outputs[0], t_.nodes['Material Output'].inputs[0]); s = Hero(M, 'ashwa_strike', (.15, 1.35, 0), .35, 1.5, 1, gem=True); c0 = s.K[4]; s.ids = np.argsort(-c0[:, 2])[:240]; sw = sword(M); sw.scale = (1.25, 1, 1.35)
    K = light('POINT', (-.15, 4.6, 1.5), 420, (1, .50, .18), .035); g = Geo(); [g.stick((x, -.04, 0), (x, -.04, 6), .035, .035, 8) for x in (-2.3, 2.3)]; obj(mesh(g.v, g.f, M.oldwood)); ground(M, -6, 0, .05); light('AREA', (-3, -4, 4), 26, (.4, .55, 1), 1.5, (0, 0, 1)); box((0, 1.5, .30), (2.3, .9, .5), M.oldwood, .04); ball((.8, 1.5, .72), .2, M.cream, (1.3, 1, .8), 24); o = ball((-.2, 1.5, .62), .3, M.silk[0], (3.2, 1, .55), 32); dr = mat('blood', (.20, .0, .004), .25, 0, Coat_Weight=1); sp = [ball((0, 0, 0), .020 + .03 * H(i, 5), dr, (1, .3, 1), 12) for i in range(26)]; c = camera(40, 5); m = Motes(M, 24, .006)
    def up(t, p):
        u = S(t / .62) * (1 - S((t - .88) / .12)); s.at(t, u); h = s.palm(u); sw.location = h; A = -1.05 * u + 1.95 * (1 - u) if t < .88 else 1.95 - 3.0 * u; sw.rotation_euler = (0, mix((1.9,), (-.75,), u)[0], .35); k = 1 - S((t - .96) / .10); k2 = S((t - 1.08) / .25); K.data.energy = 420 * k * (1 + .22 * noise.noise((t * 7, 0, 0))) + 85 * k2; K.data.color = mix((1, .50, .18), (.30, .46, 1), k2)
        for i, o in enumerate(sp): o.hide_render = True
        m.at(t, lambda u, i: (-2 + 4 * H(i, 3), -1 * H(i, 5), .5 + 3 * u), .2); look(c, mix((-.5, -6.9, 1.65), (.1, -5.9, 2.2), glide(p)), mix((-.05, 0, 2.55), (-.05, 0, 2.75), glide(p)))
    return up
# --- the curse
def field(M, dawn=0.):
    """The battlefield after the slaughter."""
    bg = storm(1.) if not dawn else None
    if dawn: world((1, 1, 1), 1); sky([(.95, .34, .10), (.30, .16, .20), (.035, .045, .12)], .8)
    ground(M, amp=.13); debris(M, 120, 9, 8, (1.5, 16), .2); wheel(M, (-2.9, 3.6, .7), 1., (1.3, .1, .4)); wheel(M, (3.3, 6.5, .4), .9, (.4, .3, 0)); [tent(M, q, k) for q, k in (((-6.5, 14, 0), 1.3), ((6.8, 16, 0), 1.4))]; return bg
def krishna_light(hz, k=1.): light('AREA', (-2.3, -2.9, hz + 1.1), 150 * k, (1, .80, .56), 1.1, (0, 0, hz)); light('AREA', (2.6, -1.4, hz + .4), 60 * k, (.45, .62, 1), 1.2, (0, 0, hz)); light('AREA', (1.5, 2.2, hz + 1.2), 260 * k, (1, .66, .34), .9, (0, 0, hz)); light('AREA', (-1.7, 2.1, hz + 1.), 200 * k, (.55, .72, 1), .9, (0, 0, hz))
def shot_krishna(M):
    """Krishna arrives, and his hand rises."""
    field(M, 1); s = Cast(M, 'krishna_curse', (0, 0, 0), -math.pi / 2, 1.6, 1); hz = 1.6 * (float(s.K[0][:, 2].max()) - .12); krishna_light(hz); halo(M, (0, .75, hz + .05), 1.75, (1, .66, .26), .60); c = camera(40, 3.4); m = Motes(M, 70, .010); P_ = Puffs(M.dust, 24); S_ = Puffs(M.smk, 14)
    def up(t, p): s.at(t, S((t - .25) / .85)); m.at(t, lambda u, i: (-2.4 + 4.8 * H(i, 3), -1.5 + 3.5 * H(i, 5), .3 + 3.8 * u), .25); look(c, mix((-.85, -4.9, .95), (-.25, -3.7, 1.75), glide(p)), mix((0, 0, 1.85), (0, 0, hz - .28), glide(p)), (0, -.2, hz)); P_.at(t, c, lambda i: ((-5 + 10 * H(i) + .3 * t, 1.5 + 6 * H(i, 3), .1 + .9 * H(i, 5)), 2.6, .7)); S_.at(t, c, lambda i: ((-7 + 14 * H(i) + .3 * t, 12, 2 + 4 * H(i, 5)), 5, .6))
    return up
def shot_gem(M):
    """The jewel he was born with is drawn out of his forehead."""
    field(M); s = Hero(M, 'ashwa_wound', (0, 0, 0), -math.pi / 2, 1.6, 2, gem=True, wet=False); q0 = V3(s.gem[0].data.vertices[16].co) ; hz = s.head(-.10).z; g0 = s.world(q0); light('AREA', (-1.5, -2.2, hz + .8), 46, (1, .78, .56), .7, (0, 0, hz)); light('AREA', (1.7, .9, hz + .5), 90, (.45, .62, 1), .6, (0, 0, hz)); light('AREA', (-1.5, 1.0, hz + .5), 60, (.5, .66, 1), .6, (0, 0, hz)); G = light('POINT', g0, 0, (1, .22, .08), .03); c = camera(88, 2.2); m = Motes(M, 70, .0035); J = s.gem[0].copy(); J.data = s.gem[0].data.copy(); J.shape_key_clear() if J.data.shape_keys else None; bpy.context.collection.objects.link(J); J.parent = None; cen = sum((V3(v.co) for v in J.data.vertices), V3()) / len(J.data.vertices); [setattr(v, 'co', V3(v.co) - cen) for v in J.data.vertices]; gm = J.data.materials[0].copy(); J.data.materials[0] = gm; b = gm.node_tree.nodes['Principled BSDF']; J.scale = (1.7,) * 3; R1 = halo(M, (0, 0, 0), .26, (1, .30, .10), .55)
    def up(t, p):
        e = S((t - .35) / .95); s.at(t, .30 * S((t - .3) / .7), -.15 * S(t / .5)); i_ = .30 * S((t - .3) / .7); g_ = s.gem[0].matrix_world
        kb = s.gem[0].data.shape_keys.key_blocks; cn = sum((V3(v.co) for v in kb['Basis'].data), V3()) / len(kb['Basis'].data); c4 = sum((V3(v.co) for v in kb['K1'].data), V3()) / len(kb['K1'].data); c5 = sum((V3(v.co) for v in kb['K2'].data), V3()) / len(kb['K2'].data); w_ = i_ * 4; cc = cn.lerp(c4, min(1, w_)) if w_ < 1 else c4.lerp(c5, w_ - 1); home_ = s.world(cc)
        s.show(t < .35, .6 + 1.2 * e); J.hide_render = t < .35; P = home_ + V3((.05 * e, -.34 * e, .05 * e + .012 * math.sin(t * 6))); J.location = P; J.rotation_euler = (.2 * e, .3 * e, math.pi + math.pi / 2 - math.pi / 2 + 1.6 * e); J.scale = (1.6 + .7 * e,) * 3; b.inputs['Emission Strength'].default_value = .12 + .22 * e; G.location = P + V3((0, -.05, 0)); G.data.energy = .35 + 1.3 * e; R1.location = P + V3((0, .05, 0)); R1.hide_render = True; R1.scale = (.25 + .75 * e,) * 3
        m.at(t, lambda u, i: tuple(home_.lerp(P, u) + V3((.07 * math.sin(i * 2.4 + u * 5) * (.3 + u), 0, .07 * math.cos(i * 2.4 + u * 5) * (.3 + u)))), 1.1, S((t - .35) / .3)); look(c, mix((-.42, -2.05, hz + .02), (.34, -2.0, hz + .05), glide(p)), mix((0, -.05, hz - .05), (.02, -.15, hz + .0), glide(p)), home_ + V3((0, -.12 * e, 0)))
    return up
def shot_curse(M):
    """Krishna speaks the curse under a breaking storm."""
    bg = field(M); s = Cast(M, 'krishna_curse', (0, 0, 0), -math.pi / 2, 1.6, 1); hz = 1.6 * (float(s.K[0][:, 2].max()) - .12); krishna_light(hz, .95); Lf = light('AREA', (-3, -3, hz + 2), 0, (.7, .82, 1), 1, (0, 0, hz)); hl = halo(M, (0, .85, hz + .05), 1.9, (.55, .70, 1), .30); CH_ = empty((0, .7, hz + .05)); q = chakra(M, CH_); CH_.hide_render = True; B = [bolt(M, (-5.5, 24, 19), (-4.0, 24, 5), 7, .030), bolt(M, (6.0, 25, 19), (4.0, 25, 6), 12, .030)]; c = camera(56, 2.6); rn = Rain(M, 380, ((-2.4, 2.2), (-2.5, 4), (hz - 2.2, hz + 2)), .28, .0028); P_ = Puffs(M.haze, 22); CH_.scale = (.001,) * 3
    def up(t, p): f1, f2 = flash(t, .35), flash(t, 1.2); f = max(f1, f2); s.at(t, 1. - .06 * math.sin(t * 9) ** 2 * (t < 1.7), .16 * math.sin(t * 7) * .5); bg.default_value = .30 + 1.5 * f; B[0].hide_render = f1 < .25; B[1].hide_render = f2 < .25; Lf.data.energy = 260 * f; rn.at(t, c); look(c, mix((.55, -3.9, hz - .85), (-.15, -2.9, hz - .42), glide(p)), mix((-.06, 0, hz - .05), (-.08, 0, hz - .03), glide(p)), (0, -.2, hz)); P_.at(t, c, lambda i: ((-5 + 10 * H(i) + .5 * t, 2.5 + 5 * H(i, 3), hz - 2.4 + 3 * H(i, 5)), 3.2, .6))
    return up
def shot_nodeath(M):
    """He clutches the wound and screams: death will never come."""
    bg = field(M); s = Hero(M, 'ashwa_wound', (0, 0, 0), -math.pi / 2, 1.6, 2, wound=1.6, wet=True); hz = s.head(-.12).z; Lf = light('AREA', (-2.4, -2.6, hz + 1.3), 50, (.62, .76, 1), .9, (0, 0, hz)); light('AREA', (1.9, 1.3, hz + .7), 130, (.45, .62, 1), .8, (0, 0, hz)); light('AREA', (-1.9, 1.3, hz + .6), 95, (.45, .62, 1), .8, (0, 0, hz)); light('AREA', (1.2, -2.2, hz - .9), 12, (1, .42, .20), .8, (0, 0, hz)); W = light('POINT', (0, -.5, hz), 1, (1, .05, .02), .04); W.hide_render = False; B = bolt(M, (3.6, 22, 19), (2.2, 22, 5), 21, .030); c = camera(54, 2.4); rn = Rain(M, 560, ((-2.4, 2.2), (-2, 4), (hz - 2.2, hz + 2)), .27, .0028); P_ = Puffs(M.haze, 20)
    def up(t, p): u = S((t - .05) / .5); f = flash(t, .30, .95); s.at(t, u, -.25 * u + .05 * math.sin(t * 26) * u); Lf.data.energy = 34 + 170 * f; bg.default_value = .30 + 1.5 * f; B.hide_render = f < .25; W.location = s.head(-.10) + V3((0, -.38, .06)); W.data.energy = .14 * (1 + .35 * math.sin(t * 15)); rn.at(t, c); sh = .012 * u; look(c, V3(mix((.5, -3.5, hz + .05), (.12, -2.65, hz - .05), glide(p))) + V3(noise.noise_vector((t * 11, 1, 2))) * sh, mix((0, 0, hz - .10), (0, 0, hz - .12), glide(p)), (0, -.22, hz)); P_.at(t, c, lambda i: ((-5 + 10 * H(i) + .5 * t, 2.5 + 5 * H(i, 3), hz - 2.4 + 2.6 * H(i, 5)), 3, .6))
    return up
def shot_wander(M):
    """Three thousand years alone: days and nights race over one walking figure."""
    w = bpy.context.scene.world; world((1, 1, 1), 1); sky([(.9, .45, .2), (.3, .3, .4), (.05, .1, .3)], 1.); ra = next(n for n in w.node_tree.nodes if n.type == 'VALTORGB').color_ramp.elements; s = Hero(M, 'ashwa_walk', (0, 0, 0), 0, 1.5, 2, wound=1.); st = stars(M, 620, 46, 4); sm = D.materials.new('st'); sm.use_nodes = True; b = sm.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (0, 0, 0, 1); b.inputs['Emission Color'].default_value = (1, .96, .88, 1); st.data.materials[0] = sm
    ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); G = grid(lambda X, Y: ridged(X, Y, .16, 5, 5.1) * (.20 + 2.6 * ss((Y - 9) / 22)) * ss((np.abs(Y) + .0) / 3.0 * .9 + .10) - .045, -12, 62, -5, 34, 420, 190, M.cliff)[0]; su = ball((0, 0, 0), 2.1, mat('sund', (0, 0, 0), 1, Emission_Color=(1, .62, .26, 1), Emission_Strength=11), seg=32); mo = ball((0, 0, 0), 1.35, mat('moond', (0, 0, 0), 1, Emission_Color=(.82, .9, 1, 1), Emission_Strength=3.5), seg=32); SL = light('SUN', (0, 0, 10), 3, (1, .7, .4), .02); K = light('AREA', (0, 0, 0), 60, (.6, .75, 1), 1.6); c = camera(36, 0); P_ = Puffs(M.dust, 30); r = random.Random(4); g = Geo()
    for i in range(16):                                  # dead trees along the way
        x, y = -6 + 4.1 * i + r.uniform(-1, 1), r.uniform(3.6, 10)
        def br(p, d, L_, w_, n):
            q = p + d * L_; g.stick(p, q, w_, w_ * .7, 7)
            if n: [br(q, (d + V3((r.uniform(-.8, .8), r.uniform(-.5, .5), r.uniform(-.1, .5)))).normalized(), L_ * r.uniform(.6, .8), w_ * .62, n - 1) for _ in range(3 if n > 2 else 2)]
        br(V3((x, y, -.2)), V3((r.uniform(-.1, .1), 0, 1)).normalized(), r.uniform(.9, 1.5), .11, 4)
    obj(mesh(g.v, g.f, M.oldwood))
    def up(t, p):
        r_ = .92; s.walk(t, r_, .25); x = .98 * r_ * 1.5 * t * 1.0; s.o.location.x = x; s.o.location.z = -.055; day = t * 1.05 + .18; a = day * math.tau; el = math.sin(a); k = S((el + .18) / .5); du = math.exp(-(el / .28) ** 2)
        zen, mid, hor = mix((.006, .012, .05), (.10, .24, .58), k), mix((.02, .035, .11), (.34, .50, .74), k), mix((.05, .07, .17), (.72, .74, .74), k); hor = mix(hor, (1, .34, .08), du * .9); mid = mix(mid, (.55, .22, .24), du * .7); es = sorted(ra, key=lambda e: e.position)
        for e, q in zip(es, (hor, mid, zen)): e.color = (*q, 1)
        cx = x + .3; su.location = (cx - 13 * math.cos(a), 44, 4 + 16 * el); mo.location = (cx + 13 * math.cos(a), 44, 4 + 16 * -el); SL.rotation_euler = V3((math.cos(a) * 1.0, .55 * -1 + 0, -max(.16, abs(el)))).normalized().to_track_quat('-Z', 'Y').to_euler() if el > 0 else V3((-math.cos(a), -.5, -max(.2, abs(el)))).normalized().to_track_quat('-Z', 'Y').to_euler(); SL.data.energy = 3.4 * k + .55 * (1 - k); SL.data.color = mix(mix((.5, .65, 1), (1, .92, .8), k), (1, .48, .18), du); b.inputs['Emission Strength'].default_value = 4 * (1 - k); st.location.x = cx - 1.5 * t
        K.location = (x - 1.4, -4.2, 3.4); K.rotation_euler = (V3((x, 0, 1.6)) - K.location).to_track_quat('-Z', 'Y').to_euler(); K.data.energy = 40 + 40 * k; look(c, mix((x + 1.9, -6.6, .95), (x + .9, -5.5, 1.45), glide(p)), mix((x + .25, 0, 2.15), (x + .15, 0, 2.0), glide(p))); P_.at(t * 3, c, lambda i: ((x - 9 + 18 * ((H(i) + .5 * t * (.6 + .5 * H(i, 2))) % 1), 2.5 + 13 * H(i, 3), .2 + 1.2 * H(i, 5)), 4.2, .45 * (.3 + .7 * k)))
    return up
# --- today
def shot_alive(M):
    """Tonight, on a wet highway, headlights sweep over a hooded walker."""
    bg = storm(.8); rd = mat('asphalt', (.022, .022, .025), .22, 0, bump=.25, scale=60, var=.4, Coat_Weight=.6, Coat_Roughness=.08); box((0, 20, -.06), (7.4, 90, .1), rd, .001); ground(M, -12, 60, .18, 24, M.mud).location.z = -.12; wl = mat('line', (.75, .75, .70), .5); [box((.0, -6 + 3.4 * i, -.004), (.14, 1.7, .012), wl, .002) for i in range(18)]; [box((x, 20, -.004), (.12, 90, .012), wl, .002) for x in (-3.3, 3.3)]; s = Hero(M, 'ashwa_walk', (-1.75, 2.4, 0), -math.pi / 2, 1.5, 2, wound=.9, wet=True); hz = s.head().z; lp = mat('lampg', (0, 0, 0), 1, Emission_Color=(1, .58, .22, 1), Emission_Strength=30); g = Geo(); LL = []
    for i in range(6): y = 3.5 + 8.5 * i; g.stick((-4.3, y, 0), (-4.3, y, 6.6), .075, .05, 10); g.stick((-4.3, y, 6.55), (-2.7, y, 6.95), .045, .035, 8); box((-2.55, y, 6.93), (.62, .2, .09), M.iron, .02); box((-2.55, y, 6.87), (.5, .14, .03), lp, .005); i < 4 and LL.append((light('SPOT', (-2.55, y, 6.8), 900, (1, .58, .24), .12, (-2.2, y, 0)), beam(M, (-2.55, y, 6.8), (-2.2, y, .2), .15, 2.1, (1, .58, .24), .20)))
    for l, _ in LL: l.data.spot_size = 1.5; l.data.spot_blend = .8
    obj(mesh(g.v, g.f, M.iron)); V_ = empty(); bd = mat('paint', (.30, .012, .016), .16, .3, Coat_Weight=1); gl = mat('glass', (.01, .012, .016), .04, 0, Coat_Weight=1); o = box((0, 0, .62), (1.75, 4.1, .62), bd, .16); o.parent = V_; o = box((0, .25, 1.12), (1.5, 2.2, .62), gl, .22); o.parent = V_; o = box((0, .3, 1.42), (1.3, 1.6, .08), bd, .04); o.parent = V_; hd = mat('headl', (0, 0, 0), 1, Emission_Color=(.95, .97, 1, 1), Emission_Strength=40)
    for x in (-.62, .62): o = ball((x, -2.03, .66), .14, hd, (1.3, .35, .75), 20); o.parent = V_
    for x in (-.82, .82):
        for y in (-1.3, 1.3): O.mesh.primitive_cylinder_add(radius=.34, depth=.22, location=(x, y, .34), rotation=(0, math.pi / 2, 0), vertices=32); o = bevel(add(cur(), M.black, False), .04); o.parent = V_
    HL = []
    for x in (-.62, .62): l = light('SPOT', (x, -2.2, .7), 1500, (.92, .95, 1), .08); l.data.spot_size = .75; l.data.spot_blend = .6; l.rotation_euler = (math.pi / 2 - .05, 0, math.pi); l.parent = V_; HL.append(l)
    light('AREA', (-4.2, .2, hz + 1), 70, (.45, .6, 1), 1, (-1.7, 1.5, hz)); FL = light('AREA', (-.9, -1.2, hz - .1), 22, (1, .74, .50), .5, (-1.7, 1.5, hz)); rn = Rain(M, 620, ((-4, 3.2), (-2.5, 9), (0, 5)), .32, .0032); c = camera(40, 3.2); P_ = Puffs(M.haze, 24)
    def up(t, p):
        r_ = .68; s.walk(t, r_, .12, .5 * S((t - .9) / .4) * (1 - S((t - 1.7) / .5))); y = 2.4 - .98 * r_ * 1.5 * t; s.o.location.y = y; FL.location.y = y - 1.5; V_.location = (1.65, 27 - 15.5 * t, .03); rn.at(t, c); look(c, mix((-.55, -3.4, 1.15), (-1.05, -2.6, 1.75), glide(p)), mix((-1.15, 2.4, 1.95), (-1.45, 1.2, 2.10), glide(p)), (-1.75, y, hz)); P_.at(t, c, lambda i: ((-6 + 12 * H(i) + .4 * t, 5 + 22 * H(i, 3), .3 + 1.8 * H(i, 5)), 4, .55))
    return up
def shot_steps(M):
    """Every night he climbs to the temple."""
    world((1, 1, 1), 1); sky([(.10, .15, .32), (.030, .050, .14), (.005, .010, .035)], .55); stars(M, 420, 40, 4); mo = ball((3.3, 42, 14.5), 2.3, M.moon, seg=40); mo.visible_shadow = False; g = Geo(); r = random.Random(2)
    for i in range(12): [brick(g, (x * 1.02 + .3 * (i % 2), 2.2 + .55 * i, .16 * i - .25), (1.0, .60, .55), .012, r) for x in range(-3, 4)]
    brick(g, (0, 14, 1.55), (16, 12, .5), 0, r); flat(g, M.slab, .03); fl = temple(M, (0, 12.5, 1.75), 1.0, M.old); [(box((sx * 3.9, 4.8, 1.0), (.7, 7.6, 2.3), M.old, .05)) for sx in (-1, 1)]; [lathe([(0, 0), (.28, 0), (.3, .1), (.12, .2), (.1, 1.2), (.16, 1.38), (.30, 1.46), (.31, 1.58), (0, 1.55)], (sx * 2.2, 9.3, 1.75), M.old, 32) for sx in (-1, 1)]; FF = [Flame((sx * 2.2, 9.3, 3.32), .55, M.flame, 30, None, 3 + sx) for sx in (-1, 1)]; ground(M, -9, 3, .1); s = Hero(M, 'ashwa_walk', (0, 0, 0), math.pi / 2, 1.35, 2); [setattr(o, 'hide_render', True) for o in s.me if 'skirt' in o.name]; light('AREA', (4.5, 15, 13), 1700, (.55, .70, 1), 2.5, (0, 5, 1)); light('AREA', (-4.5, -3, 5), 90, (.4, .55, 1), 2, (0, 3, 1.5)); K = light('POINT', (0, 10.75, 3.0), 26, (1, .48, .16), .2); c = camera(34, 5); P_ = Puffs(M.haze, 30); dw = mat('glowd', (0, 0, 0), 1, Emission_Color=(1, .36, .08, 1), Emission_Strength=.45); box((0, 10.90, 3.1), (1.0, .05, 1.8), dw, .005)
    def up(t, p):
        fl(t); [q.at(t) for q in FF]; r_ = .72; s.walk(t, r_); y = 3.0 + .98 * r_ * 1.35 * t; f_ = (y - 1.9) / .55; i_ = math.floor(f_); z = .16 * (i_ + S((f_ - i_ - .35) / .5)) + .03; s.o.location = (0, y, z); look(c, mix((-1.15, -2.2, .75), (.25, -1.2, 1.8), glide(p)), mix((.15, 7.5, 4.0), (.05, 8, 3.75), glide(p)), (0, y, 2)); P_.at(t, c, lambda i: ((-7 + 14 * H(i) + .3 * t, 1 + 15 * H(i, 3), .2 + 1.3 * H(i, 5)), 3.3, .5))
    return up
def shot_sorry(M):
    """Before the Shivalingam he kneels and begs forgiveness."""
    F, door = crypt(M, True, -1.2, True); S_, b = moon_window(M, e=5200, k=.60, tgt=(-1.5, 0, .9), reach=1.0); s = Hero(M, 'ashwa_plead', (-2.05, 0, .02), 0, 1.5, 2, wound=1.1); light('AREA', (-4.6, 0, 3.0), 260, (.45, .62, 1), 1.5, (-1.5, 0, 1.2)); light('AREA', (-.6, -3.0, 2.8), 85, (.50, .64, 1), .8, (-1.9, 0, 1.4)); E = [diya(M, (-1.05, y, .54), .7, 7, i) for i, y in enumerate((-.75, .75))]; G = light('AREA', (-.9, 0, .95), 16, (1, .52, .2), .6, (-2, 0, 1.5)); c = camera(38, 2.8); m = Motes(M, 70, .006); P_ = Puffs(M.haze, 16)
    def up(t, p): [e.at(t) for e in E]; G.data.energy = 34 * (1 + .2 * noise.noise((t * 6, 0, 0))); s.at(t, S((t - .2) / 1.5), 0); m.at(t, lambda u, i: (-2.4 + 3.2 * H(i, 3), 2.6 - 4.4 * H(i, 5), .6 + 3. * u), .1); look(c, mix((1.15, -4.9, 1.05), (.75, -4.1, 1.45), glide(p)), mix((-1.05, .1, 1.62), (-1.15, .1, 1.55), glide(p)), (-1.9, -.1, 1.5)); P_.at(t, c, lambda i: ((-4.5 + 5 * H(i) + .1 * t, -.6 + 3 * H(i, 3), .1 + .25 * H(i, 5)), 1.5, .5))
    return up
def shot_ask(M):
    """Everyone else asks God for a long life."""
    F = hall(M, .8); Q = [Cast(M, 'woman_pray', (3.05, .36, 0), -.10, 1.50, 1), Cast(M, 'man_pray', (2.85, -.37, 0), .10, 1.56, 2), Cast(M, 'woman_pray', (1.6, -1.02, 0), .12, 1.46, 7), Cast(M, 'man_pray', (1.5, .98, 0), -.10, 1.52, 4)]; E = [diya(M, (4.35, y, .62), .75, 7, i) for i, y in enumerate((-.62, -.2, .22, .64))]; box((4.35, 0, .31), (.5, 1.9, .6), M.granite, .04); L3 = []
    box((-3.4, 0, 2.3), (.4, 9, 5), M.old, .03); [diya(M, (-3.05, y, 1.4), .9, 12, 20 + int(y * 4)) for y in (-1.3, -.45, .45, 1.3)]; box((-3.1, 0, 1.3), (.3, 3.4, .16), M.old, .03)
    light('AREA', (5.3, -1.5, 3.0), 62, (1, .72, .44), 1.0, (2.9, 0, 1.9)); light('AREA', (5.2, 1.6, 2.2), 26, (1, .62, .32), 1.0, (2.9, 0, 1.9)); light('AREA', (1.2, 0, 4.1), 90, (1, .66, .34), 1.2, (2.8, 0, 2.0)); light('AREA', (-1.4, 0, 3.9), 70, (.50, .64, 1), 1.5, (1.8, 0, 1.8))
    for x, y in ((-.6, -1.2), (-.6, 1.2), (-2.4, -.9), (-2.4, .9)): g = Geo(); g.stick((x, y, 2.95), (x, y, 4.4), .012, .012, 6); obj(mesh(g.v, g.f, M.brass)); lathe([(0, 0), (.16, .02), (.24, .10), (.20, .12), (0, .08)], (x, y, 2.78), M.brass, 32); L3.append(Flame((x, y, 2.88), .26, M.flame, 14, None, len(L3)))
    c = camera(36, 2.6); m = Motes(M, 60, .008); fl = [flower((0, 0, 0), .045, M.orange if i % 3 else M.yellow) for i in range(26)]
    def up(t, p):
        [f.at(t) for f in F + E + L3]; [q.at(t, .55 + .45 * S((t - .12 * i) / 1.0), .35 * S((t - 1.0) / 1.0)) for i, q in enumerate(Q)]; m.at(t, lambda u, i: (.5 + 4 * H(i, 3), -1.4 + 2.8 * H(i, 5), .8 + 2.6 * u), .25)
        for i, o in enumerate(fl): u = (t * .30 + H(i)) % 1; o.location = (1.2 + 2.6 * H(i, 3), -1.3 + 2.6 * H(i, 5), 4.0 - 4.0 * u); o.rotation_euler = (t * 2 + i, t + i * 2, 0)
        look(c, mix((6.3, .55, 1.55), (5.55, -.30, 1.95), glide(p)), mix((2.9, .0, 1.95), (2.9, .04, 2.05), glide(p)), (3.0, 0, 2.1))
    return up
def shot_death(M):
    """He alone asks for death. One tear."""
    F, door = crypt(M, True, -1.2); s = Hero(M, 'ashwa_plead', (-2.05, 0, .02), 0, 1.5, 2, wound=1.5); [setattr(o, 'visible_camera', False) for o in D.objects if o.type == 'MESH' and o.data.materials and o.data.materials[0] and o.data.materials[0].name.startswith('lstone')]; hz = s.K[4][:, 2].max(); q0 = s.world((0, float(s.K[4][np.argmax(s.K[4][:, 2]), 1]) , hz - .13)); light('AREA', (q0.x + 1.5, 1.5, q0.z + 1.2), 42, (.55, .70, 1), .6, q0); light('AREA', (q0.x - 1.1, -1.4, q0.z + .8), 60, (.45, .62, 1), .6, q0); G = light('AREA', (q0.x + 1.1, -.5, q0.z - .8), 9, (1, .52, .22), .45, q0); light('AREA', (q0.x - 1.2, 1.2, q0.z + .7), 60, (.45, .62, 1), .6, q0); W = light('POINT', q0 + V3((.36, 0, .05)), .35, (1, .06, .03), .03); c = camera(74, 2.0); E = [diya(M, (q0.x - 2.0, y, .6), .7, 6, i) for i, y in enumerate((-1.1, .9, 1.6))]; td = mat('tear', (.9, .95, 1), .02, 0, Transmission_Weight=.9, IOR=1.33, Coat_Weight=1); T_ = ball((0, 0, 0), .0085, td, (.8, 1, 1.5), 16); m = Motes(M, 30, .004); B = s.K[4]; fz = B[(np.abs(B[:, 0] - .030) < .012) & (B[:, 2] > hz - .28) & (B[:, 2] < hz - .10)]
    def up(t, p):
        [e.at(t) for e in E]; G.data.energy = 9 * (1 + .25 * noise.noise((t * 6, 0, 0))); u = .80 + .20 * S(t / 1.2); s.at(t, u, -.20 * S(t / 1.4)); v = S((t - .55) / 1.3); z = hz - .145 - .085 * v; f = fz[np.abs(fz[:, 2] - z) < .012]; y = float(f[:, 1].min()) if len(f) else 0; T_.location = s.world((.030 + .004 * v, y - .002, z)); T_.hide_render = True; m.at(t, lambda u, i: (q0.x - .6 + 1.2 * H(i, 3), -.8 + 1.6 * H(i, 5), q0.z - .6 + 1.2 * u), .12)
        look(c, mix((q0.x + 2.35, -1.15, q0.z - .15), (q0.x + 1.95, -.55, q0.z - .10), glide(p)), q0 + V3((.03, 0, -.10)), q0 + V3((.18, 0, 0)))
    return up
def shot_believe(M):
    """Dawn again. The flower is there, and wet footprints lead away."""
    F, door = crypt(M, True, -1.5); light('AREA', (-8.5, 0, 3.2), 1000, (1, .62, .28), 1.8, (-1, 0, .6)); b = beam(M, (-7.4, 0, 2.9), (-.6, 0, 1.0), .9, 1.5, (1, .62, .28), .10); light('AREA', (-3.4, -2, 4), 90, (.7, .76, 1), 1.5, (-1, 0, .5)); light('AREA', (2.3, 1.4, 4.2), 90, (1, .7, .4), 1, (-2, 0, 0)); wm = mat('wetp', (.040, .032, .027), .05, 0, Coat_Weight=1); g = Geo()
    for i in range(9):                                   # bare wet feet walking to the door
        x = -1.35 - .46 * i; sd = .15 if i % 2 else -.15; T = Matrix.Translation((x, sd, .012)); el = lambda cx, cy, a, b_: ([(cx, cy, a * .02)] + [(cx + a * math.cos(q), cy + b_ * math.sin(q), a * .02) for q in [k * math.tau / 20 for k in range(20)]], [(0, k + 1, (k + 1) % 20 + 1) for k in range(20)]); g.put(el(.13, 0, .065, .050), T); g.put(el(-.06, .012 * (1 if i % 2 else -1), .105, .056), T); g.put(el(.02, .02 * (1 if i % 2 else -1), .10, .036), T); [g.put(el(-.172 - .012 * (1 - abs(j - 1) * .6), (-.045 + .024 * j) * (-1 if i % 2 else 1), .020 - .002 * j, .0125), T) for j in range(5)]
    obj(mesh(g.v, g.f, wm)); c = camera(34, 3.2); m = Motes(M, 90, .007); box((-9, 0, -.12), (7, 9, .2), M.slab, .01); w = bpy.context.scene.world.node_tree.nodes['Background']; w.inputs[0].default_value = (.10, .070, .048, 1)
    def up(t, p): b(.10 + .02 * math.sin(t)); m.at(t, lambda u, i: (-5 + 5.5 * H(i, 3), -1.2 + 2.4 * H(i, 5), .3 + 2.8 * u), .12); look(c, mix((-5.0, -1.0, 1.35), (-3.5, -.8, 2.35), glide(p)), mix((-2.4, .0, .15), (-.1, 0, 2.05), S((p - .15) / .8)), mix((-2.2, 0, .1), (-.2, 0, 2.55), S(p)))
    return up
def shot_end(M):
    """Hara Hara Mahadeva: a hundred lamps wake around the Shivalingam."""
    F, door = crypt(M, True, 0); S_, b = moon_window(M, (.5, .66, 1), 1100, .35); pos = [(-1.45, -1.25 + .5 * i, .54 if 0 else 0) for i in range(6)] + [(-2.15, -1.55 + .62 * i, 0) for i in range(6)] + [(-.95, sy * y, .54) for sy in (-1, 1) for y in (.55, 1.05)] + [(2.1, -1.8 + .9 * i, 0) for i in range(5)]; E = [diya(M, q, .78, 6.5, i) for i, q in enumerate(pos)]; hl = halo(M, (.95, 0, 2.25), 1.75, (1, .62, .24), 1.0); hl.rotation_euler = (math.pi / 2, 0, -math.pi / 2); K = light('AREA', (-3.2, -1.6, 3.9), 0, (1, .70, .40), 1.2, (0, 0, 1.9)); BK = light('AREA', (2.3, 0, 3.9), 0, (1, .58, .24), 1.2, (0, 0, 2)); light('AREA', (-4.4, 1.2, 4.0), 22, (.4, .55, 1), 2, (0, 0, 1.5)); c = camera(36, 3.6); fl = [flower((0, 0, 0), .060, M.orange if i % 3 else M.yellow) for i in range(44)]; m = Motes(M, 90, .009)
    def up(t, p):
        k = S((t - .15) / 1.2)
        for i, e in enumerate(E): e.at(t, S((t - .05 - .055 * i) / .25)); e.o.hide_render = t < .05 + .055 * i
        K.data.energy = 105 * k; BK.data.energy = 190 * k; hl.scale = (.55 + .45 * k,) * 3; hl.hide_render = k < .03; m.at(t, lambda u, i: (-2.2 + 3.4 * H(i, 3), -1.7 + 3.4 * H(i, 5), .3 + 3.6 * u), .2, k)
        for i, o in enumerate(fl): u = (t * .25 + H(i)) % 1; o.location = (-2.3 + 2.9 * H(i, 3), -1.8 + 3.6 * H(i, 5) + .1 * math.sin(t * 2 + i), 4.5 - 4.5 * u); o.rotation_euler = (t * 1.6 + i, t + i * 2, 0); o.hide_render = k < .2
        look(c, mix((-5.1, -.75, 1.35), (-4.25, .0, 1.95), glide(p)), mix((0, 0, 1.75), (0, 0, 1.85), glide(p)), (-.4, 0, 2.0))
    return up
for _k in [k for k in list(globals()) if k.startswith('shot_')]: globals()[_k] = _timed(globals()[_k]) if globals()[_k].__module__ == __name__ else globals()[_k]
if __name__ == '__main__': run(globals(), amats)
