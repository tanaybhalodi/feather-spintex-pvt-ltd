"""The opening shot: an open cotton boll in the field, low golden sun behind it. Model scale: 1 unit = 5 cm, so the boll is about as wide as 1.2 units."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from real import *; from real import _new, _n, _coords, _ramp, _bump, _world, _mix, _math
start(5, exposure=.72)
wool = cotton_mat(col=(.95, .935, .90), sss=.5, radius=.09); fib = fibre_mat('fibre', (.96, .93, .86))
def bark(name, a, b, scale=9., rough=.8, bump=.6):
    m, nt, p = _new(name, a, rough, Specular_IOR_Level=.25); L = nt.links; n = _n(nt, 'TexNoise', Scale=scale, Detail=8, Roughness=.7, Distortion=.6); L.new(_coords(nt, (1, 1, .25)), n.inputs['Vector']); L.new(_ramp(nt, n.outputs[0], [(.3, a), (.7, b)]), p.inputs['Base Color']); _bump(nt, p, n.outputs[0], bump, .02); return m
def woody(name, dark, mid, light, rough=.85):
    """dry plant tissue with fibres running along it. Needs a uv: x along, y across"""
    m, nt, p = _new(name, mid, rough, Specular_IOR_Level=.2); L = nt.links; c = _n(nt, 'TexCoord'); mp = _n(nt, 'Mapping'); mp.inputs['Scale'].default_value = (2.2, 26, 1); L.new(c.outputs['UV'], mp.inputs[0]); a = _n(nt, 'TexNoise', Scale=2.2, Detail=8, Roughness=.7, Distortion=.35); L.new(mp.outputs[0], a.inputs['Vector']); b = _n(nt, 'TexNoise', Scale=5, Detail=9, Roughness=.7); L.new(_coords(nt), b.inputs['Vector'])
    f = _mix(nt, .5, a.outputs[0], b.outputs[0]); L.new(_ramp(nt, f, [(.34, dark), (.50, mid), (.66, light)]), p.inputs['Base Color']); _bump(nt, p, a.outputs[0], .9, .016); return m
burr = woody('burr', (.050, .024, .012), (.135, .070, .036), (.30, .175, .09)); burr_in = woody('burrin', (.16, .082, .040), (.34, .205, .110), (.55, .39, .24)); stem = bark('stem', (.10, .055, .03), (.27, .17, .095), 12); 
def leaf_mat(name, a, b):
    """a leaf with a middle rib and side veins; light shines through it. Needs a uv: x along, y across (-1..1)"""
    m, nt, p = _new(name, a, .55, Specular_IOR_Level=.35); L = nt.links; n = _n(nt, 'TexNoise', Scale=6, Detail=8, Roughness=.65); L.new(_coords(nt), n.inputs['Vector']); c = _ramp(nt, n.outputs[0], [(.35, a), (.65, b)])
    co = _n(nt, 'TexCoord'); sp = _n(nt, 'SeparateXYZ'); L.new(co.outputs['UV'], sp.inputs[0]); k = _math(nt, 'ABSOLUTE', sp.outputs[1]); q = _math(nt, 'FRACT', _math(nt, 'MULTIPLY', _math(nt, 'SUBTRACT', sp.outputs[0], _math(nt, 'MULTIPLY', k, .22)), 7.)); side = _math(nt, 'ABSOLUTE', _math(nt, 'SUBTRACT', q, .5)); vein = _math(nt, 'MAXIMUM', _ramp(nt, side, [(.0, (1, 1, 1)), (.055, (.35,) * 3), (.12, (0, 0, 0))]), _ramp(nt, k, [(.0, (1, 1, 1)), (.035, (.8,) * 3), (.075, (0, 0, 0))]))
    lite = tuple(min(1, x * 1.5 + .05) for x in b) + (1,); c = _mix(nt, _math(nt, 'MULTIPLY', vein, .55), c, lite); L.new(c, p.inputs['Base Color']); t = _n(nt, 'BsdfTranslucent'); L.new(c, t.inputs[0]); x = _n(nt, 'MixShader'); x.inputs[0].default_value = .45; L.new(p.outputs[0], x.inputs[1]); L.new(t.outputs[0], x.inputs[2]); L.new(x.outputs[0], nt.nodes['Material Output'].inputs[0]); h = _math(nt, 'SUBTRACT', _math(nt, 'MULTIPLY', n.outputs[0], .5), _math(nt, 'MULTIPLY', vein, .5)); _bump(nt, p, h, .6, .02); return m
dry = leaf_mat('dry', (.20, .12, .05), (.42, .29, .12)); green = leaf_mat('green', (.07, .12, .03), (.20, .26, .07))

def boll(loc, rot, scale=1., seed=3, vox=.022, hairn=240000, locks=5, far=False):
    """five locks of cotton spilling out of a dry burr that has split into five pointed claws. The claws stand between the locks"""
    g = np.random.default_rng(seed); M = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(scale, 4); parts = []; turn = g.uniform(0, .5)
    for i in range(locks):       # every lock is a skin of its own, so the creases between them are real
        a = turn + 2 * np.pi * i / locks + g.normal(0, .07); o = np.array([math.cos(a), math.sin(a), 0]); q = np.array([-o[1], o[0], 0]); fat = g.uniform(.88, 1.02); lean = g.uniform(-.04, .06); C, R = [], []
        for t in np.linspace(0, 1, 7): w = .205 * fat * math.sin(math.pi * (.22 + .60 * t)); C.append(o * (.10 + .39 * t + .06 * math.sin(3 * t)) + np.array([0, 0, .02 + .46 * math.sin(.50 + t * 2.0) + lean * t]) + g.normal(0, .012, 3)); R.append([w] * 3)
        for k in range(8):       # the seeds inside push the cotton out in two rows
            t = .12 + .80 * (k // 2) / 3 + g.normal(0, .03); C.append(o * (.12 + .42 * t) + q * (.085 if k % 2 else -.085) * (1.2 - .5 * abs(t - .5)) + np.array([0, 0, .06 + .47 * math.sin(.50 + t * 2.0)]) + g.normal(0, .015, 3)); R.append([g.uniform(.105, .140) * fat] * 3)
        for _ in range(4): t = g.uniform(.3, 1); C.append(o * (.16 + .47 * t) + q * g.normal(0, .12) + np.array([0, 0, .10 + .44 * math.sin(.50 + t * 2.0) + g.normal(0, .05)])); R.append([g.uniform(.045, .085)] * 3)
        w_ = blobs('wool', C, R, wool, vox, 3); v, n = verts(w_), normals(w_); u = seed * 2.7 + i * 5.1
        v = v + n * (.120 * (billow(v, 3.0, u, 2) - .55) + .075 * (billow(v, 7.5, u + 9, 2) - .5) + (.034 * (billow(v, 18., u + 17, 2) - .5) + .012 * (billow(v, 44., u + 23, 1) - .5) if vox < .024 else .03 * (billow(v, 18., u + 17, 1) - .5)))[:, None]; setverts(w_, v); w_.matrix_world = M; parts.append(w_)
        if hairn:
            flow = lambda P, u=u: np.stack([gnoise(P, 3.2, u + 1), gnoise(P, 3.2, u + 2), gnoise(P, 3.2, u + 3)], 1) * 3.
            h = hairn // locks; parts += [fur(w_, int(h * .70), .050, .00040, .35, .9, comb=flow, seed=seed + i, material=fib, pts=6), fur(w_, int(h * .28), .038, .00036, 1.0, 1.4, seed=seed + 20 + i, material=fib, pts=6), fur(w_, int(h * .012), .15, .00034, 1.2, .8, seed=seed + 40 + i, material=fib, pts=10, name='stray')]
    for i in range(locks):       # the burr: woody claws, wide at the foot, running into a sharp curled point
        a = turn + 2 * np.pi * (i + .5) / locks + g.normal(0, .05); nu, nv = 56, 21; t = np.linspace(0, 1, nu)[:, None]; k = np.linspace(-1, 1, nv)[None]; w = .27 * np.sin(np.pi * np.minimum(1, t * .74 + .20)) ** .9 * (1 - t ** 2.6) + .003; rr = .06 + .80 * np.sin(t * 1.35) ** 1.05; z = -.34 + .50 * t ** 1.25 - .34 * t ** 4 * g.uniform(.7, 1.5); an = a + k * w / (rr + .13); z = z + .62 * k ** 2 * w - .05 * np.exp(-(k / .16) ** 2) * np.sin(np.pi * t) + .012 * np.sin(k * 11 + t * 4) * t
        V = np.stack([rr * np.cos(an), rr * np.sin(an), z * np.ones_like(k)], -1).reshape(-1, 3); V = V + gnoise(V, 6, seed + i)[:, None] * .020 + gnoise(V, 17, seed + i + 9)[:, None] * .006; e, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); q = e * nv + j; F = np.stack([q, q + 1, q + nv + 1, q + nv], -1).reshape(-1, 4)
        b = fast_mesh('burr', V, F, burr_in, np.stack(np.broadcast_arrays(t, k), -1).reshape(-1, 2)); b.data.materials.append(burr); m = b.modifiers.new('s', 'SOLIDIFY'); m.thickness = .026; m.offset = -1; m.material_offset = 1; m.material_offset_rim = 1; m = b.modifiers.new('ss', 'SUBSURF'); m.levels = m.render_levels = 1; b.matrix_world = M; parts.append(b)
    c = lathe('cup', [(0, -.44), (.05, -.44), (.055, -.40), (.11, -.37), (.17, -.30), (.16, -.24), (.10, -.18)], burr, 'x', seg=40); c.matrix_world = M; parts.append(c)
    for i in range(3): bract(M, i * 2.094 + .35 + g.normal(0, .12), seed + i * 5)
    for q in parts: q['layer'] = LAYER[0]
    return M @ Vector((0, 0, -.43))

def bract(M, a, seed=1):
    """a dry, papery bract that holds the boll from below, its rim cut into long teeth"""
    g = np.random.default_rng(seed); nu, nv = 60, 61; t = np.linspace(0, 1, nu)[:, None]; k = np.linspace(-1, 1, nv)[None]; tooth = .62 + .38 * np.abs(np.cos(k * math.pi * 3.5)) ** .7 * (1 - .35 * np.abs(k)); T = t * (1 - (1 - tooth) * t ** 1.5); open_ = g.uniform(.75, 1.15); rr = .05 + .62 * T * open_ + .10 * np.sin(T * 3); z = -.42 + .52 * T ** 1.6 / open_ - .16 * T ** 4 * g.uniform(.2, 1.6); an = a + k * .98 * np.sin(np.minimum(1, T * 1.4 + .25) * 1.5) * (1 - .25 * T); z = z + .05 * k ** 2 + .018 * np.sin(k * 14 + t * 3) * T
    V = np.stack([rr * np.cos(an), rr * np.sin(an), z * np.ones_like(an)], -1).reshape(-1, 3); V = V + np.stack([gnoise(V, 4, seed), gnoise(V, 4, seed + 3), gnoise(V, 4, seed + 6)], 1) * .045; i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); q = i * nv + j; F = np.stack([q, q + 1, q + nv + 1, q + nv], -1).reshape(-1, 4); o = fast_mesh('bract', V, F, dry, np.stack(np.broadcast_arrays(t, k), -1).reshape(-1, 2)); m = o.modifiers.new('s', 'SOLIDIFY'); m.thickness = .008; o.matrix_world = M; o['layer'] = LAYER[0]; return o

def leaf(loc, rot, s, m, seed=1, cut=0):
    """a curled leaf, base at loc, lying along its own +x"""
    g = np.random.default_rng(seed); nu, nv = 46, 25; t = np.linspace(0, 1, nu)[:, None]; k = np.linspace(-1, 1, nv)[None]; w = .46 * np.sin(np.pi * t ** .72) ** .9 * (1 + (.20 * np.abs(np.sin(t * cut)) if cut else .28 * np.abs(np.sin(t * 5.2)) ** 2)) + .004; x = t * 1.15; y = k * w; z = .34 * np.abs(k) ** 1.4 * w + .16 * np.sin(t * 2.7) - .5 * t ** 2 * g.uniform(.3, 1.2) + .035 * np.sin(t * 15 + np.abs(k) * 6) * np.abs(k); V = np.stack([x * np.ones_like(k), y, z * np.ones_like(k)], -1).reshape(-1, 3); V = V + np.stack([gnoise(V, 3, seed), gnoise(V, 3, seed + 4), gnoise(V, 3, seed + 8)], 1) * .06
    i, j = np.meshgrid(np.arange(nu - 1), np.arange(nv - 1), indexing='ij'); q = i * nv + j; F = np.stack([q, q + 1, q + nv + 1, q + nv], -1).reshape(-1, 4); o = fast_mesh('leaf', V, F, m, np.stack(np.broadcast_arrays(t, k), -1).reshape(-1, 2)); b = o.modifiers.new('s', 'SOLIDIFY'); b.thickness = .006; o.matrix_world = Matrix.Translation(loc) @ Euler(rot).to_matrix().to_4x4() @ Matrix.Scale(s, 4); o['layer'] = LAYER[0]; return o

def twig(pts, r0, r1, seed=1):
    from mathutils.geometry import interpolate_bezier
    P = [Vector(p) for p in pts]; out = []
    for i in range(len(P) - 1): a, b, c, d = P[max(0, i - 1)], P[i], P[i + 1], P[min(len(P) - 1, i + 2)]; out += interpolate_bezier(b, b + (c - a) / 6, c - (d - b) / 6, c, 24)[:-1 if i < len(P) - 2 else None]
    q = np.array(out); n = len(q); q = q + np.stack([gnoise(q, 2.2, seed), gnoise(q, 2.2, seed + 2), gnoise(q, 2.2, seed + 4)], 1) * .03; r = np.linspace(r0, r1, n) * (1 + .12 * gnoise(q, 9, seed) + .35 * np.exp(-((np.arange(n) % 23 - 11) / 2.2) ** 2)); o = tube('twig', q, list(r), stem, 'x', 20); o['layer'] = LAYER[0]; return o

# ---------------------------------------------------------------- the boll we look at
HD = 'test' not in sys.argv or 'hd' in sys.argv; q_ = 1 if HD else 1.5
on('fg')
b = boll((.03, 0, -.04), (math.radians(24), math.radians(-9), math.radians(20)), 1.0, 3, .0105 * q_, 260000 if HD else 90000)
twig([b, (.06, .10, -.80), (.16, .30, -1.5), (.30, .52, -2.7), (.34, .66, -9)], .042, .085, 2); leaf((.13, .24, -1.25), (.5, .15, 2.9), .80, dry, 12); leaf((.24, .42, -2.1), (-.3, .1, .4), 1.05, green, 21)
# ---------------------------------------------------------------- its neighbours
on('mid')
b = boll((-1.28, 1.9, -.92), (math.radians(20), math.radians(-18), math.radians(-30)), .95, 11, .020 * q_, 110000 if HD else 50000); twig([b, (-1.15, 2.0, -1.9), (-.7, 2.2, -3.0), (-.1, 2.3, -9)], .035, .07, 5)
b = boll((1.62, 2.7, .58), (math.radians(16), math.radians(16), math.radians(25)), .98, 23, .020 * q_, 110000 if HD else 50000); twig([b, (1.60, 2.75, -.6), (1.4, 2.7, -2.2), (1.1, 2.6, -9)], .036, .08, 7); leaf((1.55, 2.7, -.9), (.2, .1, 2.4), 1.1, green, 31); leaf((-.85, 2.15, -2.3), (.3, -.2, 3.4), 1.0, dry, 33); leaf((1.45, 2.7, -1.7), (.2, .3, .3), 1.1, dry, 37); leaf((-1.0, 2.1, -1.75), (.1, .3, .6), .9, green, 39)
# ---------------------------------------------------------------- the field: a thick canopy of leaves and open bolls in rows, down to the horizon
on('bg')
g = np.random.default_rng(4); soil = paint('soil', '#7a5a3d', .95, 0, 0, .4); box('ground', (0, 260, -7.6), (900, 560, .1), soil, 'x', 0); on('off')
green2 = leaf_mat('green2', (.045, .085, .022), (.15, .20, .055))
def clump(i):                # the top of one plant: a few open bolls between leaves, joined into one object that is placed many times
    g = np.random.default_rng(100 + i); made = []
    for k in range(4): o = blobs('puff', g.normal(0, .30, (11, 3)) * [1, 1, .8], g.uniform(.24, .40, 11), wool, .05, 2, 2); v_ = verts(o); setverts(o, v_ + normals(o) * (.17 * (billow(v_, 2.6, i * 9 + k, 3) - .45))[:, None]); s_ = g.uniform(.62, 1.); o.scale = (s_, s_, s_ * .9); o.location = (g.normal(0, .95), g.normal(0, .5), -abs(g.normal(0, 1.5))); made.append(o)
    for k in range(11): s_ = g.uniform(1.5, 2.9); made.append(leaf((g.normal(0, 1.25), g.normal(0, .6), -.35 - abs(g.normal(0, 1.9))), (g.normal(0, .7), g.normal(0, .7), g.uniform(0, 6.28)), s_, (green, dry, green2, green2, green)[g.integers(5)], int(g.integers(900))))
    bpy.context.view_layer.update(); kit._apply(made); kit._select(made); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = 'clump%d' % i; return o
stock = [clump(i) for i in range(7)]
for o in stock: o.hide_render = True; o['layer'] = 'off'
for row in range(-22, 23):
    x0 = row * 4.6 + .9
    for y in np.concatenate([np.arange(9.5, 40, 1.4), np.arange(40, 100, 2.8), np.arange(100, 240, 7.)]):
        if abs(x0) > 6 + y * .75: continue
        s_ = g.uniform(.9, 1.12) * (1 if y < 40 else 1.35 if y < 100 else 2.2); o = stock[g.integers(7)].copy(); link(o); o['layer'] = 'bg'; o.hide_render = False; o.matrix_world = Matrix.Translation((x0 + g.normal(0, .25), y + g.normal(0, .3), -1.55 + .35 * math.sin(row * 1.7 + y * .21) + .45 * min(1, y / 60))) @ Matrix.Rotation(g.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(s_, 4)
W_ = 1.7 if 'wide' in sys.argv else 1.
for i in range(int(46 * W_)):          # smaller tops between the plants, so that no bare ground shows under the boll
    y = g.uniform(4.6, 9.5); x = g.uniform(-1, 1) * (1.2 + y * .62) * W_; z = -2.2 - (9.5 - y) * .42 - g.uniform(0, 1.1); o = stock[g.integers(7)].copy(); link(o); o['layer'] = 'bg'; o.hide_render = False; o.matrix_world = Matrix.Translation((x, y, z)) @ Matrix.Rotation(g.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(g.uniform(.42, .58), 4)
for i in range(int(26 * W_)):
    y = g.uniform(3.4, 6.0); x = g.uniform(-1, 1) * (1.0 + y * .55) * W_; o = stock[g.integers(7)].copy(); link(o); o['layer'] = 'bg'; o.hide_render = False; o.matrix_world = Matrix.Translation((x, y, -4.4 - g.uniform(0, 2.2))) @ Matrix.Rotation(g.uniform(0, 6.28), 4, 'Z') @ Matrix.Scale(g.uniform(.40, .55), 4)
on('bg'); trees = paint('trees', '#39401f', .95, 0)
for i in range(90): a_ = g.uniform(-.95, .95); r_ = g.uniform(300, 420); bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=3, radius=1, location=(r_ * math.sin(a_), r_ * math.cos(a_), 0)); o = bpy.context.object; o.scale = (g.uniform(9, 26), 9, g.uniform(6, 17)); o.data.materials.append(trees)
tag()
# ---------------------------------------------------------------- golden hour: the sun stands low behind the boll on the right, soft open sky from the front
EL, AZ = 10.5, 163; d_ = sun(17., EL, AZ, '#ffad5c', 1.4)
w = bpy.context.scene.world; w.use_nodes = True; nt = w.node_tree; bgn = nt.nodes['Background']; co = _n(nt, 'TexCoord'); sp = _n(nt, 'SeparateXYZ'); L = nt.links; L.new(co.outputs['Generated'], sp.inputs[0]); sky = _ramp(nt, sp.outputs[2], [(.0, (1.0, .37, .09)), (.045, (1.0, .47, .15)), (.14, (.80, .53, .36)), (.30, (.42, .46, .58)), (.6, (.18, .31, .58))])
dt = _n(nt, 'VectorMath'); dt.operation = 'DOT_PRODUCT'; L.new(co.outputs['Generated'], dt.inputs[0]); dt.inputs[1].default_value = tuple(d_); glow_ = _ramp(nt, dt.outputs['Value'], [(.72, (0, 0, 0)), (.90, (.26, .11, .03)), (.975, (1.1, .50, .16)), (.996, (4., 2.1, .8)), (.9994, (26., 19., 11.))]); ad = _n(nt, 'MixRGB'); ad.blend_type = 'ADD'; ad.inputs[0].default_value = 1; L.new(sky, ad.inputs[1]); L.new(glow_, ad.inputs[2]); L.new(ad.outputs[0], bgn.inputs[0]); bgn.inputs[1].default_value = .85
area(420, (-5.0, -3.2, 4.6), (0, 0, 0), 2.4, 2.4, '#e2ebff', 'sky'); area(70, (2.8, -4.2, -1.6), (0, 0, 0), 3, 2, '#ffd2a6', 'bounce')
c = bpy.context.scene.cycles; c.diffuse_bounces = 3; c.max_bounces = 7; c.transmission_bounces = 4
roll_film('boll', {'tall': ((0, -2.35, .10), (.0, 0, -.42)), 'wide': ((-.55, -2.5, .12), (-.60, 0, -.05))}, blur={'bg': (2.6, .12), 'mid': (2.6, .6)})
