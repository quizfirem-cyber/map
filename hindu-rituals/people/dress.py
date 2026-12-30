"""dress.py <man|woman> <pray|whisper>: pose, dress and save <g>_<pose>.blend (metres, facing -Y, feet at z=0)"""
import bpy, sys, math, os, random, numpy as np
from mathutils import Vector, Matrix, Quaternion, noise; from mathutils.bvhtree import BVHTree
g, pose = sys.argv[1:3]; TT = float(sys.argv[3]); OUTF = sys.argv[4]; HERE = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=f'{HERE}/{g}0.blend'); D = bpy.data; sc = bpy.context.scene; man = g == 'man'
rig = D.objects[g]; body = D.objects[g + '.body']; dg = lambda: bpy.context.evaluated_depsgraph_get()
def ev(o):
    e = o.evaluated_get(dg()); m = D.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg()); m.transform(o.matrix_world); return m
rest = ev(body); RV = np.array([v.co for v in rest.vertices]); z0 = RV[:, 2].min(); Hh = RV[:, 2].max() - z0; PB = rig.pose.bones; up = lambda: bpy.context.view_layer.update()
def head(b): return rig.matrix_world @ PB[b].head
def tail(b): return rig.matrix_world @ PB[b].tail
def turn(b, q):                                         # rotate bone b by world quaternion q about its head
    p = PB[b]; W = rig.matrix_world; h = W @ p.head; M = Matrix.Translation(h) @ q.to_matrix().to_4x4() @ Matrix.Translation(-h) @ W @ p.matrix; p.matrix = W.inverted() @ M; up()
def swing(b, end, tgt): a = end() - head(b); c = Vector(tgt) - head(b); turn(b, a.rotation_difference(c))
def rx(a): return Quaternion((1, 0, 0), a)
mx = lambda a, b: a + (b - a) * TT
lean = mx(.10, .42) if pose == 'whisper' else mx(.03, .12)
for b in ('spine05', 'spine04', 'spine03', 'spine02'): turn(b, rx(lean * .25))         # +X rotation tips the chest towards -Y
NK, HK = ((mx(.02, .14), mx(-.02, .12)) if pose == 'pray' else (mx(.10, -.12), mx(.08, -.16))); turn('neck01', rx(NK)); turn('head', rx(HK))
mv = np.array([v.co for v in ev(D.objects[g + '.teeth_base']).vertices]); mouth = Vector((0, float(mv[:, 1].min()), float(mv[:, 2].mean())))
ch = (head('upperarm01.L') + head('upperarm01.R')) / 2; hd = head('head'); fw = Vector((0, -math.cos(lean), -math.sin(lean)))
for s, x in (('.L', 1), ('.R', -1)):
    sh = head('upperarm01' + s); L1 = (head('lowerarm01' + s) - sh).length; L2 = (head('wrist' + s) - head('lowerarm01' + s)).length
    prayw = Vector((x * .026, ch.y - .255, ch.z - .10)); pole0 = Vector((x * .55, .1, -1)); f0_, n0_ = Vector((0, -.16, 1)), Vector((-x, 0, 0))
    if pose == 'pray':                                  # from open, offering hands at the waist up into namaste
        st = Vector((x * .15, ch.y - .25, ch.z - .30)); w = st.lerp(prayw, TT) + Vector((x * .03, -.02, 0)) * math.sin(math.pi * TT); pole = pole0; f_ = Vector((-x * .25, -.9, .25)).lerp(f0_, TT); n_ = Vector((-x * .45, 0, .9)).lerp(n0_, TT ** .8)
    else:                                               # from namaste into a whisper behind cupped hands
        w = prayw.lerp(mouth + Vector((x * .078, -.012, -.105)), TT) + Vector((x * .03, -.03, 0)) * math.sin(math.pi * TT); pole = pole0.lerp(Vector((x * .5, -.1, -1)), TT); f_ = f0_.lerp(Vector((-x * .1, -.42, .9)), TT); n_ = n0_.lerp(Vector((-x, .3, .1)), TT)
    d = w - sh; r = min(d.length, (L1 + L2) * .985); d.normalize(); a = (L1 * L1 + r * r - L2 * L2) / (2 * r); h = math.sqrt(max(0, L1 * L1 - a * a)); n = (pole - d * pole.dot(d)).normalized(); el = sh + d * a + n * h
    swing('upperarm01' + s, lambda: head('lowerarm01' + s), el); swing('lowerarm01' + s, lambda: head('wrist' + s), sh + d * r)
    f = f_.normalized(); pn = n_
    mid, k1, k4 = head('finger3-1' + s), head('finger2-1' + s), head('finger5-1' + s); f0 = (mid - head('wrist' + s)).normalized(); ac = (k4 - k1); n0 = f0.cross(ac).normalized() * (1 if s == '.L' else -1)
    # palm normal sign: thumb side
    th = tail('finger1-3' + s) - head('finger1-1' + s); n0 = n0 if n0.dot(th) > 0 or abs(n0.dot(th)) < 1e-3 else -n0
    pn = (pn - f * pn.dot(f)).normalized(); A = Matrix((f0, n0, f0.cross(n0))).transposed(); B = Matrix((f, pn, f.cross(pn))).transposed(); q = (B @ A.inverted()).to_quaternion()
    ax = (head('wrist' + s) - head('lowerarm01' + s)).normalized(); v = Vector((q.x, q.y, q.z)); tw = 2 * math.atan2(v.dot(ax), q.w); tw = (tw + math.pi) % (2 * math.pi) - math.pi; turn('lowerarm02' + s, Quaternion(ax, tw * .6))
    mid, k1, k4 = head('finger3-1' + s), head('finger2-1' + s), head('finger5-1' + s); f0 = (mid - head('wrist' + s)).normalized(); n1 = Quaternion(ax, tw * .6) @ n0; n1 = (n1 - f0 * n1.dot(f0)).normalized(); A = Matrix((f0, n1, f0.cross(n1))).transposed(); turn('wrist' + s, (B @ A.inverted()).to_quaternion())
    cu = f.cross(pn)
    for i in range(2, 6):
        base = head(f'finger{i}-1{s}'); sp = (i - 3.4) * (.0 if pose == 'pray' else .02)
        for j in (1, 2, 3):
            b = f'finger{i}-{j}{s}'; an = (1 - TT) * (.12 + .05 * j) if pose == 'pray' else TT * (.1 + .13 * j); tgt = (f * math.cos(an) + pn * math.sin(an)); cur = (tail(b) - head(b)); turn(b, cur.rotation_difference(tgt))
    for j in (2, 3): b = f'finger1-{j}{s}'; cur = tail(b) - head(b); turn(b, cur.normalized().rotation_difference((cur.normalized() + f * (1.2 if pose == 'pray' else .5)).normalized()))
P = ev(body); PV = np.array([v.co for v in P.vertices]); PN = np.array([v.normal for v in P.vertices]); tris = [tuple(p.vertices) for p in P.polygons]
# ---- materials
def prin(name, **k):
    m = D.materials.new(name); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    for a, v in k.items(): b.inputs[a.replace('_', ' ')].default_value = v
    return m, m.node_tree, b
def img_of(o): return max((n.image for m in o.data.materials for t in [m.node_tree] + [q.node_tree for q in m.node_tree.nodes if q.type == 'GROUP'] for n in t.nodes if n.type == 'TEX_IMAGE' and n.image and 'bump' not in n.name.lower() and 'normal' not in n.name.lower()), key=lambda i: i.size[0])
def imat(name, im, tint, alpha=False, **k):
    m, t, b = prin(name, **k); i = t.nodes.new('ShaderNodeTexImage'); i.image = im; x = t.nodes.new('ShaderNodeMix'); x.data_type = 'RGBA'; x.blend_type = 'MULTIPLY'; x.inputs[0].default_value = 1; x.inputs[7].default_value = (*tint, 1); t.links.new(i.outputs[0], x.inputs[6]); t.links.new(x.outputs[2], b.inputs['Base Color'])
    if alpha: t.links.new(i.outputs[1], b.inputs['Alpha'])
    return m, t, b, i
skin, t, b, i = imat('skin_' + g, img_of(body), (.5, .345, .255) if man else (.62, .44, .33), Roughness=.52, Subsurface_Weight=.12, Subsurface_Scale=.012, Coat_Weight=.06, Coat_Roughness=.35)
nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 420; bp = t.nodes.new('ShaderNodeBump'); bp.inputs[0].default_value = .09; bp.inputs[1].default_value = .002; t.links.new(nz.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal'])
def fabric(name, base, border, motif=None, bw=.07, rep=(60, 26)):
    """UV cloth: v is the width of the cloth; gold borders at both edges, small woven motifs between."""
    m, t, b = prin(name, Roughness=.5, Sheen_Weight=.25, Sheen_Roughness=.4); N, L = t.nodes.new, t.links.new; u = N('ShaderNodeUVMap'); u.uv_map = 'UVMap'; s = N('ShaderNodeSeparateXYZ'); L(u.outputs[0], s.inputs[0])
    def ma(op, a, c): n = N('ShaderNodeMath'); n.operation = op; [L(q, n.inputs[k]) if hasattr(q, 'links') else setattr(n.inputs[k], 'default_value', q) for k, q in enumerate((a, c))]; return n.outputs[0]
    e = ma('ABSOLUTE', ma('SUBTRACT', s.outputs[1], .5), 0); edge = ma('GREATER_THAN', e, .5 - bw); line = ma('MULTIPLY', ma('GREATER_THAN', e, .5 - bw * 1.45), ma('LESS_THAN', e, .5 - bw * 1.25)); zig = ma('GREATER_THAN', ma('ADD', ma('MULTIPLY', ma('ABSOLUTE', ma('SUBTRACT', ma('FRACT', ma('MULTIPLY', s.outputs[0], rep[0] * 1.5), 0), .5), 0), bw * .7), ma('SUBTRACT', .5, e)), bw * .62); G = ma('MAXIMUM', ma('MULTIPLY', edge, zig), line)
    if motif:
        cx = ma('SUBTRACT', ma('FRACT', ma('MULTIPLY', s.outputs[0], rep[0]), 0), .5); row = ma('MULTIPLY', s.outputs[1], rep[1]); cy = ma('SUBTRACT', ma('FRACT', row, 0), .5); G = ma('MAXIMUM', G, ma('LESS_THAN', ma('ADD', ma('POWER', ma('ABSOLUTE', cx, 0), .8), ma('POWER', ma('ABSOLUTE', cy, 0), .8)), motif))
    c = N('ShaderNodeMix'); c.data_type = 'RGBA'; L(edge, c.inputs[0]); c.inputs[6].default_value = (*base, 1); c.inputs[7].default_value = (*border, 1); c2 = N('ShaderNodeMix'); c2.data_type = 'RGBA'; L(G, c2.inputs[0]); L(c.outputs[2], c2.inputs[6]); c2.inputs[7].default_value = (.95, .58, .16, 1); L(c2.outputs[2], b.inputs['Base Color']); L(ma('MULTIPLY', G, .85), b.inputs['Metallic']); L(ma('SUBTRACT', .52, ma('MULTIPLY', G, .22)), b.inputs['Roughness'])
    w = N('ShaderNodeTexNoise'); w.inputs['Scale'].default_value = 600; bp = N('ShaderNodeBump'); bp.inputs[0].default_value = .15; bp.inputs[1].default_value = .001; L(w.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal']); return m
SARI = {'pray': ((.42, .012, .03), (.02, .12, .07)), 'whisper': ((.012, .16, .11), (.4, .01, .04))}[pose]
cloth = fabric('panche_' + g, (.82, .76, .64), (.45, .02, .02), None, .035) if man else fabric('sari_' + pose, *SARI, motif=.2, bw=.09)
gold, *_ = prin('gold', Base_Color=(1, .62, .16, 1), Metallic=1, Roughness=.2); OUT = []
def new(name, v, f, m, smooth=True):
    me = D.meshes.new(name); me.from_pydata([tuple(q) for q in v], [], f); me.materials.append(m); me.polygons.foreach_set('use_smooth', [smooth] * len(me.polygons)); me.update(); o = D.objects.new(name, me); sc.collection.objects.link(o); OUT.append(o); return o
def grid_cloth(name, V, nu, nv, m, wrap=False):         # V[u][v]
    f = [(a * nv + k, ((a + 1) % nu) * nv + k, ((a + 1) % nu) * nv + k + 1, a * nv + k + 1) for a in range(nu if wrap else nu - 1) for k in range(nv - 1)]; o = new(name, V.reshape(-1, 3), f, m); uv = o.data.uv_layers.new(name='UVMap').data; i = 0
    for a in range(nu if wrap else nu - 1):
        for k in range(nv - 1):
            for q, w in ((a, k), (a + 1, k), (a + 1, k + 1), (a, k + 1)): uv[i].uv = (q / nu, (.13 + .87 * w / (nv - 1)) if wrap else w / (nv - 1)); i += 1
    return o
fr = (RV[:, 2] - z0) / Hh; armx = np.abs(RV[:, 0]); shx = abs((rig.matrix_world @ rig.data.bones['upperarm01.L'].head_local).x)
# ---- lower garment: pleated wrap, settled by cloth simulation over the legs
wz = .615 if not man else .60; leg = (fr < wz + .06) & (armx < shx * 1.35) ; bz = PV[:, 2].min(); W0 = bz + wz * Hh; nu, nv = 260, 64
legf = [t_ for t_ in tris if all(leg[q] for q in t_)]; lo = new('legs', PV, legf, skin); OUT.remove(lo); bvh = BVHTree.FromPolygons([tuple(q) for q in PV], legf); ring = PV[leg & (np.abs(PV[:, 2] - W0) < .02)]; cx, cy = ring[:, 0].mean(), (ring[:, 1].min() + ring[:, 1].max()) / 2
def rad(a, z):
    d = Vector((math.sin(a), -math.cos(a), 0)); o = Vector((cx, cy, z)); h = bvh.ray_cast(o + d * .6, -d); return .6 - h[3] if h[0] else .05
hull = np.array([[max(rad(a + e, z) for e in (-.2, -.1, 0, .1, .2)) for a in np.arange(nu) * math.tau / nu] for z in np.linspace(W0, W0 - .16, 8)]); V = np.zeros((nu, nv, 3)); r = random.Random(4)
for i in range(nu):
    a = i * math.tau / nu; aa = (a + math.pi) % math.tau - math.pi
    for k in range(nv):
        q = k / (nv - 1); z = W0 + (bz + .022 - W0) * q; j = min(7, int((W0 - z) / .16 * 7)); R = max(hull[jj][i] for jj in range(j + 1)); fl = min(1, q * 3); R = R + .006 + .02 * fl + .05 * q; front = math.exp(-(aa / .5) ** 4); R += front * (.004 + .018 * fl) * math.sin(aa * 34) + .006 * fl * (1 - front) * math.sin(a * 13 + 1.5 * math.sin(a * 3)); V[i, k] = (cx + R * math.sin(a), cy - R * math.cos(a), z)
sk = grid_cloth('lower', V, nu, nv, cloth, True); vg = sk.vertex_groups.new(name='pin'); vg.add([i * nv + k for i in range(nu) for k in range(2)], 1, 'REPLACE')
lo.modifiers.new('c', 'COLLISION'); lo.collision.thickness_outer = .006; cm = sk.modifiers.new('cl', 'CLOTH'); cs = cm.settings; cs.quality = 6; cs.mass = .25; cs.vertex_group_mass = 'pin'; cs.tension_stiffness = 25; cs.compression_stiffness = 25; cs.bending_stiffness = .4; cm.collision_settings.distance_min = .005; cs.air_damping = 3
cm.point_cache.frame_end = 26
CF = f'{HERE}/lower_{g}.npy'
if not os.path.exists(CF):
    for f_ in range(1, 27): sc.frame_set(f_)
bpy.context.view_layer.objects.active = sk; me = D.meshes.new_from_object(sk.evaluated_get(dg())); sk.modifiers.clear(); sk.data = me; co = np.zeros(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co)
if not os.path.exists(CF): np.save(CF, co)
me.vertices.foreach_set('co', np.load(CF)); me.update(); D.objects.remove(lo)
def roll(name, dz, rr, off, m):
    n = 160; Vv, Ff = [], []; h_ = np.array([rad(a, W0 + dz) for a in np.arange(n) * math.tau / n]); h_ = np.array([np.mean([h_[(i + e) % n] for e in range(-5, 6)]) for i in range(n)])
    for i in range(n):
        a = i * math.tau / n
        for k in range(12): b_ = k * math.tau / 12; q_ = rr[0] * math.cos(b_); R = h_[i] + off + q_; w_ = .0016 * math.sin(a * 40 + k) * (name == 'waist'); Vv.append((cx + (R + w_) * math.sin(a), cy - (R + w_) * math.cos(a), W0 + dz + rr[1] * math.sin(b_) + .004 * math.sin(a * 2)))
        Ff += [(i * 12 + k, (i + 1) % n * 12 + k, (i + 1) % n * 12 + (k + 1) % 12, i * 12 + (k + 1) % 12) for k in range(12)]
    return new(name, Vv, Ff, m)
plain, *_ = prin('waistcloth', Base_Color=((.82, .76, .64, 1) if man else (*SARI[0], 1)), Roughness=.6, Sheen_Weight=.25); roll('waist', 0, (.009, .021), .012, plain)
if not man: roll('belt', -.004, (.003, .010), .0225, gold)
# ---- cloth over the left shoulder
tor = (fr > .5) & (fr < .87) & (armx < shx * 1.12); tb = BVHTree.FromPolygons([tuple(q) for q in PV], [t_ for t_ in tris if all(tor[q] for q in t_)]); C = Vector((0, float(PV[tor & (np.abs(fr - .7) < .02)][:, 1].mean()), bz + .70 * Hh - .02 * (pose == 'whisper'))); Sh = head('upperarm01.L') * (.68 if man else .76) + head('upperarm01.R') * (.32 if man else .24); nu2, nv2 = 150, 44; V = np.zeros((nu2, nv2, 3))
F0 = Vector((-.085 if not man else .10, C.y - .13, W0 + .0)); T0 = Vector((Sh.x, Sh.y + .02, Sh.z + .08)); B0 = Vector((Sh.x + .02, C.y + .16, C.z + .05)); B1 = Vector((Sh.x + .03, C.y + .2, bz + (.33 if not man else .45) * Hh))
for i in range(nu2):
    u = i / (nu2 - 1); knots = ((0, F0), (.4, F0.lerp(T0, .72) + Vector((0, -.05, 0))), (.52, T0), (.64, B0), (1, B1)); k = next(k for k in range(4) if u <= knots[k + 1][0] + 1e-9); s_ = (u - knots[k][0]) / (knots[k + 1][0] - knots[k][0]); c0 = knots[k][1].lerp(knots[k + 1][1], s_); wd = np.interp(u, [0, .25, .5, .7, 1], [.2, .24, .125, .17, .2] if not man else [.10, .10, .095, .11, .12])
    side = Vector((1, 0, .0)) if man or u > .5 else Vector((.72, 0, -.69)).lerp(Vector((1, 0, -.1)), max(0, u - .3) / .2)
    for j in range(nv2):
        w = j / (nv2 - 1) - .5; q = c0 + side * (w * wd); pl = .0075 * math.sin(w * 2 * math.pi * (6 if not man else 5) + 1.2 * noise.noise((u * 4, 1, 0))) + .004 * noise.noise((u * 7, w * 3, 5)); d = (q - Vector((q.x * .75, C.y, min(q.z, C.z + .0)))).normalized() if u < .64 else Vector((0, 1, 0)); h = tb.ray_cast(q + d * .5, -d, 1.0)
        ref = h[0] if h[0] is not None else q
        if h[0] is None and u < .5: nr = tb.find_nearest(q); ref = nr[0]; d = (q - nr[0]).normalized() if (q - nr[0]).length > 1e-4 else nr[1]
        V[i, j] = tuple(ref + d * (.013 + .009 * (u > .5) * (not man) + pl))
    # keep the front smooth where it bridges the chest
for _ in range(5): V[1:-1] = .5 * V[1:-1] + .25 * (V[2:] + V[:-2])
k0 = int(.66 * nu2); lasty = V[k0, :, 1].copy()
for i in range(k0, nu2): e = min(1, (i - k0) / 14); V[i, :, 1] = np.maximum(V[i, :, 1] * 1, lasty.max() * e + V[i, :, 1] * (1 - e)) + .012 * np.sin(np.linspace(0, 1, nv2) * math.tau * 4 + .3) * e
pal = grid_cloth('upper', V, nu2, nv2, cloth); 
for o, th in ((pal, .0025), (sk, .002)): md = o.modifiers.new('t', 'SOLIDIFY'); md.thickness = th; md = o.modifiers.new('u', 'SUBSURF'); md.levels = md.render_levels = 1; o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons))
# ---- blouse
hide = (fr < wz - .03) & (fr > .06) & (armx < shx * 1.35)
if not man:
    ctr = RV[:, 1][tor].mean(); front = RV[:, 1] < ctr; along = armx - shx; ff = 1 / (1 + np.exp((RV[:, 1] - ctr) / .012)); neck = ff * .772 + (1 - ff) * .785 + 1.35 * np.clip(armx - .055, 0, 1); nc = np.array([0, ctr - .035, z0 + .822 * Hh]); hem = np.minimum(np.minimum(np.linalg.norm((RV - nc) / np.array([1, 1, 1.12]), axis=1) - .128, np.minimum((fr - .688) * Hh, (.862 - fr) * Hh)), .108 - along); bl = hem > -.03; bf = [t_ for t_ in tris if all(bl[q] for q in t_) and max(hem[q] for q in t_) > 0]
    bm, t, b = prin('blouse', Roughness=.5, Sheen_Weight=.3); at = t.nodes.new('ShaderNodeAttribute'); at.attribute_name = 'hem'; ra = t.nodes.new('ShaderNodeValToRGB'); ra.color_ramp.interpolation = 'CONSTANT'; e_ = ra.color_ramp.elements; e_[0].color = (1, .6, .16, 1); e_[1].position = .16; e_[1].color = (*SARI[1], 1); mr = t.nodes.new('ShaderNodeMath'); mr.operation = 'MULTIPLY'; mr.inputs[1].default_value = 12; t.links.new(at.outputs['Fac'], mr.inputs[0]); t.links.new(mr.outputs[0], ra.inputs[0]); t.links.new(ra.outputs[0], b.inputs['Base Color']); gt = t.nodes.new('ShaderNodeMath'); gt.operation = 'GREATER_THAN'; gt.inputs[1].default_value = 0; t.links.new(at.outputs['Fac'], gt.inputs[0]); t.links.new(gt.outputs[0], b.inputs['Alpha']); lt = t.nodes.new('ShaderNodeMath'); lt.operation = 'LESS_THAN'; lt.inputs[1].default_value = .0133; t.links.new(at.outputs['Fac'], lt.inputs[0]); t.links.new(lt.outputs[0], b.inputs['Metallic'])
    o = new('blouse', PV + PN * .0042, bf, bm); a_ = o.data.attributes.new('hem', 'FLOAT', 'POINT'); a_.data.foreach_set('value', hem.astype(np.float32)); hide |= hem > .045
bo = new('body', PV, [t_ for t_ in tris if not all(hide[q] for q in t_)], skin); src = P.uv_layers.active.data; uv = bo.data.uv_layers.new(name='UVMap').data; i = 0
for p in P.polygons:
    if all(hide[q] for q in p.vertices): continue
    for l in p.loop_indices: uv[i].uv = src[l].uv; i += 1
# ---- eyes, brows, hair
for o in [o for o in D.objects if o.type == 'MESH' and o.name.startswith(g + '.') and o is not body]:
    m = ev(o); q = D.objects.new(o.name.replace('.', '_'), m); sc.collection.objects.link(q); OUT.append(q); n = o.name; m.materials.clear(); im = img_of(o)
    if 'short' in n or 'braid' in n: mt, t, b, i = imat('hair_' + g, im, (.12, .09, .07) if man else (.3, .25, .22), True, Roughness=.55, Specular_IOR_Level=.25)
    elif 'brow' in n or 'lash' in n: mt, t, b, i = imat(n + '_m', im, (.15, .1, .08), True, Roughness=.7)
    elif 'poly' in n: mt, t, b, i = imat('eyes_' + g, im, (.62, .45, .33) if False else (.8, .75, .7), True, Roughness=.08, Coat_Weight=.6)
    else: mt, t, b, i = imat(n + '_m', im, (.9, .85, .8), Roughness=.3)
    m.materials.append(mt)
# ---- forehead marks and jewellery
hb = BVHTree.FromPolygons([tuple(q) for q in PV], tris); eyes = [o for o in OUT if 'poly' in o.name][0]; ec = np.array([v.co for v in eyes.data.vertices]).mean(0); lean2 = lean + NK + HK; fwd = Vector((0, -math.cos(lean2), -math.sin(lean2))); upv = Vector((0, -math.sin(lean2), math.cos(lean2)))
def onface(x, h, off=.0006): o = Vector((x, ec[1], ec[2])) + upv * h; r_ = hb.ray_cast(o + fwd * .3, -fwd); return (r_[0] if r_[0] else o + fwd * .08) + fwd * off
red, *_ = prin('kumkum', Base_Color=(.6, .008, .012, 1), Roughness=.8); ash, *_ = prin('vibhuti', Base_Color=(.85, .82, .76, 1), Roughness=.95); rope, *_ = prin('jasmine', Base_Color=(.92, .9, .82, 1), Roughness=.7, Subsurface_Weight=.2)
def patch(name, fn, m, n=24, k=4): new(name, [fn(i / (n - 1), j / (k - 1)) for i in range(n) for j in range(k)], [(i * k + j, (i + 1) * k + j, (i + 1) * k + j + 1, i * k + j + 1) for i in range(n - 1) for j in range(k - 1)], m)
def dot(h, r_, m, name): new(name, [onface(0, h, .0016)] + [onface(r_ * math.cos(a), h + r_ * math.sin(a) * 1.05, .001) for a in np.arange(24) * math.tau / 24], [(0, i + 1, (i + 1) % 24 + 1) for i in range(24)], m)
def tor_(c, axis, R_, r_, m, name, sx=1): bpy.ops.mesh.primitive_torus_add(location=c, major_radius=R_, minor_radius=r_, major_segments=48, minor_segments=10, rotation=Vector(axis).to_track_quat('Z', 'Y').to_euler()); o = bpy.context.object; o.name = name; o.data.materials.append(m); o.data.polygons.foreach_set('use_smooth', [True] * len(o.data.polygons)); OUT.append(o); return o
if man:
    for k in range(3): patch(f'ash{k}', lambda u, v, k=k: onface(-.032 + .064 * u, .044 + .0105 * k + .0048 * v), ash)
    dot(.0575, .0052, red, 'tilak'); pts = []
    for i in range(90):                                 # sacred thread round the torso
        a = i / 90 * math.tau; d = Vector((-.62 * math.sin(a), -math.cos(a) * 1.0, .78 * math.sin(a))).normalized(); r_ = tb.ray_cast(C + d * .7, -d); 
        if r_[0] is None: r_ = tb.find_nearest(C + d * .2)
        pts.append(r_[0] + d * .002)
    if len(pts) > 60:
        c = D.curves.new('thread', 'CURVE'); c.dimensions = '3D'; c.bevel_depth = .0014; s = c.splines.new('POLY'); s.points.add(len(pts) - 1); s.use_cyclic_u = True; [setattr(a, 'co', (*b, 1)) for a, b in zip(s.points, pts)]; c.materials.append(rope); o = D.objects.new('thread', c); sc.collection.objects.link(o); OUT.append(o)
else:
    dot(.034, .0058, red, 'bindi'); bang, *_ = prin('bangle', Base_Color=(.02, .28, .1, 1) if pose == 'pray' else (.6, .01, .03, 1), Roughness=.08, Coat_Weight=1)
    for s in ('.L', '.R'):
        a, b_ = head('wrist' + s), head('lowerarm01' + s); d = (b_ - a).normalized()
        for i in range(9): tor_(a + d * (.028 + .0062 * i), d, .0325 + .0004 * i, .0026, gold if i in (0, 4, 8) else bang, 'bangle')
        ear = PV[np.argmax(np.where(fr > .9, RV[:, 0] * (1 if s == '.L' else -1), -9))]; x = 1 if s == '.L' else -1
        E_ = Vector((ear[0], ear[1], ear[2])) + upv * -.030 + fwd * .006 + Vector((-x * .010, 0, 0)); bpy.ops.mesh.primitive_uv_sphere_add(radius=.0055, location=E_); OUT.append(bpy.context.object); bpy.context.object.data.materials.append(gold)
        bpy.ops.mesh.primitive_cone_add(radius1=.0095, radius2=.002, depth=.013, vertices=24, location=E_ - Vector((0, 0, .014))); OUT.append(bpy.context.object); bpy.context.object.data.materials.append(gold)
    nb = np.array([p for p, q, a in zip(PV, fr, armx) if .74 < q < .88 and a < .2]); nk = head('neck01')
    for R0, drop, rr in ((.0, .012, .0035), (.012, .055, .0045)):                              # two gold necklaces lying on the chest
        for i in range(64):
            a = i * math.tau / 64; o = nk + Vector((.0, 0, .012 - R0)); d = Vector((math.sin(a), -math.cos(a), -(.10 + drop * 6) * max(0, math.cos(a)) + .1 * max(0, -math.cos(a)))).normalized(); r_ = hb.ray_cast(o + d * .3, -d)
            if r_[0] is None or (r_[0] - o).length > .2: r_ = hb.find_nearest(o + d * .06)
            bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, segments=12, ring_count=8, location=r_[0] + r_[1] * .0015); OUT.append(bpy.context.object); bpy.context.object.data.materials.append(gold)
    hair = [o for o in OUT if 'braid' in o.name][0]; HV = np.array([v.co for v in hair.data.vertices]); hc = np.array(hd); back = HV[(HV[:, 1] > np.percentile(HV[:, 1], 70))]; J = Vector(back[np.argmin(np.abs(back[:, 2] - (ec[2] - .02)))]); r = random.Random(2); hv = BVHTree.FromPolygons([tuple(q) for q in HV], [tuple(p.vertices) for p in hair.data.polygons])
    for i in range(170):                                # jasmine string pinned across the back of the head
        a = -.62 + 1.24 * (i / 169); d = Vector((math.sin(a), math.cos(a), -.25 - .35 * abs(math.sin(a)) * 0)); o = Vector((0, hd.y - .02, ec[2] + .0 - .035 * math.cos(a * 1.2))); r_ = hv.ray_cast(o + d.normalized() * .4, -d.normalized())
        if r_[0] is None: r_ = hv.find_nearest(o + d * .1)
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1, radius=.0062, location=r_[0] + d.normalized() * .005 + Vector((r.uniform(-.004, .004), r.uniform(-.004, .004), r.uniform(-.009, .009)))); q = bpy.context.object; q.scale = (.7, .7, 1.3); q.rotation_euler = [r.uniform(0, 3) for _ in range(3)]; OUT.append(q); q.data.materials.append(rope)
# ---- join what can be joined and save only the result
keep = set(OUT); NKP = [float(q) for q in head('neck01')] + [float(q) for q in head('head')]
for o in list(D.objects):
    if o not in keep: D.objects.remove(o)
for o in OUT:
    bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active = o; bpy.ops.object.convert(target='MESH')
bpy.ops.object.select_all(action='DESELECT'); small = [o for o in D.objects if len(o.data.vertices) < 2600 and not o.name.startswith(g + '_')]
if small:
    for o in small: o.select_set(True)
    bpy.context.view_layer.objects.active = small[0]; bpy.ops.object.join(); small[0].name = 'jewels'
lz = min((o.matrix_world @ v.co).z for o in D.objects if o.name.startswith('body') for v in o.data.vertices)
for o in list(D.objects): o.location.z -= lz; o.name = f'{g}_{pose}_{o.name}'
for i in list(D.images):
    if i.source != 'FILE': continue
    if i.size[0] > 2048: i.scale(2048, 2048 * i.size[1] // i.size[0])
    if not ('skin' in i.name.lower() or 'diffuse3' in i.name.lower()) and i.size[0] > 1024 and i.name not in [n.image.name for m in D.materials if m.name.startswith('skin') for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]: i.scale(1024, 1024 * i.size[1] // i.size[0])
    if i.size[0]:
        if i.name in [n.image.name for m in D.materials if m.name.startswith('skin') for n in m.node_tree.nodes if n.type == 'TEX_IMAGE' and n.image]:
            jp = f'{OUTF}.jpg'; i.file_format = 'JPEG'; i.filepath_raw = jp; i.save(quality=88); i.source = 'FILE'; i.reload()
        i.pack()
bpy.ops.outliner.orphans_purge(do_recursive=True); sc['neck'] = [float(q) for q in head('neck01')] if 0 else NKP; bpy.ops.wm.save_as_mainfile(filepath=OUTF, compress=True); print('OK', [(o.name, len(o.data.vertices)) for o in D.objects])
