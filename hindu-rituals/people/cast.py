"""cast.py <shiva|deva|asura|father> <pose track> <0..1> <out.blend>: mythological cast, built on the pieces of dress.py"""
import sys, os; HERE_ = os.path.dirname(os.path.abspath(__file__)); SRC = open(HERE_ + '/dress.py').read(); who, track = sys.argv[1:3]; TT_ = float(sys.argv[3])
def part(a, b=None): i = SRC.index(a); return SRC[i:SRC.index(b, i) if b else None]
CH = dict(shiva=dict(tint=(.35, .48, .66), hem=.30, hide=.36, cloth=None), deva=dict(tint=(.62, .44, .32), hem=.012, hide=.06, cloth=((.78, .42, .04), (.45, .01, .02))), asura=dict(tint=(.30, .235, .20), hem=.012, hide=.06, cloth=((.16, .012, .03), (.02, .02, .03))), father=dict(tint=(.58, .41, .30), hem=.012, hide=.06, cloth=None), ashwa=dict(tint=(.50, .36, .28), hem=.05, hide=.16, cloth=((.15, .125, .105), (.07, .045, .035))), krishna=dict(tint=(.115, .29, .90), hem=.012, hide=.06, cloth=((.86, .50, .03), (.50, .02, .03))), prince=dict(tint=(.60, .42, .31), hem=.012, hide=.06, cloth=((.80, .74, .62), (.5, .05, .04))))[who]
exec(part('import bpy', 'mx = lambda').replace("man = g == 'man'", 'man = True'))
# ---- facial expressions: MakeHuman expression units blended as shape keys
import gzip, glob
UD = glob.glob(os.environ['BLENDER_USER_RESOURCES'] + '/extensions/user_default/mpfb/data/targets/expression/units/caucasian')[0]
E_ = lambda close=0, smile=0, sad=0, stern=0, open_=0: {**{f'eye-{q}-closure': close for q in ('left', 'right')}, 'mouth-corner-puller': smile, 'mouth-depression': sad * .7, **{f'eyebrows-{q}-inner-up': sad for q in ('left', 'right')}, **{f'eyebrows-{q}-down': stern for q in ('left', 'right')}, 'mouth-compression': stern * .4, 'mouth-open': open_, **{f'eyebrows-{q}-up': open_ * .8 for q in ('left', 'right')}, **{f'eye-{q}-opened-up': open_ * .8 for q in ('left', 'right')}}
XP = dict(drink=(E_(.12, .15), E_(.95, .0)), bless=(E_(.97, .30), E_(.22, .55)), pull=(E_(0, 0, 0, .5), E_(.15, 0, 0, 1)), shield=(E_(0), E_(0, 0, .6, 0, .7)), hurt=(E_(.42, 0, 1), E_(.20, 1.45)), pour=(E_(.1, .3), E_(.15, .6)), seat=(E_(.97, .25), E_(.93, .35)), walk=(E_(.12, 0, .3, .7),) * 2, plead=(E_(.94, 0, 1), E_(.22, 0, 1.2, 0, .12)), wound=(E_(0, 0, 0, 1), E_(.55, 0, 1.2, .5, 1.0)), curse=(E_(.08, 0, 0, .5), E_(0, 0, 0, 1.35, .22)), sleep=(E_(.97, .15),) * 2, strike=(E_(0, 0, 0, 1), E_(0, 0, 0, 1.3, .5)))[track]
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
    sw = math.cos(TT * math.tau)
    return dict(
        walk=(.07, .10, .10, {q: (V((x * .245, ch.y - .03 + x * .17 * sw, ch.z - .44 + .03 * abs(sw))), V((-x * .05, -.45 + x * .2 * sw, -1)), V((-x, 0, 0)), .55, V((x * .45, 1, 0))) for q, x in (('.L', 1), ('.R', -1))}),
        beg=(.34, .20, .30, both(lambda x: (V((x * .125, ch.y - .31, ch.z - .24)), V((-x * .15, -.95, .12)), V((-x * .22, -.05, 1)), .26, V((x * .7, .1, -1))))),
        namas=(.06, -.05, -.16, both(lambda x: (V((x * .026, ch.y - .245, ch.z - .09)), V((0, -.16, 1)), V((-x, 0, 0)), .04, V((x * .6, .1, -1))))),
        clutch=(.16, -.02, -.10, both(lambda x: (mouth + V((x * .125, -.030, -.020)), V((-x * .22, .22, .95)), V((-x * .9, .45, 0)), .16, V((x * 1., -.35, -.45))))),
        grip=(.26, .10, .12, {'.L': (V((.035, ch.y - .40, ch.z - .26)), V((-.5, -.75, -.3)), V((-.5, .2, -.8)), 1.05, V((.8, .2, -.9))), '.R': (V((-.045, ch.y - .36, ch.z - .20)), V((.5, -.75, -.3)), V((.5, .2, -.8)), 1.05, V((-.8, .2, -.9)))}),
        high=(-.14, -.04, -.02, {'.L': (V((.035, ch.y - .10, ch.z + .42)), V((-.5, -.3, .8)), V((-.5, -.8, -.2)), 1.05, V((1, -.3, .2))), '.R': (V((-.045, ch.y - .06, ch.z + .47)), V((.5, -.3, .8)), V((.5, -.8, -.2)), 1.05, V((-1, -.3, .2)))}),
        point=(.06, .05, .03, {'.R': (V((-.16, ch.y - .36, ch.z + .05)), V((.10, -.62, .78)), V((.35, -.7, -.5)), 1.1, V((-.7, .1, -1))), '.L': (V((.27, ch.y, ch.z - .46)), V((-.05, -.25, -1)), V((-1, 0, 0)), .6, V((.4, 1, 0)))}),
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
TR = dict(drink=('cup', 'drink'), bless=('stand', 'bless'), hurt=('hurt', 'glad'), pour=('low', 'lift'), pull=('pullA', 'pullB'), shield=('calm', 'shield'), walk=('walk',) * 2, plead=('beg', 'namas'), wound=('stand', 'clutch'), curse=('stand', 'point'), sleep=('stand',) * 2, strike=('grip', 'high'))[track]; mx = lambda a, b: a + (b - a) * TT; Z0 = Vector((0, 0, 0)); a_, b_ = [poses(Z0, Z0)[q] for q in TR]; lean, NK, HK = [mx(a_[i], b_[i]) for i in range(3)]
for b in ('spine05', 'spine04', 'spine03', 'spine02'): turn(b, rx(lean * .25))
def leg(s, a, k, ft):                                   # thigh forward by a, knee bent by k, sole tipped by ft from level
    turn('upperleg01' + s, rx(-a)); turn('lowerleg01' + s, rx(k)); turn('foot' + s, rx(a - k + ft))
if track == 'walk':
    for s, ph in (('.L', 0), ('.R', math.pi)):
        q_ = TT * math.tau + ph; c_, s_ = math.cos(q_), math.sin(q_); leg(s, .40 * c_ + .06, .10 + .95 * max(0, -math.sin(q_ + .35)) ** 1.6, .55 * max(0, -math.sin(q_ + .75)) ** 2 - .22 * max(0, c_) ** 6)
    for b in ('spine04', 'spine03'): turn(b, Quaternion((0, 0, 1), .05 * math.cos(TT * math.tau)))
if track == 'plead':
    for s in ('.L', '.R'): leg(s, 1.36, 2.72, 1.15)
turn('neck01', rx(NK)); turn('head', rx(HK)); mv = np.array([v.co for v in ev(D.objects[g + '.teeth_base']).vertices]); mouth = Vector((0, float(mv[:, 1].min()), float(mv[:, 2].mean()))); ch = (head('upperarm01.L') + head('upperarm01.R')) / 2; hd = head('head')
PA, PB_ = [poses(ch, mouth)[q][3] for q in TR]
for s, x in (('.L', 1), ('.R', -1)):
    A_, B_ = PA[s], PB_[s]; w = A_[0].lerp(B_[0], TT) + Vector((x * .03, -.03, 0)) * math.sin(math.pi * TT) * (track != 'pull'); f_ = A_[1].normalized().lerp(B_[1].normalized(), TT); n_ = A_[2].normalized().lerp(B_[2].normalized(), TT); curl = mx(A_[3], B_[3]); pole = A_[4].normalized().lerp(B_[4].normalized(), TT)
    sh = head('upperarm01' + s); L1 = (head('lowerarm01' + s) - sh).length; L2 = (head('wrist' + s) - head('lowerarm01' + s)).length
    arm = part('    d = w - sh; r = min', "P = ev(body); PV").replace("an = (1 - TT) * (.12 + .05 * j) if pose == 'pray' else TT * (.1 + .13 * j)", "an = (curl * (j + .3) if curl < .9 else curl * (.55 + .75 * (j - 1))) if not (track == 'curse' and s == '.R' and i == 2) else .06").replace("f * (1.2 if pose == 'pray' else .5)", "(f * .4 + pn * (.9 if curl > .9 else .1))")
    exec('if 1:\n' + arm)
P0 = np.array([v.co for v in ev(body).vertices]); express(XM); TINT = CH['tint']; exec(part('P = ev(body); PV', "SARI = {").replace('(.5, .345, .255) if man else', 'TINT if man else'))
SARI = {track: CH['cloth'] or ((.8, .36, .06), (.1, .05, .02))}; pose = track
cloth = fabric('silk_' + who, *SARI[track], None, .05) if CH['cloth'] else None
if who == 'shiva':                                      # tiger skin
    cloth, t, b = prin('tiger', Roughness=.75, Sheen_Weight=.4); N, L = t.nodes.new, t.links.new; tc = N('ShaderNodeTexCoord'); mp = N('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (3, 3, 11); L(tc.outputs['Object'], mp.inputs[0]); w = N('ShaderNodeTexWave'); w.bands_direction = 'Z'; w.inputs['Scale'].default_value = .9; w.inputs['Distortion'].default_value = 9; w.inputs['Detail'].default_value = 2; w.inputs['Detail Scale'].default_value = 1.4; L(mp.outputs[0], w.inputs['Vector']); r_ = N('ShaderNodeValToRGB'); e = r_.color_ramp.elements; e[0].position = .30; e[0].color = (.012, .008, .006, 1); e[1].position = .42; e[1].color = (.72, .30, .05, 1); e.new(.8).color = (.86, .50, .16, 1); L(w.outputs[0], r_.inputs[0]); L(r_.outputs[0], b.inputs['Base Color']); nz = N('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 300; bp = N('ShaderNodeBump'); bp.inputs[0].default_value = .5; bp.inputs[1].default_value = .003; L(nz.outputs[0], bp.inputs['Height']); L(bp.outputs[0], b.inputs['Normal'])
gold, *_ = prin('gold', Base_Color=(1, .62, .16, 1), Metallic=1, Roughness=.2); exec(part('OUT = []; ' if 'OUT = []; ' in SRC else 'OUT = []', '# ---- lower garment'))
low = part('# ---- lower garment', '# ---- cloth over the left').replace('(bz + .022 - W0) * q', '(bz + HEM - W0) * q').replace("Base_Color=((.82, .76, .64, 1) if man", "Base_Color=((*SARI[pose][0], 1) if man"); HEM = CH['hem'] * (Hh if who == 'shiva' else 1) if who == 'shiva' else .022; (who not in ('father', 'ashwa') and exec(low))
if who == 'father': bz = PV[:, 2].min(); W0 = bz + .6 * Hh; tor = (fr > .5) & (fr < .87) & (armx < shx * 1.12); tb = hb = BVHTree.FromPolygons([tuple(q) for q in PV], tris)
def ringhull(P_, z, dz, na, off, c0):                     # radius of the convex outline of the points near height z, seen from c0
    from scipy.spatial import ConvexHull
    q = P_[np.abs(P_[:, 2] - z) < dz][:, :2]
    if len(q) < 8: return None
    h = ConvexHull(q).equations; A = np.arange(na) * math.tau / na; d = np.stack([np.sin(A), -np.cos(A)], 1); den = d @ h[:, :2].T; num = -(h[:, 2] + np.array(c0) @ h[:, :2].T); R_ = np.where(den > 1e-6, num / np.maximum(den, 1e-6), 9).min(1); return np.clip(R_, .03, .8) + off
def taut(R_, z_):
    """Cloth hanging straight from its top edge to whatever pushes it out lower down: concave hull along every vertical line."""
    R_ = np.array(R_); n = len(z_)
    for i in range(R_.shape[1]):
        hl = [0]
        for k in range(1, n):
            while len(hl) > 1 and (R_[hl[-1], i] - R_[hl[-2], i]) * (z_[hl[-2]] - z_[k]) <= (R_[k, i] - R_[hl[-2], i]) * (z_[hl[-2]] - z_[hl[-1]]): hl.pop()
            hl.append(k)
        R_[:, i] = np.interp(-np.asarray(z_), -np.asarray(z_)[hl], R_[hl, i])
    return R_
def smooth1(a, n, k=1):
    for _ in range(k): a = sum(np.roll(a, e, 0) for e in range(-n, n + 1)) / (2 * n + 1)
    return a
if who == 'ashwa':                                      # torn wrap
    cloth, t, b = prin('rag', Roughness=.9, Sheen_Weight=.3); nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 420; bp = t.nodes.new('ShaderNodeBump'); bp.inputs[0].default_value = .5; bp.inputs[1].default_value = .0015; t.links.new(nz.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); n2 = t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 9; n2.inputs['Detail'].default_value = 7; cr = t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[0].color = (.045, .034, .028, 1); cr.color_ramp.elements[1].position = .68; cr.color_ramp.elements[1].color = (.15, .115, .085, 1); t.links.new(n2.outputs[0], cr.inputs[0]); t.links.new(cr.outputs[0], b.inputs['Base Color'])
    # that follows the striding or folded legs
    bz = PV[:, 2].min(); leg_ = (fr < .66) & (armx < shx * 1.35); w_ = leg_ & (np.abs(fr - .60) < .012); W0 = float(PV[w_][:, 2].mean()); cx, cy = float(PV[w_][:, 0].mean()), float((PV[w_][:, 1].min() + PV[w_][:, 1].max()) / 2); nu, nv = 260, 56; LP = PV[leg_]; rows = []
    for k in range(nv): z = W0 + (bz + .03 - W0) * k / (nv - 1); h_ = ringhull(LP, z, .045, nu, .012, (cx, cy)); rows.append(rows[-1] if h_ is None else h_)
    Rk = np.array(rows); Rk = np.stack([smooth1(r_, 5, 2) for r_ in Rk])
    for k in range(1, nv): Rk[k] = np.maximum(Rk[k], Rk[k - 1] * (.985 if track == 'plead' else .992))
    if track == 'walk': Rk = taut(Rk, np.array([W0 + (bz + .03 - W0) * k / (nv - 1) for k in range(nv)])); Rk = np.stack([smooth1(r_, int(5 + 12 * k / nv), 2) for k, r_ in enumerate(Rk)])
    raw_ = np.array(rows) + .010
    for _ in range(4): Rk[1:-1] = (Rk[:-2] + 2 * Rk[1:-1] + Rk[2:]) / 4
    Rk = np.maximum(Rk, raw_)
    V = np.zeros((nu, nv, 3)); hem_ = [HEM * Hh * (.55 + 1.1 * abs(noise.noise((math.sin(i * math.tau / nu) * 9, math.cos(i * math.tau / nu) * 4, 2)))) + .012 * abs(math.sin(i * .9)) for i in range(nu)]
    for i in range(nu):
        a = i * math.tau / nu
        for k in range(nv): q = k / (nv - 1); z = W0 + (bz + hem_[i] - W0) * q; fl = min(1, q * 2.5); R = Rk[k][i] + .004 + fl * (.018 + .011 * math.sin(a * 23 + 2 * math.sin(a * 3) + 2.2 * q) + .007 * math.sin(a * 41 + 4 * q)) + .012 * fl; V[i, k] = (cx + R * math.sin(a), cy - R * math.cos(a), z)
    SKV = V.reshape(-1, 3).copy(); sk = grid_cloth('skirt', V, nu, nv, cloth, True); rw = smooth1(ringhull(LP, W0, .03, 160, .020, (cx, cy)), 4, 2); new('wband', [(cx + (rw[i] + .010 * math.cos(b2) + .0018 * math.sin(i * 1.7 + j)) * math.sin(i * math.tau / 160), cy - (rw[i] + .010 * math.cos(b2)) * math.cos(i * math.tau / 160), W0 + .024 * math.sin(b2) + .004 * math.sin(i * .2)) for i in range(160) for j in range(12) for b2 in [j * math.tau / 12]], [(i * 12 + j, (i + 1) % 160 * 12 + j, (i + 1) % 160 * 12 + (j + 1) % 12, i * 12 + (j + 1) % 12) for i in range(160) for j in range(12)], cloth)
up_part = part('# ---- cloth over the left', '# ---- blouse')
if who == 'shiva': exec(up_part[:up_part.index('F0 = Vector')].replace('nu2, nv2 = 150, 44; V = np.zeros((nu2, nv2, 3))', '')); md = sk.modifiers.new('t', 'SOLIDIFY'); md.thickness = .006; sk.data.polygons.foreach_set('use_smooth', [True] * len(sk.data.polygons))
elif who == 'ashwa':
    md = sk.modifiers.new('t', 'SOLIDIFY'); md.thickness = .002
    if track in ('wound', 'strike'): tb = tb_all = BVHTree.FromPolygons([tuple(q) for q in PV], [t_ for t_ in tris if all(fr[q] > .5 and fr[q] < .87 and armx[q] < shx * 1.12 for q in t_)])
elif who != 'father': exec(up_part)
wz = .6; hide = (fr < wz - .03) & (track != 'plead') & (fr > CH['hide']) & (armx < shx * 1.35) & (who != 'father'); exec(part("bo = new('body'", '# ---- eyes, brows'))
exec(part('# ---- eyes, brows', '# ---- forehead').replace("(.12, .09, .07) if man", "(.16, .15, .145) if who == 'father' else (.05, .04, .035) if man").replace("    else: mt, t, b, i = imat(n + '_m'", "    elif 'suit' in n: mt, t, b, i = imat(n + '_m', im, (.80, .72, .62), Roughness=.85, Sheen_Weight=.2)\n    else: mt, t, b, i = imat(n + '_m'"))
from mathutils.kdtree import KDTree; kd = KDTree(len(P0)); [kd.insert(q, i) for i, q in enumerate(P0)]; kd.balance(); DL = PV - P0
for o in OUT:                                            # lashes and brows follow the moving skin
    if 'brow' in o.name or 'lash' in o.name:
        for v in o.data.vertices: n_ = kd.find_n(v.co, 6); ws = [1 / (q[2] + 1e-4) for q in n_]; v.co += Vector(sum(DL[q[1]] * w for q, w in zip(n_, ws)) / sum(ws))
fh = part('# ---- forehead', 'if man:').replace("lean + (.26 if pose == 'pray' else -.28)", 'lean + NK + HK') if "lean + (.26" in SRC else part('# ---- forehead', 'if man:'); exec(fh)
hb_full = hb; hb = BVHTree.FromPolygons([tuple(q) for q in PV], [t_ for t_ in tris if all(fr[q] > .87 and armx[q] < .2 for q in t_)])
thr = part('if man:', 'else:\n    dot(')
if who not in ('father', 'ashwa', 'krishna', 'prince'): exec(thr[:thr.index('pts = []')].rstrip().rstrip(';'))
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
        q_ = s_ * math.cos(i * math.tau / n) + t_ * math.sin(i * math.tau / n); h = hb_full.ray_cast(c, q_, R_ * 2.2); p = h[0] if h[0] else c + q_ * R_; bpy.ops.mesh.primitive_uv_sphere_add(radius=rr, segments=10, ring_count=6, location=p + q_ * rr * .5); q = bpy.context.object; q.data.materials.append(m); q.data.polygons.foreach_set('use_smooth', [True] * len(q.data.polygons)); OUT.append(q)
def strands(name, S_, rad_, m):                          # many fine hairs in one mesh: S_ is a list of equal-length point lists
    k_ = 5; v_, f_ = [], []
    for pts in S_:
        b0 = len(v_); n_ = len(pts)
        for i, p in enumerate(pts):
            d = (pts[min(n_ - 1, i + 1)] - pts[max(0, i - 1)]); d = d.normalized() if d.length > 1e-7 else Vector((0, 0, -1)); a = d.cross(Vector((.31, .17, .93))).normalized(); b = d.cross(a); r_ = rad_ * (1 - .75 * (i / (n_ - 1)) ** 2); v_ += [p + (a * math.cos(j * math.tau / k_) + b * math.sin(j * math.tau / k_)) * r_ for j in range(k_)]
            if i: q = b0 + i * k_; f_ += [(q - k_ + j, q - k_ + (j + 1) % k_, q + (j + 1) % k_, q + j) for j in range(k_)]
    return new(name, v_, f_, m)
def mane(n, Ls, seed=3, hood=False):                        # long loose hair: parted on top, swept past the face, down over shoulders and back
    r = random.Random(seed); out = []
    for i in range(n):
        sd = 1 if i % 2 else -1; lat = .02 + 1.1 * r.random() ** 1.3; fb = r.uniform(-.80 + .25 * lat, 1.5)
        if hood: lat = r.uniform(.45, 1.05); fb = r.uniform(-.75, -.30)
        d0 = (upv * math.cos(lat) + Vector((sd * math.sin(lat), 0, 0)) - fwd * math.sin(fb) * (.95 if fb > 0 else .8)).normalized(); p = on(d0, .002 + .006 * r.random()); v0 = (Vector((sd * 1., 0, 0)) - fwd * r.uniform(.25, .9)).normalized(); L_ = r.uniform(*Ls); pts = []; cl = int(i * .618 * 34) % 34; off = r.uniform(.002, .013); ph = cl * 1.9
        for k in range(30):
            pts.append(p.copy()); u = k / 29; nr_ = hb_full.find_nearest(p); v0 = v0 * .62 + Vector((0, 0, -1)) * .38; v0 = (v0 - nr_[1] * v0.dot(nr_[1]) * (.9 if nr_[0] and (p - nr_[0]).length < .03 else 0)).normalized(); q_ = p + v0 * (L_ / 29) + Vector((math.sin(ph + u * 9), math.cos(ph * 1.3 + u * 8), 0)) * (.0022 * u) + Vector([.0026 * noise.noise((i * 1.3, k * .35, e)) for e in (0, 5, 9)]); loc = q_ - HF(0, 0, 0); fx = loc.dot(fwd)
            if fx > -.050 and loc.z < .070 and loc.z > -.15 and abs(q_.x) < .078: q_.x = sd * max(abs(q_.x), min(.078, abs(p.x) + .006))
            h = hb_full.find_nearest(q_)
            if h[0] and (q_ - h[0]).dot(h[1]) < off: q_ = h[0] + h[1] * off
            if (q_ - p).length < .0012: q_ = p + Vector((0, 0, -.0016))
            p = q_
        out.append(pts)
    return out
def beard(n, seed=5, L=(.030, .082)):
    r = random.Random(seed); out = []; dep = lambda x, h: (onface(x, h, 0) - HF(0, 0, 0)).dot(fwd)
    def jaw(x):                                          # lowest point of the jaw at this x: below it the line of sight drops back to the neck
        h, d = -.075, dep(x, -.075); top = d
        while h > -.135:
            d2 = dep(x, h - .0025)
            if d2 < d - .007 or d2 < top - .034: break
            h -= .0025; d = d2; top = max(top, d)
        return h
    JX = np.linspace(-.07, .07, 41); JH = smooth1(np.array([jaw(x) for x in JX]), 1); print('jaw', JH.min(), JH.max())
    while len(out) < n:
        x, h = r.uniform(-.060, .060), r.uniform(-.130, -.030); ax_ = abs(x); jt = r.gauss(0, .0045); mous = ax_ < .034 and -.0635 < h < -.0535 - .10 * ax_ ** 1.2; lip = ax_ < .030 and -.090 < h < -.0605
        if not mous and (lip or h > -.088 + 1.15 * max(0, ax_ - .030) + 14 * max(0, ax_ - .052) ** 1.2 * .8 + jt or (ax_ < .012 and h > -.092)): continue
        if h < np.interp(x, JX, JH) + .001: continue
        p = onface(x, h, .0004)
        if (p - HF(0, 0, 0)).dot(fwd) < -.085: continue
        if (p - HF(0, 0, 0)).dot(fwd) < -.052 - .25 * max(0, ax_ - .045) and h < -.095: continue
        k_ = .38 if mous else .22 + .95 * max(0, 1 - ax_ / .056) ** .8 * (1.15 if h < -.1 else .8); L_ = r.uniform(*L) * k_; v0 = (fwd * .55 + Vector((x * (9 if mous else 3), 0, -.55))).normalized(); pts = []
        for k in range(8): pts.append(p.copy()); v0 = (v0 * .72 + Vector((x * (4 if mous else -7), 0, -1)) * .28).normalized(); p = p + v0 * (L_ / 7) + Vector([.0011 * noise.noise((len(out) * 1.7, k * .6, e)) for e in (0, 5, 9)])
        out.append(pts)
    return out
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
elif who in ('deva', 'asura', 'krishna'):
    beads(.070, .085, .03, 64, .0052, gold); beads(.078, .125, .04, 62, .0062, gold, big=2.0); beads(.09, .22, .06, 84, .0062, gold, big=2.6)
    for s in ('.L', '.R'): [ringarm('upperarm01' + s, 'lowerarm01' + s, u, .05, .0058, gold, 26) for u in (.42, .47)]; [ringarm('lowerarm01' + s, 'wrist' + s, u, .03, .0048, gold, 22) for u in (.84, .885, .93)]
    skull = skull_(); cm_, *_ = prin('crownm', Base_Color=(1, .62, .16, 1) if who != 'asura' else (.42, .40, .42, 1), Metallic=1, Roughness=.22 if who != 'asura' else .34); gem, *_ = prin('gem', Base_Color=(.6, .01, .03, 1), Roughness=.05, Coat_Weight=1); pf = [(.0835, .066), (.0875, .068), (.0890, .074), (.0860, .078), (.0850, .094), (.0885, .098), (.0880, .104), (.0830, .108), (.0750, .150), (.0790, .154), (.0785, .161), (.0710, .165), (.0610, .200), (.0650, .204), (.0640, .211), (.0550, .216), (.0460, .236), (.0320, .254), (.0180, .264), (.0110, .270), (.0150, .278), (.0120, .288), (.0030, .300)]; ns = 128; vv = []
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
    hm_, *_ = prin('hairb', Base_Color=(.012, .009, .008, 1), Roughness=.42); falling(90, 1.45, (.16, .27) if who == 'deva' else (.20, .34), (.0034, .0052), hm_)
    if who == 'asura':
        hm, *_ = prin('horn', Base_Color=(.10, .07, .05, 1), Roughness=.4)
        for x in (-1, 1): [curve('mous', [onface(x * (.004 + .040 * u + q * .001), -.056 - .004 * q + .010 * u ** 2 - .006 * math.sin(u * 3.1), .0045 + .003 * math.sin(u * 3)) for u in np.linspace(0, 1, 12)], lambda u: .0036 * (1 - u) ** .6 + .0004, hm_) for q in range(3)]
        for x in (-1, 1): curve('horn', [HF(x * (.075 + .075 * math.sin(u * 1.7)), .075, .085 + .15 * u ** 1.4) for u in np.linspace(0, 1, 18)], lambda u: .0165 * (1 - u) ** .8 + .0015, hm)
if who == 'krishna':
    gp, *_ = prin('gopi', Base_Color=(.95, .72, .30, 1), Roughness=.8); [patch(f'nam{x}', lambda u, v, x=x: onface(x * (.0085 - .0035 * (1 - u) ** 3) + .0030 * (v - .5), .018 + .050 * u), gp) for x in (-1, 1)]; dot(.022, .0050, red, 'tilak')
    jw, *_ = prin('garland', Base_Color=(.93, .91, .84, 1), Roughness=.7, Subsurface_Weight=.2); beads(.100, .36, .08, 96, .0115, jw, off=.003); beads(.094, .345, .08, 30, .0100, prin('garl2', Base_Color=(.75, .03, .05, 1), Roughness=.6)[0], off=.011)
    # peacock feather standing in the crown
    fb = HF(.030, .045, .135); ax1 = (upv + Vector((.28, 0, 0)) - fwd * .10).normalized(); ax2 = ax1.cross(fwd).normalized(); fn = ax1.cross(ax2).normalized(); fn = fn if fn.dot(fwd) > 0 else -fn; ce = fb + ax1 * .150; bm_, *_ = prin('barb', Base_Color=(.05, .26, .09, 1), Roughness=.35, Metallic=.55); r = random.Random(4); SB = []
    for i in range(420):
        u = r.random(); sd = 1 if i % 2 else -1; p = fb + ax1 * (.03 + .135 * u); an = (1.25 - 1.05 * u) * sd + r.uniform(-.08, .08); d = (ax1 * math.cos(an) + ax2 * math.sin(an)); L_ = (.030 + .030 * math.sin(math.pi * min(1, u * 1.1)) ** .7); SB.append([p + d * (L_ * k / 6) + ax1 * (.008 * (k / 6) ** 2) + fn * (.002 * r.random() - .012 * (k / 6) ** 2 * .6) for k in range(7)])
    strands('barbs', SB, .00075, bm_); strands('quill', [[fb - ax1 * .03 + ax1 * (.18 * k / 8) for k in range(9)]], .0016, prin('quill', Base_Color=(.6, .5, .3, 1))[0])
    for nm, a_, b_, col, dy in (('e1', .0285, .036, (.30, .36, .05), .002), ('e2', .0225, .029, (.42, .17, .03), .0035), ('e3', .0165, .021, (.0, .33, .42), .005), ('e4', .0105, .0130, (.006, .012, .16), .0065)): new(nm, [ce + fn * (dy + .002)] + [ce + ax2 * a_ * math.cos(t_) + ax1 * b_ * (math.sin(t_) * (1 - .12 * math.cos(t_) ** 2) - (.25 if nm == 'e4' and abs(t_ - math.pi / 2) < .5 else 0)) + fn * dy for t_ in np.arange(40) * math.tau / 40], [(0, i + 1, (i + 1) % 40 + 1) for i in range(40)], prin(nm, Base_Color=(*col, 1), Metallic=.65, Roughness=.28)[0])
if who == 'prince': beads(.070, .085, .03, 64, .0052, gold); beads(.085, .17, .05, 76, .0062, gold, big=2.4)
if who == 'ashwa':
    hm_, t, b = prin('hairw', Base_Color=(.022, .016, .013, 1), Roughness=.46, Coat_Weight=.0); skull = skull_(); SH = mane(1700, (.30, .52)) if track in ('wound', 'strike') else mane(260, (.17, .28), 3, True); strands('hair1', SH[::2], .00078, hm_); strands('hair2', SH[1::2], .00062, hm_); strands('beard', beard(3800 if track in ('wound', 'strike') else 1800), .00028 if track in ('wound', 'strike') else .0004, prin('beardw', Base_Color=(.030, .021, .017, 1), Roughness=.45)[0])
    # the jewel he was born with, and the wound it leaves
    gs, *_ = prin('wound', Base_Color=(.16, .004, .004, 1), Roughness=.16, Coat_Weight=1, Emission_Color=(.9, .03, .01, 1), Emission_Strength=.0); N_ = 30; ga = lambda a, k: onface(k * .0062 * math.cos(a) * (1 + .10 * math.sin(a * 5 + 1) + .05 * math.sin(a * 11)), .046 + k * .0150 * math.sin(a) * (1 + .05 * math.cos(a * 7)), .0004 + .0010 * (1 - abs(k * 2 - 1)))
    new(f'{g}_gash', [onface(0, .046, .0003)] + [ga(i * math.tau / N_, k) for k in (.5, 1) for i in range(N_)], [(0, i + 1, (i + 1) % N_ + 1) for i in range(N_)] + [(i + 1, i + 1 + N_, (i + 1) % N_ + 1 + N_, (i + 1) % N_ + 1) for i in range(N_)], gs); c0 = onface(0, .048, .001); nr = fwd; ux = Vector((1, 0, 0)); uy = nr.cross(ux)
    gm, *_ = prin('mani', Base_Color=(.75, .05, .03, 1), Roughness=.03, Coat_Weight=1, Transmission_Weight=.35, IOR=1.7, Emission_Color=(1, .05, .02, 1), Emission_Strength=.55); rr_ = lambda R_, d_, o_: [c0 + (ux * math.cos(i * math.tau / 8 + o_) * .82 + uy * math.sin(i * math.tau / 8 + o_) * 1.15) * R_ * .68 + nr * d_ for i in range(8)]; new(f'{g}_mani', rr_(.0125, .000, 0) + rr_(.0128, .0035, 0) + rr_(.0060, .0075, .39), [(i, (i + 1) % 8, (i + 1) % 8 + 8, i + 8) for i in range(8)] + [(i + 8, (i + 1) % 8 + 8, i + 16) for i in range(8)] + [((i + 1) % 8 + 8, (i + 1) % 8 + 16, i + 16) for i in range(8)] + [tuple(range(16, 24))], gm, False)
    if track not in ('wound', 'strike'):                                # hooded, torn cloak
        ck, t, b = prin('cloak', Base_Color=(.030, .024, .022, 1), Roughness=.88, Sheen_Weight=.35); nz = t.nodes.new('ShaderNodeTexNoise'); nz.inputs['Scale'].default_value = 260; nz.inputs['Detail'].default_value = 4; bp = t.nodes.new('ShaderNodeBump'); bp.inputs[0].default_value = .55; bp.inputs[1].default_value = .002; t.links.new(nz.outputs[0], bp.inputs['Height']); t.links.new(bp.outputs[0], b.inputs['Normal']); n2 = t.nodes.new('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value = 7; n2.inputs['Detail'].default_value = 6; cr = t.nodes.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position = .35; cr.color_ramp.elements[0].color = (.016, .013, .013, 1); cr.color_ramp.elements[1].position = .7; cr.color_ramp.elements[1].color = (.062, .048, .040, 1); t.links.new(n2.outputs[0], cr.inputs[0]); t.links.new(cr.outputs[0], b.inputs['Base Color'])
        na, NV = 220, 110; body_ = (armx < shx * 1.5) | (fr > .80); CP = PV[body_ & ~((PV[:, 1] < float(nk.y) - .17) & (fr < .8) & (fr > .55))]; CP = np.vstack([CP, SKV]) if track == 'walk' else CP; HP = PV[fr > .87]; zt = float(HP[:, 2].max()) + .026; zb = PV[:, 2].min() + (.10 if track == 'walk' else .012); zn = float(nk.z) + .045; hcx = float(HP[:, 0].mean()); hcy = float((HP[:, 1].min() + HP[:, 1].max()) / 2); scy = float(nk.y) + .01; A0 = np.arange(na) * math.tau / na; RR, ZZ, CC = [], [], []
        for k in range(NV):
            u = k / (NV - 1); th = min(1, u / .10) * math.pi / 2; z = zt - (.095 * (1 - math.cos(th)) if u < .10 else .095 + (zt - .095 - zb) * ((u - .10) / .90) ** 1.05); cz = S1((z - zn + .06) / .10); c0 = (hcx * cz, hcy * cz + scy * (1 - cz)); src = HP if z > zn + .01 else CP; h_ = ringhull(src, min(z, zt - .055), .022, na, .024 if z > zn else .020, c0)
            if h_ is None: h_ = RR[-1]
            if u < .10: h_ = h_ * max(.02, math.sin(th)) if RR or u == 0 else h_
            RR.append(h_); ZZ.append(z); CC.append(c0)
        RR = np.array(RR); RR = np.stack([smooth1(q, 6, 2) for q in RR]); zz = np.array(ZZ); below = np.where(zz < zn - .10)[0]
        for k in below[1:]: RR[k] = np.maximum(RR[k], RR[k - 1] * .996 + .0006)
        if track == 'walk':                              # cloth hangs taut from the shoulders to whatever pushes it out below
            RR[below] = taut(RR[below], zz[below])
            for k in below: RR[k] = smooth1(RR[k], int(6 + 14 * min(1, (zn - zz[k]) / .6)), 2)
        k0 = np.where(zz < zt - .09)[0][0]
        for _ in range(10): RR[k0:-1] = (RR[k0 - 1:-2] + 2 * RR[k0:-1] + RR[k0 + 1:]) / 4
        hangs = np.maximum(0, np.cos(A0)) ; V = np.zeros((na, NV, 3)); hb2 = [.055 * abs(noise.noise((math.sin(a) * 7, math.cos(a) * 7, 4))) + .035 * (int(a * 23) % 5 == 0) for a in A0]
        for i in range(na):
            e = i / (na - 1)
            for k in range(NV):
                u = k / (NV - 1); z = zz[k]; hood = S1((z - zn + .03) / .06); gap = (.66 * hood * min(1, .30 + u / .10 * .7)) + (1 - hood) * (.20 + .42 * S1((zn - .05 - z) / .9)); a = gap + (math.tau - 2 * gap) * e; R = np.interp(a, np.r_[A0, math.tau], np.r_[RR[k], RR[k][0]]); q = S1((zn - z) / .5); edge = min(e, 1 - e); brim = math.exp(-(edge / .05) ** 2) * hood; R += q * (.016 * math.sin(a * 15 + 1.5 * math.sin(a * 4)) + .010 * math.sin(a * 27 + 3 * q)) * (1 + .7 * (1 - u)) + .010 * brim + .007 * noise.noise((math.sin(a) * 3, math.cos(a) * 3, z * 5)) + (.026 * q * (.35 + .65 * u) if track == 'walk' else 0) + (.018 * q * math.sin(TT * math.tau * 2 + a) if track == 'walk' else 0); zz_ = z + (hb2[i] * max(0, u - .8) / .2 if u > .8 else 0) ; V[i, k] = (CC[k][0] + R * math.sin(a), CC[k][1] - R * math.cos(a) - .030 * brim + (.05 * q * q * (1 - math.cos(a)) * .5 if track == 'walk' else 0), zz_)
        co = new('cloak', V.reshape(-1, 3), [(i * NV + k, (i + 1) * NV + k, (i + 1) * NV + k + 1, i * NV + k + 1) for i in range(na - 1) for k in range(NV - 1)], ck); md = co.modifiers.new('t', 'SOLIDIFY'); md.thickness = .005
if who == 'father':
    throat()
exec(part('# ---- join').replace("not o.name.startswith(g + '_')", "not o.name.startswith(g + '_') and not o.name.startswith('body')"))
