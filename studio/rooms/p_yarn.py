"""FINISHED YARN: four cones on a table by the window of the test room, late sun from behind on the left.
Tall: they stand in an arc round the lens, and the camera turns from one to the next, so every cone gets a sharp picture of its own. Wide: they stand in a loose group on the right."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from winder import *; from real import _new, _n, _coords, _ramp, _bump, _world, _mix, _math
W_ = 'wide' in sys.argv
start(14, exposure=.25); P = palette()
KIND = [dict(col=(.955, .935, .885), wraps=430, cross=262, mix=0., tube='#c86d51', hair=9000, r=.098, rough=.62, fz=.35), dict(col=(.80, .70, .54), wraps=330, cross=205, mix=.10, tube='#2f7d5b', hair=24000, r=.100, rough=.9, fz=.5),
        dict(col=(.93, .93, .915), wraps=560, cross=350, mix=0., tube='#1b365d', hair=0, r=.094, rough=.45, fz=.15), dict(col=(.50, .150, .058), wraps=400, cross=245, mix=.13, tube='#e8e2d4', hair=12000, r=.100, rough=.85, fz=.3)]
def wood():
    m, nt, p = _new('wood', '#7a5233', .38, Specular_IOR_Level=.45, Coat_Weight=.25, Coat_Roughness=.22); L = nt.links; n = _n(nt, 'TexNoise', Scale=5, Detail=9, Roughness=.62, Distortion=1.1); L.new(_world(nt, (.35, 6., 6.)), n.inputs['Vector']); f = _n(nt, 'TexNoise', Scale=60, Detail=5, Roughness=.7); L.new(_world(nt, (.12, 6., 6.)), f.inputs['Vector']); c = _ramp(nt, n.outputs[0], [(.28, (.105, .052, .026)), (.5, (.225, .118, .058)), (.72, (.34, .19, .098))]); L.new(_mix(nt, 1., c, _ramp(nt, f.outputs[0], [(.3, (.72,) * 3), (.7, (1.,) * 3)]), 'MULTIPLY'), p.inputs['Base Color']); _bump(nt, p, f.outputs[0], .25, .002); return m
def yarn_cone(i, x, y, z=0., turn=0., seg=160):
    """a finished cone with every wrap of its yarn, a paper tube, stray hairs and a loose end"""
    k = KIND[i]; g = np.random.default_rng(i + 3); m = yarn_mat('finished_%d' % i, k['col'], k['wraps'], k['cross'], .0009, k['mix'], k['rough'], k['fz']); L0 = LAYER[0]
    a = lathe('cone', cone_profile(k['r']), m, 'x', (x, y, z + .004), 'z', seg, 60); a.rotation_euler = (0, 0, turn); lathe('conetube', tube_profile(), plastic('paper_%d' % i, k['tube'], .55, .3), 'x', (x, y, z + .004), 'z', 64)
    tm_ = thread_mat('thread_%d' % i, k['col'], k['rough'], k['fz'], (0, .35, 0, .62)[i], 900 if i == 3 else 420, (.90, .84, .74, 1) if i == 3 else (.93, .87, .75, 1)); C, rad = wound(k['r'], (640, 520, 760, 580)[i], (.00030, .00036, .00025, .00032)[i], seed=i + 2); w = hairs('wound', C + np.array([x, y, z + .004]), rad, tm_); w['layer'] = L0
    rg = np.random.default_rng(i + 40); nr = 95; rr = np.linspace(.024, k['r'] - CL * TAN - .0035, nr) + rg.normal(0, .0003, nr); th = np.linspace(0, 2 * np.pi, 90); wob = rg.normal(0, .0011, (nr, 1)); q = rr[:, None] + wob * np.sin(th[None] + rg.uniform(0, 6, (nr, 1))) + .0004 * np.sin(th[None] * 3 + rg.uniform(0, 6, (nr, 1))); f_ = hairs('face', np.stack([x + q * np.cos(th), y + q * np.sin(th), np.full_like(q, z + .004 + CL - .0005) + rg.uniform(0, .0004, (nr, 1))], -1), rad, tm_); f_['layer'] = L0
    if k['hair']: bpy.context.view_layer.update(); fur(a, k['hair'], .0045 if i != 1 else .0065, .000016, 1.1, .22, seed=i, material=fibre_mat('hair_%d' % i, tuple(min(1, c * 1.2) for c in k['col'])), pts=5)
    # the loose end: comes off the shoulder, falls onto the table and wanders off
    r = k['r'] - CL * TAN; a0 = turn; t = np.linspace(0, 1, 90); q = np.stack([x + (r * .7 + .045 * t[:30] * 3) * np.cos(a0 + t[:30] * 2.2), y + (r * .7 + .045 * t[:30] * 3) * np.sin(a0 + t[:30] * 2.2), z + .004 + CL + .002 - .0 * t[:30]], 1); e = q[-1]; d = np.array([math.cos(a0 + .75), math.sin(a0 + .75)]); fall = np.stack([e[0] + d[0] * .03 * np.sin(t[:30] * 3 * 1.6), e[1] + d[1] * .03 * np.sin(t[:30] * 3 * 1.6), e[2] - (e[2] - z - .001) * (t[:30] * 3) ** 1.4], 1); b = fall[-1]; w = np.linspace(0, 1, 60)[:, None]; lay_ = np.stack([b[0] + d[0] * .16 * w[:, 0] + .03 * np.sin(w[:, 0] * 9), b[1] + d[1] * .10 * w[:, 0] - .05 * w[:, 0] + .03 * np.cos(w[:, 0] * 7), np.full(60, z + .001)], 1)
    rope('end', bend(np.concatenate([q, fall[1:], lay_[1:]]), 260, 25), .00038, .00036, sliver_mat('endyarn_%d' % i, k['col'], 40., 400., .1), 6, .2, i); return a
Z = .78                                             # height of the table
LENS = Vector((0, .06, Z + .205)) if not W_ else Vector((0, -.30, Z + .27))
if not W_: ANG = [-51, -17, 17, 51]; SPOT = [(.385 * math.sin(math.radians(a)), LENS.y + .385 * math.cos(math.radians(a))) for a in ANG]
else: SPOT = [(.045, .27), (.20, .56), (.285, .25), (.47, .58)]
# ---------------------------------------------------------------- the room: a window seat of the test laboratory, the mill hall behind
on('bg'); hall(P, 6., -5, 26, 4.2, 'L', sill=.95, head=3.2, lamps=(-2.4, 1.6), lamp=7., cols=(), lanes=(), gear='', back=True)
wd = wood(); box('table', (.3, .62, Z - .02), (5.2, 1.36, .04), wd, 'x', .006); box('tableedge', (.3, -.05, Z - .055), (5.1, .03, .05), wd, 'x', .004)
for x in (-2.2, 2.8): box('leg', (x, .62, .37), (.08, 1.1, .74), P.dark, 'x', .01)
# far part of the room: shelves with cones, a tester, all soft
g = np.random.default_rng(2)
for sx, sy in ((2.9, 4.2), (.6, 6.2), (-1.8, 7.4)):
    for z in (.35, .85, 1.35, 1.85, 2.35): box('shelf', (sx, sy, z), (2.0, .5, .03), P.rail, 'x', .003)
    for a in (-1, 1): box('shelfpost', (sx + a * 1.0, sy, 1.25), (.04, .5, 2.5), P.panel2, 'x', .004)
    for z in (.35, .85, 1.35, 1.85):
        for i in range(8):
            lot = 'm' if g.random() < .22 else 'n' if g.random() < .3 else 'w'; standing_cone(sx - .85 + i * .24, sy - .05 + g.uniform(-.04, .04), z + .016, lot, .112, turn=g.uniform(0, 6), seg=40)
for k in range(3):
    sy = .9 + k * 2.1
    for z in (.35, .85, 1.35, 1.85, 2.35): box('shelf', (4.7, sy, z), (.5, 2.0, .03), P.rail, 'x', .003)
    for a in (-1, 1): box('shelfpost', (4.7, sy + a * 1.0, 1.25), (.5, .04, 2.5), P.panel2, 'x', .004)
    for z in (.35, .85, 1.35, 1.85):
        for i in range(8): standing_cone(4.62 + g.uniform(-.04, .04), sy - .85 + i * .24, z + .016, 'm' if g.random() < .25 else 'n' if g.random() < .3 else 'w', .112, turn=g.uniform(0, 6), seg=40)
box('tester', (-2.7, 3.4, 1.05), (.9, .6, .55), P.panel, 'x', .03); box('testerlow', (-2.7, 3.4, .39), (1.0, .7, .78), P.steelbox, 'x', .01); sheet('testerscreen', (-2.5, 3.098, 1.12), .36, .255, hmi('hmi_test', 'YARN TESTER', '9.8', 'EVENNESS CV%', (('STRENGTH', '18.6 cN/tex'), ('COUNT', 'Ne 30.1'), ('HAIRINESS', '4.2')), 12))
if W_: on('mid'); box('crate', (.34, .57, Z + .057), (.66, .26, .114), wood(), 'x', .006)
cones = []
for i, (x, y) in enumerate(SPOT):
    on('c%d' % (i + 1) if not W_ else ('fg' if i in (0, 2) else 'mid')); yarn_cone(i, x, y, Z + (.115 if W_ and i % 2 else 0), turn=(-1.9, -1.2, -2.2, -1.4)[i])
# ---------------------------------------------------------------- light: low sun through the window on the left and a little behind, sky as fill, a warm card from the right
world('#a9c4e6', .8); sun(10.5, 14, -125, '#ffc080', .7); area(52, (-1.9, .4, 1.9), (.1, .6, .85), 1.6, 1.8, '#e4ecff', 'window'); area(24, (1.3, -.9, 1.5), (0, .5, .85), 1.2, .9, '#ffe6cc', 'card'); area(60, (0, 6, 3.9), (0, 6, 0), 3, 5, '#fff2e2', 'far')
c = bpy.context.scene.cycles; c.diffuse_bounces = 3; c.max_bounces = 6; c.glossy_bounces = 3
if __name__ == '__main__':
    a = [x for x in sys.argv[1:] if x.isdigit()]; big = next((int(x) for x in a if int(x) > 300), None); n = next((int(x) for x in a if int(x) <= 300), 12)
    if W_:
        camera('wide', LENS, (.05, .62, Z + .125), big)
        if 'plates' in sys.argv: plates('yarn', n, blur={'bg': (.62, 1.8)})
        else: preview('yarn-wide', n)
    else:
        cam = camera('tall', LENS, (0, .6, Z + .06), big); at = lambda i: (SPOT[i][0], SPOT[i][1], Z + .055)
        if 'plates' in sys.argv:
            import real; real.TALL = (2.15, 1.0, 2580); cam['tx'], cam['ty'] = 2.15, 1.0; s = bpy.context.scene; cam.data.sensor_fit = 'HORIZONTAL'; cam.data.angle = 2 * math.atan(2.15); s.render.resolution_x, s.render.resolution_y = 2576, 1200
            back = lambda i: ((SPOT[i][0], SPOT[i][1], Z + 0.0336), .70, 1.10, 1760)          # the room behind the first and the last cone, which one flat picture cannot hold
            plates('yarn', n, blur={k: (.39, 1.6) for k in ('bg', 'b1', 'b2')}, few={'bg': 14, 'b1': 14, 'b2': 14}, again={'b1': 'bg', 'b2': 'bg'}, views={'b1': back(0), 'b2': back(3), **{'c%d' % (i + 1): (at(i), .56, .52, 1500) for i in range(4)}})
        else:
            pick = next((int(x[1]) for x in sys.argv if x.startswith('c') and x[1:].isdigit()), None)
            if pick: cam.rotation_euler = (Vector(at(pick - 1)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
            bpy.context.scene.camera.data.dof.use_dof = 'dof' in sys.argv; cam.data.dof.focus_distance = .39; cam.data.dof.aperture_fstop = 1.6; preview('yarn-tall', n)
