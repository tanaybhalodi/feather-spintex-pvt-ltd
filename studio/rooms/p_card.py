"""CARDING: the web of fibres leaves the doffer, thin as a veil, and closes into one sliver that is coiled into a can."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from halls import *; from real import _new, _n, _coords, _ramp, _bump, _world, _mix, _math
from detail import *
start(7, exposure=.34); P = palette(); sl = sliver_mat(col=(.95, .915, .845)); fib = fibre_mat('webfibre', (.97, .95, .90)); can_m = worn('can', '#d9cfb9'); band_b = plastic('bandb', '#1f4fa3', .4); band_r = plastic('bandr', '#b5262b', .4); brass = metal('brass', '#c79a4b', .22)
wire = metal('wire', '#8f959b', .34, (1, 1, 420), .5); clear = glass('clear', '#e4eef0', .09); cloth = cotton_mat('lap', (.95, .93, .88), .4, .02)
on('bg'); hall(P, 8.5, -5, 40, 5.6, 'R', sill=1.4, head=4.5, lamps=(-4.6, .0, 4.6), lamp=8., cols=((5.9, 6.8),), lanes=(-2.0, 3.6), gear='L')
pipe([(-2.9, y, 4.6) for y in np.linspace(-4, 38, 60)], .44, P.duct, 1.2); box('tray', (3.0, 17, 4.2), (.35, 44, .06), P.rail, 'x', .005)

def sheetmetal(name, prof, x0, x1, m, t=.004):
    """bent sheet: profile [(y,z)...] pulled along x"""
    p = np.array(prof, float); d = np.gradient(p, axis=0); n = np.stack([-d[:, 1], d[:, 0]], 1); n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-9; q = np.concatenate([p, (p - n * t)[::-1]]); return extrude(name, [tuple(v) for v in q], x0, x1, m, 'x', .001, plane='yz')

def coil_can(x, y, R=.42, h=1.12, band=band_b, mat_=sl, seed=2, fill=1., hair=0):
    made = [lathe('can', [(R - .02, .05), (R, .05), (R + .004, .35), (R + .002, h - .07), (R - .004, h - .07), (R - .006, .3), (R - .02, .06)], can_m, 'x', (x, y, 0), 'z', 80), lathe('rim', [(R - .006, h - .085), (R + .008, h - .085), (R + .012, h - .07), (R + .012, h - .008), (R + .005, h), (R - .014, h), (R - .018, h - .008), (R - .014, h - .085)], P.chrome, 'x', (x, y, 0), 'z', 96), lathe('band', [(R + .001, h - .15), (R + .007, h - .148), (R + .007, h - .095), (R + .001, h - .093)], band, 'x', (x, y, 0), 'z', 80), lathe('foot', [(R - .03, .03), (R + .004, .03), (R + .006, .06), (R + .004, .11), (R - .01, .11)], P.rail, 'x', (x, y, 0), 'z', 64)]
    W = coil_path(R - .015, .10, 74, 19, .0195, .0165, .055, seed); o = rope('coil', W, .0195, .0165, mat_, 14, .14, seed); o.location = (x, y, h - .035 - (1 - fill) * .2); made.append(o)
    if hair: f = fuzz(W[-2600:], .0195, .0165, hair, .036, .16, .00006, seed=seed, spread=.12); f.location = o.location; made.append(f)
    return made, W

def web(x0, ya, za, yb, zb, half=.56, n=50000, seed=1):
    """the veil: a sheet of fibres, cloudy and thin enough to look through, that narrows from the full width into the trumpet"""
    g = np.random.default_rng(seed)
    def at(s, t):
        w = half * (1 - t) ** 1.12 + .012 + .02 * np.sin(np.pi * t) ** 2; x = x0 + s * w; y = ya + (yb - ya) * t; q = (1 - t) * t; z = za + (zb - za) * t ** 1.05 - .035 * np.sin(np.pi * np.clip(t, 0, 1)) * (1 - s ** 2) + .012 * np.sin(s * 10 + t * 4) * q * 4 + .03 * q * np.cos(s * 3) + .010 * np.sin(s * 23 + 1.7) * q * 2.4 * t; return np.stack([x, y, z], -1)
    # loose fibres on it, most of them along its edges
    e = g.random(n) < .12; s = np.where(e, np.sign(g.uniform(-1, 1, n)) * (1.02 - np.abs(g.normal(0, .06, n))), g.uniform(-1, 1, n)); t = g.uniform(0, 1, n) ** 1.05; a = g.normal(0, .55, n); L = g.uniform(.012, .040, n) / 2; k = np.linspace(-1, 1, 6); cu = g.uniform(-1.1, 1.1, n); w = a[:, None] + cu[:, None] * k; wide = half * (1 - t) ** 1.12 + .06
    S = s[:, None] + np.sin(w) * k * (L / wide)[:, None]; T = t[:, None] + np.cos(w) * k * (L / (abs(ya - yb) * 1.25))[:, None]; C = at(S, np.clip(T, -.02, 1.03)); C[..., 2] += g.normal(.0008, .0020, (n, 1)); hairs('web', C, np.where(g.random(n) < .12, .00020, .00010)[:, None] * np.ones((1, 6)), fib)
    m = bpy.data.materials.get('veil')
    if not m:
        m = bpy.data.materials.new('veil'); m.use_nodes = True; nt = m.node_tree; nt.nodes.remove(nt.nodes['Principled BSDF']); uv = lambda *k: _coords(nt, k, 'UV')
        cloud = _n(nt, 'TexNoise', Scale=1., Detail=3, Roughness=.55, Distortion=.6); nt.links.new(uv(5.5, 4.2, 1), cloud.inputs['Vector']); streak = _n(nt, 'TexNoise', Scale=1., Detail=4, Roughness=.62, Distortion=.35); nt.links.new(uv(95, 3.4, 1), streak.inputs['Vector']); fine = _n(nt, 'TexNoise', Scale=1., Detail=2, Roughness=.6, Distortion=.8); nt.links.new(uv(210, 42, 1), fine.inputs['Vector'])
        c_, s_, f_ = [_ramp(nt, q.outputs[0], [(.28, (0,) * 3), (.72, (1,) * 3)]) for q in (cloud, streak, fine)]; sep = _n(nt, 'SeparateXYZ'); nt.links.new(uv(1, 1, 1), sep.inputs[0]); close = _ramp(nt, sep.outputs[1], [(.45, (0,) * 3), (.92, (1,) * 3)])
        o_ = _math(nt, 'ADD', _math(nt, 'MULTIPLY', c_, .36), _math(nt, 'MULTIPLY', s_, .20)); o_ = _math(nt, 'ADD', o_, _math(nt, 'MULTIPLY', f_, .07)); o_ = _math(nt, 'ADD', _math(nt, 'ADD', o_, .47), _math(nt, 'MULTIPLY', close, .30)); o_ = _math(nt, 'MINIMUM', o_, .985)       # how much of the light it stops
        tr = _n(nt, 'BsdfTransparent'); d = _n(nt, 'BsdfDiffuse', Color=(.97, .95, .91, 1)); tl = _n(nt, 'BsdfTranslucent', Color=(.97, .95, .91, 1)); bump = _n(nt, 'Bump', Strength=.45, Distance=.0022); nt.links.new(_math(nt, 'ADD', s_, _math(nt, 'MULTIPLY', c_, 1.5)), bump.inputs['Height']); [nt.links.new(bump.outputs[0], q.inputs['Normal']) for q in (d, tl)]
        a_ = _n(nt, 'MixShader'); a_.inputs[0].default_value = .5; nt.links.new(d.outputs[0], a_.inputs[1]); nt.links.new(tl.outputs[0], a_.inputs[2]); b_ = _n(nt, 'MixShader'); nt.links.new(o_, b_.inputs[0]); nt.links.new(tr.outputs[0], b_.inputs[1]); nt.links.new(a_.outputs[0], b_.inputs[2]); nt.links.new(b_.outputs[0], nt.nodes['Material Output'].inputs[0])
    A, B = np.meshgrid(np.linspace(-1, 1, 150), np.linspace(0, 1, 90), indexing='ij'); V = at(A.ravel(), B.ravel()); i, j = np.meshgrid(np.arange(149), np.arange(89), indexing='ij'); q = (i * 90 + j).ravel(); fast_mesh('veil', V, np.stack([q, q + 1, q + 91, q + 90], 1), m, uv=np.stack([A.ravel() * .5 + .5, B.ravel()], 1))

def card(x0, y0, real=True, screen=True):
    """delivery end of a card, 1.6 m wide, looking at it from the front"""
    B = lambda n, c, s, m, b=.012, **k: box(n, (x0 + c[0], y0 + c[1], c[2]), s, m, 'x', b, **k); X0, X1 = x0 - .60, x0 + .60
    B('base', (0, 1.55, .20), (1.62, 3.5, .40), P.dark, .02); B('basefront', (0, -.215, .23), (1.60, .03, .30), P.panel2, .006)
    # side frames with the big openings of a card
    prof = [(-.36, .30), (-.36, .92), (-.22, 1.30), (.18, 1.62), (.55, 2.02), (1.0, 2.24), (1.75, 2.24), (2.25, 2.0), (2.75, 1.65), (3.2, 1.55), (3.2, .30)]
    for sx in (-1, 1): a, b = sorted((x0 + sx * .66, x0 + sx * .78)); f = extrude('side', prof, a, b, P.panel, 'x', .014, plane='yz'); f.location.y += y0; B('sidecap', (sx * .72, 1.4, 2.255), (.13, .85, .03), P.blue, .008)
    # doffer, main cylinder, revolving flats
    cyl('doffer', (x0, y0 + .22, .98), .345, 1.18, wire, 'x', 'x', 128, .004); cyl('cylinder', (x0, y0 + 1.22, 1.06), .645, 1.18, wire, 'x', 'x', 160, .004)
    for a in np.radians(np.arange(24, 158, 3.6)): q = box('flat', (x0, y0 + 1.22 + .70 * math.cos(a), 1.06 + .70 * math.sin(a)), (1.20, .034, .038), P.steelbox, 'x', .004); q.rotation_euler = (a - math.pi / 2, 0, 0)
    for a in np.radians(np.arange(20, 162, 3.6)): q = box('flat2', (x0, y0 + 1.22 + .86 * math.cos(a), 1.06 + .86 * math.sin(a)), (1.20, .034, .030), P.rail, 'x', .004); q.rotation_euler = (a - math.pi / 2, 0, 0)
    for sx in (-1, 1): cyl('hub', (x0 + sx * .80, y0 + 1.22, 1.06), .16, .05, P.chrome, 'x', 'x', 40); cyl('hub2', (x0 + sx * .80, y0 + .22, .98), .10, .05, P.chrome, 'x', 'x', 36)
    # covers: curved sheet over the doffer, clear guard with a blue frame, blue hood
    c0 = [(y0 + .22 + .375 * math.cos(a), .98 + .375 * math.sin(a)) for a in np.radians(np.linspace(58, 128, 22))]; sheetmetal('cover', [(a, b) for a, b in c0], X0, X1, P.panel2)
    B('beam1', (0, -.12, 1.33), (1.26, .07, .07), P.blue, .012); B('beam2', (0, .50, 1.86), (1.26, .06, .06), P.blue, .012); g_ = B('guard', (0, .19, 1.60), (1.20, .012, .80), clear, 0); g_.rotation_euler = (math.radians(-49.5), 0, 0); B('hood', (0, 1.35, 2.42), (1.50, 1.15, .28), P.blue, .05); B('hoodtop', (0, 1.35, 2.58), (1.2, .8, .06), P.panel, .02); real and sheet('sign', (x0 - .44, y0 + .7738, 2.42), .46, .12, painted('CARD 04', (24, 44, 84), (238, 238, 232), 420, 110, 68)); area(34 if real else 12, (x0, y0 + .30, 1.86), (x0, y0 + 1.1, 1.62), 1.1, .16, '#fff6e6', 'inside')
    pipe(bend([(x0 + .2, y0 + 1.4, 2.6), (x0 + .2, y0 + 1.4, 3.3), (x0 - .4, y0 + 1.5, 4.0), (x0 - 1.6, y0 + 1.7, 4.5), (x0 - 3.2, y0 + 1.9, 4.6)], 46, 9), .16, P.duct, .5)
    # take-off roller, crush rolls, table, trumpet, calender rolls
    cyl('takeoff', (x0, y0 - .175, 1.02), .052, 1.16, P.chrome, 'x', 'x', 48); cyl('crush1', (x0, y0 - .285, .985), .042, 1.16, P.chrome, 'x', 'x', 48); cyl('crush2', (x0, y0 - .285, 1.075), .042, 1.16, P.chrome, 'x', 'x', 48)
    for sx in (-1, 1): B('bearing', (sx * .60, -.26, 1.02), (.05, .20, .22), P.dark, .01)
    B('table', (0, -.80, .42), (1.36, 1.02, .05), P.panel2, .015); B('tablefront', (0, -1.30, .31), (1.36, .03, .26), P.panel, .01); B('stripe', (0, -1.317, .37), (1.30, .004, .05), P.blue, 0); real and trim(x0, y0); real and on('c1'); B('post', (0, -1.09, .55), (.16, .14, .24), P.steelbox, .010); B('postcap', (0, -1.09, .68), (.20, .18, .03), P.panel2, .006); B('postfoot', (0, -1.09, .452), (.24, .22, .014), P.steelbox, .004); B('postdoor', (0, -1.1615, .562), (.115, .006, .165), P.panel2, .002)
    if real: screws([(x0 + i * .046, y0 - 1.165, .562 + j * .070) for i in (-1, 1) for j in (-1, 1)], (0, -1, 0), .0055, P.rail); screws([(x0 + i * .103, y0 - 1.09 + j * .093, .4592) for i in (-1, 1) for j in (-1, 1)], (0, 0, 1), .0075, P.rail)
    lathe('trumpet', [(.052, 0), (.055, .004), (.045, .03), (.022, .055), (.012, .075), (.008, .075), (.018, .05), (.040, .026), (.048, .004), (.052, 0)], brass, 'x', (x0, y0 - .955, .795), 'y', 48).rotation_euler = (math.pi / 2, 0, 0)
    for z in (.735, .855): cyl('calender', (x0, y0 - 1.09, z), .058, .06, P.chrome, 'x', 'x', 48)
    if real: on('c3'); web(x0, y0 - .33, 1.03, y0 - .975, .795)
    else: V = [(x0 - .56, y0 - .33, 1.03), (x0 + .56, y0 - .33, 1.03), (x0 + .02, y0 - .97, .80), (x0 - .02, y0 - .97, .80)]; mesh('veil2', V, [(0, 1, 2, 3)], cloth, 'x')
    if real: on('mid')
    # switch panel on the right
    B('cab', (1.22, .55, 1.0), (.50, .62, 2.0), P.panel, .02); B('cabgap', (1.22, .235, 1.0), (.46, .012, .006), P.dark, 0); B('screenbox', (1.22, .215, 1.48), (.36, .05, .28), P.dark, .012)
    if screen: sheet('screen', (x0 + 1.22, y0 + .1885, 1.48), .31, .22, hmi()); B('handle', (1.41, .222, .98), (.022, .034, .17), P.dark, .006); B('lock', (1.41, .232, .84), (.03, .012, .05), P.chrome, .004)
    for i, (c_, e_) in enumerate((('#2bd06b', 3.), ('#e23a2e', .4), ('#f2b01e', .4))): cyl('btn', (x0 + 1.12 + i * .08, y0 + .232, 1.22), .020, .03, glow('btn' + c_, c_, e_), 'x', 'y', 20)
    real and (sheet('plate', (x0 + 1.22, y0 + .2392, 1.80), .20, .12, typeplate()), sheet('volt', (x0 + 1.12, y0 + .2392, .78), .19, .079, warning(2)), screws([(x0 + 1.22 + i * .215, y0 + .24, z) for i in (-1, 1) for z in (.10, 1.92)], (0, -1, 0), .008, P.rail))

def trim(x0, y0):
    """screws, panel joints, warning labels and loose fibres on the machine in front"""
    for sx in (-1, 1):
        X = x0 + sx * .72; sheet('warn', (X, y0 - .3612, .76), .108, .045, warning(1)); joint((X - .056, y0 - .36, .60), (X + .056, y0 - .36, .60), P.dark, .004, (0, -1, 0)); screws([(X, y0 - .36, z) for z in (.36, .56, .64, .88)], (0, -1, 0), .008, P.rail)
        for (a, b), (c_, d_) in (((-.36, .92), (-.22, 1.30)), ((-.22, 1.30), (.18, 1.62)), ((.18, 1.62), (.55, 2.02))): n = Vector((0, -(d_ - b), c_ - a)).normalized(); screws([(X, y0 + a + (c_ - a) * t, b + (d_ - b) * t) for t in (.14, .86)], n, .008, P.rail)
    z = .4452; joint((x0 - .52, y0 - 1.22, z), (x0 + .52, y0 - 1.22, z), P.dark); [joint((x0 + i * .52, y0 - 1.22, z), (x0 + i * .52, y0 - .31, z), P.dark) for i in (-1, 1)]
    screws([(x0 + i * .49, y0 - y, z) for i in (-1, 1) for y in (1.19, .76, .36)] + [(x0 + i * .60, y0 - y, z) for i in (-1, 1) for y in (1.25, .40)], (0, 0, 1), .0085, P.rail)
    sheet('warn', (x0 + .50, y0 - 1.3162, .265), .21, .0875, warning(0)); sheet('plate', (x0 - .53, y0 - 1.3162, .262), .15, .09, typeplate()); screws([(x0 + i * .655, y0 - 1.315, z) for i in (-1, 1) for z in (.21, .41)], (0, -1, 0), .007, P.rail)
    lint((x0 - .64, x0 + .64, y0 - 1.28, y0 - .33), 900, 3, (.006, .034), .00013, .4462, fib); lint((x0 - .40, x0 + .30, y0 - 1.05, y0 - .5), 700, 4, (.006, .026), .00012, .4464, fib)

def coiler(x, y, near=True, seed=2):
    """can changer: plate over the can, arm, post"""
    B = lambda n, c, s, m, b=.012, **k: box(n, (x + c[0], y + c[1], c[2]), s, m, 'x', b, **k); B('post', (-.02, .56, .95), (.16, .16, 1.9), P.panel2, .02); B('head', (0, .12, 1.62), (.98, 1.10, .16), P.panel, .04); B('headblue', (0, -.435, 1.62), (.90, .02, .09), P.blue, .006); cyl('disc', (x, y, 1.525), .40, .035, P.chrome, 'x', 'z', 80); cyl('turn', (x, y, .035), .47, .05, P.rail, 'x', 'z', 64); lathe('eye', [(.0, 0), (.05, 0), (.055, .01), (.05, .05), (.02, .08), (.0, .08)], brass, 'x', (x + .16, y + .02, 1.70), 'z', 32)

YM = 3.05
on('mid'); card(.42, YM); coiler(-1.02, 2.62); made, W = coil_can(-1.02, 2.62, fill=.35, seed=4)
# the sliver: out of the calender rolls, over two rollers, into the coiler head, and from its plate down into the can
on('c2'); S1 = bend([(.42, YM - 1.15, .795), (.34, YM - 1.28, .86), (-.02, YM - 1.16, 1.34), (-.36, YM - .82, 1.80), (-.64, YM - .54, 1.90), (-.86, YM - .41, 1.86), (-.86, YM - .41, 1.72)], 260, 25); rope('run', S1, .0165, .0135, sl, 14, .16, 5); fuzz(S1, .0165, .0135, 5000, .03, .5, .00007, seed=5)
for q in ((-.36, YM - .82, 1.765), (-.02, YM - 1.16, 1.305)): cyl('guide', q, .032, .12, P.chrome, 'x', 'y', 36); box('guidearm', (q[0], q[1] + .22, q[2] - .02), (.03, .36, .03), P.dark, 'x', .004)
box('bridge', (-.42, YM - .56, 1.72), (.9, .06, .06), P.panel2, 'x', .01)
on('mid'); hang = np.array([(-1.02 + .24 * math.cos(a) , 2.62 + .24 * math.sin(a), 1.50 - .62 * k) for k, a in zip(np.linspace(0, 1, 90), np.linspace(.4, 3.6, 90))]); rope('hang', hang, .017, .014, sl, 14, .16, 8); fuzz(hang, .017, .014, 1500, .03, .5, .00007, seed=8)
on('bg')
for k in range(1, 6): card(.42, YM + 5.2 * k, False); coiler(-1.02, 2.62 + 5.2 * k); coil_can(-1.02, 2.62 + 5.2 * k, fill=.35, seed=4)
for i in range(9): coil_can(4.9 + (i % 2) * .95, 2.0 + i * .92, .42, 1.12, band_r if i % 3 else band_b, seed=1 + i % 3)
lint((-6, 5, -1, 14), 6000)
on('fg')
coil_can(-.52, 1.30, .42, 1.05, band_r, seed=3, hair=60000); coil_can(1.52, 1.45, .42, 1.05, band_b, seed=1, hair=50000)
# ---------------------------------------------------------------- light: sun from behind on the right, so the veil glows
world('#a9c4e6', .9); sun(9.5, 14.5, 108, '#ffcd98', .8); area(170, (-5, 5, 5), (-6.6, 9, 1), 3, 9, '#e6eefc', 'leftfill'); area(240, (9.7, 3, 3.4), (0, 3, 1.2), 9, 2.6, '#dfeaff', 'sky1'); area(170, (9.7, 16, 3.4), (0, 16, 1.2), 14, 2.6, '#dfeaff', 'sky2'); area(48, (-1.5, -2.5, 3.4), (.2, 2.6, 1), 2.4, 1.6, '#fff1e0', 'fill'); area(8, (.42, YM - .20, .60), (.42, YM - .72, .95), 1.1, .3, '#fff3df', 'underweb')
c = bpy.context.scene.cycles; c.diffuse_bounces = 3; c.max_bounces = 6; c.glossy_bounces = 3; c.transparent_max_bounces = 10
if __name__ == '__main__': roll_film('card', {'tall': ((.46, .30, 1.78), (.34, 2.6, .98)), 'wide': ((.62, .05, 1.70), (.10, 3.2, 1.12))}, few={'bg': 11, 'c3': 64})
