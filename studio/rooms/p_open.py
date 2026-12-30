"""BLOW ROOM: two long rows of opened bales, the bale opener rolling between them, light falling in from high windows."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from halls import *; from real import _new, _n, _coords, _ramp, _bump, _world, _mix, _math
from detail import *
start(11, exposure=.35); P = palette()
raw = raw_cotton(); dyedc = raw_cotton('dyedcotton', (.60, .19, .095), .15); fibd = fibre_mat('fibred', (.72, .26, .14)); fib = fibre_mat()
on('bg'); hall(P, 8.2, -5, 40, 6.6, 'R', sill=3.0, head=5.6, lamps=(-4.4, 4.4), lamp=6., cols=((5.6, 6.8),), lanes=(4.7,), gear='L')
# air ducts: one big main and drops to the machines
pipe([(3.4, y, 5.3) for y in np.linspace(-4, 38, 60)], .46, P.duct, 1.2)
for y in (13., 24.): pipe(bend([(3.4, y, 5.3), (4.6, y, 5.3), (5.0, y, 5.0), (5.05, y, 4.0), (5.05, y, 2.6)]), .24, P.duct, .6)
# ---------------------------------------------------------------- bales: a few real ones, repeated with turns
HD = 'test' not in sys.argv or 'hd' in sys.argv; st = lambda q: q if HD else q * 1.8
KINDS = [cotton_bale('bale', (.72, 1.12, (.74, 1.18, 1.18, 1.18, 1.18)[i]), raw, i + 1, st((.005, .012, .0065, .012, .012)[i])) for i in range(5)] + [cotton_bale('baled', (.72, 1.12, 1.18), dyedc, 9, st(.005))]
for o in KINDS: o.location = (0, 0, -60)
def lay(x, y, kind, turn=0, near=0, sz=1.):
    o = KINDS[kind].copy(); link(o); o.location = (x, y, 0); o.rotation_euler = (0, 0, math.pi / 2 + turn * math.pi + rng.normal(0, .02)); o.scale = (1, 1, sz); o['layer'] = LAYER[0]; bpy.context.view_layer.update()
    if near: m_ = fibd if kind == 5 else fib; fur(o, int(near * (1 if HD else .3)), .016, .00012, .8, 1.2, seed=kind + int(y * 10), material=m_, pts=5); fur(o, near // 40, .06, .00010, 1.3, .6, seed=kind + 7, material=m_, pts=8)
    return o
def rowof(x, y0, y1, seed, near=False):
    g = np.random.default_rng(seed)
    for i, y in enumerate(np.arange(y0, y1, .755)): lay(x + g.normal(0, .03), y, (1, 3, 4, 2)[int(g.integers(4))], int(g.integers(2)), 0, g.uniform(.86, 1.06))
ROW = -.94
on('top'); lay(ROW - .06, 1.00, 0, 0, 180000, 1.)
on('fg'); lay(ROW + .02, 1.79, 5, 1, 220000, 1.02)
on('c1'); lay(ROW - .03, 2.55, 2, 0, 140000, .98)
on('mid'); g_ = np.random.default_rng(3)
for i, y in enumerate(np.arange(3.32, 8.6, .755)): lay(ROW + g_.normal(0, .03), y, (1, 3, 4, 2)[int(g_.integers(4))], int(g_.integers(2)), 60000 if i < 3 else 0, g_.uniform(.90, 1.05))
# ---------------------------------------------------------------- the bale opener: a tower on rails with an arm that plucks tufts off the tops
def opener(x, y):
    B = lambda n, c, s, m, b=.012, **k: box(n, (x + c[0], y + c[1], c[2]), s, m, 'x', b, **k)
    [B('bogie', (sx * .56, 0, .235), (.18, 2.3, .29), P.dark, .02) for sx in (-1, 1)]; B('skirt', (0, 0, .4575), (1.32, 2.36, .145), P.yellow, .01)      # it stands over the channel on two side beams: nothing of it may lie inside the channel
    for i in range(-3, 4): B('stripe', (-.662, i * .33, .4575), (.006, .12, .135), P.dark, 0, rot=(math.radians(35), 0, 0))
    B('tower', (.05, .1, 1.72), (1.12, 1.75, 2.42), P.panel, .03); B('towergap', (-.515, -.25, 1.72), (.012, .010, 2.3), P.dark, 0); B('towerface', (.05, -.785, 1.72), (.98, .02, 2.2), P.panel2, .01); B('roof', (.05, .1, 2.97), (1.2, 1.83, .09), P.blue, .02); B('band', (.05, .1, 2.50), (1.135, 1.765, .20), P.blue, .008)
    B('mast', (-.60, .55, 1.75), (.10, .22, 2.2), P.rail, .01); B('mast2', (-.60, -.45, 1.75), (.10, .22, 2.2), P.rail, .01)
    # the arm with its two spiked rollers, over the bales on the left
    B('arm', (-1.72, .05, 1.52), (2.15, .72, .34), P.blue, .05); B('armtop', (-1.72, .05, 1.72), (2.0, .56, .10), P.panel, .03); B('armface', (-1.72, -.325, 1.50), (2.02, .02, .22), P.panel2, .01); B('armshadow', (-1.72, .05, 1.345), (2.05, .60, .03), P.dark, 0)
    for dy in (-.15, .22):
        cyl('roller', (x - 1.72, y + dy, 1.30), .085, 1.98, P.dark, 'x', 'x', 40)
        for i in range(48): lathe('teeth', [(.085, -.006), (.128, -.002), (.128, .002), (.085, .006)], P.chrome, 'x', (x - 1.72 - .97 + i * .0413, y + dy, 1.30), 'x', 26)
    B('led', (-1.72, -.337, 1.42), (1.5, .006, .012), glow('ledw', '#ffe2b8', 8.), 0); B('lampred', (-2.70, -.33, 1.60), (.05, .02, .05), glow('warnred', '#ff3b2a', 4.), .008)
    B('screenbox', (.18, -.82, 1.70), (.44, .05, .34), P.dark, .012); sheet('screen', (x + .18, y - .8475, 1.70), .38, .27, hmi('hmi_open', 'BALE OPENER 01', '1,240', 'KG PER HOUR', (('BALES', '24 of 24'), ('ARM', '1.62 m'), ('MIX', 'A-17')), 4)); B('stopb', (.50, -.80, 1.30), (.09, .02, .09), P.yellow, .004); cyl('stop', (x + .50, y - .825, 1.30), .032, .05, P.red, 'x', 'y', 24)
    for k in range(3): cyl('btn', (x + .02 + k * .10, y - .805, 1.36), .020, .03, glow('bt%d' % k, ('#2bd06b', '#e23a2e', '#f2b01e')[k], (3., .4, .4)[k]), 'x', 'y', 20)
    f = y - .7965; sheet('sign', (x + .08, f, 2.30), .62, .15, painted('OPENER 01', (24, 44, 84), (238, 238, 232), 460, 112, 70)); sheet('warn', (x - .20, f, 2.06), .26, .108, warning(0)); sheet('plate', (x + .36, f, 2.06), .17, .102, typeplate())
    screws([(x + .05 + i * .46, f, z) for i in (-1, 1) for z in (.68, 1.12, 1.20, 1.95, 2.42)], (0, -1, 0), .0095, P.rail); joint((x - .44, f, 1.16), (x + .54, f, 1.16), P.dark, .005, (0, -1, 0)); B('latch', (.44, -.80, .98), (.03, .02, .12), P.dark, .004); sheet('volt', (x - .24, f, .98), .22, .0917, warning(2))
    q = y - .3362; sheet('warn', (x - 2.50, q, 1.545), .20, .0833, warning(0)); sheet('warn', (x - .98, q, 1.545), .20, .0833, warning(0)); screws([(x - 1.72 + i, q, z) for i in np.linspace(-.97, .97, 6) for z in (1.415, 1.585)], (0, -1, 0), .007, P.rail)
    # bellows channel between the rails and the hose up to the duct
    pipe(bend([(x + .25, y + .35, 3.0), (x + .25, y + .35, 3.7), (x + .5, y + .5, 4.4), (x + 1.2, y + .8, 4.9), (x + 2.2, y + 1.1, 5.2)], 46, 9), .20, P.rubber, .09, 32)
opener(1.02, 4.75)
for i in range(5):          # a few tufts flying off the rollers
    for _ in range(9): g = rng; C = g.normal(0, .012, (7, 3)); o = blobs('tuft', C, g.uniform(.008, .02, 7), raw, .006, 2, 2); o.location = (g.uniform(-2.4, -.4), 4.35 + g.uniform(-.25, .2), g.uniform(1.05, 1.28)); fur(o, 700, .03, .00016, 1., 1., seed=i, material=fib, pts=6)
on('bg'); keep = set(bpy.data.objects)
box('channel', (1.02, 17, .18), (.9, 44, .36), P.steelbox, 'x', .01)
box('slot', (1.02, 17, .362), (.20, 44, .008), P.rubber, 'x', .003); box('slotrim', (.905, 17, .364), (.012, 44, .010), P.rail, 'x', .002); box('slotrim', (1.135, 17, .364), (.012, 44, .010), P.rail, 'x', .002)
for y in np.arange(-1.9, 12, .74): joint((.575, y, .3602), (.898, y, .3602), P.dark, .005); joint((1.142, y, .3602), (1.465, y, .3602), P.dark, .005); joint((.5698, y, .02), (.5698, y, .35), P.dark, .005, (-1, 0, 0)); screws([(x, y + d, .3602) for x in (.60, .87, 1.17, 1.44) for d in (-.04, .04)], (0, 0, 1), .008, P.rail)
lint((.58, 1.46, -1.5, 9), 1500, 21, (.008, .04), .00016, .3665)
for o in set(bpy.data.objects) - keep: o['also'] = 'mid'      # the channel hides part of the machine that stands over it, so both belong into one picture
for sx in (-.62, .62): box('rail', (1.02 + sx, 17, .04), (.07, 44, .08), P.rail, 'x', .005)
rowof(ROW, 8.7, 34, 5); rowof(3.25, 1.8, 34, 8)
for k in range(7): o = bale('strapped', (1.05, .60, .72), raw, 30 + k, .03, 0., 5) if k < 2 else o.copy(); (link(o) if k >= 2 else None); o.location = (-6.6 + .0 * k, 5.0 + (k // 2) * 1.25, (k % 2) * .80); o.rotation_euler = (0, 0, math.pi / 2 + rng.normal(0, .03))
for k in range(2):
    pass
lint((-6, 5, -1, 16), 9000, size=(.015, .06), rad=.0003)
# ---------------------------------------------------------------- light: shafts from the high windows on the right
world('#a9c4e6', .8); sun(10., 20, 80, '#ffcf9a', .8); area(200, (9.4, 3, 4.4), (0, 3, 1), 9, 2.4, '#dfeaff', 'sky1'); area(200, (9.4, 16, 4.4), (0, 16, 1), 14, 2.4, '#dfeaff', 'sky2'); area(120, (-5, -3, 5), (-1, 4, 1), 4, 3, '#fff0de', 'fill')
c = bpy.context.scene.cycles; c.diffuse_bounces = 3; c.max_bounces = 5; c.glossy_bounces = 3
roll_film('open', {'tall': ((.20, -1.15, 2.10), (-.44, 2.8, .66)), 'wide': ((.25, -1.55, 2.0), (-.10, 4.5, 1.22))})
