"""merge.py <who> <n>: joins key poses into one animated character with shape keys K1..Kn-1, nod and breath"""
import bpy, sys, numpy as np
who, n = sys.argv[1], int(sys.argv[2]); H = bpy.path.abspath; import os; HERE = os.path.dirname(os.path.abspath(__file__)); bpy.ops.wm.open_mainfile(filepath=f'{HERE}/{who}-0.blend'); D = bpy.data
base = {o.name: o for o in list(D.objects)}; nk = np.array(bpy.context.scene['neck'][:3]); hd = np.array(bpy.context.scene['neck'][3:])
def co(m): a = np.zeros(len(m.vertices) * 3, np.float32); m.vertices.foreach_get('co', a); return a.reshape(-1, 3)
def world(o): return co(o.data) @ np.array(o.matrix_world.to_3x3()).T + np.array(o.matrix_world.translation)
for o in base.values(): w = world(o); o.data.vertices.foreach_set('co', w.ravel()); o.matrix_world = __import__('mathutils').Matrix(); o.shape_key_add(name='Basis')
pos = {k: [world(o)] for k, o in base.items()}
for k in [k for k in base if 'teeth' in k or 'tongue' in k]: D.objects.remove(base.pop(k)); pos.pop(k)
for i in range(1, n):
    old = set(D.objects)
    with D.libraries.load(f'{HERE}/{who}-{i}.blend') as (a, b): b.objects = list(a.objects)
    new = {o.name.rsplit('.', 1)[0] if o.name.rsplit('.', 1)[-1].isdigit() else o.name: o for o in D.objects if o not in old}
    for k, o in base.items():
        q = new.get(k); 
        if q is None or len(q.data.vertices) != len(o.data.vertices): print('MISMATCH', i, k, q and len(q.data.vertices), len(o.data.vertices)); p = pos[k][-1]
        else:
            loc = q.matrix_basis; p = co(q.data) @ np.array(loc.to_3x3()).T + np.array(loc.translation)
        pos[k].append(p)
        if 'lower' in k or 'waist' in k: continue
        s = o.shape_key_add(name=f'K{i}'); s.data.foreach_set('co', p.ravel().astype(np.float32))
    for q in new.values(): D.objects.remove(q)
for k, o in base.items():
    if '_lower' in k: continue                             # small additive motions measured on the last pose
    p = pos[k][0]; ss = lambda x: np.clip(x, 0, 1) ** 2 * (3 - 2 * np.clip(x, 0, 1)); sleeve = np.zeros(len(p))
    r = np.linalg.norm((p - hd)[:, :2], axis=1); w = ss((p[:, 2] - nk[2]) / max(.02, hd[2] - nk[2] + .02)) * ss((.17 - r) / .04); a = .16; q = p - hd; rot = np.stack([q[:, 0], q[:, 1] * np.cos(a) - q[:, 2] * np.sin(a), q[:, 1] * np.sin(a) + q[:, 2] * np.cos(a)], 1) + hd
    s = o.shape_key_add(name='nod'); s.data.foreach_set('co', (p + (rot - p) * w[:, None]).ravel().astype(np.float32)); a = .22; rot = np.stack([q[:, 0] * np.cos(a) - q[:, 1] * np.sin(a), q[:, 0] * np.sin(a) + q[:, 1] * np.cos(a), q[:, 2]], 1) + hd; s = o.shape_key_add(name='yaw'); s.data.foreach_set('co', (p + (rot - p) * w[:, None]).ravel().astype(np.float32))
    H_ = hd[2]; f = p[:, 2] / H_; b = ss((f - .62) / .14) * ss((1.0 - f) / .1); c = np.array([0, nk[1], 0]); d = (p - c) * np.array([.018, .05, 0]) + np.array([0, 0, .006]); s = o.shape_key_add(name='breath'); s.data.foreach_set('co', (p + d * b[:, None]).ravel().astype(np.float32))
    if o.data.shape_keys:
      for kb in o.data.shape_keys.key_blocks: kb.slider_min = -2; kb.slider_max = 2
bpy.ops.outliner.orphans_purge(do_recursive=True); os.makedirs(f'{HERE}/people', exist_ok=True); bpy.ops.wm.save_as_mainfile(filepath=f'{HERE}/people/{who}.blend', compress=True); print('MERGED', who)
