"""cast.py <shiva|deva|asura|father> <pose track> <0..1> <out.blend>: mythological cast, built on the pieces of dress.py"""
import sys, os; HERE_ = os.path.dirname(os.path.abspath(__file__)); SRC = open(HERE_ + '/dress.py').read(); who, track = sys.argv[1:3]; TT_ = float(sys.argv[3])
def part(a, b=None): i = SRC.index(a); return SRC[i:SRC.index(b, i) if b else None]
CH = dict(shiva=dict(tint=(.35, .48, .66), hem=.30, hide=.36, cloth=None), deva=dict(tint=(.62, .44, .32), hem=.012, hide=.06, cloth=((.78, .42, .04), (.45, .01, .02))), asura=dict(tint=(.30, .235, .20), hem=.012, hide=.06, cloth=((.16, .012, .03), (.02, .02, .03))), father=dict(tint=(.58, .41, .30), hem=.012, hide=.06, cloth=None))[who]
exec(part('import bpy', 'mx = lambda').replace("man = g == 'man'", 'man = True'))
# ---- facial expressions: MakeHuman expression units blended as shape keys
import gzip, glob
UD = glob.glob(os.environ['BLENDER_USER_RESOURCES'] + '/extensions/user_default/mpfb/data/targets/expression/units/caucasian')[0]
E_ = lambda close=0, smile=0, sad=0, stern=0, open_=0: {**{f'eye-{q}-closure': close for q in ('left', 'right')}, 'mouth-corner-puller': smile, 'mouth-depression': sad * .7, **{f'eyebrows-{q}-inner-up': sad for q in ('left', 'right')}, **{f'eyebrows-{q}-down': stern for q in ('left', 'right')}, 'mouth-compression': stern * .4, 'mouth-open': open_, **{f'eyebrows-{q}-up': open_ * .8 for q in ('left', 'right')}, **{f'eye-{q}-opened-up': open_ * .8 for q in ('left', 'right')}}
XP = dict(drink=(E_(.12, .15), E_(.95, .0)), bless=(E_(.97, .30), E_(.22, .55)), pull=(E_(0, 0, 0, .5), E_(.15, 0, 0, 1)), shield=(E_(0), E_(0, 0, .6, 0, .7)), hurt=(E_(.42, 0, 1), E_(.20, 1.45)), pour=(E_(.1, .3), E_(.15, .6)), seat=(E_(.97, .25), E_(.93, .35)))[track]
P_flat = np.array([v.co for v in ev(body).vertices]) if 0 else None
def express(w):
    for n, v in w.items():
        kb = body.data.shape_keys.key_blocks.get(n)
        if kb is None:
            kb = body.shape_key_add(name=n, from_mix=False); kb.slider_max = 2; B = body.data.shape_keys.key_blocks[0].data
            for q in gzip.open(f'{UD}/{n}.target.gz', 'rt'):
                q = q.split()
                if len(q) == 4 and q[0][0] != '#': i = int(q[0]); x, y, z = map(float, q[1:]); kb.data[i].co = B[i].co + Vector((x, -z, y)) * .1
        kb.value = v
XM = {k: XP[0][k] + (XP[1][k] - XP[0][k]) * TT for k in XP[0]}
# ---- poses: lean, neck, head, then for each hand: wrist, finger direction, palm normal, finger curl, elbow pole
def poses(ch, mouth):
    V = Vector; both = lambda fn: {'.L': fn(1), '.R': fn(-1)}
    return dict(
        stand=(0, 0, .02, both(lambda x: (V((x * .27, ch.y + .0, ch.z - .47)), V((-x * .05, -.25, -1)), V((-x, 0, 0)), .22, V((x * .4, 1, 0))))),
        cup=(.05, .10, .10, both(lambda x: (V((x * .095, ch.y - .27, ch.z - .17)), V((-x * .55, -.8, .12)), V((-x * .30, -.05, 1)), .30, V((x * .6, .1, -1))))),
        drink=(-.04, -.03, -.10, both(lambda x: (mouth + V((x * .092, -.030, -.112)), V((-x * .50, -.80, .30)), V((-x * .38, .15, .9)), .30, V((x * .9, -.1, -1))))),
        hurt=(.10, .10, .20, {'.R': (V((-.085, ch.y - .150, ch.z - .040)), V((.80, .12, .42)), V((.25, 1, .05)), .14, V((-.7, -.3, -1))), '.L': (V((.24, ch.y - .06, ch.z - .46)), V((-.05, -.35, -1)), V((-1, 0, 0)), .24, V((.4, 1, 0)))}),
        glad=(.0, -.01, .02, {'.R': (V((-.13, ch.y - .22, ch.z - .20)), V((.75, -.25, .45)), V((.3, 1, -.05)), .12, V((-.8, 0, -1))), '.L': (V((.24, ch.y - .06, ch.z - .46)), V((-.05, -.35, -1)), V((-1, 0, 0)), .24, V((.4, 1, 0)))}),
        bless=(0, .02, .03, {'.R': (V((-.23, ch.y - .22, ch.z - .03)), V((-.04, -.12, 1)), V((.05, -1, 0)), .03, V((-.5, .1, -1))), '.L': (V((.27, ch.y, ch.z - .47)), V((-.05, -.25, -1)), V((-1, 0, 0)), .22, V((.4, 1, 0)))}),
        pullA=(.22, -.05, -.12, {'.L': (V((.05, ch.y - .47, ch.z - .19)), V((-.75, -.6, .1)), V((-.3, .3, -1)), 1.05, V((.8, 0, -.9))), '.R': (V((-.09, ch.y - .30, ch.z - .23)), V((.75, -.6, .1)), V((.3, .3, -1)), 1.05, V((-.8, 0, -.9)))}),
        pullB=(-.24, .10, .16, {'.L': (V((.05, ch.y - .34, ch.z - .21)), V((-.75, -.6, .1)), V((-.3, .3, -1)), 1.05, V((.9, .2, -.7))), '.R': (V((-.09, ch.y - .17, ch.z - .25)), V((.75, -.6, .1)), V((.3, .3, -1)), 1.05, V((-.9, .2, -.7)))}),
        low=(.03, .05, .08, both(lambda x: (V((x * .125, ch.y - .30, ch.z - .20)), V((-x * .25, -.85, .35)), V((-x, -.1, .35)), .20, V((x * .7, .1, -1))))),
        lift=(-.02, .0, .04, both(lambda x: (V((x * .125, ch.y - .39, ch.z + .10)), V((-x * .25, -.85, .35)), V((-x, -.1, .35)), .20, V((x * .8, .0, -1))))),
        calm=(.02, .02, .03, both(lambda x: (V((x * .2, ch.y - .16, ch.z - .36)), V((-x * .3, -.8, -.2)), V((-x * .8, 0, -.4)), .25, V((x * .6, .5, -1))))),
        shield=(-.26, .12, .20, both(lambda x: (mouth + V((x * .13, -.17, .02)), V((-x * .45, .05, 1)), V((-x * .1, -1, .15)), .12, V((x * .9, -.2, -.6))))))
TR = dict(drink=('cup', 'drink'), bless=('stand', 'bless'), hurt=('hurt', 'glad'), pour=('low', 'lift'), pull=('pullA', 'pullB'), shield=('calm', 'shield'))[track]; mx = lambda a, b: a + (b - a) * TT; Z0 = Vector((0, 0, 0)); a_, b_ = [poses(Z0, Z0)[q] for q in TR]; lean, NK, HK = [mx(a_[i], b_[i]) for i in range(3)]
for b in ('spine05', 'spine04', 'spine03', 'spine02'): turn(b, rx(lean * .25))
turn('neck01', rx(NK)); turn('head', rx(HK)); mv = np.array([v.co for v in ev(D.objects[g + '.teeth_base']).vertices]); mouth = Vector((0, float(mv[:, 1].min()), float(mv[:, 2].mean()))); ch = (head('upperarm01.L') + head('upperarm01.R')) / 2; hd = head('head')
PA, PB_ = [poses(ch, mouth)[q][3] for q in TR]
for s, x in (('.L', 1), ('.R', -1)):
    A_, B_ = PA[s], PB_[s]; w = A_[0].lerp(B_[0], TT) + Vector((x * .03, -.03, 0)) * math.sin(math.pi * TT) * (track != 'pull'); f_ = A_[1].normalized().lerp(B_[1].normalized(), TT); n_ = A_[2].normalized().lerp(B_[2].normalized(), TT); curl = mx(A_[3], B_[3]); pole = A_[4].normalized().lerp(B_[4].normalized(), TT)
    sh = head('upperarm01' + s); L1 = (head('lowerarm01' + s) - sh).length; L2 = (head('wrist' + s) - head('lowerarm01' + s)).length
    arm = part('    d = w - sh; r = min', "P = ev(body); PV").replace("an = (1 - TT) * (.12 + .05 * j) if pose == 'pray' else TT * (.1 + .13 * j)", "an = curl * (j + .3) if curl < .9 else curl * (.55 + .75 * (j - 1))").replace("f * (1.2 if pose == 'pray' else .5)", "(f * .4 + pn * (.9 if curl > .9 else .1))")
    exec('if 1:\n' + arm)
P0 = np.array([v.co for v in ev(body).vertices]); express(XM); TINT = CH['tint']; exec(part('P = ev(body); PV', "SARI = {").replace('(.5, .345, .255) if man else', 'TINT if man else'))
SARI = {track: CH['cloth'] or ((.8, .36, .06), (.1, .05, .02))}; pose = track
cloth = fabric('silk_' + who, *SARI[track], None, .05) if CH['cloth'] else None
if who == 'shiva':                                      # tiger skin
    cloth, t, b = prin('tiger', Roughness=.75, Sheen_Weight=.4); N, L = t.nodes.new, t.links.new; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3, 3, 11); L(tc.outputs['Object'], mp.inputs[0]); w = N('ShaderNodeTexWave'); w.bands_direction = 'Z'; w.inputs['Scale'].default_value = .9; w.inputs['Distortion'].default_value = 9; w.inputs['Detail'].default_value = 2; w.inputs['Detail Scale'].default_value = 1.4; L(mp.outputs[0], w.inputs['Vector']); r_ = N('ShaderNodeValToRGB'); e = r_.color_ramp.elements; e[0].position = .30; e[0].color = (.012, .008, .006, 1); e[1].position = .42; e[1].color = (.72, .30, .05, 1); e.new(.8).color = (.86, .50, .16, 1); L(w.outputs[0], r_.inputs[0]); L(r_.outputs[0], b.inputs['Base Color']); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 300; bp = N('ShaderNodeBump'); bp.inputs[0].default_value = .5; bp.inputs[1].default_value = .003; L(nz.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
gold, *_ = prin('gold', Base_Color=(1, .62, .16, 1), Metallic=1, Roughness=.2); exec(part('OUT = []; ' if 'OUT = []; ' in SRC else 'OUT = []', '# ---- lower garment'))
low = part('# ---- lower garment', '# ---- cloth over the left').replace('(bz + .022 - W0) * q', '(bz + HEM - W0) * q').replace("Base_Color=((.82, .76, .64, 1) if man", "Base_Color=((*SARI[pose][0], 1) if man"); HEM = CH['hem'] * (Hh if who == 'shiva' else 1) if who == 'shiva' else .022; who != 'father' and exec(low)
if who == 'father': bz = PV[:, 2].min(); W0 = bz + .6 * Hh; tor = (fr > .5) & (fr < .87) & (armx < shx * 1.12); tb = hb = BVHTree.FromPolygons([tuple(q) for q in PV], tris)
up_part = part('# ---- cloth over the left', '# ---- blouse')
if who == 'shiva': exec(up_part[:up_part.index('F0 = Vector')].replace('nu2, nv2 = 150, 44; V = np.zeros((nu2, nv2, 3))', '')); md = sk.modifiers.new('t', 'SOLIDIFY'); md.thickness = .006; sk.data.polygons.foreach_set('use_smooth', [True] * len(sk.data.polygons))
elif who != 'father': exec(up_part)
wz = .6; hide = (fr < wz - .03) & (fr > CH['hide']) & (armx < shx * 1.35) & (who != 'father'); exec(part("bo = new('body'", '# ---- eyes, brows'))
exec(part('# ---- eyes, brows', '# ---- forehead').replace("(.12, .09, .07) if man", "(.16, .15, .145) if who == 'father' else (.05, .04, .035) if man").replace("    else: mt, t, b, i = imat(n + '_m'", "    elif 'suit' in n: mt, t, b, i = imat(n + '_m', im, (.80, .72, .62), Roughness=.85, Sheen_Weight=.2)\n    else: mt, t, b, i = imat(n + '_m'"))
from mathutils.kdtree import KDTree; kd = KDTree(len(P0)); [kd.insert(q, i) for i, q in enumerate(P0)]; kd.balance(); DL = PV - P0
for o in OUT:                                            # lashes and brows follow the moving skin
    if 'brow' in o.name or 'lash' in o.name:
        for v in o.data.vertices: n_ = kd.find_n(v.co, 6); ws = [1 / (q[2] + 1e-4) for q in n_]; v.co += Vector(sum(DL[q[1]] * w for q, w in zip(n_, ws)) / sum(ws))
fh = part('# ---- forehead', 'if man:').replace("lean + (.26 if pose == 'pray' else -.28)", 'lean + NK + HK') if "lean + (.26" in SRC else part('# ---- forehead', 'if man:'); exec(fh)
hb_full = hb; hb = BVHTree.FromPolygons([tuple(q) for q in PV], [t_ for t_ in tris if all(fr[q] > .87 and armx[q] < .2 for q in t_)])
thr = part('if man:', 'else:\n    dot(')
if who != 'father': exec(thr[:thr.index('pts = []')].rstrip().rstrip(';'))
def curve(name, pts, rad_, m, cyc=False, res=6):
    c = D.curves.new(name, 'CURVE'); c.dimensions = '3D'; c.bevel_depth = 1; c.bevel_resolution = res; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = cyc
    for i, (a, p) in enumerate(zip(s.points, pts)): a.co = (*p, 1); a.radius = rad_(i / (len(pts) - 1)) if callable(rad_) else rad_
    c.materials.append(m); o = D.objects.new(name, c); sc.collection.objects.link(o); OUT.append(o); return o
def beads(W, drop, back, gap, r_, m, big=None, off=.0015):  # a string hung round the neck: over the shoulders at |x|=W, falling by drop in front
    top_ = [tb_.ray_cast(Vector((x * W, nk.y + .01, nk.z + .3)), Vector((0, 0, -1)))[0] for x in (-1, 1)]; zt = min(q.z for q in top_ if q); P_ = []
    for i in range(240):
        a = i * math.tau / 240; c = math.cos(a); x = W * math.sin(a) * (1 - .12 * max(0, c) ** 2); fr_ = c > 0; z = zt - (drop if fr_ else back) * abs(c) ** (1.25 if fr_ else .8); y = nk.y + .01 - c * .02
        h = tb_.ray_cast(Vector((x, y - (1 if fr_ else -1) * .5, z)), Vector((0, 1 if fr_ else -1, 0))); P_.append(h[0] if h[0] else Vector((x, y, z)))
    A_ = np.array(P_); fm = np.cos(np.arange(240) * math.tau / 240) > .15
    for _ in range(14): B_ = (np.roll(A_, 1, 0) + A_ * 2 + np.roll(A_, -1, 0)) / 4; A_ = np.where(fm[:, None], np.stack([B_[:, 0], np.minimum(B_[:, 1], A_[:, 1]), B_[:, 2]], 1), B_)
    L_ = np.r_[0, np.cumsum(np.linalg.norm(np.roll(A_, -1, 0) - A_, axis=1))]; n = max(8, round(gap)); A2 = np.vstack([A_, A_[:1]])
    for i in range(n):
        q0 = [np.interp(L_[-1] * i / n, L_, A2[:, k]) for k in range(3)]; p = Vector(q0); h = tb_.find_nearest(p); nr = h[1] if h[0] else Vector((0, -1, 0)); rr = r_ * (big if big and i == 0 else 1)
        if h[0] and (p - h[0]).dot(nr) < rr * .7: p = h[0] + nr * (rr * .7 + off)
        bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, segments=12, ring_count=8, location=p); q = bpy.context.object; q.data.materials.append(m); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); OUT.append(q)
nk = head('neck01'); tb_ = BVHTree.FromPolygons([tuple(q) for q in PV], [t_ for t_ in tris if all((fr[q] > .5) and fr[q] < .872 and armx[q] < shx * 1.12 for q in t_)])
def ringarm(b0, b1, u, R_, rr, m, n=16):                # beads or bands round an arm
    a, b_ = head(b0), head(b1); d = (b_ - a).normalized(); c = a.lerp(b_, u); s_ = d.orthogonal().normalized(); t_ = d.cross(s_)
    for i in range(n):
        q_ = s_ * math.cos(i * math.tau / n) + t_ * math.sin(i * math.tau / n); h = hb_full.ray_cast(c + q_ * .14, -q_); p = h[0] if h[0] else c + q_ * R_; bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, segments=10, ring_count=6, location=p + q_ * rr * .5); q = bpy.context.object; q.data.materials.append(m); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); OUT.append(q)
def throat():                                           # weight for the blue poison, driven at render time by the value node THROAT
    b_ = bo.data; tw_ = np.exp(-((fr - .862) / .021) ** 2) * (armx < .10); at = b_.attributes.new('throat', 'FLOAT', 'POINT'); at.data.foreach_set('value', tw_.astype(np.float32)); t = skin.node_tree; pb = t.nodes['Principled BSDF']; an = t.nodes.new('ShaderNodeAttribute'); an.attribute_name = 'throat'; va = t.nodes.new('ShaderNodeValue'); va.name = 'THROAT'; va.outputs[0].default_value = 0.; mu = t.nodes.new('ShaderNodeMath'); mu.operation = 'MULTIPLY'; mu.use_clamp = True; t.links.new(an.outputs['Fac'], mu.inputs[0]); t.links.new(va.outputs[0], mu.inputs[1]); mi = t.nodes.new('ShaderNodeMix'); mi.data_type = 'RGBA'; src_ = pb.inputs['Base Color'].links[0].from_socket; t.links.new(src_, mi.inputs[6]); mi.inputs[7].default_value = (.006, .035, .55, 1); t.links.new(mu.outputs[0], mi.inputs[0]); t.links.new(mi.outputs[2], pb.inputs['Base Color']); pb.inputs['Emission Color'].default_value = (.02, .16, 1, 1); m2 = t.nodes.new('ShaderNodeMath'); m2.operation = 'MULTIPLY'; m2.inputs[1].default_value = .55; t.links.new(mu.outputs[0], m2.inputs[0]); t.links.new(m2.outputs[0], pb.inputs['Emission Strength'])
S1 = lambda x: (lambda x: x * x * (3 - 2 * x))(min(1, max(0, x)))
HF = lambda x, y, z: Vector((x, ec[1], ec[2])) + upv * z - fwd * y   # head frame: right, back, up from the eyes
hc = HF(0, .085, .035); skull_ = lambda: BVHTree.FromPolygons([tuple(q) for q in PV], [t_ for t_ in tris if all(fr[q] > .87 for q in t_)])
def on(d, off): h = skull.ray_cast(hc + d * .4, -d); return (h[0] if h[0] else hc + d * .1) + d * off
def falling(n, b_min, Ls, rads, m, seed=9):             # locks hanging from behind the ears over the shoulders and back
    r = random.Random(seed)
    for i in range(n):
        sd = 1 if i % 2 else -1; b0 = b_min + (math.pi - b_min) * ((i * .618) % 1); d0 = (Vector((sd * math.sin(b0), 0, 0)) + fwd * math.cos(b0) + upv * (.22 - .5 * r.random())).normalized(); p0 = on(d0, .006); L_ = r.uniform(*Ls); front = b0 < 1.5; outw = Vector((sd * (.45 + .55 * r.random()), -.05 if front else .35 + .3 * r.random(), 0)); pts = []; v_ = Vector((d0.x * .6, d0.y * .6, -.3)); p = p0.copy(); ph = r.uniform(0, 6)
        for k in range(26):
            if pts and (p - pts[-1]).length < .0015: p = pts[-1] + Vector((outw.x * .0005, outw.y * .0005, -.0015))   # never two points on one spot: Blender drops the ring and the poses stop matching
            pts.append(p.copy()); v_ = v_ * .72 + Vector((outw.x * .13 * (k < 9), outw.y * .11 * (k < 9), -.5)) * .28; st = v_.normalized() * (L_ / 25); sw = .0024 * math.sin(k * .8 + ph); p = p + st + Vector((sw, .6 * sw, 0)) + Vector([.0018 * noise.noise((i * 1.7, k * .5, q)) for q in (0, 5, 9)]); h = hb_full.find_nearest(p)
            if h[0] and ((p - h[0]).dot(h[1]) < .010): p = h[0] + h[1] * .010
        curve('fall', pts, lambda u, z_=r.uniform(*rads): z_ * (1 - .75 * u ** 3), m, res=4)
if who == 'shiva':
    rud, t, b = prin('rudraksha', Base_Color=(.20, .062, .022, 1), Roughness=.6); nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 260; bp = t.nodes.new('ShaderNodeBump'); bp.inputs[0].default_value = 1; bp.inputs[1].default_value = .004; t.links.new(nz.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
    beads(.072, .105, .03, 44, .0072, rud); beads(.085, .185, .05, 56, .0082, rud, big=1.5); beads(.098, .30, .07, 74, .0084, rud, big=1.8)
    for s in ('.L', '.R'): ringarm('upperarm01' + s, 'lowerarm01' + s, .52, .05, .0085, rud, 18); [ringarm('lowerarm01' + s, 'wrist' + s, u, .03, .0062, rud, 16) for u in (.86, .92)]
    # third eye
    red2, *_ = prin('eye3', Base_Color=(.7, .03, .01, 1), Roughness=.3, Emission_Color=(1, .25, .04, 1), Emission_Strength=.6)
    new('eye3', [onface(0, .0555, .0026)] + [onface(.0058 * math.cos(a) * abs(math.cos(a)) ** .3, .0555 + .0145 * math.sin(a), .0018) for a in np.arange(28) * math.tau / 28], [(0, i + 1, (i + 1) % 28 + 1) for i in range(28)], red2); new('eye3g', [onface((.0058 + .0022 * k) * math.cos(a) * abs(math.cos(a)) ** .3, .0555 + (.0145 + .003 * k) * math.sin(a), .0022) for a in np.arange(28) * math.tau / 28 for k in (0, 1)], [(2 * i, 2 * i + 1, (2 * i + 3) % 56, (2 * i + 2) % 56) for i in range(28)], gold)
    # jata: matted locks swept into a top knot, others falling on the shoulders
    jm, t, b = prin('jata', Base_Color=(.052, .028, .016, 1), Roughness=.72); nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 130; nz.inputs['Detail'].default_value = 5; bp = t.nodes.new('ShaderNodeBump'); bp.inputs[0].default_value = 1; bp.inputs[1].default_value = .006; t.links.new(nz.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); cr = t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (.018, .01, .007, 1); cr.color_ramp.elements[1].color = (.13, .07, .036, 1); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[1].position = .7; t.links.new(nz.outputs[0], cr.inputs[0]); t.links.new(cr.outputs[0], b.inputs['Base Color'])
    r = random.Random(9); top = HF(0, .095, .150); skull = skull_()
    for i in range(104):                                # from the hairline up to the knot, hugging the skull
        a = i * math.tau / 104 + r.uniform(-.02, .02); fz = .50 if abs(math.sin(a / 2)) < .5 else (.50 - 1.0 * S1((abs(math.sin(a / 2)) - .5) / .25)); d0 = (Vector((math.sin(a), 0, 0)) + fwd * math.cos(a) + upv * fz).normalized(); d1 = (top - hc).normalized(); pts = []
        for k in range(17): u = k / 16; d = d0.slerp(d1, u * .97) if d0.angle(d1) > .01 else d1; pts.append(on(d, .001 + .013 * math.sin(math.pi * u * .9) + .016 * u * u) + Vector([.0022 * noise.noise((i * 3.1, u * 6, q)) for q in (0, 5, 9)]))
        curve('lock', pts, lambda u, z_=r.uniform(.0040, .0058): z_ * min(1, .35 + u * 5) * (1 - .15 * u), jm)
    for lv in range(7):                                 # coiled knot
        R_ = (.036, .043, .043, .039, .032, .022, .010)[lv]; c0 = HF(0, .098, .144 + .0145 * lv)
        for j in range(3): curve('knot', [c0 + (Vector((1, 0, 0)) * math.cos(a) - fwd * math.sin(a)) * (R_ - j * .009 + .002 * math.sin(a * 5 + lv)) + upv * (.0035 * math.sin(a * 2 + lv) + j * .005) for a in np.arange(33) * math.tau / 32], .0085, jm)
    for i in range(22): a = i * math.tau / 22; bpy.ops.mesh.primitive_uv_sphere_add(radius=.0062, segments=10, ring_count=6, location=HF(0, .098, .147) + (Vector((1, 0, 0)) * math.cos(a) - fwd * math.sin(a)) * .052); q = bpy.context.object; q.data.materials.append(rud); OUT.append(q)
    falling(84, 1.05, (.24, .46), (.0036, .0062), jm)
    # crescent moon in the hair
    moon, *_ = prin('crescent', Base_Color=(.95, .96, 1, 1), Metallic=.3, Roughness=.2, Emission_Color=(.75, .86, 1, 1), Emission_Strength=1.6); mc = HF(-.052, .055, .178); X_ = (Vector((1, 0, 0)) * .92 - fwd * -.0 + fwd * .25).normalized(); U_ = (upv + Vector((-.35, 0, 0))).normalized(); X_ = (X_ - U_ * X_.dot(U_)).normalized(); mv_, mf_ = [], []; Nn = X_.cross(U_)
    for k in range(37):
        a = math.pi + k * math.pi / 36; e0 = X_ * math.cos(a) * .040 + U_ * math.sin(a) * .040; e1 = X_ * math.cos(a) * .040 + U_ * (math.sin(a) * .023); mid_ = (e0 + e1) / 2; mv_ += [mc + e0, mc + mid_ + Nn * .005, mc + e1, mc + mid_ - Nn * .005]
        if k: q = 4 * k; mf_ += [(q - 4 + j, q + j, q + (j + 1) % 4, q - 4 + (j + 1) % 4) for j in range(4)]
    new('crescent', mv_, mf_, moon)
    # Vasuki round the neck
    sm, t, b = prin('snake', Base_Color=(.05, .075, .045, 1), Roughness=.28, Coat_Weight=.5); vo = t.nodes.new('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value = 190; bp = t.nodes.new('ShaderNodeBump'); bp.inputs[0].default_value = .8; bp.inputs[1].default_value = .003; t.links.new(vo.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); cr = t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].color = (.20, .19, .07, 1); cr.color_ramp.elements[1].color = (.03, .05, .03, 1); cr.color_ramp.elements[1].position = .5; t.links.new(vo.outputs[0], cr.inputs[0]); t.links.new(cr.outputs[0], b.inputs['Base Color']); pts = []
    for k in range(120):
        u = k / 119; a = -.9 + u * (math.tau + 1.95); d = Vector((math.sin(a), -math.cos(a), -.42 * max(0, math.cos(a)) + .22 * max(0, -math.cos(a)))).normalized(); o = nk + Vector((0, .004, -.004 + .024 * u)); h = tb_.ray_cast(o + d * .4, -d); pts.append((h[0] if h[0] and (h[0] - o).length < .19 else o + d * .085) + d * (.0135 + .012 * u + .030 * max(0, u - .8) / .2))
    end = pts[-1]; tan = (pts[-1] - pts[-3]).normalized()
    for k in range(1, 26): u = k / 25; pts.append(end + tan * .03 * math.sin(u * 1.6) + Vector((.030 * u, -.075 * math.sin(u * 2.1), .115 * u ** 1.1)))
    curve('snake', pts, lambda u: .0150 * min(1, .12 + u * 5) * (1 + .15 * math.sin(u * 30) * 0) * (1 if u < .93 else 1 - .25 * (u - .93) / .07), sm, res=10); tipd = Vector((-.15, -1, .05)).normalized(); hp = pts[-1]
    hood = []; hf = []                                   # hood and head
    sx_ = tipd.cross(Vector((0, 0, 1))).normalized()
    for i in range(15):
        u = i / 14; c = hp + Vector((0, 0, -.045 + .058 * u)) + tipd * (.004 + .020 * u * u); wd = .0145 + .027 * math.sin(math.pi * min(1, u * 1.02)) ** 1.2 * (1 if u < .8 else 1 - (u - .8) * 1.5); th_ = .0085 + .003 * u
        for j in range(16): b2 = j * math.tau / 16; hood.append(c + sx_ * wd * math.cos(b2) + tipd * th_ * math.sin(b2))
    for i in range(14):
        for j in range(16): hf.append((i * 16 + j, i * 16 + (j + 1) % 16, i * 16 + 16 + (j + 1) % 16, i * 16 + 16 + j))
    new('hood', hood, hf, sm); bpy.ops.mesh.primitive_uv_sphere_add(radius=1, segments=24, ring_count=16, location=hp + Vector((0, 0, .016)) + tipd * .034); q = bpy.context.object; q.scale = (.0155, .027, .0120); q.rotation_euler = tipd.to_track_quat('Y', 'Z').to_euler(); q.data.materials.append(sm); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); OUT.append(q); es, *_ = prin('snakeeye', Base_Color=(.9, .45, .02, 1), Roughness=.1, Coat_Weight=1)
    for x in (-1, 1): bpy.ops.mesh.primitive_uv_sphere_add(radius=.0028, segments=10, ring_count=8, location=hp + Vector((0, 0, .021)) + tipd * .046 + sx_ * x * .0095); q = bpy.context.object; q.data.materials.append(es); OUT.append(q)
    throat()
elif who != 'father':
    beads(.070, .085, .03, 64, .0052, gold); beads(.078, .125, .04, 62, .0062, gold, big=2.0); beads(.09, .22, .06, 84, .0062, gold, big=2.6)
    for s in ('.L', '.R'): [ringarm('upperarm01' + s, 'lowerarm01' + s, u, .05, .0058, gold, 26) for u in (.42, .47)]; [ringarm('lowerarm01' + s, 'wrist' + s, u, .03, .0048, gold, 22) for u in (.84, .885, .93)]
    skull = skull_(); cm_, *_ = prin('crownm', Base_Color=(1, .62, .16, 1) if who == 'deva' else (.42, .40, .42, 1), Metallic=1, Roughness=.22 if who == 'deva' else .34); gem, *_ = prin('gem', Base_Color=(.6, .01, .03, 1), Roughness=.05, Coat_Weight=1); pf = [(.0835, .066), (.0875, .068), (.0890, .074), (.0860, .078), (.0850, .094), (.0885, .098), (.0880, .104), (.0830, .108), (.0750, .150), (.0790, .154), (.0785, .161), (.0710, .165), (.0610, .200), (.0650, .204), (.0640, .211), (.0550, .216), (.0460, .236), (.0320, .254), (.0180, .264), (.0110, .270), (.0150, .278), (.0120, .288), (.0030, .300)]; ns = 128; vv = []
    for i in range(ns):
        a = i * math.tau / ns; q_ = Vector((math.sin(a), 0, 0)) * .98 + fwd * math.cos(a) * 1.17
        for R_, z_ in pf: vv.append(HF(0, .082, z_ - .010 * (1 - math.cos(a)) * (z_ < .1)) + q_ * R_ * (1 + .030 * math.cos(a * 16) * (z_ in (.108, .150, .165, .200))))
    m_ = len(pf); new('crown', vv, [(i * m_ + j, ((i + 1) % ns) * m_ + j, ((i + 1) % ns) * m_ + j + 1, i * m_ + j + 1) for i in range(ns) for j in range(m_ - 1)], cm_).modifiers.new('u', 'SUBSURF').render_levels = 1
    def cp(a, R_, z_): return HF(0, .082, z_ - .010 * (1 - math.cos(a)) * (z_ < .1)) + (Vector((math.sin(a), 0, 0)) * .98 + fwd * math.cos(a) * 1.17) * R_
    def gemb(p, r0, m): bpy.ops.mesh.primitive_uv_sphere_add(radius=r0, segments=10, ring_count=6, location=p); q = bpy.context.object; q.data.materials.append(m); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); OUT.append(q)
    grn, *_ = prin('gemg', Base_Color=(.01, .28, .10, 1), Roughness=.05, Coat_Weight=1)
    for i in range(20): gemb(cp(i * math.tau / 20, .0855, .086), .0050 if i % 2 else .0062, grn if i % 2 else gem)
    for R_, z_, n_ in ((.0890, .104, 60), (.0790, .161, 56), (.0650, .211, 46)): [gemb(cp(i * math.tau / n_, R_, z_), .0026, cm_) for i in range(n_)]
    for i in range(9):                                  # pointed front plaque
        a = (i - 4) * .20; hgt = .045 * math.cos((i - 4) * .33); [gemb(cp(a, .088, .108 + hgt * q), .0052 * (1 - .5 * q) + .001, cm_) for q in np.linspace(0, 1, 7)]
    gemb(cp(0, .090, .128), .0105, gem)
    for x in (-1, 1):                                   # earrings
        idx = np.argmax(np.where((fr > .9) & (fr < .965), PV[:, 0] * x, -9)); e0 = Vector(PV[idx]) + upv * -.028; bpy.ops.mesh.primitive_torus_add(location=e0 + Vector((0, 0, -.016)), major_radius=.0145, minor_radius=.0032, rotation=(0, math.pi / 2, .3)); q = bpy.context.object; q.data.materials.append(gold); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); OUT.append(q); gemb(e0 + Vector((0, 0, -.034)), .006, gold)
    hm_, *_ = prin('hairb', Base_Color=(.012, .009, .008, 1), Roughness=.42); falling(90, 1.45, (.16, .27) if who == 'deva' else (.20, .32), (.0034, .0052), hm_)
    if who == 'asura':
        hm, *_ = prin('horn', Base_Color=(.10, .07, .05, 1), Roughness=.4)
        for x in (-1, 1): [curve('mous', [onface(x * (.004 + .040 * u + q * .001), -.056 - .004 * q + .010 * u ** 2 - .006 * math.sin(u * 3.1), .0045 + .003 * math.sin(u * 3)) for u in np.linspace(0, 1, 12)], lambda u: .0036 * (1 - u) ** .6 + .0004, hm_) for q in range(3)]
        for x in (-1, 1): curve('horn', [HF(x * (.075 + .075 * math.sin(u * 1.7)), .075, .085 + .15 * u ** 1.4) for u in np.linspace(0, 1, 18)], lambda u: .0165 * (1 - u) ** .8 + .0015, hm)
if who == 'father':
    throat()
exec(part('# ---- join').replace("not o.name.startswith(g + '_')", "not o.name.startswith(g + '_') and not o.name.startswith('body')"))
