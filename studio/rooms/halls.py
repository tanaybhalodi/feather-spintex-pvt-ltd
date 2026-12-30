"""The mill hall every room is set in: epoxy floor, windows, beams, lamps, air ducts, switch cabinets and signs along the wall. Built from real.py."""
from real import *; from real import _new, _n, _coords, _ramp, _bump, _world, _mix

def palette():
    """the materials used all over the mill"""
    P = dict(panel=paint('panel', '#cfd6dc', .38), panel2=paint('panel2', '#b9c3cc', .4), blue=paint('hood', '#1c4d9c', .24, .2, .6), dark=paint('dark', '#23272d', .5, .4), rail=metal('rail', '#b7bbc0', .3), chrome=metal('chrome', '#d9dbdd', .12), white=paint('white', '#dfe3e4', .45, .5), rubber=plastic('rubber', '#15171a', .75, .3), red=paint('red', '#b3261e', .35, .15, .4),
        steelbox=paint('steelbox', '#aeb7bd', .42, .3), yellow=paint('yellow', '#e0a80f', .4, .1), paper=plastic('paper', '#eceae2', .6), frame=paint('frame', '#e8ebea', .4, .3), duct=metal('duct', '#a9afb3', .38, (1, 40, 1), .3), beam=paint('beam', '#aab1b3', .5, .1), ceil=paint('ceil', '#c3c8c8', .6, 0), wall=plaster('wall', '#c9ccca'), lower=plaster('dado', '#8f9a9c'))
    return type('P', (), P)

def bend(path, n=40, k=7):
    """a smooth line through corner points"""
    P = np.array(path, float); t = np.linspace(0, len(P) - 1, n); s = np.stack([np.interp(t, range(len(P)), P[:, q]) for q in range(3)], 1); h = k // 2; return np.stack([np.convolve(np.pad(s[:, q], h, mode='edge'), np.ones(k) / k, 'valid') for q in range(3)], 1)

def pipe(path, r, m, seams=0, seg=40):
    """round sheet-metal duct, with a raised seam every `seams` metres"""
    P = np.asarray(path, float); tube('duct', P, r, m, 'x', seg)
    if seams:
        L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))])
        for d in np.arange(.2, L[-1], seams):
            i = min(np.searchsorted(L, d), len(P) - 1); t = P[min(i + 1, len(P) - 1)] - P[max(i - 1, 0)]; o = lathe('seam', [(r, -.012), (r + .012, -.006), (r + .012, .006), (r, .012)], m, 'x', tuple(P[i]), 'z', seg); o.rotation_euler = Vector(t).to_track_quat('Z', 'Y').to_euler()

def hose(path, r, m, pitch=.026, amp=.0032, seg=22, name='hose'):
    """ribbed suction hose along a line in the x-z plane, one smooth skin"""
    P = np.asarray(path, float); L = np.concatenate([[0], np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]); s = np.arange(0, L[-1], pitch / 6); Q = np.stack([np.interp(s, L, P[:, k]) for k in range(3)], 1); n = len(s)
    T = np.gradient(Q, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]; u = np.cross(T, (0., 1., 0.)); u /= np.linalg.norm(u, axis=1)[:, None]; v = np.cross(T, u); a = np.linspace(0, 2 * np.pi, seg, endpoint=False); R = r + amp * np.cos(2 * np.pi * s / pitch)
    V = Q[:, None] + R[:, None, None] * (np.cos(a)[None, :, None] * u[:, None] + np.sin(a)[None, :, None] * v[:, None]); i, j = np.meshgrid(np.arange(n - 1), np.arange(seg), indexing='ij'); k = (j + 1) % seg
    return fast_mesh(name, V.reshape(-1, 3), np.stack([i * seg + j, i * seg + k, (i + 1) * seg + k, (i + 1) * seg + j], -1).reshape(-1, 4), m)

def windows(x, y0, y1, sill, head, hi, m, P, bay=3.4, side=1):
    """a long wall with a band of windows"""
    n = y1 - y0; c = (y0 + y1) / 2; X = x + side * .1; box('sill', (X, c, sill / 2), (.24, n, sill), m, 'x', 0); box('lintel', (X, c, (hi + head) / 2), (.24, n, hi - head), m, 'x', 0); box('dado', (x - side * .02, c, .6), (.02, n, 1.2), P.lower, 'x', 0); box('ledge', (x - side * .05, c, sill + .015), (.16, n, .03), P.frame, 'x', .005)
    y = y0 - 2.
    while y < y1:
        box('pier', (X, y, (sill + head) / 2), (.24, .7, head - sill), m, 'x', 0)
        for i in range(1, 4): box('mull', (X, y + .35 + i * (bay - .7) / 4, (sill + head) / 2), (.07, .06, head - sill), P.frame, 'x', 0)
        for z in (sill + (head - sill) / 3, sill + 2 * (head - sill) / 3): box('bar', (X, y + bay / 2, z), (.06, bay - .7, .05), P.frame, 'x', 0)
        y += bay

def cabinets(x, y, n, P, side=1, w=.8, h=2.05):
    """switch cabinets against the wall at x, facing +side"""
    for i in range(n):
        Y = y + i * (w + .015); q = lambda name, d, c, s, m, b=0: box(name, (x + side * d, c[0], c[1]), s, m, 'x', b); q('cab', .24, (Y, h / 2 + .06), (.46, w, h), P.steelbox, .012); q('cabgap', .475, (Y - w / 2 - .007, h / 2 + .06), (.012, .012, h - .02), P.dark); q('cabfoot', .24, (Y, .04), (.44, w, .08), P.dark); q('cabhandle', .485, (Y + w * .36, 1.15), (.03, .03, .22), P.dark, .006); q('cablabel', .476, (Y, h - .22), (.006, .30, .08), P.paper); q('warnsign', .476, (Y, h - .50), (.006, .14, .13), P.yellow)
        for k in range(3): cyl('pilot', (x + side * .485, Y - .12 + k * .12, h - .36), .018, .02, glow('pl%d' % k, ('#2fdc74', '#ffb021', '#e8372c')[k], (4., .6, .3)[k]), 'x', 'x', 16)

def wall_gear(x, y0, y1, P, side=1, cabs=((8.3, 4), (18.5, 5)), ext=(6.6, 15.6, 26.), notes=((11.95, '#1f63b0'), (12.45, '#2a8a4a'), (17.2, '#1f63b0'), (24.6, '#2a8a4a')), door=13.9):
    """what hangs on a mill wall: cabinets, cable tray, pipes, extinguishers, notices, a door"""
    n, c = y1 - y0, (y0 + y1) / 2
    for y, k in cabs: cabinets(x, y, k, P, side)
    box('cabtray', (x + side * .22, c, 3.05), (.34, n, .06), P.rail, 'x', .005)
    for z, r, m in ((3.42, .055, P.red), (3.60, .035, P.rail), (3.72, .035, P.rail)): tube('pipe', [(x + side * .12, yy, z) for yy in (y0, y1)], r, m, 'x', 20)
    for yy in np.arange(y0 + 1, y1, 2.4): box('clip', (x + side * .08, yy, 3.56), (.12, .05, .46), P.rail, 'x', .004)
    for yy in ext: lathe('ext', [(.0, 0), (.075, 0), (.08, .02), (.08, .42), (.05, .49), (.025, .51), (.025, .55), (0, .55)], P.red, 'x', (x + side * .13, yy, .75), 'z', 40); box('extsign', (x + side * .012, yy, 1.72), (.012, .28, .28), P.red, 'x', 0); box('extsign2', (x + side * .02, yy, 1.74), (.006, .12, .16), P.paper, 'x', 0)
    if door: box('door', (x + side * .02, door, 1.12), (.05, 1.1, 2.24), paint('door', '#3f6f9e', .4, .15), 'x', .01); box('doorf', (x + side * .015, door, 1.15), (.03, 1.26, 2.34), P.frame, 'x', .01)
    for yy, col in notes: box('notice', (x + side * .012, yy, 1.75), (.012, .40, .56), paint('n' + col, col, .4, 0), 'x', 0); box('noticep', (x + side * .02, yy, 1.70), (.006, .32, .38), P.paper, 'x', 0)

def hall(P, half=7.5, y0=-6., y1=34., hi=5.2, win='R', sill=1.5, head=4.1, lamps=(-4.6, 0, 4.6), lamp=9., pitch=3.4, cols=((4.9, 6.8),), lanes=(), gear='L', floor=None, back=True, lampcol='#eef4ff'):
    """floor, walls, ceiling, lamps, columns. win / gear: which side has the windows / the cabinets"""
    n, c = y1 - y0, (y0 + y1) / 2; box('floorslab', (0, c, -.05), (half * 2 + 1, n, .1), floor or floor_mat(), 'x', 0)
    for s, k in ((-1, 'L'), (1, 'R')):
        if k in win: windows(s * half, y0, y1, sill, head, hi, P.wall, P, side=s)
        else: box('wall', (s * (half + .1), c, hi / 2), (.2, n, hi), P.wall, 'x', 0); box('dado', (s * (half - .005), c, .6), (.02, n, 1.2), P.lower, 'x', 0)
        if k in gear: wall_gear(s * half, y0, y1, P, -s)
    if back: box('back', (0, y1 - .1, hi / 2), (half * 2, .2, hi), P.wall, 'x', 0)
    box('ceiling', (0, c, hi + .05), (half * 2 + 1, n, .1), P.ceil, 'x', 0); lm = glow('lamp', lampcol, lamp)
    for y in np.arange(y0 + 1, y1, pitch): box('beam', (0, y, hi - .16), (half * 2, .16, .32), P.beam, 'x', .01)
    for x in np.arange(-half + .5, half, 1.): box('rib', (x, c, hi - .02), (.03, n, .05), P.beam, 'x', 0)
    for x in lamps:
        for y in np.arange(y0 + 2.8, y1 - 2, pitch): box('tray', (x, y, hi - .42), (.16, 1.5, .06), P.white, 'x', .01); box('lamptube', (x, y, hi - .465), (.09, 1.42, .03), lm, 'x', .01)
    for x, step in cols:
        for y in np.arange(y0 + 2, y1, step): box('col', (x, y, hi / 2), (.36, .36, hi), P.white, 'x', .02); box('colbase', (x, y, .55), (.40, .40, 1.1), P.yellow, 'x', .02)
    for x in lanes: box('lane', (x, c, .002), (.09, n, .004), paint('lane', '#d8a81c', .5, 0, 0, .35), 'x', 0)

def lint(area_, n=5000, seed=9, size=(.012, .05), rad=.00022, z=.004, m=None):
    """loose fibres lying about. area_: x0, x1, y0, y1"""
    g = np.random.default_rng(seed); x0, x1, y0, y1 = area_; c = np.stack([g.uniform(x0, x1, n), g.uniform(y0, y1, n), np.full(n, z)], 1); a = g.uniform(0, 6.28, n); L = g.uniform(*size, n); t = np.linspace(-1, 1, 6); cu = g.uniform(-.9, .9, n); w = a[:, None] + cu[:, None] * t
    return hairs('lint', c[:, None] + np.stack([np.cos(w) * t, np.sin(w) * t, .12 * (1 - t ** 2) * np.ones((n, 1))], -1) * L[:, None, None], rad, m or fibre_mat())

def butt(o, half, over=.02):
    """squeeze the ends of a machine section so that neighbours meet in a fine joint instead of overlapping (overlapping faces turn black)"""
    M = np.array(o.matrix_world); v = verts(o); w = v @ M[:3, :3].T + M[:3, 3]; a = np.abs(w[:, 0]); e = a.max(); i = a > half - over
    if e > half: w[i, 0] = np.sign(w[i, 0]) * (half - over + (a[i] - half + over) * (over - .0008) / (e - half + over)); I = np.linalg.inv(M); setverts(o, w @ I[:3, :3].T + I[:3, 3])
    return o

def borrow(name, mats, M=None, skip=(), keep=None, joined=True):
    """take the machine out of one of the first models (blender/<name>.py), give it real materials and bring it to its true size with the matrix M. skip/keep: beginnings of object names, or exact names when they end with a dot"""
    import types
    saved = {k: getattr(kit, k) for k in ('reset', 'room', 'lights', 'finish', 'shot', 'anchor')}; before = set(bpy.data.objects); argv = sys.argv; sys.argv = ['x']
    for k in saved: setattr(kit, k, lambda *a, **q: None)
    try: src = open(os.path.join(HERE, name + '.py')).read(); exec(compile(src, name, 'exec'), {'__name__': 'borrowed', '__file__': os.path.join(HERE, name + '.py')})
    finally:
        for k, v in saved.items(): setattr(kit, k, v)
        sys.argv = argv
    new = [o for o in bpy.data.objects if o not in before]; out = []; named = lambda o, names: any(o.name.split('.')[0] == n[:-1] if n[-1:] == '.' else o.name.startswith(n) for n in names)
    for o in new:
        if o.type != 'MESH' or o.get('role') in ('ghost', 'anchor') or named(o, ('specks', 'pt_') + tuple(skip)) or (keep and not named(o, keep)): bpy.data.objects.remove(o); continue
        out.append(o)
    bpy.context.view_layer.update(); dg = bpy.context.evaluated_depsgraph_get(); groups = {}
    for o in out: groups.setdefault(id(o.data) if not o.modifiers else o.name, []).append(o)
    V, F, U, Mi, slots, off = [], [], [], [], [], 0; parts = []
    for obs in groups.values():
        me = bpy.data.meshes.new_from_object(obs[0].evaluated_get(dg)); me.calc_loop_triangles(); n = len(me.vertices); v = np.empty(n * 3); me.vertices.foreach_get('co', v); v = v.reshape(-1, 3); t = np.empty(len(me.loop_triangles) * 3, np.int32); me.loop_triangles.foreach_get('vertices', t); lp = np.empty(len(t), np.int32); me.loop_triangles.foreach_get('loops', lp); mi = np.empty(len(me.loop_triangles), np.int32); me.loop_triangles.foreach_get('material_index', mi); nr = np.empty(len(me.loops) * 3, np.float32); me.corner_normals.foreach_get('vector', nr); nr = nr.reshape(-1, 3)[lp]
        uv = np.zeros((len(t), 2), np.float32)
        if me.uv_layers: q = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', q); uv = q.reshape(-1, 2)[lp]
        idx = []
        for m in me.materials:
            r = mats.get(m.name.split('.')[0], mats.get('*')); 
            if r not in slots: slots.append(r)
            idx.append(slots.index(r))
        mi = np.array(idx or [0])[mi]
        for o in obs: W = np.array((M or Matrix()) @ o.matrix_world); w = v @ W[:3, :3].T + W[:3, 3]; R = np.linalg.inv(W[:3, :3]).T; k = nr @ R.T; k /= np.linalg.norm(k, axis=1, keepdims=True) + 1e-9; V.append(w); F.append(t + off); U.append(uv); Mi.append(mi); parts.append(k); off += n
        bpy.data.meshes.remove(me)
    for o in out: bpy.data.objects.remove(o)
    V, F, U, Mi, N = np.concatenate(V), np.concatenate(F), np.concatenate(U), np.concatenate(Mi), np.concatenate(parts); me = bpy.data.meshes.new(name); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(F)); me.loops.foreach_set('vertex_index', F.astype(np.int32)); nt = len(F) // 3; me.polygons.add(nt); me.polygons.foreach_set('loop_start', np.arange(0, len(F), 3, dtype=np.int32)); me.polygons.foreach_set('use_smooth', np.ones(nt, bool)); l = me.uv_layers.new(name='UVMap'); l.data.foreach_set('uv', U.ravel())
    for m in slots: me.materials.append(m)
    me.polygons.foreach_set('material_index', Mi.astype(np.int32)); me.update(calc_edges=True); me.normals_split_custom_set(N.tolist()); o = link(bpy.data.objects.new(name, me)); o['layer'] = LAYER[0]; print('BORROWED', name, len(V), 'points', nt, 'triangles', flush=True); return o

def copies(o, places, layer=None):
    """more of the same object: a list of matrices or (x, y, z)"""
    out = []
    for p in places: q = o.copy(); link(q); q.matrix_world = p if isinstance(p, Matrix) else Matrix.Translation(p) @ o.matrix_world; q['layer'] = layer or LAYER[0]; out.append(q)
    return out

def sliver_can(P, x, y, R=.42, h=1.12, band=None, material=None, seed=2, fill=1., hair=0, z0=0., layer=None):
    """a can full of coiled sliver, with its chrome rim and colour band"""
    can_m = worn('can', '#d9cfb9'); sl = material or sliver_mat(col=(.95, .915, .845)); L0 = LAYER[0]; made = [lathe('can', [(R - .02, .05), (R, .05), (R + .004, .35), (R + .002, h - .07), (R - .004, h - .07), (R - .006, .3), (R - .02, .06)], can_m, 'x', (x, y, z0), 'z', 80), lathe('rim', [(R - .006, h - .085), (R + .008, h - .085), (R + .012, h - .07), (R + .012, h - .008), (R + .005, h), (R - .014, h), (R - .018, h - .008), (R - .014, h - .085)], P.chrome, 'x', (x, y, z0), 'z', 96), lathe('foot', [(R - .03, .03), (R + .004, .03), (R + .006, .06), (R + .004, .11), (R - .01, .11)], P.rail, 'x', (x, y, z0), 'z', 64)]
    if band: made.append(lathe('band', [(R + .001, h - .15), (R + .007, h - .148), (R + .007, h - .095), (R + .001, h - .093)], band, 'x', (x, y, z0), 'z', 80))
    k = R / .42; W = coil_path(R - .015, .10 * k, 74, 19, .0195 * k ** .5, .0165 * k ** .5, .055, seed); o = rope('coil', W, .0195 * k ** .5, .0165 * k ** .5, sl, 14, .14, seed); o.location = (x, y, z0 + h - .035 - (1 - fill) * .2); made.append(o)
    if hair: f = fuzz(W[-2600:], .0195, .0165, hair, .036, .16, .00006, seed=seed, spread=.12); f.location = o.location; made.append(f)
    return made
