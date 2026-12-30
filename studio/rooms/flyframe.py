"""A speed frame (simplex) at true size: two rows of flyers turning round soft roving bobbins, slivers coming over from the cans behind."""
from halls import *; from real import _new, _n, _coords, _ramp, _bump, _world, _mix, _math
from detail import *
K = .5; DZ = .30; PIT = .47 * K; LEN = 9 * PIT          # first model -> metres, its height above the floor, distance between flyers, length of one section
ROV = {'m': (.52, .165, .068), 'w': (.95, .925, .87)}

def rov_mat(lot): return yarn_mat('rove_' + lot, ROV[lot], 88, 0, .0042, .10 if lot == 'm' else 0, 1., .3)

def section(P, lot, tubecol):
    """nine flyers in front and eight behind, front towards -y"""
    gun = metal('gun', '#6d7278', .3); alu = metal('alu', '#dadde0', .20, (1, 1, 30), .35); rov = rov_mat(lot); m = dict(paint=P.panel, slate=metal('arm', '#a9b0b6', .32), accent=tubecol, char=P.dark, alu=alu, roving=rov, yarn=rov, steel=P.chrome, darksteel=gun, **{'*': P.rail})
    return butt(borrow('rove', m, Matrix.Translation((0, 0, DZ)) @ Matrix.Scale(K, 4), skip=('frame', 'belt', 'pulley', 'hub', 'shaft', 'wheel', 'flange', 'fork', 'can', 'fill', 'lift', 'base')), LEN / 2)

def extras(P, lot, seed=1):
    """slivers behind, covers and hood; then the rovings from the rollers to the front flyers and to the back flyers. They need layers of their own: they would bend whatever stands behind them, and each other where they cross"""
    g = np.random.default_rng(seed); keep = set(bpy.data.objects); H = LEN / 2; col = ROV[lot]; st = sliver_mat('strand_' + lot, col, 9., 60., .1); sl = sliver_mat('feed_' + lot, col if lot == 'm' else (.95, .915, .845)); F0 = np.array((-.34, 2.44)) * K + [0, DZ]
    for j in range(-8, 9):
        x = j * PIT / 2; front = j % 2 == 0; yf = (-1.25 if front else -.85) * K; top = (.763 + 1.05) * K + DZ; nip = (x, F0[0] - .004, F0[1]); t = np.linspace(.02, 1, 26); Q = np.stack([np.full(26, x), nip[1] + (yf - nip[1]) * t, nip[2] + (top - nip[2]) * t - .012 * np.sin(np.pi * t)], 1); rope('strandfront' if front else 'strandback', Q, .0034, .0028, st, 10, .22, seed * 50 + j)
        rope('feed', bend([(x, 1.9 + (.5 if front else 0), 1.0), (x, 1.75 + (.5 if front else 0), 1.95), (x, 1.3, 2.05), (x, .62, 2.0), (x, .30, 3.09 * K + DZ), (x, .14, 2.86 * K + DZ)], 60, 7), .0125, .0105, sl, 10, .16, seed * 90 + j)
    B = lambda n, c, s, m, b=.006: box(n, c, s, m, 'x', b); L = LEN
    B('skirt', (0, -.50, .24), (L, .56, .42), P.panel, .008); B('skirtline', (0, -.783, .37), (L, .004, .045), P.blue, 0); B('kick', (0, -.52, .02), (L, .52, .05), P.dark, 0); B('backwall', (0, -.06, .75), (L, .05, .95), P.panel2, .006); B('backtop', (0, -.03, 1.30), (L, .10, .20), P.dark, .01)
    B('hood', (0, .10, 1.99), (L, .34, .05), P.panel, .012); B('hoodline', (0, -.071, 1.99), (L, .004, .03), P.blue, 0)
    for s in (-.5, .5): cyl('creelbar', (0, 1.30 + s * 1.1, 2.03), .022, L, P.rail, 'x', 'x', 24, .001)
    for i in range(3): B('joint', (-H + i * L / 3, -.7815, .24), (.004, .006, .40), P.dark, 0)
    sheet('warn', (-H + L / 6, -.7812, .245), .20, .0833, warning(seed % 2)); sheet('plate', (-H + L / 2, -.7812, .235), .15, .09, typeplate()); screws([(-H + i * L / 3 + q, -.781, z) for i in range(3) for q in (.03, L / 3 - .03) for z in (.08, .42)], (0, -1, 0), .007, P.rail); sheet('no', (-H + L / 2, -.7855, .37), .10, .040, painted('%02d' % (4 if lot == 'm' else 5), (246, 247, 248), (28, 77, 156), 110, 44, 38, 'fly' + lot))
    B('postb', (H, -.10, 1.22), (.07, .10, .80), P.panel2, .012); B('creelpost', (H, 1.85, 1.0), (.05, .05, 2.05), P.panel2, .005); B('creelpost2', (H, .75, 1.0), (.05, .05, 2.05), P.panel2, .005)
    new = [o for o in bpy.data.objects if o not in keep]; bpy.context.view_layer.update(); kit._apply(new); of = lambda n: [o for o in new if o.name.split('.')[0] == n]; front, back = of('strandfront'), of('strandback'); out = []
    for name, part in (('extras', [o for o in new if o not in front + back]), ('front', front), ('back', back)): kit._select(part); bpy.ops.object.join(); o = bpy.context.view_layer.objects.active; o.name = name; out.append(o)
    return out

def soft_bobbin(lot, places, side, x, n=90000, seed=1):
    """a skin of loose fibres for the bobbins next to the lens. places: positions along the frame"""
    m = fibre_mat('rovfibre_' + lot, (.62, .24, .12) if lot == 'm' else (.97, .945, .89)); prof = [(r * K * .992, z * K) for r, z in ((.098, -.329), (.140, -.286), (.149, -.270), (.151, -.250), (.151, -.100), (.156, -.088), (.166, -.080), (.168, -.070), (.168, .240), (.166, .256), (.158, .272), (.104, .322))]
    for i, y in enumerate(places): o = lathe('skin', prof, rov_mat(lot), 'x', (x + side * 1.25 * K, y, 1.05 * K + DZ), 'z', 64, 60); bpy.context.view_layer.update(); fur(o, n if i < 3 else n // 2, .022, .00005, .28, .7, seed=seed + i, material=m, pts=7)

def frame(parts, x, ys, side, layer, also=''):
    """sections of one frame standing along +y. side +1: the flyers face +x"""
    out = []
    for y in ys:
        W = Matrix.Translation((x, y, 0)) @ Matrix.Rotation(math.pi / 2 * side, 4, 'Z')
        for p in parts: q = p.copy(); link(q); q.matrix_world = W @ Matrix.Translation((0, 0, 60)) @ p.matrix_world; q['layer'] = layer; q['also'] = also if y == ys[-1] else ''; q.hide_render = False; out.append(q)
    return out

def park(parts):
    for o in parts: o.location.z -= 60; o.hide_render = True
    bpy.context.view_layer.update()
