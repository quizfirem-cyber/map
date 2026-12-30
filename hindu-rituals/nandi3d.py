"""3D shots for the Nandi video. Same command line as scene3d.py. Needs scikit-image."""
from tulasi3d import *
import numpy as np
from skimage.measure import marching_cubes

# --- Nandi: signed distance fields blended smoothly, then meshed. He faces +X; z=0 is the plinth top. ---
def _ell(P, c, r, rot=0):
    q = P - np.array(c, np.float32)
    if rot: s, k = math.sin(rot), math.cos(rot); q = np.stack([q[..., 0] * k + q[..., 2] * s, q[..., 1], -q[..., 0] * s + q[..., 2] * k], -1)
    r = np.array(r, np.float32); a = np.linalg.norm(q / r, axis=-1); b = np.linalg.norm(q / (r * r), axis=-1); return a * (a - 1) / np.maximum(b, 1e-6)
def _cone(P, a, b, ra, rb):
    a, b = np.array(a, np.float32), np.array(b, np.float32); d = b - a; h = np.clip(((P - a) @ d) / (d @ d), 0, 1); return np.linalg.norm(P - a - h[..., None] * d, axis=-1) - (ra + (rb - ra) * h)
def _un(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b + (a - b) * h - k * h * (1 - h)
def _cut(a, b, k): h = np.clip(.5 - .5 * (a + b) / k, 0, 1); return a + (-b - a) * h + k * h * (1 - h)
def nandi_mesh(res=.02):
    xs, ys, zs = np.arange(-1.75, 2.3, res, np.float32), np.arange(-1.05, 1.05, res, np.float32), np.arange(-.05, 2.75, res, np.float32)
    P = np.stack(np.meshgrid(xs, ys, zs, indexing='ij'), -1); M = P.copy(); M[..., 1] = np.abs(M[..., 1]); e = _ell; c = _cone; u = _un
    d = e(P, (-.1, 0, .74), (1.2, .6, .6)); d = u(d, e(P, (-.85, 0, .74), (.6, .58, .62)), .2); d = u(d, e(P, (.72, 0, .82), (.52, .5, .66)), .22)
    d = u(d, e(P, (.32, 0, 1.42), (.36, .23, .3), .25), .2); d = u(d, c(P, (.72, 0, 1.12), (1.2, 0, 1.78), .44, .27), .2)          # hump, neck
    d = u(d, e(P, (1.08, 0, 1.02), (.27, .075, .52), -.25), .14)                                                               # dewlap
    for i in range(4): d = _cut(d, c(M, (1.0 - .1 * i, .3 + .035 * i, 1.72 - .14 * i), (1.22 - .1 * i, .06, 1.25 - .13 * i), .012, .012), .05)   # neck folds
    h = c(P, (1.27, 0, 1.9), (1.8, 0, 1.56), .285, .165); h = u(h, e(P, (1.86, 0, 1.53), (.17, .185, .15), .5), .09); h = u(h, c(P, (1.32, 0, 1.68), (1.76, 0, 1.44), .16, .1), .1)
    h = u(h, c(M, (1.33, .2, 2.03), (1.5, .235, 1.93), .07, .045), .06); h = u(h, e(P, (1.16, 0, 2.1), (.13, .2, .09)), .1)           # brows, poll
    h = _cut(h, e(M, (1.5, .235, 1.84), (.095, .06, .062), .45), .03); h = _cut(h, e(M, (1.985, .085, 1.575), (.04, .032, .026), .6), .025)  # eye sockets, nostrils
    h = _cut(h, c(M, (2.02, 0, 1.45), (1.72, .19, 1.47), .009, .007), .02); d = u(d, h, .1)
    ear = e(M, (0, 0, 0), (1, 1, 1)); a = np.array((1.17, .27, 1.93), np.float32); b = np.array((1.04, .72, 1.8), np.float32); ear = c(M, a, (a + b) / 2, .05, .125); ear = u(ear, c(M, (a + b) / 2, b, .125, .025), .05)
    n = np.array((.8, .15, .35)); n = n / np.linalg.norm(n); s = (M - (a + b) / 2) @ n.astype(np.float32); ear = np.maximum(ear, np.abs(s) - .04); ear = _cut(ear, c(M, a + (b - a) * .2 + n * .06, a + (b - a) * .85 + n * .055, .06, .035), .03); d = u(d, ear, .05)
    # hind legs folded along the body
    d = u(d, e(M, (-.72, .5, .5), (.56, .27, .47)), .1); d = u(d, c(M, (-.3, .66, .3), (-.85, .72, .15), .17, .11), .07); d = u(d, c(M, (-.85, .72, .13), (-.18, .8, .1), .1, .085), .05); d = u(d, c(M, (-.18, .8, .09), (-.02, .81, .085), .1, .1), .03)
    # front legs: near one tucked under, far one with the knee raised
    d = u(d, c(P, (.72, .4, .62), (1.22, .47, .22), .22, .15), .12); d = u(d, c(P, (1.22, .47, .18), (.66, .56, .11), .13, .085), .05); d = u(d, c(P, (.66, .56, .1), (.54, .57, .095), .1, .1), .03)
    d = u(d, c(P, (.72, -.4, .62), (1.2, -.46, .5), .22, .145), .12); d = u(d, c(P, (1.2, -.46, .48), (1.36, -.47, .12), .125, .08), .05); d = u(d, c(P, (1.36, -.47, .1), (1.52, -.47, .085), .1, .09), .03)
    T = [(-1.4, 0, .95), (-1.5, .2, .6), (-1.3, .52, .4), (-1.05, .74, .5), (-.85, .78, .72)]
    for p, q in zip(T, T[1:]): d = u(d, c(P, p, q, .05, .045), .03)
    d = u(d, e(P, (-.8, .78, .8), (.09, .05, .13)), .04); d = np.maximum(d, -P[..., 2])
    v, f, _, _ = marching_cubes(d, 0, spacing=(res,) * 3); v += (xs[0], ys[0], zs[0]); return v, f[:, ::-1]
_C = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'out', 'nandi-mesh.npz')
def nandi(M, deck=True):
    if not os.path.exists(_C): os.makedirs(os.path.dirname(_C), exist_ok=True); v, f = nandi_mesh(); np.savez(_C + '.tmp.npz', v=v, f=f); os.replace(_C + '.tmp.npz', _C)
    Z = np.load(_C); root = empty(); o = obj(mesh(Z['v'].tolist(), Z['f'].tolist(), M.nandi), par=root); s = o.modifiers.new('s', 'SMOOTH'); s.iterations = 4; s.factor = .5; add_ = lambda q: setattr(q, 'parent', root)
    from mathutils.bvhtree import BVHTree
    bvh = BVHTree.FromPolygons([tuple(p) for p in Z['v'].tolist()], Z['f'].tolist())
    def on(p, off=0.):                                    # nearest point of the statue's skin, lifted by off
        q, n, _, _ = bvh.find_nearest(Vector(p)); n = n if n.dot(Vector(p) - q) > 0 or (Vector(p) - q).length < 1e-4 else -n; return q + n * off
    def cast(p, d, off=0.):                               # first skin hit from p along d, lifted by off
        q, n, _, _ = bvh.ray_cast(Vector(p), Vector(d).normalized()); return on(p, off) if q is None else q - Vector(d).normalized() * off
    for sx in (-1, 1):
        q = ball((1.492, sx * .188, 1.842), .072, M.nandi, (1.12, .62, .82), 40); q.rotation_euler = (0, .42, 0); add_(q)      # carved, heavy-lidded eye
        for up_, m, w in ((1, M.gold, .0105), (-1, M.gold, .0085)):
            pts = []
            for k in range(17): u = k / 8 - 1; e = Vector((u * .125, 0, up_ * (.062 if up_ > 0 else .05) * (1 - u * u) ** .8)); e.rotate(Euler((0, .42, 0))); pts.append(tuple(cast((1.492 + e.x, sx * .6, 1.842 + e.z), (0, -sx, 0), .006)))
            t_ = tube(pts, w, m); add_(t_)
        lid = []
        for k in range(15): u = k / 7 - 1; e = Vector((u * .15, 0, .105 * (1 - u * u) ** .7)); e.rotate(Euler((0, .42, 0))); lid.append(tuple(cast((1.492 + e.x, sx * .6, 1.842 + e.z), (0, -sx, 0), .004)))
        add_(tube(lid, .015, M.nandi)); q = ball((1.505, sx * .2325, 1.835), .022, M.gold, (1, .3, 1), 20); add_(q)
        K = [(1.2, .14, 2.02), (1.13, .3, 2.12), (1.05, .43, 2.32), (1.16, .4, 2.52), (1.28, .27, 2.68)]; Q = []
        for k in range(33):
            pts = K
            while len(pts) > 1: pts = [tuple(mix(a, b, k / 32)) for a, b in zip(pts, pts[1:])]
            Q.append((pts[0][0], sx * pts[0][1], pts[0][2]))
        g, tip = Geo(), Geo(); w = lambda k: .1 * (1 - k / 32) ** .75 + .012
        for ring, a in enumerate(Q):                      # one continuous skin per horn
            d = (Vector(Q[min(32, ring + 1)]) - Vector(Q[max(0, ring - 1)])).to_track_quat('Z', 'Y').to_matrix()
            for G_, lo, hi, ex in ((g, 0, 32, 0), (tip, 21, 32, .008)):
                if lo <= ring <= hi: G_.v += [tuple(Vector(a) + d @ Vector(((w(ring) * (1 + .035 * math.sin(ring * 1.9) * (ring < 20)) + ex) * math.cos(b * math.tau / 24), (w(ring) + ex) * math.sin(b * math.tau / 24), 0))) for b in range(24)]
        for G_ in (g, tip): G_.f = [(q * 24 + b, q * 24 + (b + 1) % 24, q * 24 + 24 + (b + 1) % 24, q * 24 + 24 + b) for q in range(len(G_.v) // 24 - 1) for b in range(24)]
        obj(mesh(g.v, g.f, M.nandi), par=root); obj(mesh(tip.v, tip.f, M.gold), par=root); add_(ball(Q[-1], .03, M.gold, seg=18)); O.mesh.primitive_torus_add(location=Q[21], major_radius=w(21) + .008, minor_radius=.012, rotation=(Vector(Q[22]) - Vector(Q[20])).to_track_quat('Z', 'Y').to_euler()); add_(add(cur(), M.gold))
    if not deck: return root
    def neck(c, tilt, ry, rz, n, fn):
        for i in range(n): a = i * math.tau / n; p = Vector((0, ry * math.sin(a), rz * math.cos(a))); p.rotate(Euler((0, tilt, 0))); fn(Vector(c) + p, a, i)
    # rows round the neck: gold beads, bells and marigolds
    neck((1.06, 0, 1.56), -.72, .36, .37, 44, lambda p, a, i: add_(ball(on(p, .018), .028, M.gold, seg=12)))
    neck((.95, 0, 1.42), -.62, .435, .47, 30, lambda p, a, i: add_(ball(on(p, .028), .04, M.gold if i % 2 else M.red, seg=14)))
    neck((.84, 0, 1.22), -.42, .53, .66, 40, lambda p, a, i: flower(on(p, .03), .095, M.orange if i % 3 else M.yellow, root))
    for i in range(7):
        a = math.pi + (i - 3) * .3; p = Vector((0, .455 * math.sin(a), .5 * math.cos(a))); p.rotate(Euler((0, -.62, 0))); q = lathe([(0, .0), (.02, 0), (.03, -.02), (.045, -.06), (.06, -.1), (.055, -.1), (0, -.05)], on(Vector((.97, 0, 1.4)) + p, .05), M.gold, 20); add_(q)
    # face harness and forehead jewel
    for r, k in (((1.66, 1.65), .215),):
        for i in range(40): a = i * math.tau / 40; p = Vector((0, k * math.sin(a), k * math.cos(a))); p.rotate(Euler((0, .57, 0))); add_(ball(on(Vector((r[0], 0, r[1])) + p * 1.15, .01), .017, M.gold, seg=10))
    D = Vector((-.545, 0, -.838)); F0 = lambda u, y: Vector((1.44 + .838 * u, y, 2.0 - .545 * u)) - D * .6     # looking straight onto the forehead
    for k in range(3): add_(tube([tuple(cast(F0(.05 + .055 * k, y), D, .003)) for y in [q * .0125 for q in range(-9, 10)]], .0105, M.ash))
    q = ball(cast(F0(.105, 0), D, .008), .03, M.red, (1, 1, .45), 20); q.rotation_euler = (0, .57, 0); add_(q)
    # saddle cloth following the back
    v, f = [], []; nx, na = 26, 40; dv = Z['v'][::3]; dv = dv[(dv[:, 0] > -1.1) & (dv[:, 0] < .35)]
    for i in range(nx + 1):
        x = -.95 + 1.0 * i / nx; sl = dv[np.abs(dv[:, 0] - x) < .035]; an = np.arctan2(sl[:, 1], sl[:, 2] - .72); rr = np.hypot(sl[:, 1], sl[:, 2] - .72)
        for j in range(na + 1): a = -1.45 + 2.9 * j / na; w = np.exp(-((an - a) / .07) ** 2) + 1e-9; r = (w * rr).sum() / w.sum() + .028 + .006 * math.sin(j * 1.9); v.append((x, r * math.sin(a), .72 + r * math.cos(a)))
    for i in range(nx):
        for j in range(na): a = i * (na + 1) + j; f.append((a, a + 1, a + na + 2, a + na + 1))
    cl = mesh(v, f, M.cloth); cl.materials.append(M.gold)
    for k, p in enumerate(cl.polygons): i, j = divmod(k, na); p.material_index = int(i in (1, nx - 2) or j in (1, 2, na - 2, na - 3))
    q = obj(cl, par=root); md = q.modifiers.new('t', 'SOLIDIFY'); md.thickness = .02; md = q.modifiers.new('u', 'SUBSURF'); md.levels = md.render_levels = 1
    for i in range(0, nx + 1, 2):
        for j in (0, na): p = v[i * (na + 1) + j]; add_(ball((p[0], p[1], p[2] - .03), .024, M.gold, seg=10))
    return root
def nmats(M):
    tmats(M); M.nandi = mat('nandi', (.022, .022, .026), .27, 0, bump=.12, scale=26, var=.25, Coat_Weight=.35, Coat_Roughness=.2); M.eye = mat('eyew', (.75, .7, .6), .15, Coat_Weight=1); M.glint = mat('pupil', (.01, .008, .006), .05, Coat_Weight=1)
    M.cloth = mat('cloth', (.42, .012, .035), .75, 0, bump=.35, scale=60, Sheen_Weight=.6); M.granite = mat('granite', (.3, .225, .16), .62, 0, bump=.45, scale=9, var=.32); M.polish = mat('polish', (.11, .085, .07), .16, 0, bump=.05, scale=4, var=.35)
    M.snow = mat('snow', (.82, .88, .97), .55, 0, bump=.4, scale=3, Subsurface_Weight=.15); M.moon = mat('moon', (1, .96, .85), .5, Emission_Color=(1, .93, .78, 1), Emission_Strength=3); return M
def pillar(M, x, y, h=4.4, s=1):
    box((x, y, .2), (1.0 * s, 1.0 * s, .4), M.granite, .03); box((x, y, .85), (.72 * s, .72 * s, .9), M.granite, .03)
    for a, z, r, n in ((0, 1.65, .43, 8), (0, 2.35, .4, 16), (0, 3.0, .43, 8)): O.mesh.primitive_cylinder_add(vertices=n, radius=r * s, depth=.7, location=(x, y, z), rotation=(0, 0, math.pi / n)); bevel(add(cur(), M.granite, False), .02)
    for z in (1.34, 2.0, 2.68, 3.34): O.mesh.primitive_torus_add(location=(x, y, z), major_radius=.4 * s, minor_radius=.055); add(cur(), M.granite)
    for k, (w, z) in enumerate(((.8, 3.5), (1.05, 3.68), (1.35, 3.88))): box((x, y, z), (w * s, w * s, .19), M.granite, .04)
    g = Geo(); p = leaf_geo(1, .7, 8, 0, -.15, .1)
    for sd in range(4):
        R4 = Matrix.Translation((x, y, 0)) @ Euler((0, 0, sd * math.pi / 2)).to_matrix().to_4x4()
        for i in range(8): g.put(p, R4 @ Matrix.Translation((.0, -.365 * s, .86)) @ Euler((0, -i * math.tau / 8, 0)).to_matrix().to_4x4() @ Euler((math.pi / 2, 0, 0)).to_matrix().to_4x4() @ Matrix.Scale(.26 * s, 4))
    obj(mesh(g.v, g.f, M.granite))
def linga(M, x, s=1.0):
    P = (x, 0, .55); R0 = lathe([(0, 0), (.78, 0), (.8, .1), (.58, .2), (.53, .36), (.66, .5), (.88, .57), (.9, .7), (.82, .75), (0, .75)], P, M.black, 96)
    lathe([(.42, .7)] + [(.42, .7 + i * .12) for i in range(1, 8)] + [(.42 * math.cos(a), 1.54 + .46 * math.sin(a)) for a in [k * math.pi / 16 for k in range(1, 9)]], P, M.black, 96)
    for dz in (0, .1, .2): tube([(x - .428 * math.cos(a), .428 * math.sin(a), 1.82 + dz) for a in [k * .09 for k in range(-9, 10)]], .024, M.ash)
    ball((x - .449, 0, 1.92), .055, M.red, (.4, 1, 1), 18)
    for i in range(34): a = i * math.tau / 34; flower((x + .53 * math.cos(a), .53 * math.sin(a), 1.38), .115, M.orange if i % 3 else M.white)
def hall(M, glow_k=1, open_=False):
    """Nandi at x=0 looking along +X to the Shivalingam at x=8.2 through a pillared hall."""
    box((3, 0, -.1), (26, 12, .2), M.polish, .001)
    for x in (-3.2, .1, 3.4): [pillar(M, x, y) for y in (-2.35, 2.35) if not (open_ and y < 0 and x > -1)]
    for y in (-2.35, 2.35): box((1.5, y, 4.22), (14, .8, .5), M.granite, .04)
    for x in (-3.2, .1, 3.4, 6): box((x, 0, 4.5), (.8, 6, .4), M.granite, .04)
    box((2, 0, 4.8), (18, 12, .2), M.granite, .01); [box((2, y, 2.3), (18, .4, 5), M.granite, .02) for y in (-5, 5)]
    for y in (-1.95, 1.95): box((6.12, y, 1.75), (.66, 1.3, 3.5), M.granite, .04)                         # sanctum doorway, stepped frames
    for k in range(3): y = 1.28 - k * .09; [box((5.78 + .1 * k, sy * y, 1.75 - .03 * k), (.14, .1, 3.5 - .1 * k), M.gold if k == 1 else M.granite, .02) for sy in (-1, 1)]; box((5.78 + .1 * k, 0, 3.5 - k * .09), (.14, 2 * y + .1, .1), M.gold if k == 1 else M.granite, .02)
    box((6.1, 0, 3.95), (.7, 10, .9), M.granite, .04); [box((6.2, y, 2), (.5, 2.6, 4.2), M.granite, .03) for y in (-3.8, 3.8)]; box((9.9, 0, 2), (.4, 6, 5), M.stone, .02); [box((8.2, y, 2), (4, .4, 5), M.stone, .02) for y in (-2.5, 2.5)]; box((8.2, 0, .27), (2.4, 2.8, .54), M.granite, .05); linga(M, 8.2)
    for i in range(25): u = i / 24 * 2 - 1; flower((5.66, u * 1.25, 3.42 - .5 * (1 - u * u)), .12, M.orange if i % 2 else M.yellow)
    F = []
    for y in (-1.65, 1.65):                                                                                  # tall lamps beside the door
        lathe([(0, 0), (.3, 0), (.31, .06), (.1, .15), (.06, .4), (.1, .46), (.055, .53), (.05, 1.2), (.09, 1.26), (.05, 1.33), (.05, 1.5), (.25, 1.6), (.3, 1.68), (.27, 1.69), (0, 1.62)], (5.0, y, 0), M.brass)
        for j in range(5): a = j * math.tau / 5; F.append(Flame((5.0 + .19 * math.cos(a), y + .19 * math.sin(a), 1.65), .24, M.flame, 5, None, y * 3 + j))
    for y in (-.95, .95): F += [diya(M, (7.2, y, .54), .9, 9, y)]
    for x in (3.2,): tube([(x, 0, 4.4), (x, 0, 3.8)], .014, M.brass); bell_(M, x)
    light('AREA', (8.0, 0, 4.2), 190 * glow_k, (1, .55, .2), 1.6, (8.2, 0, 1)); light('AREA', (6.9, 0, 3.0), 55 * glow_k, (1, .62, .28), 1, (8.2, 0, 1.6)); light('AREA', (3.6, 0, 4.2), 60, (1, .6, .3), 1.5, (1.5, 0, 0))
    world((.05, .07, .14), .5); return F
def bell_(M, x):
    e = empty((x, 0, 4.4)); e['bell'] = 1; o = lathe([(0, .62), (.05, .6), (.07, .55), (.16, .48), (.19, .3), (.22, .12), (.3, 0), (.28, 0), (.19, .12), (0, .4)], (0, 0, -1.2), M.brass); o.parent = e; q = ball((0, 0, -1.2), .055, M.brass, seg=16); q.parent = e; r = random.Random(8)
    for i in range(110): b = ball((0, 0, 0), r.uniform(.003, .007), M.warm, seg=6); b['dust'] = [r.uniform(-3, 7), r.uniform(-2, 2), r.uniform(.6, 4), i * 1.37]
def plinth(M, z=.55): box((0, 0, z * .25), (4.3, 2.6, z * .5), M.granite, .05); box((.05, 0, z * .75), (3.9, 2.2, z * .5), M.granite, .05)
def nandi_hall(M, open_=False):
    F = hall(M, open_=open_); plinth(M); N = nandi(M); N.location = (0, 0, .55)
    light('AREA', (1.6, -3.6, 3.7), 170, (1, .72, .42), 1.3, (.6, 0, 1.7)); light('AREA', (-2.5, 3.4, 3.6), 150, (.5, .66, 1), 1.6, (.2, 0, 1.6)); light('AREA', (3.4, 1.8, 2.7), 55, (1, .6, .3), 1, (1.4, 0, 2.2)); return F, N
class Motes:
    """Points of golden light following a path function."""
    def __init__(s, M, n, r=.014): s.r = [(R.random(), R.random()) for _ in range(n)]; s.o = [ball((0, 0, 0), r, M.warm, seg=8) for _ in range(n)]
    def at(s, t, fn, sp=.3, k=1):
        for i, o in enumerate(s.o): u = (t * sp * (.8 + .4 * s.r[i][1]) + s.r[i][0]) % 1; o.location = fn(u, i); o.scale = (max(.001, k * math.sin(u * math.pi)) * (.6 + .8 * ((i * .37) % 1)),) * 3

glide = lambda p: .55 * p + .45 * S(p)                        # camera easing that never comes to a full stop
_look = look
def look(c, p, q, foc=None):
    """Camera with a trace of handheld drift, so no frame is ever frozen."""
    t = bpy.context.scene.get('T', 0.); d = [noise.noise((t * .45, k * 7.3, 2)) for k in range(5)]; L = (Vector(q) - Vector(p)).length; _look(c, Vector(p) + Vector(d[:3]) * .012 * L ** .5, Vector(q) + Vector((d[3], d[4], d[2])) * .009 * L ** .5, foc)
    for o in bpy.context.scene.objects:
        if o.get('bell'): o.rotation_euler = (.05 * math.sin(t * 2.3), .07 * math.sin(t * 2.0 + 1), 0)
        elif 'dust' in o: a = o['dust']; o.location = (a[0] + .25 * noise.noise((t * .2, a[3], 0)) + .05 * t, a[1] + .25 * noise.noise((t * .2, a[3], 4)), a[2] + .25 * noise.noise((t * .2, a[3], 8)))
def shot_hall(M):
    F, N = nandi_hall(M); c = camera(32)
    def up(t, p): [f.at(t) for f in F]; look(c, mix((-5.6, -1.5, 3.1), (-3.4, -1.15, 3.15), glide(p)), mix((2, 0, 1.75), (4, .1, 1.8), glide(p)))
    return up
def shot_ear(M):
    F, N = nandi_hall(M); c = camera(62, 1.4); m = Motes(M, 46, .011); E = Vector((1.08, -.55, 2.42)); G = light('POINT', (1.2, -.75, 2.5), 0, (1, .62, .22), .08)
    def path(u, i): a = i * 2.4 + u * 7; r = (.34 * (1 - u) ** 1.2 + .015) * (.35 + ((i * .73) % 1)); return (E.x + .35 * (1 - u) + r * math.cos(a) * .6, E.y - .95 * (1 - u) + r * math.sin(a) * .3, E.z - .1 * (1 - u) + r * math.sin(a))
    def up(t, p): [f.at(t) for f in F]; m.at(t, path, .45, S(t / .6)); G.data.energy = 5 * S(t / .8) * (1 + .3 * math.sin(t * 5)); look(c, mix((2.5, -3.5, 2.75), (2.0, -2.7, 2.6), glide(p)), mix((1.25, 0, 2.3), (1.2, -.2, 2.4), glide(p)), (1.3, -.35, 2.4))
    return up
def shot_face(M):
    F, N = nandi_hall(M, True); c = camera(60, 1.1)
    def up(t, p): [f.at(t) for f in F]; look(c, mix((3.7, -2.2, 2.35), (3.35, -1.2, 2.5), glide(p)), (1.4, 0, 2.3), (1.6, -.15, 2.4))
    return up
def shot_carry(M):
    F, N = nandi_hall(M); c = camera(34); m = Motes(M, 90, .02); G = light('POINT', (2, 0, 2.4), 0, (1, .62, .22), .15)
    def path(u, i): a = i * 2.4 + u * 5; r = (.34 * math.sin(math.pi * u) + .03) * (.25 + ((i * .73) % 1)); return (1.5 + 6.3 * u, r * math.cos(a), 2.42 - .45 * u + .35 * math.sin(math.pi * u) + r * math.sin(a))
    def up(t, p): [f.at(t) for f in F]; m.at(t, path, .4, 1); u = (t * .4) % 1; G.location = (1.5 + 6.3 * u, 0, 2.7); G.data.energy = 26 * math.sin(math.pi * u); look(c, mix((-1.5, -1.35, 3.35), (1.0, -1.0, 2.95), glide(p)), mix((4.5, 0, 1.9), (8, 0, 1.75), glide(p)))
    return up
def shot_kailash(M):
    """Shiva's meditation shown by a still Kailash night: trident, drum and crescent moon."""
    world((0, 0, 0), 1); sky([(.1, .17, .4), (.03, .06, .2), (.004, .01, .05)], 1.1); n = 150; v, f = [], []
    def h(x, y):
        q = Vector((x * .32, y * .32, 1.7)); r = 0; a = 1
        for _ in range(6): r += a * (1 - abs(noise.noise(q)) * 2) ** 2; q = q * 2.1; a *= .47
        d = math.hypot(x - .2, (y - 13) * .8); return max(0, 7.2 - d * 1.05) + r * (.25 + .95 * S((y - 3.5) / 5)) - .55
    for i in range(n + 1):
        for j in range(n + 1): x = -11 + 22 * i / n; y = -5 + 23 * j / n; v.append((x, y, h(x, y) * S((y + 1) / 5) - .25 * S((y + 1) / 5)))
    for i in range(n):
        for j in range(n): a = i * (n + 1) + j; f.append((a, a + n + 1, a + n + 2, a + 1))
    obj(mesh(v, f, M.snow)); r = random.Random(4); st = Geo(); oc = ([(0, 0, -1), (1, 0, 0), (0, 1, 0), (-1, 0, 0), (0, -1, 0), (0, 0, 1)], [(0, 2, 1), (0, 3, 2), (0, 4, 3), (0, 1, 4), (5, 1, 2), (5, 2, 3), (5, 3, 4), (5, 4, 1)])
    for _ in range(420): st.put(oc, Matrix.Translation((r.uniform(-26, 26), 34, r.uniform(1, 38))) @ Matrix.Scale(r.uniform(.02, .06), 4))
    obj(mesh(st.v, st.f, M.moon)); T = empty((0, 0, 0)); g = Geo(); g.stick((0, 0, 0), (0, 0, 2.7), .035, .035, 16); g.stick((0, 0, 2.7), (0, 0, 3.45), .05, .008, 12)
    for s in (-1, 1):                                     # outer prongs: smooth curve, thinning to a point
        K = [(0, 2.66), (.16, 2.66), (.33, 2.74), (.36, 2.95), (.24, 3.12), (.27, 3.32)]; Q = []
        for k in range(41):
            u = k / 40; pts = K
            while len(pts) > 1: pts = [tuple(mix(a, b, u)) for a, b in zip(pts, pts[1:])]
            Q.append(pts[0])
        for k, (a, b) in enumerate(zip(Q, Q[1:])): w = lambda q: .042 * (1 - max(0, q - .55) / .45 * .88); g.stick((s * a[0] * 1.25, 0, a[1]), (s * b[0] * 1.25, 0, b[1]), w(k / 40), w((k + 1) / 40), 14)
    obj(mesh(g.v, g.f, M.gold), par=T); [setattr(ball((0, 0, z), .065, M.gold, (1, 1, .7)), 'parent', T) for z in (2.62, 2.2)]
    dm = lathe([(0, -.2), (.17, -.2), (.18, -.17), (.06, 0), (.18, .17), (.17, .2), (0, .2)], (.02, -.09, 1.95), M.wood, 40); dm.rotation_euler = (0, 1.25, .1); dm.parent = T; tube([(-.17, -.1, 1.99), (0, -.14, 2.2), (.2, -.1, 1.93)], .012, M.red)
    mv = [(sx * -1.25 * math.sin(a), 0, 1.25 * math.cos(a)) for a in [k * math.pi / 40 for k in range(41)] for sx in (1, .55)]
    mo = obj(mesh(mv, [(2 * k, 2 * k + 1, 2 * k + 3, 2 * k + 2) for k in range(40)], M.moon), (3.2, 26, 14.4)); mo.rotation_euler = (0, -.95, 0); mo.scale = (1.25,) * 3
    glow_ = light('AREA', (3, 14, 13), 5200, (.55, .72, 1), 5, (0, 11, 4)); light('AREA', (-2.5, -3, 4), 90, (1, .75, .5), 1.5, (0, 0, 1.8)); light('AREA', (3, 2.5, 4), 170, (.45, .65, 1), 2, (0, 0, 1.6)); c = camera(38); m = Motes(M, 60, .012); [o.data.materials.clear() or o.data.materials.append(M.snow) for o in m.o]
    def up(t, p): m.at(t, lambda u, i: (-3 + 6 * ((i * .37) % 1) + .3 * math.sin(t + i), -1.5 + 5 * ((i * .73) % 1), 4.6 - 4.6 * u), .12); look(c, mix((1.5, -6.6, .9), (.5, -5.3, 1.25), glide(p)), mix((.25, 3, 3.1), (.2, 3, 2.75), glide(p)))
    return up
def shot_wait(M):
    """Days pass over Nandi while he keeps looking the same way."""
    box((0, 0, -.1), (40, 40, .2), M.terra, .001); plinth(M, .7); N = nandi(M); N.location = (0, 0, .7); [pillar(M, x, y, s=.62) for x in (-2.35, 2.35) for y in (-1.55, 1.55)]; box((0, 0, 4.12), (6, 4.2, .32), M.granite, .06)
    for k, (w, d, z) in enumerate(((5.2, 3.5, 4.42), (4.2, 2.7, 4.7), (3.1, 1.9, 4.98))): box((0, 0, z), (w, d, .28), M.granite, .07)
    lathe([(0, 0), (.42, 0), (.5, .1), (.36, .25), (.16, .4), (.1, .55), (.14, .62), (.04, .8), (0, .9)], (0, 0, 5.1), M.gold); world((1, 1, 1), 1); sky([(1, .5, .2), (.4, .5, .8), (.08, .2, .6)], 1); B = bpy.context.scene.world.node_tree; ramp = next(n for n in B.nodes if n.type == 'VALTORGB').color_ramp.elements; bg = B.nodes['Background']
    SUN = light('SUN', (0, 0, 9), 4, (1, .8, .5), .03); fill = light('AREA', (1.5, -5, 3), 130, (1, .8, .6), 2.5, (.5, 0, 1.6)); L = [diya(M, (x, -1.15, .7), .8, 10, i) for i, x in enumerate((-1.2, 0, 1.2))]; palms_ = palms(M); c = camera(36)
    day = [((1, .42, .14), (.5, .32, .42), (.1, .14, .4)), ((.75, .86, 1), (.32, .56, .95), (.07, .25, .72)), ((1, .3, .07), (.42, .14, .26), (.05, .05, .2)), ((.03, .05, .15), (.012, .022, .085), (.002, .005, .03))]
    def up(t, p):
        ph = (p * 2.0 + .06) % 1; q = ph * 4; i = int(q) % 4; k = S(q - i); A, Z = day[i], day[(i + 1) % 4]; order = sorted(ramp, key=lambda e: e.position)
        for e, a, b in zip(order, A, Z): e.color = (*mix(a, b, k), 1)
        el = math.pi * ph / .72; up_ = math.sin(el) if ph < .72 else 0; SUN.data.energy = 5 * max(0, up_) ** .6; SUN.rotation_euler = (Vector((0, 0, 0)) - Vector((-6 * math.cos(el), -3.5, 1 + 6 * max(.05, up_)))).to_track_quat('-Z', 'Y').to_euler(); SUN.data.color = mix((1, .5, .2), (1, .93, .8), max(0, up_)); nt = S((ph - .6) / .12) * (1 - S((ph - .93) / .07)); fill.data.energy = 130 - 85 * nt
        [f.at(t, max(.001, nt)) for f in L]; look(c, mix((3.1, -8.2, 2.0), (1.2, -7.4, 2.35), glide(p)), mix((.2, 0, 2.55), (.35, 0, 2.3), glide(p)))
    return up
from mathutils.bvhtree import BVHTree
PEOPLE = os.environ.get('PEOPLE') or os.path.join(os.path.dirname(os.path.abspath(__file__)), 'people')
class Person:
    """who: man_pray, woman_pray, man_whisper, woman_whisper. face: heading in radians, 0 looks along +X.
    at(t, u): u 0..1 runs the pose (hands rising into namaste, or leaning in to whisper); breathing and small head moves are added."""
    def __init__(s, M, who, loc, face, k=1.6, seed=0):
        with D.libraries.load(os.path.join(PEOPLE, who + '.blend')) as (a, b): b.objects = list(a.objects)
        s.o = empty(loc); s.o.rotation_euler = (0, 0, face); s.o.scale = (k,) * 3; t = empty(par=s.o); t.rotation_euler = (0, 0, math.pi / 2); s.seed = seed; s.face = face; s.k = []
        for o in b.objects: bpy.context.collection.objects.link(o); o.parent = t; o.data.shape_keys and s.k.append(o.data.shape_keys.key_blocks)
    def at(s, t, u, nod=0, yaw=0):
        n = max(int(b.name[1:]) for q in s.k for b in q if b.name[1:].isdigit()); u = min(1, max(0, u)) * n; i = min(n - 1, int(u)); f = u - i; t += s.seed * 3.7
        v = {f'K{k}': 0. for k in range(1, n + 1)}; v[f'K{i + 1}'] = f
        if i: v[f'K{i}'] = 1 - f
        v['breath'] = .5 + .5 * math.sin(t * 2.1); v['nod'] = nod + .16 * noise.noise((t * .6, s.seed, 1)); v['yaw'] = yaw + .22 * noise.noise((t * .5, s.seed, 5))
        for kb in s.k:
            for a, b in v.items():
                if a in kb: kb[a].value = b
        s.o.rotation_euler = (.006 * math.sin(t * .9), .005 * math.sin(t * 1.15), s.face)
def shot_whisper(M):
    """A devotee leans in and whispers the wish into Nandi's ear."""
    F, N = nandi_hall(M, True); W = Person(M, 'man_whisper', (1.0, -1.6, 0), math.pi / 2); light('AREA', (3.8, -4.2, 3.7), 100, (1, .8, .6), 1.6, (1, -1.2, 2.2)); light('AREA', (-1.5, -3.8, 3.4), 80, (.55, .7, 1), 1.4, (1, -1.3, 2)); c = camera(44, 2.4)
    def up(t, p): [f.at(t) for f in F]; W.at(t, S((t - .1) / 1.7), .25 * math.sin(max(0, t - 1.8) * 5) * .5); look(c, mix((4.2, -3.9, 2.7), (3.1, -3.55, 2.6), glide(p)), mix((.95, -.95, 1.95), (1.02, -.95, 2.2), glide(p)), (1.1, -1.1, 2.3))
    return up
def shot_ask(M):
    F, N = nandi_hall(M, True); W = Person(M, 'woman_whisper', (.93, -1.58, 0), math.pi / 2, 1.68); light('AREA', (-1.4, -4.2, 3.6), 120, (1, .8, .6), 1.6, (1, -1.2, 2.2)); light('AREA', (4, -3, 3.4), 90, (.55, .7, 1), 1.4, (1, -1.3, 2)); c = camera(50, 2); m = Motes(M, 40, .01)
    def path(u, i): a = i * 2.4 + u * 6; q = (.07 + .05 * math.sin(math.pi * u)) * (.3 + ((i * .73) % 1)); return (1.05 + q * math.cos(a), -1.05 + .5 * u, 2.3 + .1 * u + q * math.sin(a))
    def up(t, p): [f.at(t) for f in F]; m.at(t, path, .5, S((t - .9) / .6)); W.at(t, S((t + .3) / 1.5), .12 * math.sin(max(0, t - 1.2) * 5)); look(c, mix((-1.75, -3.5, 2.55), (-1.0, -3.4, 2.7), glide(p)), mix((.95, -.95, 2.05), (1.05, -.9, 2.2), glide(p)), (1.0, -1.1, 2.3))
    return up
def shot_linga(M):
    """Undisturbed meditation: water falls drop by drop on the Shivalingam."""
    F = hall(M); c = camera(52, 2); cu = mat('copper', (.75, .26, .12), .22, 1, bump=.08, scale=22); lathe([(0, 0), (.02, 0), (.05, .05), (.2, .16), (.27, .32), (.24, .47), (.15, .55), (.15, .6), (.2, .64), (.18, .64), (.12, .58), (0, .5)], (8.2, 0, 2.98), cu, 64); [tube([(8.2 + .17 * math.cos(a), .17 * math.sin(a), 3.6), (8.2, 0, 4.4)], .008, M.brass) for a in (0, 2.09, 4.19)]; G = [ball((0, 0, 0), .02, M.water, (1, 1, 1.35), 20) for _ in range(2)]; rg = [(O.mesh.primitive_torus_add(location=(8.2, 0, 2.545), major_radius=1, minor_radius=.05), add(cur(), M.water))[1] for _ in range(2)]; light('AREA', (6.6, -1.2, 3.2), 60, (.6, .75, 1), .8, (8.2, 0, 2.2))
    def up(t, p):
        [f.at(t + 2) for f in F]
        for i, d in enumerate(G):
            u = ((t + i * .55) / 1.1) % 1; f_ = max(0, u - .35) / .2; d.location = (8.2, 0, 2.97 - .01 * u - .43 * min(1, f_) ** 2); k = .5 + .5 * S(u / .35); d.scale = (k, k, 1.35 * k); d.hide_render = f_ > 1; q = max(0, u - .55) / .45; rg[i].hide_render = f_ <= 1; w = .02 + .15 * q; rg[i].scale = (w, w, .1 * (1 - q)); rg[i].location = (8.2, 0, 2.555 - .035 * q)
        look(c, mix((4.9, -1.0, 2.5), (5.5, -.55, 2.55), glide(p)), mix((8.2, 0, 2.15), (8.2, 0, 2.3), glide(p)), (7.8, 0, 2.2))
    return up
def shot_reveal(M):
    """Out of darkness a single beam finds Nandi."""
    F, N = nandi_hall(M); L = [o for o in bpy.context.scene.objects if o.type == 'LIGHT' and o.data.type == 'AREA']; E = [l.data.energy for l in L]; K = light('SPOT', (2.6, -.6, 4.3), 0, (1, .84, .6), .15, (1.1, 0, 2.2)); K.data.spot_size = .75; K.data.spot_blend = .8; c = camera(35); rim = light('AREA', (-2.2, 0, 4.1), 160, (.35, .55, 1), 1.2, (1, 0, 2.3))
    def up(t, p):
        k = S((p - .22) / .4); [f.at(t, .25 + .75 * k) for f in F]
        for l, e in zip(L, E): l.data.energy = e * (.04 + .5 * k)
        K.data.energy = 900 * k; bpy.context.scene.world.node_tree.nodes['Background'].inputs[1].default_value = .06 + .25 * k; look(c, mix((4.75, -1.0, 1.5), (4.35, -.75, 1.85), glide(p)), mix((.9, 0, 1.95), (1.0, 0, 2.1), glide(p)))
    return up
def shot_notice(M):
    F, N = nandi_hall(M, True); light('AREA', (2.6, -4.4, 3.6), 130, (1, .74, .46), 1.6, (.2, 0, 1.4)); c = camera(24)
    def up(t, p): [f.at(t) for f in F]; look(c, mix((2.35, -4.55, 1.7), (1.15, -4.6, 2.05), glide(p)), mix((.75, 0, 1.6), (.35, 0, 1.6), glide(p)))
    return up
def shot_horns(M):
    """The classic darshan: Shiva seen between Nandi's horns."""
    F, N = nandi_hall(M); c = camera(48)
    def up(t, p): [f.at(t) for f in F]; look(c, mix((-1.5, 0, 3.15), (.1, 0, 3.02), glide(p)), mix((8.2, 0, 1.75), (8.2, 0, 1.85), glide(p)))
    return up
def shot_bhakti(M):
    """Two devotees pray, looking the same way as Nandi."""
    F, N = nandi_hall(M, True); W = [Person(M, 'man_pray', (2.75, .55, 0), -.1), Person(M, 'woman_pray', (3.1, -.65, 0), .02, 1.62)]; light('AREA', (6.0, -2.6, 3.6), 115, (1, .8, .6), 1.4, (2.9, 0, 2)); light('AREA', (2.6, -4, 3.4), 70, (.6, .72, 1), 1.4, (2.9, 0, 2)); c = camera(36, 2.8)
    def up(t, p): [f.at(t) for f in F]; [w.at(t, S((t - .15 - .3 * i) / 1.6), .5 * S((t - 1.5 - .3 * i) / 1)) for i, w in enumerate(W)]; look(c, mix((5.0, -3.3, 2.1), (4.75, -2.3, 2.3), glide(p)), mix((2.6, -.1, 1.8), (2.65, -.05, 1.98), glide(p)), (3.0, -.3, 2.2))
    return up
def shot_give(M):
    """Patience flows from Nandi to a praying devotee."""
    F, N = nandi_hall(M, True); W = Person(M, 'woman_pray', (2.85, -.8, 0), math.pi - .38, 1.62); light('AREA', (1.6, -4.0, 3.5), 130, (1, .8, .6), 1.4, (2.9, -.7, 2)); light('AREA', (4.6, -2.8, 3.2), 60, (.55, .7, 1), 1, (2.9, -.7, 2.1)); G = light('POINT', (2.45, -.7, 2.3), 0, (1, .62, .22), .12); c = camera(38, 2.4); m = Motes(M, 90, .012)
    def path(u, i): a = i * 2.4 + u * 5; q = (.26 * math.sin(math.pi * u) + .04) * (.25 + ((i * .73) % 1)); return (1.8 + .6 * u, -.05 - .55 * u + q * math.cos(a), 2.3 - .25 * u + .12 * math.sin(math.pi * u) + q * math.sin(a))
    def up(t, p): [f.at(t) for f in F]; m.at(t, path, .5, 1); G.data.energy = 8 * S(p / .5); W.at(t, S((t + .2) / 1.4), -.9 * S((t - .9) / 1.1)); look(c, mix((2.75, -4.3, 2.3), (2.6, -3.8, 2.35), glide(p)), mix((2.0, 0, 2.05), (2.1, 0, 2.12), glide(p)), (2.8, -.7, 2.3))
    return up
def shot_bloom(M):
    """Some wishes take time: a lotus bud opens slowly on a lamp-lit pond."""
    studio((.012, .05, .075)); w = box((0, 0, .02), (30, 30, .04), mat('pond', (.01, .035, .045), .06, 0, bump=.12, scale=2.2, Coat_Weight=1), .001); R0, op = lotus(M, M.pink); R0.location = (0, 0, .3); core = lathe([(0, .12), (.2, .13), (.26, .08), (.24, 0), (.1, -.1), (0, -.1)], (0, 0, .4), M.gold); g = Geo(); r = random.Random(3)
    for x, y, q in ((-1.5, .7, .75), (1.45, 1.0, .85), (.95, -1.15, .5), (-1.1, -1.0, .55), (-.2, 2.1, .8), (2.4, -.2, .6)):
        n0 = len(g.v); g.v.append((x, y, .06)); a0 = r.uniform(0, 6)
        for k in range(41): a = a0 + .12 + k / 40 * (math.tau - .24); g.v.append((x + q * math.cos(a), y + q * math.sin(a), .065 + .02 * math.sin(a * 5) * q))
        g.f += [(n0, n0 + 1 + k, n0 + 2 + k) for k in range(40)]
    o = obj(mesh(g.v, g.f, M.tleaf)); F = [diya(M, (x, y, .05), .8, 7, i) for i, (x, y) in enumerate(((-1.65, -.35), (1.6, -.45), (-.95, 1.6), (1.0, 2.0)))]; H = light('POINT', (0, -.1, 1.0), 0, (1, .7, .3), .2); light('AREA', (-3, -3, 4.5), 150, (1, .8, .6), 2, (0, 0, .7)); light('AREA', (3, 2.5, 3.4), 260, (.4, .65, 1), 2, (0, 0, .7)); c = camera(48); m = Motes(M, 40, .012)
    def up(t, p): k = S(p * 1.05); op(.02 + .98 * k); core.scale = (max(.05, k),) * 3; H.data.energy = 22 * S((p - .35) / .5); [f.at(t) for f in F]; m.at(t, lambda u, i: (.9 * u * math.cos(i * 2.4), .9 * u * math.sin(i * 2.4), .6 + 1.5 * u), .25, S((p - .4) / .4)); a = -.35 + .6 * p; d = 5.1 - .5 * p; look(c, (d * math.sin(a), -d * math.cos(a), 1.7 + .55 * p), (0, 0, .72))
    return up
def shot_end(M):
    F, N = nandi_hall(M); W = [Person(M, 'man_pray', (3.3, 1.3, 0), -.12), Person(M, 'woman_pray', (3.7, -1.3, 0), .12)]; P_ = [(3.0 + .55 * i, sy * .75) for i in range(5) for sy in (-1, 1)]; E = [diya(M, (x, y, 0), .7, 4, i) for i, (x, y) in enumerate(P_)]; fl = [flower((0, 0, 0), .06, M.orange if i % 3 else M.yellow) for i in range(36)]; r = random.Random(5); D_ = [(r.uniform(4.2, 7.6), r.uniform(-1.6, 1.6), r.random(), r.uniform(1, 4)) for _ in fl]; c = camera(32)
    def up(t, p):
        [f.at(t + 3) for f in F]; [f.at(t, max(.001, S((t - .3 - .13 * i) / .35))) for i, f in enumerate(E)]
        for o, (x, y, ph, w) in zip(fl, D_): z = 4.0 - ((t * .22 + ph) % 1) * 4.1; o.location = (x + .1 * math.sin(t * w), y, z); o.rotation_euler = (t * w, t * 1.3 + ph * 6, 0)
        [w.at(t, 1, .4 * math.sin(t * .8)) for w in W]; k = S(p * 1.08); look(c, (4.3 - 8.1 * k, -.1 - 1.35 * S(k * 2.4), 2.15 + 1.05 * k), mix((8.2, 0, 1.75), (4.4, .1, 1.75), k))
    return up
def _timed(fn):
    def make(M):
        up = fn(M)
        def go(t, p): bpy.context.scene['T'] = t; up(t, p)
        return go
    return make
for _k in [k for k in globals() if k.startswith('shot_')]: globals()[_k] = _timed(globals()[_k])
if __name__ == '__main__': run(globals(), nmats)
